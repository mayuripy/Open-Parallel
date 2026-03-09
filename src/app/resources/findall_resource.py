import logging
import asyncio
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.app.resources.base_resource import BaseResource
from src.app.agents.findall.candidate_generation import candidate_generation_agent
from src.app.agents.findall.deep_research_candidate import deep_research_candidate_agent
from src.app.settings import Settings
from src.app.daos import RequestDAO, CandidateDAO, CandidateResearchDAO
from src.app.models import Request, Candidate, CandidateResearch, CandidateResearchedStatus
from src.app.types.agents.findall.types import (
    AgentFindAllDeps, 
    AgentFindAllIngestMatchCondition,
    AgentFindAllCandidate
)
from src.app.agents.findall.ingest import ingest_agent
from pydantic_ai.usage import RunUsage, UsageLimits

class FindAllResource(BaseResource):
    """Resource for managing FindAll operations."""

    def __init__(self, settings: Settings, logger: logging.Logger):
        super().__init__(settings=settings, logger=logger)

    async def ingest(self, query: str, session: AsyncSession) -> Request:
        self.logger.info(f"Ingesting query: {query}")
        
        usage = RunUsage()
        usage_limits = UsageLimits(request_limit=15)
        
        ingest_deps = AgentFindAllDeps(query=query)
        ingest_response = await ingest_agent.run(
            f"Ingest and normalize: {query}", 
            deps=ingest_deps,
            usage=usage, 
            usage_limits=usage_limits
        )

        request_dao = RequestDAO(Request, session)
        request_obj = await request_dao.create(Request(
            query=query,
            entity_type=ingest_response.output.entity_type,
            match_conditions=[m.model_dump() for m in ingest_response.output.match_conditions],
            match_limit=ingest_response.output.match_limit,
            exclude_list=[] # Initial empty exclude list
        ))
        
        self.logger.info(f"Created request {request_obj.id}")
        return request_obj

    async def initialize_candidate_generation(self, request_id: str, session: AsyncSession) -> None:
        self.logger.info(f"Initializing candidate generation for request {request_id}")
        # This will trigger the process_request loop logic
        await self.process_request(request_id, session)

    async def extend(self, request_id: str, additional_match_limit: int, session: AsyncSession) -> Request:
        self.logger.info(f"Extending request {request_id} by {additional_match_limit}")
        request_dao = RequestDAO(Request, session)
        research_dao = CandidateResearchDAO(CandidateResearch, session)
        candidate_dao = CandidateDAO(Candidate, session)
        
        request_obj = await request_dao.get(request_id)
        if not request_obj:
            raise ValueError(f"Request {request_id} not found")

        # Update match limit
        new_limit = request_obj.match_limit + additional_match_limit
        await request_dao.update(request_obj, {"match_limit": new_limit})
        
        # Refresh request object
        request_obj = await request_dao.get(request_id)

        # Resume skipped candidates
        statement = (
            select(CandidateResearch)
            .join(Candidate)
            .where(Candidate.request_id == request_obj.id)
            .where(CandidateResearch.status == CandidateResearchedStatus.skipped)
        )
        result = await session.execute(statement)
        skipped_researches = result.scalars().all()

        for research in skipped_researches:
            await research_dao.update(research, {
                "status": CandidateResearchedStatus.researching,
                "match_status": None
            })
            
            candidate_obj = await candidate_dao.get(research.candidate_id)
            await self.perform_deep_research(session, request_obj, candidate_obj, research)

        # Call process_request to generate more if needed
        await self.process_request(request_id, session)
        return await request_dao.get(request_id)

    async def process_request(self, request_id: str, session: AsyncSession):
        request_dao = RequestDAO(Request, session)
        research_dao = CandidateResearchDAO(CandidateResearch, session)
        candidate_dao = CandidateDAO(Candidate, session)

        request_obj = await request_dao.get(request_id)
        if not request_obj:
            return

        usage = RunUsage()
        usage_limits = UsageLimits(request_limit=150)
        
        max_attempts = 3
        for attempt in range(max_attempts):
            # Recalculate remaining count
            statement = (
                select(CandidateResearch)
                .join(Candidate)
                .where(Candidate.request_id == request_obj.id)
                .where(CandidateResearch.match_status == "matched")
            )
            result = await session.execute(statement)
            current_matches = result.scalars().all()
            remaining_count = request_obj.match_limit - len(current_matches)

            if remaining_count <= 0:
                self.logger.info(f"Match limit reached: {len(current_matches)} >= {request_obj.match_limit}")
                break

            self.logger.info(f"Loop {attempt+1}/{max_attempts}: Found {len(current_matches)}/{request_obj.match_limit} matches.")

            # Factor requested count (e.g., 3x, 2x, 1x)
            multiplier = max(1, 3 - attempt)
            requested_count = remaining_count * multiplier

            # Build exclude list
            # Get already found candidates for this request
            statement_cands = select(Candidate).where(Candidate.request_id == request_obj.id)
            result_cands = await session.execute(statement_cands)
            found_candidates = result_cands.scalars().all()
            
            exclude_list = list(request_obj.exclude_list or [])
            for cand in found_candidates:
                exclude_list.append({"name": cand.name, "url": cand.url})

            # Prepare candidate generation input
            candidate_deps = AgentFindAllDeps(
                match_limit=request_obj.match_limit,
                entity_type=request_obj.entity_type,
                match_conditions=[AgentFindAllIngestMatchCondition(**m) for m in request_obj.match_conditions],
                exclude_list=exclude_list,
                requested_count=requested_count
            )

            candidate_response = await candidate_generation_agent.run(
                f"Identify {requested_count} candidates.",
                deps=candidate_deps,
                usage=usage,
                usage_limits=usage_limits,
            )

            if not candidate_response.output.candidates:
                self.logger.warning("No candidates generated.")
                break

            for candidate in candidate_response.output.candidates:
                candidate_obj = await candidate_dao.create(Candidate(
                    request_id=request_obj.id,
                    name=candidate.name,
                    description=candidate.description,
                    url=str(candidate.url)
                ))
                
                research_obj = await research_dao.create(CandidateResearch(
                    candidate_id=candidate_obj.id,
                    name=candidate.name,
                    url=str(candidate.url),
                    status=CandidateResearchedStatus.researching
                ))

                await self.perform_deep_research(session, request_obj, candidate_obj, research_obj)

    async def perform_deep_research(
        self, 
        session: AsyncSession, 
        request_obj: Request, 
        candidate_obj: Candidate, 
        research_obj: CandidateResearch
    ):
        research_dao = CandidateResearchDAO(CandidateResearch, session)
        candidate_name = candidate_obj.name
        candidate_url = candidate_obj.url
        candidate_description = candidate_obj.description or ""

        # Check if match limit already reached
        statement = (
            select(CandidateResearch)
            .join(Candidate)
            .where(Candidate.request_id == request_obj.id)
            .where(CandidateResearch.match_status == "matched")
        )
        result = await session.execute(statement)
        current_matches = result.scalars().all()
        
        if len(current_matches) >= request_obj.match_limit:
            self.logger.info(f"Match limit reached ({len(current_matches)}). Skipping research for {candidate_name}")
            await research_dao.update(research_obj, {"status": CandidateResearchedStatus.skipped, "match_status": None})
            return

        deep_deps = AgentFindAllDeps(
            entity_type=request_obj.entity_type,
            match_conditions=[AgentFindAllIngestMatchCondition(**m) for m in request_obj.match_conditions],
            candidate=AgentFindAllCandidate(
                name=candidate_name,
                description=candidate_description,
                url=candidate_url
            ),
        )

        try:
            deep_result = await deep_research_candidate_agent.run(
                f"Research and validate candidate: {candidate_name} ({candidate_url})",
                deps=deep_deps
            )
            
            match_status = deep_result.output.match_status
            await research_dao.update(research_obj, {
                "status": CandidateResearchedStatus.done,
                "match_status": match_status,
                "description": deep_result.output.description,
                "output": deep_result.output.output.model_dump(mode="json"),
                "basis": [item.model_dump(mode="json") for item in deep_result.output.basis],
            })
            self.logger.info(f"Research completed for {candidate_name}: {match_status}")
            
        except Exception as e:
            # Clear failed transaction state before any further DB operations.
            await session.rollback()
            self.logger.error(f"Deep research failed for {candidate_name}: {e}")
            await research_dao.update(research_obj, {"status": CandidateResearchedStatus.failed})

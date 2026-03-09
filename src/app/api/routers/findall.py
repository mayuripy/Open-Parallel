from typing import Annotated
from fastapi import APIRouter, Depends, status, Path
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.utils.db import get_session
from src.app.dependencies import get_findall_resource
from src.app.resources.findall_resource import FindAllResource
from src.app.api.models.findall_models import (
    IngestRequest, IngestResponse,
    InitializeRequest, InitializeResponse,
    ExtendRequest, ExtendResponse
)

def create_findall_router() -> APIRouter:
    router = APIRouter(prefix="/findall", tags=["findall"])

    @router.post("/ingest", status_code=status.HTTP_201_CREATED, response_model=IngestResponse)
    async def ingest(
        params: IngestRequest,
        findall_resource: Annotated[FindAllResource, Depends(get_findall_resource)],
        session: Annotated[AsyncSession, Depends(get_session)]
    ) -> IngestResponse:
        """Ingest and normalize a query."""
        request_obj = await findall_resource.ingest(query=params.query, session=session)
        return IngestResponse(
            message="Query ingested successfully",
            request_id=str(request_obj.id),
            entity_type=request_obj.entity_type,
            match_limit=request_obj.match_limit
        )

    @router.post("/initialize", status_code=status.HTTP_202_ACCEPTED, response_model=InitializeResponse)
    async def initialize(
        params: InitializeRequest,
        findall_resource: Annotated[FindAllResource, Depends(get_findall_resource)],
        session: Annotated[AsyncSession, Depends(get_session)]
    ) -> InitializeResponse:
        """Start candidate generation for a request."""
        # We'll run this as a background task or just await it for now for simplicity
        # Real-world apps might use BackgroundTasks
        asyncio.create_task(findall_resource.initialize_candidate_generation(request_id=params.request_id, session=session))
        return InitializeResponse(message="Candidate generation initialized")

    @router.post("/extend", status_code=status.HTTP_200_OK, response_model=ExtendResponse)
    async def extend(
        params: ExtendRequest,
        findall_resource: Annotated[FindAllResource, Depends(get_findall_resource)],
        session: Annotated[AsyncSession, Depends(get_session)]
    ) -> ExtendResponse:
        """Extend the match limit for a request."""
        request_obj = await findall_resource.extend(
            request_id=params.request_id, 
            additional_match_limit=params.additional_match_limit,
            session=session
        )
        return ExtendResponse(
            message="Match limit extended successfully",
            request_id=str(request_obj.id),
            new_match_limit=request_obj.match_limit
        )

    return router

import asyncio # Needed for asyncio.create_task

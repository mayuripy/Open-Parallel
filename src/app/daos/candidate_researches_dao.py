from uuid import UUID
from typing import List
from sqlmodel import select
from .base import BaseDAO
from src.app.models import CandidateResearch

class CandidateResearchDAO(BaseDAO[CandidateResearch]):
    async def get_by_candidate_id(self, candidate_id: UUID) -> List[CandidateResearch]:
        statement = select(self.model).where(self.model.candidate_id == candidate_id)
        result = await self.session.exec(statement)
        return result.all()

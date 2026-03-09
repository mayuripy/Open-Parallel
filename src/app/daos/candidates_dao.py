from uuid import UUID
from typing import List
from sqlmodel import select
from .base import BaseDAO
from src.app.models import Candidate

class CandidateDAO(BaseDAO[Candidate]):
    async def get_by_request_id(self, request_id: UUID) -> List[Candidate]:
        statement = select(self.model).where(self.model.request_id == request_id)
        result = await self.session.exec(statement)
        return result.all()

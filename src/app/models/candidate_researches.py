from typing import Optional, List, Any, Dict
from uuid import UUID
from datetime import datetime
from sqlmodel import Field, SQLModel, JSON
from sqlalchemy import Column, text, Enum, ForeignKey
from src.app.models.enums import CandidateResearchedMatchStatus, CandidateResearchedStatus

class CandidateResearch(SQLModel, table=True):
    __tablename__ = "candidate_researches"
    __table_args__ = {"schema": "findall"}

    id: UUID = Field(default=None, primary_key=True, sa_column_kwargs={"server_default": text("gen_random_uuid()")})
    candidate_id: UUID = Field(sa_column=Column(ForeignKey("findall.candidates.id", ondelete="CASCADE"), nullable=False))
    name: str
    url: Optional[str] = None
    description: Optional[str] = None
    match_status: Optional[CandidateResearchedMatchStatus] = Field(
        sa_column=Column(
            Enum(CandidateResearchedMatchStatus, schema="findall", name="enum_candidate_researched_match_status"),
            default=None,
            nullable=True
        ),
        default=None
    )
    status: CandidateResearchedStatus = Field(
        sa_column=Column(
            Enum(CandidateResearchedStatus, schema="findall", name="enum_candidate_researched_status"),
            default=CandidateResearchedStatus.generated,
            nullable=False
        )
    )
    output: Optional[Dict[str, Any]] = Field(default=None, sa_column=Column(JSON))
    basis: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

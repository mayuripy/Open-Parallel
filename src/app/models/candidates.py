from typing import Optional
from uuid import UUID
from datetime import datetime
from sqlmodel import Field, SQLModel

from sqlalchemy import Column, ForeignKey, text

class Candidate(SQLModel, table=True):
    __tablename__ = "candidates"
    __table_args__ = {"schema": "findall"}

    id: UUID = Field(default=None, primary_key=True, sa_column_kwargs={"server_default": text("gen_random_uuid()")})
    request_id: UUID = Field(sa_column=Column(ForeignKey("findall.requests.id", ondelete="CASCADE"), nullable=False))
    name: str
    description: Optional[str] = None
    url: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

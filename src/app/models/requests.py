from typing import List, Dict
from uuid import UUID
from datetime import datetime
from sqlmodel import Field, SQLModel, JSON
from sqlalchemy import Column, text

class Request(SQLModel, table=True):
    __tablename__ = "requests"
    __table_args__ = {"schema": "findall"}

    id: UUID = Field(default=None, primary_key=True, sa_column_kwargs={"server_default": text("gen_random_uuid()")})
    query: str
    entity_type: str
    match_conditions: List[dict] = Field(sa_column=Column(JSON))
    match_limit: int = Field(default=10)
    exclude_list: List[Dict[str, str]] = Field(default=[], sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

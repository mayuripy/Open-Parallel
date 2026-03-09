from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class IngestRequest(BaseModel):
    query: str

class IngestResponse(BaseModel):
    message: str
    request_id: str
    entity_type: Optional[str]
    match_limit: int

class InitializeRequest(BaseModel):
    request_id: str

class InitializeResponse(BaseModel):
    message: str

class ExtendRequest(BaseModel):
    request_id: str
    additional_match_limit: int

class ExtendResponse(BaseModel):
    message: str
    request_id: str
    new_match_limit: int

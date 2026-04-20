from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from .upload import ClassificationResult

class SessionBase(BaseModel):
    name: str
    privacy_tier: str = "local"

class SessionResponse(SessionBase):
    id: str
    file_size: Optional[int]
    row_count: Optional[int]
    col_count: Optional[int]
    classification: Optional[Dict[str, Any]]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class SessionListResponse(BaseModel):
    sessions: List[SessionResponse]

class SessionUpdateRequest(BaseModel):
    name: Optional[str] = None
    privacy_tier: Optional[str] = None

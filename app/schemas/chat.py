from pydantic import BaseModel
from typing import Optional
from ..providers.registry import ProviderType

class ChatRequest(BaseModel):
    query: str
    provider: Optional[ProviderType] = ProviderType.LOCAL

class ChatResponse(BaseModel):
    answer: str

from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from datetime import datetime

class ChartSpec(BaseModel):
    data: List[Dict[str, Any]]
    layout: Dict[str, Any]
    frames: Optional[List[Dict[str, Any]]] = None

class InsightResponse(BaseModel):
    id: str
    session_id: str
    type: str
    title: Optional[str] = None
    description: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    chart_spec: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None
    priority: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class DashboardData(BaseModel):
    session_id: str
    insights: List[InsightResponse]


class LayoutItem(BaseModel):
    i: str
    x: int
    y: int
    w: int
    h: int


class DashboardLayoutRequest(BaseModel):
    layout: List[LayoutItem]


class DashboardLayoutResponse(BaseModel):
    session_id: str
    layout: List[LayoutItem]

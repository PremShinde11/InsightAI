from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from datetime import datetime

class CellOutput(BaseModel):
    output_type: str  # text | table | chart | dataframe | error
    data: Any

class NotebookCellResponse(BaseModel):
    id: str
    session_id: str
    cell_type: str  # code | markdown | output | chart
    source: Optional[str] = None
    outputs: List[Dict[str, Any]] = []
    execution_order: int
    duration_ms: Optional[int] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class NotebookResponse(BaseModel):
    session_id: str
    cells: List[NotebookCellResponse]

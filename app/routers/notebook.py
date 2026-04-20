from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.notebook import NotebookCell
from ..schemas.notebook import NotebookResponse, NotebookCellResponse
from typing import List

router = APIRouter()

@router.get("/notebook/{session_id}", response_model=NotebookResponse)
def get_notebook(session_id: str, db: Session = Depends(get_db)):
    cells = db.query(NotebookCell).filter(NotebookCell.session_id == session_id).order_by(NotebookCell.execution_order.asc()).all()
    return NotebookResponse(session_id=session_id, cells=cells)

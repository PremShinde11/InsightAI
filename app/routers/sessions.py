import os
from typing import List
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.session import AnalysisSession
from ..schemas.session import SessionResponse, SessionListResponse, SessionUpdateRequest
from ..engine.preprocessor import preprocessor
from ..engine.analyzer import analyzer
from ..engine.orchestrator import orchestrator
import pandas as pd
from ..schemas.upload import ClassificationResult
from pydantic import BaseModel

from ..providers.registry import ProviderType

router = APIRouter()

class SessionCreateRequest(BaseModel):
    name: str = "New Session"

@router.post("/sessions", response_model=SessionResponse)
def create_session(request: SessionCreateRequest = None, db: Session = Depends(get_db)):
    """
    Create a new analysis session (for New Session button).
    """
    if request is None:
        request = SessionCreateRequest()
    
    new_session = AnalysisSession(
        name=request.name,
        file_path="",  # Will be populated on first upload
        status="pending"
    )
    
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session

@router.post("/sessions/{session_id}/analyze")
async def analyze_session(session_id: str, provider: ProviderType = ProviderType.LOCAL, db: Session = Depends(get_db)):
    """
    Starts the full analysis pipeline and returns an SSE stream of progress.
    """
    return StreamingResponse(
        orchestrator.analyze_with_stream(session_id, db, provider_type=provider),
        media_type="text/event-stream"
    )

@router.get("/sessions", response_model=SessionListResponse)
def list_sessions(db: Session = Depends(get_db)):
    sessions = db.query(AnalysisSession).order_by(AnalysisSession.created_at.desc()).all()
    return SessionListResponse(sessions=sessions)

@router.get("/sessions/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(AnalysisSession).filter(AnalysisSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.delete("/sessions/{session_id}")
def delete_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(AnalysisSession).filter(AnalysisSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Try to delete the file
    if session.file_path and os.path.exists(session.file_path):
        try:
            os.remove(session.file_path)
        except Exception as e:
            # We can log this but still proceed to delete the DB record
            pass

    db.delete(session)
    db.commit()
    return {"message": "Session deleted successfully"}

@router.put("/sessions/{session_id}", response_model=SessionResponse)
def update_session(session_id: str, update_data: SessionUpdateRequest, db: Session = Depends(get_db)):
    session = db.query(AnalysisSession).filter(AnalysisSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if update_data.name is not None:
        session.name = update_data.name
    if update_data.privacy_tier is not None:
        session.privacy_tier = update_data.privacy_tier

    db.commit()
    db.refresh(session)
    return session

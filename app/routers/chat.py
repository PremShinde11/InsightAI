from fastapi import APIRouter, Depends, HTTPException
import asyncio
from sqlalchemy.orm import Session
from ..database import get_db
from ..engine.chat_agent import chat_agent
from ..schemas.chat import ChatRequest

router = APIRouter()

@router.post("/chat/{session_id}")
async def chat_with_session(session_id: str, request: ChatRequest, db: Session = Depends(get_db)):
    """
    Communicates with the AI agent about the session's data.
    Returns the answer, any executed code, and sandbox results (including charts).
    """
    try:
        result = await chat_agent.answer(
            session_id=session_id, 
            user_query=request.query, 
            db=db, 
            provider_type=request.provider
        )
        # result is now a dict with: answer, code, sandbox_result
        if isinstance(result, str):
            return {"answer": result, "code": None, "sandbox_result": None}
        return result
    except asyncio.CancelledError:
        raise HTTPException(status_code=499, detail="Chat request cancelled")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat/{session_id}/cancel")
async def cancel_chat(session_id: str):
    """
    Kill-switch: Cancel active chat request for session.
    """
    cancelled = chat_agent.cancel_chat(session_id)
    return {"cancelled": cancelled, "session_id": session_id}

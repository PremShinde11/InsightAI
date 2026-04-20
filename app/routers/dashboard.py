from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.insight import GeneratedInsight
from ..models.dashboard_layout import DashboardLayout
from ..schemas.dashboard import DashboardData, InsightResponse, DashboardLayoutRequest, DashboardLayoutResponse
from typing import List

router = APIRouter()

@router.get("/dashboard/{session_id}", response_model=DashboardData)
def get_dashboard(session_id: str, db: Session = Depends(get_db)):
    insights = db.query(GeneratedInsight).filter(GeneratedInsight.session_id == session_id).order_by(GeneratedInsight.priority.asc()).all()
    return DashboardData(session_id=session_id, insights=insights)


@router.delete("/insights/{insight_id}")
def delete_insight(insight_id: str, db: Session = Depends(get_db)):
    insight = db.query(GeneratedInsight).filter(GeneratedInsight.id == insight_id).first()
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")

    db.delete(insight)
    db.commit()
    return {"ok": True, "deleted_id": insight_id}


@router.get("/dashboard/{session_id}/layout", response_model=DashboardLayoutResponse)
def get_dashboard_layout(session_id: str, db: Session = Depends(get_db)):
    row = db.query(DashboardLayout).filter(DashboardLayout.session_id == session_id).first()
    if not row:
        return DashboardLayoutResponse(session_id=session_id, layout=[])
    return DashboardLayoutResponse(session_id=session_id, layout=row.layout or [])


@router.post("/dashboard/{session_id}/layout", response_model=DashboardLayoutResponse)
def save_dashboard_layout(session_id: str, payload: DashboardLayoutRequest, db: Session = Depends(get_db)):
    row = db.query(DashboardLayout).filter(DashboardLayout.session_id == session_id).first()
    if row:
        row.layout = [item.model_dump() for item in payload.layout]
    else:
        row = DashboardLayout(
            session_id=session_id,
            layout=[item.model_dump() for item in payload.layout],
        )
        db.add(row)

    db.commit()
    db.refresh(row)
    return DashboardLayoutResponse(session_id=session_id, layout=row.layout or [])

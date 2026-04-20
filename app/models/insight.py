from sqlalchemy import Column, String, DateTime, JSON, ForeignKey, Float, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base

class GeneratedInsight(Base):
    __tablename__ = "insights"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("sessions.id", ondelete="CASCADE"))
    type = Column(String, nullable=False)  # finding | chart | anomaly | forecast | kpi
    title = Column(String)
    description = Column(String)
    data = Column(JSON)  # Metrics, values
    chart_spec = Column(JSON)  # Plotly JSON
    confidence = Column(Float)
    priority = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("AnalysisSession", back_populates="insights")

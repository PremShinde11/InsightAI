from sqlalchemy import Column, String, DateTime, JSON, ForeignKey, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base

class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("sessions.id", ondelete="CASCADE"))
    steps = Column(JSON)  # Array of PipelineStep execution logs
    input_shape = Column(String)
    output_shape = Column(String)
    duration_ms = Column(Integer)
    status = Column(String, default="pending")
    error = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("AnalysisSession", back_populates="pipeline_runs")

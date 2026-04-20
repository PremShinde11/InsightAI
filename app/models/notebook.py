from sqlalchemy import Column, String, DateTime, JSON, ForeignKey, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base

class NotebookCell(Base):
    __tablename__ = "notebook_cells"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("sessions.id", ondelete="CASCADE"))
    cell_type = Column(String, nullable=False)  # code | markdown | output | chart
    source = Column(String)  # Code or markdown content
    outputs = Column(JSON)  # Execution results
    execution_order = Column(Integer)
    duration_ms = Column(Integer)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("AnalysisSession", back_populates="notebook_cells")

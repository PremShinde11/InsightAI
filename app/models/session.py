from sqlalchemy import Column, String, Integer, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base

class AnalysisSession(Base):
    __tablename__ = "sessions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)  # Primary file (for backward compatibility)
    files = Column(JSON, default=[])  # JSON array of all file paths
    file_size = Column(Integer)
    file_count = Column(Integer, default=1)  # Number of files merged
    row_count = Column(Integer)
    col_count = Column(Integer)
    merged_shape = Column(JSON, default=None)  # {rows: int, cols: int} for merged datasets
    merge_strategy = Column(String, default="concat")  # "concat" or "join"
    classification = Column(JSON)  # Stores ClassificationResult
    privacy_tier = Column(String, default="local")
    status = Column(String, default="uploaded")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")
    insights = relationship("GeneratedInsight", back_populates="session", cascade="all, delete-orphan")
    notebook_cells = relationship("NotebookCell", back_populates="session", cascade="all, delete-orphan")
    pipeline_runs = relationship("PipelineRun", back_populates="session", cascade="all, delete-orphan")
    dashboard_layout = relationship("DashboardLayout", back_populates="session", cascade="all, delete-orphan", uselist=False)

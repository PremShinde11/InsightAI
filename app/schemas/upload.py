from typing import List, Literal, Optional, Dict, Any
from pydantic import BaseModel, Field

class ColumnClassification(BaseModel):
    name: str
    dtype: str
    semantic_type: str
    role: Literal["id", "target", "feature", "timestamp", "text", "metadata"]
    missing_pct: float
    unique_ratio: float

class QualityReport(BaseModel):
    missing_total: int
    duplicates_count: int
    outliers_detected: bool
    quality_score: float  # 0 to 100

class PipelineStep(BaseModel):
    name: str
    function: str
    params: Dict[str, Any] = Field(default_factory=dict)
    reason: str

class ClassificationResult(BaseModel):
    data_type: Literal["tabular", "time_series", "text", "geospatial", "mixed"]
    domain: str
    domain_confidence: float
    columns: List[ColumnClassification]
    quality_report: QualityReport
    recommended_pipeline: List[PipelineStep]
    suggested_analyses: List[str]
    executive_summary: str

class UploadResponse(BaseModel):
    session_id: str
    filename: str
    row_count: int
    col_count: int
    classification: ClassificationResult

import logging
import asyncio
import json
import os
import pandas as pd
from typing import AsyncGenerator, Any, Dict
from sqlalchemy.orm import Session
from .preprocessor import preprocessor
from .analyzer import analyzer
from ..models.session import AnalysisSession
from ..schemas.upload import ClassificationResult

from ..providers.registry import get_provider, ProviderType

logger = logging.getLogger(__name__)

class AnalysisOrchestrator:
    async def analyze_with_stream(
        self, 
        session_id: str, 
        db: Session,
        provider_type: ProviderType = ProviderType.LOCAL
    ) -> AsyncGenerator[str, None]:
        """
        Runs the full analysis pipeline and yields SSE events.
        """
        session = db.query(AnalysisSession).filter(AnalysisSession.id == session_id).first()
        if not session:
            yield self._format_sse("error", "Session not found")
            return

        try:
            yield self._format_sse("status", "Loading data...")
            
            # 1. Load Data
            file_ext = os.path.splitext(session.file_path)[1]
            if file_ext == '.csv':
                df = pd.read_csv(session.file_path)
            elif file_ext == '.json':
                df = pd.read_json(session.file_path)
            elif file_ext == '.xlsx':
                df = pd.read_excel(session.file_path)
            elif file_ext == '.parquet':
                df = pd.read_parquet(session.file_path)
            else:
                yield self._format_sse("error", f"Unsupported file extension: {file_ext}")
                return

            classification = ClassificationResult(**session.classification)

            # 2. Preprocessing
            yield self._format_sse("status", "Initializing preprocessing...")
            await asyncio.sleep(0.5)  # Visual bridge
            
            # We wrap the call and potentially can emit more fine-grained events if preprocessor yielded them.
            # For now, we emit start/stop.
            yield self._format_sse("status", "Cleaning data and handling missing values...")
            df_clean, pipeline_run = await preprocessor.run_pipeline(df, classification, session_id, db)
            yield self._format_sse("progress", {"type": "preprocessor", "status": "done", "result": pipeline_run.status})

            # 3. Analysis
            yield self._format_sse("status", "Starting statistical analysis...")
            await asyncio.sleep(0.5)
            
            yield self._format_sse("status", "Generating insights and visualizations...")
            insights = await analyzer.analyze(df_clean, classification, session_id, db, provider_type=provider_type)
            
            yield self._format_sse("progress", {"type": "analyzer", "status": "done", "insights_count": len(insights)})

            # 4. Completion
            session.status = "analyzed"
            db.commit()
            
            yield self._format_sse("complete", {
                "message": "Analysis successful",
                "session_id": session_id,
                "insights_count": len(insights)
            })

        except Exception as e:
            logger.error(f"Streaming analysis failed for session {session_id}: {e}")
            session.status = "failed"
            db.commit()
            yield self._format_sse("error", str(e))

    def _format_sse(self, event: str, data: Any) -> str:
        """Formats data into an SSE event string."""
        if not isinstance(data, str):
            data = json.dumps(data)
        return f"event: {event}\ndata: {data}\n\n"

orchestrator = AnalysisOrchestrator()

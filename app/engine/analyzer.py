import logging
import pandas as pd
from typing import Dict, Any, List
from ..schemas.upload import ClassificationResult
from ..models.insight import GeneratedInsight
from ..models.notebook import NotebookCell
from sqlalchemy.orm import Session
from ..providers.registry import get_provider, ProviderType
from ..utils.prompts import ANALYSIS_SYSTEM_PROMPT
from ..utils.chart_builder import generate_summary_charts
import uuid
import json

logger = logging.getLogger(__name__)

class DataAnalyzer:
    def __init__(self):
        pass

    async def analyze(
        self, 
        df: pd.DataFrame, 
        classification: ClassificationResult,
        session_id: str,
        db: Session,
        provider_type: ProviderType = ProviderType.LOCAL
    ) -> List[GeneratedInsight]:
        """
        Runs initial exploratory data analysis and generates insights
        to populate the dashboard and notebook.
        """
        logger.info(f"Analyzing data for session {session_id} using {provider_type}")
        provider = get_provider(provider_type)
        insights = []

        # Helper to add notebook cells
        def add_cell(cell_type: str, source: str, outputs: list = None, status: str = "success"):
            cell = NotebookCell(
                id=str(uuid.uuid4()),
                session_id=session_id,
                cell_type=cell_type,
                source=source,
                outputs=outputs or [],
                status=status,
                execution_order=db.query(NotebookCell).filter(NotebookCell.session_id == session_id).count() + 1
            )
            db.add(cell)

        add_cell("markdown", "## Exploratory Data Analysis\nBeginning automated statistical analysis and visualization...")

        try:
            # 1. Generate basic statistics
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            if numeric_cols:
                summary = df[numeric_cols].describe().to_dict()
                add_cell("code", f"df[{numeric_cols}].describe()", [{"output_type": "table", "data": summary}])
                
                # Ask LLM to summarize this
                user_prompt = f"Here is the statistical summary of the data:\n{json.dumps(summary, indent=2)}\n\nProvide 2-3 key insights based on this."
                
                try:
                    narrative = await provider.generate(
                        system_prompt="You are an expert Data Analyst.",
                        user_prompt=user_prompt
                    )
                    add_cell("markdown", f"**Insight**: {narrative}")
                except Exception as e:
                    logger.error(f"LLM insight generation failed: {e}")
                    narrative = "Could not generate AI narrative automatically, but statistical output is available in the notebook cell above."
                    add_cell("markdown", f"**Insight**: {narrative}")

                insight = GeneratedInsight(
                    id=str(uuid.uuid4()),
                    session_id=session_id,
                    type="summary",
                    title="Statistical Overview",
                    description=narrative,
                    data=summary,
                    confidence=0.9,
                    priority=1
                )
                db.add(insight)
                insights.append(insight)
            else:
                add_cell("markdown", "No numeric columns found for statistical summary.")

            # 2. Generate Automated Charts
            charts = generate_summary_charts(df)
            for i, chart in enumerate(charts):
                chart_title = chart.get("layout", {}).get("title", {}).get("text", f"Analysis Chart {i+1}")
                insight = GeneratedInsight(
                    id=str(uuid.uuid4()),
                    session_id=session_id,
                    type="chart",
                    title=chart_title,
                    chart_spec=chart,
                    priority=2
                )
                db.add(insight)
                insights.append(insight)
                
                add_cell("chart", f"Building: {chart_title}", [{"output_type": "chart", "data": chart}])
            
            db.commit()
            return insights

        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            add_cell("error", str(e), status="error")
            db.commit()
            raise e

analyzer = DataAnalyzer()

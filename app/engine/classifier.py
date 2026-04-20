import pandas as pd
import json
import logging
from typing import Optional
from ..providers.registry import get_provider, ProviderType
from ..schemas.upload import ClassificationResult
from ..utils.prompts import CLASSIFICATION_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

class DataClassifier:
    def __init__(self, provider_type: ProviderType = ProviderType.LOCAL):
        self.provider = get_provider(provider_type)

    async def classify(self, df: pd.DataFrame) -> ClassificationResult:
        """
        Takes a DataFrame, extracts a sample and stats, and uses the LLM 
        to classify the dataset.
        """
        # 1. Prepare metadata
        sample = df.head(20).to_json(orient="records")
        stats = {
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.apply(lambda x: str(x)).to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "unique_counts": df.nunique().to_dict(),
            "total_rows": len(df),
            "total_cols": len(df.columns)
        }

        user_prompt = f"""
        DATASET METADATA:
        {json.dumps(stats, indent=2)}

        DATA SAMPLE (FIRST 20 ROWS):
        {sample}
        """

        try:
            # 2. Call LLM
            response_text = await self.provider.generate(
                system_prompt=CLASSIFICATION_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                json_mode=True
            )

            # 3. Parse JSON
            # Sometimes LLMs wrap in ```json ... ```
            clean_text = response_text.strip()
            if clean_text.startswith("```"):
                clean_text = clean_text.split("```")[1]
                if clean_text.startswith("json"):
                    clean_text = clean_text[4:]
            
            data = json.loads(clean_text)
            return ClassificationResult(**data)
            
        except Exception as e:
            print(f"Classification Error: {e}")
            logger.error(f"Classification failed: {e}")
            # Fallback classification if LLM fails
            return self._get_fallback_classification(df)

    def _get_fallback_classification(self, df: pd.DataFrame) -> ClassificationResult:
        """Basic heuristic-based classification for reliability."""
        return ClassificationResult(
            data_type="tabular",
            domain="Unknown",
            domain_confidence=0.0,
            columns=[],
            quality_report={
                "missing_total": int(df.isnull().sum().sum()),
                "duplicates_count": int(df.duplicated().sum()),
                "outliers_detected": False,
                "quality_score": 50.0
            },
            recommended_pipeline=[],
            suggested_analyses=["Exploratory Data Analysis"],
            executive_summary="Basic tabular dataset uploaded."
        )

data_classifier = DataClassifier()

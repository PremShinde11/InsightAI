import pandas as pd
import json
import logging
from typing import Dict, Any, List, Tuple
from ..schemas.upload import ClassificationResult, PipelineStep
from ..models.pipeline import PipelineRun
from ..models.notebook import NotebookCell
from sqlalchemy.orm import Session
import uuid
import json

logger = logging.getLogger(__name__)

class DataPreprocessor:
    def __init__(self):
        pass

    async def merge_dataframes(
        self, 
        dataframes: List[pd.DataFrame], 
        strategy: str = "concat"
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Merge multiple dataframes using specified strategy.
        
        Args:
            dataframes: List of pandas DataFrames to merge
            strategy: "concat" (default) or "join"
            
        Returns:
            Tuple of (merged_df, merge_metadata)
        """
        if not dataframes:
            raise ValueError("No dataframes provided to merge")
        
        if len(dataframes) == 1:
            return dataframes[0], {
                "strategy": strategy,
                "num_files": 1,
                "rows": len(dataframes[0]),
                "cols": len(dataframes[0].columns)
            }
        
        try:
            if strategy == "concat":
                # Concatenate by rows (default)
                merged_df = pd.concat(dataframes, axis=0, ignore_index=True)
                metadata = {
                    "strategy": "concat",
                    "num_files": len(dataframes),
                    "rows": len(merged_df),
                    "cols": len(merged_df.columns),
                    "original_row_counts": [len(df) for df in dataframes],
                    "column_union": sorted(set().union(*[set(df.columns) for df in dataframes]))
                }
                return merged_df, metadata
            
            elif strategy == "join":
                # Join by common columns (future enhancement)
                # For now, just do outer join on index
                merged_df = dataframes[0]
                for df in dataframes[1:]:
                    merged_df = pd.merge(merged_df, df, left_index=True, right_index=True, how='outer')
                
                metadata = {
                    "strategy": "join",
                    "num_files": len(dataframes),
                    "rows": len(merged_df),
                    "cols": len(merged_df.columns),
                    "original_row_counts": [len(df) for df in dataframes],
                    "column_union": sorted(set().union(*[set(df.columns) for df in dataframes]))
                }
                return merged_df, metadata
            
            else:
                raise ValueError(f"Unknown merge strategy: {strategy}")
        
        except Exception as e:
            logger.error(f"Failed to merge dataframes: {e}")
            raise

    async def run_pipeline(
        self, 
        df: pd.DataFrame, 
        classification: ClassificationResult,
        session_id: str,
        db: Session
    ) -> Tuple[pd.DataFrame, PipelineRun]:
        """
        Executes recommended preprocessing steps.
        Logs to PipelineRun audit table and creating Notebook cells.
        """
        logger.info(f"Running preprocessing pipeline for session {session_id}")
        
        steps_taken = []
        original_shape = df.shape
        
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

        add_cell("markdown", "## Data Preprocessing Pipeline\nStarting automated cleaning and preparation...")
        
        try:
            # 1. Drop Empty Rows
            initial_len = len(df)
            df = df.dropna(how='all')
            if len(df) < initial_len:
                reason = f"Removed {initial_len - len(df)} completely empty rows"
                steps_taken.append({
                    "name": "Drop Empty Rows",
                    "reason": reason,
                    "details": reason
                })
                add_cell("code", "df = df.dropna(how='all')", [{"output_type": "text", "data": reason}])

            # 2. Drop Sparse Columns
            missing_pct = df.isnull().mean()
            cols_to_drop = missing_pct[missing_pct > 0.9].index.tolist()
            if cols_to_drop:
                df = df.drop(columns=cols_to_drop)
                reason = f"Dropped {len(cols_to_drop)} sparse columns (>90% missing): {cols_to_drop}"
                steps_taken.append({
                    "name": "Drop Sparse Columns",
                    "reason": "Removed columns with >90% missing values",
                    "details": reason
                })
                add_cell("code", f"df = df.drop(columns={cols_to_drop})", [{"output_type": "text", "data": reason}])

            # 3. Final Summary Cell
            add_cell("markdown", f"Preprocessing complete. Initial shape: {original_shape}, Final shape: {df.shape}")

            pipeline_run = PipelineRun(
                id=str(uuid.uuid4()),
                session_id=session_id,
                steps=json.dumps(steps_taken),
                input_shape=str(original_shape),
                output_shape=str(df.shape),
                status="success"
            )
            
            db.add(pipeline_run)
            db.commit()
            return df, pipeline_run
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            add_cell("error", str(e), status="error")
            pipeline_run = PipelineRun(
                id=str(uuid.uuid4()),
                session_id=session_id,
                steps=json.dumps(steps_taken),
                input_shape=str(original_shape),
                output_shape=str(df.shape),
                status="failed",
                error=str(e)
            )
            db.add(pipeline_run)
            db.commit()
            raise e

preprocessor = DataPreprocessor()

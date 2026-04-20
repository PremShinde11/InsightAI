import sys
import io
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import json
import logging
from typing import Any, Dict, Tuple, Optional
import traceback

logger = logging.getLogger(__name__)

class CodeSandbox:
    """
    Executes Python code for data analysis in a controlled environment.
    Designed to handle pandas operations and Plotly chart generation.
    """
    
    def execute(self, code: str, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Executes the provided code with the given DataFrame.
        Returns a dictionary containing outputs, results, and charts.
        """
        # Capture stdout
        stdout_capture = io.StringIO()
        original_stdout = sys.stdout
        sys.stdout = stdout_capture
        
        # Prepare protected globals
        # Note: We allow pandas, numpy and plotly as they are core to the platform.
        # For a truly production hardened multi-tenant system, this would run in a Docker container.
        safe_env = {
            "pd": pd,
            "np": np,
            "px": px,
            "go": go,
            "df": df,
            "__builtins__": __builtins__,
        }
        
        result = {
            "success": False,
            "stdout": "",
            "error": None,
            "chart_spec": None,
            "data_summary": None
        }
        
        try:
            # Execute the code
            # We use exec but we could also use a separate process for better isolation
            exec(code, safe_env)
            
            # Check for a 'fig' or 'chart' variable for Plotly
            fig = safe_env.get('fig') or safe_env.get('chart')
            if fig and hasattr(fig, 'to_json'):
                result["chart_spec"] = json.loads(fig.to_json())
            
            # Check for a 'result' variable for data summary
            data_res = safe_env.get('result')
            if data_res is not None:
                if isinstance(data_res, pd.DataFrame):
                    result["data_summary"] = data_res.head(10).to_dict(orient="records")
                else:
                    result["data_summary"] = str(data_res)
            
            result["success"] = True
            
        except Exception as e:
            logger.error(f"Sandbox execution error: {e}")
            result["error"] = traceback.format_exc()
            result["success"] = False
        finally:
            sys.stdout = original_stdout
            result["stdout"] = stdout_capture.getvalue()
            
        return result

sandbox = CodeSandbox()

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import json
from typing import Any, Dict, List, Optional

def generate_summary_charts(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Generates a list of Plotly chart specs for the dashboard."""
    charts = []
    
    # 1. Distribution of numeric columns (histogram)
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    if numeric_cols:
        col = numeric_cols[0]
        fig = px.histogram(df, x=col, title=f"Distribution of {col}", 
                           template="plotly_dark", color_discrete_sequence=['#4169E1'])
        charts.append(json.loads(fig.to_json()))
        
    # 2. Correlation heatmap
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr()
        fig = px.imshow(corr, text_auto=True, title="Correlation Matrix",
                        aspect="auto", template="plotly_dark", color_continuous_scale="RdBu_r")
        charts.append(json.loads(fig.to_json()))
        
    return charts

def build_custom_chart(df: pd.DataFrame, chart_type: str, x: str, y: str = None, color: str = None) -> Dict[str, Any]:
    """Builds a custom Plotly chart based on user request."""
    if chart_type == "scatter":
        fig = px.scatter(df, x=x, y=y, color=color, template="plotly_dark")
    elif chart_type == "bar":
        fig = px.bar(df, x=x, y=y, color=color, template="plotly_dark")
    elif chart_type == "line":
        fig = px.line(df, x=x, y=y, color=color, template="plotly_dark")
    else:
        fig = px.histogram(df, x=x, template="plotly_dark")
        
    return json.loads(fig.to_json())

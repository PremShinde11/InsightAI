# PrivateAnalytics - Workflow & Quick Reference

## Project Quick Start

### Prerequisites
```bash
# 1. Start LM Studio (or skip for Gemini-only mode)
#    - Open LM Studio → Local Server → Load Qwen2.5-7B → Start Server (port 1234)

# 2. Clone/enter project
cd analytics-api

# 3. Create virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Configure environment
cp .env.example .env
# Edit .env and set LLM endpoints and API keys
```

### Running the Application

**Terminal 1: Start API Server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
→ Open http://localhost:8000/docs for interactive Swagger UI

**Terminal 2: Start Frontend (Optional)**
```bash
cd frontend
npm install
npm run dev        # Port 3000
```

**Terminal 3: Monitor Logs**
```bash
tail -f app.log
```

---

## Typical User Workflows

### Workflow 1: Quick Statistical Summary
```
1. User uploads CSV via /api/v1/analytics/upload
   ↓
2. API calls preprocessing.compute_summary(df)
   - Computes: mean, std, quartiles, missing values, correlations
   ↓
3. Results cached and returned to frontend
   ↓
4. User sees summary stats dashboard
```

### Workflow 2: Generate Insights with LLM
```
1. User clicks "Analyze" on dataset
   ↓
2. API calls orchestrator.profile_dataframe(df)
   - Extracts data characteristics
   ↓
3. Orchestrator uses LLM router to determine best module
   - LLM receives: dataset profile + user query
   - Decides: "This looks like time series → use time_series module"
   ↓
4. Module runs analysis:
   - time_series.run_time_series_analysis()
   - Returns: forecasts, seasonality, trends
   ↓
5. LLM generates narrative from results
   - Prompt: "These are the time series metrics... explain them"
   ↓
6. Results + narrative returned to frontend
```

### Workflow 3: Anomaly Detection Report
```
1. User requests anomalies for specific column
   ↓
2. API calls anomaly.run_anomaly_analysis(df, target_columns)
   - Z-score detection
   - IQR detection
   - Isolation Forest
   ↓
3. Charts service visualizes anomalies
   - Scatter plot with highlighted outliers
   ↓
4. LLM generates narrative:
   - How many anomalies found
   - Severity assessment
   - Business implications
   ↓
5. Full report (metrics + charts + narrative) returned
```

### Workflow 4: Compare Two Datasets
```
1. User uploads dataset A, then dataset B
   ↓
2. Orchestrator routes to compare.run_compare_analysis()
   - Statistical tests (t-test, chi-square)
   - Distribution comparisons
   - Delta analysis (row counts, column changes)
   ↓
3. LLM explains differences:
   - "Dataset B has 15% higher mean values"
   - "New columns: revenue, profit"
   ↓
4. Visualizations showing side-by-side comparisons
```

---

## Architecture Decision Tree

```
                    ┌─ User Request ─┐
                    │  (CSV uploaded) │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  Load & Profile │ ← preprocessing.load_dataframe()
                    │  (Pandas)       │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ Smart Routing   │ ← orchestrator.profile_dataframe()
                    │ (LLM-based)     │ ← router_prompt.py
                    └─────┬─────┬────┘
                          │     │
         ┌────────────────┼─────┼────────────────┐
         │                │     │                │
         ▼                ▼     ▼                ▼
    ┌────────────┐  ┌──────────────┐  ┌─────────────────┐
    │ Tabular    │  │ Time Series  │  │ Anomaly         │
    │ Module     │  │ Module       │  │ Detection       │
    │            │  │              │  │                 │
    │ Describe   │  │ Forecast     │  │ Z-score / IQR   │
    │ Correlate  │  │ Decompose    │  │ Isolation Forest│
    │ Top Values │  │ Seasonality  │  │                 │
    └────┬───────┘  └──────┬───────┘  └────────┬────────┘
         │                 │                  │
         └─────────────────┼──────────────────┘
                           │
                    ┌──────▼──────┐
                    │  Generate   │ ← llm_router.generate()
                    │  Narrative  │ ← llm_client.generate()
                    │  (LLM)      │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │ Format &    │ ← schemas.AnalysisResult
                    │ Return JSON │
                    └──────┬──────┘
                           │
                    ┌──────▼──────────┐
                    │ Frontend        │
                    │ Display Results │
                    └─────────────────┘
```

---

## Common Tasks & Code Locations

| Task | File | Function |
|------|------|----------|
| Load CSV data | `app/services/preprocessing.py` | `load_dataframe()` |
| Compute statistics | `app/services/preprocessing.py` | `compute_summary()` |
| Route to analysis module | `app/core/orchestrator.py` | `route_request()` |
| Detect anomalies | `app/modules/anomaly.py` | `run_anomaly_analysis()` |
| Generate charts | `app/services/charts.py` | `generate_chart()` |
| Call LLM | `app/core/llm_client.py` | `generate()` |
| Store dataset | `app/utils/io.py` | `store_dataframe()` |
| Export results | `app/utils/export.py` | `export_to_*()` |
| Profile dataset | `app/core/profiler.py` | `profile_dataframe()` |
| Time series forecast | `app/modules/time_series.py` | `run_time_series_analysis()` |
| Cluster data | `app/modules/clustering.py` | `run_clustering_analysis()` |
| NLP analysis | `app/modules/nlp.py` | `run_nlp_analysis()` |
| Compare datasets | `app/modules/compare.py` | `run_compare_analysis()` |

---

## Data Flow: Step-by-Step

### Request: POST /api/v1/insights/analyze

```python
# 1. Router receives request
@router.post("/analyze")
async def analyze(request: AnalysisRequest):
    
    # 2. Load dataset from session storage
    df = get_dataframe(request.session_id)
    
    # 3. Profile the dataset
    profile = profile_dataframe(df)
    
    # 4. Route to appropriate module using LLM
    module_name = route_request(df, request.query, profile)
    
    # 5. Execute module analysis
    module_func = MODULE_MAP[module_name]
    metrics, artifacts, warnings = module_func(df, request.parameters)
    
    # 6. Generate LLM narrative
    narrative = llm_client.generate(
        prompt=f"Explain these metrics: {metrics}",
        context=profile
    )
    
    # 7. Format and return response
    return {
        "module": module_name,
        "metrics": metrics,
        "artifacts": artifacts,
        "narrative": narrative,
        "warnings": warnings
    }
```

---

## Module Execution Pattern

All analysis modules follow this signature:

```python
def run_<module>_analysis(
    df: pd.DataFrame,
    decision: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
    """
    Args:
        df: Input DataFrame
        decision: Analysis parameters (target_columns, thresholds, etc.)
    
    Returns:
        (metrics, artifacts, warnings)
        - metrics: Statistical results (dict)
        - artifacts: Generated objects (charts, tables)
        - warnings: Data quality issues (list)
    """
```

### Example: Tabular Module
```python
def run_tabular_analysis(df, decision):
    metrics = {
        "row_count": len(df),
        "column_count": len(df.columns),
        "missing_values": df.isnull().sum().to_dict(),
        "numeric_summary": df.describe().to_dict(),
        "correlation_matrix": df.corr().to_dict()
    }
    
    artifacts = {
        "correlation_heatmap": generate_heatmap(df.corr())
    }
    
    warnings = []
    if df.isnull().sum().sum() > 0:
        warnings.append("Data contains missing values")
    
    return metrics, artifacts, warnings
```

---

## LLM Integration Points

### 1. Smart Routing
**File**: `app/core/router_prompt.py`
```python
ROUTER_SYSTEM_PROMPT = """You are an expert data analyst.
Given a dataset profile and user query, select the best analysis module.
Respond with ONLY the module name: tabular, time_series, anomaly, clustering, nlp, compare
"""
```

### 2. Narrative Generation
**File**: `app/services/llm_router.py`
```python
def generate_narrative(metrics, dataset_profile):
    prompt = f"""
    Dataset: {dataset_profile}
    Analysis Results: {metrics}
    
    Provide a 2-3 sentence insight about these results.
    Be specific and actionable.
    """
    return llm_client.generate(prompt)
```

### 3. Vision Analysis
**File**: `app/routers/vision.py`
```python
# Analyze chart images using multimodal LLM
result = llm_client.vision_analyze(
    image=chart_image,
    prompt="What patterns do you see in this chart?"
)
```

---

## Performance Optimization Tips

### 1. Caching
```python
# Store results to avoid recomputation
from app.utils.io import store_result
store_result(session_id, analysis_key, results)
```

### 2. Data Sampling for Large Datasets
```python
# Analyze subset for speed
if len(df) > 100000:
    df_sample = df.sample(frac=0.1)
    results = run_analysis(df_sample)
```

### 3. Parallel Module Execution
```python
# Use async for multiple analyses
import asyncio
results = await asyncio.gather(
    run_analysis_1(df),
    run_analysis_2(df),
    run_analysis_3(df)
)
```

### 4. LLM Streaming
```python
# Stream LLM output for better UX
for chunk in llm_client.generate_stream(prompt):
    yield chunk  # Send to frontend incrementally
```

---

## Troubleshooting Guide

| Issue | Solution |
|-------|----------|
| **LLM connection refused** | Ensure LM Studio running on port 1234: `curl http://localhost:1234/v1/models` |
| **File upload fails** | Check `MAX_UPLOAD_SIZE_MB` in `.env`, ensure file is CSV/JSON |
| **Module not found** | Verify module in `MODULE_MAP` (orchestrator.py), check file exists |
| **Memory error on large dataset** | Use preprocessing sample, increase system RAM, or chunk analysis |
| **CORS errors from frontend** | Set `ALLOWED_ORIGINS` in `.env` to include frontend origin |
| **Slow LLM responses** | Use smaller model, increase `LM_STUDIO_TIMEOUT`, reduce prompt length |
| **NaN in chart output** | Handle with `_json_safe()` function, check for inf/nan values |
| **Notebook kernel crash** | Restart kernel: `kernel.restart()` in notebook_kernel.py |

---

## Testing

### Unit Tests
```bash
pytest tests/test_api.py -v
```

### Integration Test
```bash
# Test full pipeline
python -c "
from app.core.orchestrator import AnalysisOrchestrator
import pandas as pd

df = pd.read_csv('data/sample.csv')
orch = AnalysisOrchestrator()
result = orch.run_analysis(df, 'What patterns do you see?')
print(result)
"
```

### Load Testing
```bash
# Test API under load
ab -n 100 -c 10 http://localhost:8000/api/v1/analytics/upload
```

---

## Deployment Checklist

- [ ] Set environment variables in `.env`
- [ ] Configure LLM endpoints (LM Studio or Gemini)
- [ ] Set `ALLOWED_ORIGINS` for CORS
- [ ] Configure `MAX_UPLOAD_SIZE_MB`
- [ ] Set up data directory permissions
- [ ] Run tests: `pytest tests/`
- [ ] Start API: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- [ ] Start frontend: `npm run build && serve -s dist`
- [ ] Configure reverse proxy (nginx) for production
- [ ] Set up SSL/TLS certificates
- [ ] Enable logging and monitoring
- [ ] Set up automated backups
- [ ] Create user documentation

---

## Useful Commands

```bash
# Start development server
uvicorn app.main:app --reload --port 8000

# Format code
black app/ frontend/src

# Run linter
flake8 app/

# Type checking
mypy app/

# View API docs
open http://localhost:8000/docs

# Check running processes
lsof -i :8000          # API port
lsof -i :3000          # Frontend port
lsof -i :1234          # LM Studio port

# Kill process on port
kill $(lsof -t -i:8000)

# View logs
tail -f app.log

# Database migrations (if using DB)
alembic upgrade head

# Build frontend for production
cd frontend && npm run build
```


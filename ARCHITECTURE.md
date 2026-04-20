# PrivateAnalytics API - Architecture Documentation

## Project Overview

**PrivateAnalytics API** is a privacy-first, self-hosted data analytics platform that combines statistical analysis, machine learning, and local LLM inference to generate actionable insights from CSV/JSON datasets without sending data to cloud providers.

**Key Principles:**
- 🔒 **Zero Data Egress**: All processing happens locally
- ⚡ **Fast**: Pandas-powered statistical analysis
- 🧠 **Intelligent**: LLM-generated narratives and insights
- 🎨 **Visual**: Automatic chart generation and analysis
- 🔧 **Extensible**: Modular architecture for custom analysis

---

## High-Level Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                     CLIENT LAYER (Browser)                     │
│                  Vue/React Frontend (port 3000)                │
└─────────────────────────┬──────────────────────────────────────┘
                          │ HTTP(S)
┌─────────────────────────▼──────────────────────────────────────┐
│                      API LAYER (FastAPI)                       │
│                    Port 8000 (uvicorn)                         │
│                                                                │
│  Routes:                                                       │
│  ├─ /api/v1/analytics    → Statistical summaries              │
│  ├─ /api/v1/insights     → LLM-generated insights             │
│  ├─ /api/v1/anomalies    → Outlier detection                  │
│  ├─ /api/v1/charts       → Chart generation                   │
│  ├─ /api/v1/reports      → Structured business reports        │
│  ├─ /api/v1/vision       → Chart/image analysis               │
│  └─ /api/v1/notebook     → Jupyter integration                │
└──────┬──────────────────────────┬──────────────────────────────┘
       │                          │
       ▼                          ▼
┌──────────────────┐    ┌──────────────────────────────┐
│ CORE LAYER       │    │  SERVICE LAYER              │
│                  │    │                              │
│ • Orchestrator   │    │ • LLM Providers:            │
│ • LLM Client     │    │   - LM Studio (local)       │
│ • Profiler       │    │   - Gemini (Google)         │
│ • Schemas        │    │ • Preprocessing             │
│ • Router Prompt  │    │ • Chart Generation          │
│                  │    │ • Notebook Integration      │
└────────┬─────────┘    │ • Notebook Kernel           │
         │              │ • Export/IO                 │
         │              └──────────┬───────────────────┘
         │                         │
         └──────────┬──────────────┘
                    │
                    ▼
        ┌─────────────────────────────┐
        │    ANALYSIS MODULES         │
        │                             │
        │ • Tabular (descriptive)    │
        │ • Time Series (forecasting)│
        │ • Anomaly (outliers)       │
        │ • Clustering               │
        │ • NLP (text analysis)      │
        │ • Compare (datasets)       │
        └──────────┬──────────────────┘
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
    ┌─────────┐          ┌──────────┐
    │ Pandas  │          │ NumPy /  │
    │ DataFrames         │ Scikit-  │
    │         │          │ Learn    │
    └─────────┘          └──────────┘
```

---

## Component Breakdown

### 1. **API Layer** (`app/routers/`)
FastAPI route handlers exposing analytics capabilities as REST endpoints.

| Router | Purpose | Key Endpoints |
|--------|---------|--------------|
| `analytics.py` | Statistical summaries | `/upload`, `/describe` |
| `insights.py` | LLM-generated insights | `/analyze`, `/narrative` |
| `anomalies.py` | Outlier detection | `/detect`, `/report` |
| `charts.py` | Chart generation | `/recommend`, `/render` |
| `reports.py` | Structured reports | `/generate`, `/export` |
| `vision.py` | Image/chart analysis | `/analyze-image`, `/describe-chart` |
| `notebook.py` | Jupyter integration | `/execute`, `/export-notebook` |

**Data Flow:**
1. Client submits request with dataset reference
2. Router loads dataset via `utils/io.py`
3. Router calls appropriate service/module
4. Response is formatted and returned to client

---

### 2. **Core Orchestration** (`app/core/`)

#### `orchestrator.py` - Analysis Routing Engine
- **Purpose**: LLM-based intelligent routing to analysis modules
- **Key Functions**:
  - `profile_dataframe()`: Extracts dataset characteristics
  - `route_request()`: Uses LLM to determine best analysis module
  - `run_analysis()`: Executes selected module with user parameters
  - `consolidate_results()`: Combines module outputs + LLM narrative

#### `llm_client.py` - LLM Communication
- **Purpose**: Unified interface for local/cloud LLMs
- **Supports**:
  - LM Studio (local, OpenAI-compatible API)
  - Google Gemini (cloud)
- **Methods**:
  - `generate()`: Text generation with streaming
  - `vision_analyze()`: Multimodal analysis (Qwen VL)

#### `profiler.py` - Dataset Profiling
- **Purpose**: Extract statistical metadata
- **Outputs**:
  - Column types (numeric, categorical, temporal, text)
  - Distribution summaries
  - Missing value patterns
  - Correlation structures

#### `router_prompt.py` - Routing Prompts
- LLM system prompt for intelligent module selection
- Task-to-module mapping

#### `schemas.py` - Data Models
- Pydantic schemas for type validation
- `DatasetProfile`, `AnalysisResult`, `RoutingDecision`

---

### 3. **Services** (`app/services/`)
Reusable business logic components.

| Service | Purpose |
|---------|---------|
| `llm_router.py` | Abstraction over LM Studio & Gemini |
| `lm_studio.py` | LM Studio OpenAI-compatible client |
| `gemini.py` | Google Gemini API wrapper |
| `preprocessing.py` | Data loading, cleaning, summary stats |
| `charts.py` | Matplotlib/Seaborn chart generation |
| `notebook_data.py` | Export datasets to notebook paths |
| `notebook_kernel.py` | Jupyter kernel lifecycle management |

---

### 4. **Analysis Modules** (`app/modules/`)
Specialized analysis algorithms.

| Module | Analysis Type | Methods | Output |
|--------|---------------|---------|--------|
| `tabular.py` | Descriptive statistics | Mean, std, correlation, top values | Summary stats, correlations |
| `time_series.py` | Forecasting & trends | Decomposition, ARIMA, exponential smoothing | Forecasts, seasonality |
| `anomaly.py` | Outlier detection | Z-score, IQR, Isolation Forest | Anomaly flags, severity |
| `clustering.py` | Grouping patterns | K-means, DBSCAN, hierarchical | Cluster assignments, silhouette |
| `nlp.py` | Text analysis | TF-IDF, sentiment, topic modeling | Keywords, sentiment, topics |
| `compare.py` | Dataset comparison | Statistical tests, delta analysis | Differences, significance |

**Module Signature:**
```python
def run_<module>_analysis(
    df: pd.DataFrame,
    decision: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
    """
    Returns: (metrics, artifacts, warnings)
    """
```

---

### 5. **Utilities** (`app/utils/`)

| Utility | Purpose |
|---------|---------|
| `io.py` | File I/O, session management (upload/retrieve datasets) |
| `helpers.py` | Common helpers (format detection, file validation) |
| `export.py` | Export results to PDF, JSON, CSV, Excel |
| `prompts.py` | LLM prompt templates |

---

### 6. **Visualization** (`app/viz/`)
Chart and dashboard generation.

| Component | Purpose |
|-----------|---------|
| `charts.py` | Matplotlib/Seaborn chart builders |

---

### 7. **Frontend** (`frontend/`)
Vue/React-based web interface.

| Component | Purpose |
|-----------|---------|
| `NotebookViewer.jsx` | Display Jupyter notebooks |
| `api.js` | HTTP client for backend |
| `App.jsx` | Main application shell |

**Technology Stack:**
- Vite (build tool)
- Tailwind CSS (styling)
- Vue/React components

---

## Data Flow Diagrams

### Upload & Analysis Flow

```
User Uploads CSV
      ↓
[API] /api/v1/analytics/upload
      ↓
[Router] analytics.py → upload_and_analyze()
      ↓
[Service] preprocessing.load_dataframe()
      ↓
[Service] preprocessing.compute_summary()
      ↓
[Response] AnalyticsResponse (stats, correlations, etc.)
      ↓
[Frontend] Display summary
```

### Insights Generation Flow

```
User Requests Insights
      ↓
[API] /api/v1/insights/analyze
      ↓
[Router] insights.py
      ↓
[Core] orchestrator.profile_dataframe()
      ↓
[Core] orchestrator.route_request()  ← LLM decides module
      ↓
[Modules] run_<selected>_analysis()
      ↓
[Service] llm_router.generate()  ← Narrative generation
      ↓
[Response] JSON (metrics + narrative)
      ↓
[Frontend] Display insights
```

### Anomaly Detection Flow

```
User Requests Anomalies
      ↓
[API] /api/v1/anomalies/detect
      ↓
[Router] anomalies.py
      ↓
[Core] orchestrator.run_analysis()
      ↓
[Module] anomaly.run_anomaly_analysis()
      ├─ Z-score outliers
      ├─ IQR outliers
      └─ Isolation Forest
      ↓
[Service] charts.generate_chart()  ← Visualize anomalies
      ↓
[Service] llm_router.generate()  ← LLM narrative
      ↓
[Response] Anomalies + charts + narrative
```

---

## Configuration

**Environment Variables** (`.env`):
```bash
# LM Studio (local LLM)
LM_STUDIO_BASE_URL=http://127.0.0.1:1234/v1
LM_STUDIO_MODEL=qwen2.5-7b-instruct
LM_STUDIO_TIMEOUT=120
LM_STUDIO_MAX_TOKENS=2048
LM_STUDIO_TEMPERATURE=0.3

# Gemini (optional, cloud LLM)
GEMINI_API_KEY=<your-api-key>
GEMINI_MODEL=gemini-2.5-flash

# API Settings
ALLOWED_ORIGINS=["*"]
MAX_UPLOAD_SIZE_MB=50

# Anomaly Detection
ANOMALY_Z_THRESHOLD=3.0
ANOMALY_IQR_MULTIPLIER=1.5
```

---

## Key Features

### ✅ Completed Features
- ✔️ CSV/JSON upload and parsing
- ✔️ Statistical summarization
- ✔️ Anomaly detection (Z-score, IQR, Isolation Forest)
- ✔️ Clustering analysis (K-means, DBSCAN)
- ✔️ Time series forecasting
- ✔️ NLP text analysis
- ✔️ Chart generation and visualization
- ✔️ LLM-generated narratives
- ✔️ Report generation (PDF, JSON, Excel)
- ✔️ Jupyter notebook integration
- ✔️ Local LLM via LM Studio
- ✔️ Cloud LLM via Gemini

### 🚀 Potential Enhancements
- Multi-dataset comparison workflows
- Real-time streaming analysis
- Advanced time series (Prophet, XGBoost)
- Causal inference analysis
- Custom model training endpoints
- Federated learning support
- Multi-language LLM prompts
- Advanced visualization library (Plotly, D3)

---

## Deployment

### Local Development
```bash
# Start LM Studio server (port 1234)
# In LM Studio app: Load model → Start Server

# Terminal 1: Start API
uvicorn app.main:app --reload --port 8000

# Terminal 2: Start Frontend
cd frontend && npm run dev
```

### Production
- Use Gunicorn/Uvicorn with multiple workers
- Host frontend on CDN or reverse proxy
- Use environment-specific `.env` files
- Configure HTTPS with certificates
- Set up monitoring (Prometheus, Grafana)

---

## Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Framework** | FastAPI | ≥0.111 |
| **Server** | Uvicorn | ≥0.30 |
| **Data Processing** | Pandas | ≥2.2 |
| **Numerical** | NumPy | ≥1.26 |
| **ML** | Scikit-learn | ≥1.3 |
| **Stats** | SciPy | ≥1.12 |
| **Visualization** | Matplotlib, Seaborn | ≥3.8, ≥0.13 |
| **Local LLM** | LM Studio | Latest |
| **Cloud LLM** | Google Gemini | ≥1.0 |
| **Frontend** | Vue/React, Vite | Latest |
| **Styling** | Tailwind CSS | Latest |
| **Database** | File-based (session store) | — |

---

## Security Considerations

1. **Data Privacy**: No data sent to external services by default (LM Studio is local)
2. **File Upload**: Limit file size, validate formats
3. **LLM Endpoints**: Validate API keys and endpoints
4. **CORS**: Configure allowed origins in production
5. **Rate Limiting**: Not implemented; consider adding for production
6. **Authentication**: Not implemented; add for multi-user scenarios

---

## Performance Metrics

- **Upload Processing**: <1s for typical datasets (1K-100K rows)
- **Statistical Analysis**: <2s (Pandas + NumPy)
- **LLM Inference**: 5-30s (depends on model and prompt length)
- **Chart Generation**: <1s (Matplotlib)
- **Total Request-Response**: 10-40s typical

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| LLM connection fails | Ensure LM Studio is running on port 1234 |
| File upload fails | Check `MAX_UPLOAD_SIZE_MB`, file format |
| Module not found | Ensure all dependencies installed (`pip install -r requirements.txt`) |
| CORS errors | Configure `ALLOWED_ORIGINS` in `.env` |
| Memory issues | Reduce `MAX_UPLOAD_SIZE_MB`, split large datasets |

---

## Future Roadmap

- [ ] Database backend (PostgreSQL/MongoDB)
- [ ] User authentication & multi-tenancy
- [ ] Advanced ML (auto-ML, hyperparameter tuning)
- [ ] Real-time streaming pipelines
- [ ] Webhook triggers for automated analysis
- [ ] Mobile app
- [ ] Plugin system for custom modules


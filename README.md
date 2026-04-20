# PrivateAnalytics API

> **100 % local · zero data egress · self-hosted**
> FastAPI + Pandas + LM Studio (Qwen) REST API for privacy-first data analytics.

---

## Overview

PrivateAnalytics API lets you analyse CSV/JSON datasets and generate natural-language insights, anomaly reports, and structured business reports — all without sending a single byte to a cloud provider.

| Layer | Technology |
|---|---|
| API framework | FastAPI (async, OpenAPI docs built-in) |
| Statistical preprocessing | Pandas + NumPy |
| Local LLM | LM Studio · Qwen 2.5-7B-Instruct (or any OpenAI-compatible model) |
| Vision / chart analysis | Qwen 2.5-VL or LLaVA (multimodal) |
| Runtime | Python 3.11+ |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    REST Client / Browser                │
└────────────────────────┬────────────────────────────────┘
                         │ HTTP
┌────────────────────────▼────────────────────────────────┐
│                    FastAPI (port 8000)                  │
│                                                         │
│  /api/v1/analytics   →  Pandas statistical summary      │
│  /api/v1/insights    →  LLM-generated insights          │
│  /api/v1/anomalies   →  Z-score / IQR + LLM narrative   │
│  /api/v1/reports     →  Full structured report          │
│  /api/v1/vision      →  Chart / image analysis          │
└──────────┬──────────────────────────┬───────────────────┘
           │ Pandas/NumPy             │ HTTP (OpenAI API)
┌──────────▼──────────┐   ┌───────────▼───────────────────┐
│  Dataset Processing │   │  LM Studio (port 1234)        │
│  CSV / JSON → DF    │   │  Qwen 2.5-7B / Qwen 2.5-VL   │
└─────────────────────┘   └───────────────────────────────┘
         Everything stays on YOUR machine
```

---

## Quick Start

### 1. Prerequisites

- Python 3.11+
- [LM Studio](https://lmstudio.ai/) installed and running
- Qwen 2.5-7B-Instruct loaded in LM Studio (for text)
- Qwen 2.5-VL (optional, for vision endpoint)

### 2. Start LM Studio

1. Open LM Studio → **Local Server** tab
2. Load **Qwen2.5-7B-Instruct** (or any GGUF model)
3. Click **Start Server** → confirm it listens on `http://localhost:1234`

### 3. Install & run the API

```bash
# Clone / enter project
cd analytics-api

# Create virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure (copy and edit as needed)
cp .env.example .env

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000/docs** for the interactive Swagger UI.

---

## Configuration (`.env`)

| Variable | Default | Description |
|---|---|---|
| `LM_STUDIO_BASE_URL` | `http://localhost:1234/v1` | LM Studio server URL |
| `LM_STUDIO_MODEL` | `qwen2.5-7b-instruct` | Model identifier (match LM Studio's ID) |
| `LM_STUDIO_TIMEOUT` | `120` | Seconds to wait for LLM response |
| `LM_STUDIO_MAX_TOKENS` | `2048` | Max tokens per LLM response |
| `LM_STUDIO_TEMPERATURE` | `0.3` | Sampling temperature (0 = deterministic) |
| `ALLOWED_ORIGINS` | `["*"]` | CORS origins |
| `MAX_UPLOAD_SIZE_MB` | `50` | Max file upload size |
| `ANOMALY_Z_THRESHOLD` | `3.0` | Z-score cutoff for anomaly detection |
| `ANOMALY_IQR_MULTIPLIER` | `1.5` | IQR fence multiplier |

---

## API Reference

### `POST /api/v1/analytics/upload`
Upload a CSV or JSON file. Returns full statistical preprocessing.

**Form fields**
- `file` – CSV or JSON dataset

**Response** – row/column counts, per-column stats (mean, std, quartiles, missing %), correlation matrix, duplicate count.

```bash
curl -X POST http://localhost:8000/api/v1/analytics/upload \
  -F "file=@sales_data.csv"
```

---

### `POST /api/v1/insights/generate`
Upload data → LLM-generated insights, key findings, and recommendations.

**Form fields**
- `file` – CSV or JSON
- `question` *(optional)* – natural-language question, e.g. `"Which region is underperforming?"`
- `focus_columns` *(optional)* – comma-separated column names

```bash
curl -X POST http://localhost:8000/api/v1/insights/generate \
  -F "file=@sales_data.csv" \
  -F "question=Which product category drives the most revenue?"
```

**Response**
```json
{
  "insight": "Revenue is heavily concentrated in the Electronics category...",
  "key_findings": ["Electronics accounts for 62% of total revenue", "..."],
  "recommendations": ["Expand the Electronics product line", "..."]
}
```

---

### `POST /api/v1/anomalies/detect`
Detect outliers in numeric columns + plain-English LLM explanation.

**Form fields**
- `file` – CSV or JSON
- `method` – `zscore` | `iqr` | `both` (default: `both`)
- `columns` *(optional)* – comma-separated column filter

```bash
curl -X POST http://localhost:8000/api/v1/anomalies/detect \
  -F "file=@sensor_readings.csv" \
  -F "method=both"
```

**Response**
```json
{
  "total_anomalies": 7,
  "anomalies_by_column": { "temperature": 4, "pressure": 3 },
  "anomaly_records": [
    { "row_index": 142, "column": "temperature", "value": 987.3,
      "method": "zscore", "score": 5.21 }
  ],
  "llm_summary": "Seven anomalies were found across two sensor columns..."
}
```

---

### `POST /api/v1/reports/generate`
Generate a full structured analytical report (executive summary + sections).

**Form fields**
- `file` – CSV or JSON
- `format` – `markdown` | `json` | `text` (default: `markdown`)
- `title` *(optional)* – report title

```bash
curl -X POST http://localhost:8000/api/v1/reports/generate \
  -F "file=@quarterly_data.csv" \
  -F "format=markdown" \
  -F "title=Q3 Sales Report"
```

---

### `POST /api/v1/vision/analyze`
Analyse a chart or dashboard screenshot using the local vision LLM.

**Form fields**
- `file` – PNG / JPEG / WebP / GIF image
- `question` *(optional)* – e.g. `"What is the dominant trend?"`

> Requires a **multimodal model** loaded in LM Studio (e.g. Qwen2.5-VL-7B-Instruct).

```bash
curl -X POST http://localhost:8000/api/v1/vision/analyze \
  -F "file=@revenue_chart.png" \
  -F "question=What trend does this chart show?"
```

**Response**
```json
{
  "chart_type": "line chart",
  "key_observations": ["Revenue grew 34% YoY in Q3", "Seasonal dip in January"],
  "data_story": "The chart shows a consistent upward revenue trajectory...",
  "analysis": "This is a line chart with time on the X-axis..."
}
```

---

## Running Tests

```bash
pytest tests/ -v
```

All 26 tests run offline — no LM Studio connection required for the test suite.

---

## Project Structure

```
analytics-api/
├── app/
│   ├── main.py              # FastAPI app & router registration
│   ├── config.py            # Settings (pydantic-settings, .env support)
│   ├── models/
│   │   └── schemas.py       # Pydantic request/response models
│   ├── routers/
│   │   ├── analytics.py     # Statistical preprocessing endpoint
│   │   ├── insights.py      # LLM insight generation
│   │   ├── anomalies.py     # Anomaly detection + LLM explanation
│   │   ├── reports.py       # Full report generation
│   │   └── vision.py        # Chart/image analysis (multimodal)
│   ├── services/
│   │   ├── lm_studio.py     # Async LM Studio client (text + vision)
│   │   ├── preprocessing.py # Pandas data loading & statistics
│   │   └── anomaly.py       # Z-score & IQR anomaly detection
│   └── utils/
│       ├── helpers.py       # File parsing, MIME detection, validators
│       └── prompts.py       # All LLM system prompts (centralized)
├── tests/
│   └── test_api.py          # 26 pytest tests (offline)
├── .env.example
├── requirements.txt
└── README.md
```

---

## Privacy & Security Notes

- **No external network calls** – the API only talks to your local LM Studio process.
- **No data persistence** – uploaded files are processed in-memory and discarded.
- **CORS** – defaults to `*` for development; lock down `ALLOWED_ORIGINS` in production.
- **Authentication** – not included by default; add FastAPI's `Security` / OAuth2 / API-key middleware for production deployments.

---

## Extending the API

### Add a new endpoint
1. Create `app/routers/my_feature.py`
2. Register in `app/main.py`: `app.include_router(my_feature.router, prefix="/api/v1/my-feature")`

### Swap the LLM
Edit `LM_STUDIO_MODEL` in `.env` — any model served by LM Studio (or any OpenAI-compatible server) works without code changes.

### Production deployment
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```
Add a reverse proxy (nginx / Caddy) and TLS for external access.

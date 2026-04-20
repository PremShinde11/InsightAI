# InsightAI

Privacy-first analytics workspace with a FastAPI backend, React frontend, local sandboxed code execution, notebook generation, and pluggable LLM providers (LM Studio + Gemini fallback).

## What This Repo Contains

- Backend API for upload, session lifecycle, analysis, dashboard, notebook, chat, and settings.
- Frontend app for upload, dashboard cards/charts, notebook view, and chat assistant.
- SQLite-backed persistence for sessions, generated insights, chat history, and notebook cells.
- Prompt and chart utilities used by the orchestration pipeline.

## Current Architecture (from code + Graphify)

Graphify highlights these core abstractions in this codebase:

- `AnalysisOrchestrator`
- `LMStudioClient`
- `LLMProvider` / provider registry
- `ClassificationResult`
- chart generation helpers (`generate_chart`, `generate_report`)

The request flow is:

1. Upload dataset (`/api/upload` or `/api/upload/multi`)
2. Start session analysis stream (`/api/sessions/{session_id}/analyze`)
3. View generated dashboard (`/api/dashboard/{session_id}`)
4. View notebook cells (`/api/notebook/{session_id}`)
5. Continue with conversational analysis (`/api/chat/{session_id}`)

## Tech Stack

- Backend: FastAPI, SQLAlchemy, Pydantic v2
- Data: pandas, numpy, scipy, scikit-learn, statsmodels
- LLM: LM Studio (local), Gemini (optional cloud fallback)
- Frontend: React + Vite + Tailwind + Plotly
- Storage: SQLite (`insight.db`) + CSV files in `data/`

## Quick Start

### 1. Backend setup

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend docs: http://localhost:8000/docs

### 2. Frontend setup

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

Frontend app: http://localhost:5173

## Environment Configuration

Main variables from `.env`:

- `LM_STUDIO_BASE_URL` (default `http://localhost:1234/v1`)
- `LM_STUDIO_MODEL`
- `LM_STUDIO_TIMEOUT`
- `LM_STUDIO_MAX_TOKENS`
- `LM_STUDIO_TEMPERATURE`
- `GEMINI_API_KEY` (optional)
- `GEMINI_MODEL`
- `GEMINI_MAX_TOKENS`
- `GEMINI_TEMPERATURE`
- `DATABASE_URL` (default `sqlite:///./insight.db`)
- `ALLOWED_ORIGINS`
- `MAX_UPLOAD_SIZE_MB`
- `ANOMALY_Z_THRESHOLD`
- `ANOMALY_IQR_MULTIPLIER`
- `SANDBOX_TIMEOUT_SECONDS`

## API Endpoints (Current)

All routes are currently mounted under `/api`.

### Health

- `GET /health`

### Upload

- `POST /api/upload`
  - Supports `file` and backward-compatible `files` form field.
- `POST /api/upload/multi`
  - Multi-file merge (`merge_strategy=concat|join`).

### Sessions

- `POST /api/sessions`
- `GET /api/sessions`
- `GET /api/sessions/{session_id}`
- `PUT /api/sessions/{session_id}`
- `DELETE /api/sessions/{session_id}`
- `POST /api/sessions/{session_id}/analyze`
  - Returns SSE progress stream.

### Chat

- `POST /api/chat/{session_id}`
- `POST /api/chat/{session_id}/cancel`

### Dashboard

- `GET /api/dashboard/{session_id}`
- `DELETE /api/insights/{insight_id}`
- `GET /api/dashboard/{session_id}/layout`
- `POST /api/dashboard/{session_id}/layout`

### Notebook

- `GET /api/notebook/{session_id}`

### Runtime Settings

- `GET /api/settings`
- `POST /api/settings/update`
- `POST /api/settings/validate`

## Project Structure (Latest)

```text
analytics-api/
├── app/
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── engine/
│   │   ├── analyzer.py
│   │   ├── chat_agent.py
│   │   ├── classifier.py
│   │   ├── orchestrator.py
│   │   ├── preprocessor.py
│   │   └── sandbox.py
│   ├── models/
│   │   ├── dashboard_layout.py
│   │   ├── insight.py
│   │   ├── message.py
│   │   ├── notebook.py
│   │   ├── pipeline.py
│   │   └── session.py
│   ├── providers/
│   │   ├── base.py
│   │   ├── connection_manager.py
│   │   ├── gemini.py
│   │   ├── lm_studio.py
│   │   └── registry.py
│   ├── routers/
│   │   ├── chat.py
│   │   ├── dashboard.py
│   │   ├── notebook.py
│   │   ├── sessions.py
│   │   ├── settings.py
│   │   └── upload.py
│   ├── schemas/
│   │   ├── chat.py
│   │   ├── dashboard.py
│   │   ├── notebook.py
│   │   ├── session.py
│   │   └── upload.py
│   └── utils/
│       ├── chart_builder.py
│       └── prompts.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   ├── lib/api.js
│   │   └── components/
│   │       ├── AIBlob.jsx
│   │       ├── ChatBlob.jsx
│   │       ├── ChatPanel.jsx
│   │       ├── DashboardView.jsx
│   │       ├── HistoryPanel.jsx
│   │       ├── Layout.jsx
│   │       ├── NotebookView.jsx
│   │       ├── PlotWrapper.jsx
│   │       ├── SettingsView.jsx
│   │       ├── Sidebar.jsx
│   │       ├── StatusBar.jsx
│   │       └── UploadView.jsx
│   └── package.json
├── data/
├── tests/
├── .env.example
├── README.md
└── requirements.txt
```

## Tests

Backend tests:

```bash
pytest tests -v
```

Frontend quality checks:

```bash
cd frontend
npm run lint
npm run build
```

## Notes

- `_archive/` is intentionally ignored and not part of active runtime code.
- Generated runtime files like `.env`, `insight.db`, session artifacts, and build outputs are ignored via `.gitignore`.
- For graph-based architecture inspection, use Graphify outputs under `graphify-out/` locally when available.

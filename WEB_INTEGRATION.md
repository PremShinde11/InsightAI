# Web Integration Guide - Jupyter Lab with Analytics API

This guide explains how to integrate Jupyter Lab (running on port 8888) with your web project (running on port 5173).

## Architecture Overview

```
┌─────────────────────────────────────────┐
│   Frontend (Vue/React)                  │
│   http://localhost:5173                 │
└────────────────┬────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
        ▼                 ▼
┌──────────────┐  ┌──────────────┐
│  API         │  │  Jupyter Lab │
│  (FastAPI)   │  │  (Web UI)    │
│  Port: 8000  │  │  Port: 8888  │
└──────────────┘  └──────────────┘
```

## Quick Start (Two Terminals)

### Terminal 1: Start Your Frontend + API
```bash
npm run dev -- --host 0.0.0.0 --port 5173
```

### Terminal 2: Start Jupyter Lab
```bash
.\start_jupyter.bat
# Or manually:
C:\Users\premy\pyOne\intel_ml\Scripts\Activate.bat
jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root
```

Both will run simultaneously. Access them at:
- **Frontend:** http://localhost:5173
- **Jupyter Lab:** http://localhost:8888 (like Google Colab)

## Integration Options

### Option 1: Embedded Iframe (Simplest)
Add an iframe to your Vue/React app to embed Jupyter Lab:

```html
<!-- In your web app -->
<div class="jupyter-container">
  <iframe 
    src="http://localhost:8888" 
    style="width: 100%; height: 100vh; border: none;">
  </iframe>
</div>
```

**Pros:** Simple, works immediately  
**Cons:** CORS may be an issue in production

### Option 2: Reverse Proxy (Recommended)
Use FastAPI to proxy requests to Jupyter Lab:

```python
# In your FastAPI app (app/main.py)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.proxy_headers import ProxyHeadersMiddleware
import httpx

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8888"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Proxy endpoint for Jupyter
@app.api_route("/jupyter/{path_name:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def jupyter_proxy(path_name: str, request: Request):
    """Proxy requests to Jupyter Lab"""
    async with httpx.AsyncClient() as client:
        url = f"http://localhost:8888/{path_name}"
        resp = await client.request(
            request.method,
            url,
            headers=request.headers,
            content=await request.body()
        )
        return resp
```

Then access Jupyter via: http://localhost:5173/jupyter

### Option 3: Docker Containerization (Production)
Create a Docker setup to run both services:

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app/ ./app/
COPY preprocessing_analysis.ipynb ./

# Expose ports
EXPOSE 8000 8888

# Run both services
CMD ["sh", "-c", "jupyter lab --ip=0.0.0.0 --port=8888 --no-browser & uvicorn app.main:app --host 0.0.0.0 --port 8000"]
```

## Environment Bridge

The Jupyter Lab and your API use the **same Python environment** (intel_ml), so:
- ✅ Data processed in Jupyter is instantly available to API
- ✅ Python packages available in both
- ✅ Share pickled models between Jupyter and FastAPI

## Access Patterns

### Locally (Development)
```
Frontend:   http://localhost:5173
API:        http://localhost:8000
Jupyter:    http://localhost:8888
```

### Network Access (Development on Network)
```
Frontend:   http://<your-ip>:5173
API:        http://<your-ip>:8000
Jupyter:    http://<your-ip>:8888
```

### Via Frontend Proxy
```
Frontend:   http://localhost:5173
API:        http://localhost:5173/api
Jupyter:    http://localhost:5173/jupyter
```

## Workflow Example

### Step 1: Develop in Jupyter Lab
1. Open http://localhost:8888
2. Use `preprocessing_analysis.ipynb` to explore data
3. Export cleaned dataset as CSV
4. Save model artifacts (pickle files)

### Step 2: Move to API
1. Import cleaned data in FastAPI endpoint
2. Load trained model from Jupyter export
3. Return predictions via API endpoint

### Step 3: Visualize in Frontend
1. Call API endpoints from Vue/React
2. Display results and charts
3. Send new data back to Jupyter for analysis

## File Structure After Setup

```
analytics-api/
├── app/
│   ├── main.py                 # FastAPI app
│   ├── config.py
│   └── ...
├── frontend/
│   ├── src/
│   └── ...
├── preprocessing_analysis.ipynb
├── start_jupyter.bat            # Start Jupyter
├── start_jupyter.ps1
├── JUPYTER_SETUP.md            # Jupyter instructions
├── WEB_INTEGRATION.md          # This file
└── .env.jupyter
```

## Environment Variables

Set these in `.env` or `.env.jupyter`:

```bash
JUPYTER_PORT=8888
JUPYTER_HOST=0.0.0.0
API_PORT=8000
FRONTEND_PORT=5173
```

Load in Python:
```python
from dotenv import load_dotenv
import os

load_dotenv('.env.jupyter')
jupyter_port = os.getenv('JUPYTER_PORT', 8888)
```

## Troubleshooting

**CORS Error when embedding Jupyter in iframe:**
```python
# Add to FastAPI app
from starlette.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Jupyter not accessible from frontend:**
1. Ensure Jupyter is running: `http://localhost:8888`
2. Check if firewall is blocking port 8888
3. Try using `--ip=0.0.0.0` when starting Jupyter

**Port already in use:**
```bash
# Find process using port 8888
netstat -ano | findstr :8888

# Kill it (replace PID)
taskkill /PID <PID> /F

# Or use different port
jupyter lab --port=8889
```

## Best Practices

1. ✅ Run Jupyter and API in separate terminals during development
2. ✅ Use the same environment for both (intel_ml)
3. ✅ Save cleaned data to CSV between Jupyter and API
4. ✅ Document your preprocessing steps in Jupyter notebooks
5. ✅ Version control your notebooks (.ipynb files)
6. ✅ Use nbstripout to avoid committing cell output

```bash
# Remove cell output before committing
pip install nbstripout
nbstripout preprocessing_analysis.ipynb
```

## Next Steps

1. **Now:** Open http://localhost:8888 and start preprocessing data
2. **Next:** Build API endpoints that use processed data
3. **Then:** Create frontend components to visualize results
4. **Finally:** Deploy as integrated stack (Docker recommended)

---

For more details, see JUPYTER_SETUP.md

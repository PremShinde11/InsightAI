# Integrated Jupyter Notebook with Local LLM Assistant

Your project now includes an embedded Jupyter-like notebook interface integrated directly into your web application, with local LLM (LM Studio) assistance for code generation and data analysis.

## Overview

```
┌─────────────────────────────────────────────────┐
│         Frontend (Vue.js)                       │
│     ┌──────────────────────────────────────┐   │
│     │   NotebookViewer.vue Component      │   │
│     │  - Interactive code cells           │   │
│     │  - AI Assistant sidebar             │   │
│     │  - Real-time execution              │   │
│     └──────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────┘
                       │
         HTTP API (JSON)
                       │
        ┌──────────────▼──────────────┐
        │   FastAPI Backend           │
        │  app/routers/notebook.py    │
        │                             │
        │  - /notebook/init           │
        │  - /notebook/execute        │
        │  - /notebook/suggest-code   │
        │  - /notebook/status         │
        └──────────────┬──────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
        ▼              ▼              ▼
   ┌─────────┐  ┌─────────────┐  ┌─────────┐
   │ Python  │  │ LM Studio   │  │Session  │
   │Kernel   │  │  (Local     │  │Memory   │
   │Executor │  │   LLM)      │  │         │
   └─────────┘  └─────────────┘  └─────────┘
```

## Features

✅ **Jupyter-like Interface** - Code cells with input/output display  
✅ **Real-time Execution** - Execute Python code with instant results  
✅ **LLM Assistant** - Local LM Studio for code suggestions  
✅ **Data Analysis Flow** - Quick actions for common tasks  
✅ **Syntax/Error Handling** - Full traceback on errors  
✅ **Session Persistence** - Variables maintained across cells  
✅ **Export Notebook** - Download execution history as JSON  

## Backend Architecture

### Files Added

**New Service:**
```
app/services/notebook_kernel.py - Jupyter kernel manager with LLM integration
```

**New Router:**
```
app/routers/notebook.py - API endpoints for notebook operations
```

**Frontend Component:**
```
frontend/src/components/NotebookViewer.vue - Interactive notebook UI
```

### API Endpoints

All endpoints under `/api/v1/notebook/`:

#### Initialize Kernel
```bash
POST /init
```
Initialize the Python kernel with common data science imports.

**Response:**
```json
{
  "status": "success",
  "message": "Kernel initialized with common libraries",
  "session_id": "2024-04-14T10:30:00.000000"
}
```

#### Execute Code Cell
```bash
POST /execute
```

**Request:**
```json
{
  "code": "import pandas as pd\ndf = pd.read_csv('data.csv')",
  "cell_id": "cell_123",
  "add_assistance": true
}
```

**Response:**
```json
{
  "cell_id": "cell_123",
  "status": "success",
  "output": "CSV file loaded successfully",
  "error": null,
  "assistance": "Good start! Consider checking for missing values with df.isnull().sum()",
  "execution_time": 0.234,
  "variables": {
    "df": "DataFrame (1000, 15)"
  }
}
```

#### Get Code Suggestions
```bash
POST /suggest-code
```

**Request:**
```json
{
  "task": "Load CSV file and display statistics",
  "analysis_type": "data_loading"
}
```

**Response:**
```json
{
  "status": "success",
  "suggestion": "import pandas as pd\ndf = pd.read_csv('data.csv')\nprint(df.describe())"
}
```

#### Get Kernel Status
```bash
GET /status
```

**Response:**
```json
{
  "status": "ready",
  "session_id": "2024-04-14T10:30:00.000000",
  "execution_count": 5,
  "llm_ready": true,
  "llm_model": "dolphin3.0-qwen2.5-3b"
}
```

#### Get Execution History
```bash
GET /history
```

**Response:**
```json
{
  "status": "success",
  "session_id": "2024-04-14T10:30:00.000000",
  "execution_count": 5,
  "history": [
    {
      "cell_id": "cell_1",
      "code": "...",
      "status": "success",
      "output": "...",
      "assistance": "..."
    }
  ]
}
```

#### Reset Kernel
```bash
POST /reset
```

Clears all variables and execution history.

### Quick Action Endpoints

```bash
POST /load-csv        # Get code to load CSV
POST /analyze-data    # Get code for exploratory analysis
POST /preprocess-data # Get code for preprocessing
```

## Frontend Integration

### Using the Notebook Component

1. **Import the component in your App.jsx:**

```jsx
import NotebookViewer from './components/NotebookViewer.vue'

export default {
  components: {
    NotebookViewer
  }
}
```

2. **Add to your template:**

```html
<template>
  <div>
    <NotebookViewer />
  </div>
</template>
```

3. **Make sure your frontend is running:**

```bash
npm run dev -- --host 0.0.0.0 --port 5173
```

4. **Open http://localhost:5173 and navigate to the notebook**

## Usage Workflow

### Step 1: Initialize
Click "Initialize" button to set up the kernel with imports:
- pandas, numpy
- matplotlib, seaborn
- scipy

### Step 2: Write & Execute Code
1. Write Python code in a cell
2. Press `Ctrl+Enter` or click "Run"
3. See output immediately
4. Get LLM suggestions automatically

### Step 3: Use AI Assistant
1. Describe what you want to do in natural language
2. Click "Suggest" or use quick actions
3. Review the suggested code
4. Click "Use This Code" to insert it

### Step 4: Analyze Data
1. **Load Data:** Click "📂 Load Data" for import code
2. **Explore:** Click "📊 Analyze" for EDA code
3. **Clean:** Click "🔧 Preprocess" for data cleaning code
4. **Visualize:** Click "📈 Visualize" for charts

## Example Workflows

### Workflow 1: Basic Data Analysis

```python
# Cell 1: Load data
import pandas as pd
df = pd.read_csv('global_financial_markets_2000_Now.csv')
print(df.head())
print(f"Shape: {df.shape}")

# Cell 2: Get statistics
print(df.describe())
print(f"Missing values:\n{df.isnull().sum()}")

# Cell 3: Basic visualization
import matplotlib.pyplot as plt
df.plot(figsize=(12, 6))
plt.show()
```

### Workflow 2: AI-Assisted Preprocessing

```
1. Type: "Normalize numerical columns and encode categorical variables"
2. Click "Suggest"
3. LLM generates preprocessing code using scikit-learn
4. Click "Use This Code"
5. Run the cell
6. Execution result + AI suggestions appear
```

### Workflow 3: Multi-Cell Pipeline

```
Cell 1: Load CSV
  ↓ (Run)
Cell 2: Check data quality (LLM suggests code)
  ↓ (Run + AI advice)
Cell 3: Clean data (LLM generates preprocessing)
  ↓ (Run + LLM suggests next step)
Cell 4: Visualize results
  ↓ (Export notebook)
Download execution as JSON
```

## Kernel Features

### Variable Tracking
After each execution, available variables are displayed:
- Variable names
- Data types and shapes
- Currently in scope for next cells

### Error Handling
- Full exception messages
- Traceback details (expandable)
- Suggestions for fixing common errors

### LLM Integration Points

1. **After Cell Execution**
   - Code is analyzed
   - Data quality observations provided
   - Next steps suggested

2. **Code Generation**
   - Type task description
   - LLM generates Python code
   - Can be directly executed

3. **Quick Actions**
   - Predefined prompts for common tasks
   - LLM provides context-aware code

## Configuration

### Backend Settings (app/config.py)

```python
# LM Studio Configuration
LM_STUDIO_BASE_URL: str = "http://127.0.0.1:1234/v1"
LM_STUDIO_MODEL: str = "dolphin3.0-qwen2.5-3b"
LM_STUDIO_TIMEOUT: int = 120
LM_STUDIO_MAX_TOKENS: int = 2048
LM_STUDIO_TEMPERATURE: float = 0.3
```

Change these to use different models or LM Studio instances.

### Pre-loaded Libraries

In `app/services/notebook_kernel.py`, initialization code includes:

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
```

Add more by editing the `initialize_kernel()` function.

## Advanced Usage

### Accessing from Jupyter Directly

```python
import requests

# Execute code through API
response = requests.post(
    'http://localhost:8000/api/v1/notebook/execute',
    json={
        'code': 'import pandas as pd\ndf = pd.read_csv("data.csv")',
        'cell_id': '123',
        'add_assistance': True
    }
)

result = response.json()
print(result['output'])
print(result['assistance'])
```

### Custom LLM Prompts

Modify `_get_llm_assistance()` in `notebook_kernel.py` to customize AI feedback:

```python
async def _get_llm_assistance(self, code, output, variables):
    system_prompt = "Your custom system prompt here..."
    user_prompt = f"Custom analysis prompt: {code}"
    
    response, tokens = await self.llm_client.generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        max_tokens=500
    )
    return response
```

### Connecting to API Endpoints

Use the notebook to test your API:

```python
import requests

# Call your analytics endpoint
response = requests.get('http://localhost:8000/api/v1/analytics/summary')
data = response.json()
print(data)

# Visualize results
import pandas as pd
df = pd.DataFrame(data)
df.plot()
```

## Troubleshooting

### "Kernel not responding"
1. Check if FastAPI is running: `http://localhost:8000/docs`
2. Verify LM Studio is running: `http://localhost:1234`
3. Check browser console for errors (F12)

### "LLM Assistant unavailable"
1. Verify LM Studio is running and model is loaded
2. Check `LM_STUDIO_BASE_URL` in config.py
3. Test: `curl http://127.0.0.1:1234/api/status`

### "Code execution fails silently"
1. Check output panel for error messages
2. Expand traceback for full error details
3. Verify syntax in code cell

### "Port 8000 already in use"
```bash
# Kill existing process
lsof -ti:8000 | xargs kill -9  # Linux/Mac
netstat -ano | findstr :8000   # Windows
```

## Performance Tips

1. **Larger datasets** - Load in chunks:
```python
df = pd.read_csv('large_file.csv', chunksize=10000)
for chunk in df:
    process_chunk(chunk)
```

2. **Long operations** - Show progress:
```python
from tqdm import tqdm
for item in tqdm(large_list):
    do_something(item)
```

3. **Memory issues** - Clear variables:
```python
del large_dataframe
import gc
gc.collect()
```

## Next Steps

1. ✅ Start the notebook UI in your frontend
2. ✅ Load your CSV dataset
3. ✅ Use AI assistant for analysis ideas
4. ✅ Build comprehensive analysis pipeline
5. ✅ Export notebook and integrate results into API
6. ✅ Display visualizations in frontend

---

**Your notebook is now ready! Open http://localhost:5173 and click on the Notebook section to get started.**

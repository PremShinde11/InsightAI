# 📊 Integrated Jupyter Notebook Interface

Your analytics-api project now includes an **embedded Jupyter notebook** directly in your web application with **local LLM assistance** (LM Studio). No need for separate Jupyter - it's all integrated!

## 🎯 What You Can Do

```
Your Web App (http://localhost:5173)
        ↓
    [Notebook UI]  ←→  LLM Assistant (Local LM Studio)
        ↓
    [Frontend Component]
        ↓
    REST API (/api/v1/notebook/*)
        ↓
    [Python Kernel Executor]
```

- Write and execute Python code in browser
- Get AI suggestions for code generation
- Analyze data with local LLM assistance
- Export execution history
- All in one unified interface

## 🚀 Getting Started (2 Steps)

### Step 1: Start Everything
```bash
npm run dev -- --host 0.0.0.0 --port 5173
```

This starts:
- ✅ Frontend (Vue.js): http://localhost:5173
- ✅ Backend (FastAPI): http://localhost:8000
- ✅ Notebook API: http://localhost:8000/api/v1/notebook

### Step 2: Open Notebook
1. Open http://localhost:5173
2. Go to Notebook section
3. Click "Initialize"
4. Start coding!

Done! 🎉

## 📚 What Files Were Added

```
app/
  services/
    └─ notebook_kernel.py    (Python kernel executor with LLM)
  routers/
    └─ notebook.py           (API endpoints)

frontend/
  src/components/
    └─ NotebookViewer.vue    (Interactive notebook UI)

Documentation/
  ├─ NOTEBOOK_INTEGRATION.md (Full technical guide)
  ├─ NOTEBOOK_QUICKSTART.md  (Tutorial with examples)
  └─ README_NOTEBOOK.md      (This file)
```

## 🎨 Interface Overview

```
┌─────────────────────────────────────────────────────────────┐
│  📊 Data Analysis Notebook with AI Assistant               │
│  [Initialize] [Reset] [Export]                             │
├─────────────────────────────────────────────────────────────┤
│  Status: Ready  |  Model: dolphin3.0-qwen2.5-3b  Executions: 0
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  In [1]                                                     │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ import pandas as pd                                 │   │
│  │ df = pd.read_csv('data.csv')                       │   │
│  │                                               [▶Run]│   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Out [1]                                                    │
│  Loaded successfully - 1000 rows, 15 columns               │
│  🤖 AI Assistant: Good start! Consider checking for...    │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  🤖 AI Assistant                                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ What do you want to do?                             │   │
│  │ [Describe task...                           [Suggest]   │
│  ├─────────────────────────────────────────────────────┤   │
│  │ [📂 Load Data] [📊 Analyze] [🔧 Preprocess]        │   │
│  │ [📈 Visualize]                                      │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 💻 Usage Examples

### Example 1: Load and Explore Data

```
1. Type in AI input: "Load CSV and show summary statistics"
2. Click "Suggest"
3. AI generates:
   ```python
   import pandas as pd
   df = pd.read_csv('global_financial_markets_2000_Now.csv')
   print(df.describe())
   ```
4. Click "Use This Code"
5. Click Run
6. See output and AI's next suggestions!
```

### Example 2: Quick Analysis with One Click

```
1. Click "📊 Analyze" button
2. AI suggests exploratory analysis code
3. Run it
4. Get charts and statistics
5. LLM suggests next steps
```

### Example 3: Link to Your API

```python
# In a notebook cell:

import requests

# Call your analytics endpoint
response = requests.get('http://localhost:8000/api/v1/analytics/summary')
data = response.json()

# Process and visualize
import pandas as pd
df = pd.DataFrame(data)
print(df)
```

## 🔌 API Endpoints

All available at `http://localhost:8000/api/v1/notebook/`

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/init` | POST | Initialize kernel with imports |
| `/execute` | POST | Execute Python code cell |
| `/suggest-code` | POST | Get AI suggestion for code |
| `/status` | GET | Get kernel status |
| `/history` | GET | Get execution history |
| `/reset` | POST | Clear kernel state |
| `/load-csv` | POST | Get code to load CSV |
| `/analyze-data` | POST | Get exploratory analysis code |
| `/preprocess-data` | POST | Get data cleaning code |

### Example API Call

```javascript
// From frontend JavaScript
const result = await fetch('http://localhost:8000/api/v1/notebook/execute', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    code: 'print("Hello from notebook!")',
    cell_id: 'cell_1',
    add_assistance: true
  })
})

const data = await result.json()
console.log(data.output)          // Print output
console.log(data.assistance)      // AI suggestion
```

## 🧠 LLM Integration Features

### 1. Auto-Suggestions After Code Execution
```
After running code, you automatically get:
- What the code did (summary)
- Data quality observations
- Suggested next steps
```

### 2. AI Code Generation
```
Type what you want:
  "Create a correlation heatmap for numerical columns"
  ↓
AI generates production-ready code with error handling
  ↓
Click "Use This Code" to insert into notebook
```

### 3. Smart Import Management
All common libraries pre-imported:
- pandas, numpy
- matplotlib, seaborn
- scipy.stats

### 4. Context-Aware Help
AI understands:
- What data you've loaded
- Variables in scope
- Common analysis patterns

## 📊 Kernel Features

### Variable Persistence
```python
# Cell 1
df = pd.read_csv('data.csv')

# Cell 2 - df is still available!
print(df.shape)
```

### Error Handling
```
If code fails:
1. Error message displays (red)
2. Click "Full Traceback" for details
3. Previous variables still available
4. Fix and try again
```

### Session Management
- Each browser session = separate kernel
- All variables isolated
- Can reset anytime with "Reset" button

## 🎓 Educational Use Cases

### Data Analyst Learning Path
```
1. Load CSV with AI help
2. Explore data (describe, dtypes, missing)
3. Clean data (AI suggests preprocessing)
4. Visualize (AI generates charts)
5. Export and share
```

### API Testing & Integration
```
1. Call your analytics endpoints
2. Process response in notebook
3. Visualize results
4. Export as JSON
5. Integrate into dashboard
```

### Model Prototyping
```
1. Load training data
2. AI suggests ML pipeline
3. Train model
4. Evaluate metrics
5. Save and deploy
```

## ⚙️ Configuration

### Change LLM Settings
Edit `app/config.py`:
```python
LM_STUDIO_BASE_URL = "http://127.0.0.1:1234/v1"
LM_STUDIO_MODEL = "dolphin3.0-qwen2.5-3b"  # Change model here
LM_STUDIO_MAX_TOKENS = 2048
LM_STUDIO_TEMPERATURE = 0.3
```

### Add More Pre-Imported Libraries
Edit `app/services/notebook_kernel.py`, init_code variable:
```python
init_code = """
import pandas as pd
import numpy as np
# Add more imports here
"""
```

### Customize AI Assistance
Edit `_get_llm_assistance()` in `notebook_kernel.py` to change what suggestions the AI provides.

## 🔒 Security Considerations

⚠️ **Important**: The notebook executes arbitrary Python code. For production:

1. **Sandbox the kernel** - Use containerization (Docker)
2. **Restrict imports** - Block dangerous modules
3. **Timeout code** - Set execution time limits
4. **Validate input** - Sanitize user code

```python
# In notebook_kernel.py - add import restrictions
BLOCKED_IMPORTS = ['os', 'subprocess', 'sys', 'socket']

def is_safe(code):
    for module in BLOCKED_IMPORTS:
        if f'import {module}' in code:
            raise PermissionError(f"Module '{module}' not allowed")
```

## 📦 Dependencies

Already included in `requirements.txt`:
- pandas >= 2.2.0
- numpy >= 1.26.0
- matplotlib >= 3.8.0
- seaborn >= 0.13.0
- scipy >= 1.12.0
- scikit-learn >= 1.3.0

All libraries available automatically in notebook!

## 🐛 Troubleshooting

### "Initialize button doesn't work"
- Check: http://localhost:8000/docs (API running?)
- Check browser console (F12) for errors
- Verify LM Studio: http://localhost:1234

### "Code doesn't execute"
- Check syntax (Python is strict about indentation)
- Check error message in output
- Expand "Full Traceback" for details

### "LLM suggestions not appearing"
- Verify LM Studio running: `curl http://127.0.0.1:1234/v1/models`
- Check LM_STUDIO_BASE_URL in config.py
- Model might be loading - wait a moment

### "Port 8000 already in use"
```bash
# Find and kill process
lsof -ti:8000 | xargs kill -9              # Linux/Mac
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process  # Windows
```

## 📖 Full Documentation

- **NOTEBOOK_INTEGRATION.md** - Deep dive into architecture and all endpoints
- **NOTEBOOK_QUICKSTART.md** - Tutorial with common workflows
- **API Docs** - http://localhost:8000/docs (interactive Swagger)

## 🚀 Next Steps

1. ✅ Open http://localhost:5173 and try the notebook
2. ✅ Load your CSV data
3. ✅ Use AI to generate analysis code
4. ✅ Connect to your API endpoints
5. ✅ Export results to dashboard
6. ✅ Deploy with your application

## 💡 Pro Tips

- Use `Ctrl+Enter` to execute cells quickly
- Type natural language descriptions for instant code
- Click quick action buttons for common tasks
- Export notebook to save your work
- Use notebook to prototype before writing API endpoints

---

**Enjoy your integrated notebook! Questions? Check NOTEBOOK_INTEGRATION.md or the quickstart guide.**

Happy analyzing! 📊✨

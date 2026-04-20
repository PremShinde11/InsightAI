# Quick Start Guide - Integrated Notebook

## 1. Start the Project

### Terminal 1: Backend + Frontend
```bash
# In your project root
npm run dev -- --host 0.0.0.0 --port 5173
```

This starts:
- Frontend: http://localhost:5173
- FastAPI: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs

### Terminal 2: Verify LM Studio
```bash
# Check if LM Studio is running
curl http://127.0.0.1:1234/v1/models
```

Should return your loaded model.

## 2. Open the Notebook

1. Open http://localhost:5173 in your browser
2. Navigate to the Notebook section
3. Click "Initialize" button
4. You're ready to code!

## 3. Basic Workflow

### Load Your Data
```python
import pandas as pd

# Load the financial markets dataset
df = pd.read_csv('global_financial_markets_2000_Now.csv')
print(df.head())
print(f"Shape: {df.shape}")
```

Click Run (Ctrl+Enter), and:
- ✅ Code executes
- ✅ Output displays
- ✅ LLM suggests next steps

### Explore Data
```python
# Quick statistics
print(df.describe())
print(f"\nMissing values:\n{df.isnull().sum()}")
print(f"\nData types:\n{df.dtypes}")
```

### Use AI for Code Generation

Instead of typing, let the AI suggest:

1. Near "What do you want to do?", type:
   ```
   Create a correlat ion matrix heatmap for numerical columns
   ```

2. Click "✨ Suggest"

3. LLM generates code:
   ```python
   import seaborn as sns
   import matplotlib.pyplot as plt
   
   # Select numerical columns
   numerical_cols = df.select_dtypes(include=['number']).columns
   
   # Create correlation matrix
   corr = df[numerical_cols].corr()
   plt.figure(figsize=(12, 8))
   sns.heatmap(corr, annot=True, cmap='coolwarm', center=0)
   plt.title('Correlation Matrix')
   plt.show()
   ```

4. Click "Use This Code"

5. Run the cell - chart appears!

## 4. Quick Actions

Click these buttons for instant code suggestions:

- **📂 Load Data** - Get code to load CSV
- **📊 Analyze** - Get exploratory analysis code
- **🔧 Preprocess** - Get data cleaning code
- **📈 Visualize** - Get visualization code

Perfect for:
- Learning Python data analysis
- Building analysis pipelines
- Testing ideas quickly
- Prototyping before production code

## 5. Integration Points

### Access API Data
```python
import requests

# Call your API
response = requests.get('http://localhost:8000/api/v1/analytics/summary')
analytics_data = response.json()

# Visualize
import pandas as pd
df_api = pd.DataFrame(analytics_data)
print(df_api)
```

### Save Results for Dashboard
```python
# After analysis, save results
results = {
    'mean': df['column'].mean(),
    'std': df['column'].std(),
    'missing': df['column'].isnull().sum()
}

# Send to API
import requests
requests.post('http://localhost:8000/api/v1/analytics/save-results', json=results)
```

## 6. LLM Assistant Features

### Auto-Suggestions After Execution
After running code, you get:
- ✨ What the code did (brief summary)
- 📊 Data quality observations
- 💡 Suggested next steps

### Smart Code Generation
- Describe your task in plain English
- LLM understands context
- Generates production-ready code
- Includes error handling

### Available Libraries
All standard data science libraries pre-imported:
```python
import pandas as pd       # Data manipulation
import numpy as np        # Numerical computing
import matplotlib.pyplot as plt  # Plotting
import seaborn as sns     # Statistical visualization
from scipy import stats   # Statistics
```

## 7. Tips & Tricks

### Multi-Cell Workflows
```
Cell 1: Load Data
  ↓ Run
Cell 2: Explore (with AI suggestions)
  ↓ Run
Cell 3: Clean Data (AI-generated code)
  ↓ Run
Cell 4: Visualize Results
  ↓ Export as notebook
```

### Persist Variables Across Cells
```python
# Cell 1
processed_data = df.copy()
processed_data = processed_data.dropna()

# Cell 2 - processed_data is still available!
print(processed_data.shape)
processed_data.to_csv('cleaned.csv')
```

### Handle Large Datasets
```python
# For large files, use chunking
df = pd.read_csv('large_file.csv', chunksize=50000)

# Process each chunk
for chunk in df:
    analyze_chunk(chunk)
```

### Debugging
If code fails:
1. Error message displayed
2. Click "Full Traceback" for details
3. Edit cell and try again
4. Variables from before error still available

## 8. API Reference Snippets

### Check Notebook Status
```python
import requests
status = requests.get('http://localhost:8000/api/v1/notebook/status').json()
print(f"Model: {status['llm_model']}")
print(f"Executions: {status['execution_count']}")
```

### Get Code Suggestion Programmatically
```python
import requests

response = requests.post(
    'http://localhost:8000/api/v1/notebook/suggest-code',
    json={
        'task': 'Add a new column with year extracted from date column',
        'analysis_type': 'feature_engineering'
    }
)

suggested_code = response.json()['suggestion']
print(suggested_code)
```

### Export Execution History
```python
import requests

history = requests.get('http://localhost:8000/api/v1/notebook/history').json()

# Save to file
import json
with open('session_history.json', 'w') as f:
    json.dump(history, f, indent=2)
```

## 9. Common Tasks

### Load Multiple Datasets
```python
import pandas as pd
import os

# Load all CSVs in directory
data_files = [f for f in os.listdir('.') if f.endswith('.csv')]

datasets = {}
for file in data_files:
    datasets[file] = pd.read_csv(file)
    print(f"Loaded {file}: {datasets[file].shape}")
```

### Time Series Analysis
```python
# Ask AI:
# "Analyze time series data with rolling averages and trend decomposition"

import pandas as pd

# LLM will generate code like:
df['date'] = pd.to_datetime(df['date'])
df.set_index('date', inplace=True)
df['moving_avg'] = df['value'].rolling(window=7).mean()
df.plot(figsize=(12, 6))
```

### Machine Learning Pipeline
```python
# AI can suggest:
# "Train a model to predict X from Y with train/test split"

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

# LLM generates the full pipeline!
```

## 10. Connecting to Dashboard

After analysis in notebook, display in frontend:

```python
# Notebook cell: Create analysis
import pandas as pd

analysis_results = {
    'summary': df.describe().to_dict(),
    'insights': ['insight1', 'insight2'],
    'visualization': 'chart_url'
}

# Save to file or database
import json
with open('analysis_results.json', 'w') as f:
    json.dump(analysis_results, f)
```

Frontend component can read results:
```javascript
// In Vue.js component
const results = await fetch('/analysis_results.json').then(r => r.json())
this.displayResults(results)
```

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Run current cell |
| `Shift+Enter` | Run cell & move to next |
| `Ctrl+/` | Toggle comment (in code) |

---

## Need Help?

1. **Documentation**: See `NOTEBOOK_INTEGRATION.md`
2. **LM Studio**: http://localhost:1234
3. **API Docs**: http://localhost:8000/docs
4. **Frontend**: http://localhost:5173

---

**Happy analyzing! 🚀**

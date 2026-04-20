# Accessing Uploaded Files from Notebook

## Overview
Files uploaded through the **Analytics** section are automatically exported to a notebook-accessible directory, making them easy to load and analyze in the **Notebook** section.

## Quick Start

### 1. Upload Your File
- Go to **Analytics** section
- Click "Upload dataset" and select your CSV or JSON file
- The file is automatically analyzed AND exported to the notebook data directory

### 2. Access in Notebook
In any notebook code cell, you can load the file:

```python
import pandas as pd
import os

# Get the data path
data_path = "/data"  # Files are stored in /data directory

# List available files
files = os.listdir(data_path)
print(files)

# Load your file
df = pd.read_csv(os.path.join(data_path, "your_filename.csv"))

# Display first rows
print(df.head())
```

### 3. Or Ask the AI Assistant
```
"Load and explore the CSV file data"
```
The AI will generate the appropriate code for you.

## API Endpoints

### Get Data Directory Path
```bash
GET /api/v1/notebook/data-path
```
Returns the directory path where notebook files are stored.

**Response:**
```json
{
  "status": "success",
  "data_path": "/data",
  "instructions": "Use this path to load files in the notebook with pd.read_csv(filepath)"
}
```

### List Available Files
```bash
GET /api/v1/notebook/data-files
```
Lists all files currently available in the notebook data directory.

**Response:**
```json
{
  "status": "success",
  "data_path": "/data",
  "files": ["data.csv", "analysis.xlsx"],
  "count": 2
}
```

### Export Dataset to Notebook
```bash
POST /api/v1/notebook/export-dataset
```
Manually export a dataset to the notebook directory.

**Request:**
```json
{
  "session_id": "uuid-of-session",
  "filename": "mydata.csv"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Dataset exported to mydata.csv",
  "filepath": "/data/mydata.csv",
  "filename": "mydata.csv",
  "rows": 152
}
```

### Delete File
```bash
DELETE /api/v1/notebook/data-files/{filename}
```
Remove a file from the notebook data directory.

## Complete Example

### Scenario: Analyze Stock Market Data

**Step 1: Upload in Analytics**
- Upload `global_financial_markets_2000_Now.csv` via Analytics UI

**Step 2: In Notebook, run this code:**
```python
import pandas as pd
import os

# Load the file
df = pd.read_csv('/data/global_financial_markets_2000_Now.csv')

# Basic exploration
print(f"Shape: {df.shape}")
print(f"\nColumns: {df.columns.tolist()}")
print(f"\nData types:\n{df.dtypes}")
print(f"\nFirst rows:\n{df.head()}")

# Check for missing values
print(f"\nMissing values:\n{df.isnull().sum()}")

# Basic statistics
print(f"\nStatistics:\n{df.describe()}")
```

**Step 3: Ask AI for Advanced Analysis**
```
"Create visualization showing price trends over time grouped by market"
```

## How It Works

1. **Upload Flow**:
   ```
   Analytics UI → Upload File → Backend (analytics.py)
                                    ↓
                              Load DataFrame
                                    ↓
                              Compute Summary
                                    ↓
                              Export to /data/ ← notebook_data.py
                                    ↓
                              Return response
   ```

2. **File Storage**:
   - Uploaded files: `/data/` directory
   - Filename: Original filename preserved
   - Format: CSV, JSON, Excel (as uploaded)

3. **Accessibility**:
   - Direct filesystem access from notebook Python execution
   - No special permissions needed
   - Path is constant: `/data/filename`

## Troubleshooting

### File Not Found
```python
import os
# Check what files are available
data_path = "/data"
if os.path.exists(data_path):
    files = os.listdir(data_path)
    print(f"Available files: {files}")
else:
    print(f"Data directory not found: {data_path}")
```

### File Path Issues
Make sure to use the correct path format:
```python
# ✅ Correct
df = pd.read_csv('/data/myfile.csv')
df = pd.read_csv(os.path.join('/data', 'myfile.csv'))

# ❌ Incorrect
df = pd.read_csv('myfile.csv')         # Missing path
df = pd.read_csv('data/myfile.csv')    # Wrong path format
```

### Accidental Deletion
Files deleted via `/api/v1/notebook/data-files/{filename}` cannot be recovered. Re-upload via Analytics UI if needed.

## Best Practices

1. **Naming**: Use descriptive filenames with dates
   - ✅ `market_analysis_2024_01.csv`
   - ❌ `data.csv`

2. **Organization**: Group related analyses
   - Upload files → Run analysis in notebook → Export results

3. **Memory**: For large datasets, process in chunks
   ```python
   # Read first 1000 rows
   df = pd.read_csv('/data/large_file.csv', nrows=1000)
   ```

4. **Cleanup**: Delete files you no longer need
   ```bash
   curl -X DELETE http://localhost:8000/api/v1/notebook/data-files/old_data.csv
   ```

## See Also
- [Analytics API](./README.md#analytics)
- [Notebook API](./README.md#notebook)
- [Data Preprocessing Guide](./docs/preprocessing.md)

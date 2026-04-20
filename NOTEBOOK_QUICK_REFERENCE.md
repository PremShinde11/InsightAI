# Notebook Quick Reference

## Loading Your Data

After you **Upload** a CSV/JSON file in the **Analytics** section, it's automatically available in the Notebook.

### Simple Way - Use the DATA_PATH variable:

```python
import pandas as pd
import os

# DATA_PATH is automatically set to the data directory
df = pd.read_csv(os.path.join(DATA_PATH, 'your_filename.csv'))
print(df.head())
```

### Or Just Use Filename:

```python
import pandas as pd

# If file was uploaded, just reference by name
df = pd.read_csv('global_financial_markets_2000_Now.csv')
print(df.head())
```

## Common Tasks

### 1. List available files
```python
print(list_data_files())  # Pre-imported helper function
```

### 2. Load and explore data
```python
df = pd.read_csv('mydata.csv')
print(df.head())
print(df.describe())
print(df.info())
```

### 3. Check for missing values
```python
print("Missing values:\n", df.isnull().sum())
print("Missing %:\n", df.isnull().sum() / len(df) * 100)
```

### 4. Basic visualization
```python
import matplotlib.pyplot as plt

df.hist()
plt.tight_layout()
plt.show()
```

## Ask the AI Assistant

Instead of writing code, describe what you want:

- "Load CSV and show first rows"
- "Create a histogram of the price column"
- "Find correlations between numeric columns"
- "Detect outliers using z-score"
- "Group data by market and show statistics"

## Pre-imported Packages

These are ready to use:
- `pandas` - Data manipulation
- `numpy` - Numerical computing
- `matplotlib` - Plotting
- `seaborn` - Statistical visualization
- `scipy.stats` - Statistical functions
- `os` - File operations
- `warnings` - Already configured to silence common warnings

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Enter` | Run current cell |
| `Cmd+Enter` | Run current cell (Mac) |

## Tips

✅ **Do:**
- Run cells one at a time to catch errors early
- Use descriptive variable names
- Add comments explaining your analysis
- Save complex analysis in separate cells

❌ **Don't:**
- Use absolute paths like `/data/file.csv` in Windows - use `DATA_PATH` instead
- Run very large datasets without filtering first
- Forget to install packages if needed - ask AI or use pip

## Troubleshooting

### "File not found"
```python
# Check if file exists
print(os.path.exists('filename.csv'))
# List available files
print(list_data_files())
```

### "Module not found"
Open a cell and run:
```python
# The most common packages are pre-imported. For others:
import subprocess
subprocess.check_call(['pip', 'install', 'packagename'])
```

Then restart by clicking **Reset** or initializing a new cell.

### "Data looks wrong"
Check the data:
```python
df.dtypes
df.head(10)
df.isnull().sum()
```

## Export / Download

Each cell's output is stored. You can:
1. Download the entire notebook via the **Export** button
2. Copy individual cell outputs
3. Create visualizations that are captured in the output

---

Need more help? Read [NOTEBOOK_FILE_ACCESS.md](NOTEBOOK_FILE_ACCESS.md) for detailed API reference.

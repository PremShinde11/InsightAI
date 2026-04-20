# Jupyter Lab Web Interface Setup (Google Colab Style)

This project includes Jupyter Lab configured to run as a web interface similar to Google Colab for data preprocessing and analysis.

## Quick Start

### Option 1: Using Batch Script (Easiest for Windows)
```bash
double-click start_jupyter.bat
```

### Option 2: Using PowerShell
```powershell
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope CurrentUser
.\start_jupyter.ps1
```

### Option 3: Manual Command
```bash
# Activate the intel_ml environment
C:\Users\premy\pyOne\intel_ml\Scripts\Activate.bat

# Start Jupyter Lab
jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root
```

## Access Jupyter Lab

Once started, open your browser and navigate to:
```
http://localhost:8888
```

For network access from other devices:
```
http://<your-computer-ip>:8888
```

## Features

✅ **Web Interface** - Accessible via browser, like Google Colab  
✅ **Intel ML Environment** - Uses `C:\Users\premy\pyOne\intel_ml` Python environment  
✅ **File Management** - Upload, create, and manage notebooks directly in browser  
✅ **Real-time Execution** - Run code cells with instant output  
✅ **Data Access** - All CSV files in the project directory available  
✅ **Terminal Access** - Built-in terminal for command execution  

## Pre-loaded Notebooks

- `preprocessing_analysis.ipynb` - Data preprocessing and exploratory analysis pipeline

## Keyboard Shortcuts

- `Ctrl + Enter` - Run selected cell
- `Shift + Enter` - Run cell and move to next
- `Alt + Enter` - Run cell and insert new one below
- `Esc` - Exit edit mode
- `A` - Insert cell above
- `B` - Insert cell below
- `D + D` - Delete cell

## Environment Details

**Python Environment:** `C:\Users\premy\pyOne\intel_ml`  
**Working Directory:** Current project folder  
**Port:** 8888 (configurable)  
**Host:** 0.0.0.0 (accessible from all interfaces)  

## Installed Packages

The following packages are available in the intel_ml environment:
- pandas, numpy
- matplotlib, seaborn
- jupyter, jupyterlab
- scikit-learn, scipy
- google-genai
- fastapi, uvicorn

View all packages:
```python
import subprocess
subprocess.run(['pip', 'list'])
```

## Stopping Jupyter

- Press `Ctrl + C` in the terminal where Jupyter is running
- Or close the terminal window

## Troubleshooting

**Port 8888 already in use:**
```powershell
# Use a different port
.\start_jupyter.ps1 -Port 8889
```

**"Command not found" error:**
```bash
# Make sure the environment is activated
C:\Users\premy\pyOne\intel_ml\Scripts\Activate.bat
pip install jupyterlab
```

**Permission denied:**
```powershell
# Run PowerShell as Administrator and execute:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Tips

1. **Upload Dataset** - Use "Upload Files" button in the left sidebar to add CSV files
2. **Export Notebooks** - Download as .ipynb or other formats from File menu
3. **Share Results** - Export visualizations as PNG/PDF from cells
4. **Keep It Running** - Leave the terminal window open while using Jupyter

---

Enjoy using Jupyter Lab! It's similar to Google Colab but runs locally with your intel_ml environment.

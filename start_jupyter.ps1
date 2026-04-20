# Activate the Intel ML environment and start Jupyter Lab
# This script starts Jupyter Lab on a web interface similar to Google Colab

param(
    [int]$Port = 8888,
    [string]$Host = "127.0.0.1"
)

# Activate the environment
Write-Host "Activating Intel ML Environment..." -ForegroundColor Green
& "C:\Users\premy\pyOne\intel_ml\Scripts\Activate.ps1"

# Start Jupyter Lab with web interface
Write-Host "Starting Jupyter Lab on http://$($Host):$($Port)" -ForegroundColor Blue
Write-Host "This will open a browser window. Copy token if needed for authentication." -ForegroundColor Yellow

jupyter lab --ip=$Host --port=$Port --no-browser --allow-root --notebook-dir="."

Write-Host "Jupyter Lab stopped." -ForegroundColor Red

@echo off
REM Activate the Intel ML environment and start Jupyter Lab
REM This script starts Jupyter Lab on a web interface similar to Google Colab

setlocal enabledelayedexpansion

set PORT=8888
set HOST=0.0.0.0

echo Activating Intel ML Environment...
call C:\Users\premy\pyOne\intel_ml\Scripts\Activate.bat

echo.
echo ============================================
echo Starting Jupyter Lab...
echo ============================================
echo.
echo Access Jupyter at: http://localhost:%PORT%
echo (or http://0.0.0.0:%PORT% for network access)
echo.
echo Similar to Google Colab - upload/create notebooks in the web interface
echo.

jupyter lab --ip=%HOST% --port=%PORT% --no-browser --allow-root --notebook-dir="."

pause

@echo off
setlocal
cd /d "%~dp0"

echo ============================================================================
echo  Student Performance and Attendance Dashboard - Streamlit Web App Launcher
echo ============================================================================
echo Working Directory: %CD%

set "STREAMLIT_BROWSER_GATHER_USAGE_STATS=false"

python -c "import streamlit, plotly" >nul 2>&1
if not "%ERRORLEVEL%"=="0" (
    echo Installing missing dashboard dependencies from requirements.txt...
    python -m pip install -r requirements.txt
    if not "%ERRORLEVEL%"=="0" (
        echo [ERROR] Failed to install dashboard dependencies.
        exit /b 1
    )
)

echo Launching Streamlit dashboard at http://localhost:8501 ...
python -m streamlit run app.py --server.headless false
exit /b %ERRORLEVEL%

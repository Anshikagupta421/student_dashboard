@echo off
setlocal
cd /d "%~dp0"

echo ============================================================================
echo  Student Performance and Attendance Dashboard - Automated Pipeline Runner
echo ============================================================================
echo Working Directory: %CD%

set "MPLCONFIGDIR=%TEMP%\spad_mpl_cache"
if not exist "%MPLCONFIGDIR%" mkdir "%MPLCONFIGDIR%"

pushd python
python run_pipeline.py
set "EXIT_CODE=%ERRORLEVEL%"
popd

if not "%EXIT_CODE%"=="0" (
    echo.
    echo [ERROR] Pipeline exited with error code %EXIT_CODE%.
    exit /b %EXIT_CODE%
)

echo.
echo [SUCCESS] Full pipeline completed and verified!
echo Outputs saved in data\processed\, reports\, screenshots\, diagrams\, and sql\.
exit /b 0

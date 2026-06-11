@echo off
title Ad-Free YouTube Viewer Launcher
echo ===================================================
echo   Ad-Free YouTube Viewer is starting...
echo   (Using Self-Contained Portable Python Environment)
echo ===================================================
cd /d "%~dp0"

:: Verify that the portable environment exists
if not exist "python_embed\python.exe" (
    echo [ERROR] Portable Python environment not found!
    echo Please make sure the 'python_embed' folder exists in the same directory.
    pause
    exit /b
)

:: Run Streamlit App using local Python interpreter
echo Launching the viewer interface...
".\python_embed\python.exe" -m streamlit run app.py

pause

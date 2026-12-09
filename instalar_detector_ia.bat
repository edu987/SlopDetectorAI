@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
pip install -r requirements-ai-detector.txt
pause

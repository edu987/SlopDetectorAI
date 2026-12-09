@echo off
cd /d "%~dp0"
if not exist venv\Scripts\python.exe (
  echo Execute iniciar.bat primeiro para instalar dependencias.
  pause
  exit /b 1
)
call venv\Scripts\activate.bat
python -m unittest discover -s tests -v
pause

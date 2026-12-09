@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo       SLOPDETECTOR AI PROFESSIONAL
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher nao encontrado. Instale Python 3.12 x64.
  pause
  exit /b 1
)
if not exist venv\Scripts\python.exe (
  echo Criando ambiente virtual...
  py -3.12 -m venv venv
  if errorlevel 1 (
    echo Falha ao criar ambiente. Verifique Python 3.12.
    pause
    exit /b 1
  )
)
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto erro
pip install -r requirements.txt
if errorlevel 1 goto erro
python -m streamlit run app.py
goto fim
:erro
echo.
echo A instalacao apresentou erro. Copie a mensagem acima para suporte.
pause
:fim
endlocal

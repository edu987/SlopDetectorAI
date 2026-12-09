@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')"
pause

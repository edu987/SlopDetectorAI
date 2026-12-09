from pathlib import Path
APP_DIR = Path(__file__).resolve().parents[1]
UPLOAD_DIR = APP_DIR / "uploads"
REPORT_DIR = APP_DIR / "reports"
MODEL_DIR = APP_DIR / "models"
DB_PATH = APP_DIR / "database" / "slopdetector.sqlite3"
for folder in (UPLOAD_DIR, REPORT_DIR, MODEL_DIR, DB_PATH.parent):
    folder.mkdir(parents=True, exist_ok=True)

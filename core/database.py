import json, sqlite3
from core.config import DB_PATH

def _connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with _connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            score INTEGER,
            band TEXT,
            transcript TEXT,
            result_json TEXT NOT NULL
        )""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_analyses_created ON analyses(created_at)")

def save_analysis(result):
    with _connect() as con:
        cur = con.execute(
            "INSERT INTO analyses(filename, score, band, transcript, result_json) VALUES(?,?,?,?,?)",
            (result["video"]["filename"], result["scores"]["repetitive_content_index"],
             result["scores"]["band"], result.get("transcript",""),
             json.dumps(result, ensure_ascii=False))
        )
        return cur.lastrowid

def list_analyses(limit=500):
    with _connect() as con:
        rows = con.execute("SELECT id, filename, created_at, score, band FROM analyses ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [{"id":r["id"],"filename":r["filename"],"created_at":r["created_at"],"score":r["score"],"band":r["band"]} for r in rows]

def load_analysis(analysis_id):
    with _connect() as con:
        row = con.execute("SELECT result_json FROM analyses WHERE id=?", (analysis_id,)).fetchone()
    if not row:
        return None
    result = json.loads(row["result_json"])
    result["analysis_id"] = analysis_id
    return result

def get_comparison_corpus(exclude_id=None):
    with _connect() as con:
        if exclude_id:
            rows = con.execute("SELECT id, filename, transcript, result_json FROM analyses WHERE id<>? ORDER BY id DESC", (exclude_id,)).fetchall()
        else:
            rows = con.execute("SELECT id, filename, transcript, result_json FROM analyses ORDER BY id DESC").fetchall()
    out=[]
    for r in rows:
        try: result=json.loads(r["result_json"])
        except Exception: result={}
        out.append({"id":r["id"],"filename":r["filename"],"transcript":r["transcript"] or "",
                    "visual_hashes":result.get("visual",{}).get("frame_hashes",[])})
    return out

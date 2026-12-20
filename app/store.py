from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "notes.db"

def init_db(db_path: Path = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                body TEXT NOT NULL
            )
            """
        )
        if conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO notes (title, body) VALUES (?, ?)",
                [
                    ("mcp-notes", "STDIO transport works cleanly with MCP Inspector."),
                    ("intern-prep", "Document tool schemas, error handling, and tests."),
                ],
            )

def safe_path(rel_path: str, base_dir: Path = BASE_DIR) -> Path:
    target = (base_dir / rel_path).resolve()
    if base_dir not in target.parents and target != base_dir:
        raise ValueError("Path outside workspace is not allowed.")
    return target

def search_notes(query: str, db_path: Path = DB_PATH) -> list[dict]:
    init_db(db_path)
    q = f"%{query.strip()}%"
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT id, title, body FROM notes WHERE title LIKE ? OR body LIKE ?",
            (q, q),
        ).fetchall()
    return [{"id": r[0], "title": r[1], "body": r[2]} for r in rows]

def add_note(title: str, body: str, db_path: Path = DB_PATH) -> dict:
    init_db(db_path)
    if not title.strip() or not body.strip():
        raise ValueError("title and body must be non-empty.")
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, body) VALUES (?, ?)",
            (title.strip(), body.strip()),
        )
    return {"id": cur.lastrowid, "title": title.strip(), "status": "created"}

def read_workspace_file(rel_path: str, base_dir: Path = BASE_DIR) -> str:
    target = safe_path(rel_path, base_dir)
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"File not found: {rel_path}")
    return target.read_text(encoding="utf-8")[:4000]

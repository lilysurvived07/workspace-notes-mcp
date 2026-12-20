from pathlib import Path
import sqlite3
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("WorkspaceNotesMCP")
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "notes.db"

def _init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                body TEXT NOT NULL
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO notes (title, body) VALUES (?, ?)",
                [
                    ("mcp-notes", "STDIO transport works cleanly with MCP Inspector."),
                    ("intern-prep", "Document tool schemas, error handling, and tests."),
                ],
            )

def _safe_path(rel_path: str) -> Path:
    target = (BASE_DIR / rel_path).resolve()
    if BASE_DIR not in target.parents and target != BASE_DIR:
        raise ValueError("Path outside workspace is not allowed.")
    return target

@mcp.tool()
def search_notes(query: str) -> list[dict]:
    """Search saved project notes by keyword."""
    _init_db()
    q = f"%{query.strip()}%"
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, title, body FROM notes WHERE title LIKE ? OR body LIKE ?",
            (q, q),
        ).fetchall()
    return [{"id": r[0], "title": r[1], "body": r[2]} for r in rows]

@mcp.tool()
def add_note(title: str, body: str) -> dict:
    """Create a new note in SQLite."""
    _init_db()
    if not title.strip() or not body.strip():
        raise ValueError("title and body must be non-empty.")
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, body) VALUES (?, ?)",
            (title.strip(), body.strip()),
        )
        note_id = cur.lastrowid
    return {"id": note_id, "title": title.strip(), "status": "created"}

@mcp.tool()
def read_workspace_file(rel_path: str) -> str:
    """Read a text file inside the MCP project directory."""
    target = _safe_path(rel_path)
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"File not found: {rel_path}")
    return target.read_text(encoding="utf-8")[:4000]

@mcp.resource("notes://{note_id}")
def get_note_resource(note_id: int) -> str:
    """Expose a note by ID as an MCP resource."""
    _init_db()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT title, body FROM notes WHERE id = ?", (note_id,)
        ).fetchone()
    if not row:
        return f"Note {note_id} not found."
    return f"# {row[0]}\n\n{row[1]}"

if __name__ == "__main__":
    mcp.run(transport="stdio")

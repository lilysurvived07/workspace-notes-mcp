**Workspace Notes MCP** — Dual-surface Python notes service (STDIO MCP server + FastAPI web UI) sharing a SQLite store (`app/store.py`) with workspace-jailed file reads.

### Stack
`Python 3.13` · `FastAPI` · `MCP (STDIO)` · `SQLite` · `Docker` · `uv` · `pytest`

### Layout
- `server.py` — STDIO MCP server (tools & `notes://{id}` resources)
- `app/api.py` — FastAPI backend & browser UI (`/`, `/health`, `/api/notes`)
- `app/store.py` — SQLite CRUD, search, and path-traversal checks
- `test_server.py` — pytest suite
- `Dockerfile` — container build (port `7860`)

### Run
- Web UI: `uv run uvicorn app.api:app --host 127.0.0.1 --port 7860 --reload`
- MCP Inspector: `uv run mcp dev server.py`
- Tests: `pytest`
- Docker: `docker build -t workspace-notes . && docker run --rm -p 7860:7860 workspace-notes`

### Demo
Pending live deployment URL (Hugging Face Spaces Docker SDK).
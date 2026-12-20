from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from app import store

app = FastAPI(title="Workspace Notes")

class NoteIn(BaseModel):
    title: str
    body: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/", response_class=HTMLResponse)
def home():
    html = Path(__file__).parent / "static" / "index.html"
    return html.read_text(encoding="utf-8")

@app.get("/api/notes")
def api_search(q: str = ""):
    return store.search_notes(q)

@app.post("/api/notes", status_code=201)
def api_add(note: NoteIn):
    try:
        return store.add_note(note.title, note.body)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

from pathlib import Path
import pytest
import app.store as store
import server

def _call_tool(obj, names, *args, **kwargs):
    for name in names:
        fn = getattr(obj, name, None)
        if callable(fn):
            return fn(*args, **kwargs)
    raise AttributeError(f"None of {names} found on {obj.__name__}")

def test_notes_roundtrip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_path = tmp_path / "test.db"
    (tmp_path / "sample.txt").write_text("hello mcp", encoding="utf-8")
    for target in (store, server):
        for attr in ("DB_PATH", "SQLITE_PATH", "NOTES_DB_PATH"):
            if hasattr(target, attr):
                monkeypatch.setattr(target, attr, db_path)
    for env_key in ("DB_PATH", "NOTES_DB_PATH", "WORKSPACE_NOTES_DB", "SQLITE_PATH"):
        monkeypatch.setenv(env_key, str(db_path))
    if hasattr(store, "init_db"):
        store.init_db()
    created = _call_tool(server, ("add_note", "create_note"), "standup", "finished mcp tools")
    assert isinstance(created, dict) and "id" in created
    results = _call_tool(server, ("search_notes", "find_notes"), "standup")
    assert len(results) >= 1
    assert store.read_workspace_file("sample.txt", base_dir=tmp_path) == "hello mcp"

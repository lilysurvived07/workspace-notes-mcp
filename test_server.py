import app.store as store
import server


def test_notes_roundtrip(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    monkeypatch.setattr(store, "DB_PATH", db, raising=False)
    monkeypatch.setattr(server, "DB_PATH", db, raising=False)
    for attr in ("BASE_DIR", "WORKSPACE_DIR", "WORKSPACE_ROOT"):
        monkeypatch.setattr(store, attr, tmp_path, raising=False)
        monkeypatch.setattr(server, attr, tmp_path, raising=False)
    monkeypatch.setenv("NOTES_DB_PATH", str(db))
    monkeypatch.setenv("WORKSPACE_DIR", str(tmp_path))

    (tmp_path / "sample.txt").write_text("hello mcp", encoding="utf-8")

    created = server.add_note("standup", "finished mcp tools")
    assert created["id"] == 3
    assert len(server.search_notes("standup")) == 1
    assert server.read_workspace_file("sample.txt") == "hello mcp"
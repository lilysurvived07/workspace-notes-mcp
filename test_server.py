import server

def test_notes_roundtrip(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    monkeypatch.setattr(server, "DB_PATH", db)
    monkeypatch.setattr(server, "BASE_DIR", tmp_path)
    (tmp_path / "sample.txt").write_text("hello mcp", encoding="utf-8")

    created = server.add_note("standup", "finished mcp tools")
    assert created["id"] == 3
    assert len(server.search_notes("standup")) == 1
    assert server.read_workspace_file("sample.txt") == "hello mcp"

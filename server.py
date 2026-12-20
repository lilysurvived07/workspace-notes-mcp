from mcp.server.mcpserver import MCPServer
from app import store

mcp = MCPServer("WorkspaceNotesMCP")

@mcp.tool()
def search_notes(query: str) -> list[dict]:
    """Search saved project notes by keyword."""
    return store.search_notes(query)

@mcp.tool()
def add_note(title: str, body: str) -> dict:
    """Create a new note in SQLite."""
    return store.add_note(title, body)

@mcp.tool()
def read_workspace_file(rel_path: str) -> str:
    """Read a text file inside the MCP project directory."""
    return store.read_workspace_file(rel_path)

if __name__ == "__main__":
    mcp.run(transport="stdio")

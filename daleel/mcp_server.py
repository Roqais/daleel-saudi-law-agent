from mcp.server import MCPServer
from daleel.search import search_law as search

server = MCPServer("daleel")

@server.tool()
def search_law(query: str) -> str:
    """Search Saudi labour law articles. Use 2-4 formal English keywords."""
    results = search(query)
    return "\n\n".join(f"Article {a['number']}: {a['text']}" for s, a in results)

if __name__ == "__main__":
    server.run()
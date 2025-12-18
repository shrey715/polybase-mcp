from mcp.server.fastmcp import FastMCP
from .db import DatabaseManager
import os

mcp = FastMCP(
    name="PolyBase MCP Server",
)

db = DatabaseManager()

@mcp.tool()
def connect_db(connection_string: str) -> str:
    """Connect to a database (PostgreSQL or MongoDB).
    
    Examples:
    - PostgreSQL: postgresql://user:pass@host:5432/dbname
    - MongoDB: mongodb://user:pass@host:27017/dbname
    - MongoDB Atlas: mongodb+srv://user:pass@cluster.mongodb.net/dbname
    """
    return db.connect(connection_string)

@mcp.tool()
def list_tables() -> list:
    """List all tables (PostgreSQL) or collections (MongoDB) in the connected database."""
    return db.list_tables()

@mcp.tool()
def get_schema(table_name: str) -> list:
    """Get the schema of a table (PostgreSQL) or sample document structure (MongoDB)."""
    return db.get_schema(table_name)

@mcp.tool()
def query_db(query: str) -> list:
    """Execute a read-only query on the connected database.
    
    PostgreSQL: SQL query (SELECT only)
    MongoDB: collection_name:filter_json (e.g., 'users:{"active": true}')
    """
    return db.query(query)

if __name__ == "__main__":
    import uvicorn
    
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 8000))
    
    print(f"Starting Polybase MCP on http://{host}:{port}/mcp ...")
    app = mcp.streamable_http_app()
    uvicorn.run(app, host=host, port=port)
from sqlalchemy import create_engine, inspect, text
from .base import DatabaseConnector

class PostgresConnector(DatabaseConnector):
    """PostgreSQL database connector using SQLAlchemy."""

    def __init__(self):
        self.engine = None

    def connect(self, connection_string: str) -> str:
        """Connect to PostgreSQL database."""
        if self.engine:
            self.engine.dispose()
        
        self.engine = create_engine(connection_string)
        with self.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        return "Connected to PostgreSQL successfully!"

    def list_tables(self) -> list:
        """List all tables in the PostgreSQL database."""
        if not self.engine:
            raise Exception("Not connected to any database.")
        
        inspector = inspect(self.engine)
        return inspector.get_table_names()

    def get_schema(self, table_name: str) -> list:
        """Get the schema of a PostgreSQL table."""
        if not self.engine:
            raise Exception("Not connected.")
        
        inspector = inspect(self.engine)
        columns = inspector.get_columns(table_name)
        return [{"name": c["name"], "type": str(c["type"])} for c in columns]

    def query(self, query_input: str) -> list:
        """Execute a SQL query on PostgreSQL (SELECT only)."""
        if not self.engine:
            raise Exception("Not connected.")

        # Safety check: only allow SELECT queries
        sql = query_input.lower()
        forbidden = ["drop ", "delete ", "insert ", "update ", "alter ", "truncate "]
        if any(kw in sql for kw in forbidden):
            raise Exception("Safety Error: Only SELECT queries are allowed.")

        with self.engine.connect() as conn:
            result = conn.execute(text(query_input))
            return [dict(row._mapping) for row in result]

from abc import ABC, abstractmethod

class DatabaseConnector(ABC):
    """Abstract base class for database connectors."""

    @abstractmethod
    def connect(self, connection_string: str) -> str:
        """Connect to the database and return a success message."""
        pass

    @abstractmethod
    def list_tables(self) -> list:
        """List all tables/collections in the database."""
        pass

    @abstractmethod
    def get_schema(self, table_name: str) -> list:
        """Get the schema of a table/collection."""
        pass

    @abstractmethod
    def query(self, query_input: str) -> list:
        """Execute a read-only query on the database."""
        pass

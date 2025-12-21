import json
from urllib.parse import urlparse
from pymongo import MongoClient
from .base import DatabaseConnector


class MongoDBConnector(DatabaseConnector):
    """MongoDB database connector using PyMongo."""

    def __init__(self):
        self.client = None
        self.db = None

    def connect(self, connection_string: str) -> str:
        """Connect to MongoDB database."""
        if self.client:
            self.client.close()

        # Parse the connection string to extract database name
        parsed = urlparse(connection_string)
        db_name = parsed.path.strip("/").split("?")[0] if parsed.path else "test"

        self.client = MongoClient(connection_string, serverSelectionTimeoutMS=5000)
        # Verify connection by issuing a command
        self.client.admin.command("ping")
        self.db = self.client[db_name]

        return f"Connected to MongoDB database '{db_name}' successfully!"

    def list_tables(self) -> list:
        """List all collections in the MongoDB database."""
        if self.db is None:
            raise Exception("Not connected to any database.")
        
        return self.db.list_collection_names()

    def get_schema(self, table_name: str) -> list:
        """Get sample document structure from a MongoDB collection."""
        if self.db is None:
            raise Exception("Not connected.")

        collection = self.db[table_name]
        sample = collection.find_one()
        
        if not sample:
            return [{"note": "Collection is empty, no schema available"}]
        
        return [{"field": key, "type": type(value).__name__} for key, value in sample.items()]

    def query(self, query_input: str) -> list:
        """
        Execute a MongoDB query.
        Format: "collection_name:filter_json" or just "collection_name" to list all.
        Example: "users:{\"active\": true}" or "users"
        """
        if self.db is None:
            raise Exception("Not connected.")

        # Parse the query input
        if ":" in query_input:
            parts = query_input.split(":", 1)
            collection_name = parts[0].strip()
            filter_str = parts[1].strip()
            try:
                filter_dict = json.loads(filter_str) if filter_str else {}
            except json.JSONDecodeError as e:
                raise Exception(f"Invalid JSON filter: {str(e)}")
        else:
            collection_name = query_input.strip()
            filter_dict = {}

        collection = self.db[collection_name]

        # Read-only: only find operations allowed
        cursor = collection.find(filter_dict).limit(100)

        results = []
        for doc in cursor:
            # Convert ObjectId to string for JSON serialization
            doc["_id"] = str(doc["_id"])
            results.append(doc)

        return results

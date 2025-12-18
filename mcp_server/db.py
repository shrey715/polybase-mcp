from sqlalchemy import create_engine, inspect, text
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from urllib.parse import urlparse


class DatabaseManager:
    def __init__(self):
        self.engine = None  # SQLAlchemy engine for PostgreSQL
        self.mongo_client = None  # MongoDB client
        self.mongo_db = None  # MongoDB database
        self.db_type = None  # 'postgresql' or 'mongodb'

    def _is_mongodb_uri(self, connection_string: str) -> bool:
        """Check if the connection string is for MongoDB."""
        return connection_string.startswith(('mongodb://', 'mongodb+srv://'))

    def connect(self, connection_string: str) -> str:
        """Connect to the database (PostgreSQL or MongoDB) and verify connection."""
        try:
            if self._is_mongodb_uri(connection_string):
                return self._connect_mongodb(connection_string)
            else:
                return self._connect_postgresql(connection_string)
        except Exception as e:
            self._reset_connections()
            raise Exception(f"Connection failed: {str(e)}")

    def _connect_postgresql(self, connection_string: str) -> str:
        """Connect to PostgreSQL database."""
        self._reset_connections()
        self.engine = create_engine(connection_string)
        with self.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        self.db_type = 'postgresql'
        return "Connected to PostgreSQL successfully!"

    def _connect_mongodb(self, connection_string: str) -> str:
        """Connect to MongoDB database."""
        self._reset_connections()
        
        # Parse the connection string to extract database name
        parsed = urlparse(connection_string)
        db_name = parsed.path.strip('/').split('?')[0] if parsed.path else 'test'
        
        self.mongo_client = MongoClient(connection_string, serverSelectionTimeoutMS=5000)
        # Verify connection by issuing a command
        self.mongo_client.admin.command('ping')
        self.mongo_db = self.mongo_client[db_name]
        self.db_type = 'mongodb'
        return f"Connected to MongoDB database '{db_name}' successfully!"

    def _reset_connections(self):
        """Reset all database connections."""
        if self.engine:
            self.engine.dispose()
        if self.mongo_client:
            self.mongo_client.close()
        self.engine = None
        self.mongo_client = None
        self.mongo_db = None
        self.db_type = None

    def list_tables(self) -> list:
        """List all tables (PostgreSQL) or collections (MongoDB)."""
        if self.db_type == 'postgresql':
            if not self.engine:
                raise Exception("Not connected to any database.")
            inspector = inspect(self.engine)
            return inspector.get_table_names()
        elif self.db_type == 'mongodb':
            if not self.mongo_db:
                raise Exception("Not connected to any database.")
            return self.mongo_db.list_collection_names()
        else:
            raise Exception("Not connected to any database.")

    def get_schema(self, table_name: str) -> list:
        """Get schema for a table (PostgreSQL) or sample document structure (MongoDB)."""
        if self.db_type == 'postgresql':
            if not self.engine:
                raise Exception("Not connected.")
            inspector = inspect(self.engine)
            columns = inspector.get_columns(table_name)
            return [{"name": c['name'], "type": str(c['type'])} for c in columns]
        elif self.db_type == 'mongodb':
            if not self.mongo_db:
                raise Exception("Not connected.")
            # Sample a document to infer schema
            collection = self.mongo_db[table_name]
            sample = collection.find_one()
            if not sample:
                return [{"note": "Collection is empty, no schema available"}]
            return [{"field": key, "type": type(value).__name__} for key, value in sample.items()]
        else:
            raise Exception("Not connected to any database.")

    def query(self, query_input: str) -> list:
        """
        Execute a query on the connected database.
        - PostgreSQL: SQL query string
        - MongoDB: JSON filter string (e.g., '{"status": "active"}' for find)
        """
        if self.db_type == 'postgresql':
            return self._query_postgresql(query_input)
        elif self.db_type == 'mongodb':
            return self._query_mongodb(query_input)
        else:
            raise Exception("Not connected to any database.")

    def _query_postgresql(self, sql: str) -> list:
        """Execute a SQL query on PostgreSQL."""
        if not self.engine:
            raise Exception("Not connected.")
        
        # Safety check: only allow SELECT queries
        if "drop " in sql.lower() or "delete " in sql.lower() or \
           "insert " in sql.lower() or "update " in sql.lower() or \
           "alter " in sql.lower() or "truncate " in sql.lower():
            raise Exception("Safety Error: Only SELECT queries are allowed.")

        with self.engine.connect() as conn:
            result = conn.execute(text(sql))
            return [dict(row._mapping) for row in result]

    def _query_mongodb(self, query_input: str) -> list:
        """
        Execute a MongoDB query.
        Format: "collection_name:filter_json" or just "collection_name" to list all.
        Example: "users:{\"active\": true}" or "users"
        """
        if not self.mongo_db:
            raise Exception("Not connected.")
        
        import json
        
        # Parse the query input
        if ':' in query_input:
            parts = query_input.split(':', 1)
            collection_name = parts[0].strip()
            filter_str = parts[1].strip()
            try:
                filter_dict = json.loads(filter_str) if filter_str else {}
            except json.JSONDecodeError as e:
                raise Exception(f"Invalid JSON filter: {str(e)}")
        else:
            collection_name = query_input.strip()
            filter_dict = {}
        
        collection = self.mongo_db[collection_name]
        
        # Read-only: only find operations allowed
        cursor = collection.find(filter_dict).limit(100)
        
        results = []
        for doc in cursor:
            # Convert ObjectId to string for JSON serialization
            doc['_id'] = str(doc['_id'])
            results.append(doc)
        
        return results

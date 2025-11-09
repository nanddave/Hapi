"""
PostgreSQL connector implementation.
"""

from typing import Dict, Any, Optional, Tuple, List
from loguru import logger
import psycopg2
from psycopg2.extras import RealDictCursor
import psycopg2.pool

from .base import BaseConnector, BaseAction, ConnectorType, ActionParameter
from .registry import register_connector


# ==================== ACTIONS ====================

class ExecuteQueryAction(BaseAction):
    """Execute a raw SQL query."""

    @property
    def name(self) -> str:
        return "execute_query"

    @property
    def description(self) -> str:
        return "Execute a raw SQL query"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("query", "string", required=True, description="SQL query to execute", example="SELECT * FROM users LIMIT 10"),
            ActionParameter("params", "array", required=False, description="Query parameters for prepared statements", example=["value1", "value2"]),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute query action."""
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            query = params['query']
            query_params = params.get('params')

            cursor.execute(query, query_params)

            # Check if query returns results
            if cursor.description:
                results = cursor.fetchall()
                rows = [dict(row) for row in results]
                conn.commit()

                logger.info(f"Query executed successfully, returned {len(rows)} rows")
                return {
                    "success": True,
                    "rows_affected": cursor.rowcount,
                    "rows": rows,
                }
            else:
                conn.commit()
                logger.info(f"Query executed successfully, {cursor.rowcount} rows affected")
                return {
                    "success": True,
                    "rows_affected": cursor.rowcount,
                }

        except Exception as e:
            conn.rollback()
            logger.error(f"PostgreSQL error: {e}")
            raise Exception(f"Failed to execute query: {str(e)}")
        finally:
            cursor.close()


class ExecuteSelectAction(BaseAction):
    """Execute a SELECT query."""

    @property
    def name(self) -> str:
        return "execute_select"

    @property
    def description(self) -> str:
        return "Execute a SELECT query and return results"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("table", "string", required=True, description="Table name", example="users"),
            ActionParameter("columns", "array", required=False, description="Columns to select (default: all)", example=["id", "name", "email"]),
            ActionParameter("where", "string", required=False, description="WHERE clause", example="age > 18"),
            ActionParameter("limit", "number", required=False, description="Limit results", example=10),
            ActionParameter("offset", "number", required=False, description="Offset results", example=0),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute select action."""
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            # Build query
            columns = ", ".join(params.get('columns', ['*']))
            query = f"SELECT {columns} FROM {params['table']}"

            if params.get('where'):
                query += f" WHERE {params['where']}"

            if params.get('limit'):
                query += f" LIMIT {int(params['limit'])}"

            if params.get('offset'):
                query += f" OFFSET {int(params['offset'])}"

            cursor.execute(query)
            results = cursor.fetchall()
            rows = [dict(row) for row in results]

            logger.info(f"Selected {len(rows)} rows from {params['table']}")
            return {
                "success": True,
                "count": len(rows),
                "rows": rows,
            }

        except Exception as e:
            logger.error(f"PostgreSQL error: {e}")
            raise Exception(f"Failed to execute select: {str(e)}")
        finally:
            cursor.close()


class ExecuteInsertAction(BaseAction):
    """Execute an INSERT query."""

    @property
    def name(self) -> str:
        return "execute_insert"

    @property
    def description(self) -> str:
        return "Insert a new row into a table"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("table", "string", required=True, description="Table name", example="users"),
            ActionParameter("data", "object", required=True, description="Column-value pairs", example={"name": "John", "email": "john@example.com"}),
            ActionParameter("returning", "array", required=False, description="Columns to return", example=["id"]),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute insert action."""
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            data = params['data']
            columns = ", ".join(data.keys())
            placeholders = ", ".join(["%s"] * len(data))
            values = list(data.values())

            query = f"INSERT INTO {params['table']} ({columns}) VALUES ({placeholders})"

            if params.get('returning'):
                returning_cols = ", ".join(params['returning'])
                query += f" RETURNING {returning_cols}"

            cursor.execute(query, values)
            conn.commit()

            result = {"success": True, "rows_affected": cursor.rowcount}

            if params.get('returning'):
                returned = cursor.fetchone()
                if returned:
                    result['returned'] = dict(returned)

            logger.info(f"Inserted row into {params['table']}")
            return result

        except Exception as e:
            conn.rollback()
            logger.error(f"PostgreSQL error: {e}")
            raise Exception(f"Failed to execute insert: {str(e)}")
        finally:
            cursor.close()


class ExecuteUpdateAction(BaseAction):
    """Execute an UPDATE query."""

    @property
    def name(self) -> str:
        return "execute_update"

    @property
    def description(self) -> str:
        return "Update rows in a table"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("table", "string", required=True, description="Table name", example="users"),
            ActionParameter("data", "object", required=True, description="Column-value pairs to update", example={"name": "Jane"}),
            ActionParameter("where", "string", required=True, description="WHERE clause", example="id = 1"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute update action."""
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            data = params['data']
            set_clause = ", ".join([f"{col} = %s" for col in data.keys()])
            values = list(data.values())

            query = f"UPDATE {params['table']} SET {set_clause} WHERE {params['where']}"

            cursor.execute(query, values)
            conn.commit()

            logger.info(f"Updated {cursor.rowcount} rows in {params['table']}")
            return {
                "success": True,
                "rows_affected": cursor.rowcount,
            }

        except Exception as e:
            conn.rollback()
            logger.error(f"PostgreSQL error: {e}")
            raise Exception(f"Failed to execute update: {str(e)}")
        finally:
            cursor.close()


class ExecuteDeleteAction(BaseAction):
    """Execute a DELETE query."""

    @property
    def name(self) -> str:
        return "execute_delete"

    @property
    def description(self) -> str:
        return "Delete rows from a table"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("table", "string", required=True, description="Table name", example="users"),
            ActionParameter("where", "string", required=True, description="WHERE clause", example="id = 1"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute delete action."""
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            query = f"DELETE FROM {params['table']} WHERE {params['where']}"

            cursor.execute(query)
            conn.commit()

            logger.info(f"Deleted {cursor.rowcount} rows from {params['table']}")
            return {
                "success": True,
                "rows_affected": cursor.rowcount,
            }

        except Exception as e:
            conn.rollback()
            logger.error(f"PostgreSQL error: {e}")
            raise Exception(f"Failed to execute delete: {str(e)}")
        finally:
            cursor.close()


class GetTablesAction(BaseAction):
    """Get list of tables in database."""

    @property
    def name(self) -> str:
        return "get_tables"

    @property
    def description(self) -> str:
        return "Get list of all tables in the database"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("schema", "string", required=False, description="Schema name (default: public)", default="public", example="public"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute get tables action."""
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            schema = params.get('schema', 'public')

            query = """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = %s
                ORDER BY table_name
            """

            cursor.execute(query, (schema,))
            results = cursor.fetchall()
            tables = [row['table_name'] for row in results]

            logger.info(f"Retrieved {len(tables)} tables from schema {schema}")
            return {
                "success": True,
                "schema": schema,
                "count": len(tables),
                "tables": tables,
            }

        except Exception as e:
            logger.error(f"PostgreSQL error: {e}")
            raise Exception(f"Failed to get tables: {str(e)}")
        finally:
            cursor.close()


class GetTableSchemaAction(BaseAction):
    """Get schema information for a table."""

    @property
    def name(self) -> str:
        return "get_table_schema"

    @property
    def description(self) -> str:
        return "Get column information and schema for a table"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("table", "string", required=True, description="Table name", example="users"),
            ActionParameter("schema", "string", required=False, description="Schema name (default: public)", default="public", example="public"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute get table schema action."""
        try:
            conn = self.connector.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            schema = params.get('schema', 'public')
            table = params['table']

            query = """
                SELECT
                    column_name,
                    data_type,
                    is_nullable,
                    column_default,
                    character_maximum_length
                FROM information_schema.columns
                WHERE table_schema = %s AND table_name = %s
                ORDER BY ordinal_position
            """

            cursor.execute(query, (schema, table))
            results = cursor.fetchall()
            columns = [dict(row) for row in results]

            logger.info(f"Retrieved schema for table {table}")
            return {
                "success": True,
                "schema": schema,
                "table": table,
                "column_count": len(columns),
                "columns": columns,
            }

        except Exception as e:
            logger.error(f"PostgreSQL error: {e}")
            raise Exception(f"Failed to get table schema: {str(e)}")
        finally:
            cursor.close()


# ==================== CONNECTOR ====================

@register_connector(ConnectorType.POSTGRESQL)
class PostgreSQLConnector(BaseConnector):
    """PostgreSQL database connector."""

    def __init__(self, user_id: str, credentials: Dict[str, Any]):
        """Initialize PostgreSQL connector."""
        super().__init__(user_id, credentials)
        self._connection = None
        self._connection_pool = None

    @property
    def connector_type(self) -> ConnectorType:
        return ConnectorType.POSTGRESQL

    @property
    def display_name(self) -> str:
        return "PostgreSQL"

    @property
    def requires_oauth(self) -> bool:
        return False

    def _initialize_actions(self):
        """Initialize all PostgreSQL actions."""
        self._actions = {
            "execute_query": ExecuteQueryAction(self),
            "execute_select": ExecuteSelectAction(self),
            "execute_insert": ExecuteInsertAction(self),
            "execute_update": ExecuteUpdateAction(self),
            "execute_delete": ExecuteDeleteAction(self),
            "get_tables": GetTablesAction(self),
            "get_table_schema": GetTableSchemaAction(self),
        }

    def get_connection(self):
        """Get PostgreSQL connection."""
        if not self._connection or self._connection.closed:
            raise Exception("PostgreSQL connection not established. Call connect() first.")
        return self._connection

    def _build_connection_string(self) -> str:
        """Build connection string from credentials."""
        # Support both connection_string and individual credentials
        if 'connection_string' in self.credentials:
            return self.credentials['connection_string']

        # Build from components
        host = self.credentials.get('host', 'localhost')
        port = self.credentials.get('port', 5432)
        database = self.credentials.get('database')
        user = self.credentials.get('user')
        password = self.credentials.get('password')

        if not all([database, user]):
            raise ValueError("Missing required credentials: database and user")

        conn_string = f"postgresql://{user}"
        if password:
            conn_string += f":{password}"
        conn_string += f"@{host}:{port}/{database}"

        return conn_string

    async def connect(self) -> Tuple[bool, Optional[str]]:
        """Connect to PostgreSQL database."""
        try:
            conn_string = self._build_connection_string()

            # Create connection
            self._connection = psycopg2.connect(conn_string)
            self.is_connected = True

            logger.info(f"PostgreSQL connector connected for user {self.user_id}")
            return True, None

        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to connect PostgreSQL: {e}")
            return False, str(e)

    async def disconnect(self) -> bool:
        """Disconnect from PostgreSQL database."""
        if self._connection and not self._connection.closed:
            self._connection.close()

        self._connection = None
        self.is_connected = False
        logger.info(f"PostgreSQL connector disconnected for user {self.user_id}")
        return True

    async def test_connection(self) -> Tuple[bool, Optional[str]]:
        """Test PostgreSQL connection."""
        try:
            # Try to connect first
            success, error = await self.connect()
            if not success:
                return False, error

            # Test with simple query
            cursor = self._connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()

            logger.info("PostgreSQL connection test successful")
            return True, None

        except Exception as e:
            self.last_error = str(e)
            logger.error(f"PostgreSQL connection test failed: {e}")
            return False, str(e)

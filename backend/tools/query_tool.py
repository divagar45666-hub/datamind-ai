from backend.database.connection import get_connection
from backend.services.sql_validator import validate_sql


def execute_query(sql: str) -> dict:
    """
    Execute a read-only SQL query against the SQLite database.

    Args:
        sql: SQL SELECT or WITH query.

    Returns:
        Structured JSON-compatible dictionary.
    """

    is_valid, message = validate_sql(sql)

    if not is_valid:
        return {
            "success": False,
            "error": message,
            "sql": sql
        }

    connection = None

    try:
        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute(sql)

        rows = cursor.fetchall()

        columns = [
            description[0]
            for description in cursor.description
        ]

        data = [
            dict(row)
            for row in rows
        ]

        return {
            "success": True,
            "row_count": len(data),
            "columns": columns,
            "data": data,
            "sql": sql
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error),
            "sql": sql
        }

    finally:
        if connection:
            connection.close()
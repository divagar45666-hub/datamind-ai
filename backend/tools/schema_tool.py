from backend.database.connection import get_connection


def get_schema():
    """
    Retrieve the SQLite database schema.

    Returns:
        dict: Tables, columns, data types, primary keys,
              and foreign key relationships.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tables = cursor.fetchall()

        schema = {
            "database": "SQLite",
            "tables": {}
        }

        for table_row in tables:
            table_name = table_row["name"]

            cursor.execute(
                f'PRAGMA table_info("{table_name}")'
            )

            columns = []

            for column in cursor.fetchall():
                columns.append({
                    "name": column["name"],
                    "type": column["type"],
                    "nullable": not bool(column["notnull"]),
                    "primary_key": bool(column["pk"]),
                    "default": column["dflt_value"]
                })

            cursor.execute(
                f'PRAGMA foreign_key_list("{table_name}")'
            )

            foreign_keys = []

            for fk in cursor.fetchall():
                foreign_keys.append({
                    "column": fk["from"],
                    "references_table": fk["table"],
                    "references_column": fk["to"]
                })

            schema["tables"][table_name] = {
                "columns": columns,
                "foreign_keys": foreign_keys
            }

        return schema

    finally:
        connection.close()
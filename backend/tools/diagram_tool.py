import re


def generate_er_diagram(schema):
    """
    Generate a Mermaid ER diagram from the database schema.

    Returns a structured result containing Mermaid syntax.
    """

    if not schema or "tables" not in schema:
        return {
            "success": False,
            "error": "Invalid schema."
        }

    tables = schema["tables"]

    lines = [
        "erDiagram"
    ]

    relationships = []

    for table_name, table_info in tables.items():

        safe_table = re.sub(
            r"[^A-Za-z0-9_]",
            "_",
            table_name
        )

        lines.append(
            f"    {safe_table} {{"
        )

        for column in table_info.get(
            "columns",
            []
        ):

            column_name = re.sub(
                r"[^A-Za-z0-9_]",
                "_",
                column["name"]
            )

            column_type = column.get(
                "type",
                "TEXT"
            ).upper()

            # Mermaid ER types cannot contain spaces
            column_type = re.sub(
                r"[^A-Za-z0-9_]",
                "_",
                column_type
            )

            key = ""

            if column.get("primary_key"):
                key = " PK"

            lines.append(
                f"        {column_type} "
                f"{column_name}{key}"
            )

        lines.append("    }")

        for fk in table_info.get(
            "foreign_keys",
            []
        ):

            parent = re.sub(
                r"[^A-Za-z0-9_]",
                "_",
                fk["references_table"]
            )

            relationships.append(
                f"    {safe_table} }}o--|| "
                f"{parent} : references"
            )

    lines.extend(relationships)

    return {
        "success": True,
        "diagram_type": "er",
        "format": "mermaid",
        "code": "\n".join(lines)
    }
def generate_process_flow(schema):
    """
    Generate a Mermaid process-flow diagram
    based on the available database tables.
    """

    if not schema or "tables" not in schema:
        return {
            "success": False,
            "error": "Invalid schema."
        }

    tables = schema["tables"]

    table_names = list(tables.keys())

    if not table_names:
        return {
            "success": False,
            "error": "No tables found."
        }

    lines = [
        "flowchart TD",
        "    A[User / Customer] --> B[Create Order]"
    ]

    # Find likely order-related tables
    orders_table = next(
        (
            t for t in table_names
            if "order" in t.lower()
        ),
        None
    )

    products_table = next(
        (
            t for t in table_names
            if "product" in t.lower()
        ),
        None
    )

    customers_table = next(
        (
            t for t in table_names
            if "customer" in t.lower()
        ),
        None
    )

    inventory_table = next(
        (
            t for t in table_names
            if "inventory" in t.lower()
        ),
        None
    )

    if orders_table:
        lines.append(
            f"    B --> C[{orders_table}]"
        )
        previous = "C"
    else:
        previous = "B"

    if products_table:
        lines.append(
            f"    {previous} --> D[{products_table}]"
        )
        previous = "D"

    if inventory_table:
        lines.append(
            f"    {previous} --> E[{inventory_table}]"
        )
        previous = "E"

    if customers_table:
        lines.append(
            f"    {previous} --> F[{customers_table}]"
        )

    lines.append(
        "    F --> G[Order Completed]"
        if customers_table
        else f"    {previous} --> G[Order Completed]"
    )

    return {
        "success": True,
        "diagram_type": "process_flow",
        "format": "mermaid",
        "code": "\n".join(lines)
    }
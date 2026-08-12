from backend.tools.query_tool import execute_query


def test_select_query():

    result = execute_query(
        "SELECT * FROM products LIMIT 5"
    )

    assert result["success"] is True
    assert result["row_count"] == 5
    assert "product_name" in result["columns"]


def test_forbidden_query():

    result = execute_query(
        "DROP TABLE products"
    )

    assert result["success"] is False
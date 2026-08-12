from backend.tools.schema_tool import get_schema


def test_get_schema():
    schema = get_schema()

    assert "tables" in schema
    assert isinstance(schema["tables"], dict)

    print("\nDatabase Schema:")
    print(schema)
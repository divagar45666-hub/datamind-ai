from backend.tools.schema_tool import get_schema
from backend.tools.diagram_tool import generate_er_diagram


def test_er_diagram():

    schema = get_schema()

    result = generate_er_diagram(schema)

    assert result["success"] is True
    assert result["format"] == "mermaid"
    assert result["diagram_type"] == "er"
    assert "erDiagram" in result["code"]

    print("\nER DIAGRAM:")
    print(result["code"])
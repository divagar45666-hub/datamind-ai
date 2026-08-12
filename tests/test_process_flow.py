from backend.tools.schema_tool import get_schema
from backend.tools.process_flow_tool import generate_process_flow


def test_process_flow():

    schema = get_schema()

    result = generate_process_flow(schema)

    assert result["success"] is True
    assert result["format"] == "mermaid"
    assert result["diagram_type"] == "process_flow"
    assert "flowchart" in result["code"]

    print("\nPROCESS FLOW:")
    print(result["code"])

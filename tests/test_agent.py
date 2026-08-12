from backend.agent import run_agent


def test_database_agent():

    result = run_agent(
        "Show me the top 5 products by revenue."
    )

    assert result["success"] is True

    print("\n==============================")
    print("FINAL ANSWER")
    print("==============================")
    print(result["answer"])

    print("\n==============================")
    print("TOOLS USED")
    print("==============================")

    for call in result["tool_calls"]:
        print(call["tool"])
from backend.tools.explain_tool import explain_data


def test_explain_data():

    data = [
        {
            "product_name": "Laptop Pro",
            "revenue": 2100000
        },
        {
            "product_name": "Monitor 24 Inch",
            "revenue": 810000
        },
        {
            "product_name": "Gaming Chair",
            "revenue": 630000
        }
    ]

    result = explain_data(
        data,
        "Which product generated the most revenue?"
    )

    assert result["success"] is True
    assert result["explanation"]

    print("\nExplanation:")
    print(result["explanation"])
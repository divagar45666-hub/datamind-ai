from backend.tools.chart_tool import generate_chart


DATA = [
    {"month": "January", "revenue": 100000},
    {"month": "February", "revenue": 150000},
    {"month": "March", "revenue": 180000},
    {"month": "April", "revenue": 220000},
]


def test_bar_chart():

    result = generate_chart(
        data=DATA,
        chart_type="bar",
        x="month",
        y="revenue",
        title="Monthly Revenue"
    )

    assert result["success"] is True
    assert result["chart_type"] == "bar"


def test_line_chart():

    result = generate_chart(
        data=DATA,
        chart_type="line",
        x="month",
        y="revenue",
        title="Revenue Trend"
    )

    assert result["success"] is True
    assert result["chart_type"] == "line"


def test_pie_chart():

    result = generate_chart(
        data=DATA,
        chart_type="pie",
        x="month",
        y="revenue",
        title="Revenue Distribution"
    )

    assert result["success"] is True
    assert result["chart_type"] == "pie"
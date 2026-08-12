import plotly.express as px
import json
from pathlib import Path


CHART_TYPES = {
    "bar",
    "line",
    "pie",
    "scatter"
}


def generate_chart(
    data: list[dict],
    chart_type: str,
    x: str | None = None,
    y: str | None = None,
    title: str = "Data Visualization"
) -> dict:
    """
    Generate a local Plotly visualization.

    Args:
        data: Query result rows.
        chart_type: bar, line, pie, or scatter.
        x: Column for X-axis.
        y: Column for Y-axis.
        title: Chart title.

    Returns:
        JSON-compatible result containing the chart HTML.
    """

    if not data:
        return {
            "success": False,
            "error": "No data available for visualization."
        }

    chart_type = chart_type.lower().strip()

    if chart_type not in CHART_TYPES:
        return {
            "success": False,
            "error": (
                f"Unsupported chart type: {chart_type}. "
                f"Supported types: {sorted(CHART_TYPES)}"
            )
        }

    # Verify requested columns
    available_columns = set(data[0].keys())

    if x and x not in available_columns:
        return {
            "success": False,
            "error": f"X column '{x}' not found."
        }

    if y and y not in available_columns:
        return {
            "success": False,
            "error": f"Y column '{y}' not found."
        }

    try:
        if chart_type == "bar":

            if not x or not y:
                return {
                    "success": False,
                    "error": "Bar chart requires x and y columns."
                }

            figure = px.bar(
                data,
                x=x,
                y=y,
                title=title
            )

        elif chart_type == "line":

            if not x or not y:
                return {
                    "success": False,
                    "error": "Line chart requires x and y columns."
                }

            figure = px.line(
                data,
                x=x,
                y=y,
                title=title,
                markers=True
            )

        elif chart_type == "pie":

            if not x or not y:
                return {
                    "success": False,
                    "error": "Pie chart requires x and y columns."
                }

            figure = px.pie(
                data,
                names=x,
                values=y,
                title=title
            )

        elif chart_type == "scatter":

            if not x or not y:
                return {
                    "success": False,
                    "error": "Scatter plot requires x and y columns."
                }

            figure = px.scatter(
                data,
                x=x,
                y=y,
                title=title
            )

        # Convert Plotly figure to embeddable HTML
        chart_html = figure.to_html(
            full_html=False,
            include_plotlyjs=True
        )

        return {
            "success": True,
            "chart_type": chart_type,
            "title": title,
            "x": x,
            "y": y,
            "html": chart_html
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
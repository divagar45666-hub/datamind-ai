import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px


# ============================================================
# PROJECT ROOT
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.agent import run_agent


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="DataMind AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM UI
# ============================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        margin-bottom: 0;
    }

    .subtitle {
        color: #888;
        font-size: 1.05rem;
        margin-bottom: 25px;
    }

    .metric-card {
        padding: 18px;
        border-radius: 14px;
        border: 1px solid rgba(128,128,128,0.25);
        margin-bottom: 10px;
    }

    .chart-title {
        font-size: 1.4rem;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">📊 DataMind AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Ask questions about your database using natural language.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ============================================================
# BAR CHART FUNCTION
# ============================================================

def show_bar_chart(data):

    if not data:
        return

    try:

        df = pd.DataFrame(data)

        if df.empty or len(df.columns) < 2:
            return

        # ----------------------------------------------------
        # Find text/categorical column
        # ----------------------------------------------------

        x_column = None

        for column in df.columns:

            if (
                df[column].dtype == "object"
                or isinstance(df[column].iloc[0], str)
            ):
                x_column = column
                break

        # ----------------------------------------------------
        # Find numeric column
        # ----------------------------------------------------

        y_column = None

        for column in df.columns:

            if column == x_column:
                continue

            if pd.api.types.is_numeric_dtype(df[column]):
                y_column = column
                break

        # ----------------------------------------------------
        # Nothing suitable for chart
        # ----------------------------------------------------

        if not x_column or not y_column:
            return

        # ----------------------------------------------------
        # Fancy chart title
        # ----------------------------------------------------

        readable_y = y_column.replace("_", " ").title()

        st.markdown(
            '<div class="chart-title">📈 Data Visualization</div>',
            unsafe_allow_html=True
        )

        # ----------------------------------------------------
        # Plotly interactive bar chart
        # ----------------------------------------------------

        fig = px.bar(
            df,
            x=x_column,
            y=y_column,
            title=f"{readable_y} by {x_column.replace('_', ' ').title()}",
            text=y_column
        )

        fig.update_traces(
            texttemplate="%{text:,.0f}",
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                + readable_y
                + ": %{y:,.2f}"
                + "<extra></extra>"
            )
        )

        fig.update_layout(
            height=500,
            xaxis_title=x_column.replace("_", " ").title(),
            yaxis_title=readable_y,
            showlegend=False,
            margin=dict(
                l=20,
                r=20,
                t=70,
                b=40
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "displayModeBar": True,
                "scrollZoom": True
            }
        )

    except Exception as e:

        st.warning(
            f"Could not generate chart: {e}"
        )


# ============================================================
# DISPLAY RESULT
# ============================================================

def display_result(result):

    if not isinstance(result, dict):
        st.error("Invalid response from DataMind.")
        return

    if not result.get("success", False):

        st.error(
            result.get(
                "error",
                "Something went wrong."
            )
        )

        return

    answer = result.get(
        "answer",
        "No answer generated."
    )

    data = result.get(
        "data",
        []
    )

    tools = result.get(
        "tools_used",
        []
    )

    # --------------------------------------------------------
    # ANSWER
    # --------------------------------------------------------

    st.markdown(answer)

    # --------------------------------------------------------
    # DATA
    # --------------------------------------------------------

    if data:

        st.markdown("### 📋 Results")

        df = pd.DataFrame(data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # ----------------------------------------------------
        # BAR GRAPH
        # ----------------------------------------------------

        show_bar_chart(data)

    # --------------------------------------------------------
    # TOOLS
    # --------------------------------------------------------

    if tools:

        st.caption(
            "🔧 Tools used: "
            + ", ".join(tools)
        )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("📊 DataMind AI")

    st.success("🟢 Local AI")

    st.write("**Model**")
    st.code("qwen2.5:7b")

    st.write("**Database**")
    st.code("SQLite")

    st.divider()

    st.subheader("💡 Try asking")

    examples = [
        "Show me the top 5 products by revenue.",
        "Which products are the most expensive?",
        "Which customer spent the most?",
        "What is our total revenue?",
        "How many orders do we have?"
    ]

    for example in examples:

        if st.button(
            example,
            use_container_width=True
        ):

            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": example
                }
            )

            result = run_agent(example)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "result": result
                }
            )

            st.rerun()

    st.divider()

    if st.button(
        "🗑️ Clear conversation",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()


# ============================================================
# PREVIOUS MESSAGES
# ============================================================

for message in st.session_state.messages:

    if message["role"] == "user":

        with st.chat_message("user"):

            st.write(
                message["content"]
            )

    else:

        with st.chat_message("assistant"):

            result = message.get(
                "result",
                {}
            )

            display_result(result)


# ============================================================
# CHAT INPUT
# ============================================================

prompt = st.chat_input(
    "Ask DataMind about your database..."
)


if prompt:

    # --------------------------------------------------------
    # USER MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user"):

        st.write(prompt)

    # --------------------------------------------------------
    # AGENT
    # --------------------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner(
            "DataMind is analyzing your database..."
        ):

            try:

                result = run_agent(prompt)

                display_result(result)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "result": result
                    }
                )

            except Exception as e:

                st.error(
                    f"Agent error: {e}"
                )

    st.rerun()
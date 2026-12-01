import pandas as pd
import streamlit as st

from ui.session import get_statistics

from ui.components import page_header


def analytics_page():

    page_header(

        "Workspace Analytics",

        "Monitor AI usage, reliability and performance."
    )

    statistics = get_statistics()

    columns = st.columns(4)

    columns[0].metric(

        "AI Requests",

        statistics["total_requests"]
    )

    columns[1].metric(

        "Successful",

        statistics["operations"]
    )

    columns[2].metric(

        "Failed",

        statistics["failed_operations"]
    )

    columns[3].metric(

        "Success Rate",

        f"{statistics['success_rate']}%"
    )

    st.write("")

    columns = st.columns(3)

    columns[0].metric(

        "Total Tokens",

        f"{statistics['total_tokens']:,}"
    )

    columns[1].metric(

        "Average Response",

        f"{statistics['average_response_time']}s"
    )

    columns[2].metric(

        "Available Exports",

        statistics["exports"]
    )

    operations = st.session_state.operations

    if not operations:

        st.info(
            "Run successful AI operations "
            "to view performance charts."
        )

        return

    dataframe = pd.DataFrame(operations)

    left, right = st.columns(2)

    with left:

        st.subheader("Tokens by Feature")

        st.bar_chart(

            dataframe.groupby(
                "Feature"
            )["Total Tokens"].sum(),

            color="#245C43"
        )

    with right:

        st.subheader("Average Response Time")

        st.bar_chart(

            dataframe.groupby(
                "Feature"
            )["Response Time"].mean(),

            color="#548C69"
        )

    st.subheader("Token Consumption")

    history = dataframe[
        ["Input Tokens", "Output Tokens"]
    ].copy()

    history.index = range(
        1,
        len(history) + 1
    )

    history.index.name = "Operation"

    st.line_chart(history)

    st.subheader("Request Outcomes")

    outcomes = pd.DataFrame({

        "Status": [
            "Successful",
            "Failed"
        ],

        "Count": [
            statistics["operations"],
            statistics["failed_operations"]
        ]
    })

    st.bar_chart(

        outcomes.set_index("Status"),

        color="#245C43"
    )

    st.subheader("Recent Successful Operations")

    st.dataframe(

        dataframe,

        hide_index=True,

        use_container_width=True
    )

    st.caption(
        "Charts use the latest 500 successful operations. "
        "Workspace totals include all recorded operations. "
        "Internal API retries and failed-request token "
        "consumption are not included in token totals."
    )
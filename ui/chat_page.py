import tempfile

import streamlit as st

from core.conversation_engine import ConversationEngine

from utils.security import validate_question

from utils.error_handler import get_error_message

from ui.session import (
    materialize_documents,
    check_ai_access,
    record_operation,
    record_failure
)

from ui.components import (
    page_header,
    require_documents,
    select_documents,
    render_sources,
    render_export
)


def document_chat_page():

    page_header(
        "Document Chat",
        "Ask questions and continue conversations "
        "with AI memory."
    )

    if not require_documents():

        return

    selected = select_documents(
        "chat_documents",
        multiple=True
    )

    if st.button(

        "Start New Conversation",

        type="primary"
    ):

        if not selected:

            st.warning(
                "Select at least one document."
            )

        else:

            try:

                with st.spinner(
                    "Preparing documents..."
                ):

                    with tempfile.TemporaryDirectory() as folder:

                        paths = materialize_documents(
                            selected,
                            folder
                        )

                        engine = ConversationEngine(paths)

                    st.session_state.chat_engine = engine

                    st.session_state.chat_document_ids = (
                        selected.copy()
                    )

                st.success(
                    "Conversation initialized."
                )

            except Exception as error:

                st.error(
                    get_error_message(error)
                )

    engine = st.session_state.chat_engine

    if engine is None:

        st.info(
            "Start a conversation to begin."
        )

        return

    if selected != st.session_state.chat_document_ids:

        st.warning(
            "Document selection changed. "
            "Start a new conversation."
        )

        return

    st.caption(

        "Active documents: " +

        ", ".join(
            source["filename"]
            for source in engine.get_sources()
        )
    )

    if st.button("Reset Chat"):

        engine.clear_chat()

        st.rerun()

    for turn in engine.get_history():

        with st.chat_message("user"):

            st.text(turn["question"])

        with st.chat_message("assistant"):

            response = turn["response"]

            st.text(response["answer"])

            render_sources(response)

    question = st.chat_input(

        "Ask anything about your documents...",

        max_chars=4000
    )

    if question:

        try:

            question = validate_question(question)

            check_ai_access()

        except PermissionError:

            st.warning(
                "Enable AI processing consent first."
            )

            return

        except Exception as error:

            st.warning(
                get_error_message(error)
            )

            return

        try:

            with st.spinner(
                "LeafSift is thinking..."
            ):

                result = engine.ask(question)

                record_operation(
                    "Document Chat",
                    result
                )

            st.rerun()

        except Exception as error:

            record_failure("Document Chat")

            st.error(
                get_error_message(error)
            )

    statistics = engine.get_statistics()

    if statistics["total_turns"]:

        columns = st.columns(3)

        columns[0].metric(

            "Conversation Turns",

            statistics["total_turns"]
        )

        columns[1].metric(

            "Total Tokens",

            statistics["total_tokens"]
        )

        columns[2].metric(

            "Average Response",

            f"{statistics['average_response_time']}s"
        )

        render_export(

            "conversation",

            engine.get_conversation(),

            "conversation_export"
        )

        with st.expander("Export Latest Answer"):

            latest = engine.get_history()[-1]

            render_export(

                "chat",

                latest["response"],

                "chat_export",

                question=latest["question"]
            )
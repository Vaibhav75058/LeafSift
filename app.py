from pathlib import Path

import streamlit as st


st.set_page_config(

    page_title="LeafSift | Document Intelligence",

    page_icon="🌿",

    layout="wide",

    initial_sidebar_state="expanded"
)


from ui.styles import apply_styles

from ui.session import (
    initialize_session,
    navigate,
    clear_workspace
)

from core.gemini_client import (
    get_model,
    is_api_configured
)

from ui.chat_page import document_chat_page

from ui.analytics_page import analytics_page

from ui.pages import (
    dashboard_page,
    document_manager_page,
    summarizer_page,
    data_extraction_page,
    invoice_analyzer_page,
    table_extraction_page,
    comparison_page,
    export_center_page
)


ROOT_DIR = Path(__file__).resolve().parent

LOGO_PATH = (
    ROOT_DIR
    / "assets"
    / "branding"
    / "logo.svg"
)


initialize_session()

apply_styles()


PAGES = {

    "Dashboard": dashboard_page,

    "Document Manager": document_manager_page,

    "Document Chat": document_chat_page,

    "AI Summarizer": summarizer_page,

    "Data Extraction": data_extraction_page,

    "Invoice Analyzer": invoice_analyzer_page,

    "Table Extraction": table_extraction_page,

    "Compare Documents": comparison_page,

    "Analytics": analytics_page,

    "Export Center": export_center_page
}


ICONS = {

    "Dashboard": "▦",

    "Document Manager": "▱",

    "Document Chat": "≡",

    "AI Summarizer": "≣",

    "Data Extraction": "⌕",

    "Invoice Analyzer": "▤",

    "Table Extraction": "▦",

    "Compare Documents": "⇄",

    "Analytics": "▥",

    "Export Center": "↓"
}


with st.sidebar:

    logo_col, name_col = st.columns(

        [1, 4],

        gap="small",

        vertical_alignment="center"
    )

    with logo_col:

        if LOGO_PATH.is_file():

            st.image(

                str(LOGO_PATH),

                width=42
            )

        else:

            st.write("🌿")

    with name_col:

        st.html(
            '<div class="brand-name">LeafSift</div>'
        )

    st.html("""
<div class="tagline">
    UPLOAD. UNDERSTAND. EXTRACT.
</div>

<div class="sidebar-label">
    WORKSPACE
</div>
""")

    for page in PAGES:

        st.button(

            f"{ICONS[page]}    {page}",

            key=f"nav_{page}",

            type=(
                "primary"
                if st.session_state.page == page
                else "secondary"
            ),

            on_click=navigate,

            args=(page,),

            use_container_width=True
        )

    st.divider()

    if is_api_configured():

        st.html("""
<div style="
    display:flex;
    align-items:center;
    gap:8px;
    color:#B6D6C1;
    font-size:13px;
">
    <span style="
        width:8px;
        height:8px;
        border-radius:50%;
        background:#91CBA3;
    "></span>

    Gemini API configured
</div>
""")

    else:

        st.warning(
            "Gemini API key is missing."
        )

    st.caption(get_model())

    st.divider()

    with st.expander("Privacy & AI Settings"):

        st.caption(
            "AI operations send selected document "
            "content and questions to Google Gemini. "
            "Only upload documents you are authorized "
            "to process."
        )

        st.checkbox(

            "Allow AI document processing",

            key="api_consent"
        )

        remaining = (
            st.session_state.request_limiter.remaining()
        )

        st.caption(
            f"AI requests remaining: {remaining}/6"
        )

        confirmed = st.checkbox(

            "Confirm workspace reset",

            key="sidebar_reset_confirmation"
        )

        st.button(

            "Reset Workspace",

            key="sidebar_reset",

            disabled=not confirmed,

            on_click=clear_workspace,

            use_container_width=True
        )


selected_page = st.session_state.page


try:

    PAGES[selected_page]()

except Exception:

    st.error(
        "This page could not be loaded. "
        "Try reopening the page or resetting "
        "your workspace."
    )


st.html("""
<div class="footer">
    LeafSift · AI-Powered Multimodal Document Intelligence
</div>
""")
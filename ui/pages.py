
import pandas as pd
import streamlit as st

from core.chat_engine import prepare_documents
from core.summarizer import generate_summary
from core.extractor import extract_document_info
from core.custom_extractor import extract_custom_fields
from core.invoice_extractor import extract_invoice
from core.table_extractor import extract_tables
from core.comparison_engine import compare_documents

from core.comparison_exporter import (
    comparison_to_dataframe,
    comparison_evidence_dataframe
)

from ui.session import (
    navigate,
    remove_document,
    clear_workspace,
    get_result,
    get_statistics
)

from ui.components import (
    page_header,
    upload_documents,
    require_documents,
    select_documents,
    run_operation,
    render_analytics,
    render_export,
    render_key_values,
    render_list
)


# ========================================
# DASHBOARD
# ========================================

def dashboard_page():

    st.markdown("""
    <div class="breadcrumb">
        WORKSPACE / OVERVIEW
    </div>

    <div class="dashboard-heading">
        Document Intelligence
    </div>

    <div class="dashboard-description">
        Turn complex documents into actionable information.
    </div>
    """, unsafe_allow_html=True)

    statistics = get_statistics()

    columns = st.columns(4)

    columns[0].metric(
        "Documents",
        statistics["documents"]
    )

    columns[1].metric(
        "AI Operations",
        statistics["operations"]
    )

    columns[2].metric(
        "Tokens Used",
        f"{statistics['total_tokens']:,}"
    )

    columns[3].metric(
        "Exports",
        statistics["exports"]
    )

    st.write("")

    upload_documents("dashboard_upload")

    st.subheader("Explore your workspace")

    features = [

        (
            "≡",
            "Document Chat",
            "Ask questions with AI memory."
        ),

        (
            "≣",
            "AI Summarizer",
            "Understand documents faster."
        ),

        (
            "⌕",
            "Data Extraction",
            "Extract structured information."
        ),

        (
            "▤",
            "Invoice Analyzer",
            "Validate financial information."
        ),

        (
            "▦",
            "Table Extraction",
            "Convert tables into datasets."
        ),

        (
            "⇄",
            "Compare Documents",
            "Discover differences and conflicts."
        )
    ]

    for index in range(0, len(features), 3):

        columns = st.columns(3)

        for column, feature in zip(
            columns,
            features[index:index + 3]
        ):

            icon, title, description = feature

            with column:

                with st.container(border=True):

                    st.markdown(
                        f'<div class="feature-icon">'
                        f'{icon}</div>',
                        unsafe_allow_html=True
                    )

                    st.button(
                        title,
                        key=f"feature_{title}",
                        on_click=navigate,
                        args=(title,),
                        use_container_width=True
                    )

                    st.markdown(
                        f'<div class="feature-description">'
                        f'{description}</div>',
                        unsafe_allow_html=True
                    )

    st.caption(
        "Documents are sent to Gemini when AI features "
        "are used. Upload only files you are authorized "
        "to process."
    )


# ========================================
# DOCUMENT MANAGER
# ========================================

def document_manager_page():

    page_header(
        "Document Manager",
        "Upload, organize and manage your documents."
    )

    upload_documents("manager_upload")

    st.caption(
        "Maximum 5 documents · 10 MB per file · "
        "20 MB combined"
    )

    st.subheader("Your Documents")

    documents = st.session_state.documents

    if not documents:

        st.info("No documents uploaded.")

        return

    st.caption(
        "Removing a document clears AI results, "
        "chat history and available exports."
    )

    for document in documents:

        with st.container(border=True):

            left, right = st.columns([5, 1])

            with left:

                st.write(document["filename"])

                st.caption(
                    f"{document['extension'].upper()} | "
                    f"{document['size'] / 1024:.2f} KB"
                )

            with right:

                if st.button(
                    "Remove",
                    key=f"remove_{document['id']}"
                ):

                    remove_document(document["id"])

                    st.rerun()

            if document["extension"] in {
                ".jpg", ".jpeg", ".png", ".webp"
            }:

                with st.expander("Image Preview"):

                    st.image(
                        document["content"],
                        width=350
                    )

            elif document["extension"] in {
                ".txt", ".csv"
            }:

                with st.expander("Text Preview"):

                    st.text(
                        document["content"].decode(
                            "utf-8-sig",
                            errors="replace"
                        )[:10000]
                    )

            st.download_button(
                "Download Original",
                data=document["content"],
                file_name=document["filename"],
                mime="application/octet-stream",
                key=f"original_{document['id']}"
            )

    st.divider()

    confirmed = st.checkbox(
        "I want to clear all workspace data."
    )

    if st.button(
        "Clear Workspace",
        disabled=not confirmed
    ):

        clear_workspace()

        st.rerun()


# ========================================
# DOCUMENT CHAT
# ========================================



# ========================================
# AI SUMMARIZER
# ========================================

def summarizer_page():

    page_header(
        "AI Summarizer",
        "Generate intelligent document summaries."
    )

    if not require_documents():
        return

    selected = select_documents(
        "summary_documents",
        multiple=True
    )

    columns = st.columns(3)

    summary_type = columns[0].selectbox(
        "Summary Type",
        [
            "executive",
            "detailed",
            "key_takeaways",
            "action_items",
            "study_notes",
            "research"
        ],
        format_func=lambda value: (
            value.replace("_", " ").title()
        )
    )

    length = columns[1].selectbox(
        "Length",
        ["short", "medium", "detailed"],
        index=1
    )

    language = columns[2].selectbox(
        "Language",
        ["english", "hindi", "hinglish"]
    )

    if st.button(
        "Generate Summary",
        type="primary",
        use_container_width=True
    ):

        run_operation(
            selected,

            lambda paths: generate_summary(
                prepare_documents(paths),
                summary_type=summary_type,
                length=length,
                language=language
            ),

            "summary",
            "AI Summarizer"
        )

    result = get_result("summary")

    if result:

        st.caption("Last generated summary")

        st.subheader("Generated Summary")

        st.markdown(result["summary"])

        columns = st.columns(2)

        columns[0].metric(
            "Words",
            result.get("word_count", 0)
        )

        columns[1].metric(
            "Characters",
            result.get("character_count", 0)
        )

        render_analytics(result)

        render_export(
            "summary",
            result,
            "summary_export"
        )


# ========================================
# DATA EXTRACTION
# ========================================

def data_extraction_page():

    page_header(
        "Data Extraction",
        "Extract document metadata and custom fields."
    )

    if not require_documents():
        return

    metadata_tab, custom_tab = st.tabs([
        "Document Metadata",
        "Custom Fields"
    ])

    with metadata_tab:

        selected = select_documents(
            "metadata_documents",
            multiple=True
        )

        if st.button(
            "Extract Document Information",
            type="primary"
        ):

            run_operation(
                selected,

                lambda paths: extract_document_info(
                    prepare_documents(paths)
                ),

                "metadata",
                "Document Metadata"
            )

        result = get_result("metadata")

        if result:

            st.caption("Last generated extraction")

            data = result["data"]

            render_key_values(data)

            render_list(
                "Key Points",
                data.get("key_points", [])
            )

            render_list(
                "Keywords",
                data.get("keywords", [])
            )

            render_list(
                "Missing Fields",
                data.get("missing_fields", [])
            )

            render_list(
                "Source Files",
                data.get("source_files", [])
            )

            render_analytics(result)

            render_export(
                "document",
                result,
                "metadata_export"
            )

    with custom_tab:

        selected = select_documents(
            "custom_document"
        )

        fields_input = st.text_area(
            "Fields to extract",
            placeholder=(
                "Employee Name\n"
                "Annual Salary\n"
                "Joining Date\n"
                "Notice Period"
            ),
            height=150
        )

        st.caption(
            "Enter one field per line. Maximum 30 fields."
        )

        if st.button(
            "Extract Custom Fields",
            type="primary"
        ):

            fields = [
                field.strip()
                for field in fields_input.splitlines()
                if field.strip()
            ]

            if not fields:

                st.warning("Enter at least one field.")

            else:

                run_operation(
                    selected,

                    lambda paths: extract_custom_fields(
                        paths[0],
                        fields
                    ),

                    "custom_fields",
                    "Custom Field Extraction"
                )

        result = get_result("custom_fields")

        if result:

            st.caption(
                "Last extraction: " +
                result["data"]["source_file"]
            )

            columns = st.columns(4)

            columns[0].metric(
                "Total",
                result["total_fields"]
            )

            columns[1].metric(
                "Found",
                result["found_fields"]
            )

            columns[2].metric(
                "Not Found",
                result["not_found_fields"]
            )

            columns[3].metric(
                "Uncertain",
                result["uncertain_fields"]
            )

            st.dataframe(
                pd.DataFrame(result["data"]["fields"]),
                hide_index=True,
                use_container_width=True
            )

            render_list(
                "Extraction Notes",
                result["data"].get("notes", [])
            )

            render_analytics(result)

            render_export(
                "custom_fields",
                result,
                "custom_export"
            )


# ========================================
# INVOICE ANALYZER
# ========================================

def invoice_analyzer_page():

    page_header(
        "Invoice Analyzer",
        "Extract invoice details and validate totals."
    )

    if not require_documents():
        return

    selected = select_documents("invoice_document")

    if st.button(
        "Analyze Invoice",
        type="primary",
        use_container_width=True
    ):

        run_operation(
            selected,

            lambda paths: extract_invoice(paths[0]),

            "invoice",
            "Invoice Analyzer"
        )

    result = get_result("invoice")

    if not result:
        return

    data = result["data"]
    validation = result["validation"]

    st.caption(
        "Last analyzed file: " + data["source_file"]
    )

    columns = st.columns(3)

    currency = data.get("currency") or ""

    for column, label, field in zip(
        columns,
        ["Subtotal", "Tax Amount", "Grand Total"],
        ["subtotal", "tax_amount", "grand_total"]
    ):

        value = data.get(field)

        column.metric(
            label,

            f"{currency} {value:,.2f}"
            if value is not None
            else "Not available"
        )

    status = validation["status"]

    if status == "verified":

        st.success("Available arithmetic checks passed.")

    elif status == "discrepancy_detected":

        st.error("Financial discrepancies detected.")

    else:

        st.warning("Financial totals partially verified.")

    details, items, checks = st.tabs([
        "Invoice Details",
        "Line Items",
        "Financial Validation"
    ])

    with details:

        render_key_values(data)

    with items:

        st.dataframe(
            pd.DataFrame(data["line_items"]),
            hide_index=True,
            use_container_width=True
        )

    with checks:

        columns = st.columns(3)

        columns[0].metric(
            "Checks",
            validation["total_checks"]
        )

        columns[1].metric(
            "Passed",
            validation["passed_checks"]
        )

        columns[2].metric(
            "Failed",
            validation["failed_checks"]
        )

        st.dataframe(
            pd.DataFrame(validation["checks"]),
            hide_index=True,
            use_container_width=True
        )

        for warning in validation.get("warnings", []):
            st.warning(warning)

    render_list(
        "Missing Information",
        data.get("missing_fields", [])
    )

    render_list(
        "Extraction Notes",
        data.get("notes", [])
    )

    st.caption(
        "Arithmetic validation does not establish "
        "invoice authenticity or tax compliance."
    )

    render_analytics(result)

    render_export(
        "invoice",
        result,
        "invoice_export"
    )

    with st.expander("Export Only Line Items"):

        render_export(
            "invoice_items",
            result,
            "invoice_items_export"
        )


# ========================================
# TABLE EXTRACTION
# ========================================

def table_extraction_page():

    page_header(
        "Table Extraction",
        "Convert document tables into structured datasets."
    )

    if not require_documents():
        return

    selected = select_documents("table_document")

    if st.button(
        "Extract Tables",
        type="primary",
        use_container_width=True
    ):

        run_operation(
            selected,

            lambda paths: extract_tables(paths[0]),

            "tables",
            "Table Extraction"
        )

    result = get_result("tables")

    if not result:
        return

    st.caption(
        "Last extraction: " + result["source_file"]
    )

    columns = st.columns(3)

    columns[0].metric(
        "Tables Detected",
        result["table_count"]
    )

    columns[1].metric(
        "Valid Tables",
        result["valid_table_count"]
    )

    columns[2].metric(
        "Total Rows",
        result["total_rows"]
    )

    if not result["tables"]:

        st.info("No tables detected.")

        return

    for table in result["tables"]:

        table_id = table["table_id"]

        data = table["data"]

        validation = table["validation"]

        with st.container(border=True):

            st.subheader(
                f"Table {table_id}: {data['table_name']}"
            )

            if data.get("page_number"):

                st.caption(
                    f"Reported page: {data['page_number']}"
                )

            if validation["status"] == "invalid":

                st.error("Invalid table structure.")

                for error in validation["errors"]:
                    st.write(error)

                continue

            st.dataframe(
                table["dataframe"],
                hide_index=True,
                use_container_width=True
            )

            for warning in validation.get("warnings", []):
                st.warning(warning)

            render_export(
                "table",
                result,
                f"table_export_{table_id}",
                table_id=table_id
            )

    if result["valid_table_count"]:

        st.subheader("Export All Tables")

        render_export(
            "all_tables",
            result,
            "all_tables_export"
        )

    render_list(
        "Extraction Notes",
        result.get("notes", [])
    )

    render_analytics(result)


# ========================================
# DOCUMENT COMPARISON
# ========================================

def comparison_page():

    page_header(
        "Compare Documents",
        "Discover similarities, differences and conflicts."
    )

    if not require_documents(2):
        return

    selected = select_documents(
        "comparison_documents",
        multiple=True,
        minimum=2
    )

    mode = st.radio(
        "Comparison Mode",
        ["Automatic", "Custom Criteria"],
        horizontal=True
    )

    criteria = None

    if mode == "Custom Criteria":

        criteria_input = st.text_area(
            "Comparison criteria",
            placeholder=(
                "Annual Salary\n"
                "Notice Period\n"
                "Work Mode"
            )
        )

        criteria = [
            item.strip()
            for item in criteria_input.splitlines()
            if item.strip()
        ]

    if st.button(
        "Compare Documents",
        type="primary",
        use_container_width=True
    ):

        if len(selected) < 2:

            st.warning("Select at least two documents.")

        elif mode == "Custom Criteria" and not criteria:

            st.warning("Enter comparison criteria.")

        else:

            run_operation(
                selected,

                lambda paths: compare_documents(
                    paths,
                    criteria=criteria
                ),

                "comparison",
                "Document Comparison"
            )

    result = get_result("comparison")

    if not result:
        return

    st.caption(
        "Last comparison: " +
        ", ".join(
            source["filename"]
            for source in result["sources"]
        )
    )

    labels = [
        "Similar",
        "Different",
        "Conflicts",
        "Missing",
        "Uncertain"
    ]

    counts = [
        result["similar_count"],
        result["different_count"],
        result["conflict_count"],
        result["missing_count"],
        result["uncertain_count"]
    ]

    columns = st.columns(5)

    for column, label, count in zip(
        columns, labels, counts
    ):

        column.metric(label, count)

    st.subheader("Comparison Overview")

    st.write(result["data"]["overview"])

    st.subheader("Side-by-Side Comparison")

    st.dataframe(
        comparison_to_dataframe(result),
        hide_index=True,
        use_container_width=True
    )

    chart = pd.DataFrame({
        "Classification": labels,
        "Count": counts
    })

    st.bar_chart(
        chart.set_index("Classification"),
        color="#245C43"
    )

    with st.expander("Supporting Evidence"):

        st.dataframe(
            comparison_evidence_dataframe(result),
            hide_index=True,
            use_container_width=True
        )

    for field in [
        "similarities",
        "differences",
        "conflicts",
        "missing_information",
        "notes"
    ]:

        render_list(
            field.replace("_", " ").title(),
            result["data"].get(field, [])
        )

    st.subheader("Conclusion")

    st.write(result["data"]["conclusion"])

    st.caption(
        "Review AI-generated classifications and "
        "evidence against the original documents."
    )

    render_analytics(result)

    render_export(
        "comparison",
        result,
        "comparison_export"
    )


# ========================================
# ANALYTICS
# ========================================



# ========================================
# EXPORT CENTER
# ========================================

def export_center_page():

    page_header(
        "Export Center",
        "Access and download your generated reports."
    )

    downloads = st.session_state.downloads

    if not downloads:

        st.info("No exports generated yet.")

        return

    columns = st.columns(2)

    columns[0].metric(
        "Available Files",
        len(downloads)
    )

    total_size = sum(
        item["size_bytes"]
        for item in downloads
    )

    columns[1].metric(
        "Total Size",
        f"{total_size / 1024:.2f} KB"
    )

    for item in reversed(downloads):

        with st.container(border=True):

            left, right = st.columns([4, 1])

            with left:

                st.write(item["filename"])

                st.caption(
                    f"{item['size_bytes'] / 1024:.2f} KB"
                )

            with right:

                st.download_button(
                    "Download",
                    data=item["data"],
                    file_name=item["filename"],
                    mime=item["mime_type"],
                    key=f"download_{item['id']}"
                )

    if st.button("Clear Export History"):

        st.session_state.downloads = []

        st.rerun()
import tempfile
import logging
import hashlib

from pathlib import Path

import pandas as pd
import streamlit as st

from core.document_handler import SUPPORTED_TYPES

from core.export_manager import (
    export_result,
    get_supported_formats
)

from utils.download_utils import prepare_download

from utils.error_handler import get_error_message

from ui.session import (
    save_documents,
    get_document_ids,
    document_label,
    materialize_documents,
    store_result,
    store_download,
    clear_result,
    check_ai_access,
    record_failure
)


logger = logging.getLogger(__name__)


def page_header(title, description):

    st.html(
        '<div class="breadcrumb">WORKSPACE</div>'
    )

    st.title(title)

    st.caption(description)

    st.divider()


def upload_documents(key):

    files = st.file_uploader(

        "Upload your documents",

        type=[
            extension.lstrip(".")
            for extension in SUPPORTED_TYPES
        ],

        accept_multiple_files=True,

        key=(
            f"{key}_"
            f"{st.session_state.uploader_version}"
        )
    )

    st.caption(
        "PDF · Images · Word · Excel · "
        "PowerPoint · CSV · TXT"
    )

    if st.button(

        "Add Documents",

        key=f"{key}_add",

        type="primary",

        use_container_width=True
    ):

        try:

            count = save_documents(files)

            if count:

                st.session_state.uploader_version += 1

                st.rerun()

            else:

                st.info(
                    "Documents already uploaded."
                )

        except ValueError as error:

            st.error(str(error))

        except Exception:

            logger.warning(
                "Document upload failed."
            )

            st.error(
                "Invalid or unreadable document."
            )


def require_documents(minimum=1):

    if len(get_document_ids()) < minimum:

        st.warning(
            f"Upload at least {minimum} document(s) "
            "from Dashboard or Document Manager."
        )

        return False

    if not st.session_state.api_consent:

        st.info(
            "Enable AI processing consent "
            "in the sidebar to use this feature."
        )

        return False

    return True


def select_documents(
    key,
    multiple=False,
    minimum=1
):

    ids = get_document_ids()

    if multiple:

        selected = st.multiselect(

            "Select documents",

            options=ids,

            default=ids[:minimum],

            format_func=document_label,

            key=key
        )

    else:

        document = st.selectbox(

            "Select document",

            options=ids,

            format_func=document_label,

            key=key
        )

        selected = [document] if document else []

    selection_results = {

        "summary_documents": "summary",

        "metadata_documents": "metadata",

        "custom_document": "custom_fields",

        "invoice_document": "invoice",

        "table_document": "tables",

        "comparison_documents": "comparison"
    }

    tracking_key = f"previous_selection_{key}"

    previous = st.session_state.get(tracking_key)

    if previous is not None and previous != selected:

        result_key = selection_results.get(key)

        if result_key:

            clear_result(result_key)

    st.session_state[tracking_key] = selected.copy()

    return selected


def run_operation(
    document_ids,
    operation,
    result_key,
    feature
):

    clear_result(result_key)

    if not document_ids:

        st.warning("Select documents first.")

        return None

    try:

        check_ai_access()

    except PermissionError:

        st.warning(
            "Enable AI processing consent first."
        )

        return None

    except Exception as error:

        st.warning(get_error_message(error))

        return None

    try:

        with st.spinner(
            "LeafSift AI is processing..."
        ):

            with tempfile.TemporaryDirectory() as folder:

                paths = materialize_documents(
                    document_ids,
                    folder
                )

                result = operation(paths)

            store_result(
                result_key,
                result,
                feature,
                document_ids=document_ids
            )

        st.success("Processing completed.")

        st.caption(
            "Processed documents: " +

            ", ".join(
                st.session_state.result_sources[
                    result_key
                ]
            )
        )

        return result

    except Exception as error:

        record_failure(feature)

        logger.warning(
            "AI operation failed: %s",
            type(error).__name__
        )

        st.error(
            get_error_message(error)
        )

        return None


def render_analytics(result):

    with st.expander("Processing Analytics"):

        columns = st.columns(3)

        columns[0].metric(

            "Response Time",

            f"{result.get('response_time') or 0}s"
        )

        columns[1].metric(

            "Input Tokens",

            result.get("input_tokens") or 0
        )

        columns[2].metric(

            "Output Tokens",

            result.get("output_tokens") or 0
        )

        st.caption(
            f"Model: {result.get('model', 'Unknown')}"
        )


def render_sources(result):

    sources = result.get("sources", [])

    if sources:

        with st.expander(
            f"Source References ({len(sources)})"
        ):

            for source in sources:

                st.text(source["filename"])

                if source.get("page_number"):

                    st.caption(
                        f"Reported page: "
                        f"{source['page_number']}"
                    )

                st.text(source["evidence"])

                status = source.get("evidence_status")

                if status == "matched":

                    st.success(
                        "Evidence matched extracted text."
                    )

                elif status == "not_matched":

                    st.warning(
                        "Evidence could not be matched."
                    )

                else:

                    st.info(
                        "Reference is unverified."
                    )

                st.divider()

    for warning in result.get("warnings", []):

        st.warning(warning)


def get_export_origin(
    feature,
    result,
    key,
    table_id,
    question
):

    signature = repr(
        (
            feature,
            result,
            table_id,
            question
        )
    )

    digest = hashlib.sha256(
        signature.encode("utf-8")
    ).hexdigest()[:20]

    return f"{key}_{digest}"


def render_export(
    feature,
    result,
    key,
    table_id=1,
    question=None
):

    st.markdown("#### Export Results")

    origin = get_export_origin(
        feature,
        result,
        key,
        table_id,
        question
    )

    selected_format = st.selectbox(

        "Export format",

        get_supported_formats(feature),

        format_func=lambda value: (
            "Excel (.xlsx)"
            if value == "xlsx"
            else value.upper()
        ),

        key=f"{key}_format"
    )

    origin = f"{origin}_{selected_format}"

    if st.button(

        "Generate Export",

        key=f"{key}_generate"
    ):

        exported = None

        try:

            with st.spinner("Preparing export..."):

                exported = export_result(

                    feature=feature,

                    result=result,

                    export_format=selected_format,

                    table_id=table_id,

                    question=question,

                    include_download=False
                )

                download = prepare_download(exported)

                store_download(download, origin)

            st.success("Export ready.")

        except Exception as error:

            logger.warning(
                "Export failed: %s",
                type(error).__name__
            )

            st.error(
                "Unable to generate export. "
                "Check the extracted data."
            )

        finally:

            if exported:

                try:

                    Path(
                        exported["file_path"]
                    ).unlink(missing_ok=True)

                except OSError:

                    logger.warning(
                        "Temporary export cleanup failed."
                    )

    matching = [

        item

        for item in st.session_state.downloads

        if item["origin"] == origin
    ]

    if matching:

        latest = matching[-1]

        st.download_button(

            "Download Generated Export",

            data=latest["data"],

            file_name=latest["filename"],

            mime=latest["mime_type"],

            key=f"{key}_{latest['id']}"
        )


def render_key_values(data):

    rows = []

    for key, value in data.items():

        if isinstance(value, (dict, list)):

            continue

        rows.append({

            "Field": key.replace("_", " ").title(),

            "Value": (
                str(value)
                if value is not None
                else "Not available"
            )
        })

    if rows:

        st.dataframe(

            pd.DataFrame(rows),

            hide_index=True,

            use_container_width=True
        )


def render_list(title, values):

    if values:

        with st.expander(title):

            for value in values:

                st.text(str(value))
from core.table_exporter import (
    export_single_table,
    export_all_tables
)

from core.custom_exporter import (
    export_custom_fields
)

from core.invoice_exporter import (
    export_invoice,
    export_invoice_items
)

from core.document_exporter import (
    export_document_info
)

from core.summary_exporter import (
    export_summary
)

from core.chat_exporter import (
    export_chat_answer
)

from core.comparison_exporter import (
    export_comparison
)

from core.conversation_exporter import (
    export_conversation
)

from utils.download_utils import (
    prepare_download
)


EXPORT_REGISTRY = {

    "table": ["csv", "xlsx", "json"],

    "all_tables": ["xlsx"],

    "custom_fields": ["csv", "xlsx", "json"],

    "invoice": ["csv", "xlsx", "json"],

    "invoice_items": ["csv"],

    "document": ["csv", "xlsx", "json"],

    "summary": ["txt", "csv", "xlsx", "json"],

    "chat": ["txt", "csv", "xlsx", "json"],

    "comparison": ["csv", "xlsx", "json"],

    "conversation": ["txt", "csv", "xlsx", "json"]

}


def get_supported_features():

    return list(EXPORT_REGISTRY.keys())


def get_supported_formats(feature):

    if not isinstance(feature, str):

        raise ValueError(
            "Feature must be a string."
        )

    feature = feature.strip().lower()

    if feature not in EXPORT_REGISTRY:

        raise ValueError(
            f"Unsupported feature: {feature}"
        )

    return EXPORT_REGISTRY[feature].copy()


def export_result(

    feature,

    result,

    export_format="xlsx",

    table_id=1,

    question=None,

    include_download=False

):

    if not isinstance(result, dict):

        raise ValueError(
            "Result must be a dictionary."
        )

    if not isinstance(feature, str):

        raise ValueError(
            "Feature must be a string."
        )

    if not isinstance(export_format, str):

        raise ValueError(
            "Export format must be a string."
        )

    feature = feature.strip().lower()

    export_format = export_format.strip().lower()

    if export_format not in get_supported_formats(
        feature
    ):

        raise ValueError(

            f"{export_format} is not supported "

            f"for {feature}."

        )

    if feature == "table":

        exported = export_single_table(

            result,

            table_id,

            export_format

        )

    elif feature == "all_tables":

        exported = export_all_tables(result)

    elif feature == "custom_fields":

        exported = export_custom_fields(
            result,
            export_format
        )

    elif feature == "invoice":

        exported = export_invoice(
            result,
            export_format
        )

    elif feature == "invoice_items":

        exported = export_invoice_items(result)

    elif feature == "document":

        exported = export_document_info(
            result,
            export_format
        )

    elif feature == "summary":

        exported = export_summary(
            result,
            export_format
        )

    elif feature == "chat":

        exported = export_chat_answer(
            result,
            question,
            export_format
        )

    elif feature == "comparison":

        exported = export_comparison(
            result,
            export_format
        )

    elif feature == "conversation":

        exported = export_conversation(
            result,
            export_format
        )

    else:

        raise ValueError(
            "Unsupported export feature."
        )

    final_result = {

        **exported,

        "feature": feature

    }

    if include_download:

        final_result["download"] = (
            prepare_download(exported)
        )

    return final_result
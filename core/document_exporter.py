import pandas as pd

from pathlib import Path

from schemas.document_schema import DocumentInfo

from core.export_engine import (
    export_csv,
    export_json,
    export_multi_sheet_excel
)


def get_document_data(result):

    document = DocumentInfo.model_validate(
        result["data"]
    )

    return document.model_dump()


def document_metadata_dataframe(data):

    fields = {

        "Document Type": data["document_type"],

        "Title": data["title"],

        "Language": data["language"],

        "Author": data["author"],

        "Date": data["date"],

        "Summary": data["summary"],

        "Source Files": ", ".join(
            data["source_files"]
        )

    }

    return pd.DataFrame({

        "Field": list(fields.keys()),

        "Value": list(fields.values())

    })


def export_document_info(
    result,
    export_format="xlsx"
):

    export_format = export_format.lower()

    if export_format not in {
        "csv", "xlsx", "json"
    }:

        raise ValueError(
            "Unsupported export format."
        )

    data = get_document_data(result)

    source_files = data["source_files"]

    if len(source_files) == 1:

        source = Path(source_files[0]).stem

    else:

        source = "document_collection"

    filename = f"{source}_metadata"

    metadata = document_metadata_dataframe(
        data
    )

    if export_format == "json":

        return export_json(
            data,
            filename
        )

    if export_format == "csv":

        additional = pd.DataFrame({

            "Field": [
                "Key Points",
                "Keywords",
                "Missing Fields"
            ],

            "Value": [
                "\n".join(data["key_points"]),
                ", ".join(data["keywords"]),
                ", ".join(data["missing_fields"])
            ]

        })

        combined = pd.concat(
            [metadata, additional],
            ignore_index=True
        )

        return export_csv(
            combined,
            filename
        )

    sheets = {

        "Metadata": metadata,

        "Key Points": pd.DataFrame({
            "Key Point": data["key_points"]
        }),

        "Keywords": pd.DataFrame({
            "Keyword": data["keywords"]
        }),

        "Sources": pd.DataFrame({
            "Source File": data["source_files"]
        }),

        "Missing Fields": pd.DataFrame({
            "Missing Field": data["missing_fields"]
        }),

        "Analytics": pd.DataFrame({

            "Metric": [
                "Model",
                "Response Time",
                "Input Tokens",
                "Output Tokens",
                "Total Tokens"
            ],

            "Value": [
                result.get("model"),
                result.get("response_time"),
                result.get("input_tokens"),
                result.get("output_tokens"),
                result.get("total_tokens")
            ]

        })

    }

    return export_multi_sheet_excel(
        sheets,
        filename
    )
from pathlib import Path

import pandas as pd

from core.export_engine import (
    export_csv,
    export_json,
    export_multi_sheet_excel
)

from schemas.custom_schema import (
    CustomExtractionResult
)

from utils.field_validator import (
    validate_requested_fields,
    validate_extracted_fields
)


def get_validated_data(result):

    extracted = CustomExtractionResult.model_validate(
        result["data"]
    )

    data = extracted.model_dump()

    fields = data["fields"]

    requested = validate_requested_fields([
        field["field_name"]
        for field in fields
    ])

    validation = validate_extracted_fields(
        requested,
        fields
    )

    if validation["status"] == "invalid":

        raise ValueError(
            "Invalid custom extraction data."
        )

    if result.get("validation", {}).get(
        "status"
    ) == "invalid":

        raise ValueError(
            "Original extraction validation failed."
        )

    return data


def custom_fields_to_dataframe(result):

    data = get_validated_data(result)

    rows = []

    for field in data["fields"]:

        rows.append({

            "Field Name": field["field_name"],

            "Value": field["value"],

            "Status": field["status"],

            "Evidence": field["evidence"],

            "Page Number": field["page_number"],

            "Source File": data["source_file"]

        })

    return pd.DataFrame(rows)


def export_custom_fields(
    result,
    export_format="xlsx"
):

    export_format = export_format.lower()

    if export_format not in {"csv", "xlsx", "json"}:
        raise ValueError("Unsupported export format.")

    data = get_validated_data(result)

    dataframe = custom_fields_to_dataframe(
        result
    )

    source = Path(data["source_file"]).stem

    filename = f"{source}_custom_fields"

    if export_format == "csv":

        return export_csv(
            dataframe,
            filename
        )

    if export_format == "json":

        return export_json(
            data,
            filename
        )

    found = sum(
        field["status"] == "found"
        for field in data["fields"]
    )

    not_found = sum(
        field["status"] == "not_found"
        for field in data["fields"]
    )

    uncertain = sum(
        field["status"] == "uncertain"
        for field in data["fields"]
    )

    summary = pd.DataFrame({

        "Metric": [
            "Source File",
            "Total Fields",
            "Found Fields",
            "Not Found Fields",
            "Uncertain Fields",
            "Model",
            "Response Time",
            "Input Tokens",
            "Output Tokens",
            "Total Tokens"
        ],

        "Value": [
            data["source_file"],
            len(data["fields"]),
            found,
            not_found,
            uncertain,
            result.get("model"),
            result.get("response_time"),
            result.get("input_tokens"),
            result.get("output_tokens"),
            result.get("total_tokens")
        ]

    })

    notes = pd.DataFrame({
        "Notes": data["notes"]
    })

    sheets = {

        "Extracted Fields": dataframe,

        "Summary": summary,

        "Notes": notes

    }

    return export_multi_sheet_excel(
        sheets,
        filename
    )
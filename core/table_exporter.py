from pathlib import Path

import pandas as pd

from core.export_engine import (
    export_csv,
    export_excel,
    export_multi_sheet_excel,
    export_json
)

from utils.table_validator import (
    validate_table,
    table_to_dataframe
)

from utils.export_utils import unique_sheet_name


def get_exportable_tables(result):

    tables = result.get("tables", [])

    if not tables:
        raise ValueError("No tables available for export.")

    valid_tables = []

    for table in tables:

        validation = validate_table(table["data"])

        if validation["status"] == "invalid":
            continue

        valid_tables.append(table)

    if not valid_tables:
        raise ValueError("No valid tables available.")

    return valid_tables


def get_table_by_id(result, table_id):

    tables = get_exportable_tables(result)

    for table in tables:

        if table["table_id"] == table_id:
            return table

    raise ValueError(
        f"Valid table with ID {table_id} not found."
    )


def export_single_table(
    result,
    table_id=1,
    export_format="xlsx"
):

    export_format = export_format.lower()

    if export_format not in {"csv", "xlsx", "json"}:
        raise ValueError("Unsupported export format.")

    table = get_table_by_id(result, table_id)

    data = table["data"]

    dataframe = table_to_dataframe(data)

    source = Path(result["source_file"]).stem

    filename = f"{source}_table_{table_id}"

    if export_format == "csv":

        return export_csv(
            dataframe,
            filename
        )

    if export_format == "xlsx":

        return export_excel(
            dataframe,
            filename,
            data["table_name"]
        )

    return export_json(
        {
            "source_file": result["source_file"],
            "table_id": table_id,
            "table": data
        },
        filename
    )


def export_all_tables(result):

    tables = get_exportable_tables(result)

    sheets = {}

    used_names = {
        "table index",
        "analytics"
    }

    table_index = []

    for table in tables:

        data = table["data"]

        sheet_name = unique_sheet_name(
            data["table_name"],
            used_names
        )

        sheets[sheet_name] = table_to_dataframe(
            data
        )

        table_index.append({
            "Table ID": table["table_id"],
            "Table Name": data["table_name"],
            "Worksheet": sheet_name,
            "Page Number": data["page_number"],
            "Rows": len(data["rows"]),
            "Columns": len(data["columns"]),
            "Notes": "; ".join(data["notes"])
        })

    index_dataframe = pd.DataFrame(
        table_index
    )

    analytics = pd.DataFrame({
        "Metric": [
            "Source File",
            "Tables Detected",
            "Tables Exported",
            "Tables Skipped",
            "Model",
            "Response Time",
            "Input Tokens",
            "Output Tokens",
            "Total Tokens"
        ],

        "Value": [
            result["source_file"],
            len(result["tables"]),
            len(tables),
            len(result["tables"]) - len(tables),
            result.get("model"),
            result.get("response_time"),
            result.get("input_tokens"),
            result.get("output_tokens"),
            result.get("total_tokens")
        ]
    })

    final_sheets = {
        "Table Index": index_dataframe,
        **sheets,
        "Analytics": analytics
    }

    source = Path(result["source_file"]).stem

    return export_multi_sheet_excel(
        final_sheets,
        f"{source}_all_tables"
    )
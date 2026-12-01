import pandas as pd


def validate_table(table):

    columns = table["columns"]
    rows = table["rows"]

    errors = []
    warnings = []

    column_count = len(columns)
    row_count = len(rows)

    if not columns:
        errors.append("Table has no columns.")

    if any(not column.strip() for column in columns):
        errors.append("Empty column name detected.")

    normalized_columns = [
        column.strip().casefold()
        for column in columns
    ]

    if len(set(normalized_columns)) != column_count:
        errors.append("Duplicate column names detected.")

    invalid_rows = []

    for index, row in enumerate(rows, 1):

        if len(row) != column_count:

            invalid_rows.append(index)

            errors.append(
                f"Row {index}: expected "
                f"{column_count} cells, "
                f"received {len(row)}."
            )

    missing_cells = sum(
        cell is None or cell.strip() == ""
        for row in rows
        for cell in row
    )

    if missing_cells:

        warnings.append(
            f"{missing_cells} missing cells detected."
        )

    if not rows:
        warnings.append("Table has no data rows.")

    if errors:
        status = "invalid"

    elif warnings:
        status = "valid_with_warnings"

    else:
        status = "valid"

    return {
        "status": status,
        "row_count": row_count,
        "column_count": column_count,
        "missing_cells": missing_cells,
        "invalid_rows": invalid_rows,
        "errors": errors,
        "warnings": warnings
    }


def table_to_dataframe(table):

    validation = validate_table(table)

    if validation["status"] == "invalid":

        raise ValueError(
            "Invalid table structure: "
            + "; ".join(validation["errors"])
        )

    dataframe = pd.DataFrame(
        table["rows"],
        columns=table["columns"]
    )

    return dataframe
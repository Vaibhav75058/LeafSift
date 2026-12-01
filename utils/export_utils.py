import re

from pathlib import Path
from datetime import datetime
from uuid import uuid4

import pandas as pd


EXPORT_DIRECTORY = Path("exports")

SUPPORTED_EXPORT_FORMATS = {
    "csv",
    "xlsx",
    "json"
}


def sanitize_filename(filename):

    if not isinstance(filename, str):
        raise ValueError("Filename must be a string.")

    filename = filename.strip()

    filename = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        filename
    )

    filename = re.sub(
        r"_+",
        "_",
        filename
    )

    filename = filename.strip("_-")

    if not filename:
        filename = "leafsift_export"

    return filename[:100]


def create_export_path(filename, extension):

    extension = extension.lower().lstrip(".")

    if extension not in SUPPORTED_EXPORT_FORMATS:

        raise ValueError(
            f"Unsupported export format: {extension}"
        )

    EXPORT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    filename = sanitize_filename(filename)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    unique_id = uuid4().hex[:8]

    final_name = (
        f"{filename}_{timestamp}_"
        f"{unique_id}.{extension}"
    )

    return EXPORT_DIRECTORY / final_name


def sanitize_sheet_name(name):

    if not isinstance(name, str):
        raise ValueError("Sheet name must be a string.")

    name = re.sub(
        r"[\[\]:*?/\\]",
        "_",
        name
    )

    name = name.strip().strip("'").strip()

    if not name:
        name = "Sheet"

    if name.casefold() == "history":
        name = "History_Data"

    return name[:31].rstrip("'")


def unique_sheet_name(name, used_names):

    base_name = sanitize_sheet_name(name)

    final_name = base_name

    counter = 2

    while final_name.casefold() in used_names:

        suffix = f"_{counter}"

        final_name = (
            base_name[:31 - len(suffix)]
            + suffix
        )

        counter += 1

    used_names.add(final_name.casefold())

    return final_name


def validate_dataframe(dataframe):

    if not isinstance(dataframe, pd.DataFrame):

        raise ValueError(
            "Input must be a Pandas DataFrame."
        )

    if dataframe.shape[1] == 0:

        raise ValueError(
            "DataFrame has no columns."
        )

    if dataframe.columns.duplicated().any():

        raise ValueError(
            "Duplicate column names detected."
        )

    return True


def protect_spreadsheet_value(value):

    if isinstance(value, str):

        cleaned = value.lstrip()

        if (
            cleaned.startswith(
                ("=", "+", "-", "@")
            )
            or value.startswith(
                ("\t", "\r", "\n")
            )
        ):

            return "'" + value

    return value


def prepare_export_dataframe(dataframe):

    validate_dataframe(dataframe)

    prepared = dataframe.copy()

    prepared = prepared.map(
        protect_spreadsheet_value
    )

    prepared.columns = [
        protect_spreadsheet_value(str(column))
        for column in prepared.columns
    ]

    validate_dataframe(prepared)

    return prepared
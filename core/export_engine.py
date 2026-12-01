import json
import time

import pandas as pd

from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment
)

from openpyxl.utils import get_column_letter

from utils.export_utils import (
    create_export_path,
    prepare_export_dataframe,
    unique_sheet_name
)


HEADER_COLOR = "245C43"
HEADER_TEXT_COLOR = "FFFFFF"
ALTERNATE_ROW_COLOR = "EAF4ED"

MAX_EXCEL_ROWS = 1048576
MAX_EXCEL_COLUMNS = 16384


def build_export_result(
    path,
    export_format,
    start_time,
    **details
):

    return {
        "status": "success",
        "format": export_format,
        "filename": path.name,
        "file_path": str(path.resolve()),
        "file_size_bytes": path.stat().st_size,
        "file_size_kb": round(
            path.stat().st_size / 1024,
            2
        ),
        "export_time": round(
            time.perf_counter() - start_time,
            4
        ),
        **details
    }


def export_csv(
    dataframe,
    filename="leafsift_data"
):

    start = time.perf_counter()

    dataframe = prepare_export_dataframe(
        dataframe
    )

    path = create_export_path(
        filename,
        "csv"
    )

    try:

        dataframe.to_csv(
            path,
            index=False,
            encoding="utf-8-sig",
            na_rep=""
        )

    except Exception:

        path.unlink(missing_ok=True)

        raise

    return build_export_result(
        path,
        "csv",
        start,
        rows=len(dataframe),
        columns=len(dataframe.columns)
    )


def format_worksheet(worksheet):

    header_fill = PatternFill(
        fill_type="solid",
        fgColor=HEADER_COLOR
    )

    alternate_fill = PatternFill(
        fill_type="solid",
        fgColor=ALTERNATE_ROW_COLOR
    )

    for cell in worksheet[1]:

        cell.font = Font(
            bold=True,
            color=HEADER_TEXT_COLOR
        )

        cell.fill = header_fill

        cell.alignment = Alignment(
            vertical="center",
            wrap_text=True
        )

    worksheet.row_dimensions[1].height = 28

    for row in worksheet.iter_rows(
        min_row=2
    ):

        for cell in row:

            cell.alignment = Alignment(
                vertical="center",
                wrap_text=True
            )

            if cell.row % 2 == 0:

                cell.fill = alternate_fill

    for column in worksheet.columns:

        max_length = 0

        column_letter = get_column_letter(
            column[0].column
        )

        for cell in column:

            if cell.value is not None:

                length = max(
                    len(line)
                    for line in str(
                        cell.value
                    ).split("\n")
                )

                max_length = max(
                    max_length,
                    length
                )

        adjusted_width = min(
            max(max_length + 4, 12),
            60
        )

        worksheet.column_dimensions[
            column_letter
        ].width = adjusted_width

    worksheet.freeze_panes = "A2"

    worksheet.auto_filter.ref = (
        worksheet.dimensions
    )

    worksheet.sheet_view.showGridLines = False


def export_excel(
    dataframe,
    filename="leafsift_data",
    sheet_name="Extracted Data"
):

    return export_multi_sheet_excel(
        {
            sheet_name: dataframe
        },
        filename
    )


def export_multi_sheet_excel(
    sheets,
    filename="leafsift_report"
):

    start = time.perf_counter()

    if not isinstance(sheets, dict):

        raise ValueError(
            "Sheets must be a dictionary."
        )

    if not sheets:

        raise ValueError(
            "No worksheets provided."
        )

    prepared_sheets = {}

    used_names = set()

    for name, dataframe in sheets.items():

        dataframe = prepare_export_dataframe(
            dataframe
        )

        if len(dataframe) + 1 > MAX_EXCEL_ROWS:

            raise ValueError(
                "Excel row limit exceeded."
            )

        if len(dataframe.columns) > MAX_EXCEL_COLUMNS:

            raise ValueError(
                "Excel column limit exceeded."
            )

        safe_name = unique_sheet_name(
            name,
            used_names
        )

        prepared_sheets[safe_name] = dataframe

    path = create_export_path(
        filename,
        "xlsx"
    )

    try:

        with pd.ExcelWriter(
            path,
            engine="openpyxl"
        ) as writer:

            for name, dataframe in prepared_sheets.items():

                dataframe.to_excel(
                    writer,
                    sheet_name=name,
                    index=False
                )

                worksheet = writer.sheets[name]

                format_worksheet(worksheet)

    except Exception:

        path.unlink(missing_ok=True)

        raise

    return build_export_result(
        path,
        "xlsx",
        start,
        sheet_count=len(prepared_sheets),
        sheet_names=list(prepared_sheets),
        total_rows=sum(
            len(dataframe)
            for dataframe in prepared_sheets.values()
        )
    )


def export_json(
    data,
    filename="leafsift_data"
):

    start = time.perf_counter()

    if not isinstance(data, (dict, list)):

        raise ValueError(
            "JSON data must be a dictionary or list."
        )

    json_content = json.dumps(
        data,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )

    path = create_export_path(
        filename,
        "json"
    )

    try:

        path.write_text(
            json_content,
            encoding="utf-8"
        )

    except Exception:

        path.unlink(missing_ok=True)

        raise

    return build_export_result(
        path,
        "json",
        start
    )
import json

from pathlib import Path

import pandas as pd

from openpyxl import load_workbook

from core.document_exporter import (
    get_document_data,
    document_metadata_dataframe,
    export_document_info
)


print("\n===== DOCUMENT EXPORT TESTS =====")


result = {

    "data": {

        "document_type": "Research Paper",

        "title": "Artificial Intelligence",

        "language": "English",

        "author": "Amit Sharma",

        "date": "2026-12-01",

        "summary": (
            "This document explains "
            "artificial intelligence."
        ),

        "key_points": [
            "AI automates tasks.",
            "Machine learning is a subset of AI."
        ],

        "keywords": [
            "AI",
            "Machine Learning"
        ],

        "source_files": [
            "research.pdf"
        ],

        "missing_fields": []

    },

    "model": "test-model",

    "response_time": 2.5,

    "input_tokens": 100,

    "output_tokens": 200,

    "total_tokens": 300

}


data = get_document_data(result)

assert data["title"] == "Artificial Intelligence"

print("Schema Validation: PASSED")


dataframe = document_metadata_dataframe(data)

assert len(dataframe) == 7

print("Metadata Conversion: PASSED")


csv_result = export_document_info(
    result,
    "csv"
)

assert Path(csv_result["file_path"]).is_file()

print("CSV Export: PASSED")


csv_data = pd.read_csv(
    csv_result["file_path"],
    dtype=str,
    keep_default_na=False
)

lookup = dict(
    zip(csv_data["Field"], csv_data["Value"])
)

assert lookup["Title"] == "Artificial Intelligence"

assert lookup["Keywords"] == "AI, Machine Learning"

print("CSV Data Accuracy: PASSED")


excel_result = export_document_info(
    result,
    "xlsx"
)

workbook = load_workbook(
    excel_result["file_path"]
)

assert workbook.sheetnames == [

    "Metadata",

    "Key Points",

    "Keywords",

    "Sources",

    "Missing Fields",

    "Analytics"

]

print("Excel Worksheet Test: PASSED")


assert workbook["Key Points"]["A2"].value == (
    "AI automates tasks."
)

print("Key Points Preservation: PASSED")


assert workbook["Sources"]["A2"].value == (
    "research.pdf"
)

print("Source Preservation: PASSED")


workbook.close()


json_result = export_document_info(
    result,
    "json"
)

loaded = json.loads(

    Path(
        json_result["file_path"]
    ).read_text(encoding="utf-8")

)

assert loaded == result["data"]

print("JSON Data Accuracy: PASSED")


try:

    export_document_info(result, "exe")

except ValueError:

    print("Invalid Format Rejection: PASSED")

else:

    raise AssertionError(
        "Invalid format accepted."
    )


print("\n===== FINAL REPORT =====")

print("Total Tests: 9")

print("Passed: 9")

print("Failed: 0")

print("Overall Status: PASSED")
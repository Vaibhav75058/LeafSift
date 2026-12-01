import json

from pathlib import Path
from copy import deepcopy

import pandas as pd

from openpyxl import load_workbook

from core.custom_exporter import (
    custom_fields_to_dataframe,
    export_custom_fields
)


print("\n===== CUSTOM FIELD EXPORT TESTS =====")


result = {

    "data": {

        "source_file": "offer_letter.txt",

        "fields": [

            {
                "field_name": "Employee Name",
                "value": "Amit Sharma",
                "status": "found",
                "evidence": "Employee Name: Amit Sharma",
                "page_number": None
            },

            {
                "field_name": "Annual Salary",
                "value": "INR 600000",
                "status": "found",
                "evidence": "Annual Salary: INR 600000",
                "page_number": None
            },

            {
                "field_name": "Employee ID",
                "value": None,
                "status": "not_found",
                "evidence": None,
                "page_number": None
            }

        ],

        "notes": [
            "Employee ID is unavailable."
        ]
    },

    "validation": {
        "status": "valid"
    },

    "model": "test-model",
    "response_time": 1.5,
    "input_tokens": 100,
    "output_tokens": 150,
    "total_tokens": 250
}


# Test 1

dataframe = custom_fields_to_dataframe(
    result
)

assert dataframe.shape == (3, 6)

print("DataFrame Conversion: PASSED")


# Test 2

assert dataframe.iloc[0]["Value"] == "Amit Sharma"

print("Extracted Value Test: PASSED")


# Test 3

assert pd.isna(dataframe.iloc[2]["Value"])

assert dataframe.iloc[2]["Status"] == "not_found"

print("Missing Field Preservation: PASSED")


# Test 4

csv_result = export_custom_fields(
    result,
    "csv"
)

assert Path(csv_result["file_path"]).is_file()

print("Custom CSV Export: PASSED")


# Test 5

csv_data = pd.read_csv(
    csv_result["file_path"],
    dtype=str,
    keep_default_na=False
)

assert csv_data.iloc[0]["Value"] == "Amit Sharma"

assert csv_data.iloc[2]["Value"] == ""

print("CSV Data Accuracy: PASSED")


# Test 6

excel_result = export_custom_fields(
    result,
    "xlsx"
)

workbook = load_workbook(
    excel_result["file_path"]
)

assert workbook.sheetnames == [
    "Extracted Fields",
    "Summary",
    "Notes"
]

print("Custom Excel Export: PASSED")


# Test 7

worksheet = workbook["Extracted Fields"]

assert worksheet["B2"].value == "Amit Sharma"

assert worksheet["C4"].value == "not_found"

print("Excel Data Accuracy: PASSED")


# Test 8

summary = dict(
    workbook["Summary"].values
)

assert summary["Total Fields"] == 3

assert summary["Found Fields"] == 2

assert summary["Not Found Fields"] == 1

print("Summary Worksheet Test: PASSED")


# Test 9

assert worksheet["D2"].value == (
    "Employee Name: Amit Sharma"
)

assert worksheet["F2"].value == (
    "offer_letter.txt"
)

workbook.close()

print("Evidence and Source Preservation: PASSED")


# Test 10

json_result = export_custom_fields(
    result,
    "json"
)

loaded = json.loads(
    Path(json_result["file_path"]).read_text()
)

assert loaded == result["data"]

print("JSON Export Accuracy: PASSED")


# Test 11

invalid = deepcopy(result)

invalid["data"]["fields"][0]["value"] = None

try:

    custom_fields_to_dataframe(invalid)

except ValueError:

    print("Invalid Extraction Rejection: PASSED")

else:

    raise AssertionError("Invalid data accepted.")


# Test 12

try:

    export_custom_fields(result, "exe")

except ValueError:

    print("Invalid Export Format: PASSED")

else:

    raise AssertionError("Invalid format accepted.")


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 12")
print("Passed: 12")
print("Failed: 0")
print("Overall Status: PASSED")
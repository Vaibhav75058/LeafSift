import json

from pathlib import Path
from copy import deepcopy

import pandas as pd

from openpyxl import load_workbook

from core.table_exporter import (
    get_exportable_tables,
    get_table_by_id,
    export_single_table,
    export_all_tables
)


print("\n===== TABLE EXPORTER TESTS =====")


result = {

    "source_file": "table.pdf",

    "tables": [

        {
            "table_id": 1,

            "data": {
                "table_name": "Student Marks",
                "page_number": 1,
                "columns": [
                    "Roll No",
                    "Name",
                    "Marks"
                ],
                "rows": [
                    ["001", "Ankit", "85"],
                    ["002", "Vineet", "92"]
                ],
                "notes": []
            }
        },

        {
            "table_id": 2,

            "data": {
                "table_name": "Attendance",
                "page_number": 2,
                "columns": [
                    "Name",
                    "Attendance"
                ],
                "rows": [
                    ["Ankit", "90%"],
                    ["Vineet", "95%"]
                ],
                "notes": []
            }
        }
    ],

    "model": "test-model",
    "response_time": 2.5,
    "input_tokens": 100,
    "output_tokens": 200,
    "total_tokens": 300
}


# Test 1

tables = get_exportable_tables(result)

assert len(tables) == 2

print("Valid Tables Test: PASSED")


# Test 2

table = get_table_by_id(result, 2)

assert table["data"]["table_name"] == "Attendance"

print("Table Selection Test: PASSED")


# Test 3

csv_result = export_single_table(
    result, 1, "csv"
)

assert Path(csv_result["file_path"]).is_file()

print("Single Table CSV Export: PASSED")


# Test 4

csv_data = pd.read_csv(
    csv_result["file_path"],
    dtype=str,
    keep_default_na=False
)

assert csv_data.values.tolist() == [
    ["001", "Ankit", "85"],
    ["002", "Vineet", "92"]
]

print("CSV Data Accuracy: PASSED")


# Test 5

excel_result = export_single_table(
    result, 1, "xlsx"
)

workbook = load_workbook(
    excel_result["file_path"]
)

assert workbook.sheetnames == ["Student Marks"]

assert workbook.active["A2"].value == "001"

workbook.close()

print("Single Table Excel Export: PASSED")


# Test 6

json_result = export_single_table(
    result, 1, "json"
)

data = json.loads(
    Path(json_result["file_path"]).read_text()
)

assert data["table"]["rows"] == (
    result["tables"][0]["data"]["rows"]
)

print("Single Table JSON Export: PASSED")


# Test 7

all_result = export_all_tables(result)

workbook = load_workbook(
    all_result["file_path"]
)

assert workbook.sheetnames == [
    "Table Index",
    "Student Marks",
    "Attendance",
    "Analytics"
]

print("Multiple Table Export: PASSED")


# Test 8

assert workbook["Attendance"]["B2"].value == "90%"

assert workbook["Table Index"]["D2"].value == 1

workbook.close()

print("Multi-Sheet Data Accuracy: PASSED")


# Test 9

invalid = deepcopy(result)

invalid["tables"][0]["data"]["rows"] = [
    ["001"]
]

assert len(get_exportable_tables(invalid)) == 1

print("Invalid Table Filtering: PASSED")


# Test 10

try:

    get_exportable_tables({"tables": []})

except ValueError:

    print("Empty Tables Rejection: PASSED")

else:

    raise AssertionError("Empty tables accepted.")


# Test 11

try:

    get_table_by_id(result, 99)

except ValueError:

    print("Invalid Table ID Rejection: PASSED")

else:

    raise AssertionError("Invalid ID accepted.")


# Test 12

try:

    export_single_table(result, 1, "exe")

except ValueError:

    print("Invalid Format Rejection: PASSED")

else:

    raise AssertionError("Invalid format accepted.")


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 12")
print("Passed: 12")
print("Failed: 0")
print("Overall Status: PASSED")
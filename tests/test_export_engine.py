import json

from pathlib import Path

import pandas as pd

from openpyxl import load_workbook

from core.export_engine import (
    export_csv,
    export_excel,
    export_multi_sheet_excel,
    export_json
)


print("\n===== UNIVERSAL EXPORT ENGINE TESTS =====")


dataframe = pd.DataFrame({

    "Roll No": [
        "001",
        "002",
        "003",
        "004"
    ],

    "Name": [
        "Ankit",
        "Vineet",
        "Anjali",
        "Rahul"
    ],

    "Python": [
        85,
        92,
        89,
        76
    ],

    "DBMS": [
        78,
        88,
        95,
        82
    ],

    "Total": [
        163,
        180,
        184,
        158
    ]

})


# Test 1: CSV export

csv_result = export_csv(
    dataframe,
    "student_marks"
)

csv_path = Path(
    csv_result["file_path"]
)

assert csv_path.is_file()

print("CSV Export: PASSED")


# Test 2: CSV data accuracy

csv_data = pd.read_csv(
    csv_path,
    dtype=str,
    keep_default_na=False
)

assert csv_data.values.tolist() == (
    dataframe.astype(str).values.tolist()
)

print("CSV Data Accuracy: PASSED")


# Test 3: Excel export

excel_result = export_excel(
    dataframe,
    "student_marks",
    "Student Marks"
)

excel_path = Path(
    excel_result["file_path"]
)

assert excel_path.is_file()

print("Excel Export: PASSED")


# Test 4: Excel data accuracy

excel_data = pd.read_excel(
    excel_path,
    dtype=str,
    keep_default_na=False
)

assert excel_data.values.tolist() == (
    dataframe.astype(str).values.tolist()
)

print("Excel Data Accuracy: PASSED")


# Test 5: Leading zeros

assert csv_data.iloc[0, 0] == "001"

assert excel_data.iloc[0, 0] == "001"

print("Leading Zero Preservation: PASSED")


# Test 6: Excel formatting

workbook = load_workbook(excel_path)

worksheet = workbook["Student Marks"]

assert worksheet["A1"].font.bold

assert worksheet["A1"].fill.fgColor.rgb.endswith(
    "245C43"
)

assert worksheet["A2"].data_type == "s"

assert worksheet["C2"].data_type == "n"

workbook.close()

print("Excel Formatting Test: PASSED")


# Test 7: Frozen headers and filters

workbook = load_workbook(excel_path)

worksheet = workbook["Student Marks"]

assert worksheet.freeze_panes == "A2"

assert worksheet.auto_filter.ref == "A1:E5"

workbook.close()

print("Excel Filter and Freeze Test: PASSED")


# Test 8: Multiple worksheets

summary = pd.DataFrame({

    "Metric": [
        "Total Students",
        "Highest Marks",
        "Average Marks"
    ],

    "Value": [
        len(dataframe),
        dataframe["Total"].max(),
        dataframe["Total"].mean()
    ]

})

multi_result = export_multi_sheet_excel(

    {
        "Student Marks": dataframe,
        "Summary": summary
    },

    "student_report"

)

multi_path = Path(
    multi_result["file_path"]
)

workbook = load_workbook(multi_path)

assert workbook.sheetnames == [
    "Student Marks",
    "Summary"
]

workbook.close()

print("Multi-Sheet Excel Export: PASSED")


# Test 9: JSON export

json_data = dataframe.to_dict(
    orient="records"
)

json_result = export_json(
    json_data,
    "student_marks"
)

json_path = Path(
    json_result["file_path"]
)

assert json_path.is_file()

print("JSON Export: PASSED")


# Test 10: JSON data accuracy

loaded_json = json.loads(
    json_path.read_text(
        encoding="utf-8"
    )
)

assert loaded_json == json_data

print("JSON Data Accuracy: PASSED")


# Test 11: Unicode support

unicode_data = pd.DataFrame({

    "Name": ["अमित शर्मा"],

    "Salary": ["₹50,000"]

})

unicode_result = export_csv(
    unicode_data,
    "unicode_test"
)

unicode_loaded = pd.read_csv(
    unicode_result["file_path"],
    dtype=str
)

assert unicode_loaded.iloc[0, 0] == (
    "अमित शर्मा"
)

assert unicode_loaded.iloc[0, 1] == (
    "₹50,000"
)

print("Unicode Export Test: PASSED")


# Test 12: Formula protection

formula_data = pd.DataFrame({

    "Value": [
        "=1+1",
        "+100",
        "@example"
    ]

})

formula_result = export_excel(
    formula_data,
    "formula_protection"
)

workbook = load_workbook(
    formula_result["file_path"]
)

worksheet = workbook.active

assert worksheet["A2"].data_type != "f"

assert worksheet["A2"].value == "'=1+1"

assert worksheet["A3"].value == "'+100"

assert worksheet["A4"].value == "'@example"

workbook.close()

print("Formula Injection Protection: PASSED")


# Test 13: Empty worksheet rejection

try:

    export_multi_sheet_excel({})

except ValueError:

    print("Empty Worksheet Test: PASSED")

else:

    raise AssertionError(
        "Empty worksheets accepted."
    )


# Test 14: Unique file generation

another_csv = export_csv(
    dataframe,
    "student_marks"
)

assert another_csv["file_path"] != (
    csv_result["file_path"]
)

print("File Overwrite Protection: PASSED")


# Test 15: Export analytics

assert csv_result["status"] == "success"

assert csv_result["file_size_bytes"] > 0

assert csv_result["rows"] == 4

assert csv_result["columns"] == 5

assert csv_result["export_time"] >= 0

print("Export Analytics: PASSED")


print("\n===== GENERATED FILES =====")


for result in [
    csv_result,
    excel_result,
    multi_result,
    json_result
]:

    print("\nFilename:", result["filename"])

    print("Format:", result["format"])

    print("Size:", result["file_size_kb"], "KB")

    print("Path:", result["file_path"])

    print(
        "Export Time:",
        result["export_time"],
        "seconds"
    )


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 15")
print("Passed: 15")
print("Failed: 0")
print("Overall Status: PASSED")
from pathlib import Path

import pandas as pd

from openpyxl import load_workbook

from core.table_extractor import extract_tables

from core.custom_extractor import (
    extract_custom_fields
)

from core.table_exporter import (
    export_single_table,
    export_all_tables
)

from core.custom_exporter import (
    export_custom_fields
)


print("\n===== AI EXTRACTION AND EXPORT =====")


print("\nExtracting table from image...")


table_result = extract_tables(
    "assets/sample_documents/table.jpg"
)

assert table_result["table_count"] == 1

assert table_result["valid_table_count"] == 1

expected_rows = [
    ["001", "Ankit", "85", "78", "163"],
    ["002", "Vineet", "92", "88", "180"],
    ["003", "Anjali", "89", "95", "184"],
    ["004", "Rahul", "76", "82", "158"]
]

assert table_result["tables"][0]["data"]["rows"] == (
    expected_rows
)

print("AI Table Extraction: PASSED")


print("\nExporting extracted table...")


for export_format in ["csv", "xlsx", "json"]:

    result = export_single_table(
        table_result,
        1,
        export_format
    )

    assert Path(result["file_path"]).is_file()

    print(f"\n{export_format.upper()} Export: PASSED")

    print("Filename:", result["filename"])

    print("Size:", result["file_size_kb"], "KB")

    if export_format == "csv":

        loaded = pd.read_csv(
            result["file_path"],
            dtype=str,
            keep_default_na=False
        )

        assert loaded.values.tolist() == expected_rows

    if export_format == "xlsx":

        loaded = pd.read_excel(
            result["file_path"],
            dtype=str,
            keep_default_na=False
        )

        assert loaded.values.tolist() == expected_rows


report = export_all_tables(table_result)

workbook = load_workbook(report["file_path"])

assert "Table Index" in workbook.sheetnames

assert "Analytics" in workbook.sheetnames

workbook.close()

print("\nComplete Table Report: PASSED")


print("\nExtracting custom fields...")


fields = [
    "Employee Name",
    "Designation",
    "Annual Salary",
    "Notice Period",
    "Employee ID"
]


custom_result = extract_custom_fields(
    "assets/sample_documents/offer_letter.txt",
    fields
)


assert custom_result["total_fields"] == 5

assert custom_result["found_fields"] == 4

assert custom_result["not_found_fields"] == 1


lookup = {
    field["field_name"]: field
    for field in custom_result["data"]["fields"]
}

assert lookup["Employee Name"]["value"] == "Amit Sharma"

assert lookup["Designation"]["value"] == "Software Developer"

assert lookup["Notice Period"]["value"] == "60 days"

assert lookup["Employee ID"]["value"] is None


print("AI Custom Field Extraction: PASSED")


for export_format in ["csv", "xlsx", "json"]:

    result = export_custom_fields(
        custom_result,
        export_format
    )

    assert Path(result["file_path"]).is_file()

    print(f"\n{export_format.upper()} Export: PASSED")

    print("Filename:", result["filename"])

    print("Size:", result["file_size_kb"], "KB")


print("\n===== API USAGE =====")

print("Table Extraction Tokens:",
      table_result["total_tokens"])

print("Custom Extraction Tokens:",
      custom_result["total_tokens"])

print("Gemini API Calls: 2 successful extraction requests")


print("\n===== FINAL INTEGRATION REPORT =====")

print("Table Extraction: PASSED")
print("Table CSV Export: PASSED")
print("Table Excel Export: PASSED")
print("Table JSON Export: PASSED")
print("Complete Table Report: PASSED")
print("Custom Field Extraction: PASSED")
print("Custom CSV Export: PASSED")
print("Custom Excel Export: PASSED")
print("Custom JSON Export: PASSED")

print("\nOverall Status: PASSED")
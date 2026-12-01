import json

from pathlib import Path
from copy import deepcopy

import pandas as pd

from openpyxl import load_workbook

from core.invoice_exporter import (
    get_invoice_data,
    invoice_details_dataframe,
    invoice_items_dataframe,
    invoice_financial_dataframe,
    export_invoice,
    export_invoice_items
)


print("\n===== INVOICE EXPORT TESTS =====")


result = {

    "data": {

        "document_type": "invoice",

        "invoice_number": "INV-001",

        "invoice_date": "2026-12-01",

        "vendor_name": "ABC Technologies",

        "customer_name": "XYZ Enterprises",

        "currency": "INR",

        "line_items": [

            {
                "description": "Laptop",
                "quantity": 1,
                "unit_price": 40000,
                "amount": 40000
            },

            {
                "description": "Monitor",
                "quantity": 1,
                "unit_price": 8000,
                "amount": 8000
            },

            {
                "description": "Keyboard",
                "quantity": 2,
                "unit_price": 1000,
                "amount": 2000
            }

        ],

        "subtotal": 50000,

        "tax_rate": 18,

        "tax_amount": 9000,

        "discount": 0,

        "other_charges": 0,

        "rounding_adjustment": 0,

        "grand_total": 59000,

        "payment_method": "UPI",

        "payment_status": "Paid",

        "source_file": "invoice.pdf",

        "missing_fields": [
            "vendor_gstin"
        ],

        "notes": [
            "Vendor GSTIN is unavailable."
        ]

    },

    "model": "test-model",

    "response_time": 2.45,

    "input_tokens": 1200,

    "output_tokens": 450,

    "total_tokens": 1650

}


# Test 1: Schema validation

data = get_invoice_data(result)

assert data["invoice_number"] == "INV-001"

print("Invoice Schema Validation: PASSED")


# Test 2: Invoice details

details = invoice_details_dataframe(data)

assert len(details) == 14

print("Invoice Details Conversion: PASSED")


# Test 3: Line items

items = invoice_items_dataframe(data)

assert items.shape == (3, 5)

print("Line Items Conversion: PASSED")


# Test 4: Line items accuracy

assert items["Amount"].sum() == 50000

print("Line Items Accuracy: PASSED")


# Test 5: Financial summary

financial = invoice_financial_dataframe(data)

assert len(financial) == 7

print("Financial Summary Conversion: PASSED")


# Test 6: CSV export

csv_result = export_invoice(
    result,
    "csv"
)

assert Path(
    csv_result["file_path"]
).is_file()

print("Invoice CSV Export: PASSED")


# Test 7: CSV accuracy

csv_data = pd.read_csv(
    csv_result["file_path"],
    dtype=str,
    keep_default_na=False
)

lookup = dict(
    zip(
        csv_data["Field"],
        csv_data["Value"]
    )
)

assert lookup["Invoice Number"] == "INV-001"

assert float(
    lookup["Grand Total"]
) == 59000

print("CSV Data Accuracy: PASSED")


# Test 8: Excel export

excel_result = export_invoice(
    result,
    "xlsx"
)

workbook = load_workbook(
    excel_result["file_path"]
)

assert workbook.sheetnames == [

    "Invoice Details",

    "Line Items",

    "Financial Summary",

    "Validation",

    "Analytics",

    "Notes"

]

print("Six Worksheet Export: PASSED")


# Test 9: Excel data accuracy

assert workbook["Line Items"]["B2"].value == (
    "Laptop"
)

assert workbook["Line Items"]["E2"].value == (
    40000
)

print("Excel Data Accuracy: PASSED")


# Test 10: Financial validation

analytics = dict(
    workbook["Analytics"].values
)

assert analytics["Validation Status"] == (
    "verified"
)

assert analytics["Failed Checks"] == 0

print("Financial Validation Report: PASSED")


# Test 11: Notes worksheet

notes = list(
    workbook["Notes"].values
)

assert (
    "Missing Field",
    "vendor_gstin"
) in notes

workbook.close()

print("Missing Fields and Notes: PASSED")


# Test 12: JSON export

json_result = export_invoice(
    result,
    "json"
)

loaded = json.loads(

    Path(
        json_result["file_path"]
    ).read_text(encoding="utf-8")

)

assert loaded["data"]["grand_total"] == 59000

assert loaded["validation"]["status"] == (
    "verified"
)

print("Invoice JSON Export: PASSED")


# Test 13: Separate line items CSV

items_result = export_invoice_items(
    result
)

items_data = pd.read_csv(
    items_result["file_path"]
)

assert len(items_data) == 3

assert items_data["Amount"].sum() == 50000

print("Separate Line Items Export: PASSED")


# Test 14: Incorrect grand total

incorrect = deepcopy(result)

incorrect["data"]["grand_total"] = 60000

incorrect_result = export_invoice(
    incorrect,
    "json"
)

incorrect_data = json.loads(

    Path(
        incorrect_result["file_path"]
    ).read_text(encoding="utf-8")

)

assert incorrect_data["validation"]["status"] == (
    "discrepancy_detected"
)

assert incorrect_data["data"]["grand_total"] == (
    60000
)

print("Financial Discrepancy Detection: PASSED")


# Test 15: Missing financial information

missing = deepcopy(result)

missing["data"]["tax_amount"] = None

missing_result = export_invoice(
    missing,
    "json"
)

missing_data = json.loads(

    Path(
        missing_result["file_path"]
    ).read_text(encoding="utf-8")

)

assert missing_data["data"]["tax_amount"] is None

assert missing_data["validation"]["status"] == (
    "partially_verified"
)

print("Missing Financial Data Test: PASSED")


# Test 16: Empty line items

empty = deepcopy(result)

empty["data"]["line_items"] = []

empty_dataframe = invoice_items_dataframe(
    get_invoice_data(empty)
)

assert empty_dataframe.shape == (0, 5)

print("Empty Line Items Test: PASSED")


# Test 17: Invalid export format

try:

    export_invoice(result, "exe")

except ValueError:

    print("Invalid Export Format: PASSED")

else:

    raise AssertionError(
        "Invalid format accepted."
    )


# Test 18: Original data preservation

assert result["data"]["grand_total"] == 59000

assert result["data"]["tax_amount"] == 9000

print("Original Data Preservation: PASSED")


print("\n===== GENERATED FILES =====")

for exported in [

    csv_result,

    excel_result,

    json_result,

    items_result

]:

    print("\nFilename:", exported["filename"])

    print("Size:", exported["file_size_kb"], "KB")

    print("Path:", exported["file_path"])


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 18")

print("Passed: 18")

print("Failed: 0")

print("Overall Status: PASSED")
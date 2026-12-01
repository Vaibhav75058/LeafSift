import pandas as pd

from utils.export_utils import (
    sanitize_filename,
    sanitize_sheet_name,
    unique_sheet_name,
    create_export_path,
    validate_dataframe,
    protect_spreadsheet_value,
    prepare_export_dataframe
)


print("\n===== EXPORT UTILITY TESTS =====")


# Test 1

assert sanitize_filename(
    "Student Report"
) == "Student_Report"

print("Filename Sanitization: PASSED")


# Test 2

assert sanitize_filename(
    "../../report"
) == "report"

print("Unsafe Filename Test: PASSED")


# Test 3

assert sanitize_filename(
    "   "
) == "leafsift_export"

print("Empty Filename Test: PASSED")


# Test 4

assert len(
    sanitize_filename("A" * 150)
) == 100

print("Filename Length Test: PASSED")


# Test 5

assert sanitize_sheet_name(
    "Invoice/Details"
) == "Invoice_Details"

print("Sheet Name Sanitization: PASSED")


# Test 6

assert len(
    sanitize_sheet_name("A" * 50)
) == 31

print("Sheet Name Length Test: PASSED")


# Test 7

used_names = set()

first = unique_sheet_name(
    "Report",
    used_names
)

second = unique_sheet_name(
    "Report",
    used_names
)

assert first == "Report"
assert second == "Report_2"

print("Duplicate Sheet Name Test: PASSED")


# Test 8

path1 = create_export_path(
    "student",
    "csv"
)

path2 = create_export_path(
    "student",
    "csv"
)

assert path1 != path2

assert path1.suffix == ".csv"

print("Unique Export Path Test: PASSED")


# Test 9

try:

    create_export_path(
        "student",
        "exe"
    )

except ValueError:

    print("Invalid Export Format: PASSED")

else:

    raise AssertionError(
        "Unsupported format accepted."
    )


# Test 10

dataframe = pd.DataFrame({
    "Name": ["Ankit"],
    "Marks": [85]
})

assert validate_dataframe(dataframe)

print("Valid DataFrame Test: PASSED")


# Test 11

try:

    validate_dataframe(
        pd.DataFrame()
    )

except ValueError:

    print("Invalid DataFrame Test: PASSED")

else:

    raise AssertionError(
        "Invalid DataFrame accepted."
    )


# Test 12

assert protect_spreadsheet_value(
    "=SUM(10,20)"
) == "'=SUM(10,20)"

assert protect_spreadsheet_value(
    "@example"
) == "'@example"

assert protect_spreadsheet_value(
    85
) == 85

print("Formula Protection Test: PASSED")


# Test 13

assert protect_spreadsheet_value(
    "001"
) == "001"

print("Leading Zero Test: PASSED")


# Test 14

original = pd.DataFrame({
    "Value": ["=1+1"]
})

prepared = prepare_export_dataframe(
    original
)

assert original.iloc[0, 0] == "=1+1"

assert prepared.iloc[0, 0] == "'=1+1"

print("Original Data Preservation: PASSED")


# Test 15

duplicate = pd.DataFrame(
    [[1, 2]],
    columns=["Name", "Name"]
)

try:

    validate_dataframe(duplicate)

except ValueError:

    print("Duplicate Columns Test: PASSED")

else:

    raise AssertionError(
        "Duplicate columns accepted."
    )


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 15")
print("Passed: 15")
print("Failed: 0")
print("Overall Status: PASSED")
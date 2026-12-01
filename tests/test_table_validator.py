from copy import deepcopy

from utils.table_validator import (
    validate_table,
    table_to_dataframe
)


sample = {
    "table_name": "Student Marks",
    "columns": ["Roll No", "Name", "Marks"],
    "rows": [
        ["001", "Ankit", "85"],
        ["002", "Vineet", "92"]
    ]
}


print("\n===== TABLE VALIDATION TESTING =====")


result = validate_table(sample)

assert result["status"] == "valid"

print("Valid Table Test: PASSED")


invalid_row = deepcopy(sample)

invalid_row["rows"][0] = ["001", "Ankit"]

result = validate_table(invalid_row)

assert result["status"] == "invalid"

print("Invalid Row Length Test: PASSED")


duplicate_columns = deepcopy(sample)

duplicate_columns["columns"] = [
    "Name",
    "Name",
    "Marks"
]

result = validate_table(duplicate_columns)

assert result["status"] == "invalid"

print("Duplicate Columns Test: PASSED")


missing_cell = deepcopy(sample)

missing_cell["rows"][0][2] = None

result = validate_table(missing_cell)

assert result["status"] == "valid_with_warnings"
assert result["missing_cells"] == 1

print("Missing Cell Test: PASSED")


empty_columns = deepcopy(sample)

empty_columns["columns"] = []

result = validate_table(empty_columns)

assert result["status"] == "invalid"

print("Empty Columns Test: PASSED")


empty_rows = deepcopy(sample)

empty_rows["rows"] = []

result = validate_table(empty_rows)

assert result["status"] == "valid_with_warnings"

print("Empty Rows Test: PASSED")


dataframe = table_to_dataframe(sample)

assert dataframe.shape == (2, 3)
assert dataframe.iloc[0, 0] == "001"

print("DataFrame Conversion Test: PASSED")


try:

    table_to_dataframe(invalid_row)

except ValueError:

    print("Invalid DataFrame Rejection Test: PASSED")

else:

    raise AssertionError(
        "Invalid table was converted."
    )


print("\n===== DATAFRAME PREVIEW =====")

print(dataframe.to_string(index=False))


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 8")
print("Passed: 8")
print("Failed: 0")
print("Overall Status: PASSED")
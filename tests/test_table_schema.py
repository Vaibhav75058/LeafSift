from pydantic import ValidationError

from schemas.table_schema import (
    ExtractedTable,
    TableExtractionResult
)


print("\n===== TABLE SCHEMA TESTING =====")


sample = {
    "table_name": "Student Marks",
    "page_number": 1,
    "columns": [
        "Roll Number",
        "Name",
        "Marks"
    ],
    "rows": [
        ["001", "Ankit", "85"],
        ["002", "Vineet", "92"],
        ["003", "Anjali", None]
    ],
    "notes": []
}


table = ExtractedTable(**sample)

assert len(table.columns) == 3
assert len(table.rows) == 3

print("Valid Table Test: PASSED")


assert table.rows[0][0] == "001"

print("Leading Zero Preservation Test: PASSED")


assert table.rows[2][2] is None

print("Missing Cell Test: PASSED")


result = TableExtractionResult(
    source_file="table.pdf",
    tables=[table, table],
    notes=[]
)

assert len(result.tables) == 2

print("Multiple Tables Test: PASSED")


empty_result = TableExtractionResult(
    source_file="sample.pdf",
    tables=[],
    notes=["No tables detected."]
)

assert len(empty_result.tables) == 0

print("Empty Tables Test: PASSED")


invalid_sample = sample.copy()

invalid_sample["rows"] = "Invalid rows"

try:

    ExtractedTable(**invalid_sample)

except ValidationError:

    print("Invalid Schema Test: PASSED")

else:

    raise AssertionError(
        "Invalid rows were accepted."
    )


print("\n===== VALIDATED JSON =====")

print(result.model_dump_json(indent=4))


print("\nTotal Tests: 6")
print("Passed: 6")
print("Failed: 0")
print("Overall Schema Status: PASSED")
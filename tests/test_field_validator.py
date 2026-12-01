from copy import deepcopy

from utils.field_validator import (
    validate_requested_fields,
    validate_extracted_fields
)


print("\n===== FIELD VALIDATOR TESTS =====")


def expect_rejection(name, fields):

    try:

        validate_requested_fields(fields)

    except ValueError:

        print(f"{name}: PASSED")

    else:

        raise AssertionError(
            f"{name}: Invalid input accepted."
        )


fields = validate_requested_fields([
    " Name ",
    "Salary",
    "Department"
])

assert fields == [
    "Name",
    "Salary",
    "Department"
]

print("Valid Fields Test: PASSED")


expect_rejection(
    "Empty Fields Test",
    []
)

expect_rejection(
    "Duplicate Fields Test",
    ["Name", "name"]
)

expect_rejection(
    "Blank Field Test",
    ["   "]
)

expect_rejection(
    "Invalid Data Type Test",
    ["Name", 123]
)

expect_rejection(
    "Field Length Test",
    ["A" * 101]
)

expect_rejection(
    "Maximum Fields Test",
    [f"Field {i}" for i in range(31)]
)


requested = ["Name", "Salary"]

extracted = [
    {
        "field_name": "Name",
        "value": "Amit Sharma",
        "status": "found",
        "evidence": "Employee Name: Amit Sharma",
        "page_number": None
    },
    {
        "field_name": "Salary",
        "value": "INR 600000",
        "status": "found",
        "evidence": "Annual Salary: INR 600000",
        "page_number": None
    }
]


result = validate_extracted_fields(
    requested,
    extracted
)

assert result["status"] == "valid"

print("Valid Extraction Test: PASSED")


result = validate_extracted_fields(
    requested,
    extracted[:1]
)

assert result["status"] == "invalid"

print("Missing Extraction Field Test: PASSED")


unexpected = deepcopy(extracted)

unexpected[1]["field_name"] = "Address"

result = validate_extracted_fields(
    requested,
    unexpected
)

assert result["status"] == "invalid"

print("Unexpected Field Test: PASSED")


duplicate = deepcopy(extracted)

duplicate.append(deepcopy(extracted[0]))

result = validate_extracted_fields(
    requested,
    duplicate
)

assert result["status"] == "invalid"

print("Duplicate Extraction Test: PASSED")


invalid = deepcopy(extracted)

invalid[0]["value"] = None

result = validate_extracted_fields(
    requested,
    invalid
)

assert result["status"] == "invalid"

print("Invalid Found Value Test: PASSED")


print("\n===== FINAL TEST REPORT =====")

print("Total Tests: 12")
print("Passed: 12")
print("Failed: 0")
print("Overall Status: PASSED")
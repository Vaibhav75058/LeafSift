from pydantic import ValidationError

from schemas.custom_schema import (
    CustomField,
    CustomExtractionResult
)


print("\n===== CUSTOM SCHEMA TESTS =====")


sample = {
    "field_name": "Annual Salary",
    "value": "INR 600000",
    "status": "found",
    "evidence": "Annual Salary: INR 600000",
    "page_number": None
}


field = CustomField(**sample)

assert field.value == "INR 600000"

print("Valid Field Test: PASSED")


missing = CustomField(
    field_name="Employee ID",
    value=None,
    status="not_found",
    evidence=None,
    page_number=None
)

assert missing.value is None

print("Missing Field Test: PASSED")


uncertain = CustomField(
    field_name="Bonus",
    value=None,
    status="uncertain",
    evidence=None,
    page_number=None
)

assert uncertain.status == "uncertain"

print("Uncertain Field Test: PASSED")


result = CustomExtractionResult(
    source_file="offer_letter.txt",
    fields=[field, missing, uncertain],
    notes=[]
)

assert len(result.fields) == 3

print("Multiple Fields Test: PASSED")


invalid = sample.copy()

invalid["status"] = "unknown"

try:

    CustomField(**invalid)

except ValidationError:

    print("Invalid Status Test: PASSED")

else:

    raise AssertionError(
        "Invalid status accepted."
    )


print("\n===== VALIDATED JSON =====")

print(result.model_dump_json(indent=4))


print("\nTotal Tests: 5")
print("Passed: 5")
print("Failed: 0")
print("Overall Status: PASSED")
from pydantic import ValidationError
from schemas.document_schema import DocumentInfo

print("\n===== SCHEMA VALIDATION TEST =====")

sample_data = {
    "document_type": "Research Paper",
    "title": "Introduction to AI",
    "language": "English",
    "author": None,
    "date": None,
    "summary": "This document explains AI.",
    "key_points": [
        "Machine Learning",
        "Neural Networks"
    ],
    "keywords": [
        "AI",
        "ML"
    ],
    "source_files": [
        "sample.pdf"
    ],
    "missing_fields": [
        "author",
        "date"
    ]
}

document = DocumentInfo(**sample_data)

print("\nValidated Data:")
print(document.model_dump_json(indent=4))

print("\nValid Data Test: PASSED")

print("\n===== INVALID DATA TEST =====")

invalid_data = sample_data.copy()

invalid_data["key_points"] = 123

try:

    DocumentInfo(**invalid_data)

    print("Invalid Data Test: FAILED")
    raise SystemExit(1)

except ValidationError:

    print("Invalid Data Test: PASSED")
    print("Incorrect data type rejected.")

print("\nOverall Schema Status: PASSED")
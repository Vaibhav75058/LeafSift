from core.document_handler import load_document
from core.table_extractor import extract_tables


formats = [
    "pdf",
    "jpg",
    "jpeg",
    "png",
    "webp",
    "docx",
    "xlsx",
    "csv",
    "txt",
    "pptx",
    "heic",
    "gif"
]


expected_rows = [
    ["001", "Ankit", "85", "78", "163"],
    ["002", "Vineet", "92", "88", "180"],
    ["003", "Anjali", "89", "95", "184"],
    ["004", "Rahul", "76", "82", "158"]
]


passed = 0
failed = 0


print("\n===== UNIVERSAL FILE FORMAT TEST =====")


for extension in formats:

    file = (
        f"assets/sample_documents/table.{extension}"
    )

    print(f"\nTesting {extension.upper()}...")

    try:

        document = load_document(file)

        assert document is not None

        print("File Loading: PASSED")

        result = extract_tables(file)

        assert result["table_count"] == 1

        assert result["valid_table_count"] == 1

        table = result["tables"][0]

        assert table["data"]["rows"] == expected_rows

        print("Table Extraction: PASSED")
        print("Data Accuracy: PASSED")

        print(
            "Response Time:",
            result["response_time"],
            "seconds"
        )

        passed += 1

    except Exception as e:

        print("Test: FAILED")
        print("Error:", repr(e))

        failed += 1


print("\n===== FINAL TEST REPORT =====")

print("Total Formats:", len(formats))
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:

    print("Overall Status: PASSED")

else:

    print("Overall Status: FAILED")

    raise SystemExit(1)
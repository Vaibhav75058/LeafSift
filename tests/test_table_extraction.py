import json

from core.table_extractor import extract_tables


files = [
    "assets/sample_documents/table.pdf",
    "assets/sample_documents/table.jpg"
]

passed = 0
failed = 0


for file in files:

    print("\n==============================")
    print("Processing:", file)
    print("==============================")

    try:

        result = extract_tables(file)

        print("\nSource:", result["source_file"])
        print("Tables Detected:", result["table_count"])
        print("Total Rows:", result["total_rows"])
        print("Valid Tables:", result["valid_table_count"])

        if result["table_count"] == 0:

            raise AssertionError(
                "Expected at least one table."
            )

        for table in result["tables"]:

            data = table["data"]
            validation = table["validation"]
            dataframe = table["dataframe"]

            print(
                f"\n===== TABLE {table['table_id']} ====="
            )

            print("Table Name:", data["table_name"])
            print("Page Number:", data["page_number"])

            print("\n===== STRUCTURED JSON =====")

            print(
                json.dumps(
                    data,
                    indent=4,
                    ensure_ascii=False
                )
            )

            print("\n===== VALIDATION =====")

            print("Status:", validation["status"])
            print("Rows:", validation["row_count"])
            print("Columns:", validation["column_count"])
            print("Missing Cells:",
                  validation["missing_cells"])

            for error in validation["errors"]:
                print("Error:", error)

            for warning in validation["warnings"]:
                print("Warning:", warning)

            if dataframe is not None:

                print("\n===== DATAFRAME =====")

                print(
                    dataframe.to_string(index=False)
                )

            else:

                print("DataFrame creation skipped.")

            for note in data["notes"]:
                print("Note:", note)

        if result["valid_table_count"] != result["table_count"]:

            raise AssertionError(
                "One or more tables have invalid structure."
            )

        print("\n===== ANALYTICS =====")

        print("Model:", result["model"])
        print("Response Time:",
              result["response_time"], "seconds")
        print("Input Tokens:", result["input_tokens"])
        print("Output Tokens:", result["output_tokens"])
        print("Total Tokens:", result["total_tokens"])

        print("\nTable Extraction Test: PASSED")

        passed += 1

    except Exception as e:

        print("\nTable Extraction Test: FAILED")
        print("Error:", e)

        failed += 1


print("\n===== FINAL EXTRACTION REPORT =====")

print("Documents:", len(files))
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:

    print("Overall Status: PASSED")

else:

    print("Overall Status: FAILED")
    raise SystemExit(1)
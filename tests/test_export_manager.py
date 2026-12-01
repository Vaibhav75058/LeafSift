from pathlib import Path

from core.export_manager import (
    get_supported_features,
    get_supported_formats,
    export_result
)

from core.conversation_engine import ConversationEngine


print("\n===== EXPORT MANAGER TESTS =====")


table_result = {
    "source_file": "table.pdf",
    "tables": [
        {
            "table_id": 1,
            "data": {
                "table_name": "Student Marks",
                "page_number": 1,
                "columns": ["Name", "Marks"],
                "rows": [
                    ["Ankit", "85"],
                    ["Vineet", "92"]
                ],
                "notes": []
            }
        }
    ]
}


custom_result = {
    "data": {
        "source_file": "offer_letter.txt",
        "fields": [
            {
                "field_name": "Employee Name",
                "value": "Amit Sharma",
                "status": "found",
                "evidence": "Employee Name: Amit Sharma",
                "page_number": None
            }
        ],
        "notes": []
    }
}


invoice_result = {
    "data": {
        "document_type": "invoice",
        "invoice_number": "INV-001",
        "vendor_name": "ABC Technologies",
        "currency": "INR",
        "line_items": [
            {
                "description": "Keyboard",
                "quantity": 2,
                "unit_price": 1000,
                "amount": 2000
            }
        ],
        "subtotal": 2000,
        "tax_rate": 18,
        "tax_amount": 360,
        "discount": 0,
        "other_charges": 0,
        "rounding_adjustment": 0,
        "grand_total": 2360,
        "source_file": "invoice.pdf",
        "missing_fields": [],
        "notes": []
    }
}


document_result = {
    "data": {
        "document_type": "Report",
        "title": "AI Report",
        "language": "English",
        "author": None,
        "date": None,
        "summary": "Introduction to AI.",
        "key_points": [
            "AI automates tasks."
        ],
        "keywords": ["AI"],
        "source_files": ["report.pdf"],
        "missing_fields": [
            "author",
            "date"
        ]
    }
}


summary_result = {
    "summary": "Artificial intelligence automates tasks.",
    "summary_type": "executive",
    "length": "short",
    "language": "english"
}


chat_result = {
    "answer": "AI means artificial intelligence."
}


comparison_result = {
    "data": {
        "document_type": "Offer Letter",
        "overview": "Comparison of two offers.",
        "comparisons": [
            {
                "criterion": "Annual Salary",
                "values": [
                    {
                        "document_id": "DOC_1",
                        "value": "INR 600000",
                        "evidence": "Annual Salary: INR 600000",
                        "page_number": None,
                        "status": "found"
                    },
                    {
                        "document_id": "DOC_2",
                        "value": "INR 800000",
                        "evidence": "Annual Salary: INR 800000",
                        "page_number": None,
                        "status": "found"
                    }
                ],
                "classification": "different",
                "explanation": "Second offer has higher salary."
            }
        ],
        "similarities": [],
        "differences": [
            "Annual salaries differ."
        ],
        "conflicts": [],
        "missing_information": [],
        "conclusion": "Salary differs.",
        "notes": []
    },
    "sources": [
        {
            "document_id": "DOC_1",
            "filename": "offer_a.txt"
        },
        {
            "document_id": "DOC_2",
            "filename": "offer_b.txt"
        }
    ],
    "criteria": ["Annual Salary"],
    "comparison_mode": "custom",
    "document_count": 2,
    "total_criteria": 1,
    "similar_count": 0,
    "different_count": 1,
    "conflict_count": 0,
    "missing_count": 0,
    "uncertain_count": 0,
    "model": "test-model",
    "response_time": 1.5,
    "input_tokens": 350,
    "output_tokens": 150,
    "total_tokens": 500
}


engine = ConversationEngine(
    [
        "assets/sample_documents/offer_letter.txt"
    ]
)


conversation_response = {
    "answer": "The employee's annual salary is INR 600000.",
    "status": "answered",
    "sources": [
        {
            "document_id": "DOC_1",
            "filename": "offer_letter.txt",
            "evidence": "Annual Salary: INR 600000",
            "page_number": None,
            "evidence_status": "unverified"
        }
    ],
    "source_count": 1,
    "matched_count": 0,
    "source_validation": "valid",
    "warnings": [],
    "notes": [],
    "model": "test-model",
    "response_time": 1.2,
    "input_tokens": 100,
    "output_tokens": 50,
    "total_tokens": 150
}


engine.memory.add_turn(
    "What is the employee's annual salary?",
    conversation_response
)


engine.memory.add_turn(
    "What is the employee's PAN number?",
    {
        "answer": "The PAN number is not available in the document.",
        "status": "not_found",
        "sources": [],
        "source_count": 0,
        "matched_count": 0,
        "source_validation": "valid",
        "warnings": [],
        "notes": [],
        "model": "test-model",
        "response_time": 0.8,
        "input_tokens": 100,
        "output_tokens": 30,
        "total_tokens": 130
    }
)


conversation_result = engine.get_conversation()


samples = {
    "table": table_result,
    "all_tables": table_result,
    "custom_fields": custom_result,
    "invoice": invoice_result,
    "invoice_items": invoice_result,
    "document": document_result,
    "summary": summary_result,
    "chat": chat_result,
    "comparison": comparison_result,
    "conversation": conversation_result
}


expected_registry = {
    "table": ["csv", "xlsx", "json"],
    "all_tables": ["xlsx"],
    "custom_fields": ["csv", "xlsx", "json"],
    "invoice": ["csv", "xlsx", "json"],
    "invoice_items": ["csv"],
    "document": ["csv", "xlsx", "json"],
    "summary": ["txt", "csv", "xlsx", "json"],
    "chat": ["txt", "csv", "xlsx", "json"],
    "comparison": ["csv", "xlsx", "json"],
    "conversation": ["txt", "csv", "xlsx", "json"]
}


features = get_supported_features()

assert len(features) == 10
assert set(features) == set(expected_registry)
assert set(features) == set(samples)

print("Feature Registry: PASSED")


for feature, expected_formats in expected_registry.items():

    actual_formats = get_supported_formats(feature)

    assert len(actual_formats) == len(expected_formats)
    assert set(actual_formats) == set(expected_formats)


total_combinations = sum(
    len(get_supported_formats(feature))
    for feature in features
)

assert total_combinations == 29

print("Format Registry: PASSED")


passed = 0
failed = 0
additional_checks = 2


for feature in features:

    formats = get_supported_formats(feature)

    for export_format in formats:

        exported_path = None

        try:

            result = export_result(
                feature=feature,
                result=samples[feature],
                export_format=export_format,
                question="What is AI?",
                include_download=True
            )

            exported_path = Path(result["file_path"])

            assert result["status"] == "success"

            assert result["feature"] == feature

            assert result["format"] == export_format

            assert exported_path.is_file()

            assert isinstance(
                result["download"]["data"],
                bytes
            )

            assert result["download"]["size_bytes"] > 0

            assert result["download"]["data"] == (
                exported_path.read_bytes()
            )

            assert result["download"]["size_bytes"] == (
                exported_path.stat().st_size
            )

            print(
                f"{feature} / {export_format}: PASSED"
            )

            passed += 1

        except Exception as error:

            print(
                f"{feature} / {export_format}: FAILED"
            )

            print("Error:", repr(error))

            failed += 1

        finally:

            if exported_path is not None:
                exported_path.unlink(missing_ok=True)


try:

    get_supported_formats("unknown")

except ValueError:

    print("Invalid Feature Rejection: PASSED")
    additional_checks += 1

else:

    raise AssertionError(
        "Invalid feature accepted."
    )


try:

    export_result(
        "all_tables",
        table_result,
        "csv"
    )

except ValueError:

    print("Unsupported Combination: PASSED")
    additional_checks += 1

else:

    raise AssertionError(
        "Unsupported combination accepted."
    )


try:

    export_result(
        "summary",
        [],
        "txt"
    )

except ValueError:

    print("Invalid Result Rejection: PASSED")
    additional_checks += 1

else:

    raise AssertionError(
        "Invalid result accepted."
    )


local_result = export_result(
    "summary",
    summary_result,
    "txt",
    include_download=False
)

local_path = Path(local_result["file_path"])

try:

    assert local_result["status"] == "success"

    assert "download" not in local_result

    assert local_path.is_file()

    print("Local Export Mode: PASSED")

    additional_checks += 1

finally:

    local_path.unlink(missing_ok=True)


print("\n===== FINAL REPORT =====")

print("Export Features:", len(features))

print("Export Combinations:", passed + failed)

print("Passed:", passed)

print("Failed:", failed)

print("Additional Checks Passed:", additional_checks)

print("Total Checks Passed:", passed + additional_checks)

print(
    "Overall Status:",
    "PASSED" if failed == 0 else "FAILED"
)

assert passed + failed == 29

assert additional_checks == 6

if failed:

    raise SystemExit(1)
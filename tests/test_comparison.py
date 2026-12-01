from copy import deepcopy
from pathlib import Path
from io import BytesIO

from openpyxl import load_workbook

from schemas.comparison_schema import (
    ComparisonResult
)

from utils.comparison_validator import (
    validate_criteria,
    validate_comparison
)

from core.comparison_engine import (
    prepare_comparison_documents
)

from core.comparison_exporter import (
    comparison_to_dataframe
)

from core.export_manager import (
    export_result,
    get_supported_features,
    get_supported_formats
)


print("\n===== COMPARISON TESTS =====")


result = {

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

    "document_count": 2,

    "total_criteria": 1,

    "similar_count": 0,

    "different_count": 1,

    "conflict_count": 0,

    "missing_count": 0,

    "uncertain_count": 0,

    "model": "test-model",

    "response_time": 1.5,

    "total_tokens": 500

}


def expect_error(function):

    try:

        function()

    except ValueError:

        return

    raise AssertionError(
        "Invalid input was accepted."
    )


ComparisonResult.model_validate(
    result["data"]
)

print("Schema Validation: PASSED")


assert validate_criteria(
    [" Annual Salary "]
) == ["Annual Salary"]

print("Custom Criteria: PASSED")


expect_error(
    lambda: validate_criteria(
        ["Salary", "salary"]
    )
)

print("Duplicate Criteria Rejection: PASSED")


expect_error(
    lambda: validate_criteria([""])
)

print("Empty Criteria Rejection: PASSED")


validation = validate_comparison(
    result["data"],
    ["DOC_1", "DOC_2"],
    result["criteria"]
)

assert validation["status"] == "valid"

print("Comparison Validation: PASSED")


invalid = deepcopy(result)

invalid["data"]["comparisons"][0]["values"].pop()

validation = validate_comparison(
    invalid["data"],
    ["DOC_1", "DOC_2"]
)

assert validation["status"] == "invalid"

print("Missing Document Mapping: PASSED")


validation = validate_comparison(
    result["data"],
    ["DOC_1", "DOC_2"],
    ["Notice Period"]
)

assert validation["status"] == "invalid"

print("Criteria Mismatch Rejection: PASSED")


missing = deepcopy(result)

row = missing["data"]["comparisons"][0]

row["values"][1]["status"] = "not_found"
row["values"][1]["value"] = None
row["values"][1]["evidence"] = None

validation = validate_comparison(
    missing["data"],
    ["DOC_1", "DOC_2"]
)

assert validation["status"] == "invalid"

row["classification"] = "missing_information"

validation = validate_comparison(
    missing["data"],
    ["DOC_1", "DOC_2"]
)

assert validation["status"] == "valid"

print("Missing Information Validation: PASSED")


expect_error(
    lambda: prepare_comparison_documents(
        ["sample.txt"]
    )
)

print("Minimum Document Limit: PASSED")


expect_error(
    lambda: prepare_comparison_documents(
        ["sample.txt"] * 6
    )
)

print("Maximum Document Limit: PASSED")


expect_error(
    lambda: prepare_comparison_documents(
        ["sample.txt", "sample.txt"]
    )
)

print("Duplicate Document Rejection: PASSED")


dataframe = comparison_to_dataframe(result)

assert dataframe.iloc[0][
    "DOC_1 - offer_a.txt"
] == "INR 600000"

assert dataframe.iloc[0][
    "DOC_2 - offer_b.txt"
] == "INR 800000"

print("Side-by-Side Data Accuracy: PASSED")


assert len(get_supported_features()) == 10

assert sum(
    len(get_supported_formats(feature))
    for feature in get_supported_features()
) == 29

print("Updated Export Registry: PASSED")


for export_format in ["csv", "xlsx", "json"]:

    exported = export_result(

        feature="comparison",

        result=result,

        export_format=export_format,

        include_download=True

    )

    assert Path(
        exported["file_path"]
    ).is_file()

    assert exported["download"]["size_bytes"] > 0

    if export_format == "xlsx":

        workbook = load_workbook(
            BytesIO(
                exported["download"]["data"]
            )
        )

        assert workbook.sheetnames == [

            "Overview",

            "Comparison",

            "Findings",

            "Evidence",

            "Sources",

            "Analytics"

        ]

        assert workbook["Comparison"]["B2"].value == (
            "INR 600000"
        )

        workbook.close()

    print(
        f"{export_format.upper()} Export: PASSED"
    )


print("\n===== FINAL REPORT =====")

print("Total Tests: 16")
print("Passed: 16")
print("Failed: 0")
print("Overall Status: PASSED")
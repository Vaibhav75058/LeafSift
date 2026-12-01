from core.comparison_engine import (
    compare_documents
)

from core.comparison_exporter import (
    comparison_to_dataframe
)

from core.export_manager import (
    export_result
)


folder = "assets/sample_documents"


offers = [

    f"{folder}/comparison_offer_a.txt",

    f"{folder}/comparison_offer_b.txt"

]


contracts = [

    f"{folder}/comparison_contract_a.txt",

    f"{folder}/comparison_contract_b.txt"

]


print("\n===== AUTOMATIC COMPARISON =====")


automatic = compare_documents(offers)

assert automatic["document_count"] == 2

assert automatic["total_criteria"] > 0

print(
    comparison_to_dataframe(
        automatic
    ).to_string(index=False)
)

print("Automatic Comparison: PASSED")


print("\n===== CUSTOM COMPARISON =====")


criteria = [

    "Annual Salary",

    "Designation",

    "Notice Period",

    "Work Mode",

    "Probation",

    "Health Insurance",

    "Joining Bonus"

]


result = compare_documents(
    offers,
    criteria
)


assert result["total_criteria"] == 7

assert result["similar_count"] == 2

assert result["different_count"] == 4

assert result["missing_count"] == 1

assert result["conflict_count"] == 0

assert result["uncertain_count"] == 0


lookup = {

    row["criterion"]: row

    for row in result["data"]["comparisons"]

}


assert lookup["Annual Salary"][
    "classification"
] == "different"


assert lookup["Designation"][
    "classification"
] == "similar"


assert lookup["Joining Bonus"][
    "classification"
] == "missing_information"


print(
    comparison_to_dataframe(
        result
    ).to_string(index=False)
)


print("\nCustom Comparison: PASSED")

print("Similarity Detection: PASSED")

print("Difference Detection: PASSED")

print("Missing Information Detection: PASSED")


print("\n===== CONFLICT DETECTION =====")


conflicts = compare_documents(

    contracts,

    criteria=[
        "Payment Amount",
        "Delivery Period"
    ]

)


assert conflicts["conflict_count"] == 1

assert conflicts["similar_count"] == 1

print("Conflict Detection: PASSED")


print("\n===== EXPORT TESTING =====")


for export_format in [
    "csv",
    "xlsx",
    "json"
]:

    exported = export_result(

        feature="comparison",

        result=result,

        export_format=export_format,

        include_download=True

    )

    assert exported["download"]["size_bytes"] > 0

    print(
        f"{export_format.upper()} Export: PASSED"
    )

    print(
        "Filename:",
        exported["filename"]
    )


print("\n===== API ANALYTICS =====")


for name, item in [

    ("Automatic", automatic),

    ("Custom", result),

    ("Conflict", conflicts)

]:

    print(
        name,
        "Response Time:",
        item["response_time"],
        "seconds"
    )

    print(
        name,
        "Tokens:",
        item["total_tokens"]
    )


print("\n===== FINAL REPORT =====")

print("Automatic Comparison: PASSED")
print("Custom Comparison: PASSED")
print("Similarity Detection: PASSED")
print("Difference Detection: PASSED")
print("Missing Information Detection: PASSED")
print("Conflict Detection: PASSED")
print("CSV Export: PASSED")
print("Excel Export: PASSED")
print("JSON Export: PASSED")

print("\nOverall Status: PASSED")
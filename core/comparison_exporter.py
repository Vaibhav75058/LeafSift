import pandas as pd

from schemas.comparison_schema import (
    ComparisonResult
)

from utils.comparison_validator import (
    validate_comparison
)

from core.export_engine import (
    export_csv,
    export_json,
    export_multi_sheet_excel
)


def get_validated_comparison(result):

    data = ComparisonResult.model_validate(
        result["data"]
    ).model_dump()

    document_ids = [
        source["document_id"]
        for source in result["sources"]
    ]

    if not 2 <= len(document_ids) <= 5:

        raise ValueError("Invalid document count.")

    if len(set(document_ids)) != len(document_ids):

        raise ValueError("Duplicate document IDs.")

    validation = validate_comparison(
        data,
        document_ids,
        result.get("criteria")
    )

    if validation["status"] == "invalid":

        raise ValueError(
            "Invalid comparison data."
        )

    return data


def comparison_to_dataframe(result):

    data = get_validated_comparison(result)

    rows = []

    for comparison in data["comparisons"]:

        row = {
            "Criterion": comparison["criterion"]
        }

        values = {
            item["document_id"]: item
            for item in comparison["values"]
        }

        for source in result["sources"]:

            document_id = source["document_id"]

            column = (
                f"{document_id} - "
                f"{source['filename']}"
            )

            item = values[document_id]

            if item["status"] == "not_found":

                row[column] = "Not available"

            elif item["status"] == "uncertain":

                row[column] = (
                    f"Uncertain: {item['value']}"
                    if item["value"] is not None
                    else "Uncertain"
                )

            else:

                row[column] = item["value"]

        row["Classification"] = (
            comparison["classification"]
        )

        row["Explanation"] = (
            comparison["explanation"]
        )

        rows.append(row)

    return pd.DataFrame(rows)


def comparison_evidence_dataframe(result):

    rows = []

    sources = {
        source["document_id"]: source["filename"]
        for source in result["sources"]
    }

    for comparison in result["data"]["comparisons"]:

        for item in comparison["values"]:

            rows.append({

                "Criterion": comparison["criterion"],

                "Document ID": item["document_id"],

                "Source File": sources[
                    item["document_id"]
                ],

                "Value": item["value"],

                "Evidence": item["evidence"],

                "Page Number": item["page_number"],

                "Status": item["status"]

            })

    return pd.DataFrame(rows)


def export_comparison(
    result,
    export_format="xlsx"
):

    export_format = export_format.lower()

    if export_format not in {
        "csv", "xlsx", "json"
    }:

        raise ValueError(
            "Unsupported comparison export format."
        )

    data = get_validated_comparison(result)

    dataframe = comparison_to_dataframe(result)

    filename = "leafsift_comparison_report"

    if export_format == "csv":

        return export_csv(
            dataframe,
            filename
        )

    if export_format == "json":

        return export_json(
            result,
            filename
        )

    summary = pd.DataFrame({

        "Field": [
            "Document Type",
            "Overview",
            "Conclusion"
        ],

        "Value": [
            data["document_type"],
            data["overview"],
            data["conclusion"]
        ]

    })

    findings = []

    categories = {

        "Similarities": data["similarities"],

        "Differences": data["differences"],

        "Conflicts": data["conflicts"],

        "Missing Information": data["missing_information"],

        "Notes": data["notes"]

    }

    for category, items in categories.items():

        for item in items:

            findings.append({
                "Category": category,
                "Finding": item
            })

    analytics = pd.DataFrame({

        "Metric": [
            "Documents Compared",
            "Total Criteria",
            "Similar",
            "Different",
            "Conflicting",
            "Missing Information",
            "Uncertain",
            "Model",
            "Response Time",
            "Total Tokens"
        ],

        "Value": [
            result["document_count"],
            result["total_criteria"],
            result["similar_count"],
            result["different_count"],
            result["conflict_count"],
            result["missing_count"],
            result["uncertain_count"],
            result.get("model"),
            result.get("response_time"),
            result.get("total_tokens")
        ]

    })

    sheets = {

        "Overview": summary,

        "Comparison": dataframe,

        "Findings": pd.DataFrame(
            findings,
            columns=["Category", "Finding"]
        ),

        "Evidence": comparison_evidence_dataframe(
            result
        ),

        "Sources": pd.DataFrame(
            result["sources"]
        ),

        "Analytics": analytics

    }

    return export_multi_sheet_excel(
        sheets,
        filename
    )
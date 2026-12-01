def validate_criteria(criteria):

    if criteria is None:
        return []

    if not isinstance(criteria, list):
        raise ValueError("Criteria must be a list.")

    if len(criteria) > 20:
        raise ValueError("Maximum 20 criteria allowed.")

    cleaned = []
    seen = set()

    for criterion in criteria:

        if not isinstance(criterion, str):
            raise ValueError("Invalid criterion.")

        criterion = criterion.strip()

        if not criterion:
            raise ValueError("Empty criterion.")

        if len(criterion) > 150:
            raise ValueError("Criterion is too long.")

        key = criterion.casefold()

        if key in seen:
            raise ValueError("Duplicate criterion.")

        seen.add(key)
        cleaned.append(criterion)

    return cleaned


def validate_comparison(
    data,
    document_ids,
    criteria=None
):

    errors = []
    warnings = []

    expected_ids = set(document_ids)

    rows = data["comparisons"]

    if not rows:
        errors.append("No comparison rows generated.")

    seen_criteria = set()

    for row in rows:

        criterion = row["criterion"].strip().casefold()

        if not criterion:
            errors.append("Empty comparison criterion.")

        if criterion in seen_criteria:
            errors.append("Duplicate comparison criterion.")

        seen_criteria.add(criterion)

        values = row["values"]

        actual_ids = [
            item["document_id"]
            for item in values
        ]

        if (
            set(actual_ids) != expected_ids
            or len(actual_ids) != len(expected_ids)
        ):
            errors.append(
                f"Invalid document mapping: {criterion}"
            )

        for item in values:

            status = item["status"]
            value = item["value"]
            evidence = item["evidence"]
            page = item["page_number"]

            if status == "found":

                if not value or not value.strip():
                    errors.append(
                        f"Missing value: {criterion}"
                    )

                if not evidence or not evidence.strip():
                    warnings.append(
                        f"Missing evidence: {criterion}"
                    )

            if status == "not_found" and value is not None:

                errors.append(
                    f"Unexpected value: {criterion}"
                )

            if page is not None and page < 1:

                errors.append(
                    f"Invalid page number: {criterion}"
                )

        statuses = [
            item["status"]
            for item in values
        ]

        if "uncertain" in statuses:

            if row["classification"] != "uncertain":
                errors.append(
                    f"Uncertainty not preserved: {criterion}"
                )

        elif "not_found" in statuses:

            if row["classification"] != "missing_information":
                errors.append(
                    f"Missing information not preserved: {criterion}"
                )

        elif row["classification"] == "missing_information":

            errors.append(
                f"Incorrect missing classification: {criterion}"
            )

    if criteria:

        requested = {
            criterion.casefold()
            for criterion in criteria
        }

        if requested != seen_criteria:

            errors.append(
                "Requested criteria do not match output."
            )

    status = "valid"

    if errors:
        status = "invalid"

    elif warnings:
        status = "valid_with_warnings"

    return {
        "status": status,
        "errors": errors,
        "warnings": warnings
    }
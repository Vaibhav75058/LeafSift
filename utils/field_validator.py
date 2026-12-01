MAX_FIELDS = 30
MAX_FIELD_LENGTH = 100


def validate_requested_fields(fields):

    if not isinstance(fields, list):
        raise ValueError("Fields must be a list.")

    if not fields:
        raise ValueError("No fields provided.")

    if len(fields) > MAX_FIELDS:
        raise ValueError(
            "Maximum 30 fields are allowed."
        )

    cleaned_fields = []
    seen = set()

    for field in fields:

        if not isinstance(field, str):
            raise ValueError(
                "Field names must be strings."
            )

        field = field.strip()

        if not field:
            raise ValueError(
                "Field name cannot be empty."
            )

        if len(field) > MAX_FIELD_LENGTH:
            raise ValueError(
                "Field name is too long."
            )

        normalized = field.casefold()

        if normalized in seen:
            raise ValueError(
                f"Duplicate field: {field}"
            )

        seen.add(normalized)

        cleaned_fields.append(field)

    return cleaned_fields


def validate_extracted_fields(requested, extracted):

    expected = [
        field.casefold()
        for field in requested
    ]

    received = [
        field["field_name"].strip().casefold()
        for field in extracted
    ]

    missing = [
        field
        for field in expected
        if field not in received
    ]

    unexpected = [
        field
        for field in received
        if field not in expected
    ]

    duplicates = sorted({
        field
        for field in received
        if received.count(field) > 1
    })

    errors = []

    if missing:
        errors.append("Requested fields are missing.")

    if unexpected:
        errors.append("Unexpected fields returned.")

    if duplicates:
        errors.append("Duplicate fields returned.")

    for field in extracted:

        name = field["field_name"]
        status = field["status"]
        value = field["value"]
        evidence = field["evidence"]
        page = field["page_number"]

        if status == "found":

            if not value or not value.strip():
                errors.append(
                    f"{name}: Missing extracted value."
                )

            if not evidence or not evidence.strip():
                errors.append(
                    f"{name}: Missing evidence."
                )

        if status == "not_found":

            if value is not None:
                errors.append(
                    f"{name}: Unexpected value."
                )

            if evidence is not None or page is not None:
                errors.append(
                    f"{name}: Unexpected source evidence."
                )

        if page is not None and page < 1:
            errors.append(
                f"{name}: Invalid page number."
            )

    return {
        "status": "invalid" if errors else "valid",
        "missing_fields": missing,
        "unexpected_fields": unexpected,
        "duplicate_fields": duplicates,
        "errors": errors
    }
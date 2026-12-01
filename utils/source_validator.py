def normalize_text(text):

    return " ".join(
        text.casefold().split()
    )


def validate_sources(
    sources,
    documents,
    status="answered"
):

    document_map = {

        document["document_id"]: document

        for document in documents

    }

    validated = []
    warnings = []
    seen = set()

    for source in sources:

        document_id = source["document_id"]

        if document_id not in document_map:

            warnings.append(
                f"Unknown document ID: {document_id}"
            )

            continue

        evidence = source["evidence"].strip()

        if not evidence:

            warnings.append(
                f"Empty evidence: {document_id}"
            )

            continue

        page_number = source["page_number"]

        if page_number is not None:

            if page_number < 1:

                warnings.append(
                    f"Invalid page number: {document_id}"
                )

                page_number = None

        document = document_map[document_id]

        if document.get("extension") != ".pdf":

            if page_number is not None:

                warnings.append(
                    f"Page reference removed: {document_id}"
                )

            page_number = None

        source_text = document.get("source_text")

        evidence_status = "unverified"

        if source_text is not None:

            if normalize_text(evidence) in normalize_text(
                source_text
            ):

                evidence_status = "matched"

            else:

                evidence_status = "not_matched"

                warnings.append(
                    f"Evidence not matched: {document_id}"
                )

        key = (

            document_id,

            normalize_text(evidence),

            page_number

        )

        if key in seen:

            continue

        seen.add(key)

        validated.append({

            "document_id": document_id,

            "filename": document["filename"],

            "evidence": evidence,

            "page_number": page_number,

            "evidence_status": evidence_status

        })

    if status == "answered" and not validated:

        warnings.append(
            "Answer has no usable source references."
        )

    if status == "not_found" and validated:

        warnings.append(
            "Not-found response contains references."
        )

    return {

        "sources": validated,

        "source_count": len(validated),

        "matched_count": sum(

            source["evidence_status"] == "matched"

            for source in validated

        ),

        "validation_status": (

            "valid_with_warnings"

            if warnings else "valid"

        ),

        "warnings": warnings

    }
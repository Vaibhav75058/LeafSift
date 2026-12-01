import json

from core.chat_engine import prepare_documents
from core.extractor import extract_document_info

files = [
    "assets/sample_documents/sample.pdf",
    "assets/sample_documents/sample.jpg"
]

try:

    documents = prepare_documents(files)

    print("\n===== STRUCTURED DATA EXTRACTION =====")

    result = extract_document_info(documents)

    print("\n===== EXTRACTED JSON =====\n")

    print(
        json.dumps(
            result["data"],
            indent=4,
            ensure_ascii=False
        )
    )

    print("\n===== INDIVIDUAL FIELDS =====")

    data = result["data"]

    print("Document Type:", data["document_type"])
    print("Title:", data["title"])
    print("Language:", data["language"])
    print("Author:", data["author"])
    print("Date:", data["date"])
    print("Keywords:", data["keywords"])
    print("Missing Fields:", data["missing_fields"])

    print("\n===== ANALYTICS =====")

    print("Model:", result["model"])
    print("Response Time:",
          result["response_time"], "seconds")
    print("Input Tokens:", result["input_tokens"])
    print("Output Tokens:", result["output_tokens"])
    print("Total Tokens:", result["total_tokens"])

    print("\nStructured Output Test: PASSED")

except Exception as e:

    print("\nStructured Output Test: FAILED")
    print("Error:", e)

    raise SystemExit(1)
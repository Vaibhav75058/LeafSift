from io import BytesIO
from pathlib import Path

from openpyxl import load_workbook

from core.chat_engine import (
    prepare_documents,
    ask_document
)

from core.extractor import (
    extract_document_info
)

from core.summarizer import (
    generate_summary
)

from core.export_manager import (
    export_result
)


print("\n===== COMPLETE EXPORT INTEGRATION =====")


file_path = (
    "assets/sample_documents/offer_letter.txt"
)


documents = prepare_documents(
    [file_path]
)


print("\nExtracting document metadata...")


document_result = extract_document_info(
    documents
)


assert document_result["data"]["document_type"]

print("Document Extraction: PASSED")


metadata_export = export_result(

    feature="document",

    result=document_result,

    export_format="xlsx",

    include_download=True

)


workbook = load_workbook(

    BytesIO(
        metadata_export["download"]["data"]
    )

)

assert "Metadata" in workbook.sheetnames

assert "Key Points" in workbook.sheetnames

workbook.close()


print("Metadata Excel Download: PASSED")


print("\nGenerating AI summary...")


summary_result = generate_summary(

    documents,

    summary_type="executive",

    length="short",

    language="english"

)


assert summary_result["summary"].strip()

print("Summary Generation: PASSED")


summary_export = export_result(

    feature="summary",

    result=summary_result,

    export_format="txt",

    include_download=True

)


content = summary_export[
    "download"
]["data"].decode("utf-8")


assert summary_result["summary"] in content

print("Summary TXT Download: PASSED")


print("\nAsking document question...")


question = (
    "What is the employee name "
    "and designation?"
)


chat_result = ask_document(
    question,
    documents
)


assert "Amit Sharma" in chat_result["answer"]

assert "software developer" in (
    chat_result["answer"].lower()
)

print("Document Q&A: PASSED")


chat_export = export_result(

    feature="chat",

    result=chat_result,

    export_format="json",

    question=question,

    include_download=True

)


assert chat_export["download"]["mime_type"] == (
    "application/json"
)

print("Chat JSON Download: PASSED")


print("\n===== GENERATED FILES =====")


for result in [

    metadata_export,

    summary_export,

    chat_export

]:

    assert Path(
        result["file_path"]
    ).is_file()

    print("\nFeature:", result["feature"])

    print("Filename:", result["filename"])

    print("Size:", result["file_size_kb"], "KB")

    print("MIME:", result["download"]["mime_type"])


print("\n===== API USAGE =====")


for name, result in [

    ("Metadata", document_result),

    ("Summary", summary_result),

    ("Chat", chat_result)

]:

    print(

        name,

        "Tokens:",

        result.get("total_tokens")

    )


print("\n===== FINAL INTEGRATION REPORT =====")

print("Document Extraction: PASSED")

print("Metadata Export: PASSED")

print("Summary Generation: PASSED")

print("Summary Export: PASSED")

print("Document Q&A: PASSED")

print("Chat Export: PASSED")

print("Overall Status: PASSED")
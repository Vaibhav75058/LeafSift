from io import BytesIO

from openpyxl import load_workbook

from core.chat_memory import ChatMemory

from utils.source_validator import validate_sources

from core.export_manager import (

    export_result,

    get_supported_features,

    get_supported_formats

)


print("\n===== CHAT MEMORY TESTS =====")


memory = ChatMemory(
    max_context_turns=2
)


response = {

    "answer": "The annual salary is INR 600000.",

    "status": "answered",

    "sources": [

        {

            "document_id": "DOC_1",

            "filename": "offer_letter.txt",

            "evidence": "Annual Salary: INR 600000",

            "page_number": None,

            "evidence_status": "matched"

        }

    ],

    "model": "test-model",

    "response_time": 1.5,

    "total_tokens": 100,

    "warnings": []

}


assert memory.get_turn_count() == 0

print("Empty Memory Initialization: PASSED")


memory.add_turn(
    "What is the salary?",
    response
)

assert memory.get_turn_count() == 1

print("Message Storage: PASSED")


memory.add_turn(
    "What is the monthly salary?",
    response
)

memory.add_turn(
    "What is the annual salary?",
    response
)

assert memory.get_turn_count() == 3

print("Complete History Preservation: PASSED")


context = memory.get_context()

assert len(context) == 2

assert context[0]["question"] == (
    "What is the monthly salary?"
)

print("Context Window Limit: PASSED")


history = memory.get_history()

history.clear()

assert memory.get_turn_count() == 3

print("History Copy Protection: PASSED")


statistics = memory.get_statistics()

assert statistics["total_tokens"] == 300

assert statistics["total_turns"] == 3

assert statistics["average_response_time"] == 1.5

print("Conversation Analytics: PASSED")


documents = [

    {

        "document_id": "DOC_1",

        "filename": "offer_letter.txt",

        "extension": ".txt",

        "source_text": "Annual Salary: INR 600000"

    }

]


sources = [

    {

        "document_id": "DOC_1",

        "evidence": "Annual Salary: INR 600000",

        "page_number": None

    }

]


validation = validate_sources(
    sources,
    documents
)

assert validation["source_count"] == 1

assert validation["matched_count"] == 1

print("Source Evidence Matching: PASSED")


invalid_sources = [

    {

        "document_id": "DOC_99",

        "evidence": "Unknown document",

        "page_number": None

    }

]


validation = validate_sources(
    invalid_sources,
    documents
)

assert validation["source_count"] == 0

assert validation["warnings"]

print("Unknown Source Rejection: PASSED")


validation = validate_sources(

    [

        {

            "document_id": "DOC_1",

            "evidence": "Annual Salary: INR 900000",

            "page_number": None

        }

    ],

    documents

)

assert validation["sources"][0][
    "evidence_status"
] == "not_matched"

print("Unmatched Evidence Detection: PASSED")


validation = validate_sources(

    [

        {

            "document_id": "DOC_1",

            "evidence": "Annual Salary: INR 600000",

            "page_number": 5

        }

    ],

    documents

)

assert validation["sources"][0][
    "page_number"
] is None

print("Unsupported Page Reference Removal: PASSED")


validation = validate_sources(

    sources + sources,

    documents

)

assert validation["source_count"] == 1

print("Duplicate Source Removal: PASSED")


conversation = {

    "session_id": memory.session_id,

    "documents": [

        {

            "document_id": "DOC_1",

            "filename": "offer_letter.txt"

        }

    ],

    "history": memory.get_history(),

    "statistics": memory.get_statistics()

}


for export_format in [
    "txt", "csv", "xlsx", "json"
]:

    exported = export_result(

        feature="conversation",

        result=conversation,

        export_format=export_format,

        include_download=True

    )

    assert exported["status"] == "success"

    assert exported["download"]["size_bytes"] > 0

    if export_format == "xlsx":

        workbook = load_workbook(

            BytesIO(
                exported["download"]["data"]
            )

        )

        assert workbook.sheetnames == [

            "Conversation",

            "Source References",

            "Documents",

            "Analytics",

            "Warnings"

        ]

        assert workbook["Conversation"].max_row == 4

        workbook.close()

    print(
        f"{export_format.upper()} Conversation Export: PASSED"
    )


assert len(get_supported_features()) == 10

assert sum(

    len(get_supported_formats(feature))

    for feature in get_supported_features()

) == 29

print("Export Registry: PASSED")


old_session = memory.session_id

memory.clear()

assert memory.get_turn_count() == 0

assert memory.get_context() == []

assert memory.session_id != old_session

print("Chat Reset: PASSED")


print("\n===== FINAL REPORT =====")

print("Total Tests: 17")

print("Passed: 17")

print("Failed: 0")

print("Overall Status: PASSED")
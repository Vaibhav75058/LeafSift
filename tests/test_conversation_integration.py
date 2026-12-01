import re

from core.conversation_engine import (
    ConversationEngine
)

from core.export_manager import (
    export_result
)


print("\n===== CONVERSATION INTEGRATION =====")


engine = ConversationEngine(

    [

        "assets/sample_documents/offer_letter.txt"

    ]

)


def ask(question):

    result = engine.ask(question)

    print("\nQuestion:", question)

    print("Answer:", result["answer"])

    print("Status:", result["status"])

    print("Response Time:", result["response_time"])

    print("Tokens:", result["total_tokens"])

    for source in result["sources"]:

        print("\nSource:", source["filename"])

        print("Evidence:", source["evidence"])

        print(
            "Verification:",
            source["evidence_status"]
        )

    for warning in result["warnings"]:

        print("Warning:", warning)

    return result


print("\n===== TEST 1: INITIAL QUESTION =====")


first = ask(

    "What is the employee's annual salary? "

    "Provide the amount in INR."

)

normalized = re.sub(
    r"[\s,]",
    "",
    first["answer"]
)

assert "600000" in normalized

assert first["status"] == "answered"

assert first["source_count"] > 0

assert first["matched_count"] > 0

print("\nInitial Question: PASSED")


print("\n===== TEST 2: FOLLOW-UP QUESTION =====")


second = ask(

    "And monthly? Provide the amount in INR."

)

normalized = re.sub(
    r"[\s,]",
    "",
    second["answer"]
)

assert "50000" in normalized

assert second["status"] == "answered"

assert engine.memory.get_turn_count() == 2

print("\nFollow-up Question: PASSED")


print("\n===== TEST 3: CONTEXTUAL QUESTION =====")


third = ask(

    "What is his notice period?"

)

assert "60" in third["answer"]

assert third["status"] == "answered"

print("\nContextual Question: PASSED")


print("\n===== TEST 4: MISSING INFORMATION =====")


fourth = ask(

    "What is the employee's PAN number?"

)

assert fourth["status"] == "not_found"

print("\nMissing Information: PASSED")


print("\n===== TEST 5: CHAT HISTORY =====")


history = engine.get_history()

assert len(history) == 4

assert history[1]["question"] == (
    "And monthly? Provide the amount in INR."
)

print("Chat History: PASSED")


print("\n===== TEST 6: CONVERSATION EXPORT =====")


conversation = engine.get_conversation()


for export_format in [

    "txt",

    "csv",

    "xlsx",

    "json"

]:

    exported = export_result(

        feature="conversation",

        result=conversation,

        export_format=export_format,

        include_download=True

    )

    assert exported["download"]["size_bytes"] > 0

    print(
        f"{export_format.upper()} Export: PASSED"
    )

    print("Filename:", exported["filename"])


print("\n===== CONVERSATION ANALYTICS =====")


for key, value in engine.get_statistics().items():

    print(f"{key}: {value}")


print("\n===== TEST 7: CHAT RESET =====")


engine.clear_chat()

assert engine.get_history() == []

assert engine.get_statistics()["total_turns"] == 0

assert len(engine.get_sources()) == 1

print("Chat Reset: PASSED")


print("\n===== FINAL REPORT =====")

print("Initial Question: PASSED")

print("Follow-up Question: PASSED")

print("Contextual Question: PASSED")

print("Missing Information: PASSED")

print("Chat History: PASSED")

print("Conversation Export: PASSED")

print("Chat Reset: PASSED")

print("Overall Status: PASSED")
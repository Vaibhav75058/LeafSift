import json

from pathlib import Path

import pandas as pd

from openpyxl import load_workbook

from core.summary_exporter import (
    export_summary
)

from core.chat_exporter import (
    export_chat_answer
)


print("\n===== SUMMARY AND CHAT EXPORT TESTS =====")


summary_result = {

    "summary": (
        "Artificial intelligence automates tasks.\n"
        "Machine learning helps systems learn."
    ),

    "summary_type": "executive",

    "length": "short",

    "language": "english",

    "word_count": 10,

    "character_count": 81,

    "model": "test-model",

    "response_time": 1.5,

    "input_tokens": 100,

    "output_tokens": 50,

    "total_tokens": 150

}


chat_result = {

    "answer": (
        "Artificial intelligence enables machines "
        "to perform intelligent tasks."
    ),

    "model": "test-model",

    "response_time": 1.2,

    "input_tokens": 100,

    "output_tokens": 40,

    "total_tokens": 140

}


question = "What is artificial intelligence?"


# Summary TXT

txt = export_summary(
    summary_result,
    "txt"
)

content = Path(
    txt["file_path"]
).read_text(encoding="utf-8")

assert summary_result["summary"] in content

print("Summary TXT Export: PASSED")


# Summary CSV

csv = export_summary(
    summary_result,
    "csv"
)

dataframe = pd.read_csv(
    csv["file_path"]
)

assert len(dataframe) == 2

print("Summary CSV Export: PASSED")


# Summary Excel

excel = export_summary(
    summary_result,
    "xlsx"
)

workbook = load_workbook(
    excel["file_path"]
)

assert workbook.sheetnames == [
    "Summary",
    "Analytics"
]

workbook.close()

print("Summary Excel Export: PASSED")


# Summary JSON

json_file = export_summary(
    summary_result,
    "json"
)

loaded = json.loads(

    Path(
        json_file["file_path"]
    ).read_text(encoding="utf-8")

)

assert loaded == summary_result

print("Summary JSON Export: PASSED")


# Empty summary

try:

    export_summary(
        {"summary": ""},
        "txt"
    )

except ValueError:

    print("Empty Summary Rejection: PASSED")

else:

    raise AssertionError(
        "Empty summary accepted."
    )


# Chat TXT

txt = export_chat_answer(
    chat_result,
    question,
    "txt"
)

content = Path(
    txt["file_path"]
).read_text(encoding="utf-8")

assert question in content

assert chat_result["answer"] in content

print("Chat TXT Export: PASSED")


# Chat CSV

csv = export_chat_answer(
    chat_result,
    question,
    "csv"
)

dataframe = pd.read_csv(
    csv["file_path"]
)

assert dataframe.iloc[0]["Question"] == question

assert dataframe.iloc[0]["Answer"] == (
    chat_result["answer"]
)

print("Chat CSV Export: PASSED")


# Chat Excel

excel = export_chat_answer(
    chat_result,
    question,
    "xlsx"
)

workbook = load_workbook(
    excel["file_path"]
)

assert workbook.sheetnames == [

    "Question and Answer",

    "Analytics"

]

workbook.close()

print("Chat Excel Export: PASSED")


# Chat JSON

json_file = export_chat_answer(
    chat_result,
    question,
    "json"
)

loaded = json.loads(

    Path(
        json_file["file_path"]
    ).read_text(encoding="utf-8")

)

assert loaded["question"] == question

assert loaded["answer"] == chat_result["answer"]

print("Chat JSON Export: PASSED")


# Empty question

try:

    export_chat_answer(
        chat_result,
        "",
        "txt"
    )

except ValueError:

    print("Empty Question Rejection: PASSED")

else:

    raise AssertionError(
        "Empty question accepted."
    )


# Empty answer

try:

    export_chat_answer(
        {"answer": ""},
        question,
        "txt"
    )

except ValueError:

    print("Empty Answer Rejection: PASSED")

else:

    raise AssertionError(
        "Empty answer accepted."
    )


# Invalid format

try:

    export_summary(
        summary_result,
        "exe"
    )

except ValueError:

    print("Invalid Format Rejection: PASSED")

else:

    raise AssertionError(
        "Invalid format accepted."
    )


print("\n===== FINAL REPORT =====")

print("Total Tests: 12")

print("Passed: 12")

print("Failed: 0")

print("Overall Status: PASSED")
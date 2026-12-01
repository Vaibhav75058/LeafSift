import pandas as pd

from core.export_engine import (
    export_csv,
    export_json,
    export_multi_sheet_excel
)

from core.summary_exporter import (
    export_text_file
)


def export_chat_answer(
    result,
    question,
    export_format="txt"
):

    if not isinstance(question, str):

        raise ValueError(
            "Question must be a string."
        )

    question = question.strip()

    if not question:

        raise ValueError(
            "Question cannot be empty."
        )

    answer = result.get("answer")

    if not isinstance(answer, str):

        raise ValueError(
            "Invalid chat answer."
        )

    if not answer.strip():

        raise ValueError(
            "Answer cannot be empty."
        )

    export_format = export_format.lower()

    if export_format not in {
        "txt", "csv", "xlsx", "json"
    }:

        raise ValueError(
            "Unsupported export format."
        )

    filename = "leafsift_chat_answer"

    data = {

        "question": question,

        "answer": answer,

        "model": result.get("model"),

        "response_time": result.get(
            "response_time"
        ),

        "input_tokens": result.get(
            "input_tokens"
        ),

        "output_tokens": result.get(
            "output_tokens"
        ),

        "total_tokens": result.get(
            "total_tokens"
        )

    }

    if export_format == "txt":

        content = (

            "LEAFSIFT DOCUMENT Q&A\n"

            + "=" * 40

            + "\n\nQUESTION:\n"

            + question

            + "\n\nANSWER:\n"

            + answer

        )

        return export_text_file(
            content,
            filename
        )

    if export_format == "json":

        return export_json(
            data,
            filename
        )

    dataframe = pd.DataFrame([{

        "Question": question,

        "Answer": answer

    }])

    if export_format == "csv":

        return export_csv(
            dataframe,
            filename
        )

    analytics = pd.DataFrame({

        "Metric": [
            "Model",
            "Response Time",
            "Input Tokens",
            "Output Tokens",
            "Total Tokens"
        ],

        "Value": [
            data["model"],
            data["response_time"],
            data["input_tokens"],
            data["output_tokens"],
            data["total_tokens"]
        ]

    })

    return export_multi_sheet_excel(

        {
            "Question and Answer": dataframe,
            "Analytics": analytics
        },

        filename

    )
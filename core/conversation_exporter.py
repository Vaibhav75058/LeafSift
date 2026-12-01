import pandas as pd

from core.export_engine import (

    export_csv,

    export_json,

    export_multi_sheet_excel

)

from core.summary_exporter import (
    export_text_file
)


def validate_conversation(conversation):

    if not isinstance(conversation, dict):

        raise ValueError(
            "Invalid conversation."
        )

    history = conversation.get("history")

    if not isinstance(history, list) or not history:

        raise ValueError(
            "Conversation history is empty."
        )

    for turn in history:

        if not turn.get("question"):

            raise ValueError(
                "Invalid conversation question."
            )

        if not turn.get("response", {}).get("answer"):

            raise ValueError(
                "Invalid conversation answer."
            )

    return history


def conversation_to_dataframe(conversation):

    history = validate_conversation(
        conversation
    )

    rows = []

    for turn in history:

        response = turn["response"]

        filenames = list(dict.fromkeys(

            source["filename"]

            for source in response.get("sources", [])

        ))

        rows.append({

            "Turn": turn["turn_id"],

            "Question": turn["question"],

            "Answer": response["answer"],

            "Status": response.get("status"),

            "Sources": ", ".join(filenames),

            "Model": response.get("model"),

            "Response Time": response.get(
                "response_time"
            ),

            "Total Tokens": response.get(
                "total_tokens"
            ),

            "Timestamp": turn["timestamp"]

        })

    return pd.DataFrame(rows)


def conversation_sources_dataframe(conversation):

    rows = []

    for turn in conversation["history"]:

        response = turn["response"]

        for source in response.get("sources", []):

            rows.append({

                "Turn": turn["turn_id"],

                "Document ID": source["document_id"],

                "Filename": source["filename"],

                "Evidence": source["evidence"],

                "Page Number": source["page_number"],

                "Evidence Status": source[
                    "evidence_status"
                ]

            })

    return pd.DataFrame(

        rows,

        columns=[

            "Turn",

            "Document ID",

            "Filename",

            "Evidence",

            "Page Number",

            "Evidence Status"

        ]

    )


def export_conversation(
    conversation,
    export_format="txt"
):

    history = validate_conversation(
        conversation
    )

    export_format = export_format.lower()

    if export_format not in {

        "txt", "csv", "xlsx", "json"

    }:

        raise ValueError(
            "Unsupported conversation export format."
        )

    filename = "leafsift_conversation"

    if export_format == "json":

        return export_json(
            conversation,
            filename
        )

    if export_format == "txt":

        lines = [

            "LEAFSIFT CONVERSATION REPORT",

            "=" * 45,

            "",

            f"Session: {conversation['session_id']}",

            ""

        ]

        for turn in history:

            response = turn["response"]

            lines.extend([

                f"TURN {turn['turn_id']}",

                "-" * 30,

                f"Question: {turn['question']}",

                "",

                f"Answer: {response['answer']}",

                f"Status: {response.get('status')}",

                "",

                "Sources:"

            ])

            for source in response.get("sources", []):

                page = source["page_number"]

                lines.append(

                    f"- {source['filename']}"

                    + (
                        f", Page {page}"
                        if page is not None else ""
                    )

                )

                lines.append(
                    f"  Evidence: {source['evidence']}"
                )

                lines.append(

                    "  Verification: "

                    + source["evidence_status"]

                )

            for warning in response.get("warnings", []):

                lines.append(
                    f"Warning: {warning}"
                )

            lines.append("")

        return export_text_file(

            "\n".join(lines),

            filename

        )

    dataframe = conversation_to_dataframe(
        conversation
    )

    if export_format == "csv":

        return export_csv(
            dataframe,
            filename
        )

    statistics = conversation["statistics"]

    analytics = pd.DataFrame({

        "Metric": list(statistics.keys()),

        "Value": list(statistics.values())

    })

    warnings = []

    for turn in history:

        for warning in turn["response"].get(
            "warnings", []
        ):

            warnings.append({

                "Turn": turn["turn_id"],

                "Warning": warning

            })

    sheets = {

        "Conversation": dataframe,

        "Source References": (
            conversation_sources_dataframe(
                conversation
            )
        ),

        "Documents": pd.DataFrame(

            conversation["documents"],

            columns=["document_id", "filename"]

        ),

        "Analytics": analytics,

        "Warnings": pd.DataFrame(

            warnings,

            columns=["Turn", "Warning"]

        )

    }

    return export_multi_sheet_excel(
        sheets,
        filename
    )
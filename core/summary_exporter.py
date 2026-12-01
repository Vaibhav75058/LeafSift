import time

import pandas as pd

from core.export_engine import (
    export_csv,
    export_json,
    export_multi_sheet_excel,
    build_export_result
)

from utils.export_utils import (
    create_export_path
)


def export_text_file(
    content,
    filename
):

    if not isinstance(content, str):

        raise ValueError(
            "Text content must be a string."
        )

    if not content.strip():

        raise ValueError(
            "Text content cannot be empty."
        )

    start = time.perf_counter()

    # Reuse the safe filename generator.

    path = create_export_path(
        filename,
        "json"
    ).with_suffix(".txt")

    try:

        path.write_text(
            content,
            encoding="utf-8"
        )

    except Exception:

        path.unlink(missing_ok=True)

        raise

    return build_export_result(
        path,
        "txt",
        start
    )


def validate_summary(result):

    summary = result.get("summary")

    if not isinstance(summary, str):

        raise ValueError(
            "Invalid summary content."
        )

    if not summary.strip():

        raise ValueError(
            "Summary cannot be empty."
        )

    return summary


def summary_metadata_dataframe(result):

    fields = {

        "Summary Type": result.get(
            "summary_type"
        ),

        "Length": result.get("length"),

        "Language": result.get("language"),

        "Word Count": result.get("word_count"),

        "Character Count": result.get(
            "character_count"
        ),

        "Model": result.get("model"),

        "Response Time": result.get(
            "response_time"
        ),

        "Input Tokens": result.get(
            "input_tokens"
        ),

        "Output Tokens": result.get(
            "output_tokens"
        ),

        "Total Tokens": result.get(
            "total_tokens"
        )

    }

    return pd.DataFrame({

        "Metric": list(fields.keys()),

        "Value": list(fields.values())

    })


def export_summary(
    result,
    export_format="txt"
):

    summary = validate_summary(result)

    export_format = export_format.lower()

    if export_format not in {
        "txt", "csv", "xlsx", "json"
    }:

        raise ValueError(
            "Unsupported export format."
        )

    summary_type = result.get(
        "summary_type",
        "general"
    )

    filename = f"leafsift_{summary_type}_summary"

    if export_format == "txt":

        content = (

            "LEAFSIFT AI DOCUMENT SUMMARY\n"

            + "=" * 40

            + "\n\n"

            + f"Summary Type: {summary_type}\n"

            + f"Language: {result.get('language')}\n"

            + f"Length: {result.get('length')}\n\n"

            + summary

        )

        return export_text_file(
            content,
            filename
        )

    if export_format == "json":

        return export_json(
            result,
            filename
        )

    paragraphs = [

        paragraph.strip()

        for paragraph in summary.split("\n")

        if paragraph.strip()

    ]

    dataframe = pd.DataFrame({

        "Section": range(
            1,
            len(paragraphs) + 1
        ),

        "Content": paragraphs

    })

    if export_format == "csv":

        return export_csv(
            dataframe,
            filename
        )

    sheets = {

        "Summary": dataframe,

        "Analytics": summary_metadata_dataframe(
            result
        )

    }

    return export_multi_sheet_excel(
        sheets,
        filename
    )
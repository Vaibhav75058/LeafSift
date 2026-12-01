import time
from google.genai import types

from core.gemini_client import get_client, get_model

from utils.prompts import (
    SUMMARY_SYSTEM_PROMPT,
    SUMMARY_TYPES,
    SUMMARY_LENGTHS,
    SUMMARY_LANGUAGES
)


def build_summary_prompt(
    summary_type="executive",
    length="medium",
    language="english"
):

    if summary_type not in SUMMARY_TYPES:
        raise ValueError("Invalid summary type.")

    if length not in SUMMARY_LENGTHS:
        raise ValueError("Invalid summary length.")

    if language not in SUMMARY_LANGUAGES:
        raise ValueError("Invalid summary language.")

    prompt = f"""
    Analyze all the provided documents.

    Summary Requirements:
    {SUMMARY_TYPES[summary_type]}

    Length Requirements:
    {SUMMARY_LENGTHS[length]}

    Language Requirements:
    {SUMMARY_LANGUAGES[language]}

    If multiple documents are provided,
    clearly distinguish their information.
    """

    return prompt


def generate_summary(
    documents,
    summary_type="executive",
    length="medium",
    language="english"
):

    if not documents:
        raise ValueError("No documents provided.")

    prompt = build_summary_prompt(
        summary_type,
        length,
        language
    )

    client = get_client()
    model = get_model()

    start = time.perf_counter()

    response = client.models.generate_content(
        model=model,
        contents=[*documents, prompt],
        config=types.GenerateContentConfig(
            system_instruction=SUMMARY_SYSTEM_PROMPT,
            temperature=0.2
        )
    )

    end = time.perf_counter()

    if not response.text:
        raise ValueError("Empty summary received.")

    usage = response.usage_metadata

    return {
        "summary": response.text,
        "summary_type": summary_type,
        "length": length,
        "language": language,
        "model": model,
        "word_count": len(response.text.split()),
        "character_count": len(response.text),
        "response_time": round(end - start, 2),
        "input_tokens": (
            usage.prompt_token_count if usage else None
        ),
        "output_tokens": (
            usage.candidates_token_count if usage else None
        ),
        "total_tokens": (
            usage.total_token_count if usage else None
        )
    }
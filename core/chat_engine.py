import time
from pathlib import Path
from google.genai import types

from core.gemini_client import get_client, get_model
from core.document_handler import load_document
from utils.prompts import DOCUMENT_CHAT_PROMPT


def prepare_documents(file_paths):

    if not file_paths:
        raise ValueError("No documents provided.")

    contents = []

    for file_path in file_paths:

        filename = Path(file_path).name

        contents.append(f"Source file: {filename}")

        contents.append(load_document(file_path))

    return contents


def ask_document(question, documents):

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if not documents:
        raise ValueError("No documents provided.")

    client = get_client()
    model = get_model()

    contents = [
        *documents,
        f"User Question: {question}"
    ]

    start = time.perf_counter()

    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=DOCUMENT_CHAT_PROMPT,
            temperature=0.2
        )
    )

    end = time.perf_counter()

    if not response.text:
        raise ValueError("Empty response received.")

    usage = response.usage_metadata

    return {
        "answer": response.text,
        "model": model,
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
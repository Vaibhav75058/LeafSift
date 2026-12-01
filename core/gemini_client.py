import os

from functools import lru_cache

from dotenv import load_dotenv
from google import genai
from google.genai import types

from utils.retry_handler import execute_with_retry
from utils.error_handler import ConfigurationError


load_dotenv()


def get_model():

    return os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )


def is_api_configured():

    return bool(
        os.getenv("GEMINI_API_KEY", "").strip()
    )


@lru_cache(maxsize=1)
def create_client():

    api_key = os.getenv(
        "GEMINI_API_KEY",
        ""
    ).strip()

    if not api_key:

        raise ConfigurationError(
            "Gemini API key is missing."
        )

    return genai.Client(
        api_key=api_key,

        http_options=types.HttpOptions(
            timeout=60000,

            retry_options=types.HttpRetryOptions(
                attempts=1
            )
        )
    )


class ReliableModels:

    def generate_content(self, *args, **kwargs):

        return execute_with_retry(

            lambda: create_client().models.generate_content(
                *args,
                **kwargs
            ),

            max_attempts=3,

            base_delay=2,

            max_delay=15
        )

    def __getattr__(self, name):

        return getattr(
            create_client().models,
            name
        )


class ReliableGeminiClient:

    def __init__(self):

        self.models = ReliableModels()

    def __getattr__(self, name):

        return getattr(
            create_client(),
            name
        )


client = ReliableGeminiClient()


def get_client():

    return client
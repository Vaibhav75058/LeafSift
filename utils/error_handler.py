class LeafSiftError(Exception):
    pass


class ConfigurationError(LeafSiftError):
    pass


class RateLimitError(LeafSiftError):
    pass


class ServiceUnavailableError(LeafSiftError):
    pass


def get_status_code(error):

    for attribute in ("code", "status_code"):

        value = getattr(error, attribute, None)

        try:
            return int(value)

        except (TypeError, ValueError):
            continue

    response = getattr(error, "response", None)

    if response is not None:

        try:
            return int(response.status_code)

        except (AttributeError, TypeError, ValueError):
            pass

    return None


def get_error_message(error):

    code = get_status_code(error)

    if isinstance(error, ConfigurationError):

        return (
            "Gemini API is not configured. "
            "Check your API key and environment settings."
        )

    if isinstance(error, RateLimitError):

        return (
            "Too many AI requests. "
            "Please wait a moment and try again."
        )

    if code in (401, 403):

        return (
            "Gemini API authentication failed. "
            "Check your API key and permissions."
        )

    if code == 400:

        return (
            "The AI request could not be processed. "
            "Check your document and input."
        )

    if code == 404:

        return (
            "The selected AI model is unavailable. "
            "Check GEMINI_MODEL in your environment."
        )

    if code == 429:

        return (
            "Gemini API rate limit or quota exceeded. "
            "Try again later or check your API quota."
        )

    if code in (500, 502, 503, 504):

        return (
            "Gemini AI is temporarily unavailable. "
            "Please try again later."
        )

    if isinstance(error, ServiceUnavailableError):

        return (
            "Unable to connect to the AI service. "
            "Please try again."
        )

    if isinstance(error, TimeoutError):

        return (
            "The request timed out. "
            "Try a smaller document."
        )

    if isinstance(error, FileNotFoundError):

        return "The requested file could not be found."

    if isinstance(error, ValueError):

        return (
            "Invalid input or unexpected document data. "
            "Please check your selection."
        )

    return (
        "Something went wrong while processing "
        "your request. Please try again."
    )
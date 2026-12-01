import time

from collections import deque
from pathlib import Path

from utils.error_handler import RateLimitError


MAX_FILENAME_LENGTH = 180

MAX_QUESTION_LENGTH = 4000

MAX_REQUESTS_PER_MINUTE = 6


def validate_filename(filename):

    if not isinstance(filename, str):

        raise ValueError("Invalid filename.")

    filename = filename.strip()

    if not filename:

        raise ValueError("Filename is empty.")

    if len(filename) > MAX_FILENAME_LENGTH:

        raise ValueError("Filename is too long.")

    if (
        "/" in filename
        or "\\" in filename
        or filename in (".", "..")
    ):

        raise ValueError("Invalid filename.")

    if any(ord(character) < 32 for character in filename):

        raise ValueError("Invalid filename characters.")

    if not Path(filename).suffix:

        raise ValueError("File extension is missing.")

    return filename


def validate_question(question):

    if not isinstance(question, str):

        raise ValueError("Invalid question.")

    question = question.strip()

    if not question:

        raise ValueError("Question cannot be empty.")

    if len(question) > MAX_QUESTION_LENGTH:

        raise ValueError(
            "Question exceeds 4000 characters."
        )

    return question


class RequestLimiter:

    def __init__(
        self,
        max_requests=MAX_REQUESTS_PER_MINUTE,
        window_seconds=60,
        clock=time.monotonic
    ):

        if max_requests < 1 or window_seconds <= 0:

            raise ValueError("Invalid rate limit.")

        self.max_requests = max_requests

        self.window_seconds = window_seconds

        self.clock = clock

        self.requests = deque()


    def remove_expired(self):

        current_time = self.clock()

        while self.requests:

            elapsed = current_time - self.requests[0]

            if elapsed < self.window_seconds:

                break

            self.requests.popleft()


    def check(self):

        self.remove_expired()

        if len(self.requests) >= self.max_requests:

            raise RateLimitError(
                "Request limit exceeded."
            )

        self.requests.append(self.clock())

        return True


    def remaining(self):

        self.remove_expired()

        return max(
            0,
            self.max_requests - len(self.requests)
        )
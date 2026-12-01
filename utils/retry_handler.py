import time
import random
import logging

from utils.error_handler import get_status_code


logger = logging.getLogger(__name__)


RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504
}


def is_retryable(error):

    code = get_status_code(error)

    if code not in RETRYABLE_STATUS_CODES:
        return False

    if code == 429:

        message = str(error).lower()

        permanent_quota_errors = (
            "per day",
            "daily quota",
            "limit: 0",
            "billing",
            "daily limit"
        )

        if any(
            text in message
            for text in permanent_quota_errors
        ):
            return False

    return True


def execute_with_retry(
    operation,
    max_attempts=3,
    base_delay=2,
    max_delay=15,
    sleep_fn=time.sleep
):

    if max_attempts < 1:
        raise ValueError("Invalid retry attempts.")

    for attempt in range(1, max_attempts + 1):

        try:

            return operation()

        except Exception as error:

            if (
                attempt == max_attempts
                or not is_retryable(error)
            ):

                raise

            delay = min(
                max_delay,
                base_delay * (2 ** (attempt - 1))
                + random.uniform(0, 1)
            )

            logger.warning(
                "AI request failed. Status: %s. "
                "Retry %s/%s in %.2f seconds.",
                get_status_code(error),
                attempt,
                max_attempts - 1,
                delay
            )

            sleep_fn(delay)
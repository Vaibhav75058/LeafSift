import unittest

from unittest.mock import Mock

from utils.retry_handler import (
    execute_with_retry,
    is_retryable
)

from utils.error_handler import (
    get_status_code,
    get_error_message,
    ConfigurationError,
    RateLimitError
)

from utils.security import (
    validate_filename,
    validate_question,
    RequestLimiter
)

from core.gemini_client import get_client

from core.export_manager import (
    get_supported_features,
    get_supported_formats
)


class FakeAPIError(Exception):

    def __init__(self, code, message="API Error"):

        super().__init__(message)

        self.code = code


class RetryTests(unittest.TestCase):

    def test_success_without_retry(self):

        operation = Mock(return_value="Success")

        result = execute_with_retry(
            operation,
            sleep_fn=Mock()
        )

        self.assertEqual(result, "Success")

        self.assertEqual(operation.call_count, 1)


    def test_retry_503(self):

        operation = Mock(

            side_effect=[
                FakeAPIError(503),
                "Success"
            ]
        )

        result = execute_with_retry(
            operation,
            sleep_fn=Mock()
        )

        self.assertEqual(result, "Success")

        self.assertEqual(operation.call_count, 2)


    def test_retry_429(self):

        operation = Mock(

            side_effect=[
                FakeAPIError(429),
                "Success"
            ]
        )

        result = execute_with_retry(
            operation,
            sleep_fn=Mock()
        )

        self.assertEqual(result, "Success")


    def test_maximum_attempts(self):

        operation = Mock(
            side_effect=FakeAPIError(503)
        )

        with self.assertRaises(FakeAPIError):

            execute_with_retry(

                operation,

                max_attempts=3,

                sleep_fn=Mock()
            )

        self.assertEqual(
            operation.call_count,
            3
        )


    def test_no_retry_401(self):

        operation = Mock(
            side_effect=FakeAPIError(401)
        )

        with self.assertRaises(FakeAPIError):

            execute_with_retry(
                operation,
                sleep_fn=Mock()
            )

        self.assertEqual(
            operation.call_count,
            1
        )


    def test_no_retry_400(self):

        self.assertFalse(
            is_retryable(FakeAPIError(400))
        )


    def test_no_retry_daily_quota(self):

        self.assertFalse(

            is_retryable(
                FakeAPIError(
                    429,
                    "Daily quota exceeded"
                )
            )
        )


    def test_retry_server_error(self):

        self.assertTrue(
            is_retryable(FakeAPIError(500))
        )


class ErrorHandlerTests(unittest.TestCase):

    def test_status_code(self):

        self.assertEqual(

            get_status_code(
                FakeAPIError(503)
            ),

            503
        )


    def test_missing_api_key(self):

        message = get_error_message(
            ConfigurationError()
        )

        self.assertIn(
            "not configured",
            message
        )


    def test_authentication_error(self):

        message = get_error_message(
            FakeAPIError(401)
        )

        self.assertIn(
            "authentication",
            message
        )


    def test_quota_error(self):

        message = get_error_message(
            FakeAPIError(429)
        )

        self.assertIn(
            "quota",
            message
        )


    def test_sensitive_error_hidden(self):

        message = get_error_message(

            Exception(
                "SECRET_API_KEY_12345"
            )
        )

        self.assertNotIn(
            "SECRET_API_KEY_12345",
            message
        )


class SecurityTests(unittest.TestCase):

    def test_valid_filename(self):

        self.assertEqual(

            validate_filename("invoice.pdf"),

            "invoice.pdf"
        )


    def test_path_traversal(self):

        with self.assertRaises(ValueError):

            validate_filename("../secret.pdf")


    def test_windows_path(self):

        with self.assertRaises(ValueError):

            validate_filename("folder\\secret.pdf")


    def test_empty_filename(self):

        with self.assertRaises(ValueError):

            validate_filename("")


    def test_long_filename(self):

        with self.assertRaises(ValueError):

            validate_filename(
                "a" * 200 + ".pdf"
            )


    def test_valid_question(self):

        self.assertEqual(

            validate_question(
                "  What is the salary?  "
            ),

            "What is the salary?"
        )


    def test_empty_question(self):

        with self.assertRaises(ValueError):

            validate_question(" ")


    def test_long_question(self):

        with self.assertRaises(ValueError):

            validate_question("a" * 4001)


    def test_request_limit(self):

        limiter = RequestLimiter(
            max_requests=2
        )

        limiter.check()

        limiter.check()

        with self.assertRaises(RateLimitError):

            limiter.check()


    def test_remaining_requests(self):

        limiter = RequestLimiter(
            max_requests=6
        )

        limiter.check()

        self.assertEqual(
            limiter.remaining(),
            5
        )


    def test_rate_limit_expiry(self):

        current_time = [0]

        limiter = RequestLimiter(

            max_requests=1,

            window_seconds=60,

            clock=lambda: current_time[0]
        )

        limiter.check()

        with self.assertRaises(RateLimitError):

            limiter.check()

        current_time[0] = 61

        self.assertTrue(
            limiter.check()
        )


    def test_independent_limiters(self):

        first = RequestLimiter(max_requests=1)

        second = RequestLimiter(max_requests=1)

        first.check()

        self.assertEqual(
            second.remaining(),
            1
        )


class IntegrationTests(unittest.TestCase):

    def test_client_interface(self):

        client = get_client()

        self.assertTrue(

            callable(
                client.models.generate_content
            )
        )


    def test_export_feature_count(self):

        features = get_supported_features()

        self.assertEqual(
            len(features),
            10
        )


    def test_export_format_count(self):

        features = get_supported_features()

        total = sum(

            len(
                get_supported_formats(feature)
            )

            for feature in features
        )

        self.assertEqual(total, 29)


    def test_conversation_export(self):

        self.assertEqual(

            set(
                get_supported_formats(
                    "conversation"
                )
            ),

            {"txt", "csv", "xlsx", "json"}
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
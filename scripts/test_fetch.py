import io
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch


class HttpGetTests(unittest.TestCase):
    @patch("fetch.time.sleep")
    @patch("fetch.urllib.request.urlopen")
    def test_retries_service_unavailable(self, urlopen, sleep):
        response = io.BytesIO(b"feed")
        response.status = 200
        urlopen.side_effect = [
            urllib.error.HTTPError("https://example.com", 503, "Unavailable", {}, None),
            response,
        ]

        self.assertEqual(fetch.http_get("https://example.com"), (200, b"feed"))
        self.assertEqual(urlopen.call_count, 2)
        sleep.assert_called_once_with(1)

    @patch("fetch.time.sleep")
    @patch("fetch.urllib.request.urlopen")
    def test_does_not_retry_permanent_http_error(self, urlopen, sleep):
        error = urllib.error.HTTPError("https://example.com", 404, "Not Found", {}, None)
        urlopen.side_effect = error

        with self.assertRaises(urllib.error.HTTPError) as raised:
            fetch.http_get("https://example.com")

        self.assertIs(raised.exception, error)
        urlopen.assert_called_once()
        sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()

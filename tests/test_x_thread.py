import contextlib
import io
import os
import pathlib
import sys
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
BIN = ROOT / "workspace" / "custom-connectors" / "custom.x_thread" / "bin"
sys.path.insert(0, str(BIN))

import x_thread  # noqa: E402
import directnet  # noqa: E402


class StatusTargetTests(unittest.TestCase):
    def test_x_and_twitter_hosts(self):
        self.assertEqual(
            x_thread.status_target("https://x.com/example/status/123456789"),
            ("example", "123456789"),
        )
        self.assertEqual(
            x_thread.status_target("https://mobile.twitter.com/example/statuses/123456789"),
            ("example", "123456789"),
        )

    def test_supported_mirror_and_oembed(self):
        self.assertEqual(
            x_thread.status_target("https://fxtwitter.com/example/status/123456789"),
            ("example", "123456789"),
        )
        self.assertEqual(
            x_thread.status_target(
                "https://publish.twitter.com/oembed?url=https%3A%2F%2Fx.com%2Fexample%2Fstatus%2F123456789"
            ),
            ("example", "123456789"),
        )

    def test_bare_numeric_id(self):
        self.assertEqual(x_thread.status_target("123456789"), (None, "123456789"))

    def test_rejects_embedded_or_lookalike_url(self):
        self.assertIsNone(
            x_thread.status_target(
                "https://evil.example/path?next=https://x.com/example/status/123456789"
            )
        )
        self.assertIsNone(
            x_thread.status_target("https://x.com.evil.example/example/status/123456789")
        )
        self.assertIsNone(
            x_thread.status_target("https://x.com@evil.example/example/status/123456789")
        )

    def test_rejects_path_and_author_injection(self):
        self.assertIsNone(
            x_thread.status_target("https://x.com/example%2F..%2Fevil/status/123456789")
        )
        self.assertIsNone(
            x_thread.status_target("https://x.com/example?x=/status/123456789")
        )


class RemoteInputValidationTests(unittest.TestCase):
    def test_syndication_rejects_non_numeric_id_before_network(self):
        self.assertEqual(
            x_thread.Syndication().fetch("123456789&token=attacker"),
            {"__status": "invalid_id"},
        )

    def test_valid_numeric_id_reaches_fixed_syndication_endpoint(self):
        class StubClient:
            path = None

            def get(self, path, headers):
                self.path = path
                return 200, {}, b'{"id_str":"123456789"}'

        original = x_thread.SYND_CLIENT
        stub = StubClient()
        x_thread.SYND_CLIENT = stub
        try:
            result = x_thread.Syndication().fetch("123456789")
        finally:
            x_thread.SYND_CLIENT = original
        self.assertEqual(result["id_str"], "123456789")
        self.assertEqual(stub.path, "/tweet-result?id=123456789&lang=en&token=0")

    def test_page_fetch_rejects_invalid_author_or_id_before_network(self):
        self.assertEqual(x_thread.fetch_page("123456789", "../evil"), "")
        self.assertEqual(x_thread.fetch_page("../evil", "valid_user"), "")

    def test_valid_page_author_and_id_reach_x_host(self):
        class StubClient:
            path = None

            def get(self, path, headers):
                self.path = path
                return 200, {"content-type": "text/html"}, b"<html>ok</html>"

        original = x_thread.PAGE_CLIENT
        stub = StubClient()
        x_thread.PAGE_CLIENT = stub
        try:
            result = x_thread.fetch_page("123456789", "valid_user")
        finally:
            x_thread.PAGE_CLIENT = original
        self.assertEqual(result, "<html>ok</html>")
        self.assertEqual(stub.path, "/valid_user/status/123456789")

    def test_photos_only_and_host_allowlist(self):
        payload = {
            "mediaDetails": [
                {"type": "photo", "media_url_https": "https://pbs.twimg.com/media/a.jpg"},
                {"type": "photo", "media_url_https": "https://evil.example/a.jpg"},
                {"type": "photo", "media_url_https": "http://pbs.twimg.com/media/b.jpg"},
                {"type": "photo", "media_url_https": "https://pbs.twimg.com.evil.example/a.jpg"},
                {"type": "photo", "media_url_https": "https://user@pbs.twimg.com/a.jpg"},
                {"type": "video", "media_url_https": "https://pbs.twimg.com/media/c.mp4"},
            ]
        }
        result = x_thread.photos_of(payload)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["url"], "https://pbs.twimg.com/media/a.jpg")
        self.assertTrue(x_thread.is_allowed_media_url("https://pbs.twimg.com/media/a.jpg"))
        self.assertFalse(x_thread.is_allowed_media_url("https://evil.example/a.jpg"))
        self.assertFalse(x_thread.is_allowed_media_url("http://pbs.twimg.com/media/a.jpg"))
        self.assertFalse(x_thread.is_allowed_media_url("https://pbs.twimg.com.evil.example/a.jpg"))
        self.assertFalse(x_thread.is_allowed_media_url("https://user@pbs.twimg.com/a.jpg"))


class FetchBudgetTests(unittest.TestCase):
    def test_syndication_fetch_budget_is_enforced(self):
        thread = x_thread.Thread("123456789")
        with mock.patch.object(x_thread.SYND, "fetch", return_value=None) as fetch:
            for _ in range(x_thread.MAX_SYNDICATION_FETCHES + 5):
                x_thread.fetch_syndication(thread, "123456789")
        self.assertEqual(fetch.call_count, x_thread.MAX_SYNDICATION_FETCHES)
        self.assertEqual(thread.fetch_count, x_thread.MAX_SYNDICATION_FETCHES)
        self.assertTrue(thread.fetch_limit_reached)


class DnsParserTests(unittest.TestCase):
    def test_dns_query_rejects_invalid_hostname(self):
        with self.assertRaises(directnet.DirectError):
            directnet._dns_packet("not a hostname", 1)

    def test_dns_compression_loop_is_rejected(self):
        packet = b"\x00" * 12 + b"\xc0\x0c"
        with self.assertRaises(directnet.DirectError):
            directnet._read_name(packet, 12)

    def test_dns_truncated_pointer_is_rejected(self):
        packet = b"\x00" * 12 + b"\xc0"
        with self.assertRaises(directnet.DirectError):
            directnet._read_name(packet, 12)

    def test_dns_truncated_label_is_rejected(self):
        packet = b"\x00" * 12 + b"\x03ab"
        with self.assertRaises(directnet.DirectError):
            directnet._read_name(packet, 12)




class ResponseSizeLimitTests(unittest.TestCase):
    class FakeResponse:
        def __init__(self, body, content_length=None):
            self.body = body
            self.headers = {}
            self.status = 200
            self.will_close = False
            self.read_called = False
            self.content_length = content_length

        def getheader(self, name):
            return self.content_length if name.lower() == "content-length" else None

        def read(self, size=-1):
            self.read_called = True
            return self.body if size < 0 else self.body[:size]

    class FakeConnection:
        def __init__(self, response):
            self.response = response
            self.closed = False

        def request(self, method, path, headers=None):
            self.request_args = (method, path, headers)

        def getresponse(self):
            return self.response

        def close(self):
            self.closed = True

    def test_rejects_oversized_declared_content_before_read(self):
        response = self.FakeResponse(b"x" * 20, content_length="20")
        connection = self.FakeConnection(response)
        client = x_thread.KeepAliveHTTPS("example.test", 1)
        client.conn = connection
        with self.assertRaises(x_thread.ResponseTooLarge):
            client._get_once("/", {}, 8)
        self.assertFalse(response.read_called)
        self.assertTrue(connection.closed)

    def test_rejects_oversized_body_without_content_length(self):
        response = self.FakeResponse(b"x" * 20)
        connection = self.FakeConnection(response)
        client = x_thread.KeepAliveHTTPS("example.test", 1)
        client.conn = connection
        with self.assertRaises(x_thread.ResponseTooLarge):
            client._get_once("/", {}, 8)
        self.assertTrue(connection.closed)

    def test_accepts_body_at_exact_limit(self):
        response = self.FakeResponse(b"12345678", content_length="8")
        connection = self.FakeConnection(response)
        client = x_thread.KeepAliveHTTPS("example.test", 1)
        client.conn = connection
        status, _headers, body = client._get_once("/", {}, 8)
        self.assertEqual(status, 200)
        self.assertEqual(body, b"12345678")


class MediaPayloadTests(unittest.TestCase):
    def test_accepts_supported_image_signatures(self):
        self.assertTrue(x_thread.supported_photo_bytes(b"\xff\xd8\xff" + b"jpeg"))
        self.assertTrue(x_thread.supported_photo_bytes(b"\x89PNG\r\n\x1a\n" + b"png"))
        self.assertTrue(x_thread.supported_photo_bytes(b"RIFF" + b"1234" + b"WEBP" + b"data"))

    def test_rejects_html_and_unknown_payloads(self):
        self.assertFalse(x_thread.supported_photo_bytes(b"<html>not an image</html>"))
        self.assertFalse(x_thread.supported_photo_bytes(b""))



    def test_main_closes_connections_from_prior_invocation(self):
        old_conn = x_thread.SYND_CLIENT.conn

        class OldConnection:
            closed = False

            def close(self):
                self.closed = True

        fake = OldConnection()
        x_thread.SYND_CLIENT.conn = fake
        payload = {
            "id_str": "123456789",
            "user": {"screen_name": "test_user"},
            "created_at": "now",
            "text": "hello",
        }
        try:
            with mock.patch.object(x_thread.SYND, "fetch", return_value=payload):
                with mock.patch.dict(os.environ, {"X_THREAD_ALLOW_DIRECT_NETWORK": ""}):
                    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(x_thread.main(["123456789", "--mode", "post"]), 0)
            self.assertTrue(fake.closed)
            self.assertIsNone(x_thread.SYND_CLIENT.conn)
        finally:
            x_thread.SYND_CLIENT.conn = old_conn

class CliPermissionTests(unittest.TestCase):
    def test_direct_network_requires_environment_opt_in(self):
        old_direct = x_thread.DIRECT_NETWORK
        try:
            with mock.patch.dict(os.environ, {"X_THREAD_ALLOW_DIRECT_NETWORK": ""}):
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr):
                    result = x_thread.main(["123456789", "--mode", "post", "--direct-network"])
            self.assertEqual(result, 4)
            self.assertFalse(x_thread.DIRECT_NETWORK)
            self.assertIn("bypasses the configured HTTPS proxy", stderr.getvalue())
        finally:
            x_thread.DIRECT_NETWORK = old_direct

    def test_direct_permission_does_not_persist_between_main_calls(self):
        old_direct = x_thread.DIRECT_NETWORK
        old_media = x_thread.MEDIA_ENABLED
        payload = {
            "id_str": "123456789",
            "user": {"screen_name": "test_user"},
            "created_at": "now",
            "text": "hello",
        }
        try:
            with mock.patch.object(x_thread.SYND, "fetch", return_value=payload):
                with mock.patch.dict(os.environ, {"X_THREAD_ALLOW_DIRECT_NETWORK": "1"}):
                    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(x_thread.main(["123456789", "--mode", "post", "--direct-network"]), 0)
                    self.assertTrue(x_thread.DIRECT_NETWORK)
                with mock.patch.dict(os.environ, {"X_THREAD_ALLOW_DIRECT_NETWORK": ""}):
                    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(x_thread.main(["123456789", "--mode", "post"]), 0)
                    self.assertFalse(x_thread.DIRECT_NETWORK)
                    self.assertFalse(x_thread.MEDIA_ENABLED)
        finally:
            x_thread.DIRECT_NETWORK = old_direct
            x_thread.MEDIA_ENABLED = old_media
if __name__ == "__main__":
    unittest.main()

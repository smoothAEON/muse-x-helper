import pathlib
import sys
import unittest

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

    def test_photos_only(self):
        payload = {
            "mediaDetails": [
                {"type": "photo", "media_url_https": "https://pbs.twimg.com/media/a.jpg"},
                {"type": "video", "media_url_https": "https://pbs.twimg.com/media/b.mp4"},
            ]
        }
        result = x_thread.photos_of(payload)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["url"], "https://pbs.twimg.com/media/a.jpg")


class DnsParserTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()

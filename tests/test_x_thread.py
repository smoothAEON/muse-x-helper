"""Offline regression tests for X URL parsing and media URL safety."""
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "workspace/custom-connectors/custom.x_thread/bin/x_thread.py"
SPEC = importlib.util.spec_from_file_location("x_thread", SCRIPT)
x_thread = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(x_thread)


class StatusTargetTests(unittest.TestCase):
    def test_x_url(self):
        self.assertEqual(
            x_thread.status_target("https://x.com/example/status/123456789"),
            ("example", "123456789"),
        )

    def test_mobile_twitter_statuses_url(self):
        self.assertEqual(
            x_thread.status_target("https://mobile.twitter.com/example/statuses/123456789"),
            ("example", "123456789"),
        )

    def test_fxtwitter_url(self):
        self.assertEqual(
            x_thread.status_target("https://fxtwitter.com/example/status/123456789"),
            ("example", "123456789"),
        )

    def test_vxtwitter_url(self):
        self.assertEqual(
            x_thread.status_target("https://vxtwitter.com/example/status/123456789"),
            ("example", "123456789"),
        )

    def test_oembed_wrapped_url(self):
        self.assertEqual(
            x_thread.status_target(
                "https://publish.twitter.com/oembed?url=https%3A%2F%2Fx.com%2Fexample%2Fstatus%2F123456789"
            ),
            ("example", "123456789"),
        )

    def test_bare_post_id(self):
        self.assertEqual(x_thread.status_target("123456789"), (None, "123456789"))


    def test_reject_embedded_x_url_on_unrelated_host(self):
        self.assertIsNone(
            x_thread.status_target(
                "https://evil.example/https://x.com/example/status/123456789"
            )
        )

    def test_reject_non_web_scheme(self):
        self.assertIsNone(
            x_thread.status_target("ftp://x.com/example/status/123456789")
        )

    def test_reject_non_default_port(self):
        self.assertIsNone(
            x_thread.status_target("https://x.com:8443/example/status/123456789")
        )

    def test_reject_userinfo(self):
        self.assertIsNone(
            x_thread.status_target(
                "https://attacker@x.com/example/status/123456789"
            )
        )

    def test_invalid_input(self):
        self.assertIsNone(x_thread.status_target("https://example.com/not-a-post"))


class MediaPathTests(unittest.TestCase):
    def test_trusted_https_media(self):
        result = x_thread._media_path(
            "123456789", 1, "https://pbs.twimg.com/media/example.jpg?format=jpg"
        )
        self.assertTrue(result.endswith("123456789/1-small.jpg"))

    def test_reject_http(self):
        with self.assertRaises(ValueError):
            x_thread._media_path("123456789", 1, "http://pbs.twimg.com/media/a.jpg")

    def test_reject_untrusted_host(self):
        with self.assertRaises(ValueError):
            x_thread._media_path("123456789", 1, "https://evil.example/a.jpg")

    def test_reject_host_suffix_trick(self):
        with self.assertRaises(ValueError):
            x_thread._media_path("123456789", 1, "https://pbs.twimg.com.evil.example/a.jpg")

    def test_reject_credentials(self):
        with self.assertRaises(ValueError):
            x_thread._media_path(
                "123456789", 1, "https://user:pass@pbs.twimg.com/a.jpg"
            )

    def test_reject_unexpected_port(self):
        with self.assertRaises(ValueError):
            x_thread._media_path("123456789", 1, "https://pbs.twimg.com:8443/a.jpg")

    def test_reject_invalid_post_id(self):
        with self.assertRaises(ValueError):
            x_thread._media_path("../escape", 1, "https://pbs.twimg.com/a.jpg")


if __name__ == "__main__":
    unittest.main()

import pathlib
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
BIN = ROOT / "workspace" / "custom-connectors" / "custom.instagram_media" / "bin"
sys.path.insert(0, str(BIN))

import instagram_media  # noqa: E402


class InstagramUrlPolicyTests(unittest.TestCase):
    def test_allows_only_https_instagram_and_media_hosts(self):
        allowed = [
            "https://www.instagram.com/p/abc/embed/captioned/",
            "https://instagram.com/p/abc/",
            "https://scontent.cdninstagram.com/image.jpg",
            "https://scontent-iad3-1.xx.fbcdn.net/image.jpg",
        ]
        rejected = [
            "http://www.instagram.com/p/abc/",
            "https://instagram.com.evil.example/p/abc/",
            "https://evil.example/image.jpg",
            "https://user@www.instagram.com/p/abc/",
            "https://www.instagram.com:8443/p/abc/",
            "file:///etc/passwd",
            None,
        ]
        for url in allowed:
            with self.subTest(url=url):
                self.assertTrue(instagram_media.allowed_fetch_url(url))
        for url in rejected:
            with self.subTest(url=url):
                self.assertFalse(instagram_media.allowed_fetch_url(url))

    def test_rejects_redirect_to_untrusted_host_without_following_it(self):
        class Redirect:
            status_code = 302
            headers = {"Location": "https://attacker.example/collect"}
            closed = False

            def close(self):
                self.closed = True

        class Session:
            def __init__(self):
                self.calls = []
                self.response = Redirect()

            def get(self, url, **kwargs):
                self.calls.append((url, kwargs))
                return self.response

        session = Session()
        with self.assertRaises(ValueError):
            instagram_media.get(
                session, "https://www.instagram.com/p/abc/embed/captioned/"
            )
        self.assertEqual(len(session.calls), 1)
        self.assertFalse(session.calls[0][1]["allow_redirects"])
        self.assertTrue(session.response.closed)

    def test_rejects_path_like_shortcode_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch.object(instagram_media, "MEDIA_ROOT", directory):
                with self.assertRaises(ValueError):
                    instagram_media.fetch_post(
                        mock.Mock(), "../outside", want_children=True
                    )
                self.assertEqual(list(pathlib.Path(directory).iterdir()), [])

    def test_rejects_symlinked_shortcode_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory) / "media"
            outside = pathlib.Path(directory) / "outside"
            root.mkdir()
            outside.mkdir()
            (root / "valid_code").symlink_to(outside, target_is_directory=True)
            with mock.patch.object(instagram_media, "MEDIA_ROOT", str(root)):
                with self.assertRaises(ValueError):
                    instagram_media.fetch_post(
                        mock.Mock(), "valid_code", want_children=True
                    )

    def test_rejects_oversized_image_dimensions(self):
        class OversizedImage:
            width = 10_000
            height = 10_000

        with mock.patch.object(instagram_media.Image, "open", return_value=OversizedImage()):
            with self.assertRaises(ValueError):
                instagram_media.save_small(b"not-used", "unused.jpg")


if __name__ == "__main__":
    unittest.main()

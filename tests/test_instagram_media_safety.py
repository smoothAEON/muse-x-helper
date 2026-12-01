import importlib.util
import os
import pathlib
import sys
import tempfile
import types
import unittest
from unittest import mock


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = (
    ROOT / "workspace" / "custom-connectors" / "custom.instagram_media"
    / "bin" / "instagram_media.py"
)


def load_module_with_dependency_stubs():
    """Import the optional helper without installing or invoking its dependencies."""
    requests_stub = types.ModuleType("requests")

    class RequestException(Exception):
        pass

    requests_stub.RequestException = RequestException
    requests_stub.Session = object

    pil_stub = types.ModuleType("PIL")
    pil_stub.Image = object()

    with mock.patch.dict(sys.modules, {"requests": requests_stub, "PIL": pil_stub}):
        spec = importlib.util.spec_from_file_location("instagram_media_under_test", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
    return module


instagram_media = load_module_with_dependency_stubs()


class FakeResponse:
    def __init__(self, status_code=200, headers=None, chunks=None, encoding="utf-8"):
        self.status_code = status_code
        self.headers = headers or {}
        self.chunks = chunks or []
        self.encoding = encoding
        self.closed = False

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def iter_content(self, chunk_size=65536):
        yield from self.chunks

    def close(self):
        self.closed = True


class InstagramUrlAndPathTests(unittest.TestCase):
    def test_permalink_parser_requires_instagram_host_and_safe_shortcode(self):
        self.assertEqual(
            instagram_media.shortcode_from_permalink(
                "https://www.instagram.com/p/AbC_123-xYz/"
            ),
            "AbC_123-xYz",
        )
        self.assertIsNone(
            instagram_media.shortcode_from_permalink("https://evil.example/p/AbC123/")
        )
        self.assertIsNone(
            instagram_media.shortcode_from_permalink("https://www.instagram.com/p/../")
        )
        self.assertIsNone(
            instagram_media.shortcode_from_permalink("https://www.instagram.com.evil.example/p/AbC123/")
        )

    def test_fetch_url_allowlist_rejects_lookalikes_credentials_and_http(self):
        self.assertTrue(
            instagram_media.approved_fetch_url(
                "https://scontent.cdninstagram.com/media/example.jpg"
            )
        )
        self.assertTrue(
            instagram_media.approved_fetch_url(
                "https://scontent-lax3-1.xx.fbcdn.net/media/example.jpg"
            )
        )
        self.assertFalse(
            instagram_media.approved_fetch_url(
                "https://cdninstagram.com.evil.example/media/example.jpg"
            )
        )
        self.assertFalse(
            instagram_media.approved_fetch_url("http://www.instagram.com/p/abc/")
        )
        self.assertFalse(
            instagram_media.approved_fetch_url("https://user:pass@www.instagram.com/p/abc/")
        )
        self.assertFalse(
            instagram_media.approved_fetch_url("https://127.0.0.1/latest/meta-data/")
        )

    def test_invalid_shortcode_is_rejected_before_directory_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(instagram_media, "MEDIA_ROOT", tmp):
                with self.assertRaises(ValueError):
                    instagram_media.fetch_post(
                        object(), "../outside", want_children=False
                    )
            self.assertEqual(os.listdir(tmp), [])

    def test_untrusted_redirect_is_not_followed(self):
        class Session:
            def __init__(self):
                self.calls = []
                self.response = FakeResponse(
                    status_code=302, headers={"Location": "http://127.0.0.1/private"}
                )

            def get(self, url, **kwargs):
                self.calls.append((url, kwargs))
                return self.response

        session = Session()
        with self.assertRaises(ValueError):
            instagram_media.get(
                session, "https://www.instagram.com/p/AbC123/embed/captioned/"
            )
        self.assertEqual(len(session.calls), 1)
        self.assertFalse(session.calls[0][1]["allow_redirects"])
        self.assertTrue(session.response.closed)

    def test_unapproved_redirect_host_is_rejected(self):
        class Session:
            def get(self, url, **kwargs):
                return FakeResponse(
                    status_code=302,
                    headers={"Location": "https://cdninstagram.com.attacker.example/x.jpg"},
                )

        with self.assertRaises(ValueError):
            instagram_media.get(
                Session(), "https://www.instagram.com/p/AbC123/embed/captioned/"
            )

    def test_page_body_limit_is_enforced_while_streaming(self):
        response = FakeResponse(chunks=[b"x" * (instagram_media.MAX_PAGE_BYTES + 1)])

        class Session:
            def get(self, url, **kwargs):
                return response

        with self.assertRaises(ValueError):
            instagram_media.get(
                Session(), "https://www.instagram.com/p/AbC123/embed/captioned/"
            )
        self.assertTrue(response.closed)


if __name__ == "__main__":
    unittest.main()

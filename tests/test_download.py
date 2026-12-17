"""Unit tests for the resumable model downloader (no network access)."""
from __future__ import annotations

import hashlib
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import download_models  # noqa: E402

PAYLOAD = (b"VideoLeaf synthetic download payload. " * 5000) + b"END"
SHA = hashlib.sha256(PAYLOAD).hexdigest()


class Handler(BaseHTTPRequestHandler):
    server_version = "VideoLeafTest/1.0"
    mode = "ok"  # ok | ignore-range | drop-once | fail-once | wrong-sha
    requests: list[str | None] = []
    drops = 0

    def log_message(self, *args):  # noqa: D401 - silence test server
        pass

    def do_GET(self):  # noqa: N802 - http.server naming
        cls = type(self)
        cls.requests.append(self.headers.get("Range"))
        if cls.mode == "fail-once" and len(cls.requests) == 1:
            self.send_response(500)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        data = PAYLOAD
        if cls.mode == "wrong-sha":
            data = b"X" * len(PAYLOAD)
        rng = self.headers.get("Range")
        start = 0
        if rng and cls.mode != "ignore-range":
            start = int(rng.split("=")[1].split("-")[0])
            body = data[start:]
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{len(data) - 1}/{len(data)}")
        else:
            body = data
            self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if cls.mode == "drop-once" and cls.drops == 0:
            cls.drops += 1
            self.wfile.write(body[: len(body) // 2])
            self.wfile.flush()
            self.connection.close()
            return
        self.wfile.write(body)


class DownloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/model.bin"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        Handler.requests = []
        Handler.drops = 0
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dest = Path(self.tmp.name) / "model.bin"
        self.part = self.dest.with_name(self.dest.name + ".part")

    def run_download(self, mode="ok", attempts=3):
        Handler.mode = mode
        with mock.patch.object(download_models.time, "sleep"):
            download_models._download(self.url, self.dest, SHA, len(PAYLOAD), attempts=attempts)

    def test_fresh_download_and_checksum(self):
        self.run_download()
        self.assertEqual(self.dest.read_bytes(), PAYLOAD)
        self.assertFalse(self.part.exists())
        self.assertEqual(Handler.requests, [None])

    def test_resume_from_partial_file(self):
        self.part.write_bytes(PAYLOAD[:1000])
        self.run_download()
        self.assertEqual(self.dest.read_bytes(), PAYLOAD)
        self.assertEqual(Handler.requests, [f"bytes=1000-"])

    def test_server_ignoring_range_restarts_cleanly(self):
        self.part.write_bytes(PAYLOAD[:1000])
        self.run_download(mode="ignore-range")
        self.assertEqual(self.dest.read_bytes(), PAYLOAD)
        self.assertFalse(self.part.exists())

    def test_transient_failure_then_resume(self):
        self.run_download(mode="drop-once", attempts=3)
        self.assertEqual(self.dest.read_bytes(), PAYLOAD)
        self.assertEqual(len(Handler.requests), 2)
        self.assertIsNotNone(Handler.requests[1])

    def test_http_error_is_retried(self):
        self.run_download(mode="fail-once", attempts=2)
        self.assertEqual(self.dest.read_bytes(), PAYLOAD)
        self.assertEqual(len(Handler.requests), 2)

    def test_checksum_mismatch_rejected(self):
        with self.assertRaises(SystemExit) as ctx:
            self.run_download(mode="wrong-sha", attempts=1)
        self.assertIn("SHA-256 mismatch", str(ctx.exception))
        self.assertFalse(self.dest.exists())
        self.assertFalse(self.part.exists())

    def test_persistent_failure_keeps_partial_for_resume(self):
        # Every request fails: simulate a dead host.
        with mock.patch.object(download_models.urllib.request, "urlopen", side_effect=OSError("offline")):
            with mock.patch.object(download_models.time, "sleep"):
                with self.assertRaises(SystemExit) as ctx:
                    download_models._download(self.url, self.dest, SHA, len(PAYLOAD), attempts=2)
        self.assertIn("Download failed after 2 attempts", str(ctx.exception))
        self.assertIn("offline", str(ctx.exception))
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main()

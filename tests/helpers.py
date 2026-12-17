"""Shared helpers for VideoLeaf tests: isolated app server and fake AI API.

Nothing here reads or writes the real user data directory: every test passes an
explicit temporary LEAF_DATA, and the app server is always started with
--silent so it never opens a browser window or the original library.
"""
from __future__ import annotations

import http.client
import json
import os
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXT_ORIGIN = "chrome-extension://lgggnmoaofcgfjfgbbnbfpdpfogalcjk"

ANALYSIS_REPLY = """## 主题
示例主题与关键概念
## 学习目标
能用自己的话说明示例概念并完成一个练习
## 核心讲解
这是模拟模型返回的讲解内容，用来验证笔记生成流程。示例要点包括定义、步骤与适用条件。
## 复习问题
示例概念的核心区别是什么？
## 参考答案
示例概念强调顺序与边界，回答时需要写清前提。
## 示例
这是一个虚构的示例，仅用于自动化测试。
## 易错点
不要忽略适用条件。
"""


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def make_pdf(text: str) -> bytes:
    """Build a tiny single-page text PDF without external tools."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 18 Tf 72 720 Td ({escaped}) Tj ET".encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % index + obj + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n" % (len(objects) + 1) + b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        out += b"%010d 00000 n \n" % offset
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    return bytes(out)


def make_docx(path: Path, paragraphs: list[str], table_rows: list[list[str]] | None = None) -> None:
    from docx import Document

    document = Document()
    for paragraph in paragraphs:
        document.add_paragraph(paragraph)
    if table_rows:
        table = document.add_table(rows=len(table_rows), cols=len(table_rows[0]))
        for r, row in enumerate(table_rows):
            for c, value in enumerate(row):
                table.cell(r, c).text = value
    document.save(str(path))


def make_pptx(path: Path, slides: list[list[str]]) -> None:
    from pptx import Presentation
    from pptx.util import Inches

    presentation = Presentation()
    layout = presentation.slide_layouts[5]  # title only
    for lines in slides:
        slide = presentation.slides.add_slide(layout)
        slide.shapes.title.text = lines[0]
        box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(6), Inches(2))
        box.text_frame.text = "\n".join(lines[1:])
    presentation.save(str(path))


def default_reply(payload: dict) -> str:
    messages = payload.get("messages") or []
    prompt = messages[-1].get("content", "") if messages else ""
    if "判断陈述" in prompt:
        return "证据不足。模拟核查结果 [1]。"
    if "根据以下材料回答" in prompt or "基于以下材料回答" in prompt:
        return "模拟回答：根据材料，示例结论成立 [1]。"
    if "总结全片" in prompt:
        return "## 全片概览\n模拟总览：本课程介绍了示例主题。"
    return ANALYSIS_REPLY


class FakeOpenAI:
    """Minimal OpenAI-compatible /v1/chat/completions server for tests."""

    def __init__(self, reply=None):
        self.reply = reply or default_reply
        self.requests: list[dict] = []
        self.lock = threading.Lock()
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                length = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(length) if length else b"{}"
                try:
                    payload = json.loads(raw.decode("utf-8"))
                except Exception:
                    payload = {}
                with outer.lock:
                    outer.requests.append(
                        {
                            "path": self.path,
                            "headers": {k.lower(): v for k, v in self.headers.items()},
                            "payload": payload,
                        }
                    )
                content = outer.reply(payload)
                body = json.dumps(
                    {
                        "id": "chatcmpl-test",
                        "object": "chat.completion",
                        "model": payload.get("model", "test"),
                        "choices": [
                            {
                                "index": 0,
                                "message": {"role": "assistant", "content": content},
                                "finish_reason": "stop",
                            }
                        ],
                    },
                    ensure_ascii=False,
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def start(self) -> "FakeOpenAI":
        self.thread.start()
        return self

    def stop(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()

    def user_prompts(self) -> list[str]:
        with self.lock:
            return [
                message.get("content", "")
                for request in self.requests
                for message in request["payload"].get("messages", [])
                if message.get("role") == "user"
            ]


class AppServer:
    """Run app.py in a subprocess on a free port with a throw-away LEAF_DATA."""

    def __init__(self, data_dir: Path, root: Path | None = None):
        self.data_dir = Path(data_dir)
        self.root = Path(root or ROOT)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.port = free_port()
        self.base = f"http://127.0.0.1:{self.port}"
        self.proc: subprocess.Popen | None = None
        self.log_path = self.data_dir.parent / f"videoleaf-test-{self.port}.log"
        self._log = None

    # -- transport -----------------------------------------------------------
    def raw(self, method: str, path: str, body: bytes | None = None, headers: dict | None = None, timeout: float = 60.0):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            conn.request(method, path, body=body, headers=headers or {})
            response = conn.getresponse()
            data = response.read()
            return response.status, data, dict(response.getheaders())
        finally:
            conn.close()

    def api(self, path: str, data=None, origin: str | None = None, extra_headers: dict | None = None, timeout: float = 60.0):
        body = json.dumps(data if data is not None else {}, ensure_ascii=False).encode("utf-8")
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "X-Leaf": "1",
            "Origin": origin or self.base,
        }
        if extra_headers:
            headers.update(extra_headers)
        status, raw, _ = self.raw("POST", path, body, headers, timeout=timeout)
        parsed = json.loads(raw.decode("utf-8")) if raw else None
        return status, parsed

    def upload(self, filename: str, content: bytes, meta: dict | None = None, origin: str | None = None):
        import urllib.parse

        info = {"title": filename}
        if meta:
            info.update(meta)
        headers = {
            "Content-Type": "application/octet-stream",
            "X-Leaf": "1",
            "Origin": origin or self.base,
            "X-File": urllib.parse.quote(json.dumps(info, ensure_ascii=False)),
            "Content-Length": str(len(content)),
        }
        status, raw, _ = self.raw("POST", "/upload", content, headers, timeout=120.0)
        return status, json.loads(raw.decode("utf-8")) if raw else None

    def status(self, note_id: str) -> str:
        code, result = self.api("/status", {"id": note_id})
        if code != 200 or not isinstance(result, str):
            raise AssertionError(f"/status failed: {code} {result}")
        return result

    def wait(self, note_id: str, timeout: float = 90.0) -> str:
        deadline = time.time() + timeout
        last = ""
        while time.time() < deadline:
            last = self.status(note_id)
            if last.startswith(("完成", "失败")):
                return last
            time.sleep(0.15)
        raise AssertionError(f"note {note_id} did not finish within {timeout}s (last state: {last})")

    # -- lifecycle -----------------------------------------------------------
    def start(self, timeout: float = 45.0) -> "AppServer":
        env = os.environ.copy()
        env.update(
            LEAF_DATA=str(self.data_dir),
            LEAF_PORT=str(self.port),
            LEAF_SILENT="1",
            PYTHONIOENCODING="utf-8",
            NO_PROXY="127.0.0.1,localhost",
            no_proxy="127.0.0.1,localhost",
        )
        self._log = open(self.log_path, "wb")
        self.proc = subprocess.Popen(
            [sys.executable, "-X", "utf8", str(self.root / "app.py"), "--silent"],
            cwd=str(self.root),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=self._log,
            stderr=subprocess.STDOUT,
        )
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(f"app.py exited early ({self.proc.returncode}):\n{self.log_tail()}")
            try:
                status, _, _ = self.raw("GET", "/", timeout=2.0)
                if status == 200:
                    return self
            except OSError:
                pass
            time.sleep(0.15)
        raise RuntimeError(f"app.py did not become ready in {timeout}s:\n{self.log_tail()}")

    def log_tail(self, limit: int = 3000) -> str:
        try:
            return self.log_path.read_text("utf-8", "replace")[-limit:]
        except OSError:
            return ""

    def stop(self) -> None:
        if self.proc is not None and self.proc.poll() is None:
            try:
                self.api("/exit", {})
                self.proc.wait(timeout=8)
            except Exception:
                self.proc.terminate()
                try:
                    self.proc.wait(timeout=8)
                except Exception:
                    self.proc.kill()
        if self._log is not None:
            try:
                self._log.close()
            except Exception:
                pass
        self.proc = None

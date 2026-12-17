"""End-to-end HTTP tests for the local VideoLeaf server.

The real app.py runs in a subprocess on a free port with a temporary LEAF_DATA
directory. The LLM is a local fake OpenAI-compatible server, so no API key,
network access or model download is required.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import AppServer, EXT_ORIGIN, FakeOpenAI, make_docx, make_pdf, make_pptx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory(prefix="videoleaf-server-")
        cls.base = Path(cls._tmp.name)
        cls.fake = FakeOpenAI().start()
        cls.app = AppServer(cls.base / "data").start()
        code, result = cls.app.api(
            "/settings",
            {
                "mode": "api",
                "endpoint": cls.fake.base + "/v1",
                "model": "videoleaf-test-model",
                "key": "sk-test-not-a-real-key",
                "style": "深度学习",
                "language": "auto",
                "frames": True,
            },
        )
        if code != 200 or result is not True:
            cls.tearDownClass()
            raise RuntimeError(f"could not configure API mode: {code} {result}")

    @classmethod
    def tearDownClass(cls):
        cls.app.stop()
        cls.fake.stop()
        cls._tmp.cleanup()

    # -- helpers -------------------------------------------------------------
    def add_note(self, title: str, text: str, **extra) -> str:
        payload = {"title": title, "text": text}
        payload.update(extra)
        code, note_id = self.app.api("/add", payload)
        self.assertEqual(code, 200, note_id)
        self.assertIsInstance(note_id, str)
        state = self.app.wait(note_id)
        self.assertEqual(state, "完成")
        return note_id

    def upload_and_wait(self, filename: str, content: bytes, meta: dict | None = None, expect: str = "完成") -> str:
        code, note_id = self.app.upload(filename, content, meta)
        self.assertEqual(code, 200, note_id)
        self.assertIsInstance(note_id, str)
        state = self.app.wait(note_id)
        self.assertEqual(state, expect)
        return note_id

    def get_note(self, note_id: str) -> dict:
        code, note = self.app.api("/get", {"id": note_id})
        self.assertEqual(code, 200, note)
        return note

    def book(self, book_id: str) -> dict:
        code, snapshot = self.app.api("/list", {})
        self.assertEqual(code, 200, snapshot)
        return next((item for item in snapshot["items"] if item["id"] == book_id), None)

    # -- static UI and HTTP hardening ---------------------------------------
    def test_ui_assets_are_served(self):
        status, raw, headers = self.app.raw("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers.get("Content-Type", ""))
        html = raw.decode("utf-8")
        self.assertIn("拾页", html)
        self.assertIn("app.js", html)
        self.assertIn("Content-Security-Policy", headers)
        for path, mime in [
            ("/app.js", "text/javascript"),
            ("/books.js", "text/javascript"),
            ("/study.js", "text/javascript"),
            ("/lesson.js", "text/javascript"),
            ("/style.css", "text/css"),
        ]:
            status, body, headers = self.app.raw("GET", path)
            self.assertEqual(status, 200, path)
            self.assertIn(mime, headers.get("Content-Type", ""), path)
            self.assertGreater(len(body), 100, path)
        self.assertEqual(self.app.raw("GET", "/does-not-exist")[0], 404)
        self.assertEqual(self.app.raw("GET", "/../app.py")[0], 404)

    def test_wrong_host_is_rejected(self):
        status, _, _ = self.app.raw("GET", "/", headers={"Host": "evil.example"})
        self.assertEqual(status, 403)
        status, _, _ = self.app.raw("GET", "/app.js", headers={"Host": "127.0.0.1:1"})
        self.assertEqual(status, 403)

    def test_post_requires_local_headers(self):
        body = json.dumps({"title": "拒绝测试", "text": "不应写入"}).encode("utf-8")
        # missing X-Leaf
        status, _, _ = self.app.raw("POST", "/add", body, {"Origin": self.app.base, "Content-Type": "application/json"})
        self.assertEqual(status, 403)
        # missing Origin
        status, _, _ = self.app.raw("POST", "/add", body, {"X-Leaf": "1", "Content-Type": "application/json"})
        self.assertEqual(status, 403)
        # foreign Origin
        status, _, _ = self.app.raw(
            "POST", "/add", body, {"X-Leaf": "1", "Origin": "https://evil.example", "Content-Type": "application/json"}
        )
        self.assertEqual(status, 403)
        # extension origin may /add but not /save
        code, note_id = self.app.api("/add", {"title": "扩展来源测试", "text": "来自浏览器插件的虚构文本。"}, origin=EXT_ORIGIN)
        self.assertEqual(code, 200, note_id)
        self.assertEqual(self.app.wait(note_id), "完成")
        code, result = self.app.api("/save", {"id": note_id, "memo": "不应写入"}, origin=EXT_ORIGIN)
        self.assertEqual(code, 403, result)
        code, result = self.app.api("/status", {}, origin=EXT_ORIGIN)
        self.assertEqual(code, 200, result)

    # -- note lifecycle ------------------------------------------------------
    def test_text_note_generation_edit_search_and_review(self):
        fake_before = len(self.fake.requests)
        note_id = self.add_note(
            "示例文本笔记",
            "第一行：栈是后进先出的线性表。\n第二行：队列是先进先出的线性表。",
        )
        note = self.get_note(note_id)
        self.assertEqual(note["state"], "完成")
        self.assertIn("模拟模型返回的讲解内容", note["body"])
        self.assertIn("## 主题", note["body"])
        self.assertEqual(note["engine"], "videoleaf-test-model")
        transcript = json.loads(note["transcript"])
        self.assertEqual([line for _, line in transcript], ["第一行：栈是后进先出的线性表。", "第二行：队列是先进先出的线性表。"])
        self.assertIsInstance(note["parts"], list)
        self.assertTrue(note["parts"])

        # The fake API was invoked with the configured model and bearer key.
        new_requests = self.fake.requests[fake_before:]
        self.assertTrue(new_requests)
        request = new_requests[0]
        self.assertEqual(request["path"], "/v1/chat/completions")
        self.assertEqual(request["payload"]["model"], "videoleaf-test-model")
        self.assertEqual(request["headers"].get("authorization"), "Bearer sk-test-not-a-real-key")
        self.assertIn("栈是后进先出的线性表", request["payload"]["messages"][-1]["content"])

        # Edit title / memo / tags and verify persistence.
        code, result = self.app.api(
            "/save", {"id": note_id, "title": "修改后的标题", "memo": "我的批注", "tags": "示例,栈"}
        )
        self.assertEqual(code, 200, result)
        note = self.get_note(note_id)
        self.assertEqual(note["title"], "修改后的标题")
        self.assertEqual(note["memo"], "我的批注")
        self.assertEqual(note["tags"], "示例,栈")

        # Search across title, tags, body, memo and transcript.
        code, ids = self.app.api("/search", {"q": "后进先出"})
        self.assertEqual(code, 200, ids)
        self.assertIn(note_id, ids)
        code, ids = self.app.api("/search", {"q": "我的批注"})
        self.assertIn(note_id, ids)
        code, ids = self.app.api("/search", {"q": "绝不存在的关键词xyz"})
        self.assertNotIn(note_id, ids)

        # Study card exists and can be scheduled.
        card_part = next((p for p in note["parts"] if p.get("card")), None)
        self.assertIsNotNone(card_part, "study.sync should create an active card")
        card = card_part["card"]
        code, due = self.app.api("/rate", {"cid": card["cid"], "grade": "good", "due": card["due"]})
        self.assertEqual(code, 200, due)
        self.assertIn("total", due)
        self.assertIn("ready", due)
        self.assertIn("upcoming", due)
        note = self.get_note(note_id)
        card_part = next(p for p in note["parts"] if p.get("card"))
        self.assertGreater(card_part["card"]["due"], int(time.time()) + 3600)
        self.assertEqual(card_part["card"]["grade"], "good")

    def test_knowledge_base_qa_uses_material(self):
        note_id = self.add_note("问答来源", "光合作用把光能转化为化学能。\n叶绿体是主要场所。")
        before = len(self.fake.requests)
        code, answer = self.app.api("/ask", {"ids": [note_id], "q": "光合作用发生在哪里？"})
        self.assertEqual(code, 200, answer)
        self.assertIn("模拟回答", answer)
        new_requests = self.fake.requests[before:]
        self.assertTrue(new_requests)
        prompt = new_requests[-1]["payload"]["messages"][-1]["content"]
        self.assertIn("叶绿体是主要场所", prompt)
        self.assertIn("光合作用发生在哪里？", prompt)

        code, error = self.app.api("/ask", {"ids": [], "q": "没有材料"})
        self.assertEqual(code, 400, error)
        self.assertIn("还没有可供问答的原文", error["error"])

    # -- courses -------------------------------------------------------------
    def test_course_chapters_auto_order_manual_order_and_delete(self):
        parent = self.add_note("第 3 章 并发基础", "第三章内容：进程与线程。", bookTitle="示例课程")
        child1 = self.add_note("第 1 章 入门", "第一章内容：基础概念。", parent=parent, bookTitle="示例课程")
        child2 = self.add_note("第 2 章 进阶", "第二章内容：同步与互斥。", parent=parent)

        book = self.book(parent)
        self.assertIsNotNone(book)
        self.assertEqual(book["title"], "示例课程")
        self.assertEqual(
            [chapter["title"] for chapter in book["chapters"]],
            ["第 1 章 入门", "第 2 章 进阶", "第 3 章 并发基础"],
        )
        self.assertEqual(book["ready"], 3)

        code, chapters = self.app.api("/readBook", {"id": parent})
        self.assertEqual(code, 200, chapters)
        self.assertEqual([c["title"] for c in chapters], ["第 1 章 入门", "第 2 章 进阶", "第 3 章 并发基础"])
        self.assertTrue(all(c["parts"] for c in chapters))
        self.assertEqual([c["id"] for c in chapters], [child1, child2, parent])

        # Rename the course.
        code, result = self.app.api("/manage", {"id": child1, "name": "Python 并发示例"})
        self.assertEqual(code, 200, result)
        self.assertEqual(self.book(parent)["title"], "Python 并发示例")

        # Manual order.
        manual = [child2, parent, child1]
        code, result = self.app.api("/manage", {"id": child1, "order": manual})
        self.assertEqual(code, 200, result)
        book = self.book(parent)
        self.assertEqual(book["manual"], 1)
        self.assertEqual([c["id"] for c in book["chapters"]], manual)
        code, error = self.app.api("/manage", {"id": child1, "order": ["missing-id"]})
        self.assertEqual(code, 400, error)
        self.assertIn("章节发生变化", error["error"])

        # Duplicate upload inside one book is rejected.
        md = "补充章节的虚构内容。\n".encode("utf-8")
        upload_id = self.upload_and_wait("补充.md", md, {"parent": parent})
        self.assertIn(upload_id, [c["id"] for c in self.book(parent)["chapters"]])
        code, error = self.app.upload("补充.md", md, {"parent": parent})
        self.assertEqual(code, 400, error)
        self.assertIn("已跳过重复资料", error["error"])

        # Remove one chapter, then the whole book.
        code, result = self.app.api("/delete", {"id": upload_id})
        self.assertEqual(code, 200, result)
        self.assertNotIn(upload_id, [c["id"] for c in self.book(parent)["chapters"]])
        code, result = self.app.api("/delete", {"id": parent, "whole": True})
        self.assertEqual(code, 200, result)
        self.assertIsNone(self.book(parent))

    # -- document uploads ----------------------------------------------------
    def test_upload_markdown_docx_pptx_pdf(self):
        fixtures = self.base / "fixtures"
        fixtures.mkdir(exist_ok=True)
        make_docx(fixtures / "sample.docx", ["DOCX 段落：示例文档内容。"], [["列甲", "列乙"], ["数值一", "数值二"]])
        make_pptx(fixtures / "sample.pptx", [["PPTX 第一页", "虚拟要点一"], ["PPTX 第二页", "虚拟要点二"]])
        pdf_bytes = make_pdf("VideoLeaf PDF upload sample")

        cases = [
            ("虚构笔记.md", "Markdown 上传内容。\n第二行。".encode("utf-8"), "Markdown 上传内容"),
            ("sample.docx", (fixtures / "sample.docx").read_bytes(), "DOCX 段落：示例文档内容"),
            ("sample.pptx", (fixtures / "sample.pptx").read_bytes(), "PPTX 第一页"),
            ("sample.pdf", pdf_bytes, "VideoLeaf PDF upload sample"),
        ]
        for filename, content, expected in cases:
            with self.subTest(filename=filename):
                note_id = self.upload_and_wait(filename, content)
                note = self.get_note(note_id)
                self.assertIn("模拟模型返回的讲解内容", note["body"])
                self.assertIn(expected, note["transcript"])
                self.assertEqual(note["kind"], "文档")
                # Uploaded temporary file is removed after processing.
                self.assertFalse([p for p in self.app.data_dir.iterdir() if p.name.endswith(Path(filename).suffix)])

    def test_upload_rejects_unsupported_and_empty_files(self):
        code, error = self.app.upload("malware.exe", b"MZ")
        self.assertEqual(code, 400, error)
        self.assertIn("不支持此文件类型", error["error"])
        code, error = self.app.upload("empty.md", b"")
        self.assertEqual(code, 400, error)
        self.assertIn("文件为空或过大", error["error"])

    def test_retry_failed_note_reuses_original_material(self):
        note_id = self.add_note("重试测试", "用于重试的虚构原文内容。")
        # Saving keeps the transcript; a retry regenerates the body with the fake API.
        code, result = self.app.api("/save", {"id": note_id, "body": "被清空的正文"})
        self.assertEqual(code, 200, result)
        code, same_id = self.app.api("/retry", {"id": note_id})
        self.assertEqual(code, 200, same_id)
        self.assertEqual(same_id, note_id)
        self.assertEqual(self.app.wait(note_id), "完成")
        note = self.get_note(note_id)
        self.assertIn("模拟模型返回的讲解内容", note["body"])

    # -- network-dependent fact check (optional) -----------------------------
    @unittest.skipUnless(os.environ.get("VIDEOLEAF_NETWORK_TESTS") == "1", "set VIDEOLEAF_NETWORK_TESTS=1 to run online fact-check test")
    def test_fact_check_with_real_search_and_fake_model(self):
        note_id = self.add_note("核查来源", "地球是太阳系中的一颗行星。")
        code, result = self.app.api("/check", {"id": note_id, "claim": "地球是太阳系中的一颗行星。", "query": "地球 太阳系"})
        if code == 400 and "检索" in result.get("error", ""):
            self.skipTest("online search unavailable: " + result["error"])
        self.assertEqual(code, 200, result)
        self.assertEqual(result["claim"], "地球是太阳系中的一颗行星。")
        self.assertTrue(result["sources"])
        self.assertIn("模拟核查结果", result["answer"])
        self.assertTrue(all(source["url"].startswith("http") for source in result["sources"]))
        note = self.get_note(note_id)
        checks = json.loads(note["checks"])
        self.assertEqual(len(checks), 1)
        self.assertEqual(checks[0]["claim"], result["claim"])

    # -- settings, persistence and isolation --------------------------------
    def test_settings_are_saved_without_api_key_and_data_is_isolated(self):
        code, snapshot = self.app.api("/list", {})
        self.assertEqual(code, 200, snapshot)
        self.assertEqual(snapshot["settings"]["mode"], "api")
        self.assertEqual(snapshot["settings"]["model"], "videoleaf-test-model")
        self.assertTrue(snapshot["haskey"])
        self.assertTrue(snapshot["folder"].lower().endswith("extension"))
        self.assertTrue((self.app.data_dir / "leaf.db").is_file())
        config_file = self.app.data_dir / "settings.json"
        self.assertTrue(config_file.is_file())
        saved = json.loads(config_file.read_text("utf-8"))
        self.assertNotIn("key", saved)
        self.assertEqual(saved["endpoint"], self.fake.base + "/v1")
        self.assertNotIn("sk-test-not-a-real-key", config_file.read_text("utf-8"))
        # Nothing was written into the repository's own data directory.
        self.assertFalse((ROOT / "library" / "settings.json").exists())


if __name__ == "__main__":
    unittest.main()

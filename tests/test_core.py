"""Unit tests for parsing, importers, chapter ordering and study notes.

All fixtures are synthetic (generated in a temporary directory).
"""
from __future__ import annotations

import atexit
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import make_docx, make_pdf, make_pptx  # noqa: E402

_TMP = tempfile.mkdtemp(prefix="videoleaf-core-")
os.environ.setdefault("LEAF_DATA", _TMP)
atexit.register(lambda: shutil.rmtree(_TMP, ignore_errors=True))

import books  # noqa: E402
import engine  # noqa: E402
import importers  # noqa: E402
import study  # noqa: E402


class SegmentsTest(unittest.TestCase):
    def test_stamp(self):
        self.assertEqual(engine.stamp(0), "00:00")
        self.assertEqual(engine.stamp(65), "01:05")
        self.assertEqual(engine.stamp(3661), "01:01:01")

    def test_srt_blocks_strip_markup_and_dedupe(self):
        srt = (
            "1\n00:00:01,000 --> 00:00:03,000\nHello <b>world</b>\n\n"
            "2\n00:00:04,500 --> 00:00:06,000\nNext line\n\n"
            "3\n00:01:05,000 --> 00:01:07,000\nNext line\n"
        )
        rows = engine.segments(srt)
        self.assertEqual(rows, [[1, "Hello world"], [4, "Next line"]])

    def test_vtt_cues(self):
        vtt = (
            "WEBVTT\n\n"
            "NOTE ignored block\n\n"
            "00:00:02.000 --> 00:00:04.000\nFirst cue\n\n"
            "00:00:05.250 --> 00:00:07.000\nSecond &amp; cue\n"
        )
        rows = engine.segments(vtt)
        self.assertEqual(rows, [[2, "First cue"], [5, "Second & cue"]])

    def test_plain_text_is_chunked_without_timestamps(self):
        text = "abcdefghij" * 60  # 600 chars on a single line
        rows = engine.segments(text)
        self.assertEqual([t for t, _ in rows], [0, 0, 0])
        self.assertEqual("".join(line for _, line in rows), text)

    def test_empty_input(self):
        self.assertEqual(engine.segments("   \n"), [])

    @unittest.skipUnless(sys.platform == "win32", "Simplified conversion uses the Windows API")
    def test_simplified_chinese_conversion(self):
        self.assertEqual(engine.simplified("學習與筆記"), "学习与笔记")


class StudySplitTest(unittest.TestCase):
    BODY = (
        "# 第 1 节\n\n"
        "## 主题\n栈与队列\n"
        "## 学习目标\n掌握栈的后进先出\n"
        "## 核心讲解\n栈是后进先出的线性表。\n"
        "## 复习问题\n栈和队列有什么区别？\n"
        "## 参考答案\n栈是 LIFO，队列是 FIFO。\n"
        "## 示例\n浏览器后退按钮。\n"
        "## 易错点\n栈底不是栈顶。\n"
        "## 原文摘录\n摘录内容\n\n"
        "# 第 2 节\n\n"
        "## 主题\n二叉树遍历\n"
        "## 核心讲解\n前序、中序、后序三种遍历。\n"
    )

    def test_split_multi_section_fields(self):
        parts = study.split(self.BODY)
        self.assertEqual([p["name"] for p in parts], ["第 1 节", "第 2 节"])
        first = parts[0]
        self.assertEqual(first["topic"], "栈与队列")
        self.assertEqual(first["goal"], "掌握栈的后进先出")
        self.assertEqual(first["summary"], "栈是后进先出的线性表。")
        self.assertEqual(first["question"], "栈和队列有什么区别？")
        self.assertEqual(first["answer"], "栈是 LIFO，队列是 FIFO。")
        self.assertEqual(first["example"], "浏览器后退按钮。")
        self.assertEqual(first["tip"], "栈底不是栈顶。")
        self.assertEqual(first["quote"], "摘录内容")
        self.assertEqual(parts[1]["name"], "第 2 节")
        self.assertEqual(parts[1]["topic"], "二叉树遍历")

    def test_split_without_question_builds_one_from_topic(self):
        parts = study.split("## 主题\n哈希表\n## 核心讲解\n按键映射到值。")
        self.assertEqual(len(parts), 1)
        self.assertEqual(parts[0]["name"], "全片")
        self.assertIn("哈希表", parts[0]["question"])
        self.assertEqual(parts[0]["answer"], parts[0]["summary"])

    def test_split_plain_body_falls_back_to_summary(self):
        parts = study.split("这是一段没有小标题的正文，用来验证兜底逻辑。")
        self.assertEqual(len(parts), 1)
        self.assertEqual(parts[0]["summary"], "这是一段没有小标题的正文，用来验证兜底逻辑。")
        # No explicit question section: the card identity falls back to a
        # generic question based on the part name.
        self.assertNotIn("question", parts[0])
        self.assertEqual(
            study.identity("note-x", parts[0]),
            study.identity("note-x", {"name": "全片", "question": "全片的主要观点是什么？"}),
        )

    def test_split_course_title(self):
        parts = study.split("## 课程标题\nPython 入门\n## 核心讲解\n内容")
        self.assertEqual(parts[0]["course"], "Python 入门")

    def test_card_identity_is_stable(self):
        item = {"name": "第 1 节", "question": " 什么是栈？ "}
        first = study.identity("note-a", item)
        second = study.identity("note-a", dict(item))
        self.assertEqual(first, second)
        self.assertNotEqual(first, study.identity("note-b", item))


class BooksTest(unittest.TestCase):
    def test_signature_bilibili_uses_page_parameter(self):
        self.assertEqual(
            books.signature("https://www.bilibili.com/video/BV1xx411c7mD/?p=3&spm_id_from=333"),
            "bili:/video/BV1xx411c7mD?p=3",
        )
        self.assertEqual(
            books.signature("https://www.bilibili.com/video/BV1xx411c7mD"),
            "bili:/video/BV1xx411c7mD?p=1",
        )

    def test_signature_youtube(self):
        self.assertEqual(books.signature("https://youtu.be/abc123?t=42"), "youtube:abc123")
        self.assertEqual(
            books.signature("https://www.youtube.com/watch?v=abc123&list=PL1"), "youtube:abc123"
        )
        self.assertEqual(
            books.signature("https://m.youtube.com/watch?v=abc123"), "youtube:abc123"
        )

    def test_signature_generic_and_invalid(self):
        self.assertEqual(books.signature("https://example.com/lesson?id=1"), "url:https://example.com/lesson?id=1")
        with self.assertRaises(ValueError):
            books.signature("ftp://example.com/file")

    def test_number_from_page_parameter_and_bilibili_default(self):
        self.assertEqual(books.number({"url": "https://example.com/watch?p=12", "title": "任意"}), 12)
        self.assertEqual(
            books.number({"url": "https://www.bilibili.com/video/BV1xx411c7mD", "title": "课程标题"}),
            1,
        )
        self.assertEqual(
            books.number({"url": "https://www.bilibili.com/video/BV1xx411c7mD", "title": "P3 进阶"}),
            3,
        )

    def test_number_from_titles(self):
        cases = {
            "第 3 讲：排序": 3,
            "第十二章 树": 12,
            "第二十章 图": 20,
            "第 1 节 引入": 1,
            "Lecture 4 - Graphs": 4,
            "Part 2: Lists": 2,
            "Chapter 7 指针": 7,
            "Lesson 9": 9,
            "P5 练习": 5,
        }
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(books.number({"url": "https://example.com/course", "title": title}), expected)

    def test_number_from_url_basename(self):
        self.assertEqual(
            books.number({"url": "https://example.com/lesson-%E7%AC%AC2%E8%AF%BE.pdf", "title": "https://example.com/lesson-第2课.pdf"}),
            2,
        )

    def test_number_unknown(self):
        self.assertIsNone(books.number({"url": "https://example.com/course", "title": "绪论"}))
        self.assertIsNone(books.number({"url": "https://example.com/course", "title": "Getting started"}))

    def test_ordered_auto_sorts_known_numbers_and_keeps_unknown_position(self):
        chapters = [
            {"url": "https://example.com/a", "title": "第 3 章 丙"},
            {"url": "https://example.com/b", "title": "第 1 章 甲"},
            {"url": "https://example.com/c", "title": "绪论"},
            {"url": "https://example.com/d", "title": "第 2 章 乙"},
        ]
        ordered = books.ordered(chapters, manual=0)
        # Numbered slots receive the numbers in ascending order; the unnumbered
        # item stays at its original import index.
        self.assertEqual([c["title"] for c in ordered], ["第 1 章 甲", "第 2 章 乙", "绪论", "第 3 章 丙"])

    def test_ordered_manual_keeps_given_order(self):
        chapters = [
            {"url": "https://example.com/a", "title": "第 3 章 丙"},
            {"url": "https://example.com/b", "title": "第 1 章 甲"},
        ]
        self.assertEqual(books.ordered(chapters, manual=1), chapters)


class ImportersTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="videoleaf-importers-")
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def extract(self, name: str, data: bytes) -> list[list]:
        path = self.tmp / name
        path.write_bytes(data)
        return importers.extract(path, self.tmp, lambda message: None)

    def test_kind_mapping(self):
        self.assertEqual(importers.kind(".srt"), "字幕")
        self.assertEqual(importers.kind(".vtt"), "字幕")
        self.assertEqual(importers.kind(".pdf"), "文档")
        self.assertEqual(importers.kind(".docx"), "文档")
        self.assertEqual(importers.kind(".pptx"), "文档")
        self.assertEqual(importers.kind(".md"), "文档")
        self.assertEqual(importers.kind(".mp4"), "视频文件")
        self.assertEqual(importers.kind(".mp3"), "音频文件")

    def test_markdown_utf8(self):
        rows = self.extract("note.md", "# 标题\n\n这是虚拟示例内容。\n".encode("utf-8"))
        text = "\n".join(line for _, line in rows)
        self.assertIn("这是虚拟示例内容。", text)
        self.assertTrue(all(t == 0 for t, _ in rows))

    def test_text_gb18030_fallback(self):
        rows = self.extract("note.txt", "中文编码测试内容".encode("gb18030"))
        self.assertEqual(rows, [[0, "中文编码测试内容"]])

    def test_srt_and_vtt_keep_timestamps(self):
        srt = b"1\n00:00:02,000 --> 00:00:04,000\nSubtitle sample\n"
        self.assertEqual(self.extract("a.srt", srt), [[2, "Subtitle sample"]])
        vtt = b"WEBVTT\n\n00:00:03.000 --> 00:00:05.000\nCue sample\n"
        self.assertEqual(self.extract("a.vtt", vtt), [[3, "Cue sample"]])

    def test_docx_paragraphs_and_table(self):
        path = self.tmp / "sample.docx"
        make_docx(path, ["文档第一段", "文档第二段"], [["表头甲", "表头乙"], ["单元格一", "单元格二"]])
        rows = importers.extract(path, self.tmp, lambda message: None)
        text = "\n".join(line for _, line in rows)
        self.assertIn("文档第一段", text)
        self.assertIn("文档第二段", text)
        self.assertIn("表头甲 | 表头乙", text)
        self.assertIn("单元格一 | 单元格二", text)

    def test_pptx_slides_and_notes(self):
        path = self.tmp / "sample.pptx"
        make_pptx(path, [["幻灯片标题一", "要点 A"], ["幻灯片标题二", "要点 B"]])
        rows = importers.extract(path, self.tmp, lambda message: None)
        text = "\n".join(line for _, line in rows)
        self.assertIn("【幻灯片 1】", text)
        self.assertIn("幻灯片标题一", text)
        self.assertIn("【幻灯片 2】", text)
        self.assertIn("要点 B", text)

    def test_pdf_text_extraction(self):
        rows = self.extract("sample.pdf", make_pdf("VideoLeaf sample PDF page"))
        self.assertTrue(rows, "PDF should yield text")
        self.assertIn("【第 1 页】", rows[0][1])
        self.assertIn("VideoLeaf sample PDF page", rows[0][1])

    def test_empty_document_raises(self):
        with self.assertRaises(ValueError):
            self.extract("empty.md", b"\n\n   \n")

    def test_long_line_split_into_420_char_parts(self):
        rows = self.extract("long.txt", ("x" * 900).encode("ascii"))
        self.assertEqual([len(line) for _, line in rows], [420, 420, 60])


if __name__ == "__main__":
    unittest.main()

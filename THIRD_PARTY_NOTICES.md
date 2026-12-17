# 第三方组件声明 / Third-Party Notices

VideoLeaf（拾页）的原创源代码许可证尚未由作者指定（见 README 的"许可证"一节）。本文件仅列示项目使用或下载的第三方组件及其许可证，便于再分发时遵守相应条款。

本仓库**不包含**第三方运行时二进制、模型权重（GGUF / BIN）或 FFmpeg 可执行文件；它们由 `download_models.py` 在安装时从官方来源下载到本地 `runtime/` 目录（该目录不进入 Git）。以下信息基于 `requirements.txt` 中实际安装的包元数据与各上游项目公开信息，截止 2026-12-17。

## Python 依赖（通过 pip 安装）

| 组件 | 版本 | 许可证 | 项目地址 |
| --- | --- | --- | --- |
| yt-dlp | 2026.12.12 | Unlicense | https://github.com/yt-dlp/yt-dlp |
| yt-dlp-ejs | 0.9.0 | Unlicense AND MIT AND ISC | https://github.com/yt-dlp/ejs |
| mutagen（yt-dlp 依赖） | 1.48.1 | GPL-2.0-or-later | https://mutagen.readthedocs.io |
| pycryptodomex（yt-dlp 依赖） | 3.24.2 | BSD / Public Domain | https://github.com/Legrandin/pycryptodome |
| brotli（yt-dlp 依赖） | 1.2.1 | MIT | https://github.com/google/brotli |
| websockets（yt-dlp 依赖） | 17.4 | BSD-3-Clause | https://github.com/python-websockets/websockets |
| requests | 2.34.2 | Apache-2.0 | https://github.com/psf/requests |
| urllib3 | 2.8.1 | MIT | https://github.com/urllib3/urllib3 |
| certifi | 2026.11.20 | MPL-2.0 | https://github.com/certifi/python-certifi |
| charset-normalizer | 3.5.3 | MIT | https://github.com/jawah/charset_normalizer |
| idna | 3.22 | BSD-3-Clause | https://github.com/kjd/idna |
| imageio-ffmpeg | 0.8.2 | BSD-2-Clause | https://github.com/imageio/imageio-ffmpeg |
| playwright | 1.66.0 | Apache-2.0 | https://github.com/microsoft/playwright-python |
| greenlet（Playwright 依赖） | 3.5.6 | MIT AND PSF-2.0 | https://github.com/python-greenlet/greenlet |
| pypdfium2 | 5.15.2 | BSD-3-Clause、Apache-2.0 及依赖组件许可证 | https://github.com/pypdfium2-team/pypdfium2 |
| python-docx | 1.2.0 | MIT | https://github.com/python-openxml/python-docx |
| python-pptx | 1.0.2 | MIT | https://github.com/scanny/python-pptx |
| lxml（python-docx / python-pptx 依赖） | 6.2.1 | BSD-3-Clause | https://github.com/lxml/lxml |
| Pillow | 13.0.0 | MIT-CMU | https://python-pillow.org |
| xlsxwriter（python-pptx 依赖） | 3.3.6 | BSD-2-Clause | https://github.com/jmcnamara/XlsxWriter |
| pywin32-ctypes（Playwright 依赖） | 0.2.3 | BSD-3-Clause | https://github.com/enthought/pywin32-ctypes |
| winrt-runtime | 4.2.1 | MIT | https://github.com/pywinrt/pywinrt |
| winrt-Windows.Foundation 等 pywinrt 绑定 | 4!10.0.28000.3231 | MIT | https://github.com/pywinrt/pywinrt |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | https://github.com/pypa/packaging |
| typing_extensions | 4.16.0 | PSF-2.0 | https://github.com/python/typing_extensions |
| setuptools | 84.2.1 | MIT | https://github.com/pypa/setuptools |
| pyinstaller | 6.22.3 | GPLv2-or-later with a special exception | https://pyinstaller.org |
| pyinstaller-hooks-contrib | 2026.11 | Apache-2.0 OR GPL-2.0（双许可，以上游为准） | https://github.com/pyinstaller/pyinstaller-hooks-contrib |
| pefile（PyInstaller 依赖） | 2024.8.26 | MIT | https://github.com/erocarrera/pefile |
| altgraph（PyInstaller 依赖） | 0.17.5 | MIT | https://github.com/ronaldoussoren/altgraph |

> `mutagen` 采用 GPL-2.0-or-later，`pyinstaller` 采用带例外的 GPLv2-or-later。它们作为依赖由 pip 安装，不随本仓库源码重新分发；若你打包分发包含它们的二进制程序，请自行核对并满足对应许可证义务（包括提供相应源代码或书面要约）。

## 下载的运行时与模型

| 组件 | 来源 | 许可证 | 下载与校验 |
| --- | --- | --- | --- |
| FFmpeg 9.0.2 essentials build（由 `imageio-ffmpeg` 包提供的 win64 可执行文件） | imageio-ffmpeg 0.8.2（PyPI）；构建信息显示 `--enable-gpl --enable-version3`，来自 gyan.dev essentials 构建 | FFmpeg 为 GPLv3（该构建启用了 GPL 组件）；imageio-ffmpeg 包装代码为 BSD-2-Clause | `download_models.py` 从已安装的 imageio-ffmpeg 包复制 `ffmpeg.exe` 并校验 SHA256；项目地址 https://ffmpeg.org、https://www.gyan.dev/ffmpeg/builds/ |
| whisper.cpp | https://github.com/ggml-org/whisper.cpp/releases/tag/b5907 （`whisper-bin-x64.zip`） | MIT | 下载并校验 SHA256；Release 页面提供源码 |
| Whisper Base 多语言模型（`ggml-base.bin`） | https://huggingface.co/ggerganov/whisper.cpp （源自 OpenAI Whisper） | MIT（OpenAI Whisper 权重） | 下载并校验 SHA256 |
| llama.cpp | https://github.com/ggml-org/llama.cpp/releases/tag/b13360 （`llama-b13360-bin-win-cpu-x64.zip`） | MIT | 下载并校验 SHA256；Release 页面提供源码 |
| Qwen3-1.7B-GGUF（`Qwen3-1.7B-Q8_0.gguf`） | https://huggingface.co/Qwen/Qwen3-1.7B-GGUF | Apache-2.0（Qwen3-1.7B） | 下载并校验 SHA256 |

## 浏览器与其他系统组件

| 组件 | 用途 | 许可/说明 |
| --- | --- | --- |
| Playwright Chromium | 由 `playwright install chromium` 下载到用户缓存的 Chromium 浏览器，用于"打开已加载插件的独立浏览器" | Chromium 为 BSD 风格许可证及其他开源许可证；不随本仓库提交 |
| Microsoft Edge（系统组件） | 桌面启动器优先用 Edge 应用窗口显示本机页面 | 系统自带，不随本仓库分发 |
| Windows OCR（Windows.Media.Ocr） | 画面文字识别 | Windows 操作系统组件，不随本仓库分发；仅在支持的系统上可用 |
| Microsoft Windows Runtime 绑定（pywinrt） | 调用 Windows OCR | MIT（生成的绑定代码）；Windows Runtime API 本身归 Microsoft 所有 |

## 说明

- 本文件的许可证信息来自各组件安装包元数据与公开项目页面，可能随上游版本变化；再分发前请复核上游最新许可证文本。
- 本项目使用 AI 生成内容；模型输出不构成事实保证，使用者应自行核对原文与来源。
- 如你是权利人并认为本项目遗漏了必要的声明，请通过仓库 Issue 联系维护者补充。

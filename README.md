<p align="center">
  <img src="docs/images/logo.svg" width="96" height="96" alt="VideoLeaf logo">
</p>

<h1 align="center">VideoLeaf · 拾页</h1>

<p align="center">AI 驱动的多源课程笔记生成与个人学习知识库</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-v1.4.0-6256e8">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white">
  <img alt="Platform" src="https://img.shields.io/badge/Platform-Windows%2010%2F11%20x64-0078d4">
  <img alt="License" src="https://img.shields.io/badge/license-not%20yet%20specified-lightgrey">
</p>

<p align="center">
  <a href="#快速开始">快速开始</a> ·
  <a href="#功能一览">功能</a> ·
  <a href="#课程笔记怎么用">课程笔记</a> ·
  <a href="#配置">配置</a> ·
  <a href="#常见问题">常见问题</a> ·
  <a href="README_EN.md">English</a>
</p>

---

**拾页（VideoLeaf）** 是一个在 Windows 本机运行的课程笔记工具：把视频链接、浏览器里正在播放的网课、本地视频或 PDF / Word / PPT 等资料交给它，得到分节讲义、自测题、复习卡片、思维导图和带来源的问答。语音识别与笔记生成默认都在本机完成，也可以切换到 OpenAI 兼容 API 或 Ollama。

项目当前版本为 **v1.4.0**（见 [CHANGELOG.md](CHANGELOG.md)）。完整的使用说明见 [使用说明.md](使用说明.md)。

## 界面

<p align="center">
  <img src="docs/images/home.png" width="920" alt="拾页首页：粘贴视频链接、导入文件、新建课程笔记与笔记库">
</p>

<table>
  <tr>
    <td width="50%"><img src="docs/images/study.png" alt="分节学习界面：学习目标、核心讲解与本章目录"></td>
    <td width="50%"><img src="docs/images/quiz.png" alt="闭卷自测：先作答，再对照参考答案与解析"></td>
  </tr>
  <tr>
    <td align="center">分节学习：学习目标、讲解、示例与易错点</td>
    <td align="center">闭卷自测：作答后再对照解析，自评掌握程度</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/images/chapters.png" alt="章节目录：重命名、调整顺序、恢复自动排序"></td>
    <td width="50%"><img src="docs/images/mindmap.png" alt="思维导图：可折叠分支与 OPML 导出"></td>
  </tr>
  <tr>
    <td align="center">课程章节：目录排序与增量添加资料</td>
    <td align="center">思维导图：从章节内容生成，支持 OPML 导出</td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/images/review.png" width="50%" alt="今日复习：间隔复习卡片">
      <br>今日复习：自评“忘记 / 记得 / 简单”，自动安排下次复习
    </td>
  </tr>
</table>

> 以上截图来自独立的测试数据目录，课程文本、笔记与复习卡片均为人工构造的虚构示例，由本地模拟的 OpenAI 兼容接口生成，不包含任何真实用户数据。

## 功能一览

- **多源采集**：视频链接解析与字幕获取、本地音视频文件导入、PDF / DOCX / PPTX / Markdown / TXT / SRT / VTT 导入、浏览器插件读取当前页字幕或录制标签页。
- **本地转录与识别**：Whisper.cpp + Whisper Base 多语言模型；本地视频和插件录制的画面可等间隔抽帧，用 Windows 系统 OCR 识别文字。
- **AI 笔记**：默认使用 llama.cpp + Qwen3-1.7B Q8 在本机离线生成；也可配置 OpenAI 兼容 API 或 Ollama。笔记包含分节讲义、学习目标、总结、示例、易错点与自测题。
- **多资料课程笔记**：多条链接、多个文件或文字资料合并为一篇课程；每份资料是一章，支持章节追加、自动按课次/分 P 排序、手动排序、通读全篇与跨章问答。
- **学习与复习**：分节学习、闭卷自测、学习进度保存、待加强题目；笔记完成后自动制卡，按 10 分钟、1/3/7/14/30/60 天间隔安排复习。
- **核查与导图**：选句联网核查（Bing + 维基百科检索摘要 + 当前模型初判，附来源链接）；思维导图与 OPML 导出。
- **知识库**：SQLite 本地存储，笔记编辑、全文搜索、收藏、Markdown 导出、跨章节 AI 问答。
- **桌面集成**：Windows 桌面启动器 `VideoLeaf.exe`、带独立浏览器配置的 `VideoLeafBrowser.exe`，以及未打包的 Manifest V3 浏览器插件。

## 实际使用场景

| 场景 | 做法 |
| --- | --- |
| 系统学习一门网课 | 为每讲粘贴独立链接或导入本地视频，建一篇课程笔记；按章节整理成讲义，学完一节做闭环自测。 |
| 只有课件和录音 | 把 PDF / PPTX / DOCX 与录音文件一起加入同一课程，文档提取与语音转录分别成章，再统一生成笔记。 |
| 浏览器里正在播放的视频 | 用插件读取当前播放器可见的字幕轨道；没有字幕时录制标签页声音或画面+声音，上传到本机拾页。 |
| 考前复习 | 用“今日复习”按间隔过卡片，用“待加强”集中练习不熟悉的题目，最后导出 Markdown 存档。 |
| 基于自己的资料提问 | 在笔记内选“整篇笔记”或“仅当前章”提问，或使用页头的“知识库问答”在当前筛选结果内提问。 |
| 把资料交给更强的模型 | 在设置中切换到 OpenAI 兼容 API 或本机 Ollama；字幕、画面文字、摘要片段和问题会发送到所选服务。 |

## 功能支持情况

| # | 功能 | 状态 | 说明 |
| --- | --- | --- | --- |
| 1 | 视频链接解析与字幕获取 | ✅ 已实现 | 基于 yt-dlp 与 ffmpeg；受站点登录、地区与改版影响 |
| 2 | 浏览器插件采集网页音视频 | ✅ 已实现 | Manifest V3（Chrome / Edge 116+）；读取可见字幕轨道，无字幕时录制标签页音频或画面 |
| 3 | 本地音视频文件导入 | ✅ 已实现 | 常见音视频格式，单文件上限 8 GB |
| 4 | Whisper 本地语音识别 | ✅ 已实现 | whisper.cpp b5907 + Whisper Base 多语言模型 |
| 5 | Qwen 本地大模型生成笔记 | ✅ 已实现 | llama.cpp b13360 + Qwen3-1.7B Q8_0，CPU 推理 |
| 6 | OpenAI 兼容 API 与 Ollama 支持 | ✅ 已实现 | 非本机地址强制 HTTPS；密钥只保存在进程内存中 |
| 7 | 视频关键帧提取与 OCR | ✅ 已实现 | 本地视频 / 插件画面等间隔抽帧（最多 36 帧），使用 Windows.Media.Ocr |
| 8 | 联网事实核查及来源引用 | ✅ 已实现 | 点击后检索 Bing 与维基百科摘要，模型给出初判和编号来源；需联网 |
| 9 | 思维导图与 OPML 导出 | ✅ 已实现 | 从章节内容生成可折叠导图 |
| 10 | 自动复习卡片和间隔复习 | ✅ 已实现 | 自评三档：忘记 / 记得 / 简单 |
| 11 | SQLite 本地知识库 | ✅ 已实现 | `library/leaf.db`（可用 `LEAF_DATA` 重定向） |
| 12 | 笔记编辑、搜索、收藏和 Markdown 导出 | ✅ 已实现 | 收藏保存在当前浏览器本地 |
| 13 | 分节学习、闭卷自测与学习进度保存 | ✅ 已实现 | 作答在本地对照参考答案，由用户自评 |
| 14 | 多视频、多文件合并为课程笔记 | ✅ 已实现 | 新建课程时选择多份资料，或向已有笔记“添加资料” |
| 15 | 章节自动排序和增量更新 | ✅ 已实现 | 自动按课次/分 P/文件名编号；只处理新增资料，重复来源跳过 |
| 16 | PDF、DOCX、PPTX、Markdown 等文档导入 | ✅ 已实现 | 另支持 TXT、SRT、VTT；文档上限 128 MB |
| 17 | 跨章节 AI 问答 | ✅ 已实现 | 整篇范围或仅当前章；另有知识库问答 |
| 18 | Windows 桌面启动器和浏览器插件 | ✅ 已实现 | `build.ps1` 用系统自带的 .NET Framework `csc` 编译启动器；插件以“已解压扩展”方式加载 |

语音转录与画面 OCR 需要先下载本地运行时与模型；表格中的“已实现”指功能已在源码中提供并通过相应测试，不代表所有网站、所有硬件上的效果一致。

## 架构

```mermaid
flowchart TD
  subgraph Client["浏览器与桌面"]
    UI["ui/ 本地网页界面"]
    EXT["extension/ Manifest V3 插件"]
    L["Launcher.cs → VideoLeaf.exe / VideoLeafBrowser.exe"]
  end

  subgraph Local["本机服务 app.py（127.0.0.1:18763）"]
    API["HTTP API · Host / Origin / X-Leaf 校验"]
    TASK["任务队列 engine.py"]
    STUDY["study.py 讲义 · 核查 · 导图 · 复习 · 问答"]
    BOOKS["books.py 课程章节 · 排序 · 增量"]
    IMP["importers.py 文档解析"]
    VIS["vision.py 抽帧 + OCR"]
  end

  subgraph Runtime["本地运行时与推理"]
    YT["yt-dlp"]
    FF["FFmpeg"]
    WH["whisper.cpp + ggml-base.bin"]
    LL["llama.cpp + Qwen3-1.7B Q8"]
    EXTAPI["OpenAI 兼容 API / Ollama"]
    OCR["Windows OCR"]
  end

  DB[("library/leaf.db（SQLite）")]
  FILES[("library/ 派生截图与设置")]

  UI --> API
  EXT --> API
  L --> UI
  API --> TASK
  API --> STUDY
  API --> BOOKS
  TASK --> IMP
  TASK --> YT
  TASK --> FF
  TASK --> WH
  TASK --> VIS
  TASK --> LL
  TASK --> EXTAPI
  STUDY --> LL
  STUDY --> EXTAPI
  VIS --> OCR
  BOOKS --> DB
  API --> DB
  TASK --> DB
  VIS --> FILES
```

更偏开发视角的说明：

- `app.py`：静态资源、JSON API、任务状态，以及本机写操作校验；只监听 `127.0.0.1`。
- `engine.py`：SQLite 表与设置、上传处理、yt-dlp 下载、ffmpeg 转码、Whisper 转录、llama.cpp / API 推理、笔记与问答生成；上传的音视频临时副本处理结束后清理。
- `books.py`：课程/章节建模、来源签名去重、章次自动排序、整篇读取与移除。
- `study.py`：Markdown 分段解析为分节讲义、课程标题识别、自测与复习卡片同步、间隔调度、联网核查、思维导图数据。
- `importers.py`：PDF（pypdfium2）、DOCX、PPTX、Markdown/TXT/SRT/VTT 文本提取；无文字层的 PDF 页尝试 OCR。
- `vision.py`：用 ffmpeg 抽帧，调用 `winrt` 的 `Windows.Media.Ocr` 识别并合并相似结果。
- `ui/`：原生 HTML/CSS/JavaScript，无构建步骤。
- `extension/`：Manifest V3 插件，读取当前页可见字幕、发送链接/文本，或在无字幕时录制标签页。

## 技术栈

| 层 | 技术 |
| --- | --- |
| 本地服务 | Python 3.11+ 标准库 `http.server`、`sqlite3`、`concurrent.futures` |
| 前端 | 原生 HTML / CSS / JavaScript |
| 语音识别 | whisper.cpp b5907、Whisper Base（ggml-base.bin） |
| 本地大模型 | llama.cpp b13360、Qwen3-1.7B Q8_0（GGUF） |
| 视频与链接 | yt-dlp 2026.12.12、yt-dlp-ejs、FFmpeg 9.0.2（imageio-ffmpeg 0.8.2 提供的 Windows 构建） |
| 文档解析 | pypdfium2、python-docx、python-pptx、lxml、Pillow |
| OCR | Windows.Media.Ocr（pywinrt 绑定）、Windows 中文 OCR 语言包 |
| 浏览器自动化 | Playwright 1.66.0 + Chromium（用于 `VideoLeafBrowser.exe` / 启动插件浏览器） |
| 桌面启动器 | C# / .NET Framework 4.x（`Launcher.cs`，`csc.exe` 编译） |
| 浏览器插件 | Chrome / Edge Manifest V3，`tabCapture`、`offscreen`、`scripting`、`storage` |

## 快速开始

**环境要求**

- Windows 10 build 19041 或更新版本 / Windows 11，64 位
- Python 3.11 及以上（推荐 3.14 x64；开发与验证环境为 Python 3.14）
- 64 位 Chrome / Edge 116+（使用插件或 `VideoLeafBrowser.exe` 时需要；日常使用本机页面只需 Edge/Chrome 之一）
- 磁盘空间：依赖与浏览器约 0.7 GB，本地运行时与模型约 2.2 GB，另加你的笔记与媒体
- 本地模型在 CPU 上运行，不需要独立显卡；Windows OCR 需要系统中已安装中文 OCR 语言包

```powershell
git clone https://github.com/huanyutianshang621-create/VideoLeaf.git
cd VideoLeaf
powershell -ExecutionPolicy Bypass -File .\setup.ps1
.\start.bat
```

也可以直接双击 `start.bat`：首次运行会自动调用 `setup.ps1` 创建 `.venv`、安装依赖、下载 Playwright Chromium、运行时和模型；之后再次运行会直接启动。启动后默认打开 `http://127.0.0.1:18763`（优先使用 Edge 应用窗口，找不到 Edge 时用默认浏览器）。

### setup.ps1 做了什么

1. 检查 64 位 Windows 与 Python ≥ 3.11（可用 `-Python <路径>` 指定解释器）。
2. 在项目目录创建 `.venv` 并安装 `requirements.txt`（固定版本）。
3. 执行 `python -m playwright install chromium`，供 `VideoLeafBrowser.exe` 使用；已安装时跳过。
4. 执行 `python download_models.py`：安装 FFmpeg、whisper.cpp、llama.cpp 与 Whisper Base、Qwen3 模型，逐个做 SHA256 校验；临时下载文件使用 `.part` 后缀，中断后可重试。
5. 确保 `library/`、`runtime/` 数据目录存在。

可选参数：

```powershell
.\setup.ps1 -SkipModels               # 只装 Python 依赖与 Chromium，不下载约 2.2 GB 的运行时和模型
.\setup.ps1 -SkipBrowser              # 不下载 Playwright Chromium
.\setup.ps1 -Python "C:\Path\Python314\python.exe"
```

> 如果 PowerShell 提示禁止运行脚本，使用上面的 `powershell -ExecutionPolicy Bypass -File .\setup.ps1` 形式，或仅对当前进程放宽策略：`Set-ExecutionPolicy -Scope Process Bypass`。脚本不需要管理员权限，所有路径都用引号处理，支持含空格和中文的目录。

### 手动安装（不想用脚本时）

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe download_models.py
.\.venv\Scripts\python.exe -X utf8 app.py
```

### 构建 Windows 启动器

```powershell
.\build.ps1
```

脚本使用 Windows 自带的 .NET Framework 4.x 编译器 `csc.exe`，生成：

- `VideoLeaf.exe`：以 Edge 应用窗口打开本机页面；
- `VideoLeafBrowser.exe`：以项目内 `browser-profile/` 为独立浏览器配置启动 Chromium，并加载 `extension/`，启动后调用 `app.py --browser`。

构建产物是本地文件，不提交到仓库。启动器依赖 `.venv` 与 `runtime/`，请先运行 `setup.ps1`。

## Windows 安装教程

1. 安装 [Python 3.11 或更新版本](https://www.python.org/downloads/windows/)（x64），安装界面勾选 **Add python.exe to PATH**。确认：`python --version`。
2. 获取源码：`git clone https://github.com/huanyutianshang621-create/VideoLeaf.git` 并在该目录打开 PowerShell；也可以下载 Release 源码压缩包解压。
3. 执行 `powershell -ExecutionPolicy Bypass -File .\setup.ps1`，等待依赖、Chromium、运行时和模型全部下载并校验完成。下载慢或中断时重新执行即可，已完成项会跳过。
4. 验证运行时：`.\.venv\Scripts\python.exe download_models.py --check`，应输出 5 项 `[ok]`。
5. 运行 `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` 做一次自检（不需要模型与 API Key）。
6. 双击 `start.bat` 或运行 `.\.venv\Scripts\python.exe -X utf8 app.py`。浏览器打开 `http://127.0.0.1:18763`。
7. 首次在浏览器中使用时，若 OCR 不可用，请在“设置 → 时间和语言 → 语言和区域”中为中文安装“光学字符识别”可选功能（Windows 10/11 中文系统通常已自带）。

## 浏览器插件安装教程

**方式 A：加载已解压扩展（Chrome / Edge）**

1. 先启动拾页（`start.bat`），桌面端服务监听 `127.0.0.1:18763`。
2. 打开 `chrome://extensions`（Edge 为 `edge://extensions`），打开右上角“开发者模式”。
3. 点击“加载已解压的扩展程序”，选择项目中的 `extension` 文件夹。
4. 打开或刷新视频页面，按 `Ctrl + Shift + U` 打开拾页插件，或在扩展菜单中点击“拾页 · VideoLeaf”。
5. 插件会尝试读取当前播放器可见的标准字幕轨道；没有字幕时，桌面端会用 yt-dlp 查找网页字幕或获取音轨；失败时可在插件中选择录制标签页音频或画面+声音。

**方式 B：使用独立浏览器启动器**

运行 `build.ps1` 后执行 `VideoLeafBrowser.exe`（或桌面端“设置 → 浏览器插件 → 打开浏览器”）。它使用项目下独立的 `browser-profile/` 目录启动 Chromium 并加载插件，不与你的日常浏览器配置混用。

插件只申请 `activeTab`、`scripting`、`tabCapture`、`offscreen`、`storage` 与 `http://127.0.0.1/*` 权限，不读取 Cookie，也不向外部服务器上传数据。录制是实时的，保持原速播放，不要拖动进度或切换标签页网址；只应录制你有权保存的内容。插件 ID 由 `manifest.json` 中的 `key` 固定，桌面端仅允许该来源调用 `/add`、`/upload`、`/open`、`/status`。

## 配置

设置保存在 `library/settings.json`（`LEAF_DATA` 重定向时为 `<LEAF_DATA>/settings.json`），API Key 不落盘，只保存在运行中的进程内存里。也可以在页面右上角“设置”中修改。

### 本地模式（默认）

- 语音识别：`runtime/Release/whisper-cli.exe` + `runtime/base.bin`（Whisper Base，多语言）。
- 笔记模型：`runtime/llm/llama-completion.exe` + `runtime/qwen.gguf`（Qwen3-1.7B Q8_0）。
- 模型名、上下文长度等参数在 `engine.py` 中固定；生成语言可在设置中选择 `auto`、`zh` 等。
- 本地模式完全离线（联网核查、链接解析与首次下载除外）；首次下载可通过 `download_models.py` 预先完成。

### 本地模型下载与手动方式

```powershell
.\.venv\Scripts\python.exe download_models.py            # 安装全部缺失项
.\.venv\Scripts\python.exe download_models.py --check    # 只校验
.\.venv\Scripts\python.exe download_models.py --only base qwen
.\.venv\Scripts\python.exe download_models.py --force    # 重新下载
.\.venv\Scripts\python.exe download_models.py --runtime D:\Models\VideoLeaf-runtime
```

`runtime/` 目录布局（可用环境变量 `VIDEOLEAF_RUNTIME` 覆盖默认的 `<项目>/runtime`）：

| 文件 | 来源 | 说明 / SHA256 见 |
| --- | --- | --- |
| `runtime/ffmpeg.exe` | 已安装的 `imageio-ffmpeg==0.8.2` 包内构建（FFmpeg 9.0.2 essentials） | `download_models.py` 的 `PINS["ffmpeg"]`；脚本复制后校验 |
| `runtime/Release/whisper-cli.exe` 及 DLL | https://github.com/ggml-org/whisper.cpp/releases/tag/b5907 （`whisper-bin-x64.zip`） | `PINS["whisper"]`；MIT |
| `runtime/llm/llama-completion.exe` 及 DLL | https://github.com/ggml-org/llama.cpp/releases/tag/b13360 （`llama-b13360-bin-win-cpu-x64.zip`） | `PINS["llama"]`；MIT |
| `runtime/base.bin` | https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin | `PINS["base"]`；约 148 MB |
| `runtime/qwen.gguf` | https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q8_0.gguf | `PINS["qwen"]`；约 1.83 GB |

脚本会校验全部 5 项固定 SHA256；下载失败时会打印官方 URL、目标路径与期望的 SHA256，可自行用浏览器下载到对应位置后重新执行 `download_models.py --check`。运行时和模型文件**不提交**到 Git 仓库。

### API 模式

在“设置”中选择 API 模式并填写：

| 字段 | 说明 | 示例 |
| --- | --- | --- |
| 接口地址（基础地址） | 程序会在末尾拼接 `/chat/completions`，不要填写完整路径 | `https://api.openai.com/v1` |
| 模型 | 服务商支持的聊天模型名 | `gpt-4o-mini` |
| API Key | 仅保存在内存中，重启后需重新填写 | `sk-...`（不要提交到任何地方） |
| 生成语言 / 风格 / 画面 OCR | 与本地模式共用 | `auto` / `深度学习` / 开 |

Ollama 示例：先 `ollama pull qwen3:1.7b` 并确保 `ollama serve` 正在运行，然后把接口地址设为 `http://127.0.0.1:11434/v1`，模型填 `qwen3:1.7b`，API Key 留空。远程接口必须是 HTTPS；只有 `localhost` / `127.0.0.1` / `::1` 可以使用 HTTP。

> 使用外部 API 模式时，字幕、OCR 文字、摘要片段、问题会发送到你配置的服务，可能产生费用；程序也会把联网核查的陈述与检索摘要发送给所选模型。请自行评估隐私与成本。

### 环境变量

| 变量 | 作用 | 默认值 |
| --- | --- | --- |
| `LEAF_DATA` | 用户数据目录（SQLite、设置、派生截图） | `<项目>/library` |
| `LEAF_PORT` | 本地服务端口 | `18763` |
| `LEAF_SILENT` | 设为 `1` 关闭控制台输出（测试与后台运行用） | 未设置 |
| `VIDEOLEAF_RUNTIME` | 本地运行时与模型目录 | `<项目>/runtime` |

## 课程笔记怎么用

1. **新建课程**：首页点击“新建课程笔记”，输入笔记名称；可同时粘贴多条视频链接（每行一条）、选择多个文件、添加一段文字笔记，并选择“保存到”新笔记或已有笔记。
2. **追加资料**：打开已有笔记，点击右上方“添加资料”，默认追加到当前课程；仅处理新资料，不重写已有章节。重复链接或相同内容按来源/内容指纹跳过。
3. **章节与排序**：每份资料是一章。章节目录支持课次、分 P 与文件名编号自动排序（如 `P01`、`P02`、`第 1 讲`、`第 2 讲`）；无法识别编号的资料保留导入位置；也可以手动调整顺序或恢复自动排序。调整成手动顺序后，新资料追加在末尾。
4. **通读全篇**：多章课程可点击“通读全篇”连续阅读讲义；导出 Markdown 时会包含整篇目录与各章已有内容。
5. **章节内学习**：每章默认在“分节学习”中按知识点显示学习目标、核心讲解、示例、易错点与自测题；右上角“添加资料”可继续扩充课程；单章失败不影响其他章节，可在“•••”菜单中重新整理、移除或删除整篇。
6. **文件限制**：文档最大 128 MB，音视频最大 8 GB；支持常见音视频、PDF、DOCX、PPTX、Markdown、TXT、SRT、VTT。Word/PPT 主要提取正文与表格，图片型课件建议先转 PDF；旧版 DOC/PPT 与受密码保护文档需先转换。
7. **问答**：笔记内“问答”可选“整篇笔记”或“仅当前章”；页头“知识库问答”在当前搜索/筛选结果内提问。问答只引用已选取的有限原文片段。

## 数据存储与隐私

| 路径 | 内容 | 是否进入 Git |
| --- | --- | --- |
| `library/leaf.db` | SQLite：笔记、课程章节、转录、OCR、批注、复习状态、核查记录 | 否（`.gitignore` 忽略整个 `library/`） |
| `library/settings.json` | 模型模式、接口地址、模型名、语言、风格等（不含 API Key） | 否 |
| `library/` 下的派生文件 | OCR 截图、处理中的上传副本等 | 否 |
| `browser-profile/` | 独立浏览器启动器的 Chromium 配置（Cookie、缓存等） | 否 |
| `runtime/` | 下载的 FFmpeg、whisper.cpp、llama.cpp 与模型 | 否 |
| `.venv/` | Python 虚拟环境 | 否 |

- **默认本机运行**：服务只监听 `127.0.0.1`；导入本地文件不需要联网。
- **写操作保护**：所有 POST 请求要求 `X-Leaf: 1` 与合法的本机 `Origin`；`Host` 头也会校验以防 DNS rebinding；来自扩展的请求只能访问 `/add`、`/upload`、`/open`、`/status`。
- **密钥不落盘**：API Key 只保存在进程内存，不写入设置文件、日志或仓库；重启后需重填。
- **插件不读 Cookie**：插件权限仅覆盖当前标签页、脚本注入、标签页捕获、离屏音频/画面录制与本地存储，网络访问仅限 `http://127.0.0.1/*`。
- **联网行为**：链接解析会访问对应视频网站；点击“联网核查”才会向 Bing 与维基百科发送检索词；API 模式下相关内容会发送到你配置的模型服务；OCR 使用本机 Windows 组件。软件没有遥测。
- **未加密**：笔记数据库与截图不加密；共享电脑请限制对 `library/` 的目录访问。备份前先关闭后台服务，再复制整个 `library/`。
- **上传副本**：上传的音视频副本在笔记处理完成后删除（异常中断可能遗留临时文件，可手动清理 `library/` 中残留的临时文件）。
- **发布卫生**：仓库不包含真实笔记、数据库、导入的媒体、浏览器配置、模型权重或运行时二进制；测试使用临时数据目录与人工构造的示例数据，CI 使用本地模拟的 OpenAI 兼容服务。

## 常见问题

<details>
<summary><b>setup.ps1 报“禁止运行脚本”或找不到 Python</b></summary>

使用 `powershell -ExecutionPolicy Bypass -File .\setup.ps1`；若找不到 Python，用 `.\setup.ps1 -Python "C:\完整路径\python.exe"` 指定 3.11+ 的 64 位解释器。安装 Python 后请重新打开终端。
</details>

<details>
<summary><b>下载慢、中断或 SHA256 校验失败</b></summary>

重新执行 `setup.ps1` 或 `download_models.py`，已验证的文件会跳过；脚本先写 `.part` 再校验，不会留下坏文件。若网络无法访问 GitHub / Hugging Face，可按脚本报错中打印的官方 URL 手动下载到 `runtime/` 对应路径，再执行 `.\.venv\Scripts\python.exe download_models.py --check`。
</details>

<details>
<summary><b>提示“系统缺少 OCR 语言包”或 OCR 没有文字</b></summary>

在 Windows“设置 → 时间和语言 → 语言和区域”中给中文安装“光学字符识别”可选功能；CNG 系统通常已自带。仅本地视频和插件录制画面参与抽帧 OCR，文档中的无文字层 PDF 页也会尝试 OCR。录制画面模式会录下整个标签页，请先全屏播放并避免录入私人信息。
</details>

<details>
<summary><b>链接解析失败 / 抖音、小红书无法处理</b></summary>

链接解析受登录、地区与网站改版影响。可在已安装插件的浏览器中打开原页，确认视频可播放后按 `Ctrl + Shift + U`，无字幕时录制标签页，或直接导入你有权使用的本地文件。不要把无法解析的付费/受保护内容当作可绕过限制的承诺。
</details>

<details>
<summary><b>转录或笔记生成很慢 / 卡住</b></summary>

本地模型在 CPU 上运行，长视频耗时取决于时长、机器性能与模型规模；后台任务按顺序执行。不要同时启动多个实例进行大批量任务。如果任务失败，打开笔记查看状态与错误信息；本地源文件缺少可用原文时需要重新导入。
</details>

<details>
<summary><b>端口被占用或页面打不开</b></summary>

默认端口 `18763`。关闭占用该端口的程序，或设置 `LEAF_PORT` 后启动（插件固定连接 18763，改端口后插件采集不可用）。检查是否有旧实例仍在后台运行；可在设置中关闭后台服务。
</details>

<details>
<summary><b>插件不响应 / 无法加载</b></summary>

确认拾页桌面端已启动、浏览器为 Chrome / Edge 116+、扩展以“加载已解压的扩展程序”方式加载，并在 `chrome://extensions` 中刷新扩展。修改或重新加载扩展后，需要刷新已打开的视频页面。也可以在桌面端设置中点击“浏览器插件”使用 `VideoLeafBrowser.exe`。
</details>

<details>
<summary><b>本地生成的笔记有错误</b></summary>

本地 1.7B 小模型的准确率有限，可能误解、遗漏或编造细节；联网核查也是基于检索摘要的初判。重要内容请对照“原文”核对，或切换到更强的 API 模型。自动生成的示例、自测题和解析同样需要人工校对。
</details>

<details>
<summary><b>如何完全卸载或重置</b></summary>

停止服务后删除项目目录即可；你的数据全部在 `library/`（若未改 `LEAF_DATA`）。只想重置笔记时，先备份再移除 `library/leaf.db`，下次启动会重新创建空数据库。浏览器扩展在扩展管理页移除。
</details>

## 已知限制

- 仅支持 64 位 Windows 10 build 19041+ / Windows 11；本地运行时（whisper.cpp、llama.cpp）只有 x64 二进制；不提供 macOS / Linux 版本。
- 本地模型为 Whisper Base 与 Qwen3-1.7B Q8，速度和准确率有限；小语种、噪声、方言、专有名词的转录可能出错，生成内容需要核对原文。
- OCR 为等间隔抽帧，最多 36 帧，可能漏掉快速切换的文字；无法读取时长的录制文件只尝试提取前段。
- 视频链接解析依赖 yt-dlp 与站点现状，某些平台（如抖音、小红书）可能拒绝直链解析，需要插件录制或本地文件。
- 浏览器插件是未打包的开发者模式扩展，未上架 Chrome 商店；插件与桌面端通过固定端口 `18763` 和固定扩展 ID 配合。
- 联网核查只比对检索摘要，来源可能不完整或过时，不能替代查阅原始出处。
- 旧版 DOC / PPT 与受密码保护的文档需先转换；Word / PowerPoint 主要提取正文与表格，复杂公式、排版与扫描件需要校对。
- 导入后只保存提取结果与笔记，不保留上传的完整原文件；需要重新导入才能重新整理缺失原文的本地文件。
- 多份资料合并为课程时，不会自动展开整个播放列表；需要逐集提供链接或文件。
- 没有内置加密、同步或账号体系；多设备共享需要自行复制 `library/`。
- 目前没有自动安装包（MSI/EXE 安装器），通过源码 + 脚本部署；`build.ps1` 只生成轻量启动器。

## 路线图

以下为计划中的方向，**尚未实现**，按优先级可能调整：

- [ ] 一键安装包 / MSI，内置 Python 运行时与依赖自检
- [ ] 更多本地模型预设与显存 / 内存自适应选项
- [ ] 笔记导出 PDF 与复习卡片导出 Anki
- [ ] 更细粒度的 OCR 帧筛选（场景变化检测）
- [ ] 插件商店上架与可配置端口
- [ ] 可选的数据库加密或导出加密备份
- [ ] 自动更新检查（默认关闭）

## 贡献指南

欢迎提交 Issue 与 Pull Request。开始之前请阅读：

- [CONTRIBUTING.md](CONTRIBUTING.md)：开发环境、代码约定、测试与隐私红线；
- [SECURITY.md](SECURITY.md)：漏洞报告方式与安全设计；
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md) 与 Issue 模板。

测试不依赖模型文件或 API Key：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --check ui\app.js
```

CI（GitHub Actions）在 `windows-latest` 上使用 Python 3.12 与 3.14 执行语法检查与测试，使用本地模拟的 OpenAI 兼容接口，不下载大模型，不使用任何真实密钥。

## 第三方项目与致谢

本项目使用了以下开源项目与模型，完整许可证、来源与再分发说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)：

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) 与 [yt-dlp-ejs](https://github.com/yt-dlp/ejs) — 视频链接解析与网页字幕（Unlicense / MIT / ISC）
- [FFmpeg](https://ffmpeg.org/) — 音视频处理（本机下载的 imageio-ffmpeg 构建为 GPLv3）
- [whisper.cpp](https://github.com/ggml-org/whisper.cpp) 与 [Whisper](https://github.com/openai/whisper) — 本地语音识别（MIT）
- [llama.cpp](https://github.com/ggml-org/llama.cpp) — 本地大模型推理（MIT）
- [Qwen3-1.7B-GGUF](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) — 本地笔记模型（Apache-2.0）
- [Playwright](https://github.com/microsoft/playwright-python) — 浏览器自动化与独立浏览器启动（Apache-2.0）
- [pypdfium2](https://github.com/pypdfium2-team/pypdfium2)、[python-docx](https://github.com/python-openxml/python-docx)、[python-pptx](https://github.com/scanny/python-pptx) — 文档解析（BSD-3-Clause / Apache-2.0、MIT）
- [Pillow](https://python-pillow.org/) 等依赖，详见 `THIRD_PARTY_NOTICES.md`

这些组件及其许可证归各自作者所有；本项目与它们没有隶属或背书关系。

## 许可证

**本项目原创代码的许可证尚未由作者指定**，因此默认保留所有权利，不应视为已按 MIT、Apache-2.0 或其他开源许可证授权。作者可考虑在以下方案中选择（仅为建议，尚未生效）：

- **MIT**：简短、宽松，适合希望被广泛复用的个人工具；
- **Apache-2.0**：包含明确的专利授权与贡献者条款，适合希望被商业团队采用的工具。

在作者明确添加 `LICENSE` 文件之前，第三方组件仍分别遵循各自许可证；引用或再分发本项目代码前请联系仓库维护者。

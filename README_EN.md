<p align="center">
  <img src="docs/images/logo.svg" width="96" height="96" alt="VideoLeaf logo">
</p>

<h1 align="center">VideoLeaf</h1>

<p align="center">AI-powered multi-source course notes and a personal learning knowledge base for Windows</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/version-v1.4.0-6256e8">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white">
  <img alt="Platform" src="https://img.shields.io/badge/Platform-Windows%2010%2F11%20x64-0078d4">
  <img alt="License" src="https://img.shields.io/badge/license-not%20yet%20specified-lightgrey">
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#features">Features</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#troubleshooting">Troubleshooting</a> ·
  <a href="README.md">中文</a>
</p>

---

**VideoLeaf (拾页)** is a local-first study tool for Windows. Give it a video link, the lecture playing in your browser, a local audio/video file, or a PDF / Word / PowerPoint document, and it produces sectioned notes, self-test questions, spaced-repetition cards, a mind map and cited answers. Speech recognition and note generation run on your own machine by default; you can switch to an OpenAI-compatible API or a local Ollama server instead.

The current version is **v1.4.0** (see [CHANGELOG.md](CHANGELOG.md)). The full user manual is in Chinese: [使用说明.md](使用说明.md).

## Screenshots

<p align="center">
  <img src="docs/images/home.png" width="920" alt="Home: paste a video link, import files, create a course note, and browse the library">
</p>

<table>
  <tr>
    <td width="50%"><img src="docs/images/study.png" alt="Sectioned study view with learning goals and per-chapter outline"></td>
    <td width="50%"><img src="docs/images/quiz.png" alt="Closed-book quiz with reference answer and explanation"></td>
  </tr>
  <tr>
    <td align="center">Sectioned study: goals, explanations, examples and pitfalls</td>
    <td align="center">Closed-book quiz: answer first, then compare with the explanation</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/images/chapters.png" alt="Course chapter directory with reorder and restore-auto-order controls"></td>
    <td width="50%"><img src="docs/images/mindmap.png" alt="Mind map with collapsible branches and OPML export"></td>
  </tr>
  <tr>
    <td align="center">Course chapters: ordering and incremental additions</td>
    <td align="center">Mind map generated from chapter content, exportable as OPML</td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/images/review.png" width="50%" alt="Today's spaced-repetition review card">
      <br>Spaced repetition: rate a card Forgot / Remembered / Easy
    </td>
  </tr>
</table>

> The screenshots above were captured from an isolated test data directory. Course text, notes and review cards are synthetic examples generated through a local mock OpenAI-compatible server. They contain no real user data.

## Features

- **Multi-source capture**: parse video links and fetch subtitles; import local audio/video; import PDF / DOCX / PPTX / Markdown / TXT / SRT / VTT; a browser extension reads the current page's visible subtitle track or records the tab.
- **Local transcription and OCR**: Whisper.cpp with the Whisper Base multilingual model; local videos and extension recordings can be sampled into frames and OCR'd with the built-in Windows OCR engine.
- **AI notes**: local generation through llama.cpp with Qwen3-1.7B Q8 by default, or OpenAI-compatible APIs and Ollama. Notes include sectioned explanations, learning goals, summaries, examples, pitfalls and self-test questions.
- **Course notes from many sources**: links, files and text snippets merge into one course; each source is a chapter, with incremental appends, automatic ordering by lecture/part number, manual ordering, full-course reading and cross-chapter Q&A.
- **Study and review**: sectioned reading, closed-book quizzes, saved progress and weak-question tracking; cards are generated when a note completes and scheduled at 10 minutes, 1/3/7/14/30/60 days based on your rating.
- **Fact-check and mind map**: fact-check selected sentences (Bing + Wikipedia search summaries + a model assessment, with source links); build mind maps and export OPML.
- **Library**: local SQLite store; edit notes, full-text search, favorites, Markdown export and AI Q&A across a whole course.
- **Desktop integration**: a Windows launcher `VideoLeaf.exe`, a dedicated-profile browser `VideoLeafBrowser.exe`, and an unpacked Manifest V3 extension.

## Usage scenarios

| Scenario | How |
| --- | --- |
| Studying a recorded course | Paste one link per lecture or import local videos, then organize them as chapters of one course note and self-test after each section. |
| Only slides and recordings | Add PDF / PPTX / DOCX files and recordings to the same course; documents and transcription become chapters, then notes are generated for each. |
| A lecture playing in the browser | Use the extension to read the visible subtitle track; without subtitles, record the tab's audio or audio+video and upload it to the local app. |
| Exam review | Go through due cards in "Today's review", drill weak questions, and export Markdown for archiving. |
| Asking about your own material | Ask within a note (whole note or current chapter), or use "Library Q&A" over the current search/filter results. |
| Sending material to a stronger model | Switch to an OpenAI-compatible API or local Ollama in settings; subtitles, OCR text, excerpt snippets and questions are sent to the chosen service. |

## Feature support

| # | Feature | Status | Notes |
| --- | --- | --- | --- |
| 1 | Video link parsing and subtitles | ✅ Implemented | yt-dlp + ffmpeg; subject to site login, region and site changes |
| 2 | Browser extension capture | ✅ Implemented | Manifest V3 (Chrome / Edge 116+); reads visible subtitle tracks, otherwise records tab audio or audio+video |
| 3 | Local audio/video import | ✅ Implemented | Common formats; 8 GB per file |
| 4 | Local Whisper transcription | ✅ Implemented | whisper.cpp b5907 + Whisper Base multilingual model |
| 5 | Local Qwen note generation | ✅ Implemented | llama.cpp b13360 + Qwen3-1.7B Q8_0, CPU inference |
| 6 | OpenAI-compatible API and Ollama | ✅ Implemented | Non-local hosts require HTTPS; API keys are kept in process memory only |
| 7 | Key-frame extraction and OCR | ✅ Implemented | Equal-interval sampling (up to 36 frames) for local video / extension video; Windows.Media.Ocr |
| 8 | Online fact-check with sources | ✅ Implemented | On demand; searches Bing and Wikipedia summaries and cites numbered sources; needs network |
| 9 | Mind map and OPML export | ✅ Implemented | Collapsible tree generated from chapter content |
| 10 | Automatic review cards and spaced repetition | ✅ Implemented | Three ratings: forgot / remembered / easy |
| 11 | SQLite local library | ✅ Implemented | `library/leaf.db`, redirectable with `LEAF_DATA` |
| 12 | Edit, search, favorites and Markdown export | ✅ Implemented | Favorites are stored in the current browser's local storage |
| 13 | Sectioned study, quizzes, saved progress | ✅ Implemented | Answers are checked locally; you self-rate against the reference |
| 14 | Multi-source course notes | ✅ Implemented | Select several sources at creation, or append to an existing note |
| 15 | Automatic ordering and incremental updates | ✅ Implemented | Orders by lecture / part / filename numbers; duplicate sources are skipped |
| 16 | PDF, DOCX, PPTX, Markdown import | ✅ Implemented | Also TXT, SRT, VTT; 128 MB per document |
| 17 | Cross-chapter AI Q&A | ✅ Implemented | Whole note or current chapter; plus library Q&A |
| 18 | Windows launcher and browser extension | ✅ Implemented | `build.ps1` compiles `Launcher.cs` with the .NET Framework `csc`; extension is loaded unpacked |

Transcription and frame OCR require downloading the local runtime and models. "Implemented" means the feature exists in the source and is covered by corresponding tests; it does not promise identical results on every site or machine.

## Architecture

```mermaid
flowchart TD
  subgraph Client["Browser and desktop"]
    UI["ui/ local web interface"]
    EXT["extension/ Manifest V3"]
    L["Launcher.cs → VideoLeaf.exe / VideoLeafBrowser.exe"]
  end

  subgraph Local["Local service app.py (127.0.0.1:18763)"]
    API["HTTP API · Host / Origin / X-Leaf checks"]
    TASK["Task queue engine.py"]
    STUDY["study.py notes · check · mind map · review · Q&A"]
    BOOKS["books.py chapters · ordering · incremental"]
    IMP["importers.py document parsing"]
    VIS["vision.py frames + OCR"]
  end

  subgraph Runtime["Local runtime and inference"]
    YT["yt-dlp"]
    FF["FFmpeg"]
    WH["whisper.cpp + ggml-base.bin"]
    LL["llama.cpp + Qwen3-1.7B Q8"]
    EXTAPI["OpenAI-compatible API / Ollama"]
    OCR["Windows OCR"]
  end

  DB[("library/leaf.db (SQLite)")]
  FILES[("library/ derived frames and settings")]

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

- `app.py` — static files, JSON API, task status and local write-operation checks; binds `127.0.0.1` only.
- `engine.py` — SQLite schema and settings, uploads, yt-dlp download, ffmpeg conversion, Whisper transcription, llama.cpp / API inference, note and Q&A generation; temporary copies of uploaded media are removed after processing.
- `books.py` — course/chapter model, source-signature deduplication, chapter auto-ordering, whole-course reading and removal.
- `study.py` — Markdown sections, course title detection, quiz/review card sync, interval scheduling, online fact-check, mind-map data.
- `importers.py` — PDF (pypdfium2), DOCX, PPTX, Markdown/TXT/SRT/VTT extraction; OCR is attempted for PDF pages without a text layer.
- `vision.py` — frame sampling via ffmpeg, text recognition via WinRT `Windows.Media.Ocr`.
- `ui/` — plain HTML/CSS/JavaScript, no build step.
- `extension/` — Manifest V3 extension for visible subtitles, link/text submission and tab recording.

## Tech stack

| Layer | Technology |
| --- | --- |
| Local service | Python 3.11+ `http.server`, `sqlite3`, `concurrent.futures` |
| Frontend | Plain HTML / CSS / JavaScript |
| Speech recognition | whisper.cpp b5907, Whisper Base (`ggml-base.bin`) |
| Local LLM | llama.cpp b13360, Qwen3-1.7B Q8_0 (GGUF) |
| Video and links | yt-dlp 2026.12.12, yt-dlp-ejs, FFmpeg 9.0.2 (Windows build from imageio-ffmpeg 0.8.2) |
| Documents | pypdfium2, python-docx, python-pptx, lxml, Pillow |
| OCR | Windows.Media.Ocr (pywinrt) with the Windows Chinese OCR language pack |
| Browser automation | Playwright 1.66.0 + Chromium (for `VideoLeafBrowser.exe`) |
| Launcher | C# / .NET Framework 4.x (`Launcher.cs`, compiled by `csc.exe`) |
| Extension | Chrome / Edge Manifest V3 (`tabCapture`, `offscreen`, `scripting`, `storage`) |

## Quick start

**Requirements**

- Windows 10 build 19041+ or Windows 11, 64-bit
- Python 3.11 or newer (3.14 x64 is recommended; the development and verification environment used Python 3.14)
- 64-bit Chrome / Edge 116+ (needed for the extension or `VideoLeafBrowser.exe`; the local page itself works in either browser)
- Disk space: about 0.7 GB for dependencies and browser, about 2.2 GB for runtime and models, plus your notes and media
- Local models run on the CPU; no discrete GPU is needed. Windows OCR requires the Chinese OCR language feature installed

```powershell
git clone https://github.com/huanyutianshang621-create/VideoLeaf.git
cd VideoLeaf
powershell -ExecutionPolicy Bypass -File .\setup.ps1
.\start.bat
```

Or just double-click `start.bat`: on first launch it invokes `setup.ps1` to create `.venv`, install dependencies, download Playwright Chromium, runtime and models; later launches start directly. The app opens `http://127.0.0.1:18763` (preferring an Edge app window, otherwise the default browser).

### What setup.ps1 does

1. Checks 64-bit Windows and Python ≥ 3.11 (override with `-Python <path>`).
2. Creates `.venv` in the project directory and installs pinned versions from `requirements.txt`.
3. Runs `python -m playwright install chromium` for `VideoLeafBrowser.exe` (skipped when already installed).
4. Runs `python download_models.py`: installs FFmpeg, whisper.cpp, llama.cpp and the Whisper Base and Qwen3 models, verifying SHA256 for each; downloads use a `.part` suffix and can be resumed by re-running.
5. Ensures `library/` and `runtime/` exist.

Options:

```powershell
.\setup.ps1 -SkipModels      # only Python dependencies and Chromium, no 2.2 GB runtime/models
.\setup.ps1 -SkipBrowser     # skip Playwright Chromium
.\setup.ps1 -Python "C:\Path\Python314\python.exe"
```

> If PowerShell blocks the script, run `powershell -ExecutionPolicy Bypass -File .\setup.ps1` or relax the policy for the current process only: `Set-ExecutionPolicy -Scope Process Bypass`. The scripts need no administrator rights and quote paths correctly, including folders with spaces or CJK characters.

### Manual install

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe download_models.py
.\.venv\Scripts\python.exe -X utf8 app.py
```

### Build the Windows launchers

```powershell
.\build.ps1
```

Uses the .NET Framework 4.x `csc.exe` shipped with Windows to build:

- `VideoLeaf.exe` — opens the local page in an Edge app window;
- `VideoLeafBrowser.exe` — launches Chromium with the project-local `browser-profile/`, loads `extension/`, and starts `app.py --browser`.

Build outputs are local and not committed. Run `setup.ps1` first, since the launchers rely on `.venv` and `runtime/`.

## Windows installation guide

1. Install [Python 3.11 or newer](https://www.python.org/downloads/windows/) (x64), ticking **Add python.exe to PATH**. Verify with `python --version`.
2. Get the source: `git clone https://github.com/huanyutianshang621-create/VideoLeaf.git`, open PowerShell in that folder, or extract the release source archive.
3. Run `powershell -ExecutionPolicy Bypass -File .\setup.ps1` and wait for dependencies, Chromium, runtime and models to download and verify. Re-run if interrupted; finished items are skipped.
4. Verify the runtime: `.\.venv\Scripts\python.exe download_models.py --check` should print five `[ok]` lines.
5. Self-test: `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` (needs neither models nor an API key).
6. Run `start.bat` or `.\.venv\Scripts\python.exe -X utf8 app.py`, then open `http://127.0.0.1:18763`.
7. If OCR is unavailable, install the "Optical character recognition" optional feature for Chinese under Settings → Time & language → Language & region (usually already present on Chinese Windows 10/11).

## Browser extension installation

**Option A — load unpacked (Chrome / Edge)**

1. Start VideoLeaf (`start.bat`); the service listens on `127.0.0.1:18763`.
2. Open `chrome://extensions` (`edge://extensions` for Edge) and enable Developer mode.
3. Click "Load unpacked" and select the project's `extension` folder.
4. Open or refresh a video page and press `Ctrl + Shift + U`, or click "拾页 · VideoLeaf" in the extensions menu.
5. The extension tries to read the player's visible standard subtitle track. Without subtitles, the desktop app tries yt-dlp subtitles / audio, or the extension can record tab audio or audio+video.

**Option B — dedicated browser launcher**

After `build.ps1`, run `VideoLeafBrowser.exe` (or Settings → Browser extension → Open browser). It starts Chromium with a project-local `browser-profile/` and the extension loaded, separate from your everyday browser profile.

The extension requests only `activeTab`, `scripting`, `tabCapture`, `offscreen`, `storage` and `http://127.0.0.1/*`. It does not read cookies or upload to external servers. Recording is real time — keep playback at normal speed and do not seek or change the tab URL — and you should only record content you are allowed to save. Its ID is fixed by `key` in `manifest.json`; the desktop app allows that origin to call `/add`, `/upload`, `/open` and `/status` only.

## Configuration

Settings live in `library/settings.json` (`<LEAF_DATA>/settings.json` when redirected). API keys are not persisted; they are kept only in memory of the running process. Everything can also be changed under Settings (top right).

### Local mode (default)

- Transcription: `runtime/Release/whisper-cli.exe` + `runtime/base.bin` (Whisper Base, multilingual).
- Note model: `runtime/llm/llama-completion.exe` + `runtime/qwen.gguf` (Qwen3-1.7B Q8_0).
- Model name and context length are fixed in `engine.py`; generation language can be set to `auto`, `zh`, etc.
- Fully offline apart from online fact-checking, link parsing and the initial download; pre-download with `download_models.py`.

### Downloading models manually

```powershell
.\.venv\Scripts\python.exe download_models.py            # install all missing items
.\.venv\Scripts\python.exe download_models.py --check    # verify only
.\.venv\Scripts\python.exe download_models.py --only base qwen
.\.venv\Scripts\python.exe download_models.py --force    # re-download
.\.venv\Scripts\python.exe download_models.py --runtime D:\Models\VideoLeaf-runtime
```

`runtime/` layout (override the default `<project>/runtime` with `VIDEOLEAF_RUNTIME`):

| File | Source | Notes / SHA256 |
| --- | --- | --- |
| `runtime/ffmpeg.exe` | Windows build inside installed `imageio-ffmpeg==0.8.2` (FFmpeg 9.0.2 essentials) | copied then verified by `download_models.py` |
| `runtime/Release/whisper-cli.exe` and DLLs | https://github.com/ggml-org/whisper.cpp/releases/tag/b5907 (`whisper-bin-x64.zip`) | MIT |
| `runtime/llm/llama-completion.exe` and DLLs | https://github.com/ggml-org/llama.cpp/releases/tag/b13360 (`llama-b13360-bin-win-cpu-x64.zip`) | MIT |
| `runtime/base.bin` | https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin | about 148 MB |
| `runtime/qwen.gguf` | https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q8_0.gguf | about 1.83 GB |

All five SHA256 pins are verified by the script; on download failure it prints the official URL, target path and expected hash so you can fetch manually and re-run `download_models.py --check`. Runtime and model files are **not** committed to Git.

### API mode

Select API mode in Settings and fill in:

| Field | Description | Example |
| --- | --- | --- |
| Base URL | `/chat/completions` is appended automatically; do not include it yourself | `https://api.openai.com/v1` |
| Model | Any chat model the provider supports | `gpt-4o-mini` |
| API key | Kept in memory only; re-enter after restart | `sk-...` (never commit it) |
| Language / style / frame OCR | Shared with local mode | `auto` / `deep learning` / on |

Ollama example: run `ollama pull qwen3:1.7b` and make sure `ollama serve` is running, then set the base URL to `http://127.0.0.1:11434/v1`, model `qwen3:1.7b`, and leave the API key empty. Remote endpoints must use HTTPS; HTTP is allowed only for `localhost` / `127.0.0.1` / `::1`.

> In API mode, subtitles, OCR text, excerpt snippets and questions are sent to the configured service and may incur charges; fact-checking also sends the selected statement and search summaries to the chosen model. Assess privacy and cost accordingly.

### Environment variables

| Variable | Effect | Default |
| --- | --- | --- |
| `LEAF_DATA` | User data directory (SQLite, settings, derived frames) | `<project>/library` |
| `LEAF_PORT` | Local service port | `18763` |
| `LEAF_SILENT` | Set to `1` to disable console output (tests, background runs) | unset |
| `VIDEOLEAF_RUNTIME` | Local runtime and models directory | `<project>/runtime` |

## Course notes workflow

1. **Create a course**: on the home page click "新建课程笔记", enter a name, paste one link per line, pick several files and/or type a text snippet, choose to save into the new note or an existing one.
2. **Append**: open a note and click "添加资料" (top right) to append to the current course by default. Only new sources are processed; existing chapters are not regenerated. Duplicate links or identical content are skipped by source/content fingerprint.
3. **Chapters and ordering**: every source is a chapter. The chapter directory orders automatically by lecture / part / filename numbers (e.g. `P01`, `P02`, `第 1 讲`); unnumbered sources keep import order. You can also reorder manually or restore automatic ordering. Once manually ordered, new sources append at the end.
4. **Read the whole course**: "通读全篇" shows all chapters together; Markdown export includes the whole table of contents and all generated chapter content.
5. **Study within a chapter**: each chapter opens in "分节学习" with learning goals, explanations, examples, pitfalls and self-tests. A failed chapter does not block others; use the "•••" menu to regenerate, remove a chapter or delete the note.
6. **Limits**: 128 MB per document, 8 GB per audio/video file; common media formats plus PDF, DOCX, PPTX, Markdown, TXT, SRT, VTT. Word/PowerPoint extraction covers body text and tables — convert image-heavy slides to PDF; legacy DOC/PPT and password-protected files must be converted first.
7. **Q&A**: inside a note, ask over the whole note or only the current chapter; "知识库问答" in the header asks over the current search/filter results. Answers only quote the selected, limited source excerpts.

## Data storage and privacy

| Path | Contents | Committed |
| --- | --- | --- |
| `library/leaf.db` | SQLite: notes, chapters, transcripts, OCR, annotations, review state, fact-check records | No (whole `library/` ignored) |
| `library/settings.json` | Model mode, base URL, model name, language, style (no API key) | No |
| Derived files under `library/` | OCR frames, temporary upload copies while processing | No |
| `browser-profile/` | Chromium profile for the dedicated launcher (cookies, cache) | No |
| `runtime/` | Downloaded FFmpeg, whisper.cpp, llama.cpp and models | No |
| `.venv/` | Python virtual environment | No |

- **Local by default**: the server binds `127.0.0.1`; local imports need no network.
- **Write protection**: every POST requires `X-Leaf: 1` and a valid local `Origin`; the `Host` header is validated against DNS rebinding; extension origins may only call `/add`, `/upload`, `/open`, `/status`.
- **Keys stay in memory**: API keys are never written to settings, logs or the repository; re-enter after restart.
- **No cookie access**: the extension only covers the active tab, script injection, tab capture, offscreen media recording and local storage, with network access limited to `http://127.0.0.1/*`.
- **Network use**: link parsing contacts the video site; "联网核查" sends search terms to Bing and Wikipedia; API mode sends relevant content to your chosen model service; OCR is a local Windows component. There is no telemetry.
- **Not encrypted**: the note database and frames are unencrypted; restrict access to `library/` on shared PCs. Stop the service before copying `library/` as a backup.
- **Upload copies**: uploaded media copies are deleted after processing (interrupted runs may leave temp files; clean them from `library/`).
- **Release hygiene**: the repository excludes real notes, databases, imported media, browser profiles, model weights and runtime binaries; tests use temporary data directories and synthetic data; CI uses a local mock OpenAI-compatible server.

## Troubleshooting

<details>
<summary><b>setup.ps1 blocked or Python not found</b></summary>

Use `powershell -ExecutionPolicy Bypass -File .\setup.ps1`. If Python is missing from PATH, pass `.\setup.ps1 -Python "C:\full\path\python.exe"` pointing to a 64-bit Python 3.11+. Reopen the terminal after installing Python.
</details>

<details>
<summary><b>Slow, interrupted downloads or SHA256 mismatch</b></summary>

Re-run `setup.ps1` or `download_models.py`; verified files are skipped and downloads use `.part` files so a bad file is never kept. If GitHub / Hugging Face is unreachable, download manually from the official URL printed by the script to the target path and run `.\setup.ps1`'s check: `.\.venv\Scripts\python.exe download_models.py --check`.
</details>

<details>
<summary><b>"OCR language pack missing" or OCR finds no text</b></summary>

Install the "Optical character recognition" optional feature for Chinese in Windows Settings → Time & language → Language & region (usually present on Chinese Windows). Only local videos and extension video recordings are sampled for OCR; PDF pages without a text layer are also attempted. Frame OCR records the whole tab — play full screen and keep private content off screen.
</details>

<details>
<summary><b>Link parsing fails (Douyin, Xiaohongshu, etc.)</b></summary>

Parsing depends on login, region and site changes. Open the original page in the browser with the extension, confirm it plays, press `Ctrl + Shift + U` and record the tab if there are no subtitles, or import a local file you have the right to use. The project does not promise to bypass paid or protected content.
</details>

<details>
<summary><b>Transcription or generation is slow / stuck</b></summary>

Local models run on the CPU; long videos take time depending on duration, hardware and model size, and background jobs run in order. Do not start multiple instances for large batches. If a job fails, open the note to see status and error; missing source files need to be re-imported.
</details>

<details>
<summary><b>Port in use or page won't open</b></summary>

The default port is `18763`. Close the program using it or set `LEAF_PORT` (the extension always connects to 18763, so capture requires the default). Check for an old instance still running; the service can be stopped in Settings.
</details>

<details>
<summary><b>Extension does not respond / fails to load</b></summary>

Confirm the desktop app is running, the browser is Chrome / Edge 116+, the extension was loaded unpacked and refreshed on `chrome://extensions`. After reloading or changing the extension, refresh open video pages. You can also click "浏览器插件" in Settings to use `VideoLeafBrowser.exe`.
</details>

<details>
<summary><b>Local notes contain errors</b></summary>

A 1.7B local model has limited accuracy and may misunderstand, omit or invent details; fact-check results are based on search summaries only. Compare important content with the "原文" tab or switch to a stronger API model. Generated examples, quizzes and explanations need human review too.
</details>

<details>
<summary><b>How to uninstall or reset</b></summary>

Stop the service and delete the project folder; all your data lives in `library/` (unless `LEAF_DATA` was changed). To reset notes only, back up and remove `library/leaf.db`; a fresh empty database is created next launch. Remove the extension from the extensions page.
</details>

## Known limitations

- 64-bit Windows 10 build 19041+ / Windows 11 only; local runtime binaries are x64 only; no macOS or Linux builds.
- Local models are Whisper Base and Qwen3-1.7B Q8 with limited speed and accuracy; minority languages, noise, dialects and proper nouns may be transcribed or generated incorrectly — verify against the source.
- Frame OCR samples at equal intervals (at most 36 frames) and may miss fast-changing text; recordings without a readable duration only have their early part sampled.
- Link parsing depends on yt-dlp and current site behavior; some platforms (e.g. Douyin, Xiaohongshu) may refuse direct parsing and need extension recording or local files.
- The extension is unpacked developer-mode only and not on the Chrome Web Store; it pairs with the desktop app over fixed port `18763` and a fixed extension ID.
- Fact-checking only compares search summaries; sources may be incomplete or outdated and do not replace the original references.
- Legacy DOC / PPT and password-protected files must be converted first; Word / PowerPoint extraction covers body text and tables, so complex math, layout and scans need checking.
- Only extracted content and notes are stored after import; the full uploaded file is not retained, so re-importing a local file is needed to regenerate missing source text.
- Course creation does not expand an entire playlist; provide lecture links or files individually.
- No built-in encryption, sync or accounts; multi-device sharing means copying `library/` yourself.
- There is currently no installer package (MSI/EXE); deployment is source plus scripts. `build.ps1` only builds the small launchers.

## Roadmap

Planned directions, **not yet implemented**, subject to change:

- [ ] One-click installer / MSI with bundled Python runtime and dependency self-check
- [ ] More local model presets and VRAM/RAM adaptive options
- [ ] PDF note export and Anki card export
- [ ] Finer OCR frame selection (scene-change detection)
- [ ] Chrome Web Store listing and configurable port
- [ ] Optional database encryption or encrypted backups
- [ ] Optional update check (off by default)

## Contributing

Issues and Pull Requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) (Chinese), [SECURITY.md](SECURITY.md), the PR template and issue templates first. Tests need no model files or API keys:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --check ui\app.js
```

CI (GitHub Actions) runs on `windows-latest` with Python 3.12 and 3.14, syntax checks and tests against a local mock OpenAI-compatible endpoint — no large model downloads and no real keys.

## Third-party projects and acknowledgements

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for full licenses, sources and redistribution notes:

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [yt-dlp-ejs](https://github.com/yt-dlp/ejs) — link parsing and web subtitles (Unlicense / MIT / ISC)
- [FFmpeg](https://ffmpeg.org/) — media processing (the imageio-ffmpeg build downloaded locally is GPLv3)
- [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and [Whisper](https://github.com/openai/whisper) — local speech recognition (MIT)
- [llama.cpp](https://github.com/ggml-org/llama.cpp) — local LLM inference (MIT)
- [Qwen3-1.7B-GGUF](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) — local note model (Apache-2.0)
- [Playwright](https://github.com/microsoft/playwright-python) — browser automation and dedicated browser launcher (Apache-2.0)
- [pypdfium2](https://github.com/pypdfium2-team/pypdfium2), [python-docx](https://github.com/python-openxml/python-docx), [python-pptx](https://github.com/scanny/python-pptx) — document parsing
- [Pillow](https://python-pillow.org/) and other dependencies, listed in `THIRD_PARTY_NOTICES.md`

All third-party components and licenses belong to their respective authors; this project is not affiliated with or endorsed by them.

## License

**The license for this project's original code has not been chosen by the author yet**, so all rights are reserved by default and it must not be treated as MIT, Apache-2.0 or any other open-source license. The author may consider (suggestion only, not in effect):

- **MIT** — short and permissive, good for broad reuse of a personal tool;
- **Apache-2.0** — includes an explicit patent grant and contributor terms, good if commercial teams should adopt it.

Until the author adds a `LICENSE` file, third-party components remain under their own licenses; contact the maintainer before reusing or redistributing this project's code.

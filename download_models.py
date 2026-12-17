#!/usr/bin/env python3
"""Download the local AI runtime and models required by VideoLeaf.

Everything is installed under ``<repo>/runtime`` (override with --runtime or
the VIDEOLEAF_RUNTIME environment variable):

    runtime/ffmpeg.exe            copied from the pinned imageio-ffmpeg wheel
    runtime/base.bin              ggml-base.bin (whisper.cpp)
    runtime/qwen.gguf             Qwen3-1.7B-Q8_0.gguf (llama.cpp)
    runtime/Release/...           whisper.cpp b5907 Windows x64 binaries
    runtime/llm/...               llama.cpp b13360 Windows x64 CPU binaries

Every artefact is checked against a SHA-256 digest from PINS below.  Downloads
go to a temporary ``.part`` file first and are only moved into place after the
digest matches, so an interrupted run can always be retried safely.

Usage:
    python download_models.py                 # install everything missing
    python download_models.py --check         # verify existing files only
    python download_models.py --only base qwen
    python download_models.py --force         # re-download everything
    python download_models.py --keep-archives # keep the zips in runtime/.cache
"""
from __future__ import annotations

import argparse
import hashlib
import http.client
import os
import re
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_RUNTIME = Path(os.environ.get("VIDEOLEAF_RUNTIME", ROOT / "runtime"))
CHUNK = 1024 * 1024

# Pinned artefacts.  Update the digest and the release/tag together when
# bumping a runtime: whisper.cpp b5907, llama.cpp b13360, imageio-ffmpeg 0.8.2.
PINS = {
    "ffmpeg": {
        "kind": "fmpeg",
        "dest": "ffmpeg.exe",
        "sha256": "3256173f3f8bffd7df12227c68adf68025edb1832273a9530688a7bb1ed8edec",
        "size": 105423872,
        "title": "FFmpeg 9.0.2 (from the pinned imageio-ffmpeg 0.8.2 wheel)",
    },
    "whisper": {
        "kind": "zip",
        "url": "https://github.com/ggml-org/whisper.cpp/releases/download/b5907/whisper-bin-x64.zip",
        "sha256": "ecca07b277d943e9b9f4712856a144b857271a6b333104e511e1988e80db582b",
        "size": 9168428,
        "extract_to": ".",
        "required": ["Release/whisper-cli.exe", "Release/whisper.dll"],
        "title": "whisper.cpp b5907 Windows x64 binaries",
    },
    "llama": {
        "kind": "zip",
        "url": "https://github.com/ggml-org/llama.cpp/releases/download/b13360/llama-b13360-bin-win-cpu-x64.zip",
        "sha256": "7a730936b8d45c2762b2a62f9028d51c6a5c26ecaf5784869d76fd3b2319d2dd",
        "size": 27349942,
        "extract_to": "llm",
        "required": ["llama-completion.exe", "llama.dll"],
        "title": "llama.cpp b13360 Windows x64 CPU binaries",
    },
    "base": {
        "kind": "file",
        "url": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin",
        "sha256": "60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe",
        "size": 147951465,
        "dest": "base.bin",
        "title": "Whisper base (ggml-base.bin, ~148 MB)",
    },
    "qwen": {
        "kind": "file",
        "url": "https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q8_0.gguf",
        "sha256": "061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a",
        "size": 1834426016,
        "dest": "qwen.gguf",
        "title": "Qwen3-1.7B Q8_0 (llama.cpp GGUF, ~1.83 GB)",
    },
}
ORDER = ["ffmpeg", "whisper", "llama", "base", "qwen"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def human(n: int) -> str:
    value = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{value:.1f} GB"


def verify(runtime: Path, key: str, quiet: bool = False) -> bool:
    spec = PINS[key]
    if spec["kind"] == "zip":
        target = runtime / spec["extract_to"]
        ok = all((target / rel).is_file() for rel in spec["required"])
        if ok and not quiet:
            print(f"[ok]   {key}: {spec['title']} present")
        elif not ok and not quiet:
            print(f"[miss] {key}: {spec['title']} not extracted")
        return ok
    path = runtime / spec["dest"]
    if not path.is_file():
        if not quiet:
            print(f"[miss] {key}: {path} not found")
        return False
    digest = sha256_file(path)
    if digest != spec["sha256"]:
        if not quiet:
            print(f"[bad]  {key}: {path} sha256 mismatch")
        return False
    if not quiet:
        print(f"[ok]   {key}: {spec['title']}")
    return True


def _copy_ffmpeg(runtime: Path, force: bool) -> None:
    dest = runtime / "ffmpeg.exe"
    try:
        import imageio_ffmpeg
    except ImportError:
        raise SystemExit(
            "imageio-ffmpeg is not installed. Run setup.ps1 (or "
            "`pip install -r requirements.txt`) first, then re-run this script."
        )
    source = Path(imageio_ffmpeg.get_ffmpeg_exe())
    digest = sha256_file(source)
    expected = PINS["ffmpeg"]["sha256"]
    if digest != expected:
        raise SystemExit(
            "The FFmpeg binary bundled with imageio-ffmpeg does not match the "
            "pinned SHA-256.\n"
            f"  got:      {digest}\n"
            f"  expected: {expected}\n"
            "Install the pinned version from requirements.txt (imageio-ffmpeg==0.8.2) "
            "or update PINS['ffmpeg'] if you intend to upgrade."
        )
    if dest.exists() and not force and sha256_file(dest) == expected:
        print(f"[skip] ffmpeg: {dest} already verified")
        return
    runtime.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".exe.part")
    shutil.copyfile(source, tmp)
    if sha256_file(tmp) != expected:
        tmp.unlink(missing_ok=True)
        raise SystemExit("copy of ffmpeg failed SHA-256 verification")
    os.replace(tmp, dest)
    print(f"[ok]   ffmpeg: installed {dest}")


def _download(
    url: str,
    dest: Path,
    expected_sha: str,
    expected_size: int | None,
    attempts: int = 5,
) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        offset = part.stat().st_size if part.is_file() else 0
        if expected_size and offset >= expected_size:
            part.unlink()
            offset = 0
        headers = {
            "User-Agent": "VideoLeaf-model-installer/1.4",
            "Accept-Encoding": "identity",
        }
        if offset:
            headers["Range"] = f"bytes={offset}-"
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                status = getattr(response, "status", 200)
                if offset and status == 206:
                    content_range = response.headers.get("Content-Range", "")
                    match = re.match(r"bytes (\d+)-", content_range)
                    if not match or int(match.group(1)) != offset:
                        raise RuntimeError(
                            f"server returned an unexpected Content-Range: {content_range!r}"
                        )
                    mode = "ab"
                    total = expected_size or offset + int(
                        response.headers.get("Content-Length") or 0
                    )
                else:
                    # Server ignored Range (or this is a fresh download): start over.
                    mode = "wb"
                    total = expected_size or int(response.headers.get("Content-Length") or 0)
                if expected_size and total and total != expected_size:
                    raise RuntimeError(
                        f"unexpected size for {url}: {total} (expected {expected_size})"
                    )
                done = offset if mode == "ab" else 0
                started = time.time()
                last = -1
                with part.open(mode) as out:
                    while True:
                        block = response.read(CHUNK)
                        if not block:
                            break
                        out.write(block)
                        done += len(block)
                        if total:
                            pct = done * 100 // total
                            if pct != last and (pct // 5 != last // 5 or done == total):
                                last = pct
                                speed = done / max(time.time() - started, 0.1)
                                print(
                                    f"       {pct:3d}%  {human(done)} / {human(total)}"
                                    f"  ({human(int(speed))}/s)",
                                    flush=True,
                                )
            size = part.stat().st_size
            if expected_size and size != expected_size:
                raise RuntimeError(
                    f"incomplete download for {url}: {size} of {expected_size} bytes"
                )
            got = sha256_file(part)
            if got != expected_sha:
                part.unlink(missing_ok=True)
                raise RuntimeError(
                    f"SHA-256 mismatch for {url}\n  got:      {got}\n  expected: {expected_sha}"
                )
            os.replace(part, dest)
            return
        except (
            urllib.error.URLError,
            http.client.HTTPException,
            OSError,
            RuntimeError,
        ) as exc:
            last_error = exc
            if attempt < attempts:
                wait = min(2 ** attempt, 15)
                kept = part.stat().st_size if part.is_file() else 0
                print(
                    f"[retry] {dest.name}: {exc}; keeping {human(kept)} and resuming in {wait}s "
                    f"(attempt {attempt}/{attempts})",
                    flush=True,
                )
                time.sleep(wait)
    raise SystemExit(
        f"Download failed after {attempts} attempts: {last_error}\n"
        f"You can download it manually with a browser:\n  {url}\n"
        f"and save it as: {dest}\n"
        f"Expected SHA-256: {expected_sha}\n"
        f"A partial download may be kept at: {part}; re-run this script to resume."
    )


def _extract_zip(archive: Path, target: Path, required: list[str]) -> None:
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zf:
        for member in zf.infolist():
            name = member.filename.replace("\\", "/")
            if member.is_dir():
                continue
            parts = name.split("/")
            if name.startswith("/") or ".." in parts or ":" in parts[0] or not name:
                raise SystemExit(f"refusing to extract unsafe zip member: {member.filename}")
            destination = target.joinpath(*parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member) as src, destination.open("wb") as dst:
                shutil.copyfileobj(src, dst, CHUNK)
    missing = [rel for rel in required if not (target / rel).is_file()]
    if missing:
        raise SystemExit(f"archive did not contain expected files: {', '.join(missing)}")


def install(runtime: Path, key: str, force: bool) -> None:
    spec = PINS[key]
    if spec["kind"] == "fmpeg":
        _copy_ffmpeg(runtime, force)
        return
    runtime.mkdir(parents=True, exist_ok=True)
    cache = runtime / ".cache"
    if spec["kind"] == "zip":
        target = runtime / spec["extract_to"]
        if verify(runtime, key, quiet=True) and not force:
            print(f"[skip] {key}: {spec['title']} already present")
            return
        archive = cache / Path(spec["url"]).name
        cached_ok = archive.is_file() and sha256_file(archive) == spec["sha256"]
        if not cached_ok:
            if archive.is_file():
                archive.unlink()
            print(f"[dl]   {key}: {spec['title']} ({human(spec['size'])})")
            _download(spec["url"], archive, spec["sha256"], spec["size"])
        else:
            print(f"[reuse] {key}: verified cached archive {archive.name}")
        _extract_zip(archive, target, spec["required"])
        print(f"[ok]   {key}: extracted to {target}")
    else:
        destination = runtime / spec["dest"]
        if destination.is_file() and sha256_file(destination) == spec["sha256"] and not force:
            print(f"[skip] {key}: {destination} already verified")
            return
        if destination.is_file() and not force:
            raise SystemExit(
                f"{destination} exists but does not match the pinned SHA-256.\n"
                "Move it away or re-run with --force to replace it."
            )
        if destination.exists():
            destination.unlink()
        print(f"[dl]   {key}: {spec['title']} ({human(spec['size'])})")
        _download(spec["url"], destination, spec["sha256"], spec["size"])
        print(f"[ok]   {key}: installed {destination}")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runtime", type=Path, default=DEFAULT_RUNTIME, help="runtime directory (default: <repo>/runtime)")
    parser.add_argument("--only", nargs="+", choices=ORDER, help="install only the named components")
    parser.add_argument("--force", action="store_true", help="re-download/re-install even when already valid")
    parser.add_argument("--check", action="store_true", help="verify existing files, do not download")
    parser.add_argument("--keep-archives", action="store_true", help="keep downloaded zip files in runtime/.cache")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    runtime: Path = args.runtime.resolve()
    keys = args.only or ORDER
    print(f"VideoLeaf runtime directory: {runtime}")
    if args.check:
        ok = all(verify(runtime, key) for key in keys)
        print("All selected components verified." if ok else "Some components are missing or invalid.")
        return 0 if ok else 1
    failures = []
    for key in keys:
        try:
            install(runtime, key, args.force)
        except SystemExit as exc:
            print(str(exc), file=sys.stderr)
            failures.append(key)
    for key in keys:
        if not verify(runtime, key, quiet=key in failures):
            if key not in failures:
                failures.append(key)
    if not args.keep_archives:
        cache = runtime / ".cache"
        if cache.is_dir():
            for item in cache.glob("*.zip"):
                item.unlink(missing_ok=True)
            try:
                cache.rmdir()
            except OSError:
                pass
    if failures:
        print("\nFAILED: " + ", ".join(failures), file=sys.stderr)
        print("Re-run this script to retry, or download the files manually (see README).", file=sys.stderr)
        return 1
    print("\nRuntime is ready. Start VideoLeaf with start.bat (or run app.py).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

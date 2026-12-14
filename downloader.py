#!/usr/bin/env python3
"""Professional CLI for downloading MP4/MP3 at a chosen quality.

Created by Thilina Sakalasooriya
https://github.com/Thilina-Sakalasooriya/Any-Audio-Video-Downloader
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Sequence, TypeVar

# Ensure local imports work when launched from another directory (e.g. shortcut/double-click).
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

APP_NAME = "Any Audio/Video Downloader"
CREATOR = "Thilina Sakalasooriya"
GITHUB_URL = "https://github.com/Thilina-Sakalasooriya/Any-Audio-Video-Downloader"
REQUIRED_PACKAGES = ("yt-dlp>=2025.1.1", "imageio-ffmpeg>=0.5.1")

T = TypeVar("T")

MP4_QUALITIES = ("best", "2160", "1440", "1080", "720", "480", "360")
MP3_QUALITIES = ("320", "256", "192", "128")


def _in_venv() -> bool:
    return sys.prefix != getattr(sys, "base_prefix", sys.prefix)


def _module_available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def ensure_dependencies() -> None:
    """Install required dependencies automatically when missing.

    Runs pip with the current Python interpreter so it works on any Windows setup
    where Python is available. If packages are already present, this is a no-op.
    """
    missing = []
    if not _module_available("yt_dlp"):
        missing.append(REQUIRED_PACKAGES[0])
    if not _module_available("imageio_ffmpeg"):
        missing.append(REQUIRED_PACKAGES[1])
    if not missing:
        return

    # Import UI lazily-safe: fall back to plain prints if term_ui isn't importable yet.
    try:
        import term_ui as ui  # type: ignore

        ui.section("Dependency setup")
        ui.warn("Missing required packages: " + ", ".join(missing))
        ui.info("Installing dependencies automatically (one-time setup)...")
        spinner_ctx = ui.Spinner("Installing requirements")
    except Exception:
        ui = None  # type: ignore
        print("Missing required packages. Installing automatically...")
        spinner_ctx = None

    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", *missing]
    # Avoid --user inside a virtual environment.
    if not _in_venv():
        cmd.insert(4, "--user")

    try:
        if spinner_ctx is not None:
            with spinner_ctx:
                result = subprocess.run(cmd, capture_output=True, text=True)
        else:
            result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            # Retry without --user as a fallback (some environments disallow it).
            fallback = [sys.executable, "-m", "pip", "install", "--upgrade", *missing]
            result2 = subprocess.run(fallback, capture_output=True, text=True)
            if result2.returncode != 0:
                details = (result2.stderr or result2.stdout or result.stderr or result.stdout or "").strip()
                msg = (
                    "Automatic dependency installation failed.\n"
                    f"Please run manually:\n  {sys.executable} -m pip install -r requirements.txt\n"
                )
                if details:
                    msg += "\nDetails:\n" + details[-1200:]
                raise RuntimeError(msg)
    except FileNotFoundError as exc:
        raise RuntimeError(
            "Python/pip was not found. Install Python 3.9+ from python.org and make sure it's added to PATH."
        ) from exc

    # Refresh import machinery after install.
    importlib.invalidate_caches()
    still_missing = [p for mod, p in (("yt_dlp", REQUIRED_PACKAGES[0]), ("imageio_ffmpeg", REQUIRED_PACKAGES[1])) if not _module_available(mod)]
    if still_missing:
        raise RuntimeError(
            "Dependencies were installed but could not be imported in this session.\n"
            "Please close this window and run the downloader again."
        )

    if ui is not None:
        ui.ok("Dependencies are ready.")


def _load_runtime():
    """Import runtime deps after ensuring they're installed."""
    try:
        from yt_dlp import DownloadError, YoutubeDL  # type: ignore
    except Exception as exc:
        raise RuntimeError("Missing dependency 'yt-dlp'. Run: pip install -r requirements.txt") from exc
    import term_ui as ui  # local module

    return YoutubeDL, DownloadError, ui


def get_downloads_base() -> Path:
    """Return the user's Downloads folder (Windows-friendly) with a safe fallback."""
    candidates: list[Path] = []

    # Windows known folder via registry (handles redirected/localized Downloads).
    if os.name == "nt":
        try:
            import winreg  # type: ignore

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as key:
                value, _ = winreg.QueryValueEx(key, "{374DE290-123F-4565-9164-39C4925E467B}")
                expanded = os.path.expandvars(str(value)).strip()
                if expanded:
                    candidates.append(Path(expanded))
        except Exception:
            pass

    home = Path.home()
    candidates.append(home / "Downloads")
    user_profile = os.environ.get("USERPROFILE")
    if user_profile:
        candidates.append(Path(user_profile) / "Downloads")
    candidates.append(home)

    for base in candidates:
        try:
            if base.exists():
                return base
            if base.parent.exists():
                return base
        except Exception:
            continue
    return home


def get_media_root() -> Path:
    """Root folder: <Downloads>/AUDIO-VIDEO-DOWNLOAD with required subfolders."""
    root = get_downloads_base() / "AUDIO-VIDEO-DOWNLOAD"
    audio_dir = root / "_audio"
    video_dir = root / "_video"
    root.mkdir(parents=True, exist_ok=True)
    audio_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)
    return root


def get_media_dir(fmt: str) -> Path:
    """Return format-specific folder and ensure both _audio/_video exist."""
    root = get_media_root()
    audio_dir = root / "_audio"
    video_dir = root / "_video"
    audio_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)
    return audio_dir if fmt == "mp3" else video_dir


def find_ffmpeg() -> str | None:
    """Prefer the FFmpeg bundled by imageio-ffmpeg, then system FFmpeg."""
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


def mp4_selector(quality: str) -> str:
    if quality == "best":
        return "bv*+ba/best"
    return (
        f"bv*[height<={quality}]+ba/"
        f"best[height<={quality}]/"
        f"bv*[height<={quality}][ext=mp4]+ba[ext=m4a]/"
        f"best[height<={quality}][ext=mp4]/"
        "best"
    )


def build_options(
    fmt: str,
    quality: str,
    output: str,
    ffmpeg: str | None,
    *,
    noplaylist: bool = True,
    enable_file_urls: bool = False,
    progress: object | None = None,
) -> dict:
    options: dict = {
        "outtmpl": os.path.join(output, "%(title).200B [%(id)s].%(ext)s"),
        "noplaylist": noplaylist,
        "enable_file_urls": enable_file_urls,
        "continuedl": True,
        "concurrent_fragment_downloads": 4,
        "retries": 3,
        "fragment_retries": 3,
        "quiet": progress is not None,
        "no_warnings": progress is None,
        "restrictfilenames": False,
        "windowsfilenames": True,
    }

    if progress is not None:
        options.update(
            {
                "noprogress": True,
                "progress_hooks": [progress.hook],  # type: ignore[attr-defined]
                "postprocessor_hooks": [progress.postprocessor_hook],  # type: ignore[attr-defined]
                "logger": progress_logger(progress),
            }
        )

    if ffmpeg:
        options["ffmpeg_location"] = ffmpeg

    if fmt == "mp4":
        options.update(
            {
                "format": mp4_selector(quality),
                "merge_output_format": "mp4",
            }
        )
    else:
        options.update(
            {
                "format": "bestaudio/best",
                "writethumbnail": True,
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": quality,
                    },
                    {"key": "FFmpegMetadata", "add_metadata": True},
                    {"key": "EmbedThumbnail"},
                ],
            }
        )

    return options


def progress_logger(progress: object):
    # Imported lazily to avoid hard dependency before install.
    import term_ui as ui

    return ui.YtDlpLogger(progress)  # type: ignore[arg-type]


def ask_choice(ui, prompt: str, choices: Sequence[T], label: Callable[[T], str], default: int = 1) -> T:
    ui.line(f"\n  {ui.paint(prompt, ui.BRIGHT_CYAN, ui.BOLD)}")
    for index, choice in enumerate(choices, 1):
        marker = ui.paint(" (default)", ui.DIM) if index == default else ""
        number = ui.paint(f"[{index}]", ui.BRIGHT_YELLOW, ui.BOLD)
        ui.line(f"    {number} {label(choice)}{marker}")

    raw = ui.ask(f"Select 1-{len(choices)} (Enter for default)").strip()
    if not raw:
        index = default
    elif raw.isdigit() and 1 <= int(raw) <= len(choices):
        index = int(raw)
    else:
        ui.warn("Invalid selection; using the default.")
        index = default
    return choices[index - 1]


def normalize_quality(fmt: str, quality: str | None) -> str:
    allowed = MP4_QUALITIES if fmt == "mp4" else MP3_QUALITIES
    if not quality:
        return allowed[0]

    normalized = quality.lower().strip().removesuffix("p")
    if normalized in allowed:
        return normalized

    raise ValueError(
        f"Invalid quality {quality!r} for {fmt}. Choose from: {', '.join(allowed)}"
    )


def list_formats(
    ui,
    YoutubeDL,
    url: str,
    ffmpeg: str | None,
    *,
    enable_file_urls: bool = False,
) -> int:
    options: dict = {
        "skip_download": True,
        "quiet": True,
        "enable_file_urls": enable_file_urls,
    }
    if ffmpeg:
        options["ffmpeg_location"] = ffmpeg

    try:
        with YoutubeDL(options) as ydl:
            with ui.Spinner("Reading available formats"):
                info = ydl.extract_info(url, download=False)
            if info:
                ui.section(f"Available formats for {info.get('id', 'this item')}")
                ydl.list_formats(info)
    except Exception as exc:
        ui.fail(f"Could not list formats: {exc}")
        return 1
    return 0


def print_summary(ui, fmt: str, quality: str, output_dir: Path) -> None:
    ui.section("Download settings")
    ui.info(f"App:     {APP_NAME}")
    ui.info(f"Creator: {CREATOR}")
    ui.info(f"Format:  {fmt.upper()}")
    ui.info(f"Quality: {quality_label(fmt, quality)}")
    ui.info(f"Output:  {output_dir}")
    ui.line()


def quality_label(fmt: str, choice: str) -> str:
    if fmt == "mp4":
        return "Best available" if choice == "best" else f"{choice}p (or best below)"
    return f"{choice} kbps"


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="any-audio-video-downloader",
        description=(
            f"{APP_NAME} — download audio/video in high quality.\n"
            f"Created by {CREATOR} ({GITHUB_URL})"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("url", nargs="?", help="URL to download (prompts if omitted)")
    parser.add_argument("-f", "--format", choices=("mp4", "mp3"), help="output format")
    parser.add_argument(
        "-q",
        "--quality",
        help="mp4: best/2160/1440/1080/720/480/360; mp3: 320/256/192/128",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="custom output directory (default: Downloads/AUDIO-VIDEO-DOWNLOAD/_video or _audio)",
    )
    parser.add_argument("--list", action="store_true", help="list available formats and exit")
    parser.add_argument("--playlist", action="store_true", help="download the whole playlist")
    parser.add_argument(
        "--enable-file-urls",
        action="store_true",
        help="allow local file:// URLs (off by default for safety)",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    # Make console title nicer on Windows.
    if os.name == "nt":
        try:
            os.system(f"title {APP_NAME} - {CREATOR}")
        except Exception:
            pass

    # Ensure deps first (before importing yt_dlp/term_ui styling expectations).
    try:
        ensure_dependencies()
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    YoutubeDL, DownloadError, ui = _load_runtime()

    ui.banner()
    ui.startup_animation()

    args = parse_args(argv)

    url = (args.url or ui.ask("Paste media URL")).strip()
    if not url:
        ui.fail("No URL provided.")
        return 1

    with ui.Spinner("Locating FFmpeg"):
        ffmpeg = find_ffmpeg()
    if not ffmpeg:
        ui.fail("FFmpeg was not found. Install it or run: pip install imageio-ffmpeg")
        return 1
    ui.ok("FFmpeg ready.")

    if args.list:
        return list_formats(ui, YoutubeDL, url, ffmpeg, enable_file_urls=args.enable_file_urls)

    fmt = args.format or ask_choice(
        ui,
        "Choose output format:",
        ("mp4", "mp3"),
        lambda item: "MP4  (Video)" if item == "mp4" else "MP3  (Audio)",
    )
    allowed = MP4_QUALITIES if fmt == "mp4" else MP3_QUALITIES

    try:
        quality = normalize_quality(fmt, args.quality) if args.quality else ask_choice(
            ui, "Choose quality:", allowed, lambda c: quality_label(fmt, c)
        )
    except ValueError as exc:
        ui.fail(str(exc))
        return 1

    if args.output:
        output_dir = Path(args.output).expanduser().resolve()
        output_dir.mkdir(parents=True, exist_ok=True)
    else:
        output_dir = get_media_dir(fmt)

    print_summary(ui, fmt, quality, output_dir)

    progress = ui.LiveProgress()
    options = build_options(
        fmt,
        quality,
        str(output_dir),
        ffmpeg,
        noplaylist=not args.playlist,
        enable_file_urls=args.enable_file_urls,
        progress=progress,
    )

    target = ui.paint(fmt.upper(), ui.BOLD, ui.BRIGHT_MAGENTA)
    ui.line(f"  {ui.paint('Starting download', ui.BRIGHT_GREEN, ui.BOLD)} {ui.DIM}•{ui.RESET} {target} ({quality_label(fmt, quality)})")
    ui.line(f"  {ui.paint('Source:', ui.DIM)} {url}")
    ui.line()

    progress.start()
    try:
        with YoutubeDL(options) as ydl:
            ydl.download([url])
    except DownloadError as exc:
        progress.stop()
        ui.fail(f"Download failed: {exc}")
        return 1
    except KeyboardInterrupt:
        progress.stop()
        ui.warn("Cancelled by user.")
        return 130
    except Exception as exc:
        progress.stop()
        ui.fail(f"Unexpected error: {exc}")
        return 1
    finally:
        # stop() is safe to call again
        try:
            progress.stop()
        except Exception:
            pass

    ui.line()
    ui.ok("Download completed successfully.")
    ui.info(f"Saved to: {output_dir}")
    ui.line(f"  {ui.paint('Thank you for using ' + APP_NAME + '!', ui.BRIGHT_CYAN, ui.BOLD)}")
    ui.line(f"  {ui.paint('Created by ' + CREATOR, ui.DIM)}")
    ui.line(f"  {ui.paint(GITHUB_URL, ui.DIM)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


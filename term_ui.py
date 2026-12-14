"""Small dependency-free terminal UI helpers: colors, spinners, live progress."""

from __future__ import annotations

import os
import shutil
import sys
import threading
import time
from typing import Any

# ANSI styles
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"
BRIGHT_CYAN = "\033[96m"
BRIGHT_MAGENTA = "\033[95m"
BRIGHT_GREEN = "\033[92m"
BRIGHT_YELLOW = "\033[93m"
BRIGHT_BLUE = "\033[94m"


def _enable_windows_ansi() -> None:
    """Turn on virtual terminal processing for stdout/stderr on Windows."""
    if os.name != "nt":
        return
    # Enable UTF-8 output on modern Windows terminals when possible.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        for handle_id in (-11, -12):  # STD_OUTPUT_HANDLE, STD_ERROR_HANDLE
            handle = kernel32.GetStdHandle(handle_id)
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                # ENABLE_VIRTUAL_TERMINAL_PROCESSING | DISABLE_NEWLINE_AUTO_RETURN off
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


_enable_windows_ansi()


def _flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() not in ("", "0", "false", "no", "off")


FORCE_COLOR = _flag("FORCE_COLOR")
NO_COLOR = "NO_COLOR" in os.environ
_INTERACTIVE = sys.stdout.isatty() or FORCE_COLOR
COLOR = _INTERACTIVE and (FORCE_COLOR or not NO_COLOR)
ANIMATE = _INTERACTIVE

def _safe(value: str) -> str:
    """Replace characters the current console encoding cannot display."""
    encoding = sys.stdout.encoding or "utf-8"
    try:
        value.encode(encoding)
        return value
    except (UnicodeEncodeError, LookupError):
        return value.encode(encoding, errors="replace").decode(encoding, errors="replace")


def _supports(value: str) -> bool:
    encoding = sys.stdout.encoding or "utf-8"
    try:
        value.encode(encoding)
        return True
    except (UnicodeEncodeError, LookupError):
        return False


UNICODE = _supports("⠋█✓╭─╮│◆")
SPINNER = ("⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏") if UNICODE else ("|", "/", "-", "\\")
DOTS = ("⣾", "⣽", "⣻", "⢿", "⡿", "⣟", "⣯", "⣷") if UNICODE else SPINNER
CHECK = "✓" if UNICODE else ">"
CROSS = "✗" if UNICODE else "x"
ARROW = "➜" if UNICODE else ">"
DIAMOND = "◆" if UNICODE else "*"
BAR_FULL = "█" if UNICODE else "#"
BAR_EMPTY = "░" if UNICODE else "-"
CORNERS = ("╭", "╮", "╰", "╯", "─", "│") if UNICODE else ("+", "+", "+", "+", "-", "|")
CLEAR = "\r\033[2K"


def paint(text: object, *styles: str) -> str:
    """Wrap text in ANSI styles when color output is available."""
    value = _safe(str(text))
    if not COLOR or not styles:
        return value
    return "".join(styles) + value + RESET


def line(text: object = "", *styles: str) -> None:
    print(paint(text, *styles), flush=True)


def ok(message: object) -> None:
    line(f"  {paint(CHECK, GREEN, BOLD)} {message}", GREEN)


def warn(message: object) -> None:
    line(f"  {paint('!', YELLOW, BOLD)} {message}", YELLOW)


def fail(message: object) -> None:
    print(f"  {paint(CROSS, RED, BOLD)} {paint(message, RED)}", file=sys.stderr, flush=True)


def info(message: object) -> None:
    line(f"  {paint(ARROW, CYAN, BOLD)} {message}")


def section(title: object) -> None:
    line()
    line(f"  {DIAMOND} {title}", BRIGHT_CYAN, BOLD)


def ask(prompt: object) -> str:
    return input(f"  {paint(ARROW, CYAN, BOLD)} {paint(prompt, CYAN, BOLD)}: ")


def _sleep(seconds: float) -> None:
    if ANIMATE:
        time.sleep(seconds)


def _typewrite(text: str, *, delay: float = 0.012, style: tuple[str, ...] = (DIM,)) -> None:
    if ANIMATE:
        for char in text:
            sys.stdout.write(paint(char, *style))
            sys.stdout.flush()
            time.sleep(delay)
        sys.stdout.write("\n")
        sys.stdout.flush()
    else:
        line(text, *style)


def _gradient_text(text: str) -> str:
    if not COLOR:
        return _safe(text)
    palette = [BRIGHT_CYAN, CYAN, BRIGHT_BLUE, BLUE, MAGENTA, BRIGHT_MAGENTA]
    out = []
    for i, ch in enumerate(text):
        if ch == " ":
            out.append(ch)
        else:
            out.append(paint(ch, palette[i % len(palette)], BOLD))
    return "".join(out)


def banner() -> None:
    """Print a professional animated banner with creator credit."""
    title = "ANY AUDIO / VIDEO DOWNLOADER"
    subtitle = "Fast  •  Clean  •  High Quality"
    creator = "Created by Thilina Sakalasooriya"
    github = "github.com/Thilina-Sakalasooriya/Any-Audio-Video-Downloader"

    width = max(len(title), len(subtitle), len(creator), len(github)) + 8
    tl, tr, bl, br, hz, vt = CORNERS
    inner = width

    def row(content: str, visible_len: int, *, style: tuple[str, ...] = (), center: bool = True) -> str:
        pad = inner - visible_len
        left = pad // 2 if center else 2
        right = pad - left
        body = (" " * left) + content + (" " * right)
        return f"  {paint(vt, CYAN)}{body}{paint(vt, CYAN)}"

    top = f"  {paint(tl + hz * inner + tr, CYAN)}"
    bottom = f"  {paint(bl + hz * inner + br, CYAN)}"
    empty = row("", 0)

    if ANIMATE:
        # Simple reveal animation
        for _ in range(2):
            sys.stdout.write(CLEAR + f"  {paint(DIAMOND + ' Launching downloader...', BRIGHT_CYAN, BOLD)}")
            sys.stdout.flush()
            time.sleep(0.12)
            sys.stdout.write(CLEAR + f"  {paint(DIAMOND + ' Launching downloader   ', CYAN, BOLD)}")
            sys.stdout.flush()
            time.sleep(0.12)
        sys.stdout.write(CLEAR)
        sys.stdout.flush()

    line()
    line(top)
    line(empty)
    line(row(_gradient_text(title), len(title)))
    line(row(paint(subtitle, DIM, WHITE), len(subtitle)))
    line(empty)
    line(row(paint(creator, BRIGHT_YELLOW, BOLD), len(creator)))
    line(row(paint(github, DIM), len(github)))
    line(empty)
    line(bottom)

    sys.stdout.write("  ")
    _typewrite("Ready to download your media with style.", delay=0.01, style=(DIM,))
    line()


def startup_animation() -> None:
    """Short animated startup sequence for a polished feel."""
    if not ANIMATE:
        return
    steps = [
        ("Initializing engine", BRIGHT_CYAN),
        ("Checking components", BRIGHT_BLUE),
        ("Preparing workspace", BRIGHT_MAGENTA),
    ]
    for text, color in steps:
        for frame in SPINNER[:6]:
            sys.stdout.write(f"{CLEAR}  {paint(frame, color, BOLD)} {paint(text + '...', color)}")
            sys.stdout.flush()
            time.sleep(0.045)
        sys.stdout.write(f"{CLEAR}  {paint(CHECK, GREEN, BOLD)} {paint(text, GREEN)}\n")
        sys.stdout.flush()
        time.sleep(0.05)
    line()

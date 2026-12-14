# Any Audio/Video Downloader

<p align="center">
  <b>A professional, Windows-friendly CLI tool for downloading audio and video in high quality.</b><br/>
  <sub>Created by <b>Thilina Sakalasooriya</b></sub>
</p>

<p align="center">
  <a href="https://github.com/Thilina-Sakalasooriya/Any-Audio-Video-Downloader">GitHub Repository</a>
</p>

---

## Overview

**Any Audio/Video Downloader** is a polished Python command-line application that downloads media as **MP4 (video)** or **MP3 (audio)** with selectable quality. It features a branded terminal experience with animated headers, progress feedback, and a clean workflow designed to feel professional on Windows CMD/PowerShell.

The tool automatically organizes downloads into your system **Downloads** folder:

```text
Downloads/
└── AUDIO-VIDEO-DOWNLOAD/
    ├── _video/   # MP4 video downloads
    └── _audio/   # MP3 audio downloads
```

---

## Features

- **Professional CMD experience** — branded banner, animated startup, colored status messages, and live progress.
- **MP4 & MP3 downloads** — choose the format you need.
- **Quality selection** — pick the resolution/bitrate that fits your use case.
- **Automatic folder organization** — saves videos to `_video` and audio to `_audio` inside `AUDIO-VIDEO-DOWNLOAD`.
- **Auto dependency setup** — if required Python packages are missing, the app installs them automatically.
- **Windows-ready launcher** — `run.bat` detects Python (`py -3` / `python`) and runs the app with friendly messages.
- **FFmpeg support** — uses bundled FFmpeg via `imageio-ffmpeg` (with system FFmpeg fallback).
- **Safe defaults** — single-item download by default, Windows-safe filenames, local `file://` URLs disabled unless explicitly enabled.

---

## Requirements

- **Windows 10/11** (also works on other platforms with Python)
- **Python 3.9+** installed and added to PATH
- Internet connection (for downloading media and first-time dependency install)

> **Note:** If `yt-dlp` or `imageio-ffmpeg` is missing, the app will attempt to install them automatically.

---

## Quick Start (Windows)

### Option 1: Run with the launcher (recommended)

1. Download or clone this repository.
2. Double-click **`run.bat`** (or run it from CMD).
3. Paste the media URL when prompted.
4. Choose format and quality.

```bat
run.bat
```

### Option 2: Run with Python directly

```powershell
python downloader.py
```

---

## Usage

### Interactive mode

```powershell
python downloader.py
```

The app will prompt you for:
- Media URL
- Format (`MP4` or `MP3`)
- Quality

### Direct download commands

Download MP4 video (1080p):

```powershell
python downloader.py "https://example.com/video" -f mp4 -q 1080
```

Download MP3 audio (320 kbps):

```powershell
python downloader.py "https://example.com/video" -f mp3 -q 320
```

List available formats for a URL:

```powershell
python downloader.py "https://example.com/video" --list
```

Download a full playlist:

```powershell
python downloader.py "https://example.com/playlist" -f mp4 -q best --playlist
```

Use a custom output folder (optional):

```powershell
python downloader.py "https://example.com/video" -f mp3 -q 192 -o "D:\My Music"
```

---

## Command Options

| Option | Description |
|---|---|
| `url` | Media URL to download (prompts if omitted) |
| `-f, --format` | Output format: `mp4` or `mp3` |
| `-q, --quality` | MP4: `best`, `2160`, `1440`, `1080`, `720`, `480`, `360` • MP3: `320`, `256`, `192`, `128` |
| `-o, --output` | Custom output directory (overrides default Downloads folder structure) |
| `--list` | Show available source formats and exit |
| `--playlist` | Download the whole playlist instead of a single item |
| `--enable-file-urls` | Allow local `file://` URLs (disabled by default for safety) |

---

## Output Locations

By default, files are saved automatically based on the selected format:

- **MP4 videos** → `Downloads/AUDIO-VIDEO-DOWNLOAD/_video/`
- **MP3 audio** → `Downloads/AUDIO-VIDEO-DOWNLOAD/_audio/`

The app creates these folders automatically if they do not exist.

---

## Manual Dependency Installation (Optional)

The app installs dependencies automatically when needed, but you can also install them manually:

```powershell
pip install -r requirements.txt
```

### Dependencies

- `yt-dlp` — media extraction/download engine
- `imageio-ffmpeg` — bundled FFmpeg binary for audio/video processing

---

## Troubleshooting

### Python is not recognized
- Install Python 3.9+ from [python.org](https://www.python.org/downloads/)
- During installation, enable **"Add Python to PATH"**
- Restart CMD/PowerShell and run `run.bat` again

### Dependency installation fails
Run this manually:

```powershell
python -m pip install --upgrade yt-dlp imageio-ffmpeg
```

### FFmpeg not found
The app uses `imageio-ffmpeg` automatically. If needed, install it manually:

```powershell
python -m pip install imageio-ffmpeg
```

---

## Project Structure

```text
.
├── downloader.py      # Main application logic (CLI, download flow, auto-setup)
├── term_ui.py         # Terminal UI (colors, banner, animations, progress)
├── run.bat            # Windows launcher (professional CMD entry point)
├── requirements.txt   # Python dependencies
└── README.md          # Project documentation
```

---

## Credits

**Created by:** Thilina Sakalasooriya  
**GitHub:** https://github.com/Thilina-Sakalasooriya/Any-Audio-Video-Downloader

---

## Disclaimer

This tool is intended for downloading content you own or have permission to download. Please respect copyright laws, platform terms, and content creators' rights.

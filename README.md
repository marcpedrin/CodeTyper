# CodeTyper 🖮

> **Automated character-by-character keyboard typing for LMS code editors that block copy-paste.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52)](https://pypi.org/project/PyQt6/)
[![Windows](https://img.shields.io/badge/Platform-Windows-0078D4)](https://microsoft.com/windows)

---

## Features

| Feature | Details |
|---------|---------|
| 🎯 **Accurate Typing** | Types character-by-character preserving indentation, tabs, spaces, newlines |
| ⚡ **Adjustable Speed** | 5 – 2000 chars/sec with presets (Very Slow → Turbo) |
| ⏱️ **Countdown Timer** | 3-second (configurable) countdown overlay before typing begins |
| 🧠 **Human-like Mode** | Optional random delay variance (±30%) |
| ⏸️ **Pause/Resume** | Instantly pause and resume mid-way through |
| 🛑 **Emergency Stop** | ESC key stops typing immediately |
| 📋 **Clipboard Type** | Ctrl+Shift+V reads clipboard and types it |
| 📊 **Live Stats** | Tracks chars typed, remaining, %, speed (cps), ETA |
| 🔢 **Large Files** | Handles thousands of lines (C, C++, Java, Python…) |
| 🖥️ **Standalone EXE** | Ships as a single portable `.exe` — no Python needed |

---

## Hotkeys

| Hotkey | Action |
|--------|--------|
| `F8` | Start typing (with countdown) |
| `F9` | Pause / Resume |
| `ESC` | Emergency Stop |
| `Ctrl+Shift+V` | Type current clipboard content |

---

## Quick Start

### Option A — Run from source

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the application
python codetyper.py
```

### Option B — Build standalone EXE

Double-click `build.bat` or run in a terminal:

```batch
build.bat
```

The executable will appear at `dist\CodeTyper.exe`. Copy it anywhere — **no Python needed**.

---

## Usage

1. **Open CodeTyper** and paste your code into the large text area (Ctrl+V or the _Paste_ button).
2. **Adjust settings**: Choose a speed preset and countdown duration.
3. **Click inside the target editor** (e.g., the LMS browser editor).
4. **Press F8** (or click _Start_). A large countdown overlay appears on screen.
5. **Keep focus** on the target editor — CodeTyper will type your code automatically.
6. Press **ESC** at any time to stop. Press **F9** to pause/resume.

### Clipboard Mode

Use **Ctrl+Shift+V** (or the purple _Clipboard Type_ button) to skip pasting into CodeTyper:
it reads your clipboard directly, loads it, and starts the countdown immediately.

---

## Requirements

- **Windows 10/11** (x64)
- **Python 3.10+** (only needed for _run from source_)

### Python dependencies

```
PyQt6>=6.4.0
pynput>=1.7.6
pyautogui>=0.9.54
pyperclip>=1.8.2
pyinstaller>=5.13.0
```

---

## Project Structure

```
HackPack/
├── codetyper.py          ← Main application source
├── codetyper.spec        ← PyInstaller build spec
├── version_info.txt      ← Windows executable metadata
├── requirements.txt      ← Python dependencies
├── build.bat             ← One-click build script
└── README.md             ← This file
```

---

## Building the EXE (Manual)

If you want to run PyInstaller manually:

```bash
# Install deps
pip install -r requirements.txt

# Build (single-file, no console window)
pyinstaller codetyper.spec --noconfirm --clean

# Output: dist/CodeTyper.exe
```

> **Tip**: The first build may take 2–4 minutes as PyInstaller bundles Qt libraries.

---

## Speed Reference

| Preset | Chars/sec | ~100 lines of code |
|--------|-----------|--------------------|
| Very Slow | 5 | ~4 minutes |
| Slow | 15 | ~80 seconds |
| Normal | 50 | ~25 seconds |
| Fast | 100 | ~12 seconds |
| Very Fast | 200 | ~6 seconds |
| Turbo | 500 | ~2.5 seconds |

*(Assumes ~80 chars/line average)*

---

## Troubleshooting

**Typing misses characters or is too fast for the editor**
→ Lower the speed to Normal (50 cps) or enable _Human-like delays_.

**ESC doesn't stop typing**
→ The global hotkey listener requires the application to be running. Ensure CodeTyper is not minimized to the tray.

**Build fails with missing module**
→ Run `pip install -r requirements.txt` and retry.

**Antivirus flags the EXE**
→ This is a false positive common with PyInstaller apps. Add an exclusion or run from source instead.

---

## License

MIT — free to use, modify and distribute.

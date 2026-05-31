# Smart Startup Launcher

Smart Startup Launcher is a Windows desktop assistant built for portfolio use. It starts as a tray-ready desktop app, listens for Russian and English commands, and opens requested applications or Chrome tabs without forcing the user into rigid presets.

## What the MVP does

- Runs as a real desktop application with a modern `CustomTkinter` UI.
- Supports manual text commands and background voice commands.
- Parses multiple targets from one request.
- Opens website targets in Google Chrome as new tabs.
- Launches local Windows apps from configurable paths.
- Speaks short confirmation responses with offline text-to-speech.
- Can register itself in the Windows Startup folder.
- Keeps all editable targets and aliases in JSON config.

## Supported MVP targets

Website targets opened in Chrome:

- ChatGPT
- YouTube Music
- GitHub
- Google

Local app targets:

- Google Chrome
- Cursor
- PyCharm
- Codex
- pgAdmin
- Dota 2

## Example commands

Russian:

- `открой ChatGPT и YouTube Music`
- `запусти Cursor и PyCharm`
- `открой Codex, pgAdmin и Chrome`

English:

- `open ChatGPT and Cursor`
- `launch PyCharm, Codex and pgAdmin`
- `open Dota 2 and YouTube Music`

## Stack

- Python 3.11+
- CustomTkinter
- pystray
- SpeechRecognition
- PyAudioWPatch
- pyttsx3
- PyInstaller
- pytest

## Project structure

```text
smart_launcher_ai_pack/
├── config/
│   ├── launcher_config.example.json
│   └── launcher_config.json
├── scripts/
│   ├── build_exe.ps1
│   └── install_autostart.ps1
├── src/
│   └── smart_launcher/
│       ├── app.py
│       ├── autostart.py
│       ├── command_parser.py
│       ├── config.py
│       ├── launcher.py
│       ├── main.py
│       ├── speech.py
│       ├── tray.py
│       ├── ui.py
│       └── voice_listener.py
└── tests/
```

## Setup

1. Create and activate a Python 3.11+ virtual environment.
2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Review and adjust `config/launcher_config.json`.

Important notes:

- Leave `"path": "auto"` for apps you want the launcher to auto-detect.
- If auto-detection fails, replace `"auto"` with the full executable path.
- Dota 2 uses the Steam protocol by default: `steam://rungameid/570`.
- Voice recognition needs microphone access and an internet connection for Google speech transcription.

## Running from source

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m smart_launcher.main
```

## Configuration

The app reads `config/launcher_config.json` while running from source. When packaged as an `.exe`, it copies the example config into `%APPDATA%\SmartStartupLauncher\launcher_config.json` on first launch.

Config sections:

- `settings.language_mode`: `ru`, `en`, or `ru_en`
- `settings.voice_feedback`: enable or disable spoken confirmations
- `settings.start_minimized`: start hidden in tray
- `settings.autostart_enabled`: maintain a Startup-folder launcher script
- `settings.theme`: `dark`, `light`, or `system`
- `browser.chrome_path`: `auto` or a direct path to `chrome.exe`
- `targets.*`: aliases plus either `url` or `path`

## How command parsing works

The parser:

- normalizes Russian and English input
- ignores filler words like `open`, `launch`, `открой`, `запусти`
- matches aliases from config
- preserves target order
- avoids duplicate launches from repeated mentions

That means commands like `open ChatGPT and Cursor` or `открой вкладку с ChatGPT и PyCharm` map to the same target list cleanly.

## Autostart

Autostart is user-controlled.

- In the UI, toggle `Start with Windows`.
- Or use the script:

```powershell
.\scripts\install_autostart.ps1
```

Disable it with:

```powershell
.\scripts\install_autostart.ps1 -Disable
```

The app uses the current user's Windows Startup folder and creates a small `.cmd` launcher there.

## Packaging to `.exe`

Install dependencies first, then run:

```powershell
.\scripts\build_exe.ps1 -Clean
```

Output:

- `dist\SmartStartupLauncher\SmartStartupLauncher.exe`

Packaging notes:

- The build script bundles the `config` directory.
- If you want a custom icon later, add `--icon path\to\icon.ico` to the script.
- For distribution, test Chrome path detection and microphone permissions on a clean Windows machine.

## Tests

Run:

```powershell
python -m pytest
```

Current automated coverage focuses on:

- config validation
- Russian and English parsing
- multi-target parsing
- duplicate target detection
- missing target / missing path launcher behavior

## Screenshots

Portfolio placeholder:

- Main window screenshot
- Tray menu screenshot
- Config file screenshot

## Roadmap after MVP

- Better offline speech recognition
- Editable target management in the GUI
- Wake word or hotkey activation
- Preset workflows built on top of the flexible parser
- Installer for end users

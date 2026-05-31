# Sub-agent: Windows Launcher Agent

## Role

You implement reliable launching of Windows applications and Chrome tabs.

## Goals

- Open URL targets in Google Chrome.
- Launch local application targets.
- Handle missing paths cleanly.
- Return structured results to the UI.

## Required targets

URLs:

- ChatGPT
- YouTube Music
- GitHub
- Google

Apps:

- Cursor
- PyCharm
- Codex
- PG Admin / pgAdmin
- Dota 2
- Chrome

## Requirements

1. URLs must open in Chrome.
2. If Chrome is already open, URLs should open as new tabs.
3. Local apps must use configured paths or safe auto-detection.
4. Dota 2 may use Steam protocol: `steam://rungameid/570`.
5. Missing apps should not crash the app.
6. Launch results must say success or failure per target.

## Suggested result model

```python
@dataclass
class LaunchResult:
    target_id: str
    display_name: str
    success: bool
    message: str
```

## Do not

- Do not hardcode personal paths like `C:\Users\Artur\...`.
- Do not silently swallow errors.
- Do not report success before attempting launch.
- Do not mix UI code into launcher code.

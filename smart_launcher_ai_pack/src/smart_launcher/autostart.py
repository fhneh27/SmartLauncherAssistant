from __future__ import annotations

import os
from pathlib import Path
import subprocess

from .config import APP_NAME


AUTOSTART_FILE_NAME = "Smart Startup Launcher.cmd"


class AutostartManager:
    def __init__(self) -> None:
        appdata = Path(os.environ.get("APPDATA", Path.home()))
        self._startup_dir = appdata / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
        self._script_path = self._startup_dir / AUTOSTART_FILE_NAME

    @property
    def script_path(self) -> Path:
        return self._script_path

    def is_enabled(self) -> bool:
        return self._script_path.exists()

    def enable(self, command: list[str], working_directory: Path) -> Path:
        self._startup_dir.mkdir(parents=True, exist_ok=True)
        quoted_command = subprocess.list2cmdline(command)
        script = "\n".join(
            [
                "@echo off",
                f"cd /d \"{working_directory}\"",
                f"start \"{APP_NAME}\" {quoted_command}",
                "",
            ]
        )
        self._script_path.write_text(script, encoding="utf-8")
        return self._script_path

    def disable(self) -> None:
        if self._script_path.exists():
            self._script_path.unlink()

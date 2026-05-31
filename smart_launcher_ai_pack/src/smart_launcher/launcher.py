from __future__ import annotations

from dataclasses import dataclass
import glob
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import NamedTuple

from .config import AppConfig, TargetConfig

if sys.platform == "win32":
    import winreg
else:
    winreg = None  # type: ignore[assignment]


AUTO_DETECTION_HINTS: dict[str, dict[str, list[str]]] = {
    "chrome": {
        "executables": ["chrome.exe"],
        "paths": [
            r"%ProgramFiles%\Google\Chrome\Application\chrome.exe",
            r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe",
            r"%LocalAppData%\Google\Chrome\Application\chrome.exe",
        ],
    },
    "cursor": {
        "executables": ["Cursor.exe", "cursor.exe"],
        "paths": [
            r"%LocalAppData%\Programs\Cursor\Cursor.exe",
            r"%ProgramFiles%\Cursor\Cursor.exe",
        ],
    },
    "pycharm": {
        "executables": ["pycharm64.exe", "pycharm.exe"],
        "paths": [
            r"%ProgramFiles%\JetBrains\PyCharm*\bin\pycharm64.exe",
            r"%ProgramFiles%\JetBrains\PyCharm*\bin\pycharm.exe",
            r"%LocalAppData%\Programs\PyCharm*\bin\pycharm64.exe",
        ],
    },
    "codex": {
        "executables": ["codex.cmd", "codex.exe", "codex"],
        "paths": [],
    },
    "pgadmin": {
        "executables": ["pgAdmin4.exe"],
        "paths": [
            r"%ProgramFiles%\pgAdmin 4\runtime\pgAdmin4.exe",
            r"%ProgramFiles%\pgAdmin 4\bin\pgAdmin4.exe",
            r"%LocalAppData%\Programs\pgAdmin 4\runtime\pgAdmin4.exe",
        ],
    },
}


class ResolvedCommand(NamedTuple):
    command: list[str]
    working_directory: Path | None


@dataclass(slots=True)
class LaunchResult:
    target_id: str
    display_name: str
    success: bool
    message: str


class Launcher:
    def __init__(self, config: AppConfig) -> None:
        self._config = config

    def launch_targets(self, target_ids: list[str]) -> list[LaunchResult]:
        return [self.launch_target(target_id) for target_id in target_ids]

    def launch_target(self, target_id: str) -> LaunchResult:
        target = self._config.targets.get(target_id)
        if target is None:
            return LaunchResult(
                target_id=target_id,
                display_name=target_id,
                success=False,
                message=f"Unknown target: {target_id}.",
            )
        return self._launch_url(target_id, target) if target.type == "url" else self._launch_app(target_id, target)

    def _launch_url(self, target_id: str, target: TargetConfig) -> LaunchResult:
        chrome_path = self._resolve_executable("chrome", self._config.browser.chrome_path)
        if chrome_path is None:
            return LaunchResult(
                target_id=target_id,
                display_name=target.display_name,
                success=False,
                message="Google Chrome was not found. Update browser.chrome_path in the config.",
            )
        if target.url is None:
            return LaunchResult(target_id, target.display_name, False, "URL target is missing its url value.")
        try:
            subprocess.Popen([str(chrome_path), "--new-tab", target.url], cwd=chrome_path.parent)
        except OSError as exc:
            return LaunchResult(target_id, target.display_name, False, f"Failed to open Chrome: {exc}")
        return LaunchResult(target_id, target.display_name, True, f"Opened {target.display_name} in Chrome.")

    def _launch_app(self, target_id: str, target: TargetConfig) -> LaunchResult:
        if target.path is None:
            return LaunchResult(target_id, target.display_name, False, "Application target is missing its path value.")
        if target.path.startswith(("steam://", "http://", "https://")):
            try:
                os.startfile(target.path)  # type: ignore[attr-defined]
            except OSError as exc:
                return LaunchResult(target_id, target.display_name, False, f"Failed to launch {target.display_name}: {exc}")
            return LaunchResult(target_id, target.display_name, True, f"Launched {target.display_name}.")

        resolved = self._resolve_executable(target_id, target.path)
        if resolved is None:
            return LaunchResult(
                target_id=target_id,
                display_name=target.display_name,
                success=False,
                message=f"Path for {target.display_name} was not found. Check launcher_config.json.",
            )
        try:
            subprocess.Popen([str(resolved)], cwd=resolved.parent)
        except OSError as exc:
            return LaunchResult(target_id, target.display_name, False, f"Failed to launch {target.display_name}: {exc}")
        return LaunchResult(target_id, target.display_name, True, f"Launched {target.display_name}.")

    def _resolve_executable(self, target_id: str, configured_path: str) -> Path | None:
        candidate_path = configured_path.strip()
        if candidate_path and candidate_path.lower() != "auto":
            direct_match = self._resolve_direct_path(candidate_path)
            if direct_match is not None:
                return direct_match
            return None

        hints = AUTO_DETECTION_HINTS.get(target_id, {})
        for executable_name in hints.get("executables", []):
            located = shutil.which(executable_name)
            if located:
                return Path(located)

        if sys.platform == "win32":
            registry_hit = self._lookup_windows_app_path(hints.get("executables", []))
            if registry_hit is not None:
                return registry_hit

        for raw_pattern in hints.get("paths", []):
            expanded_pattern = os.path.expandvars(raw_pattern)
            matches = (
                [Path(match) for match in sorted(glob.glob(expanded_pattern))]
                if "*" in expanded_pattern
                else [Path(expanded_pattern)]
            )
            for match in matches:
                if match.exists():
                    return match
        return None

    @staticmethod
    def _resolve_direct_path(candidate_path: str) -> Path | None:
        direct = Path(os.path.expandvars(candidate_path))
        if direct.exists():
            return direct
        located = shutil.which(candidate_path)
        return Path(located) if located else None

    @staticmethod
    def _lookup_windows_app_path(executable_names: list[str]) -> Path | None:
        if not executable_names or winreg is None:
            return None
        for executable_name in executable_names:
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{executable_name}")
            except OSError:
                try:
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{executable_name}")
                except OSError:
                    continue
            with key:
                value, _ = winreg.QueryValueEx(key, "")
            candidate = Path(value)
            if candidate.exists():
                return candidate
        return None

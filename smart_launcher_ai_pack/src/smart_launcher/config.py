from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import shutil
import sys
from typing import Any, Literal


APP_NAME = "Smart Startup Launcher"
CONFIG_FILE_NAME = "launcher_config.json"
CONFIG_EXAMPLE_FILE_NAME = "launcher_config.example.json"

LanguageMode = Literal["ru", "en", "ru_en"]
ThemeMode = Literal["dark", "light", "system"]
TargetType = Literal["app", "url"]


class ConfigError(ValueError):
    """Raised when the launcher configuration is invalid."""


@dataclass(slots=True)
class AppSettings:
    language_mode: LanguageMode = "ru_en"
    voice_feedback: bool = True
    start_minimized: bool = False
    autostart_enabled: bool = False
    theme: ThemeMode = "dark"


@dataclass(slots=True)
class BrowserConfig:
    chrome_path: str = "auto"


@dataclass(slots=True)
class TargetConfig:
    display_name: str
    type: TargetType
    aliases: list[str]
    path: str | None = None
    url: str | None = None


@dataclass(slots=True)
class AppConfig:
    settings: AppSettings
    browser: BrowserConfig
    targets: dict[str, TargetConfig]


@dataclass(slots=True)
class RuntimePaths:
    project_root: Path
    config_path: Path
    config_example_path: Path
    user_data_dir: Path


def get_runtime_paths() -> RuntimePaths:
    project_root = Path(__file__).resolve().parents[2]
    config_dir = project_root / "config"
    example_path = config_dir / CONFIG_EXAMPLE_FILE_NAME
    local_config_path = config_dir / CONFIG_FILE_NAME
    appdata_root = Path(os.environ.get("APPDATA", project_root))
    user_data_dir = appdata_root / "SmartStartupLauncher"
    user_data_dir.mkdir(parents=True, exist_ok=True)
    frozen = bool(getattr(sys, "frozen", False))
    config_path = user_data_dir / CONFIG_FILE_NAME if frozen else local_config_path
    return RuntimePaths(
        project_root=project_root,
        config_path=config_path,
        config_example_path=example_path,
        user_data_dir=user_data_dir,
    )


def ensure_config_file(paths: RuntimePaths) -> Path:
    if paths.config_path.exists():
        return paths.config_path
    if not paths.config_example_path.exists():
        raise ConfigError("Configuration example file is missing.")
    paths.config_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(paths.config_example_path, paths.config_path)
    return paths.config_path


def load_config(path: Path) -> AppConfig:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigError(f"Configuration file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Configuration file is not valid JSON: {path}") from exc

    settings_data = payload.get("settings", {})
    browser_data = payload.get("browser", {})
    targets_data = payload.get("targets")

    if not isinstance(targets_data, dict) or not targets_data:
        raise ConfigError("Configuration must contain a non-empty 'targets' object.")

    settings = AppSettings(
        language_mode=_coerce_choice(settings_data.get("language_mode", "ru_en"), {"ru", "en", "ru_en"}, "settings.language_mode"),
        voice_feedback=bool(settings_data.get("voice_feedback", True)),
        start_minimized=bool(settings_data.get("start_minimized", False)),
        autostart_enabled=bool(settings_data.get("autostart_enabled", False)),
        theme=_coerce_choice(settings_data.get("theme", "dark"), {"dark", "light", "system"}, "settings.theme"),
    )
    browser = BrowserConfig(chrome_path=str(browser_data.get("chrome_path", "auto")))

    targets: dict[str, TargetConfig] = {}
    for target_id, raw_target in targets_data.items():
        if not isinstance(raw_target, dict):
            raise ConfigError(f"Target '{target_id}' must be an object.")
        target_type = _coerce_choice(raw_target.get("type"), {"app", "url"}, f"targets.{target_id}.type")
        aliases = raw_target.get("aliases")
        if not isinstance(aliases, list) or not aliases or not all(isinstance(item, str) and item.strip() for item in aliases):
            raise ConfigError(f"Target '{target_id}' must define a non-empty string alias list.")
        path_value = raw_target.get("path")
        url_value = raw_target.get("url")
        if target_type == "app" and not isinstance(path_value, str):
            raise ConfigError(f"Target '{target_id}' must define a string path.")
        if target_type == "url" and not isinstance(url_value, str):
            raise ConfigError(f"Target '{target_id}' must define a string url.")
        targets[target_id] = TargetConfig(
            display_name=str(raw_target.get("display_name", target_id.replace("_", " ").title())),
            type=target_type,
            aliases=[alias.strip() for alias in aliases],
            path=str(path_value) if isinstance(path_value, str) else None,
            url=str(url_value) if isinstance(url_value, str) else None,
        )

    return AppConfig(settings=settings, browser=browser, targets=targets)


def save_config(config: AppConfig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(to_dict(config), indent=2, ensure_ascii=False), encoding="utf-8")


def to_dict(config: AppConfig) -> dict[str, Any]:
    return {
        "settings": asdict(config.settings),
        "browser": asdict(config.browser),
        "targets": {target_id: asdict(target) for target_id, target in config.targets.items()},
    }


def build_launch_command() -> list[str]:
    if getattr(sys, "frozen", False):
        return [sys.executable]
    return [sys.executable, "-m", "smart_launcher.main"]


def _coerce_choice(value: Any, allowed: set[str], field_name: str) -> str:
    if not isinstance(value, str) or value not in allowed:
        allowed_values = ", ".join(sorted(allowed))
        raise ConfigError(f"{field_name} must be one of: {allowed_values}.")
    return value

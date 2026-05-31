from pathlib import Path

from smart_launcher.config import load_config
from smart_launcher.launcher import Launcher


CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "launcher_config.example.json"


def test_missing_target_returns_failure() -> None:
    launcher = Launcher(load_config(CONFIG_PATH))
    result = launcher.launch_target("missing")
    assert result.success is False


def test_missing_app_path_returns_failure(monkeypatch) -> None:
    launcher = Launcher(load_config(CONFIG_PATH))
    monkeypatch.setattr(launcher, "_resolve_executable", lambda *_args, **_kwargs: None)
    result = launcher.launch_target("cursor")
    assert result.success is False
    assert "Check launcher_config.json" in result.message

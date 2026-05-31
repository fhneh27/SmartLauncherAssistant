import json
from pathlib import Path

import pytest

from smart_launcher.config import ConfigError, load_config


def test_load_config_reads_targets() -> None:
    config_path = Path(__file__).resolve().parents[1] / "config" / "launcher_config.example.json"
    config = load_config(config_path)
    assert config.settings.language_mode == "ru_en"
    assert "chatgpt" in config.targets
    assert config.targets["chatgpt"].type == "url"


def test_load_config_rejects_invalid_target(tmp_path: Path) -> None:
    config_path = tmp_path / "broken.json"
    payload = {
        "settings": {"language_mode": "ru_en", "theme": "dark"},
        "browser": {"chrome_path": "auto"},
        "targets": {"cursor": {"type": "app", "aliases": [], "path": "auto"}},
    }
    config_path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(config_path)

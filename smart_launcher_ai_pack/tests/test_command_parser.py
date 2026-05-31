from pathlib import Path

from smart_launcher.command_parser import CommandParser, normalize_text
from smart_launcher.config import load_config


CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "launcher_config.example.json"


def build_parser() -> CommandParser:
    return CommandParser(load_config(CONFIG_PATH))


def test_parse_english_single_target() -> None:
    parser = build_parser()
    assert parser.parse("Open ChatGPT") == ["chatgpt"]


def test_parse_russian_single_target() -> None:
    parser = build_parser()
    assert parser.parse("Открой ChatGPT") == ["chatgpt"]


def test_parse_english_multiple_targets() -> None:
    parser = build_parser()
    assert parser.parse("Launch Cursor, PyCharm and Codex") == ["cursor", "pycharm", "codex"]


def test_parse_russian_multiple_targets() -> None:
    parser = build_parser()
    assert parser.parse("Открой ChatGPT и YouTube Music") == ["chatgpt", "youtube_music"]


def test_parse_mixed_language_targets() -> None:
    parser = build_parser()
    assert parser.parse("запусти Cursor и ютуб музыка") == ["cursor", "youtube_music"]


def test_duplicate_target_is_returned_once() -> None:
    parser = build_parser()
    assert parser.parse("open ChatGPT and chat gpt again") == ["chatgpt"]


def test_unknown_command_returns_empty_list() -> None:
    parser = build_parser()
    assert parser.parse("please organize my morning routine") == []


def test_normalize_text_removes_russian_filler_words() -> None:
    assert normalize_text("Открой мне вкладку с ChatGPT") == "chatgpt"

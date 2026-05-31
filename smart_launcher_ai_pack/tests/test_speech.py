from smart_launcher.launcher import LaunchResult
from smart_launcher.speech import SpeechService, detect_language


def test_detect_language_supports_russian_text() -> None:
    assert detect_language("открой chatgpt") == "ru"


def test_build_confirmation_returns_russian_message() -> None:
    service = SpeechService(enabled=False)
    message = service.build_confirmation(
        "открой chatgpt",
        [LaunchResult(target_id="chatgpt", display_name="ChatGPT", success=True, message="Opened")],
    )
    service.shutdown()
    assert message == "Запускаю: ChatGPT."

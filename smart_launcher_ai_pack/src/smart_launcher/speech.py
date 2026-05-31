from __future__ import annotations

from dataclasses import dataclass
from queue import Empty, Queue
import threading

from .launcher import LaunchResult

try:
    import pyttsx3
except ImportError:  # pragma: no cover - optional runtime dependency
    pyttsx3 = None


def detect_language(text: str) -> str:
    return "ru" if any("а" <= char.lower() <= "я" or char.lower() == "ё" for char in text) else "en"


@dataclass(slots=True)
class SpeechMessage:
    text: str


class SpeechService:
    def __init__(self, enabled: bool = True) -> None:
        self._enabled = enabled and pyttsx3 is not None
        self._queue: Queue[SpeechMessage | None] = Queue()
        self._worker = threading.Thread(target=self._run, daemon=True, name="speech-worker")
        self._worker.start()

    @property
    def enabled(self) -> bool:
        return self._enabled

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled and pyttsx3 is not None

    def speak(self, text: str) -> None:
        if self._enabled and text.strip():
            self._queue.put(SpeechMessage(text=text.strip()))

    def shutdown(self) -> None:
        self._queue.put(None)
        self._worker.join(timeout=1)

    def build_confirmation(self, command_text: str, results: list[LaunchResult]) -> str:
        language = detect_language(command_text)
        successful = [result.display_name for result in results if result.success]
        failed = [result.display_name for result in results if not result.success]

        if not results:
            return "Не распознал цель в команде." if language == "ru" else "I could not find any known targets in that command."
        if successful and not failed:
            joined = ", ".join(successful)
            return f"Запускаю: {joined}." if language == "ru" else f"Opening {joined}."
        if failed and not successful:
            joined = ", ".join(failed)
            return f"Не удалось открыть: {joined}." if language == "ru" else f"I could not open {joined}."
        success_text = ", ".join(successful)
        failed_text = ", ".join(failed)
        if language == "ru":
            return f"Запускаю: {success_text}. Не удалось открыть: {failed_text}."
        return f"Opening {success_text}. I could not open {failed_text}."

    def _run(self) -> None:  # pragma: no cover - background integration
        engine = pyttsx3.init() if pyttsx3 is not None else None
        while True:
            try:
                message = self._queue.get(timeout=0.5)
            except Empty:
                continue
            if message is None:
                break
            if engine is None:
                continue
            engine.say(message.text)
            engine.runAndWait()
        if engine is not None:
            engine.stop()

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import sys
import threading

try:
    import pyaudiowpatch as _pyaudio_compat
except ImportError:  # pragma: no cover - optional runtime dependency
    _pyaudio_compat = None
else:  # pragma: no cover - runtime compatibility path
    sys.modules.setdefault("pyaudio", _pyaudio_compat)

try:
    import speech_recognition as sr
except ImportError:  # pragma: no cover - optional runtime dependency
    sr = None


@dataclass(slots=True)
class VoiceTranscript:
    text: str
    language_code: str


class VoiceListener:
    def __init__(self, language_mode: str, scorer: Callable[[str], int]) -> None:
        self._language_mode = language_mode
        self._scorer = scorer
        self._recognizer = sr.Recognizer() if sr is not None else None
        self._stopper: Callable[[bool], None] | None = None
        self._lock = threading.Lock()
        self._on_transcript: Callable[[str], None] | None = None
        self._on_error: Callable[[str], None] | None = None

    def set_callbacks(
        self,
        on_transcript: Callable[[str], None],
        on_error: Callable[[str], None],
    ) -> None:
        self._on_transcript = on_transcript
        self._on_error = on_error

    def start(self) -> tuple[bool, str]:
        with self._lock:
            if self._recognizer is None or sr is None:
                return False, "SpeechRecognition is not installed."
            if self._stopper is not None:
                return True, "Voice listener is already active."
            try:
                microphone = sr.Microphone()
            except (OSError, AttributeError) as exc:
                # AttributeError is raised by SpeechRecognition when PyAudio isn't available.
                return False, f"Microphone is unavailable: {exc}"
            except Exception as exc:  # pragma: no cover - defensive for runtime-only failures
                return False, f"Voice listener failed to start: {exc}"

            with microphone as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)

            self._stopper = self._recognizer.listen_in_background(
                microphone,
                self._handle_audio,
                phrase_time_limit=5,
            )
        return True, "Voice listener is running."

    def stop(self) -> None:
        with self._lock:
            if self._stopper is None:
                return
            self._stopper(wait_for_stop=False)
            self._stopper = None

    @property
    def is_active(self) -> bool:
        return self._stopper is not None

    def _handle_audio(self, recognizer: "sr.Recognizer", audio: "sr.AudioData") -> None:  # pragma: no cover - background integration
        candidates: list[VoiceTranscript] = []
        request_failed = False
        for language_code in _language_codes_for_mode(self._language_mode):
            try:
                text = recognizer.recognize_google(audio, language=language_code)
            except sr.UnknownValueError:
                continue
            except sr.RequestError as exc:
                request_failed = True
                self._emit_error(f"Speech recognition request failed: {exc}")
                break
            if text.strip():
                candidates.append(VoiceTranscript(text=text.strip(), language_code=language_code))

        if request_failed:
            return
        if not candidates:
            self._emit_error("Voice command was not recognized.")
            return

        best_candidate = max(
            candidates,
            key=lambda item: (self._scorer(item.text), len(item.text)),
        )
        if self._scorer(best_candidate.text) == 0 and len(candidates) > 1:
            best_candidate = max(candidates, key=lambda item: len(item.text))
        if self._on_transcript is not None:
            self._on_transcript(best_candidate.text)

    def _emit_error(self, message: str) -> None:
        if self._on_error is not None:
            self._on_error(message)


def _language_codes_for_mode(language_mode: str) -> list[str]:
    if language_mode == "ru":
        return ["ru-RU"]
    if language_mode == "en":
        return ["en-US"]
    return ["en-US", "ru-RU"]

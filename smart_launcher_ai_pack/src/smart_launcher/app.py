from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from queue import Queue
import os
import threading

from .autostart import AutostartManager
from .command_parser import CommandParser
from .config import ConfigError, build_launch_command, ensure_config_file, get_runtime_paths, load_config, save_config
from .launcher import LaunchResult, Launcher
from .speech import SpeechService
from .tray import TrayManager
from .voice_listener import VoiceListener


@dataclass(slots=True)
class UIEvent:
    kind: str
    payload: dict[str, object]


class SmartLauncherApplication:
    def __init__(self) -> None:
        self.runtime_paths = get_runtime_paths()
        config_path = ensure_config_file(self.runtime_paths)
        self.config_path = config_path
        self.config = load_config(config_path)
        self.parser = CommandParser(self.config)
        self.launcher = Launcher(self.config)
        self.speech = SpeechService(enabled=self.config.settings.voice_feedback)
        self.voice_listener = VoiceListener(self.config.settings.language_mode, scorer=self.parser.score)
        self.voice_listener.set_callbacks(self._handle_voice_text, self._handle_voice_error)
        self.autostart = AutostartManager()
        self.event_queue: Queue[UIEvent] = Queue()
        self._listening = False
        self._window_actions: dict[str, Callable[[], None]] = {}
        self.tray = TrayManager(
            on_open=lambda: self._invoke_window_action("show"),
            on_pause=self.pause_listening,
            on_resume=self.start_listening,
            on_exit=lambda: self._invoke_window_action("exit"),
            is_listening=lambda: self._listening,
        )
        self._sync_autostart_state()
        self._emit("status", message="Ready", listening=self._listening)

    @property
    def listening(self) -> bool:
        return self._listening

    def run(self) -> None:
        from .ui import LauncherUI

        ui = LauncherUI(self)
        self.register_window_actions(show=ui.show_window, hide=ui.hide_window, exit=ui.exit_app)
        self.tray.start()
        ui.run()

    def register_window_actions(self, show: Callable[[], None], hide: Callable[[], None], exit: Callable[[], None]) -> None:
        self._window_actions = {"show": show, "hide": hide, "exit": exit}

    def start_listening(self) -> None:
        try:
            success, message = self.voice_listener.start()
        except Exception as exc:  # pragma: no cover - UI safety net
            success, message = False, f"Voice listener failed to start: {exc}"
        self._listening = success and self.voice_listener.is_active
        self._emit("status", message=message, listening=self._listening)
        self._log(message)
        self.tray.refresh()

    def pause_listening(self) -> None:
        self.voice_listener.stop()
        self._listening = False
        self._emit("status", message="Listening paused.", listening=False)
        self._log("Listening paused.")
        self.tray.refresh()

    def toggle_voice_feedback(self, enabled: bool) -> None:
        self.config.settings.voice_feedback = enabled
        self.speech.set_enabled(enabled)
        self._save_config()
        self._log("Voice feedback enabled." if enabled else "Voice feedback disabled.")

    def set_theme(self, theme: str) -> None:
        self.config.settings.theme = theme  # type: ignore[assignment]
        self._save_config()
        self._emit("theme", theme=theme)

    def set_autostart(self, enabled: bool) -> None:
        self.config.settings.autostart_enabled = enabled
        self._save_config()
        self._sync_autostart_state()
        state_message = "Autostart enabled." if enabled else "Autostart disabled."
        self._log(state_message)
        self._emit("autostart", enabled=enabled, script_path=str(self.autostart.script_path))

    def open_config_file(self) -> None:
        try:
            os.startfile(self.config_path)  # type: ignore[attr-defined]
        except OSError as exc:
            self._emit("status", message=f"Could not open config file: {exc}", listening=self._listening)
            self._log(f"Could not open config file: {exc}")

    def reload_config(self) -> None:
        try:
            config = load_config(self.config_path)
        except ConfigError as exc:
            self._emit("status", message=f"Configuration error: {exc}", listening=self._listening)
            self._log(f"Configuration error: {exc}")
            return

        self.config = config
        self.parser = CommandParser(self.config)
        self.launcher = Launcher(self.config)
        self.speech.set_enabled(self.config.settings.voice_feedback)
        self.voice_listener.stop()
        self.voice_listener = VoiceListener(self.config.settings.language_mode, scorer=self.parser.score)
        self.voice_listener.set_callbacks(self._handle_voice_text, self._handle_voice_error)
        self._listening = False
        self._sync_autostart_state()
        self._emit("config_reloaded", config=self.config)
        self._emit("status", message="Configuration reloaded.", listening=False)
        self._log("Configuration reloaded from disk.")

    def handle_manual_command(self, command_text: str) -> None:
        self.process_command(command_text, source="manual")

    def process_command(self, command_text: str, source: str) -> None:
        def worker() -> None:
            try:
                targets = self.parser.parse(command_text)
                results = self.launcher.launch_targets(targets) if targets else []
                target_names = [
                    self.config.targets[target_id].display_name
                    for target_id in targets
                    if target_id in self.config.targets
                ]
                self._emit(
                    "command",
                    source=source,
                    command_text=command_text,
                    targets=targets,
                    target_names=target_names,
                    results=results,
                )
                self.speech.speak(self.speech.build_confirmation(command_text, results))
                self._log(self._build_log_summary(command_text, targets, results))
            except Exception as exc:  # pragma: no cover - background safety net
                self._emit("status", message=f"Command processing failed: {exc}", listening=self._listening)
                self._log(f"Command processing failed: {exc}")

        threading.Thread(target=worker, daemon=True, name=f"command-{source}").start()

    def shutdown(self) -> None:
        self.voice_listener.stop()
        self.tray.stop()
        self.speech.shutdown()

    def target_items(self) -> list[tuple[str, str, str]]:
        return [
            (target_id, target.display_name, target.type)
            for target_id, target in self.config.targets.items()
        ]

    def _handle_voice_text(self, text: str) -> None:
        self.process_command(text, source="voice")

    def _handle_voice_error(self, message: str) -> None:
        self._emit("voice_error", message=message)
        self._log(message)

    def _invoke_window_action(self, action_name: str) -> None:
        action = self._window_actions.get(action_name)
        if action is not None:
            action()

    def _emit(self, kind: str, **payload: object) -> None:
        self.event_queue.put(UIEvent(kind=kind, payload=payload))

    def _log(self, message: str) -> None:
        self._emit("log", message=message)

    def _save_config(self) -> None:
        save_config(self.config, self.config_path)

    def _sync_autostart_state(self) -> None:
        if self.config.settings.autostart_enabled:
            self.autostart.enable(build_launch_command(), self.runtime_paths.project_root)
        else:
            self.autostart.disable()

    @staticmethod
    def _build_log_summary(command_text: str, targets: list[str], results: list[LaunchResult]) -> str:
        if not targets:
            return f"No known targets found in: {command_text}"
        if not results:
            return f"Recognized targets but nothing was launched: {', '.join(targets)}"
        result_summary = ", ".join(
            f"{result.display_name}: {'opened' if result.success else 'not opened'}"
            for result in results
        )
        return f"{command_text} -> {result_summary}"

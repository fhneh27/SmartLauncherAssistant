from __future__ import annotations

from datetime import datetime
from queue import Empty
import tkinter as tk

import customtkinter as ctk

from .app import SmartLauncherApplication, UIEvent
from .config import AppConfig
from .launcher import LaunchResult


class LauncherUI:
    def __init__(self, app: SmartLauncherApplication) -> None:
        self.app = app
        ctk.set_appearance_mode(app.config.settings.theme)
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title("Smart Startup Launcher")
        self.root.geometry("1220x780")
        self.root.minsize(1100, 700)
        self.root.configure(fg_color="#0b1220")
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)

        self.status_badge_text = tk.StringVar(value="Ready")
        self.status_detail_text = tk.StringVar(value="The launcher is ready.")
        self.last_command_text = tk.StringVar(value="Waiting for a command")
        self.detected_targets_text = tk.StringVar(value="None")
        self.voice_feedback_var = tk.BooleanVar(value=self.app.config.settings.voice_feedback)
        self.autostart_var = tk.BooleanVar(value=self.app.config.settings.autostart_enabled)
        self.theme_var = tk.StringVar(value=self.app.config.settings.theme)

        self._build_layout()
        self._render_target_cards()
        self._poll_events()

        if self.app.config.settings.start_minimized:
            self.root.after(350, self.hide_window)

    def run(self) -> None:
        self.root.mainloop()

    def show_window(self) -> None:
        self.root.after(0, self._show_window_impl)

    def hide_window(self) -> None:
        self.root.after(0, self._hide_window_impl)

    def exit_app(self) -> None:
        self.root.after(0, self._exit_app_impl)

    def _build_layout(self) -> None:
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self.root, corner_radius=24, fg_color="#111827", width=300)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(20, 10), pady=20)
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="Smart Startup Launcher",
            font=ctk.CTkFont(size=28, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=22, pady=(24, 6))
        ctk.CTkLabel(
            sidebar,
            text="Bilingual voice launcher for Windows workflows.",
            text_color="#94a3b8",
            justify="left",
            wraplength=240,
        ).grid(row=1, column=0, sticky="ew", padx=22)

        self.status_badge = ctk.CTkLabel(
            sidebar,
            textvariable=self.status_badge_text,
            fg_color="#1f2937",
            corner_radius=999,
            text_color="#e2e8f0",
            padx=18,
            pady=10,
            anchor="w",
        )
        self.status_badge.grid(row=2, column=0, sticky="ew", padx=22, pady=(24, 8))
        ctk.CTkLabel(
            sidebar,
            textvariable=self.status_detail_text,
            text_color="#94a3b8",
            justify="left",
            wraplength=240,
        ).grid(row=3, column=0, sticky="ew", padx=22, pady=(0, 18))

        ctk.CTkButton(sidebar, text="Start Listening", height=42, command=self.app.start_listening).grid(
            row=4, column=0, sticky="ew", padx=22, pady=(0, 10)
        )
        ctk.CTkButton(
            sidebar,
            text="Pause Listening",
            height=42,
            fg_color="#1e293b",
            hover_color="#334155",
            command=self.app.pause_listening,
        ).grid(row=5, column=0, sticky="ew", padx=22, pady=(0, 10))
        ctk.CTkButton(
            sidebar,
            text="Open Config File",
            height=40,
            fg_color="#172554",
            hover_color="#1d4ed8",
            command=self.app.open_config_file,
        ).grid(row=6, column=0, sticky="ew", padx=22, pady=(0, 10))
        ctk.CTkButton(
            sidebar,
            text="Reload Config",
            height=40,
            fg_color="#0f172a",
            hover_color="#1e293b",
            command=self.app.reload_config,
        ).grid(row=7, column=0, sticky="ew", padx=22)

        info_frame = ctk.CTkFrame(sidebar, corner_radius=18, fg_color="#0f172a")
        info_frame.grid(row=8, column=0, sticky="nsew", padx=22, pady=(24, 22))
        info_frame.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(8, weight=1)

        ctk.CTkLabel(info_frame, text="Last Voice Command", font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(16, 6)
        )
        ctk.CTkLabel(
            info_frame,
            textvariable=self.last_command_text,
            text_color="#cbd5e1",
            justify="left",
            wraplength=220,
        ).grid(row=1, column=0, sticky="ew", padx=16)
        ctk.CTkLabel(info_frame, text="Detected Targets", font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=2, column=0, sticky="w", padx=16, pady=(18, 6)
        )
        ctk.CTkLabel(
            info_frame,
            textvariable=self.detected_targets_text,
            text_color="#cbd5e1",
            justify="left",
            wraplength=220,
        ).grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 16))

        content = ctk.CTkFrame(self.root, corner_radius=24, fg_color="#111827")
        content.grid(row=0, column=1, sticky="nsew", padx=(10, 20), pady=20)
        content.grid_columnconfigure((0, 1), weight=1)
        content.grid_rowconfigure(3, weight=1)

        command_panel = ctk.CTkFrame(content, corner_radius=20, fg_color="#0f172a")
        command_panel.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 12))
        command_panel.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            command_panel,
            text="Test a Command",
            font=ctk.CTkFont(size=22, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(18, 6))
        ctk.CTkLabel(
            command_panel,
            text="Try commands like: открой ChatGPT и YouTube Music",
            text_color="#94a3b8",
        ).grid(row=1, column=0, sticky="w", padx=18)
        entry_row = ctk.CTkFrame(command_panel, fg_color="transparent")
        entry_row.grid(row=2, column=0, sticky="ew", padx=18, pady=(14, 18))
        entry_row.grid_columnconfigure(0, weight=1)
        self.command_entry = ctk.CTkEntry(entry_row, height=44, placeholder_text="Type a command in Russian or English")
        self.command_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.command_entry.bind("<Return>", lambda _event: self._submit_manual_command())
        ctk.CTkButton(entry_row, text="Run", width=120, height=44, command=self._submit_manual_command).grid(
            row=0, column=1
        )

        results_panel = ctk.CTkFrame(content, corner_radius=20, fg_color="#0f172a")
        results_panel.grid(row=1, column=0, sticky="nsew", padx=(20, 10), pady=(0, 12))
        results_panel.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(results_panel, text="Launch Results", font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=18, pady=(18, 8)
        )
        self.results_box = ctk.CTkTextbox(results_panel, height=180, fg_color="#020617", border_width=1, border_color="#1e293b")
        self.results_box.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        self.results_box.insert("1.0", "Results will appear here.")
        self.results_box.configure(state="disabled")

        settings_panel = ctk.CTkFrame(content, corner_radius=20, fg_color="#0f172a")
        settings_panel.grid(row=1, column=1, sticky="nsew", padx=(10, 20), pady=(0, 12))
        settings_panel.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(settings_panel, text="Settings", font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=18, pady=(18, 10)
        )
        ctk.CTkSwitch(
            settings_panel,
            text="Voice feedback",
            variable=self.voice_feedback_var,
            command=lambda: self.app.toggle_voice_feedback(self.voice_feedback_var.get()),
        ).grid(row=1, column=0, sticky="w", padx=18, pady=6)
        ctk.CTkSwitch(
            settings_panel,
            text="Start with Windows",
            variable=self.autostart_var,
            command=lambda: self.app.set_autostart(self.autostart_var.get()),
        ).grid(row=2, column=0, sticky="w", padx=18, pady=6)
        ctk.CTkLabel(settings_panel, text="Theme", text_color="#94a3b8").grid(row=3, column=0, sticky="w", padx=18, pady=(16, 6))
        ctk.CTkOptionMenu(
            settings_panel,
            values=["dark", "light", "system"],
            variable=self.theme_var,
            command=self._apply_theme,
        ).grid(row=4, column=0, sticky="ew", padx=18)
        ctk.CTkLabel(settings_panel, text="Configured Targets", text_color="#94a3b8").grid(
            row=5, column=0, sticky="w", padx=18, pady=(18, 8)
        )
        self.targets_frame = ctk.CTkScrollableFrame(settings_panel, height=180, fg_color="#020617")
        self.targets_frame.grid(row=6, column=0, sticky="nsew", padx=18, pady=(0, 18))
        settings_panel.grid_rowconfigure(6, weight=1)

        log_panel = ctk.CTkFrame(content, corner_radius=20, fg_color="#0f172a")
        log_panel.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=20, pady=(0, 20))
        log_panel.grid_columnconfigure(0, weight=1)
        log_panel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(log_panel, text="Activity", font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=18, pady=(18, 8)
        )
        self.log_box = ctk.CTkTextbox(log_panel, fg_color="#020617", border_width=1, border_color="#1e293b")
        self.log_box.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        self.log_box.configure(state="disabled")

    def _submit_manual_command(self) -> None:
        command_text = self.command_entry.get().strip()
        if not command_text:
            return
        self.app.handle_manual_command(command_text)
        self.command_entry.delete(0, "end")

    def _apply_theme(self, theme: str) -> None:
        ctk.set_appearance_mode(theme)
        self.app.set_theme(theme)

    def _render_target_cards(self) -> None:
        for child in self.targets_frame.winfo_children():
            child.destroy()
        for row_index, (_, display_name, target_type) in enumerate(self.app.target_items()):
            card = ctk.CTkFrame(self.targets_frame, fg_color="#0f172a")
            card.grid(row=row_index, column=0, sticky="ew", padx=4, pady=4)
            card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(card, text=display_name, font=ctk.CTkFont(size=15, weight="bold")).grid(
                row=0, column=0, sticky="w", padx=12, pady=(10, 0)
            )
            ctk.CTkLabel(card, text=target_type.upper(), text_color="#60a5fa").grid(
                row=1, column=0, sticky="w", padx=12, pady=(2, 10)
            )

    def _poll_events(self) -> None:
        try:
            while True:
                event = self.app.event_queue.get_nowait()
                self._handle_event(event)
        except Empty:
            pass
        self.root.after(200, self._poll_events)

    def _handle_event(self, event: UIEvent) -> None:
        if event.kind == "status":
            listening = bool(event.payload.get("listening", False))
            message = str(event.payload.get("message", "Ready"))
            self.status_badge_text.set(_status_badge_title(message, listening))
            self.status_detail_text.set(message)
            self.status_badge.configure(fg_color=_status_color(message, listening))
            return
        if event.kind == "command":
            command_text = str(event.payload.get("command_text", ""))
            targets = [str(item) for item in event.payload.get("target_names", [])]
            results = list(event.payload.get("results", []))
            self.last_command_text.set(command_text)
            self.detected_targets_text.set(", ".join(targets) if targets else "No known targets")
            self._render_results(results)
            return
        if event.kind == "voice_error":
            self._append_log(str(event.payload.get("message", "Voice error")))
            return
        if event.kind == "log":
            self._append_log(str(event.payload.get("message", "")))
            return
        if event.kind == "theme":
            theme = str(event.payload.get("theme", "dark"))
            self.theme_var.set(theme)
            ctk.set_appearance_mode(theme)
            return
        if event.kind == "autostart":
            self.autostart_var.set(bool(event.payload.get("enabled", False)))
            return
        if event.kind == "config_reloaded":
            config = event.payload.get("config")
            if isinstance(config, AppConfig):
                self.voice_feedback_var.set(config.settings.voice_feedback)
                self.autostart_var.set(config.settings.autostart_enabled)
                self.theme_var.set(config.settings.theme)
                self._render_target_cards()

    def _render_results(self, results: list[LaunchResult]) -> None:
        lines = []
        if not results:
            lines.append("No targets matched the command.")
        else:
            for result in results:
                status = "Opened" if result.success else "Not opened"
                lines.append(f"{status}: {result.display_name}\n{result.message}")
        self.results_box.configure(state="normal")
        self.results_box.delete("1.0", "end")
        self.results_box.insert("1.0", "\n\n".join(lines))
        self.results_box.configure(state="disabled")

    def _append_log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{timestamp}] {message}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _show_window_impl(self) -> None:
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def _hide_window_impl(self) -> None:
        if self.app.tray.available:
            self.root.withdraw()
            self._append_log("Window hidden to tray.")
        else:
            self._exit_app_impl()

    def _exit_app_impl(self) -> None:
        self.app.shutdown()
        self.root.destroy()


def _status_badge_title(message: str, listening: bool) -> str:
    lowered = message.casefold()
    if listening:
        return "Listening"
    if "pause" in lowered:
        return "Paused"
    if "ready" in lowered:
        return "Ready"
    if "reload" in lowered:
        return "Reloaded"
    if "unavailable" in lowered or "failed" in lowered or "not installed" in lowered or "error" in lowered:
        return "Unavailable"
    return "Idle"


def _status_color(message: str, listening: bool) -> str:
    lowered = message.casefold()
    if listening:
        return "#10b981"
    if "unavailable" in lowered or "failed" in lowered or "not installed" in lowered or "error" in lowered:
        return "#ef4444"
    return "#f59e0b"

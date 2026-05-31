from __future__ import annotations

from collections.abc import Callable
import threading

try:
    from PIL import Image, ImageDraw
    import pystray
except ImportError:  # pragma: no cover - optional runtime dependency
    Image = None
    ImageDraw = None
    pystray = None


class TrayManager:
    def __init__(
        self,
        on_open: Callable[[], None],
        on_pause: Callable[[], None],
        on_resume: Callable[[], None],
        on_exit: Callable[[], None],
        is_listening: Callable[[], bool],
    ) -> None:
        self._on_open = on_open
        self._on_pause = on_pause
        self._on_resume = on_resume
        self._on_exit = on_exit
        self._is_listening = is_listening
        self._icon: "pystray.Icon | None" = None
        self._thread: threading.Thread | None = None

    @property
    def available(self) -> bool:
        return pystray is not None and Image is not None and ImageDraw is not None

    def start(self) -> bool:
        if not self.available:
            return False
        if self._thread is not None and self._thread.is_alive():
            return True
        self._thread = threading.Thread(target=self._run, daemon=True, name="tray-icon")
        self._thread.start()
        return True

    def stop(self) -> None:
        if self._icon is not None:
            self._icon.stop()
            self._icon = None

    def refresh(self) -> None:
        if self._icon is not None:
            self._icon.update_menu()

    def _run(self) -> None:  # pragma: no cover - UI integration
        image = _build_tray_image()
        menu = pystray.Menu(
            pystray.MenuItem("Open App", lambda: self._on_open(), default=True),
            pystray.MenuItem("Pause Listening", lambda: self._on_pause()),
            pystray.MenuItem("Resume Listening", lambda: self._on_resume()),
            pystray.MenuItem("Exit", lambda: self._on_exit()),
        )
        self._icon = pystray.Icon("smart-launcher", image, "Smart Startup Launcher", menu)
        self._icon.run()


def _build_tray_image() -> "Image.Image":  # pragma: no cover - UI integration
    image = Image.new("RGBA", (64, 64), "#111827")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((4, 4, 60, 60), radius=14, fill="#172554", outline="#60a5fa", width=2)
    draw.rectangle((16, 16, 28, 48), fill="#f8fafc")
    draw.polygon([(30, 16), (48, 32), (30, 48)], fill="#38bdf8")
    return image

from __future__ import annotations

import sys
from pathlib import Path


def _import_app() -> type["SmartLauncherApplication"]:
    # Support both:
    # - `python -m smart_launcher.main` (package context)
    # - running this file directly from an IDE (no package context)
    if __package__:
        from .app import SmartLauncherApplication  # type: ignore[import-not-found]

        return SmartLauncherApplication

    project_root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(project_root / "src"))
    from smart_launcher.app import SmartLauncherApplication  # type: ignore[import-not-found]

    return SmartLauncherApplication


def main() -> None:
    application = _import_app()()
    application.run()


if __name__ == "__main__":
    main()

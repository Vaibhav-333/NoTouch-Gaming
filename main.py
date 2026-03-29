"""Face Controller — entry point.

Usage:
    python main.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Ensure src/ is on the Python path so ``face_controller`` is importable
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

# ---------------------------------------------------------------------------
# Imports (after path fix)
# ---------------------------------------------------------------------------
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from face_controller.config.loader import ConfigLoader
from face_controller.utils.logging_setup import configure_logging
from face_controller.ui.main_window import MainWindow


def main() -> None:
    # Load configuration
    loader = ConfigLoader()
    config = loader.load()

    # Set up logging (before any logger.xxx calls)
    configure_logging(level=config.logging.level)

    import logging
    logger = logging.getLogger(__name__)
    logger.info("Face Controller v1.0.0 starting")

    # Load QSS stylesheet
    qss_path = Path(__file__).parent / "src" / "face_controller" / "ui" / "styles" / "dark_theme.qss"

    # Launch Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("Face Controller")
    app.setApplicationDisplayName("Face Controller")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("TempleRunController")

    # Apply dark theme
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))

    # Create and show main window
    window = MainWindow(config=config, loader=loader)
    window.show()

    logger.info("Qt event loop started")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

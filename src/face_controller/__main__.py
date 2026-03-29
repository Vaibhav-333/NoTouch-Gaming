"""Allow running the package directly: python -m face_controller"""

import sys
from pathlib import Path

# Add src/ to path if running as a module directly
_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(_ROOT / "src"))

from face_controller.config.loader import ConfigLoader
from face_controller.utils.logging_setup import configure_logging
from face_controller.ui.main_window import MainWindow


def main() -> None:
    from PyQt6.QtWidgets import QApplication

    loader = ConfigLoader()
    config = loader.load()
    configure_logging(level=config.logging.level)

    import logging
    logging.getLogger(__name__).info("Face Controller starting via __main__")

    qss_path = _ROOT / "src" / "face_controller" / "ui" / "styles" / "dark_theme.qss"

    app = QApplication(sys.argv)
    app.setApplicationName("Face Controller")
    app.setApplicationVersion("1.0.0")

    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))

    window = MainWindow(config=config, loader=loader)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

"""Logging configuration for Face Controller."""

from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path


def configure_logging(log_dir: Path | None = None, level: str = "INFO") -> None:
    """Set up a rotating file handler and a console handler.

    Args:
        log_dir: Directory for the log file.  Defaults to
                 ``~/.face_controller/logs``.
        level:   Root log level string, e.g. ``"DEBUG"`` or ``"INFO"``.
    """
    if log_dir is None:
        log_dir = Path.home() / ".face_controller" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / "face_controller.log"

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)-8s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Rotating file — 5 MB max, keep 3 backups
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)

    # Console — warnings and above only (no noise during normal use)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.WARNING)

    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    # Avoid adding duplicate handlers on repeated calls
    if not root.handlers:
        root.addHandler(file_handler)
        root.addHandler(console_handler)

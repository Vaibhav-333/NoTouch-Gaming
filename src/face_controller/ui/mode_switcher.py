"""Mode switcher widget — toggle between Temple Run, Demo, and Custom modes."""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QButtonGroup, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class ModeSwitcher(QWidget):
    """Three mutually-exclusive toggle buttons for selecting the control mode.

    Emits ``mode_changed(str)`` with values ``"temple_run"``, ``"demo"``,
    or ``"custom"``.
    """

    mode_changed: pyqtSignal = pyqtSignal(str)

    _MODES = [
        ("temple_run", "Game Mode", "#89b4fa"),
        ("demo",       "Demo",       "#a6e3a1"),
        ("custom",     "Custom",     "#f9e2af"),
    ]

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(4)

        header = QLabel("CONTROL MODE")
        header.setObjectName("sectionLabel")
        outer.addWidget(header)

        row = QHBoxLayout()
        row.setSpacing(6)
        self._group  = QButtonGroup(self)
        self._buttons: dict[str, QPushButton] = {}

        for idx, (mode_id, label, _color) in enumerate(self._MODES):
            btn = QPushButton(label)
            btn.setObjectName("modeBtn")
            btn.setCheckable(True)
            btn.setChecked(idx == 0)
            btn.setProperty("active", "true" if idx == 0 else "false")
            self._group.addButton(btn, idx)
            self._buttons[mode_id] = btn
            row.addWidget(btn)

        outer.addLayout(row)
        self._group.idClicked.connect(self._on_clicked)

    def _on_clicked(self, idx: int) -> None:
        mode_id = self._MODES[idx][0]
        for i, (mid, _, _) in enumerate(self._MODES):
            btn = self._buttons[mid]
            active = i == idx
            btn.setProperty("active", "true" if active else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self.mode_changed.emit(mode_id)

    def set_mode(self, mode_id: str) -> None:
        for idx, (mid, _, _) in enumerate(self._MODES):
            if mid == mode_id:
                self._group.button(idx).setChecked(True)
                self._on_clicked(idx)
                break

from __future__ import annotations

from importlib.resources import files

from qtpy.QtCore import QRect
from qtpy.QtWidgets import QVBoxLayout, QWidget
from qtpy.QtWebEngineWidgets import QWebEngineView


class BoomboxSkin(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._meter_active = False
        self._control_layout: dict[QWidget, tuple[int, int, int, int]] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.web_view = QWebEngineView(self)
        layout.addWidget(self.web_view)

        html = files("unamp").joinpath("assets", "boombox.html").read_text(
            encoding="utf-8"
        )
        self.web_view.setHtml(html)

    def set_control_layout(self, layout: dict[QWidget, tuple[int, int, int, int]]) -> None:
        self._control_layout = layout
        self._position_controls()

    def resizeEvent(self, event: object) -> None:
        super().resizeEvent(event)
        self._position_controls()

    def _position_controls(self) -> None:
        if not self._control_layout:
            return
        width = self.width()
        height = self.height()
        scale = min(width / 800, height / 520)
        offset_x = (width - 800 * scale) / 2
        offset_y = (height - 520 * scale) / 2

        for widget, (x, y, control_width, control_height) in self._control_layout.items():
            widget.setGeometry(
                round(offset_x + x * scale),
                round(offset_y + y * scale),
                round(control_width * scale),
                round(control_height * scale),
            )

    def set_meter_active(self, active: bool) -> None:
        self._meter_active = active
        state = "true" if active else "false"
        self.web_view.page().runJavaScript(
            f"document.body.classList.toggle('meter-active', {state});"
        )

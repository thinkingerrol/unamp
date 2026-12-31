from __future__ import annotations

from qtpy.QtCore import QPointF, QRectF, Qt, QTimer
from qtpy.QtGui import QColor, QPainter, QPen
from qtpy.QtWidgets import QWidget


class BoomboxSkin(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._meter_level = 0.0
        self._meter_active = False
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate_meter)
        self._timer.start(45)

    def set_meter_active(self, active: bool) -> None:
        self._meter_active = active

    def _animate_meter(self) -> None:
        if self._meter_active:
            self._meter_level = min(1.0, self._meter_level + 0.08)
        else:
            self._meter_level = max(0.0, self._meter_level - 0.12)
        self.update()

    def paintEvent(self, event: object) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#111820"))

        width = self.width()
        height = self.height()
        scale = min(width / 800, height / 520)
        painter.translate((width - 800 * scale) / 2, (height - 520 * scale) / 2)
        painter.scale(scale, scale)

        painter.setPen(QPen(QColor("#05080b"), 4))
        painter.setBrush(QColor("#343d47"))
        painter.drawRoundedRect(QRectF(24, 24, 752, 472), 26, 26)

        painter.setPen(QPen(QColor("#596979"), 2))
        painter.setBrush(QColor("#202833"))
        painter.drawRoundedRect(QRectF(40, 40, 720, 440), 20, 20)

        self._draw_speaker(painter, 128, 216)
        self._draw_speaker(painter, 672, 216)
        self._draw_display(painter)
        self._draw_handle(painter)
        self._draw_meter(painter)
        painter.end()

    def _draw_speaker(self, painter: QPainter, x: float, y: float) -> None:
        painter.setPen(QPen(QColor("#10151b"), 5))
        painter.setBrush(QColor("#090d11"))
        painter.drawEllipse(QPointF(x, y), 82, 82)
        painter.setPen(QPen(QColor("#566270"), 3))
        painter.setBrush(QColor("#1a222b"))
        painter.drawEllipse(QPointF(x, y), 66, 66)
        painter.setBrush(QColor("#080b0f"))
        painter.drawEllipse(QPointF(x, y), 46, 46)
        painter.setPen(QPen(QColor("#344150"), 2))
        for radius in (58, 48, 38):
            painter.drawEllipse(QPointF(x, y), radius, radius)

    def _draw_display(self, painter: QPainter) -> None:
        painter.setPen(QPen(QColor("#05080b"), 3))
        painter.setBrush(QColor("#071b24"))
        painter.drawRoundedRect(QRectF(242, 68, 316, 124), 12, 12)
        painter.setPen(QPen(QColor("#2dd4bf"), 1))
        painter.drawRect(QRectF(258, 84, 284, 92))

    def _draw_handle(self, painter: QPainter) -> None:
        painter.setPen(QPen(QColor("#11161c"), 12))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(QRectF(292, 18, 216, 44), 18, 18)

    def _draw_meter(self, painter: QPainter) -> None:
        painter.setPen(Qt.PenStyle.NoPen)
        for index in range(12):
            on = index / 12 <= self._meter_level
            color = QColor("#22c55e") if index < 8 else QColor("#f97316")
            painter.setBrush(color if on else QColor("#26313b"))
            painter.drawRoundedRect(QRectF(286 + index * 19, 168, 13, 7), 2, 2)

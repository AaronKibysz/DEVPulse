import time

from PySide6.QtCore import Qt, QRectF, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from devpulse.ui.theme import COLORS


class PieChartWidget(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._used = 0
        self._limit = 0
        self._title = "Context"
        self._used_color = QColor(COLORS["violet"])
        self._free_color = QColor(COLORS["bg_elevated"])
        self._text_color = QColor(COLORS["text_primary"])

        # Animated display values
        self._display_used = 0.0
        self._display_limit = 0.0
        self._target_used = 0.0
        self._target_limit = 0.0
        self._anim_from_used = 0.0
        self._anim_from_limit = 0.0
        self._anim_start = 0.0
        self._anim_duration = 260.0
        self._animating = False
        self._anim_timer = QTimer(self)
        self._anim_timer.setInterval(16)
        self._anim_timer.timeout.connect(self._step_animation)

        self.setMinimumSize(100, 100)

    def set_values(self, used: int | None, limit: int | None) -> None:
        self._target_used = float(max(used or 0, 0))
        self._target_limit = float(max(limit or 0, 0))
        self._anim_from_used = self._display_used
        self._anim_from_limit = self._display_limit
        self._anim_start = time.time() * 1000.0
        self._animating = True
        self._anim_timer.start()
        self.update()

    def set_title(self, title: str) -> None:
        self._title = title
        self.update()

    def set_colors(self, used_color: str, free_color: str, text_color: str) -> None:
        self._used_color = QColor(used_color)
        self._free_color = QColor(free_color)
        self._text_color = QColor(text_color)
        self.update()

    def _step_animation(self) -> None:
        now = time.time() * 1000.0
        t = (now - self._anim_start) / self._anim_duration
        if t >= 1.0:
            t = 1.0
            self._animating = False
            self._anim_timer.stop()
        ease = 1.0 - (1.0 - t) ** 3
        self._display_used = self._anim_from_used + (self._target_used - self._anim_from_used) * ease
        self._display_limit = self._anim_from_limit + (self._target_limit - self._anim_from_limit) * ease
        self.update()

    def paintEvent(self, event) -> None:  # type: ignore[override]
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()
        painter.fillRect(rect, Qt.transparent)

        diameter = min(rect.width(), rect.height()) - 16
        if diameter < 20:
            painter.end()
            return
        pie_rect = QRectF(
            (rect.width() - diameter) / 2,
            (rect.height() - diameter) / 2,
            diameter,
            diameter,
        )

        used = self._display_used
        limit = self._display_limit

        # Background ring
        pen = QPen(self._free_color, max(6, diameter // 12))
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawArc(pie_rect, 0, 360 * 16)

        # Progress arc
        if limit > 0:
            ratio = max(0.0, min(1.0, used / limit))
            span = int(360 * 16 * ratio)
            pen = QPen(self._used_color, max(6, diameter // 12))
            pen.setCapStyle(Qt.RoundCap)
            painter.setPen(pen)
            painter.drawArc(pie_rect, 90 * 16, -span)
            percentage = ratio * 100
            text = f"{percentage:.1f}%"
        else:
            text = "n/a"

        # Center text
        painter.setPen(QPen(self._text_color))
        font = QFont()
        font.setBold(True)
        font.setPointSize(max(10, diameter // 8))
        painter.setFont(font)
        text_rect = QRectF(rect.left(), rect.top(), rect.width(), rect.height())
        painter.drawText(text_rect, Qt.AlignCenter, text)

        painter.end()
import bisect
from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import QToolTip
import pyqtgraph as pg

from devpulse.ui.theme import COLORS

WARNING_THRESHOLD = 70.0
CRITICAL_THRESHOLD = 85.0


def apply_axis_style(plot: pg.PlotWidget) -> None:
    tick_font = QFont("Segoe UI", 8)
    label_font = QFont("Segoe UI", 8)
    for name in ("left", "bottom"):
        axis = plot.getAxis(name)
        axis.setTextPen(pg.mkPen(COLORS["text_muted"]))
        axis.setPen(pg.mkPen(COLORS["border"]))
        axis.setStyle(tickFont=tick_font)
        axis.label.setFont(label_font)
        axis.label.setDefaultTextColor(QColor(COLORS["text_secondary"]))


def format_timestamp(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp).strftime("%d/%m %H:%M:%S")


class ContextChart(pg.PlotWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._xs: list[float] = []
        self._ys: list[float] = []
        self.setAxisItems({"bottom": pg.DateAxisItem(orientation="bottom")})
        self.setBackground(COLORS["bg_card"])
        self.showGrid(x=False, y=True, alpha=0.12)
        self.setLabel("left", "Contexto", units="%", color=COLORS["text_secondary"])
        self.setLabel("bottom", "Hora", color=COLORS["text_secondary"])
        self.setYRange(0, 100)
        apply_axis_style(self)
        self.getPlotItem().legend = None
        self.setMouseEnabled(x=False, y=False)
        self.setMenuEnabled(False)
        self._hover_proxy = pg.SignalProxy(self.scene().sigMouseMoved, rateLimit=30, slot=self._on_mouse_moved)
        self._add_threshold_lines()

    def _add_threshold_lines(self) -> None:
        for value, color in ((WARNING_THRESHOLD, COLORS["yellow"]), (CRITICAL_THRESHOLD, COLORS["red"])):
            line = pg.InfiniteLine(pos=value, angle=0, pen=pg.mkPen(color, width=1, style=Qt.DashLine))
            line.setOpacity(0.35)
            self.addItem(line)

    def plot_data(self, points: list, color: str = COLORS["violet"]) -> None:
        self.clear()
        self._add_threshold_lines()
        self.setBackground(COLORS["bg_card"])
        self.setYRange(0, 100)
        self._xs = [p[0] for p in points]
        self._ys = [p[1] for p in points]
        if len(points) < 2:
            return
        curve = self.plot(self._xs, self._ys, pen=pg.mkPen(color, width=2.5))
        baseline = pg.PlotDataItem(self._xs, [0.0] * len(self._xs))
        self.addItem(pg.FillBetweenItem(curve, baseline, brush=pg.mkBrush(color + "33")))
        self.addItem(pg.ScatterPlotItem(
            [self._xs[-1]], [self._ys[-1]], size=9, pen=pg.mkPen(color, width=2),
            brush=pg.mkBrush(COLORS["bg_card"]),
        ))
        self.setXRange(self._xs[0], self._xs[-1], padding=0.02)

    def _on_mouse_moved(self, event) -> None:
        if not self._xs:
            QToolTip.hideText()
            return
        scene_pos = event[0]
        if not self.sceneBoundingRect().contains(scene_pos):
            QToolTip.hideText()
            return
        view_pos = self.getPlotItem().vb.mapSceneToView(scene_pos)
        index = bisect.bisect_left(self._xs, view_pos.x())
        candidates = [i for i in (index - 1, index) if 0 <= i < len(self._xs)]
        if not candidates:
            return
        nearest = min(candidates, key=lambda i: abs(self._xs[i] - view_pos.x()))
        text = f"{format_timestamp(self._xs[nearest])}\nContexto: {self._ys[nearest]:.1f}%"
        QToolTip.showText(self.mapToGlobal(self.mapFromScene(scene_pos).toPoint()), text, self)

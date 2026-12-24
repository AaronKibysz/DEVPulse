import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from devpulse.application.config_service import ConfigService  # noqa: E402
from devpulse.ui.charts import context_series_stats  # noqa: E402
from devpulse.ui.context_chart import ContextChart  # noqa: E402
from devpulse.ui.main_window import MainWindow  # noqa: E402
from devpulse.ui.theme import COLORS, context_usage_color  # noqa: E402


def test_series_stats_returns_last_average_and_maximum() -> None:
    points = [(1.0, 10.0), (2.0, 30.0), (3.0, 20.0)]
    assert context_series_stats(points) == (20.0, 20.0, 30.0)


def test_series_stats_is_none_without_points() -> None:
    assert context_series_stats([]) is None


@pytest.mark.parametrize(
    ("percentage", "color_key"),
    [
        (None, "text_muted"),
        (10.0, "violet"),
        (69.9, "violet"),
        (70.0, "yellow"),
        (84.9, "yellow"),
        (85.0, "red"),
    ],
)
def test_context_usage_color_follows_thresholds(percentage, color_key) -> None:
    assert context_usage_color(percentage) == COLORS[color_key]


@pytest.fixture
def chart() -> ContextChart:
    QApplication.instance() or QApplication([])
    widget = ContextChart()
    yield widget
    widget.close()


def test_chart_uses_date_axis_for_timestamps(chart: ContextChart) -> None:
    from pyqtgraph import DateAxisItem

    assert isinstance(chart.getAxis("bottom"), DateAxisItem)


def test_chart_keeps_real_timestamps_on_x_axis(chart: ContextChart) -> None:
    points = [(1_700_000_000.0, 40.0), (1_700_000_600.0, 55.0)]
    chart.plot_data(points)
    assert chart._xs == [1_700_000_000.0, 1_700_000_600.0]
    assert chart._ys == [40.0, 55.0]


def test_chart_with_one_point_draws_no_curve(chart: ContextChart) -> None:
    chart.plot_data([(1_700_000_000.0, 40.0)])
    assert len(chart._xs) == 1


@pytest.fixture
def window(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *args, **kwargs: QMessageBox.No))
    app = QApplication.instance() or QApplication([])
    config = ConfigService(tmp_path / "settings.json", tmp_path / "test.db")
    config.settings.compact_mode = False
    config.settings.reduce_motion = True
    main_window = MainWindow(config)
    main_window.show()
    app.processEvents()
    yield main_window
    main_window._quitting = True
    main_window.close()


def test_cost_without_source_shows_unavailable_state(window: MainWindow) -> None:
    window._set_cost(None)
    assert window.cost_value.text() == "No disponible"
    assert window.cost_sub.text() == "Costo no disponible en la fuente actual"


def test_reported_zero_cost_is_not_treated_as_unavailable(window: MainWindow) -> None:
    window._set_cost(0)
    assert window.cost_value.text() == "0"


def test_trend_empty_state_explains_missing_data(window: MainWindow) -> None:
    window._update_trend_chart(type("S", (), {"id": "none"})())
    assert "suficientes datos" in window.trend_status_label.text()
    assert window.trend_stats_label.text() == ""

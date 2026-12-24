import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from devpulse.application.config_service import ConfigService  # noqa: E402
from devpulse.ui.main_window import MainWindow  # noqa: E402


@pytest.fixture
def window(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *a, **k: QMessageBox.No))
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


def test_minimize_button_minimizes_window(window: MainWindow) -> None:
    window.minimize_button.click()
    assert window.isMinimized()


def test_close_button_closes_window_without_tray(window: MainWindow) -> None:
    window.close_button.click()
    assert not window.isVisible()


def test_window_buttons_have_tooltips(window: MainWindow) -> None:
    assert window.minimize_button.toolTip() == "Minimizar"
    assert window.close_button.toolTip() == "Cerrar"

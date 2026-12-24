import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox  # noqa: E402

from devpulse.application.config_service import ConfigService  # noqa: E402
from devpulse.ui.components import SectionHeader  # noqa: E402
from devpulse.ui.main_window import MainWindow  # noqa: E402
from devpulse.ui.theme import CARD_MARGINS  # noqa: E402


@pytest.fixture
def window(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *args, **kwargs: QMessageBox.No))
    app = QApplication.instance() or QApplication([])
    config = ConfigService(tmp_path / "settings.json", tmp_path / "test.db")
    config.settings.compact_mode = False
    config.settings.reduce_motion = True
    main_window = MainWindow(config)
    main_window.resize(820, 640)
    main_window.show()
    app.processEvents()
    yield main_window
    main_window._quitting = True
    main_window.close()


def test_expanded_grid_places_all_blocks_without_overlap(window: MainWindow) -> None:
    blocks = [
        window.context_card,
        window.quota_card,
        window.cost_card,
        window.charts_card,
        window.tokens_total_card,
        window.session_card,
        window.project_card,
        window.rec_card,
    ]
    rects = [block.geometry() for block in blocks]
    for index, rect in enumerate(rects):
        assert rect.width() > 0 and rect.height() > 0, blocks[index].objectName()
        for other in rects[index + 1:]:
            assert not rect.intersects(other)


def test_expanded_default_size_needs_no_vertical_scroll(window: MainWindow) -> None:
    assert window.content_widget.minimumSizeHint().height() <= window.scroll_area.viewport().height()


def test_expanded_content_stays_inside_viewport_width(window: MainWindow) -> None:
    viewport_width = window.scroll_area.viewport().width()
    right_edges = [
        window.cost_card.geometry().right(),
        window.tokens_total_card.geometry().right(),
        window.rec_card.geometry().right(),
    ]
    assert max(right_edges) <= viewport_width


def test_extra_sections_are_hidden_by_default(window: MainWindow) -> None:
    assert window.history_card.isHidden()
    assert window.tech_card.isHidden()
    assert not window.history_toggle.isChecked()
    assert not window.diagnostics_toggle.isChecked()


def test_history_toggle_shows_and_hides_history(window: MainWindow) -> None:
    window.history_toggle.setChecked(True)
    assert not window.history_card.isHidden()
    window.history_toggle.setChecked(False)
    assert window.history_card.isHidden()


def test_diagnostics_toggle_shows_and_hides_diagnostics(window: MainWindow) -> None:
    window.diagnostics_toggle.setChecked(True)
    assert not window.tech_card.isHidden()
    window.diagnostics_toggle.setChecked(False)
    assert window.tech_card.isHidden()


def test_compact_tokens_label_is_empty_without_session(window: MainWindow) -> None:
    window._update_secondary_cards(None)
    assert window.compact_tokens_label.text() == "Tokens: -"


def test_every_block_has_a_section_header(window: MainWindow) -> None:
    blocks = [
        window.context_card,
        window.quota_card,
        window.cost_card,
        window.charts_card,
        window.tokens_total_card,
        window.session_card,
        window.project_card,
        window.rec_card,
    ]
    for block in blocks:
        assert block.findChildren(SectionHeader), block.objectName() or type(block).__name__


def test_blocks_share_card_margins(window: MainWindow) -> None:
    blocks = [
        window.context_card,
        window.quota_card,
        window.cost_card,
        window.charts_card,
        window.tokens_total_card,
        window.session_card,
        window.project_card,
        window.rec_card,
    ]
    for block in blocks:
        margins = block.layout().contentsMargins()
        assert (margins.left(), margins.top(), margins.right(), margins.bottom()) == CARD_MARGINS


def test_quota_button_uses_secondary_variant(window: MainWindow) -> None:
    assert window.quota_open_btn.property("variant") == "secondary"


def test_top_bar_shows_application_title(window: MainWindow) -> None:
    assert window.app_title_label.text() == "DevPulse"

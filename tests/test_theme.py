from types import SimpleNamespace

from devpulse.config.settings import Settings
from devpulse.ui.theme import SOBER_COLORS, chart_colors, normalize_accent, secondary_accent


def _relative_luminance(hex_color: str) -> float:
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(foreground: str, background: str) -> float:
    lighter, darker = sorted(
        (_relative_luminance(foreground), _relative_luminance(background)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


def test_sober_text_meets_wcag_aa_contrast() -> None:
    for role in ("text_primary", "text_secondary", "text_muted"):
        assert _contrast(SOBER_COLORS[role], SOBER_COLORS["bg_card"]) >= 4.5, role


def test_sober_primary_button_text_meets_contrast() -> None:
    assert _contrast(SOBER_COLORS["on_accent"], SOBER_COLORS["violet"]) >= 4.5


def test_sober_chart_colors_use_card_background() -> None:
    colors = chart_colors(SimpleNamespace(theme_mode="sober", accent_color="#ff00ff"))
    assert colors["background"] == SOBER_COLORS["bg_card"]
    assert colors["primary"] == SOBER_COLORS["violet"]


def test_default_theme_is_sober() -> None:
    assert Settings.default().theme_mode == "sober"


def test_chart_colors_neon() -> None:
    settings = SimpleNamespace(theme_mode="neon", accent_color="#ff00ff")
    colors = chart_colors(settings)
    assert colors["background"] == "#131A29"
    assert "used" in colors


def test_chart_colors_classic() -> None:
    settings = SimpleNamespace(theme_mode="classic", accent_color="#2563eb")
    colors = chart_colors(settings)
    assert colors["background"] == "#F4F6FB"


def test_normalize_accent() -> None:
    assert normalize_accent("#abc") == "#aabbcc"
    assert normalize_accent("magenta") == "#ff00ff"


def test_secondary_accent() -> None:
    assert secondary_accent("#ff00ff") == "#60A5FA"
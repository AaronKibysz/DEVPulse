from typing import Dict

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication, QWidget, QGraphicsDropShadowEffect


# --- Paletas centralizadas ---
# COLORS es la paleta activa; apply_theme la actualiza según el tema elegido.
NEON_COLORS = {
    "bg_primary": "#0B1020",
    "bg_secondary": "#101827",
    "bg_card": "#131A29",
    "bg_elevated": "#1B2537",
    "bg_hover": "#222E43",
    "bg_input": "#0E1524",
    "violet": "#A855F7",
    "violet_light": "#C084FC",
    "cyan": "#60A5FA",
    "green": "#22C55E",
    "yellow": "#F59E0B",
    "red": "#EF4444",
    "text_primary": "#F8FAFC",
    "text_secondary": "#A5B0C5",
    "text_muted": "#77839A",
    "text_disabled": "#5A6578",
    "border": "#29364B",
    "border_elevated": "#35435A",
    "border_selected": "#A855F7",
    "on_accent": "#FFFFFF",
}

SOBER_COLORS = {
    "bg_primary": "#1E2430",
    "bg_secondary": "#232B38",
    "bg_card": "#2A3340",
    "bg_elevated": "#334052",
    "bg_hover": "#3B4A5E",
    "bg_input": "#1A202A",
    "violet": "#7FA7D9",
    "violet_light": "#A9C4E8",
    "cyan": "#8FB3D9",
    "green": "#7DB38A",
    "yellow": "#D9B26F",
    "red": "#C97C7C",
    "text_primary": "#EDE6D6",
    "text_secondary": "#BFB7A4",
    "text_muted": "#A39D8C",
    "text_disabled": "#6B7280",
    "border": "#3A4658",
    "border_elevated": "#4A5870",
    "border_selected": "#7FA7D9",
    "on_accent": "#1E2430",
}

COLORS = dict(NEON_COLORS)

FONT_SIZES = {"small": 11, "medium": 13, "large": 15}
FONT_FAMILY = "Segoe UI"
SPACING = {"xs": 4, "sm": 8, "md": 12, "lg": 16}
CARD_MARGINS = (12, 10, 12, 10)
RADIUS = {"control": 8, "card": 12, "chip": 6}
TEXT_ROLES = {
    "title": (1, 600, "text_primary"),
    "kpi": (7, 700, "text_primary"),
    "body": (0, 400, "text_secondary"),
    "caption": (-2, 400, "text_muted"),
}
GLOW_RADII = {"subtle": 6, "medium": 12, "strong": 20}
ACCENT_PRESETS = {
    "violet": "#A855F7",
    "magenta": "#ff00ff",
    "cyan": "#00f5ff",
    "green": "#39ff14",
}


def get_color(name: str) -> str:
    return COLORS.get(name, "#FFFFFF")


def context_usage_color(percentage: float | None) -> str:
    if percentage is None:
        return COLORS["text_muted"]
    if percentage >= 85:
        return COLORS["red"]
    if percentage >= 70:
        return COLORS["yellow"]
    return COLORS["violet"]


def text_css(role: str, font_size: str = "medium") -> str:
    offset, weight, color = TEXT_ROLES[role]
    size = FONT_SIZES.get(font_size, FONT_SIZES["medium"]) + offset
    return f"color: {COLORS[color]}; font-size: {size}px; font-weight: {weight};"


def normalize_accent(color: str) -> str:
    color = (color or "#A855F7").strip()
    if not color.startswith("#"):
        color = ACCENT_PRESETS.get(color.lower(), color)
    if len(color) == 4:
        color = "#" + "".join(part * 2 for part in color[1:])
    return color


def secondary_accent(color: str) -> str:
    color = normalize_accent(color).lower()
    violetish = {"#a855f7", "#c084fc", "#ff00ff", "#7c3aed"}
    if color in violetish:
        return "#60A5FA"
    if color == "#60a5fa":
        return "#A855F7"
    return "#60A5FA"


def classic_palette() -> QPalette:
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#F4F6FB"))
    palette.setColor(QPalette.WindowText, QColor("#111827"))
    palette.setColor(QPalette.Base, QColor("#FFFFFF"))
    palette.setColor(QPalette.AlternateBase, QColor("#EEF2F7"))
    palette.setColor(QPalette.Text, QColor("#111827"))
    palette.setColor(QPalette.Button, QColor("#E5E7EB"))
    palette.setColor(QPalette.ButtonText, QColor("#111827"))
    palette.setColor(QPalette.Highlight, QColor("#7C3AED"))
    palette.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor("#94A3B8"))
    return palette


def neon_palette(accent: str) -> QPalette:
    accent_color = QColor(normalize_accent(accent))
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(COLORS["bg_primary"]))
    palette.setColor(QPalette.WindowText, QColor(COLORS["text_primary"]))
    palette.setColor(QPalette.Base, QColor(COLORS["bg_primary"]))
    palette.setColor(QPalette.AlternateBase, QColor(COLORS["bg_secondary"]))
    palette.setColor(QPalette.Text, QColor(COLORS["text_primary"]))
    palette.setColor(QPalette.Button, QColor(COLORS["bg_card"]))
    palette.setColor(QPalette.ButtonText, QColor(COLORS["text_primary"]))
    palette.setColor(QPalette.Highlight, accent_color)
    palette.setColor(QPalette.HighlightedText, QColor(COLORS["bg_primary"]))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(COLORS["text_disabled"]))
    return palette


def chart_colors(settings) -> Dict[str, str]:
    accent = normalize_accent(getattr(settings, "accent_color", "#A855F7"))
    if getattr(settings, "theme_mode", "neon") == "sober":
        return {
            "background": SOBER_COLORS["bg_card"],
            "text": SOBER_COLORS["text_primary"],
            "grid": SOBER_COLORS["border"],
            "primary": SOBER_COLORS["violet"],
            "secondary": SOBER_COLORS["text_secondary"],
            "tertiary": SOBER_COLORS["green"],
            "muted": SOBER_COLORS["bg_elevated"],
            "used": SOBER_COLORS["violet"],
            "free": SOBER_COLORS["bg_elevated"],
        }
    if getattr(settings, "theme_mode", "neon") == "neon":
        return {
            "background": NEON_COLORS["bg_card"],
            "text": NEON_COLORS["text_primary"],
            "grid": NEON_COLORS["border"],
            "primary": NEON_COLORS["violet"],
            "secondary": NEON_COLORS["cyan"],
            "tertiary": NEON_COLORS["green"],
            "muted": NEON_COLORS["bg_card"],
            "used": NEON_COLORS["violet"],
            "free": NEON_COLORS["bg_elevated"],
        }
    return {
        "background": "#F4F6FB",
        "text": "#111827",
        "grid": "#CBD5E1",
        "primary": "#7C3AED",
        "secondary": "#2563EB",
        "tertiary": "#22C55E",
        "muted": "#E5E7EB",
        "used": "#7C3AED",
        "free": "#CBD5E1",
    }


def _base_neon_qss(accent: str, size: int) -> str:
    accent = normalize_accent(accent)
    secondary = secondary_accent(accent)
    return f"""
    QWidget {{
        color: {COLORS["text_primary"]};
        font-size: {size}px;
        font-family: "{FONT_FAMILY}", sans-serif;
    }}
    QLabel {{
        background-color: transparent;
        color: {COLORS["text_primary"]};
    }}
    QFrame[card="true"] {{
        background-color: {COLORS["bg_card"]};
        border: 1px solid {COLORS["border"]};
        border-radius: {RADIUS["card"]}px;
    }}
    QPushButton {{
        background-color: {COLORS["bg_elevated"]};
        color: {COLORS["text_primary"]};
        border: 1px solid {COLORS["border_elevated"]};
        border-radius: {RADIUS["control"]}px;
        padding: 4px 12px;
        min-height: 26px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {COLORS["bg_hover"]};
        border-color: {COLORS["border_selected"]};
    }}
    QPushButton:pressed {{
        background-color: {COLORS["bg_secondary"]};
    }}
    QPushButton:focus {{
        border: 2px solid {accent};
    }}
    QPushButton:disabled {{
        color: {COLORS["text_disabled"]};
        background-color: {COLORS["bg_secondary"]};
        border-color: {COLORS["border"]};
    }}
    QPushButton[variant="primary"] {{
        background-color: {accent};
        color: {COLORS["on_accent"]};
        border: 1px solid {accent};
    }}
    QPushButton[variant="primary"]:hover {{
        background-color: {secondary};
        border-color: {secondary};
    }}
    QPushButton[variant="primary"]:pressed {{
        background-color: {accent};
    }}
    QPushButton[variant="ghost"] {{
        background-color: transparent;
        color: {COLORS["text_secondary"]};
        border: 1px solid transparent;
    }}
    QPushButton[variant="ghost"]:hover {{
        background-color: {COLORS["bg_hover"]};
        color: {COLORS["text_primary"]};
    }}
    QPushButton[variant="danger"] {{
        background-color: {COLORS["red"]};
        color: #FFFFFF;
        border: 1px solid {COLORS["red"]};
    }}
    QPushButton[variant="danger"]:hover {{
        background-color: #DC2626;
    }}
    QLineEdit, QComboBox, QSpinBox, QPlainTextEdit {{
        background-color: {COLORS["bg_input"]};
        color: {COLORS["text_primary"]};
        border: 1px solid {COLORS["border"]};
        border-radius: 8px;
        padding: 4px 8px;
    }}
    QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QPlainTextEdit:hover {{
        border-color: {COLORS["border_elevated"]};
    }}
    QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus {{
        border: 2px solid {accent};
    }}
    QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled, QPlainTextEdit:disabled {{
        color: {COLORS["text_disabled"]};
        background-color: {COLORS["bg_secondary"]};
    }}
    QComboBox::drop-down {{
        border: none;
        width: 20px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {COLORS["bg_card"]};
        color: {COLORS["text_primary"]};
        border: 1px solid {COLORS["border"]};
        selection-background-color: {accent}33;
        selection-color: {COLORS["text_primary"]};
    }}
    QProgressBar {{
        background-color: {COLORS["bg_elevated"]};
        border: 1px solid {COLORS["border"]};
        border-radius: 6px;
        text-align: center;
        color: {COLORS["text_primary"]};
        min-height: 8px;
    }}
    QProgressBar::chunk {{
        background-color: {accent};
        border-radius: 5px;
    }}
    QScrollArea {{
        background-color: transparent;
        border: none;
    }}
    QScrollArea > QWidget > QWidget {{
        background-color: transparent;
    }}
    QScrollBar:vertical {{
        background-color: {COLORS["bg_secondary"]};
        width: 8px;
        margin: 0;
        border-radius: 4px;
    }}
    QScrollBar::handle:vertical {{
        background-color: {COLORS["border_elevated"]};
        border-radius: 4px;
        min-height: 20px;
    }}
    QScrollBar::handle:vertical:hover {{
        background-color: {accent}99;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QScrollBar:horizontal {{
        background-color: {COLORS["bg_secondary"]};
        height: 8px;
        margin: 0;
        border-radius: 4px;
    }}
    QScrollBar::handle:horizontal {{
        background-color: {COLORS["border_elevated"]};
        border-radius: 4px;
        min-width: 20px;
    }}
    QScrollBar::handle:horizontal:hover {{
        background-color: {accent}99;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0;
    }}
    QToolButton {{
        background-color: transparent;
        color: {COLORS["text_secondary"]};
        border: 1px solid transparent;
        border-radius: {RADIUS["chip"]}px;
        padding: 4px;
    }}
    QToolButton:hover {{
        background-color: {COLORS["bg_hover"]};
        color: {COLORS["text_primary"]};
    }}
    QToolButton:checked {{
        color: {accent};
    }}
    QCheckBox {{
        color: {COLORS["text_primary"]};
        spacing: 6px;
    }}
    QCheckBox::indicator {{
        width: 16px;
        height: 16px;
        border-radius: 4px;
        border: 1px solid {COLORS["border_elevated"]};
        background-color: {COLORS["bg_input"]};
    }}
    QCheckBox::indicator:checked {{
        background-color: {accent};
        border-color: {accent};
    }}
    QTabWidget::pane {{
        border: 1px solid {COLORS["border"]};
        border-radius: 8px;
        background-color: {COLORS["bg_card"]};
    }}
    QTabBar::tab {{
        background-color: {COLORS["bg_secondary"]};
        color: {COLORS["text_secondary"]};
        border: 1px solid {COLORS["border"]};
        border-radius: 6px;
        padding: 6px 10px;
        margin: 2px;
    }}
    QTabBar::tab:selected {{
        background-color: {accent};
        color: #FFFFFF;
        border-color: {accent};
    }}
    QTabBar::tab:hover {{
        color: {COLORS["text_primary"]};
    }}
    QMenu {{
        background-color: {COLORS["bg_card"]};
        color: {COLORS["text_primary"]};
        border: 1px solid {COLORS["border"]};
        border-radius: 8px;
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 12px;
        border-radius: 4px;
    }}
    QMenu::item:selected {{
        background-color: {accent}33;
        color: {COLORS["text_primary"]};
    }}
    QToolTip {{
        background-color: {COLORS["bg_elevated"]};
        color: {COLORS["text_primary"]};
        border: 1px solid {COLORS["border_elevated"]};
        border-radius: 6px;
        padding: 4px 8px;
    }}
    """


def neon_stylesheet(accent: str, glow_strength: str, font_size: str) -> str:
    size = FONT_SIZES.get(font_size, FONT_SIZES["medium"])
    return _base_neon_qss(accent, size)


def classic_stylesheet(font_size: str) -> str:
    size = FONT_SIZES.get(font_size, FONT_SIZES["medium"])
    return f"""
    QWidget {{
        font-size: {size}px;
        font-family: "{FONT_FAMILY}", sans-serif;
    }}
    QLabel {{
        background-color: transparent;
    }}
    QFrame[card="true"] {{
        background-color: #FFFFFF;
        border: 1px solid #D1D5DB;
        border-radius: 10px;
    }}
    QPushButton {{
        background-color: #F3F4F6;
        color: #111827;
        border: 1px solid #D1D5DB;
        border-radius: 8px;
        padding: 6px 12px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: #E5E7EB;
    }}
    QPushButton:pressed {{
        background-color: #D1D5DB;
    }}
    QPushButton:focus, QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QPlainTextEdit:focus {{
        border: 2px solid #7C3AED;
    }}
    QLineEdit, QComboBox, QSpinBox, QPlainTextEdit {{
        background-color: #FFFFFF;
        color: #111827;
        border: 1px solid #D1D5DB;
        border-radius: 8px;
        padding: 4px 8px;
    }}
    QProgressBar {{
        background-color: #E5E7EB;
        border: 1px solid #D1D5DB;
        border-radius: 6px;
        text-align: center;
        color: #111827;
    }}
    QProgressBar::chunk {{
        background-color: #7C3AED;
        border-radius: 5px;
    }}
    QScrollArea {{
        background-color: transparent;
        border: none;
    }}
    QScrollBar:vertical {{
        background-color: transparent;
        width: 8px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background-color: #CBD5E1;
        border-radius: 4px;
        min-height: 20px;
    }}
    QScrollBar::handle:vertical:hover {{
        background-color: #7C3AED;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QToolTip {{
        background-color: #FFFFFF;
        color: #111827;
        border: 1px solid #D1D5DB;
        border-radius: 6px;
        padding: 4px 8px;
    }}
    """


def apply_theme(app: QApplication, settings) -> None:
    from PySide6.QtGui import QFontDatabase

    app.setStyle("Fusion")
    families = QFontDatabase.families()
    family = FONT_FAMILY if FONT_FAMILY in families else app.font().family()
    app.setFont(QFont(family, FONT_SIZES.get(getattr(settings, "font_size", "medium"), FONT_SIZES["medium"])))
    mode = getattr(settings, "theme_mode", "classic")
    if mode == "classic":
        COLORS.update(NEON_COLORS)
        app.setPalette(classic_palette())
        app.setStyleSheet(classic_stylesheet(getattr(settings, "font_size", "medium")))
        return
    if mode == "sober":
        COLORS.update(SOBER_COLORS)
        accent = COLORS["violet"]
    else:
        COLORS.update(NEON_COLORS)
        accent = getattr(settings, "accent_color", "#A855F7")
    app.setPalette(neon_palette(accent))
    app.setStyleSheet(
        neon_stylesheet(
            accent,
            getattr(settings, "glow_strength", "subtle"),
            getattr(settings, "font_size", "medium"),
        )
    )


def apply_glow(widget: QWidget, settings) -> None:
    if getattr(settings, "theme_mode", "classic") != "neon":
        widget.setGraphicsEffect(None)
        return
    color = normalize_accent(getattr(settings, "accent_color", "#A855F7"))
    strength = getattr(settings, "glow_strength", "subtle")
    radius = GLOW_RADII.get(strength, GLOW_RADII["subtle"])
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(radius)
    effect.setColor(QColor(color))
    effect.setOffset(0, 0)
    widget.setGraphicsEffect(effect)


def clear_glow(widget: QWidget) -> None:
    widget.setGraphicsEffect(None)


def set_variant(button, variant: str) -> None:
    """Helper to assign a visual variant to a QPushButton via dynamic property."""
    button.setProperty("variant", variant)
    button.style().unpolish(button)
    button.style().polish(button)
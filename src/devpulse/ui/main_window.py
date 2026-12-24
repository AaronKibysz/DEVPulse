import webbrowser

from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QSize, QPoint
from PySide6.QtGui import QAction, QIcon, QPainter, QPixmap, QColor, QPalette, QShortcut, QKeySequence, QGuiApplication
import pyqtgraph as pg
import qtawesome as qta
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QPlainTextEdit,
    QComboBox,
    QLineEdit,
    QSpinBox,
    QMessageBox,
    QInputDialog,
    QCheckBox,
    QMenu,
    QSystemTrayIcon,
    QFrame,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QToolButton,
)

from devpulse.application.config_service import ConfigService
from devpulse.application.metric_history import MetricHistory
from devpulse.ui.charts import (
    context_series_stats,
    context_trend_points,
    context_values,
    sample_from_session,
    token_bar_values,
)
from devpulse.ui.pie_chart import PieChartWidget
from devpulse.ui.components import ContextProgress, QuotaCard, ContextSummary, MetricCard, SectionHeader
from devpulse.ui.context_chart import ContextChart, apply_axis_style
from devpulse.ui.theme import CARD_MARGINS, COLORS, RADIUS, apply_theme, apply_glow, chart_colors, context_usage_color, text_css
from devpulse.ui.worker import RefreshWorker


class CardFrame(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setProperty("card", True)


class MainWindow(QWidget):
    TIME_FILTERS = {"1h": 3600, "6h": 21600, "24h": 86400, "7d": 604800, "30d": 2592000}

    def __init__(self, config_service: ConfigService) -> None:
        super().__init__()
        self.config_service = config_service
        settings = config_service.settings

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.resize(settings.window_width, settings.window_height)
        if settings.window_x is not None and settings.window_y is not None:
            screen = QGuiApplication.primaryScreen()
            if screen is not None:
                geom = screen.availableGeometry()
                x = max(geom.left(), min(settings.window_x, geom.right() - self.width() + 1))
                y = max(geom.top(), min(settings.window_y, geom.bottom() - self.height() + 1))
                self.move(x, y)
            else:
                self.move(settings.window_x, settings.window_y)

        self.sessions = []
        self.instances = []
        self.metric_history = MetricHistory()
        self._password_prompted = False
        self._dragging = False
        self._drag_offset = QPoint()
        self._quitting = False
        self._controls_visible = False
        self.service_usage = None
        self._usage_url = None
        self._time_filter = "24h"

        # Hover timer
        self._hover_timer = QTimer(self)
        self._hover_timer.setInterval(120)
        self._hover_timer.timeout.connect(self._update_controls_visibility)
        self._hover_timer.start()

        # --- Compact widget ---
        self.compact_widget = QWidget()
        self.compact_widget.setMinimumSize(180, 220)
        compact_layout = QVBoxLayout(self.compact_widget)
        compact_layout.setContentsMargins(*CARD_MARGINS)
        compact_layout.setSpacing(8)
        compact_layout.setAlignment(Qt.AlignCenter)
        self.compact_chart_view = PieChartWidget()
        self.compact_chart_view.setMinimumSize(110, 110)
        self.compact_chart_view.setMaximumSize(110, 110)
        self.compact_chart_view.set_title("")
        compact_layout.addWidget(self.compact_chart_view, 0, Qt.AlignCenter)
        self.compact_tokens_label = QLabel("Tokens: -")
        self.compact_tokens_label.setStyleSheet(self._text("caption"))
        compact_layout.addWidget(self.compact_tokens_label, 0, Qt.AlignCenter)
        self.compact_quota_bar = QProgressBar()
        self.compact_quota_bar.setRange(0, 100)
        self.compact_quota_bar.setValue(0)
        self.compact_quota_bar.setTextVisible(False)
        self.compact_quota_bar.setFixedHeight(6)
        self.compact_quota_bar.setFixedWidth(130)
        compact_layout.addWidget(self.compact_quota_bar, 0, Qt.AlignCenter)
        self.compact_quota_label = QLabel("Cuota de uso: 0%")
        self.compact_quota_label.setStyleSheet(self._text("caption"))
        self.compact_quota_label.setVisible(True)
        compact_layout.addWidget(self.compact_quota_label, 0, Qt.AlignCenter)
        self.compact_status = QLabel("●")
        self.compact_status.setStyleSheet(f"color: {COLORS['green']}; font-size: 12px;")
        compact_layout.addWidget(self.compact_status, 0, Qt.AlignCenter)
        # Keep legacy labels hidden for compatibility with existing update calls
        self.compact_icon = QLabel()
        self.compact_tool = QLabel()
        self.compact_model = QLabel()
        self.compact_context_label = QLabel()
        for w in (self.compact_icon, self.compact_tool, self.compact_model, self.compact_context_label):
            w.setVisible(False)

        # Compact hover controls (overlay)
        self.compact_controls = QWidget(self.compact_widget)
        compact_controls_layout = QHBoxLayout(self.compact_controls)
        compact_controls_layout.setContentsMargins(6, 4, 6, 4)
        compact_controls_layout.setSpacing(4)
        self.compact_mode_btn = QPushButton()
        self.compact_mode_btn.setIcon(qta.icon("fa5s.expand-arrows-alt", color=COLORS["violet"]))
        self.compact_mode_btn.setToolTip("Modo")
        self.compact_mode_btn.clicked.connect(self._toggle_mode)
        self.compact_config_btn = QPushButton()
        self.compact_config_btn.setIcon(qta.icon("fa5s.cog", color=COLORS["violet"]))
        self.compact_config_btn.setToolTip("Configuración")
        self.compact_config_btn.clicked.connect(self._open_config_dialog)
        self.compact_refresh_btn = QPushButton()
        self.compact_refresh_btn.setIcon(qta.icon("fa5s.sync", color=COLORS["violet"]))
        self.compact_refresh_btn.setToolTip("Actualizar")
        self.compact_refresh_btn.clicked.connect(self._refresh)
        for btn in (self.compact_mode_btn, self.compact_config_btn, self.compact_refresh_btn):
            btn.setFixedSize(26, 26)
            compact_controls_layout.addWidget(btn)
        from devpulse.ui.theme import set_variant
        for btn in (self.compact_mode_btn, self.compact_config_btn, self.compact_refresh_btn):
            set_variant(btn, "ghost")
        self.compact_controls.setVisible(False)
        self.compact_controls.raise_()

        # --- Top bar (expanded) ---
        self.top_bar = CardFrame()
        top_layout = QHBoxLayout(self.top_bar)
        top_layout.setContentsMargins(8, 4, 8, 4)
        top_layout.setContentsMargins(12, 6, 12, 6)
        top_layout.setSpacing(8)
        self.app_icon = QLabel()
        self.app_icon.setPixmap(qta.icon("fa5s.code", color=COLORS["violet"]).pixmap(18, 18))
        top_layout.addWidget(self.app_icon)
        self.app_title_label = QLabel("DevPulse")
        self.app_title_label.setStyleSheet(self._text("title"))
        top_layout.addWidget(self.app_title_label)
        self.tool_icon = QLabel()
        self.tool_icon.setPixmap(qta.icon("fa5s.terminal", color=COLORS["text_secondary"]).pixmap(14, 14))
        top_layout.addWidget(self.tool_icon)
        self.tool_label = QLabel("OpenCode")
        self.tool_label.setStyleSheet(self._text("body"))
        top_layout.addWidget(self.tool_label)
        self.model_icon = QLabel()
        self.model_icon.setPixmap(qta.icon("fa5s.microchip", color=COLORS["text_secondary"]).pixmap(14, 14))
        top_layout.addWidget(self.model_icon)
        self.model_label = QLabel("-")
        self.model_label.setStyleSheet(self._text("body"))
        top_layout.addWidget(self.model_label)

        # Controls container (hover)
        self.controls_container = QWidget()
        controls_layout = QHBoxLayout(self.controls_container)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(4)
        self.instance_combo = QComboBox()
        self.instance_combo.setEnabled(False)
        self.session_combo = QComboBox()
        self.session_combo.setEnabled(False)
        self.refresh_button = QPushButton()
        self.refresh_button.setIcon(qta.icon("fa5s.sync", color=COLORS["violet"]))
        self.refresh_button.setToolTip("Actualizar")
        self.mode_button = QPushButton()
        self.mode_button.setIcon(qta.icon("fa5s.expand-arrows-alt", color=COLORS["violet"]))
        self.mode_button.setToolTip("Cambiar modo")
        self.config_button = QPushButton()
        self.config_button.setIcon(qta.icon("fa5s.cog", color=COLORS["violet"]))
        self.config_button.setToolTip("Configuración")
        self.console_button = QPushButton()
        self.console_button.setIcon(qta.icon("fa5s.external-link-alt", color=COLORS["violet"]))
        self.console_button.setToolTip("Consola")
        self.token_mode_combo = QComboBox()
        self.token_mode_combo.addItems(["Por muestra", "Acumulado"])
        self.token_mode_combo.setToolTip("Modalidad de tokens")
        for w in (self.instance_combo, self.session_combo, self.refresh_button, self.mode_button, self.config_button, self.console_button, self.token_mode_combo):
            controls_layout.addWidget(w)
        from devpulse.ui.theme import set_variant
        set_variant(self.refresh_button, "primary")
        set_variant(self.mode_button, "secondary")
        set_variant(self.config_button, "secondary")
        set_variant(self.console_button, "ghost")
        self.controls_container.setVisible(False)
        top_layout.addWidget(self.controls_container)
        top_layout.addStretch(1)
        self.session_status_label = QLabel("Sesión: -")
        self.session_status_label.setStyleSheet(f"color: {COLORS['green']};")
        top_layout.addWidget(self.session_status_label)
        self.last_updated_icon = QLabel()
        self.last_updated_icon.setPixmap(qta.icon("fa5s.clock", color=COLORS["text_secondary"]).pixmap(14, 14))
        top_layout.addWidget(self.last_updated_icon)
        self.last_updated_label = QLabel("Última actualización: nunca")
        self.last_updated_label.setStyleSheet(self._text("caption"))
        top_layout.addWidget(self.last_updated_label)

        top_layout.addStretch(1)

        self.minimize_button = QPushButton()
        self.minimize_button.setIcon(qta.icon("fa5s.minus", color=COLORS["text_secondary"]))
        self.minimize_button.setToolTip("Minimizar")
        self.minimize_button.setFixedSize(28, 28)
        self.minimize_button.clicked.connect(self.showMinimized)
        top_layout.addWidget(self.minimize_button)

        self.close_button = QPushButton()
        self.close_button.setIcon(qta.icon("fa5s.times", color=COLORS["text_secondary"]))
        self.close_button.setToolTip("Cerrar")
        self.close_button.setFixedSize(28, 28)
        self.close_button.clicked.connect(self.close)
        top_layout.addWidget(self.close_button)
        set_variant(self.minimize_button, "ghost")
        set_variant(self.close_button, "ghost")

        # --- Scrollable content (expanded) ---
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.content_widget = QWidget()
        self.content_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        content_palette = self.content_widget.palette()
        content_palette.setColor(QPalette.Window, QColor(COLORS["bg_primary"]))
        self.content_widget.setPalette(content_palette)
        self.content_widget.setAutoFillBackground(True)
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(4, 4, 4, 4)
        self.content_layout.setSpacing(8)

        # Bento grid: 3 columns, 3 rows
        bento = QGridLayout()
        bento.setSpacing(8)
        bento.setColumnStretch(0, 1)
        bento.setColumnStretch(1, 1)
        bento.setColumnStretch(2, 1)

        # Context and quota block
        context_block = QWidget()
        context_block_layout = QHBoxLayout(context_block)
        context_block_layout.setContentsMargins(0, 0, 0, 0)
        context_block_layout.setSpacing(12)

        # Context card
        self.context_card = CardFrame()
        self.context_card.setMinimumWidth(160)
        context_outer = QVBoxLayout(self.context_card)
        context_outer.setContentsMargins(*CARD_MARGINS)
        context_outer.setSpacing(8)
        context_outer.addWidget(SectionHeader("Contexto", "fa5s.microchip"))
        context_layout = QHBoxLayout()
        context_layout.setSpacing(12)
        context_outer.addLayout(context_layout, 1)
        self.context_ring = ContextProgress()
        self.context_ring.setMinimumSize(100, 100)
        self.context_ring.setMaximumSize(100, 100)
        context_layout.addWidget(self.context_ring)
        context_info = QVBoxLayout()
        context_info.setSpacing(4)
        self.context_pct_label = QLabel("-")
        self.context_pct_label.setStyleSheet(self._text("kpi"))
        context_info.addWidget(self.context_pct_label)
        self.context_summary = ContextSummary()
        context_info.addWidget(self.context_summary)
        context_info.addStretch(1)
        context_layout.addLayout(context_info, 1)
        context_block_layout.addWidget(self.context_card, 1)

        self.quota_card = QuotaCard()
        self.quota_card.setMinimumWidth(160)
        self.quota_open_btn = QPushButton("Abrir cuota")
        from devpulse.ui.theme import set_variant
        set_variant(self.quota_open_btn, "secondary")
        self.quota_card.layout().addWidget(self.quota_open_btn)
        context_block_layout.addWidget(self.quota_card, 1)
        bento.addWidget(context_block, 0, 0, 1, 2)

        # Tokens block: total and breakdown by type
        self.tokens_total_card = CardFrame()
        self.tokens_total_card.setMinimumWidth(150)
        ttc_layout = QVBoxLayout(self.tokens_total_card)
        ttc_layout.setContentsMargins(*CARD_MARGINS)
        ttc_layout.setSpacing(2)
        ttc_header = SectionHeader("Tokens de sesión", "fa5s.layer-group")
        ttc_layout.addWidget(ttc_header)
        self.tokens_total_value = QLabel("0")
        self.tokens_total_value.setStyleSheet(self._text("kpi"))
        ttc_layout.addWidget(self.tokens_total_value)
        self.tokens_total_sub = QLabel("Total acumulado")
        self.tokens_total_sub.setStyleSheet(self._text("caption"))
        ttc_layout.addWidget(self.tokens_total_sub)
        self.tokens_in_label = QLabel("Entrada: -")
        self.tokens_out_label = QLabel("Salida: -")
        self.tokens_cache_label = QLabel("Caché: -")
        self.tokens_reasoning_label = QLabel("Razonamiento: -")
        for lbl in (self.tokens_in_label, self.tokens_out_label, self.tokens_cache_label, self.tokens_reasoning_label):
            ttc_layout.addWidget(lbl)
        ttc_layout.addStretch(1)
        bento.addWidget(self.tokens_total_card, 1, 2)
        self.tokens_card = self.tokens_total_card

        # Cost card
        self.cost_card = CardFrame()
        self.cost_card.setMinimumWidth(150)
        cc_layout = QVBoxLayout(self.cost_card)
        cc_layout.setContentsMargins(*CARD_MARGINS)
        cc_layout.setSpacing(2)
        cc_header = SectionHeader("Costo acumulado", "fa5s.wallet")
        cc_layout.addWidget(cc_header)
        self.cost_value = QLabel("No disponible")
        self.cost_value.setStyleSheet(self._text("kpi"))
        cc_layout.addWidget(self.cost_value)
        self.cost_sub = QLabel("Costo de la sesión")
        self.cost_sub.setStyleSheet(self._text("caption"))
        cc_layout.addWidget(self.cost_sub)
        cc_layout.addStretch(1)
        bento.addWidget(self.cost_card, 0, 2)

        self.content_layout.addLayout(bento)

        # Charts card
        self.charts_card = CardFrame()
        charts_layout = QVBoxLayout(self.charts_card)
        charts_layout.setContentsMargins(*CARD_MARGINS)
        charts_layout.setSpacing(8)
        charts_header = SectionHeader("Evolución del uso de contexto", "fa5s.chart-line")
        self.charts_view_combo = QComboBox()
        self.charts_view_combo.addItems(["Contexto", "Tokens", "Actividad"])
        self.charts_view_combo.setToolTip("Vista de analitica")
        charts_header.add_action(self.charts_view_combo)
        self.time_filter_combo = QComboBox()
        self.time_filter_combo.addItems(["1h", "6h", "24h", "7d", "30d"])
        self.time_filter_combo.setCurrentText("24h")
        charts_header.add_action(self.time_filter_combo)
        charts_layout.addWidget(charts_header)
        self.trend_stats_label = QLabel("")
        self.trend_stats_label.setStyleSheet(self._text("caption"))
        charts_layout.addWidget(self.trend_stats_label)
        self.trend_chart_view = ContextChart()
        self.trend_chart_view.setMinimumHeight(92)
        charts_layout.addWidget(self.trend_chart_view, 1)
        self.token_trend_chart_view = pg.PlotWidget()
        apply_axis_style(self.token_trend_chart_view)
        self.token_trend_chart_view.setMinimumHeight(120)
        self.token_trend_chart_view.setMaximumHeight(160)
        self.token_trend_chart_view.setVisible(False)
        self.token_trend_chart_view.setMouseEnabled(x=False, y=False)
        self.token_trend_chart_view.setMenuEnabled(False)
        self.activity_label = QLabel("Actividad: sin datos suficientes.")
        self.activity_label.setWordWrap(True)
        self.activity_label.setVisible(False)
        charts_layout.addWidget(self.activity_label)
        self.trend_status_label = QLabel("")
        self.trend_status_label.setWordWrap(True)
        charts_layout.addWidget(self.trend_status_label)
        bento.addWidget(self.charts_card, 1, 0, 1, 2)
        self.charts_card.setVisible(True)

        # Session and project row (block in row 2, columns 0-1)
        secondary_row = QHBoxLayout()
        secondary_row.setSpacing(12)

        self.session_card = CardFrame()
        self.session_card.setMinimumWidth(150)
        session_layout = QVBoxLayout(self.session_card)
        session_layout.setContentsMargins(*CARD_MARGINS)
        session_layout.setSpacing(4)
        session_layout.addWidget(SectionHeader("Sesión actual", "fa5s.user"))
        self.session_model_label = QLabel("Modelo: -")
        self.session_id_label = QLabel("ID de sesión: -")
        self.session_count_label = QLabel("Sesiones activas: -")
        self.session_duration_label = QLabel("Duración: -")
        self.session_messages_label = QLabel("Mensajes: -")
        self.session_last_activity_label = QLabel("Última actividad: -")
        for lbl in (self.session_model_label, self.session_id_label, self.session_count_label, self.session_duration_label, self.session_messages_label, self.session_last_activity_label):
            session_layout.addWidget(lbl)
        session_layout.addStretch(1)
        secondary_row.addWidget(self.session_card, 1)

        self.project_card = CardFrame()
        self.project_card.setMinimumWidth(150)
        project_layout = QVBoxLayout(self.project_card)
        project_layout.setContentsMargins(*CARD_MARGINS)
        project_layout.setSpacing(4)
        project_layout.addWidget(SectionHeader("Proyecto actual", "fa5s.folder"))
        self.project_name_label = QLabel("Proyecto: -")
        self.project_dir_label = QLabel("Directorio: -")
        self.project_branch_label = QLabel("Rama Git: no disponible")
        self.project_status_label = QLabel("Estado repo: no disponible")
        for lbl in (self.project_name_label, self.project_dir_label, self.project_branch_label, self.project_status_label):
            project_layout.addWidget(lbl)
        project_layout.addStretch(1)
        secondary_row.addWidget(self.project_card, 1)

        bento.addLayout(secondary_row, 2, 0, 1, 2)

        # Recommendations card
        self.rec_card = CardFrame()
        rec_layout = QVBoxLayout(self.rec_card)
        rec_layout.setContentsMargins(*CARD_MARGINS)
        rec_layout.setSpacing(6)
        rec_layout.addWidget(SectionHeader("Recomendaciones", "fa5s.lightbulb"))
        self.rec_container = QWidget()
        self.rec_container_layout = QVBoxLayout(self.rec_container)
        self.rec_container_layout.setContentsMargins(0, 0, 0, 0)
        self.rec_container_layout.setSpacing(6)
        rec_layout.addWidget(self.rec_container)
        bento.addWidget(self.rec_card, 2, 2)

        # Extra sections, hidden until requested
        extras_row = QHBoxLayout()
        extras_row.setSpacing(8)
        self.history_toggle = QPushButton("Historial global")
        self.history_toggle.setIcon(qta.icon("fa5s.history", color=COLORS["violet"]))
        self.history_toggle.setCheckable(True)
        self.diagnostics_toggle = QPushButton("Diagnóstico")
        self.diagnostics_toggle.setIcon(qta.icon("fa5s.stethoscope", color=COLORS["violet"]))
        self.diagnostics_toggle.setCheckable(True)
        from devpulse.ui.theme import set_variant
        for btn in (self.history_toggle, self.diagnostics_toggle):
            set_variant(btn, "secondary")
            extras_row.addWidget(btn)
        extras_row.addStretch(1)
        self.content_layout.addLayout(extras_row)

        # Global history card
        self.history_card = CardFrame()
        history_layout = QVBoxLayout(self.history_card)
        history_layout.setContentsMargins(*CARD_MARGINS)
        history_layout.setSpacing(4)
        history_layout.addWidget(SectionHeader("Historial global", "fa5s.history"))
        self.history_output = QPlainTextEdit()
        self.history_output.setReadOnly(True)
        self.history_output.setMinimumHeight(60)
        from PySide6.QtGui import QFont
        self.history_output.setFont(QFont("Consolas", 10))
        history_layout.addWidget(self.history_output)
        self.history_card.setVisible(False)
        self.content_layout.addWidget(self.history_card)

        # Technical details
        self.tech_card = CardFrame()
        tech_layout = QVBoxLayout(self.tech_card)
        tech_layout.setContentsMargins(*CARD_MARGINS)
        tech_layout.setSpacing(6)
        self.tech_toggle = QToolButton()
        self.tech_toggle.setText("Detalles técnicos")
        self.tech_toggle.setCheckable(True)
        self.tech_toggle.setChecked(False)
        tech_layout.addWidget(self.tech_toggle)
        self.tech_details = QWidget()
        tech_details_layout = QVBoxLayout(self.tech_details)
        tech_details_layout.setContentsMargins(0, 0, 0, 0)
        self.details_label = QLabel("Sin sesión seleccionada")
        self.details_label.setWordWrap(True)
        tech_details_layout.addWidget(self.details_label)
        self.token_stats_label = QLabel("Tokens: -")
        self.token_stats_label.setWordWrap(True)
        tech_details_layout.addWidget(self.token_stats_label)
        self.cost_label = QLabel("Costo: -")
        self.provenance_label = QLabel("Procedencia: -")
        self.provenance_label.setWordWrap(True)
        tech_details_layout.addWidget(self.provenance_label)
        tech_details_layout.addWidget(self.cost_label)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMinimumHeight(80)
        from PySide6.QtGui import QFont
        self.output.setFont(QFont("Consolas", 11))
        tech_details_layout.addWidget(self.output)
        self.tech_details.setVisible(False)
        tech_layout.addWidget(self.tech_details)
        self.tech_card.setVisible(False)
        self.content_layout.addWidget(self.tech_card)
        self.history_toggle.toggled.connect(self.history_card.setVisible)
        self.diagnostics_toggle.toggled.connect(self.tech_card.setVisible)

        self.scroll_area.setWidget(self.content_widget)

        # --- Root layout ---
        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(0, 0, 0, 0)
        self.root_layout.setSpacing(0)
        self.scroll_area.setVisible(True)
        self.root_layout.addWidget(self.compact_widget)
        self.root_layout.addWidget(self.top_bar)
        self.root_layout.addWidget(self.scroll_area, 1)
        self.footer_label = QLabel("")
        self.footer_label.setWordWrap(True)
        self.footer_label.setVisible(False)
        self.root_layout.addWidget(self.footer_label)

        # Connections
        self.refresh_button.clicked.connect(self._refresh)
        self.mode_button.clicked.connect(self._toggle_mode)
        self.instance_combo.currentIndexChanged.connect(self._on_instance_selected)
        self.session_combo.currentIndexChanged.connect(self._on_session_selected)
        self.config_button.clicked.connect(self._open_config_dialog)
        self.console_button.clicked.connect(self._open_console)
        self.token_mode_combo.currentIndexChanged.connect(self._on_token_mode_changed)
        self.time_filter_combo.currentIndexChanged.connect(self._on_time_filter_changed)
        self.charts_view_combo.currentIndexChanged.connect(self._on_charts_view_changed)
        self.quota_open_btn.clicked.connect(self._open_usage_page)
        self.tech_toggle.toggled.connect(self.tech_details.setVisible)
        self.quota_page_btn = self.quota_open_btn
        self.usage_page_button = self.quota_open_btn

        self.worker: RefreshWorker | None = None
        self._refresh_interval = settings.refresh_interval_seconds * 1000
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh_if_idle)
        self._timer.start(self._refresh_interval)

        self._load_cached_data()
        self._confirm_detected_config()
        self._apply_mode()
        self._apply_chart_theme()
        self._apply_glow_effects()
        self._setup_shortcuts()
        self._setup_tray()

        # Compact pie colors
        self.compact_chart_view.set_colors(COLORS["violet"], COLORS["bg_elevated"], COLORS["text_primary"])

    def _text(self, role: str) -> str:
        return text_css(role, self.config_service.settings.font_size)

    def _set_connection_status(self, state: str) -> None:
        mapping = {
            "connected": ("fa5s.check-circle", "Conectado", COLORS["green"]),
            "disconnected": ("fa5s.times-circle", "Desconectado", COLORS["red"]),
            "reconnecting": ("fa5s.sync", "Reconectando...", COLORS["yellow"]),
            "error": ("fa5s.exclamation-triangle", "Error", COLORS["red"]),
        }
        icon_name, text, color = mapping.get(state, ("fa5s.question-circle", state, COLORS["text_secondary"]))
        self.session_status_label.setText(text)
        self.session_status_label.setStyleSheet(f"color: {color}; font-weight: 600;")
        try:
            self.session_status_label.setPixmap(qta.icon(icon_name, color=color).pixmap(14, 14))
        except Exception:
            pass

    # --- Hover ---
    def _update_controls_visibility(self) -> None:
        compact = self.config_service.settings.compact_mode
        # Keep controls visible while interacting with combos or popups
        interacting = False
        if not compact:
            interacting = (
                self.instance_combo.hasFocus()
                or self.session_combo.hasFocus()
                or (self.instance_combo.view() is not None and self.instance_combo.view().isVisible())
                or (self.session_combo.view() is not None and self.session_combo.view().isVisible())
                or QApplication.activePopupWidget() is not None
            )
        visible = self.underMouse() or interacting
        if visible != self._controls_visible:
            self._controls_visible = visible
            if compact:
                self.compact_controls.setVisible(visible)
                if visible:
                    self._position_compact_controls()
            else:
                self.controls_container.setVisible(visible)

    def _position_compact_controls(self) -> None:
        if not hasattr(self, "compact_controls"):
            return
        cw = self.compact_widget
        oc = self.compact_controls
        oc.adjustSize()
        x = max(0, cw.width() - oc.width() - 6)
        y = max(0, cw.height() - oc.height() - 6)
        oc.move(x, y)
        oc.raise_()

    def resizeEvent(self, event) -> None:  # type: ignore[override]
        super().resizeEvent(event)
        if getattr(self, "compact_controls", None) is not None and self.compact_controls.isVisible():
            self._position_compact_controls()

    # --- Dragging ---
    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            child = self.childAt(event.position().toPoint())
            interactive = (QPushButton, QComboBox, QLineEdit, QSpinBox, QCheckBox, QPlainTextEdit, QDialog, QToolButton, QProgressBar)
            if not isinstance(child, interactive):
                self._dragging = True
                self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._dragging:
            new_pos = event.globalPosition().toPoint() - self._drag_offset
            screen = QGuiApplication.screenAt(new_pos) or QGuiApplication.primaryScreen()
            if screen is not None:
                geom = screen.availableGeometry()
                x = max(geom.left(), min(new_pos.x(), geom.right() - self.width() + 1))
                y = max(geom.top(), min(new_pos.y(), geom.bottom() - self.height() + 1))
                self.move(x, y)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self._dragging = False
        super().mouseReleaseEvent(event)

    def paintEvent(self, event) -> None:  # type: ignore[override]
        if getattr(self.config_service.settings, "compact_mode", False):
            from PySide6.QtGui import QPainter
            painter = QPainter(self)
            painter.fillRect(self.rect(), Qt.transparent)
            painter.end()
            return
        super().paintEvent(event)

    def enterEvent(self, event) -> None:
        self._update_controls_visibility()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._update_controls_visibility()
        super().leaveEvent(event)

    # --- Config dialog (unchanged logic) ---
    def _open_config_dialog(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("Configuración")
        dialog.resize(400, 480)
        layout = QVBoxLayout(dialog)
        header = QLabel()
        header.setPixmap(qta.icon("fa5s.cog", color=COLORS["violet"]).pixmap(20, 20))
        layout.addWidget(header)
        form = QFormLayout()
        url_edit = QLineEdit(self.config_service.opencode_url())
        password_edit = QLineEdit()
        password_edit.setEchoMode(QLineEdit.Password)
        password_edit.setPlaceholderText("Dejar vacío para usar autenticación automática")
        interval_spin = QSpinBox()
        interval_spin.setMinimum(1)
        interval_spin.setMaximum(300)
        interval_spin.setValue(self.config_service.settings.refresh_interval_seconds)
        cache_sensitive_checkbox = QCheckBox("Cachear datos sensibles en memoria")
        cache_sensitive_checkbox.setChecked(self.config_service.settings.cache_sensitive_data)
        sensitive_logs_checkbox = QCheckBox("Autorizar registros sensibles")
        sensitive_logs_checkbox.setChecked(self.config_service.settings.sensitive_logs_authorized)
        data_source_combo = QComboBox()
        data_source_combo.addItems(["auto", "http", "cli"])
        data_source_combo.setCurrentText(self.config_service.settings.data_source)
        theme_combo = QComboBox()
        theme_combo.addItems(["sober", "neon", "classic"])
        theme_combo.setCurrentText(self.config_service.settings.theme_mode)
        accent_combo = QComboBox()
        accent_combo.addItem("Magenta", "#ff00ff")
        accent_combo.addItem("Cyan", "#00f5ff")
        accent_combo.addItem("Green", "#39ff14")
        idx = accent_combo.findData(self.config_service.settings.accent_color)
        if idx >= 0:
            accent_combo.setCurrentIndex(idx)
        glow_combo = QComboBox()
        glow_combo.addItems(["subtle", "medium", "strong"])
        glow_combo.setCurrentText(self.config_service.settings.glow_strength)
        font_combo = QComboBox()
        font_combo.addItems(["small", "medium", "large"])
        font_combo.setCurrentText(self.config_service.settings.font_size)
        reduce_motion_checkbox = QCheckBox("Reducir animaciones")
        reduce_motion_checkbox.setChecked(self.config_service.settings.reduce_motion)

        def sync_theme_controls() -> None:
            sober = theme_combo.currentText() == "sober"
            accent_combo.setEnabled(not sober)
            glow_combo.setEnabled(not sober)

        theme_combo.currentTextChanged.connect(lambda _text: sync_theme_controls())
        sync_theme_controls()

        form.addRow("URL de OpenCode", url_edit)
        form.addRow("Contraseña (opcional)", password_edit)
        form.addRow("Intervalo de actualización (s)", interval_spin)
        form.addRow(cache_sensitive_checkbox)
        form.addRow(sensitive_logs_checkbox)
        form.addRow("Fuente de datos", data_source_combo)
        form.addRow("Tema", theme_combo)
        form.addRow("Color de acento", accent_combo)
        form.addRow("Intensidad del brillo", glow_combo)
        form.addRow("Tamaño de fuente", font_combo)
        form.addRow(reduce_motion_checkbox)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        for btn in buttons.buttons():
            if btn.text().lower().startswith("save"):
                btn.setText("Guardar")
                btn.setIcon(qta.icon("fa5s.save", color=COLORS["violet"]))
                from devpulse.ui.theme import set_variant
                set_variant(btn, "primary")
            elif btn.text().lower().startswith("cancel"):
                btn.setText("Cancelar")
                btn.setIcon(qta.icon("fa5s.times", color=COLORS["violet"]))
                from devpulse.ui.theme import set_variant
                set_variant(btn, "secondary")
        layout.addWidget(buttons)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        if dialog.exec() != QDialog.Accepted:
            return

        url = url_edit.text().strip()
        password = password_edit.text().strip() or None
        interval = interval_spin.value()
        if not url:
            return
        try:
            from devpulse.integrations.opencode.client import OpenCodeClient

            OpenCodeClient(url)
        except Exception:
            return

        authorize_logs = sensitive_logs_checkbox.isChecked()
        pin_hash = self.config_service.settings.sensitive_log_pin_hash
        if authorize_logs and not pin_hash:
            pin, accepted = QInputDialog.getText(
                self, "Sensitive logs authorization", "Enter a PIN to authorize sensitive logs:", QLineEdit.Password
            )
            if not accepted or not pin:
                authorize_logs = False
            else:
                from devpulse.privacy import hash_pin

                pin_hash = hash_pin(pin)

        self.config_service.set_opencode_config(url, password)
        self.config_service.settings.refresh_interval_seconds = interval
        self.config_service.settings.data_source = data_source_combo.currentText()
        self.config_service.settings.cache_sensitive_data = cache_sensitive_checkbox.isChecked()
        self.config_service.settings.sensitive_logs_authorized = authorize_logs
        self.config_service.settings.sensitive_log_pin_hash = pin_hash if authorize_logs else None
        self.config_service.settings.theme_mode = theme_combo.currentText()
        self.config_service.settings.accent_color = accent_combo.currentData()
        self.config_service.settings.glow_strength = glow_combo.currentText()
        self.config_service.settings.font_size = font_combo.currentText()
        self.config_service.settings.reduce_motion = reduce_motion_checkbox.isChecked()
        self.config_service.save_settings()
        apply_theme(QApplication.instance(), self.config_service.settings)
        self._apply_chart_theme()
        self._apply_glow_effects()
        self._refresh_interval = interval * 1000
        self._timer.setInterval(self._refresh_interval)
        self._refresh()

    def _confirm_detected_config(self) -> None:
        source = self.config_service.config_source
        url = self.config_service.opencode_url()
        if source in {"environment", "service.json"}:
            answer = QMessageBox.question(
                self, "Configuración de OpenCode detectada",
                f"¿Usar la configuración detectada automáticamente?\n\nURL: {url}\nOrigen: {source}",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes,
            )
            if answer == QMessageBox.No:
                pass
        else:
            pass

    def _load_cached_data(self) -> None:
        rows = self.config_service.repository.load_latest()
        if not rows:
            return
        lines = []
        for row in rows:
            suffix = " (historical)" if row.get("is_historical") else ""
            lines.append(f"{row['session_id']} | {row['title']} | {row['model']}{suffix}")
        self.output.setPlainText("\n".join(lines))
        self.history_output.setPlainText("\n".join(lines))

    def _refresh_if_idle(self) -> None:
        if self.worker is not None and self.worker.isRunning():
            return
        self._refresh()

    def _refresh(self) -> None:
        if not self.config_service.retry_policy.allow_retry():
            self.status_label if hasattr(self, "status_label") else None
            return
        if hasattr(self, "status_label"):
            self.status_label.setText("Status: connecting...")
        self.refresh_button.setEnabled(False)
        self._set_connection_status("reconnecting")
        url = self.config_service.opencode_url()
        password = self.config_service.password
        self.worker = RefreshWorker(
            url, password,
            self.config_service.settings.selected_instance,
            self.config_service.settings.data_source,
        )
        self.worker.finished.connect(self._on_finished)
        self.worker.start()

    def _on_finished(self, instances, sessions, selected_instance_id, error, usage) -> None:
        self.refresh_button.setEnabled(True)
        self.service_usage = usage
        if error:
            self.config_service.retry_policy.record_failure()
            if self.config_service.retry_policy.blocked:
                self._timer.stop()
            self._refresh_interval = min(self._refresh_interval * 2, 60000)
            self._timer.setInterval(self._refresh_interval)
            if hasattr(self, "status_label"):
                self.status_label.setText("Status: error")
            cached = self.config_service.repository.load_latest()
            if cached:
                self.config_service.repository.mark_historical()
                if hasattr(self, "status_label"):
                    self.status_label.setText("Status: using cached data")
                lines = [f"{row['session_id']} | {row['title']} (historical)" for row in cached]
                self.output.setPlainText("\n".join(lines))
            else:
                self.output.setPlainText(str(error))
            if self._is_auth_error(error) and not self._password_prompted:
                self._prompt_password_once()
            self._set_connection_status("error")
            self._update_service_usage()
            return

        from datetime import datetime

        self.sessions = sessions
        self.instances = instances
        if selected_instance_id is not None:
            self.config_service.settings.selected_instance = selected_instance_id
        self.config_service.retry_policy.record_success()
        if hasattr(self, "status_label"):
            self.status_label.setText(f"Status: connected ({len(sessions)} sessions)")
        self.last_updated_label.setText(f"Última actualización: {datetime.now().strftime('%H:%M:%S')}")
        lines = []
        for session in sessions:
            active = "active" if session.active else "inactive"
            model = session.model.name if session.model else "unknown"
            context_text = ""
            metrics = session.context_metrics
            if metrics is not None and metrics.source != "unavailable" and metrics.used_tokens is not None:
                if metrics.limit_tokens:
                    percentage = f"{metrics.percentage:.1f}%" if metrics.percentage is not None else "n/a"
                    context_text = f" | ctx={metrics.used_tokens}/{metrics.limit_tokens} ({percentage})"
                else:
                    context_text = f" | ctx={metrics.used_tokens}"
            lines.append(
                f"{session.id} | {session.title} | {model} | "
                f"in={session.tokens.input} out={session.tokens.output} "
                f"cache={session.tokens.cache_read} | {active}{context_text}"
            )
        self.output.setPlainText("\n".join(lines))
        self.history_output.setPlainText("\n".join(lines))
        self._populate_instance_combo()
        self._populate_session_combo()
        self._refresh_interval = self.config_service.settings.refresh_interval_seconds * 1000
        self._timer.setInterval(self._refresh_interval)
        self.config_service.repository.save_sessions(sessions, is_historical=False)
        self.config_service.settings.selected_session = sessions[0].id if sessions else None
        selected_id = self.config_service.settings.selected_session
        selected_session = next((item for item in sessions if item.id == selected_id), None)
        if selected_session is not None:
            self.metric_history.add(sample_from_session(selected_session))
        self._update_selected_details()
        if any(getattr(instance, "id", "") == "opencode-cli" for instance in instances):
            self.footer_label.setText("Connected via CLI. Context % may be unavailable if model limits cannot be resolved.")
        else:
            self.footer_label.setText("Connected to OpenCode.")
        source = self.config_service.settings.data_source
        self.provenance_label.setText(f"Procedencia: {source} (oficial/calculado segun fuente)")
        self._set_connection_status("connected")
        self._update_service_usage()
        self._update_recommendations()

    def _populate_session_combo(self) -> None:
        self.session_combo.blockSignals(True)
        self.session_combo.clear()
        for session in self.sessions:
            label = session.title or session.id
            self.session_combo.addItem(label, session.id)
        self.session_combo.setEnabled(bool(self.sessions))
        selected = self.config_service.settings.selected_session
        index = -1
        if selected is not None:
            for i in range(self.session_combo.count()):
                if self.session_combo.itemData(i) == selected:
                    index = i
                    break
        if index < 0 and self.session_combo.count():
            index = 0
        if index >= 0:
            self.session_combo.setCurrentIndex(index)
        self.session_combo.blockSignals(False)
        self._update_selected_details()

    def _populate_instance_combo(self) -> None:
        self.instance_combo.blockSignals(True)
        self.instance_combo.clear()
        for instance in self.instances:
            label = instance.id
            self.instance_combo.addItem(label, instance.id)
        self.instance_combo.setEnabled(bool(self.instances))
        selected = self.config_service.settings.selected_instance
        index = -1
        if selected is not None:
            for i in range(self.instance_combo.count()):
                if self.instance_combo.itemData(i) == selected:
                    index = i
                    break
        if index < 0 and self.instance_combo.count():
            index = 0
        if index >= 0:
            self.instance_combo.setCurrentIndex(index)
        self.instance_combo.blockSignals(False)

    def _on_instance_selected(self, index: int) -> None:
        if index < 0:
            return
        instance_id = self.instance_combo.itemData(index)
        self.config_service.settings.selected_instance = instance_id
        self.config_service.save_settings()
        self._refresh()

    def _on_session_selected(self, index: int) -> None:
        if index < 0:
            return
        session_id = self.session_combo.itemData(index)
        self.config_service.settings.selected_session = session_id
        self.config_service.save_settings()
        self._update_selected_details()

    def _update_selected_details(self) -> None:
        session_id = self.session_combo.currentData()
        session = next((item for item in self.sessions if item.id == session_id), None)
        if session is None:
            self.details_label.setText("Sin sesión seleccionada")
            self._clear_charts()
            self._update_secondary_cards(None)
            return
        model = session.model.name if session.model else "unknown"
        active = "active" if session.active else "inactive"
        context_text = ""
        metrics = session.context_metrics
        if metrics is not None and metrics.source != "unavailable" and metrics.used_tokens is not None:
            if metrics.limit_tokens:
                percentage = f"{metrics.percentage:.1f}%" if metrics.percentage is not None else "n/a"
                context_text = f", context={metrics.used_tokens}/{metrics.limit_tokens} ({percentage})"
            else:
                context_text = f", context={metrics.used_tokens}"
        self.details_label.setText(
            f"Selected: {session.id} | {session.title} | {model} | "
            f"in={session.tokens.input} out={session.tokens.output} "
            f"cache={session.tokens.cache_read} | {active}{context_text}"
        )
        self._update_charts(session)
        self._update_secondary_cards(session)
        self._update_context_card(session)

    def _set_cost(self, cost) -> None:
        if cost is None:
            self.cost_value.setText("No disponible")
            self.cost_sub.setText("Costo no disponible en la fuente actual")
        else:
            self.cost_value.setText(f"{cost}")
            self.cost_sub.setText("Costo acumulado de la sesión")

    def _update_context_card(self, session) -> None:
        used, limit, percentage = context_values(session)
        if used is None:
            self.context_pct_label.setText("No disponible")
            self.context_summary.update_values(None, None, None)
            self.context_ring.set_value(None)
            return
        pct_text = f"{percentage:.1f}%" if percentage is not None else "No disponible"
        self.context_pct_label.setText(pct_text)
        self.context_summary.update_values(used, limit, percentage)
        self.context_ring.set_value(percentage if percentage is not None else 0.0)
        self.context_ring.set_label("Contexto utilizado")
        colors = chart_colors(self.config_service.settings)
        self.context_ring.set_colors(context_usage_color(percentage), colors["free"], colors["text"])

    def _update_secondary_cards(self, session) -> None:
        if session is None:
            self.tokens_in_label.setText("Entrada: -")
            self.tokens_out_label.setText("Salida: -")
            self.tokens_cache_label.setText("Caché: -")
            self.tokens_reasoning_label.setText("Razonamiento: -")
            self.tokens_total_value.setText("0")
            self.compact_tokens_label.setText("Tokens: -")
            self._set_cost(None)
            self.session_model_label.setText("Modelo: -")
            self.session_id_label.setText("ID de sesion: -")
            self.session_count_label.setText("Sesiones activas: -")
            self.session_duration_label.setText("Duración: -")
            self.session_messages_label.setText("Mensajes: -")
            self.session_last_activity_label.setText("Última actividad: -")
            self.project_name_label.setText("Proyecto: -")
            self.project_dir_label.setText("Directorio: -")
            return
        self.tokens_in_label.setText(f"Entrada: {session.tokens.input:,}")
        self.tokens_out_label.setText(f"Salida: {session.tokens.output:,}")
        self.tokens_cache_label.setText(f"Caché: {session.tokens.cache_read:,}")
        self.tokens_reasoning_label.setText(f"Razonamiento: {session.tokens.reasoning:,}")
        total = session.tokens.input + session.tokens.output + session.tokens.cache_read + session.tokens.reasoning
        self.tokens_total_value.setText(f"{total:,}")
        self.compact_tokens_label.setText(f"Tokens: {total:,}")
        model = session.model.name if session.model else "unknown"
        self.session_model_label.setText(f"Modelo: {model}")
        self.session_id_label.setText(f"ID de sesion: {session.id}")
        active_count = sum(1 for s in self.sessions if s.active)
        self.session_count_label.setText(f"Sesiones activas: {active_count}")
        if session.updated_at:
            from datetime import datetime

            try:
                dt = datetime.fromtimestamp(session.updated_at / 1000) if session.updated_at > 1e12 else datetime.fromtimestamp(session.updated_at)
                self.session_last_activity_label.setText(f"Última actividad: {dt.strftime('%H:%M:%S')}")
            except (ValueError, OSError):
                self.session_last_activity_label.setText("Última actividad: n/a")
        else:
            self.session_last_activity_label.setText("Última actividad: n/a")
        self.session_duration_label.setText("Duración: n/a")
        self.session_messages_label.setText("Mensajes: n/a")
        self.project_name_label.setText(f"Proyecto: {session.project_id or 'n/a'}")
        self.project_dir_label.setText(f"Directorio: {session.directory or 'n/a'}")

    def _update_service_usage(self) -> None:
        usage = getattr(self, "service_usage", None)
        if not isinstance(usage, dict):
            self.quota_card.set_remaining(None)
            self.quota_card.set_renewal("n/a")
            self.quota_card.set_status("No disponible")
            self.compact_quota_label.setText("Cuota de uso: 0%")
            self.compact_quota_bar.setValue(0)
            self._set_cost(None)
            return
        tokens = usage.get("tokens") or {}
        cache = tokens.get("cache") or {}
        prompts = usage.get("prompts")
        steps = usage.get("steps")
        cost = usage.get("cost")
        parts = []
        if prompts is not None:
            parts.append(f"prompts={prompts}")
        if steps is not None:
            parts.append(f"steps={steps}")
        parts.append(f"tokens in={tokens.get('input', 0)} out={tokens.get('output', 0)}")
        parts.append(f"reasoning={tokens.get('reasoning', 0)} cache={cache.get('read', 0)}")
        if cost is not None:
            parts.append(f"cost={cost}")
        self.token_stats_label.setText(
            f"Tokens: in={tokens.get('input', 0)} out={tokens.get('output', 0)} reasoning={tokens.get('reasoning', 0)} cache={cache.get('read', 0)}"
        )
        self.cost_label.setText(f"Costo: {cost if cost is not None else '-'}")
        self._set_cost(cost)

        limits = usage.get("limits") or {}
        data = limits.get("data", limits) if isinstance(limits, dict) else {}
        if not isinstance(data, dict):
            data = {}
        self._usage_url = data.get("usageURL") or data.get("usage_url")
        go = data.get("go") or {}
        rolling = go.get("rolling") or {}
        weekly = go.get("weekly") or {}
        monthly = go.get("monthly") or {}
        def remaining(item):
            pct = item.get("percent")
            if pct is None:
                return "n/a"
            return f"{max(0, 100 - int(pct))}%"
        def reset_text(item):
            ts = item.get("resetsAt") or item.get("resets_at")
            if not ts:
                return "n/a"
            try:
                from datetime import datetime
                return datetime.fromtimestamp(int(ts) / 1000).strftime("%Y-%m-%d %H:%M")
            except (ValueError, OSError):
                return str(ts)
        limited = go.get("limited") if isinstance(go.get("limited"), bool) else None
        # Update QuotaCard with monthly remaining
        monthly_pct = monthly.get("percent")
        if monthly_pct is None:
            self.quota_card.set_remaining(None)
        else:
            self.quota_card.set_remaining(max(0, 100 - int(monthly_pct)))
        self.quota_card.set_renewal(reset_text(monthly))
        if limited is True:
            self.quota_card.set_status("Limited")
        elif limited is False:
            self.quota_card.set_status("Not limited")
        else:
            self.quota_card.set_status("Unknown")
        mr = remaining(monthly)
        self.compact_quota_label.setText("Quota:")
        monthly_pct = monthly.get("percent")
        if monthly_pct is None:
            self.compact_quota_bar.setValue(0)
            self.compact_quota_label.setText("Cuota de uso: n/a")
        else:
            remaining = max(0, 100 - int(monthly_pct))
            self.compact_quota_bar.setValue(remaining)
            self.compact_quota_label.setText(f"Cuota de uso: {remaining}%")

    def _update_recommendations(self) -> None:
        items: list[tuple[str, str]] = []
        session = next((item for item in self.sessions if item.id == self.session_combo.currentData()), None)
        if session is not None:
            metrics = session.context_metrics
            if metrics is not None and metrics.percentage is not None:
                if metrics.percentage >= 85:
                    items.append(("El contexto está llegando al límite. Considerá resumir la conversación.", "warning"))
                elif metrics.percentage >= 70:
                    items.append(("El contexto está creciendo. Monitoreá el consumo.", "info"))
        usage = getattr(self, "service_usage", None)
        if isinstance(usage, dict):
            limits = usage.get("limits") or {}
            data = limits.get("data", limits) if isinstance(limits, dict) else {}
            go = data.get("go") if isinstance(data, dict) else None
            if isinstance(go, dict):
                monthly = go.get("monthly") or {}
                pct = monthly.get("percent")
                if pct is not None and int(pct) >= 80:
                    items.append(("La cuota de uso está próxima a agotarse.", "warning"))

        layout = self.rec_container_layout
        while layout.count():
            taken = layout.takeAt(0)
            widget = taken.widget() if taken is not None else None
            if widget is not None:
                widget.deleteLater()

        if not items:
            empty = QLabel("Sin recomendaciones por el momento.")
            empty.setStyleSheet(self._text("caption"))
            layout.addWidget(empty)
            return

        severity_color = {"info": COLORS["cyan"], "warning": COLORS["yellow"], "critical": COLORS["red"]}
        severity_icon = {"info": "fa5s.info-circle", "warning": "fa5s.exclamation-triangle", "critical": "fa5s.times-circle"}
        for message, severity in items:
            frame = QFrame()
            frame.setStyleSheet(f"background-color: {COLORS['bg_elevated']}; border: 1px solid {COLORS['border']}; border-radius: {RADIUS['control']}px;")
            row = QHBoxLayout(frame)
            row.setContentsMargins(8, 6, 8, 6)
            row.setSpacing(8)
            icon = QLabel()
            color = severity_color.get(severity, COLORS["violet"])
            icon.setPixmap(qta.icon(severity_icon.get(severity, "fa5s.info-circle"), color=color).pixmap(14, 14))
            row.addWidget(icon)
            text = QLabel(message)
            text.setWordWrap(True)
            text.setStyleSheet(self._text("body"))
            row.addWidget(text, 1)
            layout.addWidget(frame)

    def _update_charts(self, session) -> None:
        self._update_compact_chart(session)
        self._update_context_pie(session)
        self._update_trend_chart(session)
        self._update_token_trend_chart(session)

    def _update_compact_chart(self, session) -> None:
        colors = chart_colors(self.config_service.settings)
        used, limit, _percentage = context_values(session)
        self.compact_chart_view.set_values(used, limit)
        self.compact_chart_view.set_title("")
        self.compact_chart_view.set_colors(colors["used"], colors["free"], colors["text"])
        if _percentage is not None:
            self.compact_context_label.setText(f"{_percentage:.1f}%")
        else:
            self.compact_context_label.setText("n/a")

    def _update_context_pie(self, session) -> None:
        colors = chart_colors(self.config_service.settings)
        used, limit, percentage = context_values(session)
        self.context_pie_view if hasattr(self, "context_pie_view") else None
        # context ring already updated in _update_context_card

    def _update_trend_chart(self, session) -> None:
        colors = chart_colors(self.config_service.settings)
        points = context_trend_points(self.metric_history.samples(session.id))
        window = self.TIME_FILTERS.get(self._time_filter, 86400)
        now = points[-1][0] if points else None
        if now is not None:
            cutoff = now - window
            points = [p for p in points if p[0] >= cutoff]
        stats = context_series_stats(points)
        if stats is not None:
            last, average, maximum = stats
            self.trend_stats_label.setText(
                f"Último: {last:.1f}%    Promedio: {average:.1f}%    Máximo: {maximum:.1f}%"
            )
        else:
            self.trend_stats_label.setText("")
        note = "Datos desde el inicio de la aplicación (máximo 50 muestras por sesión)."
        if len(points) >= 2:
            self.trend_chart_view.plot_data(points, color=colors["primary"])
            self.trend_status_label.setText(note)
        else:
            self.trend_chart_view.plot_data([], color=colors["primary"])
            self.trend_status_label.setText(
                "Aún no hay suficientes datos para representar la evolución del contexto. " + note
            )

    def _update_token_trend_chart(self, session) -> None:
        colors = chart_colors(self.config_service.settings)
        self.token_trend_chart_view.clear()
        self.token_trend_chart_view.setBackground(colors["background"])
        samples = self.metric_history.samples(session.id)
        window = self.TIME_FILTERS.get(self._time_filter, 86400)
        if samples:
            now = samples[-1].timestamp
            cutoff = now - window
            samples = [s for s in samples if s.timestamp >= cutoff]
        if not samples:
            self.token_trend_chart_view.setTitle("Tokens (entrada/salida)", color=colors["text"])
            self.token_trend_chart_view.showGrid(x=True, y=True, alpha=0.15)
            return
        first = samples[0].timestamp
        xs = [max(0.0, (s.timestamp - first) / 60.0) for s in samples]
        mode = self.token_mode_combo.currentText()
        if mode == "Acumulado":
            ys_in, ys_out = [], []
            ci, co = 0, 0
            for s in samples:
                ci += s.input_tokens
                co += s.output_tokens
                ys_in.append(ci)
                ys_out.append(co)
        else:
            ys_in = [s.input_tokens for s in samples]
            ys_out = [s.output_tokens for s in samples]

        curve_in = self.token_trend_chart_view.plot(
            xs, ys_in, pen=pg.mkPen(colors["primary"], width=2.5), symbol="o", symbolSize=5,
            symbolBrush=colors["primary"], name="Input",
        )
        curve_out = self.token_trend_chart_view.plot(
            xs, ys_out, pen=pg.mkPen(colors["secondary"], width=2.5), symbol="s", symbolSize=5,
            symbolBrush=colors["secondary"], name="Output",
        )
        base = pg.PlotDataItem(xs, [0.0] * len(xs))
        self.token_trend_chart_view.addItem(pg.FillBetweenItem(curve_in, base, brush=pg.mkBrush(colors["primary"] + "22")))
        base2 = pg.PlotDataItem(xs, [0.0] * len(xs))
        self.token_trend_chart_view.addItem(pg.FillBetweenItem(curve_out, base2, brush=pg.mkBrush(colors["secondary"] + "22")))
        title_suffix = "acumulado" if mode == "Acumulado" else "por muestra"
        self.token_trend_chart_view.setTitle(f"Tokens (entrada/salida) - {title_suffix}", color=colors["text"])
        self.token_trend_chart_view.showGrid(x=True, y=True, alpha=0.15)
        self.token_trend_chart_view.setLabel("left", "Tokens", color=colors["text"])
        self.token_trend_chart_view.setLabel("bottom", "Minutes", color=colors["text"])
        if xs:
            self.token_trend_chart_view.setXRange(0, max(xs) if max(xs) > 0 else 1, padding=0.05)
        all_ys = ys_in + ys_out
        if all_ys:
            self.token_trend_chart_view.setYRange(0, max(all_ys) if max(all_ys) > 0 else 1, padding=0.05)
        for name in ("left", "bottom"):
            self.token_trend_chart_view.getAxis(name).setTextPen(pg.mkPen(colors["text"]))
            self.token_trend_chart_view.getAxis(name).setPen(pg.mkPen(colors["grid"]))
        if self.token_trend_chart_view.getPlotItem().legend is None:
            self.token_trend_chart_view.addLegend(offset=(10, 10))

    def _on_token_mode_changed(self, index: int) -> None:
        session = next((item for item in self.sessions if item.id == self.session_combo.currentData()), None)
        if session is not None:
            self._update_token_trend_chart(session)

    def _on_time_filter_changed(self, index: int) -> None:
        self._time_filter = self.time_filter_combo.currentText()
        session = next((item for item in self.sessions if item.id == self.session_combo.currentData()), None)
        if session is not None:
            self._update_trend_chart(session)
            self._update_token_trend_chart(session)

    def _on_charts_view_changed(self, index: int) -> None:
        view = self.charts_view_combo.currentText()
        self.trend_chart_view.setVisible(view == "Contexto")
        self.token_trend_chart_view.setVisible(view == "Tokens")
        self.activity_label.setVisible(view == "Actividad")
        if view == "Actividad":
            self.activity_label.setText(
                f"Ultima actualizacion: {self.last_updated_label.text()}\\n"
                f"Sesiones activas: {sum(1 for s in self.sessions if s.active)}"
            )

    def _open_usage_page(self) -> None:
        url = getattr(self, "_usage_url", None) or "https://opencode.ai/console/"
        webbrowser.open(url)

    def _open_console(self) -> None:
        answer = QMessageBox.question(
            self, "Consola de OpenCode (opcional)",
            "¿Desea abrir la consola de OpenCode en el navegador?\n\n"
            "DevPulse no almacenará credenciales.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if answer == QMessageBox.Yes:
            webbrowser.open("https://opencode.ai/console/")

    def _prompt_password_once(self) -> None:
        self._password_prompted = True
        password, accepted = QInputDialog.getText(
            self, "Autenticación de OpenCode", "Se requiere contraseña. Ingrésala para esta sesión:", QLineEdit.Password
        )
        if accepted and password:
            self.config_service.password = password
            self._refresh()
        else:
            pass

    def _is_auth_error(self, error: object) -> bool:
        text = str(error).lower()
        return "401" in text or "unauthorized" in text or "forbidden" in text or "403" in text

    def _toggle_mode(self) -> None:
        settings = self.config_service.settings
        settings.compact_mode = not settings.compact_mode
        self.config_service.save_settings()
        self._apply_mode()
        session = next((item for item in self.sessions if item.id == self.session_combo.currentData()), None)
        if session is not None:
            self._update_charts(session)
        if settings.compact_mode:
            pass
        else:
            pass

    def _apply_mode(self) -> None:
        compact = self.config_service.settings.compact_mode
        self.compact_widget.setVisible(compact)
        self.top_bar.setVisible(not compact)
        self.scroll_area.setVisible(not compact)
        if compact:
            self.setMinimumSize(180, 220)
            target = QSize(180, 220)
            self.setAttribute(Qt.WA_TranslucentBackground, True)
            self.setAttribute(Qt.WA_NoSystemBackground, True)
            pal = self.palette()
            pal.setColor(QPalette.Window, QColor(0, 0, 0, 0))
            self.setPalette(pal)
            self.setStyleSheet("background-color: transparent;")
            self.compact_widget.setStyleSheet("background-color: transparent;")
            self.compact_widget.setAttribute(Qt.WA_TranslucentBackground, True)
            self.compact_widget.setAutoFillBackground(False)
            self.setAutoFillBackground(False)
            self.compact_chart_view.setGraphicsEffect(None)
            self.compact_chart_view.update()
        else:
            self.setMinimumSize(800, 480)
            target = QSize(820, 640)
            self.setAttribute(Qt.WA_TranslucentBackground, False)
            self.setAttribute(Qt.WA_NoSystemBackground, False)
            apply_theme(QApplication.instance(), self.config_service.settings)
            self.setStyleSheet("")
            self.compact_widget.setStyleSheet("")
            self.compact_widget.setAttribute(Qt.WA_TranslucentBackground, False)
            self.compact_widget.setAutoFillBackground(True)
            self.setAutoFillBackground(True)
        if self.config_service.settings.reduce_motion:
            self.resize(target)
            return
        animation = QPropertyAnimation(self, b"size")
        animation.setDuration(180)
        animation.setStartValue(self.size())
        animation.setEndValue(target)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.start()
        self._mode_animation = animation

    def _setup_tray(self) -> None:
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self._tray_icon = QSystemTrayIcon(qta.icon("fa5s.code", color=COLORS["violet"]), self)
        menu = QMenu(self)
        show_action = QAction("Mostrar", self)
        hide_action = QAction("Ocultar", self)
        quit_action = QAction("Salir", self)
        show_action.triggered.connect(self.show)
        hide_action.triggered.connect(self.hide)
        quit_action.triggered.connect(self._quit_app)
        menu.addAction(show_action)
        menu.addAction(hide_action)
        menu.addAction(quit_action)
        self._tray_icon.setContextMenu(menu)
        self._tray_icon.show()

    def _quit_app(self) -> None:
        self._quitting = True
        self.close()

    def _clear_charts(self) -> None:
        self.trend_chart_view.clear()
        self.token_trend_chart_view.clear()
        self.compact_chart_view.set_values(None, None)
        self.context_ring.set_value(None)

    def _apply_chart_theme(self) -> None:
        colors = chart_colors(self.config_service.settings)
        self.trend_chart_view.setBackground(colors["background"])
        self.token_trend_chart_view.setBackground(colors["background"])
        self.compact_chart_view.set_colors(colors["used"], colors["free"], colors["text"])
        self.context_ring.set_colors(colors["used"], colors["free"], colors["text"])

    def _apply_glow_effects(self) -> None:
        settings = self.config_service.settings
        cards = []
        for child in self.findChildren(CardFrame):
            cards.append(child)
        for card in cards:
            apply_glow(card, settings)
        for widget in (self.context_ring, self.trend_chart_view):
            apply_glow(widget, settings)
        # Keep compact chart clean (no glow) to avoid foggy rendering on transparent background
        self.compact_chart_view.setGraphicsEffect(None)
        if settings.theme_mode != "neon":
            for button in (self.refresh_button, self.mode_button, self.config_button, self.quota_open_btn, self.usage_page_button, self.console_button):
                button.setGraphicsEffect(None)

    def _setup_shortcuts(self) -> None:
        refresh_shortcut = QShortcut(QKeySequence("Ctrl+R"), self)
        refresh_shortcut.activated.connect(self._refresh)
        mode_shortcut = QShortcut(QKeySequence("Ctrl+M"), self)
        mode_shortcut.activated.connect(self._toggle_mode)

    def closeEvent(self, event) -> None:
        if getattr(self, "_tray_icon", None) is not None and not self._quitting:
            self.hide()
            event.ignore()
            return
        settings = self.config_service.settings
        settings.window_width = self.width()
        settings.window_height = self.height()
        settings.window_x = self.x()
        settings.window_y = self.y()
        self._timer.stop()
        self.config_service.save_settings()
        self.config_service.close()
        super().closeEvent(event)
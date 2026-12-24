import sys

from devpulse.logging import configure_logging

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from devpulse.application.config_service import ConfigService
from devpulse.ui.main_window import MainWindow
from devpulse.ui.theme import apply_theme


def _check_for_updates() -> None:
    """Verifica si hay una versión nueva y notifica al usuario."""
    from devpulse.updater import check_for_update, get_update_notice

    release_info = check_for_update()
    if release_info is None:
        return
    reply = QMessageBox.question(
        None,
        "Actualización disponible",
        get_update_notice(release_info)
        + "\n\n¿Desea abrir la página de descargas?",
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.No,
    )
    if reply == QMessageBox.Yes:
        import webbrowser

        webbrowser.open(release_info.html_url)


def main() -> int:
    configure_logging()
    app = QApplication(sys.argv)
    from pathlib import Path
    from PySide6.QtGui import QFontDatabase

    font_path = Path(__file__).resolve().parent / "resources" / "fonts" / "InterVariable.ttf"
    if font_path.exists():
        QFontDatabase.addApplicationFont(str(font_path))
    config_service = ConfigService()
    apply_theme(app, config_service.settings)
    window = MainWindow(config_service)
    window.show()
    # Verificar actualizaciones después de mostrar la ventana (no bloqueante)
    QTimer.singleShot(2000, _check_for_updates)
    result = app.exec()
    config_service.close()
    return result


if __name__ == "__main__":
    raise SystemExit(main())

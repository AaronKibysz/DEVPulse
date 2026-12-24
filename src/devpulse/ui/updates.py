import os
import tempfile
import webbrowser
from pathlib import Path

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QMessageBox

from devpulse.logging import get_logger
from devpulse.ui.worker import UpdateCheckWorker, UpdateDownloadWorker
from devpulse.updater import ReleaseInfo, RELEASES_PAGE, update_message

logger = get_logger(__name__)

UPDATE_DIRECTORY = Path(tempfile.gettempdir()) / "DevPulse-update"


class UpdateController(QObject):
    def __init__(self, window) -> None:
        super().__init__(window)
        self._window = window
        self._check_worker: UpdateCheckWorker | None = None
        self._download_worker: UpdateDownloadWorker | None = None

    def start_check(self) -> None:
        self._check_worker = UpdateCheckWorker()
        self._check_worker.finished.connect(self._on_checked)
        self._check_worker.start()

    def _on_checked(self, release: ReleaseInfo | None) -> None:
        if release is None:
            return
        box = QMessageBox(self._window)
        box.setWindowTitle("Actualización disponible")
        box.setText(update_message(release))
        install = box.addButton("Actualizar ahora", QMessageBox.AcceptRole)
        box.addButton("Más tarde", QMessageBox.RejectRole)
        box.setDefaultButton(install)
        box.exec()
        if box.clickedButton() is not install:
            return
        if release.asset_url and release.checksums_url and hasattr(os, "startfile"):
            self._download(release)
        else:
            webbrowser.open(release.html_url or RELEASES_PAGE)

    def _download(self, release: ReleaseInfo) -> None:
        self._download_worker = UpdateDownloadWorker(release, UPDATE_DIRECTORY)
        self._download_worker.finished.connect(self._on_downloaded)
        self._download_worker.start()

    def _on_downloaded(self, path, error: str) -> None:
        if path is None:
            logger.warning("Update could not be installed: %s", error)
            QMessageBox.warning(
                self._window,
                "No se pudo actualizar",
                f"{error}\n\nDescargue la versión manualmente desde:\n{RELEASES_PAGE}",
            )
            return
        logger.info("Launching update installer %s", path)
        os.startfile(str(path))
        self._window._quit_app()

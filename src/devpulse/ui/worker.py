import json
import subprocess
import time
from typing import Any, Optional

from devpulse.application.monitor_service import MonitorService
from devpulse.domain.models import ContextMetrics
from devpulse.integrations.opencode.cli_integration import OpenCodeCliIntegration
from devpulse.integrations.opencode.integration import OpenCodeIntegration
from devpulse.logging import get_logger
from PySide6.QtCore import QThread, Signal


logger = get_logger(__name__)

_HTTP_UNAVAILABLE_UNTIL: float = 0.0
_HTTP_CACHE_SECONDS = 300.0


class RefreshWorker(QThread):
    finished = Signal(object, object, object, object, object)

    def __init__(
        self,
        base_url: str,
        password: str | None = None,
        selected_instance_id: str | None = None,
        data_source: str = "auto",
    ) -> None:
        super().__init__()
        self.base_url = base_url
        self.password = password
        self.selected_instance_id = selected_instance_id
        self.data_source = data_source

    def run(self) -> None:
        try:
            integration = self._create_integration()
            service = MonitorService(integration)
            instances = service.detect()
            if not instances:
                logger.info("No OpenCode instance detected")
                self.finished.emit([], [], None, "No OpenCode instance detected", None)
                return
            instance = self._select_instance(instances)
            sessions = service.sessions(instance)
            active_ids = service.active_ids(instance)
            for session in sessions:
                session.active = session.id in active_ids
                try:
                    session.context_metrics = service.context_for(instance, session)
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Context calculation failed for %s: %s", session.id, exc)
                    session.context_metrics = ContextMetrics(source="unavailable")
            usage = self._service_usage() or {}
            try:
                limits = integration.get_usage_limits()
            except Exception:  # noqa: BLE001
                limits = {}
            if limits:
                usage["limits"] = limits
            logger.info("Refreshed %d sessions from %s", len(sessions), instance.id)
            self.finished.emit(instances, sessions, instance.id, None, usage)
        except Exception as exc:  # noqa: BLE001
            logger.warning("Refresh failed: %s", exc)
            self.finished.emit([], [], None, str(exc), None)

    def _service_usage(self) -> Optional[dict[str, Any]]:
        try:
            result = subprocess.run(
                ["opencode", "stats", "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8-sig",
                timeout=10.0,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        if result.returncode != 0:
            return None
        try:
            data = json.loads(result.stdout[result.stdout.find("{") :])
        except (ValueError, json.JSONDecodeError):
            return None
        if not isinstance(data, dict):
            return None
        return data

    def _create_integration(self):
        if self.data_source == "cli":
            return OpenCodeCliIntegration()
        if self.data_source == "http":
            return OpenCodeIntegration(self.base_url, self.password)
        global _HTTP_UNAVAILABLE_UNTIL
        if time.monotonic() < _HTTP_UNAVAILABLE_UNTIL:
            return OpenCodeCliIntegration()
        try:
            integration = OpenCodeIntegration(self.base_url, self.password)
            integration.detect_instances()
            _HTTP_UNAVAILABLE_UNTIL = 0.0
            return integration
        except Exception as exc:  # noqa: BLE001
            logger.debug("HTTP source unavailable, falling back to CLI: %s", exc)
            _HTTP_UNAVAILABLE_UNTIL = time.monotonic() + _HTTP_CACHE_SECONDS
            return OpenCodeCliIntegration()

    def _select_instance(self, instances):
        if self.selected_instance_id is not None:
            for instance in instances:
                if instance.id == self.selected_instance_id:
                    return instance
        return instances[0]


class UpdateCheckWorker(QThread):
    finished = Signal(object)

    def run(self) -> None:
        from devpulse.updater import check_for_update

        try:
            release = check_for_update()
        except Exception as exc:  # noqa: BLE001
            logger.debug("Update check failed: %s", exc)
            release = None
        self.finished.emit(release)


class UpdateDownloadWorker(QThread):
    finished = Signal(object, str)

    def __init__(self, release, directory) -> None:
        super().__init__()
        self.release = release
        self.directory = directory

    def run(self) -> None:
        from devpulse.updater import install_package

        try:
            path = install_package(self.release, self.directory)
            self.finished.emit(path, "")
        except Exception as exc:  # noqa: BLE001
            logger.warning("Update download failed: %s", exc)
            self.finished.emit(None, str(exc))
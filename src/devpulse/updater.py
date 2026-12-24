"""Mecanismo de autoactualización desde GitHub Releases.

Consulta la API de GitHub para detectar si existe una versión más reciente
de la aplicación y, en caso afirmativo, permite descargar el instalador.
No realiza cambios silenciosos: el usuario debe aceptar la descarga e
instalación.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import httpx

from devpulse.version import __version__

GITHUB_REPO = "AaronKibysz/DEVPulse"
GITHUB_API_LATEST = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"


def is_running_as_frozen() -> bool:
    """Devuelve True si la aplicación está empaquetada con PyInstaller."""
    return getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")


def current_version() -> str:
    """Devuelve la versión actual de la aplicación."""
    return __version__


@dataclass
class ReleaseInfo:
    """Información de un release de GitHub."""

    tag_name: str
    version: str
    name: str
    body: str
    published_at: str
    html_url: str
    asset_url: Optional[str]
    asset_name: Optional[str]


def _parse_version(version_str: str) -> tuple[int, ...]:
    """Convierte una cadena de versión (ej. '1.2.3') en una tupla de enteros."""
    parts = version_str.lstrip("v").split(".")
    result: list[int] = []
    for part in parts:
        num = ""
        for ch in part:
            if ch.isdigit():
                num += ch
        result.append(int(num) if num else 0)
    return tuple(result)


def _is_newer(latest: str, current: str) -> bool:
    """Devuelve True si `latest` es mayor que `current`."""
    return _parse_version(latest) > _parse_version(current)


def check_for_update(timeout: float = 10.0) -> Optional[ReleaseInfo]:
    """Consulta la API de GitHub para buscar un release más reciente.

    Devuelve None si no hay conexión, si la respuesta es inválida o si
    ya se tiene la versión más reciente.
    """
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            headers = {"Accept": "application/vnd.github+json"}
            response = client.get(GITHUB_API_LATEST, headers=headers)
            if response.status_code != 200:
                return None
            data = response.json()
    except (httpx.RequestError, ValueError, OSError):
        return None

    tag_name = data.get("tag_name", "")
    if not tag_name:
        return None

    release_version = tag_name.lstrip("v")
    if not _is_newer(release_version, __version__):
        return None

    # Buscar el primer asset que sea un instalador de Windows o un ZIP
    asset_url: Optional[str] = None
    asset_name: Optional[str] = None
    for asset in data.get("assets", []) or []:
        name = (asset.get("name") or "").lower()
        if name.endswith((".exe", ".msi", ".zip")):
            asset_url = asset.get("browser_download_url")
            asset_name = asset.get("name")
            break

    return ReleaseInfo(
        tag_name=tag_name,
        version=release_version,
        name=data.get("name", tag_name),
        body=data.get("body", "") or "",
        published_at=data.get("published_at", ""),
        html_url=data.get("html_url", ""),
        asset_url=asset_url,
        asset_name=asset_name,
    )


def download_update(
    url: str,
    destination: Path,
    timeout: float = 60.0,
) -> Path:
    """Descarga el archivo de actualización en `destination` y devuelve su ruta."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        with client.stream("GET", url) as response:
            response.raise_for_status()
            with open(destination, "wb") as f:
                for chunk in response.iter_bytes():
                    f.write(chunk)
    return destination


def get_update_notice(release_info: ReleaseInfo) -> str:
    """Genera un mensaje legible para notificar al usuario sobre la actualización."""
    lines = [
        f"Hay una versión nueva de DevPulse disponible: {release_info.version}",
        f"(versión instalada: {__version__})",
    ]
    if release_info.body:
        lines.append("")
        lines.append(release_info.body[:500])
    return "\n".join(lines)

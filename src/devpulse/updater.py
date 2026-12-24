"""Comprobación y descarga de actualizaciones desde GitHub Releases.

La aplicación consulta la última release publicada, compara su versión con la
instalada y, si el usuario acepta, descarga el instalador de Windows. Nunca se
instala nada sin confirmación explícita.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional

import httpx

from devpulse.version import __version__

GITHUB_REPO = "AaronKibysz/DEVPulse"
GITHUB_API_LATEST = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{GITHUB_REPO}/releases"
CHECKSUMS_ASSET_NAME = "SHA256SUMS.txt"


class UpdateError(Exception):
    """La actualización no puede descargarse o no supera la verificación."""


def current_version() -> str:
    """Devuelve la versión instalada de la aplicación."""
    return __version__


@dataclass
class ReleaseInfo:
    """Información de una release publicada en GitHub."""

    tag_name: str
    version: str
    name: str
    body: str
    published_at: str
    html_url: str
    asset_url: Optional[str]
    asset_name: Optional[str]
    checksums_url: Optional[str] = None


def parse_version(version_str: str) -> tuple[int, ...]:
    """Convierte 'v1.2.3' o '1.0.0-rc1' en (1, 2, 3) y (1, 0, 0). Solo se comparan los números del núcleo."""
    core = version_str.strip().lstrip("vV").split("-", 1)[0].split("+", 1)[0]
    result: list[int] = []
    for part in core.split("."):
        digits = re.match(r"\d*", part).group(0)
        result.append(int(digits) if digits else 0)
    return tuple(result)


def is_newer(latest: str, current: str) -> bool:
    """Devuelve True si `latest` es estrictamente mayor que `current`."""
    return parse_version(latest) > parse_version(current)


def pick_installer_asset(assets: Iterable[dict]) -> Optional[dict]:
    """Elige el instalador de Windows entre los assets de una release.

    Prefiere `DevPulse-Setup-*.exe` (instalador con actualización in situ) y, si no existe,
    cualquier `.exe` o `.msi`. Los ZIP no se usan para actualizar automáticamente.
    """
    candidates = [a for a in assets if isinstance(a, dict) and a.get("name")]
    for asset in candidates:
        name = asset["name"].lower()
        if name.startswith("devpulse-setup") and name.endswith(".exe"):
            return asset
    for asset in candidates:
        if asset["name"].lower().endswith((".exe", ".msi")):
            return asset
    return None


def pick_checksums_asset(assets: Iterable[dict]) -> Optional[dict]:
    for asset in assets:
        if isinstance(asset, dict) and asset.get("name") == CHECKSUMS_ASSET_NAME:
            return asset
    return None


def release_from_json(data: dict) -> Optional[ReleaseInfo]:
    """Convierte la respuesta de la API en ReleaseInfo si es más nueva que la versión instalada."""
    tag_name = data.get("tag_name") or ""
    if not tag_name:
        return None
    release_version = tag_name.lstrip("vV")
    if not is_newer(release_version, current_version()):
        return None
    assets = [a for a in (data.get("assets") or []) if isinstance(a, dict)]
    asset = pick_installer_asset(assets)
    checksums = pick_checksums_asset(assets)
    return ReleaseInfo(
        tag_name=tag_name,
        version=release_version,
        name=data.get("name") or tag_name,
        body=data.get("body") or "",
        published_at=data.get("published_at") or "",
        html_url=data.get("html_url") or RELEASES_PAGE,
        asset_url=asset.get("browser_download_url") if asset else None,
        asset_name=asset.get("name") if asset else None,
        checksums_url=checksums.get("browser_download_url") if checksums else None,
    )


def check_for_update(timeout: float = 10.0) -> Optional[ReleaseInfo]:
    """Devuelve la release más reciente si es más nueva que la instalada.

    Devuelve None si no hay red, la respuesta no es válida o ya está instalada la última versión.
    """
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            response = client.get(GITHUB_API_LATEST, headers={"Accept": "application/vnd.github+json"})
            if response.status_code != 200:
                return None
            data = response.json()
    except (httpx.HTTPError, ValueError, OSError):
        return None
    if not isinstance(data, dict):
        return None
    return release_from_json(data)


def download_update(url: str, destination: Path, timeout: float = 120.0) -> Path:
    """Descarga el instalador en `destination` y devuelve esa ruta."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        with client.stream("GET", url) as response:
            response.raise_for_status()
            with open(destination, "wb") as handle:
                for chunk in response.iter_bytes():
                    handle.write(chunk)
    return destination


def fetch_text(url: str, timeout: float = 30.0) -> str:
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.text


def expected_sha256(checksums_text: str, filename: str) -> Optional[str]:
    """Busca el hash de `filename` en el formato `<sha256>  <nombre>` de SHA256SUMS.txt."""
    for line in checksums_text.splitlines():
        parts = line.strip().split(maxsplit=1)
        if len(parts) != 2:
            continue
        digest, name = parts
        if name.lstrip("*") == filename and re.fullmatch(r"[0-9a-fA-F]{64}", digest):
            return digest.lower()
    return None


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def install_package(release: ReleaseInfo, directory: Path) -> Path:
    """Descarga el instalador de la release y lo devuelve solo si su SHA-256 coincide con SHA256SUMS.txt.

    Si la release no publica instalador o checksums, se lanza UpdateError y no se descarga nada ejecutable.
    """
    if not release.asset_url or not release.asset_name or not release.checksums_url:
        raise UpdateError("La release no incluye un instalador verificable.")
    filename = Path(release.asset_name).name
    expected = expected_sha256(fetch_text(release.checksums_url), filename)
    if expected is None:
        raise UpdateError(f"{CHECKSUMS_ASSET_NAME} no contiene un hash para {filename}.")
    path = download_update(release.asset_url, directory / filename)
    if file_sha256(path) != expected:
        path.unlink(missing_ok=True)
        raise UpdateError("La verificación SHA-256 del instalador no coincide.")
    return path


def update_message(release_info: ReleaseInfo) -> str:
    """Texto del aviso que se muestra al usuario."""
    lines = [
        f"Hay una versión nueva de DevPulse disponible: {release_info.version}",
        f"Versión instalada: {current_version()}",
    ]
    if release_info.body:
        lines.extend(["", release_info.body[:500]])
    return "\n".join(lines)

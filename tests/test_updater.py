import os
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from devpulse.updater import (  # noqa: E402
    ReleaseInfo,
    check_for_update,
    current_version,
    download_update,
    is_newer,
    parse_version,
    pick_installer_asset,
    release_from_json,
    update_message,
)


def _release_json(tag: str, assets: list[dict] | None = None, body: str = "") -> dict:
    return {
        "tag_name": tag,
        "name": tag,
        "body": body,
        "published_at": "2027-01-02T00:00:00Z",
        "html_url": f"https://github.com/AaronKibysz/DEVPulse/releases/tag/{tag}",
        "assets": assets or [],
    }


def test_current_version_matches_version_module() -> None:
    from devpulse.version import __version__

    assert current_version() == __version__


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1.0.0", (1, 0, 0)),
        ("v1.2.3", (1, 2, 3)),
        ("1.0.0-rc1", (1, 0, 0)),
        ("1.0.0+build7", (1, 0, 0)),
        ("2", (2,)),
    ],
)
def test_parse_version_ignores_prerelease_suffix(text, expected) -> None:
    assert parse_version(text) == expected


@pytest.mark.parametrize(
    ("latest", "current", "expected"),
    [
        ("1.0.0", "0.1.0", True),
        ("1.0.0", "1.0.0", False),
        ("0.1.1", "0.1.0", True),
        ("1.0.0", "1.0.1", False),
        ("v1.0.0", "0.9.9", True),
        ("1.10.0", "1.9.0", True),
    ],
)
def test_is_newer(latest, current, expected) -> None:
    assert is_newer(latest, current) == expected


def test_pick_installer_prefers_setup_exe() -> None:
    assets = [
        {"name": "DevPulse-1.1.0-portable.zip", "browser_download_url": "https://x/zip"},
        {"name": "other-tool.exe", "browser_download_url": "https://x/other"},
        {"name": "DevPulse-Setup-1.1.0.exe", "browser_download_url": "https://x/setup"},
    ]
    assert pick_installer_asset(assets)["browser_download_url"] == "https://x/setup"


def test_pick_installer_ignores_zip_only_release() -> None:
    assets = [{"name": "DevPulse-1.1.0-portable.zip", "browser_download_url": "https://x/zip"}]
    assert pick_installer_asset(assets) is None


def test_release_is_none_when_not_newer() -> None:
    assert release_from_json(_release_json(f"v{current_version()}")) is None


def test_release_is_none_without_tag() -> None:
    assert release_from_json({"assets": []}) is None


def test_release_exposes_installer_and_notes() -> None:
    assets = [{"name": "DevPulse-Setup-9.0.0.exe", "browser_download_url": "https://x/setup"}]
    info = release_from_json(_release_json("v9.0.0", assets, body="Cambios"))
    assert info is not None
    assert info.version == "9.0.0"
    assert info.asset_name == "DevPulse-Setup-9.0.0.exe"
    assert info.asset_url == "https://x/setup"
    assert "Cambios" in update_message(info)


def test_check_for_update_returns_none_on_http_error() -> None:
    with patch("devpulse.updater.httpx.Client") as client:
        client.return_value.__enter__.return_value.get.return_value.status_code = 404
        assert check_for_update() is None


def test_check_for_update_returns_release_when_newer() -> None:
    with patch("devpulse.updater.httpx.Client") as client:
        response = client.return_value.__enter__.return_value.get.return_value
        response.status_code = 200
        response.json.return_value = _release_json("v9.0.0")
        result = check_for_update()
    assert result is not None
    assert result.version == "9.0.0"


def test_check_for_update_returns_none_on_network_error() -> None:
    with patch("devpulse.updater.httpx.Client") as client:
        client.return_value.__enter__.return_value.get.side_effect = OSError("sin red")
        assert check_for_update() is None


def test_check_for_update_returns_none_on_invalid_json() -> None:
    with patch("devpulse.updater.httpx.Client") as client:
        response = client.return_value.__enter__.return_value.get.return_value
        response.status_code = 200
        response.json.side_effect = ValueError("no json")
        assert check_for_update() is None


def test_download_update_writes_file(tmp_path: Path) -> None:
    destination = tmp_path / "nested" / "setup.exe"
    with patch("devpulse.updater.httpx.Client") as client:
        stream = client.return_value.__enter__.return_value.stream.return_value.__enter__.return_value
        stream.iter_bytes.return_value = [b"data1", b"data2"]
        result = download_update("https://example.com/setup.exe", destination)
    assert result == destination
    assert destination.read_bytes() == b"data1data2"


def test_release_info_is_plain_dataclass() -> None:
    info = ReleaseInfo("v9.0.0", "9.0.0", "9.0.0", "", "", "", None, None)
    assert info.asset_url is None

def test_update_check_worker_emits_none_when_check_fails() -> None:
    from devpulse.ui.worker import UpdateCheckWorker

    received = []
    worker = UpdateCheckWorker()
    worker.finished.connect(lambda release: received.append(release))
    with patch("devpulse.updater.httpx.Client") as client:
        client.return_value.__enter__.return_value.get.side_effect = OSError("sin red")
        worker.run()
    assert received == [None]


DIGEST = "a" * 64


def test_expected_sha256_finds_named_file() -> None:
    from devpulse.updater import expected_sha256

    text = f"{DIGEST}  DevPulse-Setup-1.0.0.exe\n{'b' * 64}  DevPulse-1.0.0-portable.zip\n"
    assert expected_sha256(text, "DevPulse-Setup-1.0.0.exe") == DIGEST
    assert expected_sha256(text, "missing.exe") is None


def test_expected_sha256_rejects_malformed_digest() -> None:
    from devpulse.updater import expected_sha256

    assert expected_sha256("zzz  DevPulse-Setup-1.0.0.exe\n", "DevPulse-Setup-1.0.0.exe") is None


def test_file_sha256_matches_hashlib(tmp_path: Path) -> None:
    import hashlib

    from devpulse.updater import file_sha256

    sample = tmp_path / "sample.bin"
    sample.write_bytes(b"devpulse")
    assert file_sha256(sample) == hashlib.sha256(b"devpulse").hexdigest()


def _verifiable_release() -> ReleaseInfo:
    return ReleaseInfo(
        tag_name="v9.0.0",
        version="9.0.0",
        name="v9.0.0",
        body="",
        published_at="",
        html_url="https://example.com/release",
        asset_url="https://example.com/DevPulse-Setup-9.0.0.exe",
        asset_name="DevPulse-Setup-9.0.0.exe",
        checksums_url="https://example.com/SHA256SUMS.txt",
    )


def test_install_package_refuses_release_without_checksums(tmp_path: Path) -> None:
    from devpulse.updater import UpdateError, install_package

    release = _verifiable_release()
    release.checksums_url = None
    with patch("devpulse.updater.download_update") as download:
        with pytest.raises(UpdateError):
            install_package(release, tmp_path)
        download.assert_not_called()


def test_install_package_accepts_matching_hash(tmp_path: Path) -> None:
    import hashlib

    from devpulse.updater import install_package

    payload = b"installer-bytes"
    digest = hashlib.sha256(payload).hexdigest()

    def fake_download(url: str, destination: Path) -> Path:
        destination.write_bytes(payload)
        return destination

    with patch("devpulse.updater.fetch_text", return_value=f"{digest}  DevPulse-Setup-9.0.0.exe\n"), patch(
        "devpulse.updater.download_update", side_effect=fake_download
    ):
        path = install_package(_verifiable_release(), tmp_path)
    assert path.read_bytes() == payload


def test_install_package_deletes_file_on_hash_mismatch(tmp_path: Path) -> None:
    from devpulse.updater import UpdateError, install_package

    def fake_download(url: str, destination: Path) -> Path:
        destination.write_bytes(b"tampered")
        return destination

    with patch("devpulse.updater.fetch_text", return_value=f"{DIGEST}  DevPulse-Setup-9.0.0.exe\n"), patch(
        "devpulse.updater.download_update", side_effect=fake_download
    ):
        with pytest.raises(UpdateError):
            install_package(_verifiable_release(), tmp_path)
    assert not (tmp_path / "DevPulse-Setup-9.0.0.exe").exists()


def test_release_detects_checksums_asset() -> None:
    assets = [
        {"name": "DevPulse-Setup-9.0.0.exe", "browser_download_url": "https://x/setup"},
        {"name": "SHA256SUMS.txt", "browser_download_url": "https://x/sums"},
    ]
    info = release_from_json(_release_json("v9.0.0", assets))
    assert info is not None
    assert info.checksums_url == "https://x/sums"


def test_controller_stays_silent_when_no_update() -> None:
    from PySide6.QtWidgets import QApplication

    from devpulse.ui.updates import UpdateController

    QApplication.instance() or QApplication([])
    controller = UpdateController(None)
    with patch("devpulse.ui.updates.QMessageBox") as box:
        controller._on_checked(None)
        box.assert_not_called()


def test_controller_warns_when_download_fails() -> None:
    from PySide6.QtWidgets import QApplication

    from devpulse.ui.updates import UpdateController

    QApplication.instance() or QApplication([])
    controller = UpdateController(None)
    with patch("devpulse.ui.updates.QMessageBox.warning") as warning:
        controller._on_downloaded(None, "verificacion fallida")
    warning.assert_called_once()

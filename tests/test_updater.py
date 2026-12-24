import os
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from devpulse.updater import (  # noqa: E402
    ReleaseInfo,
    _is_newer,
    check_for_update,
    current_version,
    download_update,
    get_update_notice,
)


def test_current_version_matches_version_module() -> None:
    from devpulse.version import __version__

    assert current_version() == __version__


@pytest.mark.parametrize(
    ("latest", "current", "expected"),
    [
        ("1.0.0", "0.1.0", True),
        ("0.1.0", "0.1.0", False),
        ("0.1.1", "0.1.0", True),
        ("0.2.0", "0.1.0", True),
        ("1.0.0", "1.0.1", False),
        ("v1.0.0", "0.1.0", True),
        ("1.10.0", "1.9.0", True),
    ],
)
def test_is_newer(latest, current, expected) -> None:
    assert _is_newer(latest, current) == expected


def test_check_for_update_returns_none_when_no_newer_version() -> None:
    fake_json = {
        "tag_name": "0.1.0",
        "name": "0.1.0",
        "body": "",
        "published_at": "2026-01-01T00:00:00Z",
        "html_url": "https://github.com/AaronKibysz/DEVPulse/releases/tag/v0.1.0",
        "assets": [],
    }
    with patch("devpulse.updater.httpx.Client") as mock_client:
        mock_response = mock_client.return_value.__enter__.return_value.get.return_value
        mock_response.status_code = 200
        mock_response.json.return_value = fake_json
        assert check_for_update() is None


def test_check_for_update_returns_release_when_newer() -> None:
    fake_json = {
        "tag_name": "0.2.0",
        "name": "0.2.0",
        "body": "Nueva versión con correcciones",
        "published_at": "2026-01-02T00:00:00Z",
        "html_url": "https://github.com/AaronKibysz/DEVPulse/releases/tag/v0.2.0",
        "assets": [
            {"name": "DevPulse.zip", "browser_download_url": "https://example.com/DevPulse.zip"}
        ],
    }
    with patch("devpulse.updater.httpx.Client") as mock_client:
        mock_response = mock_client.return_value.__enter__.return_value.get.return_value
        mock_response.status_code = 200
        mock_response.json.return_value = fake_json
        result = check_for_update()
        assert result is not None
        assert result.version == "0.2.0"
        assert result.asset_name == "DevPulse.zip"


def test_check_for_update_returns_none_on_network_error() -> None:
    with patch("devpulse.updater.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.get.side_effect = OSError("no network")
        assert check_for_update() is None


def test_download_update_writes_file(tmp_path) -> None:
    dest = tmp_path / "update.zip"
    with patch("devpulse.updater.httpx.Client") as mock_client:
        mock_response = mock_client.return_value.__enter__.return_value.stream.return_value
        mock_response.__enter__.return_value.raise_for_status.return_value = None
        mock_response.__enter__.return_value.iter_bytes.return_value = [b"data1", b"data2"]
        result = download_update("https://example.com/update.zip", dest)
        assert result == dest
        assert dest.read_bytes() == b"data1data2"


def test_get_update_notice_includes_versions() -> None:
    info = ReleaseInfo(
        tag_name="v0.2.0",
        version="0.2.0",
        name="0.2.0",
        body="Cambios importantes",
        published_at="2026-01-02T00:00:00Z",
        html_url="https://github.com/AaronKibysz/DEVPulse/releases/tag/v0.2.0",
        asset_url="https://example.com/DevPulse.zip",
        asset_name="DevPulse.zip",
    )
    text = get_update_notice(info)
    assert "0.2.0" in text
    assert "0.1.0" in text  # current version placeholder is hardcoded in __version__
    assert "Cambios importantes" in text

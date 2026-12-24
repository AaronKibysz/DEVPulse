import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_pyproject_takes_version_from_version_module() -> None:
    text = _read("pyproject.toml")
    assert 'dynamic = ["version"]' in text
    assert 'version = { attr = "devpulse.version.__version__" }' in text


def test_version_module_has_semantic_version() -> None:
    from devpulse.version import __version__

    assert re.fullmatch(r"\d+\.\d+\.\d+", __version__)


def test_installer_app_id_is_stable_guid() -> None:
    text = _read("devpulse-installer.iss")
    assert re.search(r"AppId=\{\{[0-9A-F]{8}-(?:[0-9A-F]{4}-){3}[0-9A-F]{12}\}", text)


def test_installer_uses_version_define_and_build_folder() -> None:
    text = _read("devpulse-installer.iss")
    assert "#define MyAppVersion" in text
    assert 'Source: "dist\\DevPulse\\*"' in text
    assert "LicenseFile=LICENSE" in text


def test_license_is_mit_and_matches_pyproject() -> None:
    assert _read("LICENSE").startswith("MIT License\n\nCopyright (c) 2026 kibyszaarondeveloper")
    assert 'license = "MIT"' in _read("pyproject.toml")


def test_spec_builds_folder_distribution() -> None:
    text = _read("devpulse.spec")
    assert "COLLECT(" in text
    assert 'name="DevPulse"' in text


def test_build_script_checks_expected_output() -> None:
    text = _read("scripts/build_windows.ps1")
    assert r"dist\DevPulse\DevPulse.exe" in text


def test_release_workflow_checks_tag_against_version() -> None:
    text = _read(".github/workflows/release.yml")
    assert "version.py" in text
    assert "github.ref_name" in text
    assert "python -m pytest" in text

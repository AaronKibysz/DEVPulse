# -*- mode: python ; coding: utf-8 -*-
# Build en modo carpeta: dist/DevPulse/DevPulse.exe (lo usa devpulse-installer.iss).
# Ejecutar desde la raíz del repositorio con scripts/build_windows.ps1.
import os

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

project_root = SPECPATH

datas = collect_data_files("pyqtgraph") + collect_data_files("qtawesome") + [
    (os.path.join(project_root, "LICENSE"), "."),
]
hiddenimports = collect_submodules(
    "pyqtgraph",
    filter=lambda name: ".examples" not in name and ".opengl" not in name,
)

a = Analysis(
    [os.path.join(project_root, "src", "devpulse", "main.py")],
    pathex=[os.path.join(project_root, "src")],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="DevPulse",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="DevPulse",
)

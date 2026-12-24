# Build DevPulse for Windows with PyInstaller.
# Run from the repository root after installing dependencies.
if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Error "PyInstaller is not installed. Run: pip install pyinstaller"
    exit 1
}

# Ensure dist is clean
if (Test-Path "dist") { Remove-Item -Recurse -Force dist }
if (Test-Path "build") { Remove-Item -Recurse -Force build }

pyinstaller --clean --noconfirm devpulse.spec
if ($?) {
    Write-Host "Build completed. Output: dist\DevPulse"
    Write-Host "To create an installer, compile devpulse-installer.iss with Inno Setup."
} else {
    Write-Error "Build failed."
    exit 1
}

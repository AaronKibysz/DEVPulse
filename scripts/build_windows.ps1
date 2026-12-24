# Construye DevPulse para Windows: ejecutable en modo carpeta y, si está instalado Inno Setup, el instalador.
# Ejecutar desde la raíz del repositorio con el entorno virtual activado.

if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Error "PyInstaller no está instalado. Ejecute: pip install pyinstaller"
    exit 1
}

$versionLine = Select-String -Path "src\devpulse\version.py" -Pattern '__version__\s*=\s*"([^"]+)"'
$version = $versionLine.Matches[0].Groups[1].Value
Write-Host "Versión: $version"

foreach ($folder in @("dist", "build")) {
    if (Test-Path $folder) { Remove-Item -Recurse -Force $folder }
}

pyinstaller --clean --noconfirm devpulse.spec
if ($LASTEXITCODE -ne 0 -or -not (Test-Path "dist\DevPulse\DevPulse.exe")) {
    Write-Error "El build no generó dist\DevPulse\DevPulse.exe"
    exit 1
}
Write-Host "Build completado: dist\DevPulse\DevPulse.exe"

$iscc = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($iscc) {
    & $iscc "/DMyAppVersion=$version" "devpulse-installer.iss"
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Falló la compilación del instalador."
        exit 1
    }
    Write-Host "Instalador: dist\installer\DevPulse-Setup-$version.exe"
} else {
    Write-Host "Inno Setup 6 no encontrado: se omite el instalador. Instale Inno Setup 6 para generarlo."
}

param(
    [switch]$Clean
)

$projectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$python = Join-Path $projectRoot "..\.venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    $python = "python"
}

Set-Location $projectRoot

if ($Clean) {
    Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
}

& $python -m PyInstaller `
    --noconfirm `
    --clean `
    --name "SmartStartupLauncher" `
    --windowed `
    --paths "$projectRoot\src" `
    --add-data "$projectRoot\config;config" `
    --collect-all customtkinter `
    src\smart_launcher\main.py

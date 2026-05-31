param(
    [switch]$Disable
)

$projectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$python = Join-Path $projectRoot "..\.venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    $python = "python"
}

$env:PYTHONPATH = "$projectRoot\src"

if ($Disable) {
    & $python -c "from smart_launcher.autostart import AutostartManager; AutostartManager().disable(); print('Autostart disabled.')"
    exit $LASTEXITCODE
}

& $python -c "from pathlib import Path; from smart_launcher.autostart import AutostartManager; from smart_launcher.config import build_launch_command; manager = AutostartManager(); script = manager.enable(build_launch_command(), Path(r'$projectRoot')); print(f'Autostart script created at: {script}')"

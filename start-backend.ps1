$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendRoot = Join-Path $repoRoot "weather-bot-backend"
$launcher = Join-Path $backendRoot "start_backend.ps1"

if (-not (Test-Path $launcher)) {
    Write-Error "Backend launcher not found at $launcher"
    exit 1
}

& $launcher

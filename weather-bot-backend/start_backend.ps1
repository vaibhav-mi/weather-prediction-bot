$backendRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPython = Join-Path $backendRoot ".venv\Scripts\python.exe"
$appPath = Join-Path $backendRoot "api\app.py"

if (-not (Test-Path $venvPython)) {
    Write-Error "Virtual environment Python not found at $venvPython"
    exit 1
}

try {
    & $venvPython -c "import tensorflow as tf; print(tf.__version__)" | Out-Null
} catch {
    Write-Error @"
TensorFlow could not be imported from the backend virtual environment.
Interpreter: $venvPython

Repair it with:
  .\setup_backend.ps1

Or reinstall TensorFlow directly in the project virtual environment:
  & '$venvPython' -m pip install --upgrade --force-reinstall tensorflow==2.18.0

Then start the backend again with:
  .\weather-bot-backend\start_backend.ps1
"@
    exit 1
}

& $venvPython $appPath

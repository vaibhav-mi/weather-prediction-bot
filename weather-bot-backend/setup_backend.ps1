$backendRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvDir = Join-Path $backendRoot ".venv"
$venvPython = Join-Path $venvDir "Scripts\python.exe"
$requirementsPath = Join-Path $backendRoot "requirements.txt"

if (-not (Test-Path $venvPython)) {
    Write-Host "Creating virtual environment at $venvDir ..."
    & py -3.12 -m venv $venvDir
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Falling back to the current Python interpreter..."
        & python -m venv $venvDir
    }
}

if (-not (Test-Path $venvPython)) {
    Write-Error "Could not create the backend virtual environment at $venvDir"
    exit 1
}

Write-Host "Upgrading pip inside .venv ..."
& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to upgrade pip in .venv"
    exit 1
}

Write-Host "Installing backend dependencies into .venv ..."
Write-Host "Using the project virtual environment avoids Windows Store Python long-path install errors."
& $venvPython -m pip install -r $requirementsPath
if ($LASTEXITCODE -ne 0) {
    Write-Error @"
Dependency installation failed.

If pip mentions Windows Long Path support, keep using the project virtual environment:
  & '$venvPython' -m pip install -r '$requirementsPath'

Do not use plain 'pip install -r requirements.txt' from the Microsoft Store Python interpreter.
"@
    exit 1
}

Write-Host ""
Write-Host "Backend dependencies are ready."
Write-Host "Start the API with:"
Write-Host "  .\start_backend.ps1"

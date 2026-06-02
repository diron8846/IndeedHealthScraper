$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

$tempDir = Join-Path $scriptDir ".tmp"
New-Item -ItemType Directory -Force $tempDir | Out-Null
$env:TEMP = $tempDir
$env:TMP = $tempDir
$env:PYTHONIOENCODING = "utf-8"

$python = Join-Path $scriptDir "venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Host "Virtual environment not found. Creating venv..."
    python -m venv venv
    $python = Join-Path $scriptDir "venv\Scripts\python.exe"
    Write-Host "Installing dependencies..."
    & $python -m pip install -r requirements.txt
}

Write-Host "Running scraper with venv Python..."
& $python scraper.py

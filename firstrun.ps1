# firstrun.ps1 — one-time setup for Oracle on Windows
# Run once after cloning: .\firstrun.ps1
# If execution policy blocks it: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
#Requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$OracleDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DocsBase  = Join-Path $HOME "Documents\financials"

Write-Host ""
Write-Host "+------------------------------------------+"
Write-Host "|        Oracle - First Run Setup          |"
Write-Host "+------------------------------------------+"
Write-Host ""

# 1. Create output directory structure
Write-Host "# Creating output directories under $DocsBase ..."
foreach ($sub in @("filings", "financials", "XBRLs")) {
    $path = Join-Path $DocsBase $sub
    if (-not (Test-Path $path)) {
        New-Item -ItemType Directory -Path $path -Force | Out-Null
    }
    Write-Host "  OK $path"
}
Write-Host ""

# 2. Check Python version
Write-Host "# Checking Python version ..."
$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    $Python = Get-Command python3 -ErrorAction SilentlyContinue
}
if (-not $Python) {
    Write-Host "  FAIL: Python not found. Install Python 3.11+ and re-run."
    exit 1
}

$PyExe     = $Python.Source
$PyVersion = & $PyExe -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
$PyMajor   = [int](& $PyExe -c "import sys; print(sys.version_info.major)")
$PyMinor   = [int](& $PyExe -c "import sys; print(sys.version_info.minor)")

if ($PyMajor -lt 3 -or ($PyMajor -eq 3 -and $PyMinor -lt 11)) {
    Write-Host "  FAIL: Python $PyVersion found - Oracle requires Python 3.11+."
    exit 1
}
Write-Host "  OK Python $PyVersion"
Write-Host ""

# 3. Create oracle virtual environment
$OracleVenv = Join-Path $OracleDir ".venv"
Write-Host "# Creating oracle virtual environment at .venv\ ..."
if (Test-Path $OracleVenv) {
    Write-Host "  -> .venv\ already exists - skipping creation"
} else {
    & $PyExe -m venv $OracleVenv
    Write-Host "  OK Created $OracleVenv"
}
Write-Host ""

# 4. Install oracle dependencies
Write-Host "# Installing oracle dependencies ..."
$Pip = Join-Path $OracleVenv "Scripts\pip.exe"
& $Pip install --quiet --upgrade pip
& $Pip install --quiet -r (Join-Path $OracleDir "requirements.txt")
Write-Host "  OK Dependencies installed"
Write-Host ""

# Done
Write-Host "+------------------------------------------+"
Write-Host "|          Setup complete  OK              |"
Write-Host "+------------------------------------------+"
Write-Host ""
Write-Host "  Activate the environment before running:"
Write-Host "    .venv\Scripts\Activate.ps1"
Write-Host ""
Write-Host "  Then run the pipeline:"
Write-Host "    python pipeline.py --symbol RELIANCE --period 2024-2026"
Write-Host ""

<#
.SYNOPSIS
    Create the PackageScope virtual environment and install the package in editable mode.
.DESCRIPTION
    Creates .venv at the repository root if it is missing, activates it, upgrades pip and runs
    pip install -e ".[dev]". Safe to re-run. Works in Windows PowerShell 5.1 and PowerShell 7.
.EXAMPLE
    .\scripts\setup.ps1
#>
[CmdletBinding()]
param(
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

function Invoke-Step {
    param([string]$Description, [scriptblock]$Command)
    Write-Host "==> $Description"
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "Step failed (exit $LASTEXITCODE): $Description"
    }
}

$versionText = & $Python -c "import sys; print('%d.%d' % sys.version_info[:2])"
if ($LASTEXITCODE -ne 0) {
    throw "Python not found as '$Python'. Install Python 3.11+ or pass -Python <path>."
}
$version = [version]$versionText
if ($version -lt [version]"3.11") {
    throw "Python 3.11+ is required, found $versionText."
}
Write-Host "==> Using Python $versionText"

$VenvPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Invoke-Step "Creating .venv" { & $Python -m venv .venv }
} else {
    Write-Host "==> .venv already exists"
}

. (Join-Path $RepoRoot ".venv\Scripts\Activate.ps1")

Invoke-Step "Upgrading pip" { & $VenvPython -m pip install --quiet --upgrade pip }
Invoke-Step "Installing packagescope with dev extras" {
    & $VenvPython -m pip install --quiet -e ".[dev]"
}
Invoke-Step "Checking the CLI" { & $VenvPython -m packagescope --version }

Write-Host ""
Write-Host "Setup complete. The virtual environment is active in this session."
Write-Host "In a new terminal, activate it with:  .\.venv\Scripts\Activate.ps1"
Write-Host "Next steps:"
Write-Host "  packagescope --help"
Write-Host "  pytest -q"
Write-Host "  ruff check .; ruff format --check ."

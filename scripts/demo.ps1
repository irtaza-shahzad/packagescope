<#
.SYNOPSIS
    Rehearse or present the PackageScope in-class demo.
.DESCRIPTION
    Runs the DEMO-SCRIPT sequence one scan at a time. -Preflight checks the environment and
    warms the image with a benign scan. -Fallback opens committed reports without using Docker
    or requiring the Python environment.
.EXAMPLE
    .\scripts\demo.ps1 -Preflight
.EXAMPLE
    .\scripts\demo.ps1
.EXAMPLE
    .\scripts\demo.ps1 -Fallback
#>
[CmdletBinding()]
param(
    [switch]$Fallback,
    [switch]$Preflight
)

$ErrorActionPreference = 'Stop'
$RepoRoot = Split-Path -Parent $PSScriptRoot
$FallbackRoot = Join-Path $RepoRoot 'docs\demo\fallback'
$Cli = Join-Path $RepoRoot '.venv\Scripts\packagescope.exe'
Set-Location -LiteralPath $RepoRoot

if ($Fallback -and $Preflight) {
    throw 'Choose either -Fallback or -Preflight.'
}

function Wait-ForPresenter {
    [void](Read-Host 'Press Enter')
}

function Open-DemoFile {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "Demo file is missing: $Path"
    }
    Write-Host "Opening $Path"
    Start-Process -FilePath $Path
}

function Invoke-PackageScope {
    param([string[]]$Arguments, [int[]]$ExpectedExitCodes)
    Write-Host "`n> packagescope $($Arguments -join ' ')"
    $lines = @(& $Cli @Arguments 2>&1 | ForEach-Object { $_.ToString() })
    $code = $LASTEXITCODE
    foreach ($line in $lines) {
        Write-Host $line
    }
    if ($ExpectedExitCodes -notcontains $code) {
        throw "PackageScope exited $code; expected $($ExpectedExitCodes -join ' or ')."
    }
    return $lines
}

function Get-ReportPath {
    param([string[]]$Lines)
    $reported = $null
    foreach ($line in $Lines) {
        if ($line -match '^Report:\s*(.+)$') {
            $reported = $Matches[1].Trim()
        }
    }
    if (-not $reported) {
        throw 'PackageScope did not print a report path.'
    }
    if ([System.IO.Path]::IsPathRooted($reported)) {
        $fullPath = $reported
    } else {
        $fullPath = Join-Path $RepoRoot $reported
    }
    return [System.IO.Path]::GetFullPath($fullPath)
}

function Show-LiveReport {
    param([string[]]$Arguments, [int[]]$ExpectedExitCodes)
    $lines = @(Invoke-PackageScope -Arguments $Arguments -ExpectedExitCodes $ExpectedExitCodes)
    Open-DemoFile -Path (Get-ReportPath -Lines $lines)
    Wait-ForPresenter
}

if ($Fallback) {
    Write-Host 'Offline fallback: opening reports copied from the accepted evaluation.'
    $files = @(
        '20261126T114152Z-datefmt-demo-1.0.0-e2d9\report.html',
        '20261126T114204Z-datefmt-demo-1.1.0-473f\report.html',
        'compare-final-C1\comparison.html',
        '20261126T114212Z-datefmt-demo-1.2.0-2e69\report.html',
        'compare-final-C2\comparison.html',
        'compare-final-C3\comparison.html',
        '20261126T114220Z-datefmt-demo-1.3.0-6c84\report.html',
        '20261126T114245Z-lodash-4.17.20-25df\report.html',
        'summary.md'
    )
    foreach ($relative in $files) {
        Open-DemoFile -Path (Join-Path $FallbackRoot $relative)
        Wait-ForPresenter
    }
    Write-Host 'Fallback presentation complete. JSON and manifests are beside the reports.'
    return
}

if (-not (Test-Path -LiteralPath $Cli -PathType Leaf)) {
    throw 'PackageScope CLI is missing. Run scripts\setup.ps1 before the live demo.'
}

if ($Preflight) {
    [void](Invoke-PackageScope -Arguments @('doctor') -ExpectedExitCodes @(0))
    [void](Invoke-PackageScope -Arguments @('scan', 'datefmt-demo@1.0.0', '--format', 'json') -ExpectedExitCodes @(0))
    Write-Host 'Preflight complete. The sandbox image is warm.'
    return
}

Write-Host 'PackageScope: recorded advisories and sandbox-observed install/use behaviour.'
Write-Host 'Show targets\controlled\datefmt-demo\1.0.0\index.js, then 1.1.0\package.json and lib\telemetry.js in VS Code.'
Wait-ForPresenter

Write-Host 'C1: permitted version to install-time payload.'
Show-LiveReport -Arguments @('compare', 'datefmt-demo@1.0.0', 'datefmt-demo@1.1.0') -ExpectedExitCodes @(1)

Write-Host 'C2: install looks quiet, but the use phase triggers findings.'
Show-LiveReport -Arguments @('compare', 'datefmt-demo@1.0.0', 'datefmt-demo@1.2.0') -ExpectedExitCodes @(1)

Write-Host 'S4: use timeout must remain inconclusive.'
Show-LiveReport -Arguments @('scan', 'datefmt-demo@1.3.0', '--use-timeout', '10') -ExpectedExitCodes @(3)

Write-Host 'R1: recorded advisory and behavioural evidence answer different questions.'
Show-LiveReport -Arguments @('scan', 'lodash@4.17.20') -ExpectedExitCodes @(0)
[void](Invoke-PackageScope -Arguments @('advisory', 'datefmt-demo@1.1.0') -ExpectedExitCodes @(0))
Wait-ForPresenter

Open-DemoFile -Path (Join-Path $RepoRoot 'evaluation\results\final\summary.md')
Wait-ForPresenter
Write-Host 'Limitations: only exercised functions, selected dependency-free packages, and recorded advisory snapshots.'

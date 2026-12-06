#Requires -Version 5.1
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

$python = $null
foreach ($candidate in @("python", "python3")) {
    $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
    if ($cmd) {
        $python = $cmd.Source
        break
    }
}
if (-not $python) {
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) { $python = $py.Source }
}
if (-not $python) {
    Write-Error "Python 3 was not found on PATH. Install Python 3 and run this script again."
    exit 1
}

& $python (Join-Path $RepoRoot "scripts\kit.py") uninstall @args
exit $LASTEXITCODE

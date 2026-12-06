# Dot-source from install.ps1 and uninstall.ps1.
# Sets $KitPython and $KitPythonArgs. The Windows Store aliases in WindowsApps
# are not a Python install; running them only prints the Store message.

$KitPythonPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
$KitPython = $null
$KitPythonArgs = @()

foreach ($name in @("py", "python", "python3")) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if (-not $cmd) { continue }
    $source = $cmd.Source
    if ($source -like "*\Microsoft\WindowsApps\*") { continue }
    if ($name -eq "py") {
        & $source -3 -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)"
        if ($LASTEXITCODE -ne 0) { continue }
        $KitPython = $source
        $KitPythonArgs = @("-3")
        break
    }
    & $source -c "import sys; raise SystemExit(0 if sys.version_info[0] >= 3 else 1)"
    if ($LASTEXITCODE -ne 0) { continue }
    $KitPython = $source
    $KitPythonArgs = @()
    break
}

$ErrorActionPreference = $KitPythonPreference

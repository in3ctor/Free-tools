# in3ctor installer for Windows (PowerShell).
# Usage:  powershell -ExecutionPolicy Bypass -File install.ps1      (or double-click install.cmd)
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

$candidates = @(
  @{ exe = "py";      pre = @("-3") },
  @{ exe = "python";  pre = @() },
  @{ exe = "python3"; pre = @() }
)
$found = $null
foreach ($c in $candidates) {
  if (-not (Get-Command $c.exe -ErrorAction SilentlyContinue)) { continue }
  $check = $c.pre + @("-c", "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)")
  & $c.exe @check 2>$null
  if ($LASTEXITCODE -eq 0) { $found = $c; break }
}
if (-not $found) {
  Write-Host "Python 3.10 or newer is required."
  Write-Host "Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH') or run: winget install Python.Python.3.12"
  exit 1
}
$env:PYTHONUTF8 = "1"
$runArgs = $found.pre + @("in3ctor.py", "setup") + $args
& $found.exe @runArgs
exit $LASTEXITCODE

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Launcher = Join-Path $Root "app\main.py"

if (-not (Test-Path $Launcher)) { throw "Dastur fayli topilmadi: $Launcher" }
$Python = Get-Command py -ErrorAction SilentlyContinue
if ($Python) {
    & py -3 $Launcher
    exit $LASTEXITCODE
}
$Python = Get-Command python -ErrorAction SilentlyContinue
if ($Python) {
    & python $Launcher
    exit $LASTEXITCODE
}
throw "Python 3 topilmadi. Python 3 o'rnating yoki py -3 buyrug'ini tekshiring."

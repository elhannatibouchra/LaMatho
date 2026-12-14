param([switch]$Prebuilt)

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    $source = @(
        $env:LAMATHO_PYTHON,
        (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'),
        (Join-Path $env:ProgramFiles 'Python312\python.exe')
    ) | Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Leaf) } | Select-Object -First 1
    if ($source) {
        & $source -m venv .venv
    } else {
        & py.exe -3.12 -m venv .venv
    }
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 est requis.' }
}
if (Test-Path -LiteralPath 'wheelhouse' -PathType Container) {
    & $python -m pip install --no-index --find-links wheelhouse -r backend/requirements.txt
} else {
    & $python -m pip install --cache-dir .cache/pip -r backend/requirements.txt
}
if ($LASTEXITCODE -ne 0) { throw 'Installation Python impossible.' }
if (-not $Prebuilt) {
    & npm.cmd --prefix frontend ci --cache .cache/npm --no-fund --no-audit
    if ($LASTEXITCODE -ne 0) { throw 'Installation npm impossible.' }
}

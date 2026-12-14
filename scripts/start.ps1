param(
    [ValidateRange(1024, 65535)][int]$Port = 8000,
    [switch]$Stable,
    [switch]$NumeriaDemo,
    [switch]$AdultDemo
)

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$Stable = $Stable -or (Test-Path -LiteralPath 'release.json' -PathType Leaf)
if ($AdultDemo) {
    if ($Stable -or $NumeriaDemo) { throw 'AdultDemo requiert la version courante sans autre mode de demonstration.' }
    $env:LAMATHO_MODE = 'adult_demo'
    $env:LAMATHO_ALLOW_GROQ = '1'
}
if (-not $Stable) {
    # The current demo includes the four Premium Numeria courses.
    $env:LAMATHO_PACK3_DEMO = '1'
}
if ($NumeriaDemo) {
    if ($Stable) { throw 'La demonstration Numeria requiert le projet courant.' }
    if (-not $PSBoundParameters.ContainsKey('Port')) { $Port = 8013 }
    $env:LAMATHO_MODE = 'local_demo'
    $env:LAMATHO_ALLOW_GROQ = '0'
    $env:LAMATHO_DB = Join-Path (Get-Location) '.cache\numeria-demo.sqlite3'
    $env:LAMATHO_ORIGINS = "http://127.0.0.1:$Port,http://localhost:$Port"
}
if ($Stable) {
    if (-not $PSBoundParameters.ContainsKey('Port')) { $Port = 8010 }
    $env:LAMATHO_MODE = 'local_demo'
    $env:LAMATHO_ALLOW_GROQ = '0'
    $env:LAMATHO_DB = Join-Path (Get-Location) 'backend\stable.sqlite3'
}
$prebuilt = Test-Path -LiteralPath 'frontend\dist\index.html' -PathType Leaf
if (-not (Test-Path -LiteralPath '.\.venv\Scripts\python.exe' -PathType Leaf) -or
    (-not $prebuilt -and -not (Test-Path -LiteralPath 'frontend\node_modules\.bin\vite.cmd' -PathType Leaf))) {
    & (Join-Path $PSScriptRoot 'setup.ps1') -Prebuilt:$prebuilt
}
if (-not (Test-Path -LiteralPath 'frontend\dist\index.html' -PathType Leaf)) {
    & (Join-Path $PSScriptRoot 'build.ps1')
}
if (-not $env:LAMATHO_ORIGINS -or $Stable) {
    $env:LAMATHO_ORIGINS = "http://127.0.0.1:$Port,http://localhost:$Port,http://127.0.0.1:5173,http://localhost:5173"
}
$browserHost = if ($Stable) { '127.0.0.1' } else { 'localhost' }
Write-Host "LaMatho http://${browserHost}:$Port"
& .\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port $Port --no-access-log
if ($LASTEXITCODE -ne 0) { throw 'Le serveur LaMatho ne fonctionne pas.' }

param([switch]$Browser)

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
& .\.venv\Scripts\python.exe -m unittest discover -s lamatho_pack6/tests -v
if ($LASTEXITCODE -ne 0) { throw 'Echec des tests du Pack 6.' }
& .\.venv\Scripts\python.exe lamatho_pack6/scripts/validate_resources.py
if ($LASTEXITCODE -ne 0) { throw 'Echec de la validation des ressources.' }
New-Item -ItemType Directory -Force .cache | Out-Null
& .\.venv\Scripts\python.exe -m pytest backend/tests -q --tb=short -p no:cacheprovider --basetemp ".cache/pytest-$PID"
if ($LASTEXITCODE -ne 0) { throw 'Echec des tests Python.' }
& npm.cmd --prefix frontend test
if ($LASTEXITCODE -ne 0) { throw 'Echec des tests Vitest.' }
if ($Browser) {
    & (Join-Path $PSScriptRoot 'build.ps1')
    & npm.cmd --prefix frontend run e2e -- --output "../.cache/playwright-$PID"
    if ($LASTEXITCODE -ne 0) { throw 'Echec des tests Playwright.' }
}

$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
& npm.cmd --prefix frontend run build
if ($LASTEXITCODE -ne 0) { throw 'Echec de la compilation frontend.' }

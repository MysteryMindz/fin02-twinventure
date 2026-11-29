$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Run .\scripts\setup.ps1 first.' }
$env:VENTURETWIN_DB = Join-Path $root 'data\venturetwin.sqlite3'
Write-Host 'Visit http://127.0.0.1:8000 for the working demo.' -ForegroundColor Green
Write-Host 'API docs: http://127.0.0.1:8000/docs' -ForegroundColor Cyan
& $python -m uvicorn app.main:app --app-dir (Join-Path $root 'services\api') --host 127.0.0.1 --port 8000

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Run .\scripts\setup.ps1 first.' }
Push-Location (Join-Path $root 'services\api')
try { & $python -m pytest -q; if ($LASTEXITCODE -ne 0) { throw 'Backend tests failed' } }
finally { Pop-Location }
& $python (Join-Path $root 'scripts\benchmark_core.py')
if ($LASTEXITCODE -ne 0) { throw 'Benchmark checks failed' }
Write-Host 'Tests and synthetic benchmarks passed.' -ForegroundColor Green

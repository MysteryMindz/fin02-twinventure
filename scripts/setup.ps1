param()
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
Write-Host "[VentureTwin] Root: $root" -ForegroundColor Cyan
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw 'Python launcher (py) not found. Install Python 3.11 or 3.12 and rerun.' }
py -3 -m venv (Join-Path $root '.venv')
$python = Join-Path $root '.venv\Scripts\python.exe'
& $python -m pip install --upgrade pip
& $python -m pip install -r (Join-Path $root 'services\api\requirements.txt')
Write-Host 'Backend installed. Run .\scripts\start.ps1' -ForegroundColor Green
Write-Host 'Optional Next.js: cd apps\web; npm install; npm run dev' -ForegroundColor Yellow

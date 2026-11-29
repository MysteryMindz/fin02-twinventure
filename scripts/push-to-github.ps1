param([string]$Repo = 'MysteryMindz/fin02-twinventure')
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location $root
$remote = "https://github.com/$Repo.git"
Write-Host 'This script does not create a GitHub repository.' -ForegroundColor Yellow
Write-Host "Create a NEW EMPTY repository at https://github.com/new named fin02-twinventure under $Repo's owner (or run gh repo create)." -ForegroundColor Yellow
if (-not (Test-Path '.git')) { throw 'Git history missing. Use the full Git-ready ZIP or initialize/commit the project before pushing.' }
$existing = (& git remote get-url origin 2>$null)
if ($LASTEXITCODE -eq 0 -and $existing) {
  if ($existing -ne $remote -and $existing -ne "git@github.com:$Repo.git") { throw "An origin remote already exists: $existing. Resolve intentionally; refusing to overwrite it." }
} else { & git remote add origin $remote }
& git push -u origin main
if ($LASTEXITCODE -ne 0) { throw 'Push failed; verify the repository exists and Git credentials have write access.' }
& git push origin core-alpha-0.1.0
Write-Host "Pushed to https://github.com/$Repo" -ForegroundColor Green

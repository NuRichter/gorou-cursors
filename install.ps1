# One line install for Windows:
#   irm https://raw.githubusercontent.com/NuRichter/gorou-cursors/main/install.ps1 | iex

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$url = 'https://github.com/NuRichter/gorou-cursors/releases/latest/download/Gorou-Windows.zip'
$folder = Join-Path $env:LOCALAPPDATA 'Cursors\Gorou-setup'

New-Item -ItemType Directory -Force $folder | Out-Null
Write-Host '  Downloading Gorou (about 61 MB)...'
Invoke-WebRequest $url -OutFile "$folder\Gorou-Windows.zip" -UseBasicParsing
Expand-Archive "$folder\Gorou-Windows.zip" $folder -Force
Remove-Item "$folder\Gorou-Windows.zip"
powershell -NoProfile -ExecutionPolicy Bypass -File "$folder\Gorou-Windows\cursors\setup.ps1"

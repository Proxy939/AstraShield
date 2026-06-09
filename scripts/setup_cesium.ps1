#
# scripts/setup_cesium.ps1
# SUB-TASK C for Cesium offline bundle (AstraShield Phase 8)
# Automates the one-time download + extract of CesiumJS 1.117 + satellite.js
# into web/assets/ for fully static, offline, no-CDN, no-Ion compliance.
#
# Usage (from repo root in PowerShell):
#   .\scripts\setup_cesium.ps1
#   (or: powershell -ExecutionPolicy Bypass -File scripts/setup_cesium.ps1 )
#
# Exact PS content per task spec. Matches BUNDLE_INSTRUCTIONS.txt + .gitignore update.
# Run this instead of manual steps for reproducibility across Windows teammates / judges.
#

$ErrorActionPreference = "Stop"

Write-Host "=== AstraShield CesiumJS offline bundle setup (SUB-TASK C) ===" -ForegroundColor Cyan
Write-Host "Downloading pinned Cesium 1.117 (~80-120 MB total with assets) + satellite.js" -ForegroundColor Yellow
Write-Host "Target: web/assets/cesium/Build/Cesium/ + web/assets/satellite.min.js" -ForegroundColor Yellow
Write-Host "See: web/assets/cesium/BUNDLE_INSTRUCTIONS.txt and the .gitignore entry" -ForegroundColor Yellow

$cesiumUrl = "https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium.zip"
$satelliteUrl = "https://cdn.jsdelivr.net/npm/satellite.js@4.1.4/dist/satellite.min.js"

$buildDir = "web/assets/cesium/Build"
$satFile = "web/assets/satellite.min.js"

# Ensure target
New-Item -ItemType Directory -Force -Path $buildDir | Out-Null

# Temp zip path
$tmpZip = [System.IO.Path]::Combine([System.IO.Path]::GetTempPath(), "cesium-bundle-$([System.Guid]::NewGuid()).zip")

Write-Host "-> Downloading Cesium.zip via Invoke-WebRequest (this may take a while, no progress bar in basic parse) ..." -ForegroundColor DarkGray
Invoke-WebRequest -Uri $cesiumUrl -OutFile $tmpZip -UseBasicParsing

Write-Host "-> Extracting archive (Expand-Archive -Force to $buildDir ; will create Cesium/ subdir) ..." -ForegroundColor DarkGray
Expand-Archive -Path $tmpZip -DestinationPath $buildDir -Force

Remove-Item -Path $tmpZip -Force -ErrorAction SilentlyContinue

Write-Host "-> Downloading satellite.min.js ..." -ForegroundColor DarkGray
Invoke-WebRequest -Uri $satelliteUrl -OutFile $satFile -UseBasicParsing

# Post-extract verification (critical files from BUNDLE_INSTRUCTIONS)
$cesiumJs = Join-Path $buildDir "Cesium/Cesium.js"
$widgetsCss = Join-Path $buildDir "Cesium/Widgets/widgets.css"

if ( (Test-Path $cesiumJs) -and (Test-Path $widgetsCss) -and (Test-Path $satFile) ) {
    Write-Host "✅ SUCCESS: Cesium offline bundle installed." -ForegroundColor Green
    Write-Host "   Cesium.js: $cesiumJs" -ForegroundColor Green
    Write-Host "   Widgets:   $widgetsCss" -ForegroundColor Green
    Write-Host "   Textures:  $(Join-Path $buildDir 'Cesium/Assets/Textures/NaturalEarthII/') (and SkyBox if present in zip)" -ForegroundColor Green
    Write-Host "   satellite: $satFile" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  - Do NOT commit anything under web/assets/cesium/Build/ (enforced by updated .gitignore)" -ForegroundColor Cyan
    Write-Host "  - Test fully offline: start server (python -m server or flask), load UI, kill WiFi, reload." -ForegroundColor Cyan
    Write-Host "  - Placeholders in Build/ were for structure only; now replaced by real bundle." -ForegroundColor Cyan
} else {
    Write-Host "❌ Verification failed after extract/download." -ForegroundColor Red
    Write-Host "Contents of $buildDir :" -ForegroundColor Red
    Get-ChildItem -Path $buildDir -Recurse -ErrorAction SilentlyContinue | Select-Object -First 20
    Write-Host "Check the $buildDir/Cesium/ tree manually. The zip layout for the release may have varied." -ForegroundColor Red
    exit 1
}

Write-Host "=== setup_cesium.ps1 complete (SUB-TASK C) ===" -ForegroundColor Cyan
Write-Host "Reminder: the Build/ dir is now ignored; only run this setup locally after clone." -ForegroundColor Magenta
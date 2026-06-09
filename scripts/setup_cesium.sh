#!/usr/bin/env bash
#
# scripts/setup_cesium.sh
# SUB-TASK C for Cesium offline bundle (AstraShield Phase 8)
# Automates the one-time download + extract of CesiumJS 1.117 + satellite.js
# into web/assets/ for fully static, offline, no-CDN, no-Ion compliance.
#
# Usage: ./scripts/setup_cesium.sh   (from repo root)
# After: verify key files, then you may load index.html / serve with WiFi completely off.
#
# Exact bash content per task spec. Matches BUNDLE_INSTRUCTIONS.txt.
#

set -euo pipefail

echo "=== AstraShield CesiumJS offline bundle setup (SUB-TASK C) ==="
echo "Downloading pinned Cesium 1.117 (~80-120 MB total with assets) + satellite.js"
echo "Target: web/assets/cesium/Build/Cesium/ + web/assets/satellite.min.js"
echo "See: web/assets/cesium/BUNDLE_INSTRUCTIONS.txt and .gitignore"

CESIUM_URL="https://cesium.com/downloads/cesiumjs/releases/1.117/Build/Cesium.zip"
SATELLITE_URL="https://cdn.jsdelivr.net/npm/satellite.js@4.1.4/dist/satellite.min.js"

BUILD_DIR="web/assets/cesium/Build"
SAT_FILE="web/assets/satellite.min.js"

mkdir -p "$BUILD_DIR"

# Portable temp zip
if command -v mktemp >/dev/null 2>&1; then
  TMP_ZIP="$(mktemp -t cesium.XXXXXX).zip"
else
  TMP_ZIP="cesium-bundle-$$.zip"
fi

echo "-> Downloading Cesium.zip (curl) ..."
curl -fL --progress-bar -o "$TMP_ZIP" "$CESIUM_URL"

echo "-> Extracting (unzip -o to $BUILD_DIR; expects to create Cesium/ subdir) ..."
unzip -o "$TMP_ZIP" -d "$BUILD_DIR"

rm -f "$TMP_ZIP" || true

echo "-> Downloading satellite.min.js ..."
curl -fL -o "$SAT_FILE" "$SATELLITE_URL"

# Post-extract verification (critical files from BUNDLE_INSTRUCTIONS)
if [[ -f "$BUILD_DIR/Cesium/Cesium.js" && -f "$BUILD_DIR/Cesium/Widgets/widgets.css" && -f "$SAT_FILE" ]]; then
  echo "✅ SUCCESS: Cesium offline bundle installed."
  echo "   Cesium.js: $BUILD_DIR/Cesium/Cesium.js"
  echo "   Widgets:   $BUILD_DIR/Cesium/Widgets/widgets.css"
  echo "   Textures:  $BUILD_DIR/Cesium/Assets/Textures/NaturalEarthII/ (and SkyBox if present)"
  echo "   satellite: $SAT_FILE"
  echo ""
  echo "Next steps:"
  echo "  - Do NOT commit anything under web/assets/cesium/Build/ (enforced by .gitignore)"
  echo "  - Test fully offline: start server, load UI, kill WiFi, reload."
  echo "  - Placeholders in Build/ were for structure only; now replaced by real bundle."
else
  echo "❌ Verification failed after extract/download."
  echo "Contents of $BUILD_DIR:"
  ls -la "$BUILD_DIR" || true
  echo "Check $BUILD_DIR/Cesium/ manually. Zip structure may have changed for the version."
  exit 1
fi

echo "=== setup_cesium.sh complete (SUB-TASK C) ==="
import os
import urllib.request
import zipfile
import io
import sys

def main():
    print("=== AstraShield Offline Assets Setup ===")
    
    # Paths
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    web_dir = os.path.join(repo_root, "web")
    assets_dir = os.path.join(web_dir, "assets")
    cesium_dest_dir = os.path.join(assets_dir, "cesium")
    satellite_dest = os.path.join(assets_dir, "satellite.min.js")
    
    # 1. Download satellite.min.js
    satellite_url = "https://cdn.jsdelivr.net/npm/satellite.js@4.1.4/dist/satellite.min.js"
    print(f"Downloading satellite.min.js from {satellite_url}...")
    try:
        urllib.request.urlretrieve(satellite_url, satellite_dest)
        size = os.path.getsize(satellite_dest)
        print(f"[SUCCESS] Successfully downloaded satellite.min.js ({size} bytes)")
    except Exception as e:
        print(f"[ERROR] Failed to download satellite.min.js: {e}", file=sys.stderr)
        return 1

    # 2. Download and extract CesiumJS 1.117
    cesium_url = "https://github.com/CesiumGS/cesium/releases/download/1.117/Cesium-1.117.zip"
    print(f"Downloading CesiumJS v1.117 from {cesium_url} (this may take a minute, ~80-120MB)...")
    
    try:
        req = urllib.request.Request(
            cesium_url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req) as response:
            zip_data = response.read()
        print("[SUCCESS] Download complete. Extracting Build/ folder...")
        
        # Extract only the Build/ folder to web/assets/cesium
        with zipfile.ZipFile(io.BytesIO(zip_data)) as zip_ref:
            # Filter for members starting with 'Build/'
            members = [m for m in zip_ref.namelist() if m.startswith("Build/")]
            for member in members:
                zip_ref.extract(member, cesium_dest_dir)
        
        # Verify critical files
        cesium_js_path = os.path.join(cesium_dest_dir, "Build", "Cesium", "Cesium.js")
        widgets_css_path = os.path.join(cesium_dest_dir, "Build", "Cesium", "Widgets", "widgets.css")
        
        if os.path.exists(cesium_js_path) and os.path.exists(widgets_css_path):
            print(f"[SUCCESS] Success: CesiumJS offline bundle installed.")
            print(f"   Cesium.js size: {os.path.getsize(cesium_js_path)} bytes")
            print(f"   widgets.css size: {os.path.getsize(widgets_css_path)} bytes")
        else:
            print("[ERROR] Verification failed: Cesium.js or widgets.css was not found in the expected location.")
            return 1
            
    except Exception as e:
        print(f"[ERROR] Failed to download/extract CesiumJS: {e}", file=sys.stderr)
        return 1
        
    print("=== Setup Complete! ===")
    return 0

if __name__ == "__main__":
    sys.exit(main())

"""
Script: Download dan proses GeoJSON kabupaten Aceh.

Usage:
    python scripts/fetch_geo.py
"""
import json
import httpx
from pathlib import Path

GEO_DIR = Path("data/raw/geo")
OUTPUT = GEO_DIR / "aceh_kabupaten.geojson"

# GeoJSON source: indonesia-geojson by superpikar
GEOJSON_URL = (
    "https://raw.githubusercontent.com/"
    "superpikar/indonesia-geojson/master/indonesia-prov.geojson"
)


def main():
    GEO_DIR.mkdir(parents=True, exist_ok=True)

    if OUTPUT.exists():
        print(f"✅ GeoJSON sudah ada: {OUTPUT}")
        return

    print(f"📥 Downloading GeoJSON dari GitHub...")

    try:
        response = httpx.get(GEOJSON_URL, timeout=30.0, follow_redirects=True)
        response.raise_for_status()

        data = response.json()
        print(f"Total features: {len(data.get('features', []))}")

        # Filter hanya Aceh (cek berbagai kemungkinan field name)
        aceh_features = []
        for feature in data.get("features", []):
            props = feature.get("properties", {})
            name_val = (
                props.get("Propinsi", "")
                or props.get("PROPINSI", "")
                or props.get("name", "")
                or ""
            )
            if "ACEH" in name_val.upper() or "NANGGROE" in name_val.upper():
                aceh_features.append(feature)

        if aceh_features:
            aceh_geojson = {
                "type": "FeatureCollection",
                "features": aceh_features
            }
        else:
            # Simpan semua jika filter gagal
            aceh_geojson = data
            print("⚠️  Filter Aceh gagal, menyimpan semua data Indonesia")

        with open(OUTPUT, "w", encoding="utf-8") as f:
            json.dump(aceh_geojson, f, ensure_ascii=False, indent=2)

        print(f"✅ Disimpan: {OUTPUT}")
        print(f"   Jumlah features: {len(aceh_geojson['features'])}")

    except Exception as e:
        print(f"❌ Error: {e}")
        print("Manual: Download dari https://github.com/superpikar/indonesia-geojson")
        print(f"Simpan ke: {OUTPUT}")


if __name__ == "__main__":
    main()

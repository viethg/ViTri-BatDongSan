# Tải dữ liệu OSM phục vụ đặc trưng theo đơn vị (Overpass, ODbL). File đã có thì bỏ qua.
# Chạy: python src/w2/step_osm_download.py  → data/external/osm/features/*.json
import json, time
from pathlib import Path
import requests

BBOX = "15.918,107.8188,16.2155,108.3391"     # cùng khung với đường OSM đã tải
WIDE = "15.8,107.8,16.4,108.5"                # rộng hơn cho bờ biển
OUT = Path("data/external/osm/features")
OUT.mkdir(parents=True, exist_ok=True)
URLS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter"]

QUERIES = {
    "pois": f"""[out:json][timeout:300];(
      nwr["amenity"]({BBOX}); nwr["shop"]({BBOX}); nwr["tourism"]({BBOX}); nwr["leisure"]({BBOX});
      nwr["aeroway"="aerodrome"]({BBOX}); nwr["railway"="station"]({BBOX}); nwr["natural"="beach"]({BBOX});
    ); out tags center;""",
    "buildings": f"""[out:json][timeout:600];way["building"]({BBOX}); out tags geom;""",
    "water": f"""[out:json][timeout:300];(
      way["natural"="coastline"]({WIDE}); way["waterway"~"^(river|canal)$"]({BBOX}); way["natural"="water"]({BBOX});
    ); out tags geom;""",
    "landuse": f"""[out:json][timeout:300];way["landuse"]({BBOX}); out tags geom;""",
}

for name, q in QUERIES.items():
    path = OUT / f"{name}.json"
    if path.exists():
        print(f"{name}: đã có, {path.stat().st_size / 1e6:.1f} MB")
        continue
    for attempt in range(6):
        url = URLS[attempt % len(URLS)]
        try:
            r = requests.post(url, data={"data": q}, headers={"User-Agent": "danang-price-research-script"}, timeout=700)
            if r.status_code == 200 and r.content[:1] == b"{":
                j = r.json()
                assert not j.get("remark") or "error" not in j["remark"].lower(), j.get("remark")
                path.write_bytes(r.content)
                print(f"{name}: {len(j['elements']):,} đối tượng, {len(r.content) / 1e6:.1f} MB | thời điểm OSM {j['osm3s']['timestamp_osm_base']} | ghi chú: {j.get('remark')}", flush=True)
                break
            print(f"{name}: lần {attempt + 1} ({url}) mã {r.status_code}", flush=True)
        except Exception as e:
            print(f"{name}: lần {attempt + 1} ({url}) lỗi {type(e).__name__}: {str(e)[:120]}", flush=True)
        time.sleep(45)
    else:
        raise SystemExit(f"Không tải được {name}")
    time.sleep(15)
print("Xong")

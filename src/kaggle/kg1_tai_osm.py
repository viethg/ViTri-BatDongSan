# Phiên ba: tải OSM TP. HCM cũ qua Overpass (nhật ký NK2). Tuần tự, nghỉ 30 s giữa truy vấn, chia ô 2×2.
# Đầu ra: data/external/osm_kaggle/{duong,poi,nuoc}_<ô>.json (không vào git). Ô đã tải thì bỏ qua (chạy lại an toàn).
# Chạy: python src/kaggle/kg1_tai_osm.py
import json, time, hashlib
from pathlib import Path
import requests

URL = "https://overpass-api.de/api/interpreter"
OUT = Path("data/external/osm_kaggle"); OUT.mkdir(parents=True, exist_ok=True)
S, W, N, E = 10.13, 106.35, 11.17, 107.03
LAT = [S, (S + N) / 2, N]; LON = [W, (W + E) / 2, E]
TILES = {f"{i}{j}": (LAT[i], LON[j], LAT[i + 1], LON[j + 1]) for i in range(2) for j in range(2)}
Q = {
    "duong": '[out:json][timeout:900];(way["highway"]["name"]({b});way["highway"~"^(trunk|primary|secondary|tertiary)$"]({b}););out tags geom;',
    "poi": '[out:json][timeout:900];(nwr["amenity"]({b});nwr["shop"]({b});nwr["tourism"]({b});nwr["leisure"]({b});nwr["aeroway"="aerodrome"]({b});nwr["natural"="beach"]({b}););out center tags;',
    "nuoc": '[out:json][timeout:900];(way["waterway"~"^(river|canal)$"]({b});way["natural"="water"]({b});way["natural"="coastline"]({b}););out tags geom;',
}
H = {"User-Agent": "research-osm-script/1.0 (low-frequency, academic)"}
first = True
for lop, q in Q.items():
    for t, (s, w, n, e) in TILES.items():
        f = OUT / f"{lop}_{t}.json"
        if f.exists():
            print("đã có", f); continue
        if not first:
            time.sleep(30)
        first = False
        body = q.replace("{b}", f"{s},{w},{n},{e}")
        CHO = [30, 60, 90, 120, 120, 120]            # chờ tăng dần giữa các lần thử lại (giây)
        for k in range(len(CHO) + 1):
            t0 = time.time()
            r = requests.post(URL, data={"data": body}, headers=H, timeout=1000)
            if r.status_code == 200:
                el = r.json()["elements"]
                f.write_bytes(r.content)
                print(f"{f}: {len(el):,} phần tử, {len(r.content) / 1e6:.1f} MB, {time.time() - t0:.0f} s, md5 {hashlib.md5(r.content).hexdigest()}", flush=True)
                break
            if k == len(CHO):
                break
            print(f"{lop} {t}: HTTP {r.status_code}, thử lại sau {CHO[k]} s", flush=True)
            time.sleep(CHO[k])
        if not f.exists():
            raise SystemExit(f"không tải được {lop} {t} sau {len(CHO) + 1} lần thử")
print("Xong", time.strftime("%Y-%m-%d %H:%M:%S"))

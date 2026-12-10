# Phiên ba (NK6 mục E): trích POI và nước của khung TP. HCM cũ từ PBF Geofabrik của phiên phụ (CHỈ ĐỌC), theo cách src/vin/vin_osm_pbf.py.
# Chỉ mục vị trí nút đặt trên đĩa (sparse_file_array, cache/kaggle/) để ít RAM; tiến trình ưu tiên thấp.
# Chạy: python src/kaggle/kg4_osm_pbf.py → data/external/osm_kaggle/pbf_poi.json, pbf_nuoc.json
import hashlib, json, os, time
from pathlib import Path
import numpy as np, osmium, psutil
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
PBF = "data/external/osm_vin/vietnam-261128.osm.pbf"
S, W, N, E = 10.13, 106.35, 11.17, 107.03
trong = lambda la, lo: S <= la <= N and W <= lo <= E
POI = ("amenity", "shop", "tourism", "leisure")
la_poi = lambda t: any(k in t for k in POI) or t.get("aeroway") == "aerodrome" or t.get("natural") == "beach"
la_nuoc = lambda t: t.get("natural") in ("coastline", "water") or t.get("waterway") in ("river", "canal")


class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.poi, s.nuoc = [], []
    def node(s, n):
        if la_poi(n.tags) and n.location.valid() and trong(n.location.lat, n.location.lon):
            s.poi.append({"type": "node", "id": n.id, "lat": n.location.lat, "lon": n.location.lon, "tags": dict(n.tags)})
    def way(s, w):
        t = w.tags
        a, b = la_nuoc(t), la_poi(t)
        if not (a or b): return
        try: g = [(nd.location.lat, nd.location.lon) for nd in w.nodes if nd.location.valid()]
        except Exception: return
        if len(g) < 2: return
        la, lo = float(np.mean([p[0] for p in g])), float(np.mean([p[1] for p in g]))
        if not (trong(g[0][0], g[0][1]) or trong(la, lo)): return
        if a: s.nuoc.append({"type": "way", "id": w.id, "tags": dict(t), "geometry": [{"lat": x, "lon": y} for x, y in g]})
        if b: s.poi.append({"type": "way", "id": w.id, "center": {"lat": la, "lon": lo}, "tags": dict(t)})


md5 = hashlib.md5(open(PBF, "rb").read()).hexdigest()
print(time.strftime("%Y-%m-%d %H:%M"), "| PBF md5", md5); assert md5 == "71d560aa2fc71e87908af6272b571be6"
Path("cache/kaggle").mkdir(parents=True, exist_ok=True)
IDX = f"cache/kaggle/nodes_{os.getpid()}.idx"   # tên theo tiến trình: Windows giữ khóa file đến khi tiến trình thoát
t0 = time.time(); h = H(); h.apply_file(PBF, locations=True, idx=f"sparse_file_array,{IDX}")
print(f"Đọc PBF xong ({time.time() - t0:.0f} s); RSS lớn nhất ~ {psutil.Process().memory_info().peak_wset / 1e9:.2f} GB", flush=True)
for ten, v in [("poi", h.poi), ("nuoc", h.nuoc)]:
    f = f"data/external/osm_kaggle/pbf_{ten}.json"
    b = json.dumps({"elements": v}, ensure_ascii=False).encode("utf-8"); open(f, "wb").write(b)
    print(f"  {f}: {len(v):,} phần tử, {len(b) / 1e6:.1f} MB, md5 {hashlib.md5(b).hexdigest()}")
print("File chỉ mục tạm", IDX, "(cache/, ngoài git) xóa tay sau khi tiến trình thoát")

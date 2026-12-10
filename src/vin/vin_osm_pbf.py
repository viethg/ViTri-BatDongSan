# Vinhomes V12: trích lớp OSM từ Geofabrik vietnam-261128.osm.pbf (pyosmium 4.3.2) → JSON khuôn "elements" như Overpass, để vin_osm_dac_trung.py đọc.
# Lớp (như truy vấn V6): POI (amenity/shop/tourism/leisure: node và way, tâm) và đường có tên (way, hình học): toàn khung Hà Nội–Văn Giang, TP. HCM;
# nước (coastline, waterway river/canal, natural=water: way, hình học): toàn khung; sử dụng đất (way): ≤ 3 km quanh điểm phân khu; công trình (way): ≤ 1,5 km.
# Không dùng giá. Chạy: python src/vin/vin_osm_pbf.py → data/external/osm_vin/pbf_{pois,water,landuse,highways,buildings}.json, results/vin/log_vin_osm_pbf.txt
import hashlib, json, time
import numpy as np, pandas as pd, osmium
from scipy.spatial import cKDTree
PBF = "data/external/osm_vin/vietnam-261128.osm.pbf"
LOG = open("results/vin/log_vin_osm_pbf.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
md5 = hashlib.md5(open(PBF, "rb").read()).hexdigest()
say(f"{time.strftime('%Y-%m-%d %H:%M')} | nguồn https://download.geofabrik.de/asia/vietnam/vietnam-261128.osm.pbf (dữ liệu 28/11/2026; tải 29/11/2026) | md5 {md5} (Geofabrik công bố 71d560aa2fc71e87908af6272b571be6)")
assert md5 == "71d560aa2fc71e87908af6272b571be6"
BB = [(20.85, 105.60, 21.20, 106.05), (10.30, 106.55, 10.95, 107.05)]
trong = lambda la, lo: any(a <= la <= c and b <= lo <= d for a, b, c, d in BB)
T = pd.read_csv("data/labels/vin/toa_do_phan_khu.csv", encoding="utf-8-sig"); T = T[T.vi_do.notna()]
k_xy = lambda la, lo: np.c_[np.asarray(la) * 111.0, np.asarray(lo) * 111.0 * np.cos(np.radians(16.0 if np.mean(la) < 15 else 21.0))]
TREE = {"hn": cKDTree(k_xy(T.vi_do[T.vi_do > 15], T.kinh_do[T.vi_do > 15])), "hcm": cKDTree(k_xy(T.vi_do[T.vi_do < 15], T.kinh_do[T.vi_do < 15]))}
def gan(la, lo, km):
    t = TREE["hn" if la > 15 else "hcm"]
    return t.query(k_xy([la], [lo]), distance_upper_bound=km)[0][0] <= km
POI = ("amenity", "shop", "tourism", "leisure")
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.L = {k: [] for k in ["pois", "water", "landuse", "highways", "buildings"]}
    def node(s, n):
        if not any(k in n.tags for k in POI) or not n.location.valid(): return
        la, lo = n.location.lat, n.location.lon
        if trong(la, lo): s.L["pois"].append({"type": "node", "id": n.id, "lat": la, "lon": lo, "tags": dict(n.tags)})
    def way(s, w):
        t = w.tags
        loai = ("water" if (t.get("natural") in ("coastline", "water") or t.get("waterway") in ("river", "canal")) else
                "highways" if ("highway" in t and "name" in t) else "buildings" if "building" in t else "landuse" if "landuse" in t else
                "pois" if any(k in t for k in POI) else None)
        if loai is None: return
        try: g = [(nd.location.lat, nd.location.lon) for nd in w.nodes if nd.location.valid()]
        except Exception: return
        if len(g) < 2: return
        la, lo = float(np.mean([p[0] for p in g])), float(np.mean([p[1] for p in g]))
        if not (trong(g[0][0], g[0][1]) or trong(la, lo)): return
        if loai == "buildings" and not gan(la, lo, 1.6): return
        if loai == "landuse" and not gan(la, lo, 3.0): return
        tg = dict(t)
        if loai == "pois":
            s.L["pois"].append({"type": "way", "id": w.id, "center": {"lat": la, "lon": lo}, "tags": tg})
            if "building" not in t: return
        if loai in ("water", "highways", "buildings", "landuse"):
            s.L[loai].append({"type": "way", "id": w.id, "tags": tg, "geometry": [{"lat": a, "lon": b} for a, b in g]})
        # một way có thể vừa là công trình vừa là POI: đã thêm vào pois ở trên, thêm tiếp vào buildings
        if loai == "pois" and "building" in t and gan(la, lo, 1.6):
            s.L["buildings"].append({"type": "way", "id": w.id, "tags": tg, "geometry": [{"lat": a, "lon": b} for a, b in g]})
t0 = time.time(); h = H(); h.apply_file(PBF, locations=True, idx="flex_mem")
say(f"Đọc PBF xong ({time.time() - t0:.0f} s)")
for k, v in h.L.items():
    f = f"data/external/osm_vin/pbf_{k}.json"
    b = json.dumps({"elements": v}, ensure_ascii=False).encode("utf-8"); open(f, "wb").write(b)
    say(f"  {f}: {len(v):,} phần tử, {len(b) / 1e6:.1f} MB, md5 {hashlib.md5(b).hexdigest()}")
LOG.close()

# geo_q Q0a: trích OSM từ PBF Geofabrik (CHỈ ĐỌC) cho khung bao lãnh thổ 12 nhãn tỉnh (+0,03°), một lượt đọc.
# Theo cách src/kaggle/kg4_osm_pbf.py (pyosmium, chỉ mục nút trên đĩa). Không dùng giá, không đọc dữ liệu tin.
# Ra data/interim/geo_q/osm/: duong.parquet (way highway: nút, tọa độ), poi.parquet, place.parquet, line_*.parquet (WKB),
#    vung_*.parquet (đa giác WKB: building, cong_nghiep, nghia_trang, xanh, mat_nuoc).
# Chạy: python src/geo/q0a_trich_pbf.py
import sys, os, hashlib, time, glob
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, geopandas as gpd, osmium, psutil
from q_lib import PBF, PBF_MD5, LANH_THO, GOC_DL, Log
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
OUT = GOC_DL + "osm/"; os.makedirs(OUT, exist_ok=True)
log = Log("results/geo/q0a_log.txt")
t0 = time.time()
log(f"\n===== q0a trích PBF {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
md5 = hashlib.md5(open(PBF, "rb").read()).hexdigest(); log("PBF md5", md5); assert md5 == PBF_MD5

kb = gpd.read_file("data/external/kontur/kontur_boundaries_VN_20230628.gpkg", columns=["name", "admin_level"])
kb = kb[kb.admin_level == 4]
ten = sorted({t for v in LANH_THO.values() for t in v})
BOX = []
for t in ten:
    g = kb[kb["name"] == t]; assert len(g) == 1, t
    W, S, E, N = g.geometry.iloc[0].bounds
    BOX.append((S - .03, W - .03, N + .03, E + .03))
BOX = np.array(BOX)
log(f"{len(BOX)} khung bao tỉnh cũ (lãnh thổ 12 nhãn), đệm 0,03°")


def trong(la, lo):
    return bool(((BOX[:, 0] <= la) & (la <= BOX[:, 2]) & (BOX[:, 1] <= lo) & (lo <= BOX[:, 3])).any())


POI = ("amenity", "shop", "tourism", "leisure")
la_poi = lambda t: any(k in t for k in POI) or t.get("aeroway") == "aerodrome" or t.get("natural") == "beach"
COT_POI = ["amenity", "shop", "tourism", "leisure", "aeroway", "natural", "iata", "name", "religion", "landuse"]
WKB = osmium.geom.WKBFactory()


def loai_vung(t):
    if "building" in t and t.get("building") != "no":
        return "building"
    lu, le, na, am = t.get("landuse"), t.get("leisure"), t.get("natural"), t.get("amenity")
    if lu == "industrial":
        return "cong_nghiep"
    if lu == "cemetery" or am == "grave_yard":
        return "nghia_trang"
    if le in ("park", "garden") or lu in ("grass", "recreation_ground", "village_green"):
        return "xanh"
    if na == "water" or lu in ("reservoir", "basin") or t.get("water") is not None:
        return "mat_nuoc"
    return None


class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__()
        s.poi, s.place, s.duong, s.line = [], [], [], {"rail": [], "nuoc": []}
        s.vung = {k: [] for k in ["building", "cong_nghiep", "nghia_trang", "xanh", "mat_nuoc"]}
        s.phan = {k: 0 for k in s.vung}; s.n_area = 0

    def node(s, n):
        t = n.tags
        if len(t) == 0 or not n.location.valid():
            return
        la, lo = n.location.lat, n.location.lon
        if not trong(la, lo):
            return
        if la_poi(t):
            s.poi.append({"lat": la, "lon": lo, "kieu": "node", **{c: t.get(c) for c in COT_POI}})
        if t.get("place") in ("city", "town", "village", "suburb", "quarter") and "name" in t:
            s.place.append({"lat": la, "lon": lo, "place": t.get("place"), "name": t.get("name"), "capital": t.get("capital")})

    def way(s, w):
        t = w.tags
        hw, rw, ww, na = t.get("highway"), t.get("railway"), t.get("waterway"), t.get("natural")
        poi = la_poi(t)
        if not (hw or rw == "rail" or ww or na in ("water", "coastline") or poi):
            return
        try:
            nd = [(x.ref, x.location.lat, x.location.lon) for x in w.nodes if x.location.valid()]
        except Exception:
            return
        if len(nd) < 2:
            return
        lat = np.array([p[1] for p in nd]); lon = np.array([p[2] for p in nd])
        if not (trong(lat[0], lon[0]) or trong(lat[-1], lon[-1]) or trong(lat.mean(), lon.mean())):
            return
        if hw:
            s.duong.append({"way_id": w.id, "highway": hw, "name": t.get("name"), "nodes": [p[0] for p in nd], "lat": lat, "lon": lon})
        if rw == "rail" and t.get("service") is None:
            s.line["rail"].append({"way_id": w.id, "kieu": "rail", "lat": lat, "lon": lon})
        if ww or na in ("water", "coastline"):
            s.line["nuoc"].append({"way_id": w.id, "kieu": ww or na, "lat": lat, "lon": lon})
        if poi:
            s.poi.append({"lat": float(lat.mean()), "lon": float(lon.mean()), "kieu": "way", **{c: t.get(c) for c in COT_POI}})

    def area(s, a):
        k = loai_vung(a.tags)
        if k is None:
            return
        s.n_area += 1
        try:
            r = next(iter(a.outer_rings())); p = next(iter(r))
            if not trong(p.lat, p.lon):
                return
            s.vung[k].append(bytes.fromhex(WKB.create_multipolygon(a)))
        except Exception:
            return
        if len(s.vung[k]) >= 400_000:
            s.xa(k)

    def xa(s, k):
        if not s.vung[k]:
            return
        f = f"{OUT}vung_{k}_{s.phan[k]:03d}.parquet"
        pd.DataFrame({"wkb": s.vung[k]}).to_parquet(f)
        s.phan[k] += 1; s.vung[k] = []
        log(f"  ghi {f} ({time.time() - t0:.0f} s, RSS {psutil.Process().memory_info().rss / 1e9:.2f} GB)")


for f in glob.glob(OUT + "vung_*.parquet"):
    os.remove(f)      # chỉ file do chính script này ghi trước đó (chạy lại)
IDX = f"{GOC_DL}nodes_{os.getpid()}.idx"
h = H()
h.apply_file(PBF, locations=True, idx=f"sparse_file_array,{IDX}")
for k in h.vung:
    h.xa(k)
log(f"Đọc PBF xong ({time.time() - t0:.0f} s); RSS lớn nhất ~ {psutil.Process().memory_info().peak_wset / 1e9:.2f} GB; số area xét {h.n_area:,}")
pd.DataFrame(h.poi).to_parquet(OUT + "poi.parquet")
pd.DataFrame(h.place).to_parquet(OUT + "place.parquet")
pd.DataFrame(h.duong).to_parquet(OUT + "duong.parquet")
for k, v in h.line.items():
    pd.DataFrame(v).to_parquet(OUT + f"line_{k}.parquet")
log(f"POI {len(h.poi):,}; place {len(h.place):,}; way highway {len(h.duong):,}; rail {len(h.line['rail']):,}; nước (đường) {len(h.line['nuoc']):,}; "
    f"đa giác: " + ", ".join(f"{k} {h.phan[k]} phần" for k in h.phan))
log(f"File chỉ mục tạm {IDX} — xóa sau khi tiến trình thoát. Tổng {time.time() - t0:.0f} s")

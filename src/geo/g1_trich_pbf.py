# geo_g G0: một lượt đọc dòng chảy pbf cả nước (pyosmium), giữ đối tượng trong khung bao TP. HCM / Hà Nội (khung đa giác tỉnh Kontur 2023 + 0,02°).
# Lớp (cùng định nghĩa nguồn Overpass của Đà Nẵng, chỉ way; POI gồm node và way kín):
#   duong (highway có name hoặc ref), poi (amenity/shop/tourism/leisure, natural=beach, aeroway=aerodrome), nuoc (coastline, river/canal, natural=water dạng đường),
#   cong_trinh (way kín building), dat (way kín landuse), dia_danh (node place), ranh_cu (quan hệ admin_level=8, mọi boundary: ranh giới phường cũ).
# Ghi data/interim/geo_g/{tp}_{lop}.parquet (hình học WKB, WGS84) ngay khi xong, từng lớp, nguyên tử. Chạy lại: bỏ qua nếu đủ file.
# Chạy: python src/geo/g1_trich_pbf.py
import sys, os, time, array
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, geopandas as gpd, shapely, osmium
from g_lib import TP, PBF, KONTUR, ROOT_IN, ghi_pq, Log, cho_ram

LOP = ["duong", "poi", "nuoc", "cong_trinh", "dat", "dia_danh", "ranh_cu"]
log = Log("results/geo/g_log.txt")
f_ra = lambda tp, l: f"{ROOT_IN}{tp}_{l}.parquet"
if all(os.path.exists(f_ra(tp, l)) for tp in TP for l in LOP):
    log("g1_trich_pbf: đủ file, bỏ qua"); sys.exit(0)
cho_ram(log, 2.0)

KB = gpd.read_file(KONTUR, where="admin_level = 4")
BB = {}
for tp, c in TP.items():
    a, b, cc, d = KB[KB.name == c["kontur"]].geometry.iloc[0].bounds
    BB[tp] = (a - 0.02, b - 0.02, cc + 0.02, d + 0.02)           # lon_min, lat_min, lon_max, lat_max
del KB
log(f"\n===== g1_trich_pbf {time.strftime('%Y-%m-%d %H:%M:%S')}: khung {BB}")

def tp_cua(lon, lat):
    for tp, (a, b, c, d) in BB.items():
        if a <= lon <= c and b <= lat <= d:
            return tp
    return None

POI_K = ("amenity", "shop", "tourism", "leisure")
PLACE = {"suburb", "quarter", "neighbourhood", "village", "town", "hamlet", "city_block", "locality"}
class Kho:                                   # tọa độ phẳng + chỉ số đầu mỗi hình, để dựng hình học hàng loạt
    def __init__(s):
        s.x, s.y, s.dau, s.meta = array.array("d"), array.array("d"), array.array("q"), []
    def them(s, xs, ys, meta):
        s.dau.append(len(s.x)); s.x.extend(xs); s.y.extend(ys); s.meta.append(meta)
K = {(tp, l): Kho() for tp in TP for l in ("duong", "nuoc", "cong_trinh", "dat")}
POI = {tp: [] for tp in TP}; DD = {tp: [] for tp in TP}; RC = {tp: [] for tp in TP}
dem = {"way_thieu_toa_do": 0, "vung_loi": 0}
fab = osmium.geom.WKBFactory()

t0 = time.time()
fp = (osmium.FileProcessor(PBF).with_locations()
      .with_areas(osmium.filter.TagFilter(("admin_level", "8")))
      .with_filter(osmium.filter.KeyFilter("highway", "building", "landuse", "natural", "waterway", "amenity", "shop", "tourism",
                                           "leisure", "aeroway", "place", "admin_level")))
n_obj = 0
for o in fp:
    n_obj += 1
    if n_obj % 2_000_000 == 0:
        log(f"  … {n_obj:,} đối tượng có thẻ, {time.time() - t0:.0f} s")
    t = o.tags
    if o.is_node():
        if not o.location.valid():
            continue
        lon, lat = o.location.lon, o.location.lat
        tp = tp_cua(lon, lat)
        if tp is None:
            continue
        if any(k in t for k in POI_K) or t.get("natural") == "beach" or t.get("aeroway") == "aerodrome":
            POI[tp].append((lon, lat, t.get("amenity"), t.get("shop"), t.get("tourism"), t.get("leisure"), t.get("natural"),
                            t.get("aeroway"), t.get("iata"), t.get("name")))
        if t.get("place") in PLACE and "name" in t:
            DD[tp].append((lon, lat, t.get("place"), t.get("name")))
    elif o.is_way():
        hw, bd, lu = t.get("highway"), t.get("building"), t.get("landuse")
        nat, ww = t.get("natural"), t.get("waterway")
        la_poi = any(k in t for k in POI_K) or nat == "beach" or t.get("aeroway") == "aerodrome"
        la_duong = hw is not None and ("name" in t or "ref" in t)
        la_nuoc = nat in ("coastline", "water") or ww in ("river", "canal")
        if not (la_duong or bd or lu or la_nuoc or la_poi):
            continue
        try:
            xs = [n.lon for n in o.nodes]; ys = [n.lat for n in o.nodes]
        except osmium.InvalidLocationError:
            dem["way_thieu_toa_do"] += 1; continue
        if len(xs) < 2:
            continue
        tp = None
        for k in range(0, len(xs), max(1, len(xs) // 8)):          # có điểm nào trong khung
            tp = tp_cua(xs[k], ys[k])
            if tp: break
        if tp is None:
            tp = tp_cua(xs[-1], ys[-1])
            if tp is None: continue
        kin = len(xs) >= 4 and xs[0] == xs[-1] and ys[0] == ys[-1]
        if la_duong:
            K[(tp, "duong")].them(xs, ys, (o.id, t.get("name"), t.get("ref"), hw, t.get("oneway")))
        if la_nuoc:
            K[(tp, "nuoc")].them(xs, ys, ("coastline" if nat == "coastline" else ("water" if nat == "water" else ww),))
        if bd and kin:
            K[(tp, "cong_trinh")].them(xs, ys, ())
        if lu and kin:
            K[(tp, "dat")].them(xs, ys, (lu,))
        if la_poi and kin:
            POI[tp].append((float(np.mean(xs[:-1])), float(np.mean(ys[:-1])), t.get("amenity"), t.get("shop"), t.get("tourism"), t.get("leisure"),
                            nat, t.get("aeroway"), t.get("iata"), t.get("name")))
    elif o.is_area():
        if o.from_way() or t.get("admin_level") != "8" or "name" not in t:
            continue
        try:
            g = shapely.from_wkb(fab.create_multipolygon(o))
        except Exception:
            dem["vung_loi"] += 1; continue
        c = g.representative_point()
        tp = tp_cua(c.x, c.y)
        if tp:
            RC[tp].append((o.orig_id(), t.get("name"), t.get("boundary"), t.get("population"), shapely.to_wkb(g)))
log(f"  Đọc pbf xong: {n_obj:,} đối tượng có thẻ, {time.time() - t0:.0f} s; {dem}")


def dung(k, loai):
    x, y, dau = np.frombuffer(k.x), np.frombuffer(k.y), np.frombuffer(k.dau, dtype=np.int64)
    if len(dau) == 0:
        return np.array([], dtype=object)
    idx = np.repeat(np.arange(len(dau)), np.diff(np.r_[dau, len(x)]))
    xy = np.c_[x, y]
    if loai == "line":
        return shapely.linestrings(xy, indices=idx)
    return shapely.polygons(shapely.linearrings(xy, indices=idx))


for tp in TP:
    for l in LOP:
        f = f_ra(tp, l)
        if os.path.exists(f):
            continue
        if l in ("duong", "nuoc", "cong_trinh", "dat"):
            k = K[(tp, l)]
            g = dung(k, "line" if l in ("duong", "nuoc") else "poly")
            cols = {"duong": ["osm_id", "name", "ref", "highway", "oneway"], "nuoc": ["loai"], "cong_trinh": [], "dat": ["lu"]}[l]
            df = pd.DataFrame(k.meta, columns=cols) if cols else pd.DataFrame(index=range(len(g)))
            df["wkb"] = shapely.to_wkb(g)
        elif l == "poi":
            df = pd.DataFrame(POI[tp], columns=["lon", "lat", "amenity", "shop", "tourism", "leisure", "natural", "aeroway", "iata", "name"])
        elif l == "dia_danh":
            df = pd.DataFrame(DD[tp], columns=["lon", "lat", "place", "name"])
        else:
            df = pd.DataFrame(RC[tp], columns=["osm_id", "name", "boundary", "population", "wkb"])
        ghi_pq(df, f)
        log(f"  {tp} {l}: {len(df):,} dòng → {f}")
log(f"g1_trich_pbf xong ({time.time() - t0:.0f} s)")

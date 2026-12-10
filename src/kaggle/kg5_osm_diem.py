# Phiên ba (NK6 mục D, E): 28 cột OSM tại điểm cho bốn bộ tọa độ: P (tâm phường), U (tâm đơn vị), E (tin), EX (tin, tọa độ xáo trong đơn vị).
# Mã và bán kính như src/w2/p1_osm_features.py. POI, nước: PBF trích (kg4); đường có tên: Overpass (NK2). KHÔNG dùng giá.
# Chạy: python src/kaggle/kg5_osm_diem.py → data/interim/kaggle/kg5_osm_{P,U,E,EX}.parquet
import sys, json, time
sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd, geopandas as gpd, shapely, psutil
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from kg_lib import roads, nearest, load_scope, UTM, NFC
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
t0 = time.time()
d = load_scope()
v = pd.read_parquet("data/interim/kaggle/kg3_vi_tri.parquet")
assert (v.listing_id.values == d.listing_id.values).all()
d["unit"] = v.unit.values

# ---------- bốn bộ tọa độ ----------
XYS = {"E": d[["X", "Y"]].values,
       "U": d.groupby("unit")[["X", "Y"]].transform("mean").values,
       "P": d.groupby("phuong")[["X", "Y"]].transform("mean").values}
rng = np.random.default_rng(42)
ex = d[["X", "Y"]].values.copy()
for u, idx in sorted(d.groupby("unit").indices.items()):
    ex[idx] = ex[idx[rng.permutation(len(idx))]]
XYS["EX"] = ex
moved = (np.abs(ex - XYS["E"]).sum(1) > 0)
print(f"Xáo trong đơn vị: {moved.mean():.1%} tin đổi tọa độ (đơn vị 1 tin hoặc tọa độ trùng thì không đổi); "
      f"tâm đơn vị sau xáo trùng tâm trước xáo: {np.allclose(pd.DataFrame(ex).groupby(d.unit.values).transform('mean').values, XYS['U'])}")

# ---------- POI ----------
el = json.load(open("data/external/osm_kaggle/pbf_poi.json", encoding="utf-8"))["elements"]
poi = pd.DataFrame([{"lat": e["lat"] if e["type"] == "node" else e["center"]["lat"], "lon": e["lon"] if e["type"] == "node" else e["center"]["lon"],
                     **e["tags"]} for e in el])
p = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
poi["x"], poi["y"] = p.x.values, p.y.values
col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
GROUPS = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
          "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
          "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
          "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
          "tai_chinh": am.isin(["bank", "atm"]), "du_lich": to.notna(), "giai_tri": le.notna(),
          "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()}
print("POI (PBF):", len(poi), {k: int(m.sum()) for k, m in GROUPS.items()})
ov = sum(len(json.load(open(f"data/external/osm_kaggle/poi_{t}.json", encoding="utf-8"))["elements"]) for t in ["00", "01", "10", "11"])
print(f"Đối chiếu: POI Overpass (NK2, có relation, không dùng) {ov:,}")
nm = col("name").fillna("").map(NFC).str.lower()
bt = poi[nm.str.fullmatch(r"chợ bến thành")]
print("Chợ Bến Thành trong PBF:", len(bt), bt[["amenity"]].to_dict("records") if len(bt) else "")
air = poi[col("aeroway").eq("aerodrome") & col("iata").eq("SGN")]
nguon_sb = "PBF"
if len(air) == 0:          # sân bay thường là relation (không trích từ PBF) → lấy tâm từ file Overpass NK2 (out center), ghi rõ
    nguon_sb = "Overpass NK2 (relation)"
    for t in ["00", "01", "10", "11"]:
        for e in json.load(open(f"data/external/osm_kaggle/poi_{t}.json", encoding="utf-8"))["elements"]:
            if e.get("tags", {}).get("iata") == "SGN" and e["tags"].get("aeroway") == "aerodrome":
                c = e.get("center") or {"lat": e["lat"], "lon": e["lon"]}
                q = gpd.GeoSeries(gpd.points_from_xy([c["lon"]], [c["lat"]]), crs=4326).to_crs(UTM)
                air = pd.DataFrame({"x": q.x.values, "y": q.y.values})
assert len(air) >= 1 and len(bt) >= 1
print(f"Sân bay Tân Sơn Nhất: nguồn {nguon_sb}, {len(air)} điểm")
BT = bt[["x", "y"]].values.mean(0, keepdims=True); SB = air[["x", "y"]].values.mean(0, keepdims=True)

# ---------- nước ----------
wt = json.load(open("data/external/osm_kaggle/pbf_nuoc.json", encoding="utf-8"))["elements"]
def lines(pred):
    g = [LineString([(q["lon"], q["lat"]) for q in e["geometry"]]) for e in wt if pred(e["tags"]) and len(e["geometry"]) >= 2]
    return gpd.GeoDataFrame(geometry=g, crs=4326).to_crs(UTM)
river = lines(lambda t: t.get("waterway") in ("river", "canal")); lake = lines(lambda t: t.get("natural") == "water")
print(f"Sông/kênh: {len(river):,} way; mặt nước: {len(lake):,} way")

# ---------- đường có tên (độ dài trong bán kính) ----------
R = roads(); seg = R[R.co_ten].reset_index(drop=True)

def osm_tai(XY):
    F = pd.DataFrame(index=range(len(XY)))
    for name, mask in GROUPS.items():
        tree = cKDTree(poi.loc[mask, ["x", "y"]].values)
        for r in (500, 1000):
            F[f"n_{name}_{r}m"] = tree.query_ball_point(XY, r, return_length=True)
    F["n_poi_500m"] = cKDTree(poi[["x", "y"]].values).query_ball_point(XY, 500, return_length=True)
    for name, mask in [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", GROUPS["cho_sieu_thi"])]:
        F[f"kc_{name}_m"] = cKDTree(poi.loc[mask, ["x", "y"]].values).query(XY)[0]
    F["kc_song_m"] = nearest(XY, river)[0]
    F["kc_mat_nuoc_m"] = nearest(XY, lake)[0]
    F["kc_trung_tam_m"] = np.hypot(XY[:, 0] - BT[0, 0], XY[:, 1] - BT[0, 1])
    F["kc_san_bay_m"] = np.hypot(XY[:, 0] - SB[0, 0], XY[:, 1] - SB[0, 1])
    P = shapely.points(XY)
    for r in (250, 500):
        buf = shapely.buffer(P, r)
        i, j = seg.sindex.query(buf, predicate="intersects")
        F[f"dai_duong_{r}m_km"] = np.bincount(i, shapely.length(shapely.intersection(seg.geometry.values[j], buf[i])), len(P)) / 1000
    return F

for k, XY in XYS.items():
    u, inv = np.unique(XY, axis=0, return_inverse=True)
    F = osm_tai(u).iloc[inv.ravel()].reset_index(drop=True)
    F.insert(0, "y_utm", XY[:, 1]); F.insert(0, "x", XY[:, 0]); F.insert(0, "listing_id", d.listing_id.values)
    F.to_parquet(f"data/interim/kaggle/kg5_osm_{k}.parquet")
    print(f"{k}: {len(u):,} điểm khác nhau → {F.shape[1] - 3} cột OSM; ví dụ trung vị: kc_trung_tam {F.kc_trung_tam_m.median():.0f} m, "
          f"n_poi_500m {F.n_poi_500m.median():.0f}, dai_duong_500m {F.dai_duong_500m_km.median():.2f} km ({time.time() - t0:.0f} s)")
print("Cột:", [c for c in F.columns if c not in ("listing_id", "x", "y_utm")])

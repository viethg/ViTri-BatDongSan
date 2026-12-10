# BẢN _p1 (12/11/2026, PROTOCOL giai đoạn 2, mục C2): sinh từ src/w2/step_osm_features.py bằng thay chuỗi có kiểm tra; quy tắc và tham số giữ nguyên.
# Thêm: chỉ tính đặc trưng mức điểm cho đơn vị chưa có trong bộ nhớ đệm cache/w2/osm_unit_cache_p1.parquet (khóa md5 đầu vào),
# tính lại 20 đơn vị trúng bộ nhớ đệm để kiểm. Mức phường tính lại toàn bộ (trọng số = số tin của df_scope_p1).
# Đầu ra: data/interim/osm_features_unit_p1.parquet, data/interim/osm_features_ward_p1.parquet, data/interim/listing_osm_features_p1.parquet
# Đặc trưng OSM cho từng đơn vị đường × phường, gộp từ các điểm cách 250 m trong data/interim/unit_points.gpkg.
# Tin chỉ ở mức phường nhận đặc trưng trung bình của phường (có trọng số số tin) và cờ dac_trung_muc_phuong = 1.
# Chạy: python src/w2/step_osm_features.py
# Đầu ra: data/interim/osm_features_unit.parquet, data/interim/osm_features_ward.parquet, data/interim/listing_osm_features.parquet
import json, sys, unicodedata
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Polygon, Point
sys.path.insert(0, "src/lib")
from street_norm import norm_key

UTM = 32649
FD = "data/external/osm/features/"
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
load = lambda n: json.load(open(FD + n + ".json", encoding="utf-8"))["elements"]

# ---------- bộ nhớ đệm theo đơn vị (PROTOCOL 4.5): khóa = md5(điểm + hình học + thuộc tính khớp của đơn vị + md5 các file OSM, phường) ----------
import hashlib, glob, os
from pathlib import Path
md5f = lambda f: hashlib.md5(Path(f).read_bytes()).hexdigest()
OSM_IN = sorted(glob.glob(FD + "*.json")) + ["data/external/osm/osm_named_highways_danang.json", "data/interim/wards_danang_47.gpkg"]
OSM_MD5 = hashlib.md5("".join(md5f(f) for f in OSM_IN).encode()).hexdigest()
def unit_keys(pts_path, geom_path):
    p = gpd.read_file(pts_path); g = gpd.read_file(geom_path).set_index("unit_id")
    pk = p.assign(k=[f"{q.x:.9f},{q.y:.9f}" for q in p.geometry]).groupby("unit_id").k.apply(lambda s: "|".join(sorted(s)))
    return pd.Series({u: hashlib.md5("§".join([pk[u], g.geometry[u].wkb_hex, str(g.ward[u]), str(g.co_giap_ranh[u]), str(g.key[u]),
                                                str(g.osm_name[u]), OSM_MD5]).encode()).hexdigest() for u in g.index})
CACHE = Path("cache/w2/osm_unit_cache_p1.parquet")
keys_new = unit_keys("data/interim/unit_points_p1.gpkg", "data/interim/units_geom_p1.gpkg")
if CACHE.exists():
    cache = pd.read_parquet(CACHE); print("Đọc bộ nhớ đệm", CACHE)
else:   # gieo từ kết quả cũ: chỉ hợp lệ khi các file OSM không đổi sau lần tính cũ
    assert max(os.path.getmtime(f) for f in OSM_IN) < os.path.getmtime("data/interim/osm_features_unit.parquet")
    cache = pd.read_parquet("data/interim/osm_features_unit.parquet").drop(columns=["dt_phuong_km2", "mat_do_dan_so"])
    cache["cache_key"] = unit_keys("data/interim/unit_points.gpkg", "data/interim/units_geom.gpkg").reindex(cache.index).values
    print(f"Gieo bộ nhớ đệm từ data/interim/osm_features_unit.parquet: {len(cache):,} đơn vị")
ck = cache.cache_key.reindex(keys_new.index)
hit = keys_new.index[(ck == keys_new).values]
miss = keys_new.index.difference(hit)
CHECK = pd.Index(sorted(hit))[np.random.default_rng(42).permutation(len(hit))[:20]]    # tính lại 20 đơn vị trúng bộ nhớ đệm để kiểm
todo = miss.union(CHECK)
units_all = gpd.read_file("data/interim/units_geom_p1.gpkg").to_crs(UTM)
pts = gpd.read_file("data/interim/unit_points_p1.gpkg").to_crs(UTM)
print(f"Đơn vị có hình học: {len(keys_new):,} | trúng bộ nhớ đệm {len(hit):,} | phải tính {len(miss):,}: {list(miss)} | tính lại để kiểm {len(CHECK)}")
pts = pts[pts.unit_id.isin(todo)].reset_index(drop=True)
units = units_all[units_all.unit_id.isin(todo)].reset_index(drop=True)
wards = gpd.read_file("data/interim/wards_danang_47.gpkg").to_crs(UTM)
XY = np.c_[pts.geometry.x, pts.geometry.y]
print(f"Điểm: {len(pts):,} | đơn vị: {len(units):,} | phường: {len(wards)}")
F = pd.DataFrame({"unit_id": pts.unit_id})

# ---------- POI ----------
rows = []
for e in load("pois"):
    c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
    if c:
        rows.append({"lat": c["lat"], "lon": c["lon"], **e.get("tags", {})})
poi = pd.DataFrame(rows)
pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
poi["x"], poi["y"] = pxy.x.values, pxy.y.values
col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
GROUPS = {
    "giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
    "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
    "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
    "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
    "tai_chinh": am.isin(["bank", "atm"]),
    "du_lich": to.notna(),
    "giai_tri": le.notna(),
    "ton_giao": am.eq("place_of_worship"),
    "cua_hang": sh.notna(),
}
print("Số POI theo nhóm:", {k: int(v.sum()) for k, v in GROUPS.items()}, "| tổng", len(poi))
for name, mask in GROUPS.items():
    tree = cKDTree(poi.loc[mask, ["x", "y"]].values)
    for r in (500, 1000):
        F[f"n_{name}_{r}m"] = [len(i) for i in tree.query_ball_point(XY, r)]
tree = cKDTree(poi[["x", "y"]].values)
F["n_poi_500m"] = [len(i) for i in tree.query_ball_point(XY, 500)]
for name, mask in [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", GROUPS["cho_sieu_thi"])]:
    F[f"kc_{name}_m"] = cKDTree(poi.loc[mask, ["x", "y"]].values).query(XY)[0]

# ---------- khoảng cách tới biển, sông, bãi tắm, sân bay, trung tâm ----------
water = load("water")
def lines(pred):
    out = [LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in water if pred(e.get("tags", {})) and len(e.get("geometry", [])) >= 2]
    return gpd.GeoSeries(out, crs=4326).to_crs(UTM)
coast, river, lake = lines(lambda t: t.get("natural") == "coastline"), lines(lambda t: t.get("waterway") in ("river", "canal")), lines(lambda t: t.get("natural") == "water")
print(f"Đường bờ biển: {len(coast)} | sông/kênh: {len(river)} | mặt nước: {len(lake)}")
P = shapely.points(XY)
F["kc_bien_m"] = shapely.distance(P, shapely.union_all(coast.values))
F["kc_song_m"] = shapely.distance(P, shapely.union_all(river.values))
F["kc_mat_nuoc_m"] = shapely.distance(P, shapely.union_all(lake.values))
beach = poi[col("natural").eq("beach")]
F["kc_bai_tam_m"] = cKDTree(beach[["x", "y"]].values).query(XY)[0]
air = poi[col("aeroway").eq("aerodrome")]
print("Sân bay:", air.get("name").tolist(), "| iata:", air.get("iata").tolist() if "iata" in air else None)
air = air[air.get("iata").eq("DAD")] if "iata" in air and air.get("iata").eq("DAD").any() else air
assert len(air) >= 1
F["kc_san_bay_m"] = cKDTree(air[["x", "y"]].values).query(XY)[0]

road = [e for e in json.load(open("data/external/osm/osm_named_highways_danang.json", encoding="utf-8"))["elements"] if e["type"] == "way" and len(e.get("geometry", [])) >= 2]
rr = gpd.GeoDataFrame({"name": [NFC(e["tags"]["name"]) for e in road], "highway": [e["tags"].get("highway") for e in road]},
                      geometry=[LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in road], crs=4326).to_crs(UTM)
rong = rr[rr.name.str.fullmatch(r"(?i)cầu rồng")]
print("Mốc trung tâm: đường OSM 'Cầu Rồng', số đoạn", len(rong))
assert len(rong) >= 1, "Không thấy Cầu Rồng trong đường OSM"
center = rong.geometry.union_all().centroid
print("Tọa độ mốc trung tâm:", gpd.GeoSeries([center], crs=UTM).to_crs(4326).iloc[0].wkt)
F["kc_trung_tam_m"] = shapely.distance(P, center)

# ---------- mật độ đường quanh điểm ----------
seg = rr.reset_index(drop=True)
for r in (250, 500):
    buf = shapely.buffer(P, r)
    i, j = seg.sindex.query(buf, predicate="intersects")
    L = shapely.length(shapely.intersection(seg.geometry.values[j], buf[i]))
    F[f"dai_duong_{r}m_km"] = np.bincount(i, L, len(P)) / 1000

# ---------- công trình ----------
bd = load("buildings")
polys = [Polygon([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in bd if len(e.get("geometry", [])) >= 4]
bg = gpd.GeoSeries(polys, crs=4326).to_crs(UTM)
bg = bg[bg.is_valid & (bg.area > 5)]
barea = bg.area.values
bxy = np.c_[bg.centroid.x, bg.centroid.y]
btree = cKDTree(bxy)
print(f"Công trình dùng được: {len(bg):,}/{len(bd):,}; diện tích sàn nền trung vị {np.median(barea):.0f} m²")
for r in (250, 500):
    idx = btree.query_ball_point(XY, r)
    F[f"n_cong_trinh_{r}m"] = [len(i) for i in idx]
    F[f"ti_le_phu_cong_trinh_{r}m"] = [barea[i].sum() / (np.pi * r * r) for i in idx]
F["dt_cong_trinh_tv_500m"] = [np.median(barea[i]) if len(i) else np.nan for i in btree.query_ball_point(XY, 500)]

# ---------- sử dụng đất trong bán kính 500 m ----------
lu = load("landuse")
lg = gpd.GeoDataFrame({"lu": [e["tags"]["landuse"] for e in lu if len(e.get("geometry", [])) >= 4]},
                      geometry=[Polygon([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in lu if len(e.get("geometry", [])) >= 4], crs=4326).to_crs(UTM)
lg = lg[lg.is_valid]
print("Sử dụng đất (top 8):", lg.lu.value_counts().head(8).to_dict())
LU = {"dan_cu": ["residential"], "thuong_mai": ["commercial", "retail"], "cong_nghiep": ["industrial"],
      "xanh": ["forest", "farmland", "grass", "meadow", "orchard", "farmyard", "recreation_ground", "village_green"]}
buf = shapely.buffer(P, 500)
for name, vals in LU.items():
    sub = lg[lg.lu.isin(vals)].reset_index(drop=True)
    i, j = sub.sindex.query(buf, predicate="intersects")
    A = shapely.area(shapely.intersection(sub.geometry.values[j], buf[i]))
    F[f"ti_le_dat_{name}_500m"] = np.clip(np.bincount(i, A, len(P)) / (np.pi * 500 ** 2), 0, 1)

# ---------- gộp điểm → đơn vị ----------
feat = [c for c in F.columns if c != "unit_id"]
g = F.groupby("unit_id")
U = g[feat].mean()
for c in ["kc_bien_m", "kc_song_m", "kc_trung_tam_m", "kc_bai_tam_m", "kc_truong_m", "kc_cho_m"]:
    U[c + "_min"] = g[c].min()
for c in ["ti_le_phu_cong_trinh_250m", "n_poi_500m"]:
    U[c + "_dolech"] = g[c].std().fillna(0)         # mức thay đổi dọc đường

# loại đường chính của đơn vị: cấp có tổng chiều dài lớn nhất trong đoạn đường của đơn vị
RANK = {"motorway": 6, "trunk": 6, "motorway_link": 6, "trunk_link": 6, "primary": 5, "primary_link": 5, "secondary": 4, "secondary_link": 4,
        "tertiary": 3, "tertiary_link": 3, "residential": 2, "unclassified": 2, "living_street": 1, "service": 1, "track": 1, "path": 1,
        "footway": 1, "pedestrian": 1, "steps": 1, "cycleway": 1, "road": 2}
rr["key"] = rr.name.map(norm_key)
rr["cap"] = rr.highway.map(RANK).fillna(1)
ug = units.set_index("unit_id")
wb = wards.set_index("ten_moi_2025").geometry
cap = {}
for uid, r in ug.iterrows():
    cand = rr[rr.key == r.key]
    if not isinstance(r.osm_name, str) or len(cand) == 0:     # khớp theo ref: dùng các way chạm hình học đơn vị
        cand = rr.iloc[rr.sindex.query(r.geometry, predicate="intersects")]
    buf_ward = wb[r.ward].buffer(300 if r.co_giap_ranh == 1 else 30)
    L = cand.geometry.intersection(buf_ward).length
    if L.sum() > 0:
        cap[uid] = pd.Series(L.values).groupby(cand.cap.values).sum().idxmax()
U["cap_duong"] = pd.Series(cap)
U["chieu_dai_don_vi_m"] = ug.chieu_dai_m
U["so_diem"] = ug.so_diem
print("Đơn vị theo cấp đường (6 = quốc lộ/cao tốc ... 1 = đường nhỏ):", U.cap_duong.value_counts(dropna=False).sort_index().to_dict())

# ---------- ghép với bộ nhớ đệm ----------
chk = U.loc[U.index.isin(CHECK)]
ref = cache.loc[chk.index, U.columns]
assert np.allclose(chk.values.astype(float), ref.values.astype(float), rtol=1e-9, atol=1e-9, equal_nan=True), "đơn vị kiểm lệch bộ nhớ đệm"
print(f"Kiểm bộ nhớ đệm: {len(chk)} đơn vị tính lại khớp giá trị đã lưu (sai lệch tuyệt đối lớn nhất {np.nanmax(np.abs(chk.values.astype(float) - ref.values.astype(float))):.2e})")
U = pd.concat([cache.loc[hit.difference(CHECK), U.columns], U]).loc[sorted(keys_new.index)]
U.index.name = "unit_id"
CACHE.parent.mkdir(exist_ok=True)
U.assign(cache_key=keys_new.reindex(U.index).values).to_parquet(CACHE)
units = units_all

# ---------- phường ----------
pts_ward = units.set_index("unit_id")[["ward", "n_tin"]]
tmp = U.join(pts_ward)
wmean = tmp.groupby("ward").apply(lambda x: pd.Series(np.average(x[U.columns].fillna(x[U.columns].mean()), axis=0, weights=x.n_tin), index=U.columns), include_groups=False)
missing = sorted(set(wards.ten_moi_2025) - set(wmean.index))
print("Phường không có đơn vị nào (không có đặc trưng trung bình):", missing)
ws = wards.set_index("ten_moi_2025")
wfeat = pd.DataFrame({"dt_phuong_km2": ws.geometry.area / 1e6, "mat_do_dan_so": ws.population / (ws.geometry.area / 1e6)})
W = wmean.join(wfeat, how="outer")
U = U.join(pts_ward.ward).merge(wfeat, left_on="ward", right_index=True, how="left").drop(columns="ward")
U.to_parquet("data/interim/osm_features_unit_p1.parquet")
W.to_parquet("data/interim/osm_features_ward_p1.parquet")

# ---------- mỗi tin một dòng ----------
loc = pd.read_parquet("data/interim/listing_location_p1.parquet").sort_values("scope_row")
has_unit = loc.unit_id.isin(U.index)
A = U.reindex(loc.unit_id.where(has_unit)).reset_index(drop=True)
B = W.reindex(loc.phuong).reset_index(drop=True)[U.columns]
out = A.where(np.repeat(has_unit.values[:, None], A.shape[1], axis=1), B)
out.insert(0, "scope_row", loc.scope_row.values)
out.insert(1, "id", loc.id.values)
out["dac_trung_muc_phuong"] = (~has_unit).astype(int).values
out.to_parquet("data/interim/listing_osm_features_p1.parquet")
print(f"Đã lưu: {U.shape[0]:,} đơn vị × {U.shape[1]} đặc trưng; {W.shape[0]} phường; {len(out):,} tin; dùng đặc trưng mức phường: {int(out.dac_trung_muc_phuong.sum()):,}")
print("Tỉ lệ thiếu lớn nhất:", out[U.columns].isna().mean().sort_values(ascending=False).head(4).round(4).to_dict())

# ---------- kiểm tra hợp lý ----------
print("\nKiểm tra bằng mắt (đường quen thuộc):")
for k in ["vo nguyen giap", "bach dang", "tran phu", "nguyen van linh", "ton duc thang", "le duan"]:
    u = U[U.index.str.startswith(k + "|")].head(1)
    if len(u):
        r = u.iloc[0]
        print(f"  {u.index[0]}: cách biển {r.kc_bien_m:.0f} m, sông {r.kc_song_m:.0f} m, trung tâm {r.kc_trung_tam_m:.0f} m, sân bay {r.kc_san_bay_m:.0f} m, POI 500 m {r.n_poi_500m:.0f}, phủ công trình 250 m {r.ti_le_phu_cong_trinh_250m:.2f}, cấp đường {r.cap_duong}")
print("\nMật độ dữ liệu OSM theo quận (trung bình đơn vị):")
print(tmp.assign(quan=tmp.ward.map(wards.set_index("ten_moi_2025").quan)).groupby("quan")[["n_poi_500m", "n_cong_trinh_500m", "ti_le_phu_cong_trinh_500m"]].mean().round(2).to_string())

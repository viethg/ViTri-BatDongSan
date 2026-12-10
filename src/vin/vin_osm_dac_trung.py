# Vinhomes c3: 39 cột OSM tại điểm phân khu (SPEC_VIN 6.3; nhật ký V10). Mã và bán kính chép từ src/w2/p1_osm_features.py, chỉ đổi điểm đầu vào
# (một điểm/phân khu) và nguồn dữ liệu (data/external/osm_vin/pbf_*.json trích từ Geofabrik, V12; bỏ trùng theo type/id). Bỏ 15 cột (SPEC 6.3). Thêm kc_metro_m (bản (i): ga đang chạy)
# và kc_metro_m_ii (bản (ii): mọi ga khớp luật, kể cả quy hoạch; chỉ cho độ nhạy).
# Chạy: python src/vin/vin_osm_dac_trung.py → data/interim/vin/vin_osm_pk.parquet, results/vin/log_vin_osm_dac_trung.txt
import glob, json, re
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Polygon
UTM = 32648
LOG = open("results/vin/log_vin_osm_dac_trung.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
def gop(lop):
    seen, out = set(), []
    for f in sorted(glob.glob(f"data/external/osm_vin/pbf_{lop}.json")):
        for e in json.load(open(f, encoding="utf-8"))["elements"]:
            k = (e["type"], e["id"])
            if k not in seen: seen.add(k); out.append(e)
    say(f"  lớp {lop}: {len(glob.glob(f'data/external/osm_vin/pbf_{lop}.json'))} file, {len(out):,} phần tử (sau bỏ trùng)")
    return out
# ---------- điểm ----------
T = pd.read_csv("data/labels/vin/toa_do_phan_khu.csv", encoding="utf-8-sig")
S = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["phan_khu", "tinh"])
tinh = S.groupby("phan_khu").tinh.agg(lambda v: v.mode()[0])
T = T[T.vi_do.notna()].reset_index(drop=True); T["tinh"] = T.phan_khu.map(tinh)
P = gpd.GeoSeries(gpd.points_from_xy(T.kinh_do, T.vi_do), crs=4326).to_crs(UTM)
XY = np.c_[P.x, P.y]; PT = shapely.points(XY)
say(f"Điểm: {len(T)} phân khu có tọa độ (bỏ {S.phan_khu.nunique() - len(T)} không tọa độ)")
F = pd.DataFrame({"phan_khu": T.phan_khu})
# ---------- POI ----------
rows = []
for e in gop("pois"):
    c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
    if c: rows.append({"lat": c["lat"], "lon": c["lon"], **e.get("tags", {})})
poi = pd.DataFrame(rows)
pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM); poi["x"], poi["y"] = pxy.x.values, pxy.y.values
col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
GROUPS = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]), "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
          "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
          "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]), "tai_chinh": am.isin(["bank", "atm"]),
          "du_lich": to.notna(), "giai_tri": le.notna(), "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()}
say("  POI theo nhóm: " + str({k: int(v.sum()) for k, v in GROUPS.items()}))
for name, mask in GROUPS.items():
    tree = cKDTree(poi.loc[mask, ["x", "y"]].values)
    for r in (500, 1000): F[f"n_{name}_{r}m"] = [len(i) for i in tree.query_ball_point(XY, r)]
F["n_poi_500m"] = [len(i) for i in cKDTree(poi[["x", "y"]].values).query_ball_point(XY, 500)]
for name, mask in [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", GROUPS["cho_sieu_thi"])]:
    F[f"kc_{name}_m"] = cKDTree(poi.loc[mask, ["x", "y"]].values).query(XY)[0]
# ---------- nước ----------
water = gop("water")
def lines(pred):
    out = [LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in water if pred(e.get("tags", {})) and len(e.get("geometry", [])) >= 2]
    return gpd.GeoSeries(out, crs=4326).to_crs(UTM)
river, lake = lines(lambda t: t.get("waterway") in ("river", "canal")), lines(lambda t: t.get("natural") == "water")
say(f"  sông/kênh {len(river)}, mặt nước {len(lake)}")
F["kc_song_m"] = shapely.distance(PT, shapely.union_all(river.values)); F["kc_mat_nuoc_m"] = shapely.distance(PT, shapely.union_all(lake.values))
# ---------- mốc theo tỉnh (S8: Hưng Yên dùng mốc Hà Nội) ----------
M = {}
for e in json.load(open("data/external/osm_vin/moc.json", encoding="utf-8"))["elements"]:
    t = e.get("tags", {}); c = e.get("center") or {"lat": e.get("lat"), "lon": e.get("lon")}
    if not (8 <= c["lat"] <= 23 and 102 <= c["lon"] <= 110): continue          # bỏ trùng tên ngoài Việt Nam / khác vùng
    k = "HAN" if t.get("iata") == "HAN" else "SGN" if t.get("iata") == "SGN" else ("hk" if "Hoàn Kiếm" in t.get("name", "") else "bt" if "Bến Thành" in t.get("name", "") and c["lat"] < 11.5 else None)
    if k and (k not in M or e["type"] in ("relation", "way")): M[k] = (c["lat"], c["lon"])
say(f"  mốc: {M}")
utm = lambda la, lo: gpd.GeoSeries(gpd.points_from_xy([lo], [la]), crs=4326).to_crs(UTM).iloc[0]
moc_tt = {"Hà Nội": "hk", "Hưng Yên": "hk", "Hồ Chí Minh": "bt"}; moc_sb = {"Hà Nội": "HAN", "Hưng Yên": "HAN", "Hồ Chí Minh": "SGN"}
F["kc_trung_tam_m"] = [shapely.distance(p, utm(*M[moc_tt[t]])) for p, t in zip(PT, T.tinh)]
F["kc_san_bay_m"] = [shapely.distance(p, utm(*M[moc_sb[t]])) for p, t in zip(PT, T.tinh)]
# ---------- metro ----------
CHAY = {"Cát Linh", "La Thành", "Thái Hà", "Láng", "Thượng Đình", "Vành Đai 3", "Phùng Khoang", "Văn Quán", "Hà Đông", "La Khê", "Văn Khê", "Yên Nghĩa",
        "Nhổn", "Minh Khai", "Phú Diễn", "Cầu Diễn", "Lê Đức Thọ", "Đại học Quốc gia", "Chùa Hà", "Cầu Giấy",
        "Bến Thành", "Nhà Hát Thành Phố", "Ba Son", "Công viên Văn Thánh", "Tân Cảng", "Thảo Điền", "An Phú", "Rạch Chiếc", "Phước Long", "Bình Thái",
        "Thủ Đức", "Khu Công Nghệ Cao", "Bến xe Suối Tiên"}
st = []
for e in json.load(open("data/external/osm_vin/metro.json", encoding="utf-8"))["elements"]:
    t = e.get("tags", {}); c = e.get("center") or {"lat": e.get("lat"), "lon": e.get("lon")}
    st.append(dict(ten=t.get("name", ""), la=c["lat"], lo=c["lon"], quy_hoach="mốc xác định nhà ga" in t.get("note", "")))
st = pd.DataFrame(st); st["chay"] = st.ten.isin(CHAY) & ~st.quy_hoach
say(f"  ga metro: {len(st)} (ii); đang chạy (i): {int(st.chay.sum())}: {', '.join(sorted(st.ten[st.chay]))}")
say(f"  ga bị loại ở (i): {', '.join(sorted(st.ten[~st.chay]))}")
gxy = gpd.GeoSeries(gpd.points_from_xy(st.lo, st.la), crs=4326).to_crs(UTM); G = np.c_[gxy.x, gxy.y]
F["kc_metro_m"] = cKDTree(G[st.chay.values]).query(XY)[0]; F["kc_metro_m_ii"] = cKDTree(G).query(XY)[0]
# ---------- đường ----------
road = [e for e in gop("highways") if e["type"] == "way" and len(e.get("geometry", [])) >= 2]
rr = gpd.GeoDataFrame({"highway": [e["tags"].get("highway") for e in road]}, geometry=[LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in road], crs=4326).to_crs(UTM)
for r in (250, 500):
    buf = shapely.buffer(PT, r); i, j = rr.sindex.query(buf, predicate="intersects")
    F[f"dai_duong_{r}m_km"] = np.bincount(i, shapely.length(shapely.intersection(rr.geometry.values[j], buf[i])), len(PT)) / 1000
RANK = {"motorway": 6, "trunk": 6, "motorway_link": 6, "trunk_link": 6, "primary": 5, "primary_link": 5, "secondary": 4, "secondary_link": 4,
        "tertiary": 3, "tertiary_link": 3, "residential": 2, "unclassified": 2, "living_street": 1, "service": 1, "track": 1, "path": 1,
        "footway": 1, "pedestrian": 1, "steps": 1, "cycleway": 1, "road": 2}
near = rr.sindex.nearest(PT, return_all=False)[1]
F["cap_duong"] = rr.highway.iloc[near].map(RANK).fillna(1).values               # như decision_log điểm 275: cấp đoạn đường có tên gần nhất
# ---------- công trình ----------
bd = gop("buildings")
bg = gpd.GeoSeries([Polygon([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in bd if len(e.get("geometry", [])) >= 4], crs=4326).to_crs(UTM)
bg = bg[bg.is_valid & (bg.area > 5)]; barea = bg.area.values; btree = cKDTree(np.c_[bg.centroid.x, bg.centroid.y])
say(f"  công trình dùng được {len(bg):,}")
for r in (250, 500):
    idx = btree.query_ball_point(XY, r)
    F[f"n_cong_trinh_{r}m"] = [len(i) for i in idx]; F[f"ti_le_phu_cong_trinh_{r}m"] = [barea[i].sum() / (np.pi * r * r) for i in idx]
F["dt_cong_trinh_tv_500m"] = [np.median(barea[i]) if len(i) else np.nan for i in btree.query_ball_point(XY, 500)]
# ---------- sử dụng đất 500 m ----------
lu = [e for e in gop("landuse") if len(e.get("geometry", [])) >= 4]
lg = gpd.GeoDataFrame({"lu": [e["tags"]["landuse"] for e in lu]}, geometry=[Polygon([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in lu], crs=4326).to_crs(UTM)
lg = lg[lg.is_valid]
LU = {"dan_cu": ["residential"], "thuong_mai": ["commercial", "retail"], "cong_nghiep": ["industrial"],
      "xanh": ["forest", "farmland", "grass", "meadow", "orchard", "farmyard", "recreation_ground", "village_green"]}
buf = shapely.buffer(PT, 500)
for name, vals in LU.items():
    sub = lg[lg.lu.isin(vals)].reset_index(drop=True); i, j = sub.sindex.query(buf, predicate="intersects")
    F[f"ti_le_dat_{name}_500m"] = np.clip(np.bincount(i, shapely.area(shapely.intersection(sub.geometry.values[j], buf[i])), len(PT)) / (np.pi * 500 ** 2), 0, 1)
COLS = [c for c in F.columns if c not in ("phan_khu", "kc_metro_m_ii")]
assert len(COLS) == 39, len(COLS)
F.to_parquet("data/interim/vin/vin_osm_pk.parquet")
say(f"Đã lưu data/interim/vin/vin_osm_pk.parquet: {len(F)} phân khu × {len(COLS)} cột (+ kc_metro_m_ii)")
say(F.set_index("phan_khu")[["kc_trung_tam_m", "kc_san_bay_m", "kc_metro_m", "kc_metro_m_ii", "kc_song_m", "n_poi_500m", "n_cong_trinh_500m", "cap_duong"]].round(0).to_string())
LOG.close()

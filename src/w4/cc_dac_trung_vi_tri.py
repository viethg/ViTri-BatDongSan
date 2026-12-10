# W4 chung cư: đặc trưng vị trí cho hai nguồn tọa độ (decision_log điểm 274–275, 278). Không học mô hình, không đọc giá hay sai số.
#   Nguồn (a): bảng OSM/ảnh cấp đơn vị và cấp phường của nhà đất (không tính mới).
#   Nguồn (b): tin thuộc dự án bậc 1, 2 → OSM và ảnh tính tại điểm dự án, chép mã của src/w2/p1_osm_features.py và src/w2/p1_sat_features.py.
# Chạy: python src/w4/cc_dac_trung_vi_tri.py → data/interim/cc_vi_tri_a.parquet, cc_vi_tri_b.parquet, results/w4/log_cc_dac_trung_vi_tri.txt
import sys, json, hashlib, time, unicodedata
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, shapely, rasterio
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter, sobel
from shapely.geometry import LineString, Polygon
from sklearn.decomposition import PCA
sys.path.insert(0, "src/lib")
from street_norm import norm_key
from features import OSM_P1, SAT_P1

SEED, UTM = 42, 32649
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
FD = "data/external/osm/features/"
load = lambda n: json.load(open(FD + n + ".json", encoding="utf-8"))["elements"]
LOG = open("results/w4/log_cc_dac_trung_vi_tri.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

S = pd.read_parquet("data/processed/df_scope_cc.parquet")
T = pd.read_parquet("data/interim/cc_toa_do.parquet")
assert (T.id.values == S.id.values).all()
bac = T.bac.values; co_u = T.xy_muc_phuong_a.values == 0
uid = (S.street_key.fillna("") + "|" + S.phuong).values

# =================== nguồn (a) ===================
OU = pd.read_parquet("data/interim/osm_features_unit_p1.parquet")
OW = pd.read_parquet("data/interim/osm_features_ward_p1.parquet")
ocols = [c for c in OSM_P1 if c != "dac_trung_muc_phuong"]
assert set(co_u) <= {True, False} and pd.Index(uid[co_u]).isin(OU.index).all(), "đơn vị có tọa độ nhưng không có OSM"
oa = np.where(co_u[:, None], OU[ocols].reindex(uid).values, OW[ocols].reindex(S.phuong.values).values)
A = pd.DataFrame(oa, columns=ocols); A["dac_trung_muc_phuong"] = (~co_u).astype(int)
# ảnh: bảng đơn vị từ listing_sat_p1, phường = trung bình đơn vị trọng số số tin (như p1_sat_features.py)
loc = pd.read_parquet("data/interim/listing_location_p1.parquet").sort_values("scope_row")
LS = pd.read_parquet("data/interim/sat/listing_sat_p1.parquet")
assert (LS.scope_row.values == loc.scope_row.values).all()
lu = LS.assign(unit_id=loc.unit_id.values)[LS.dac_trung_muc_phuong.values == 0]
SU = lu.groupby("unit_id")[SAT_P1].first()
assert (lu.groupby("unit_id")[SAT_P1].nunique(dropna=False) <= 1).all().all()
meta = gpd.read_file("data/interim/units_geom_p1.gpkg").set_index("unit_id")[["ward", "n_tin"]]
t = SU.join(meta)
SW = t.groupby("ward").apply(lambda x: pd.Series(np.average(x[SAT_P1], axis=0, weights=x.n_tin), index=SAT_P1), include_groups=False)
lw = LS.assign(phuong=loc.phuong.values)[LS.dac_trung_muc_phuong.values == 1]
d = np.abs(SW.reindex(lw.phuong)[SAT_P1].values - lw[SAT_P1].values)
say(f"Kiểm ảnh mức phường: {len(lw):,} tin nhà đất mức phường, sai lệch lớn nhất so với trung bình tính lại {np.nanmax(d):.2e}")
assert np.nanmax(d) < 1e-6
assert pd.Index(uid[co_u]).isin(SU.index).all()
sa = np.where(co_u[:, None], SU.reindex(uid).values, SW.reindex(S.phuong.values).values)
A = pd.concat([A, pd.DataFrame(sa, columns=SAT_P1)], axis=1)
A.insert(0, "id", S.id.values); A.insert(1, "x", T.xa.values); A.insert(2, "y_utm", T.ya.values)

# =================== nguồn (b): đặc trưng mức điểm (chép p1_osm_features.py) ===================
rows = []
for e in load("pois"):
    c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
    if c: rows.append({"lat": c["lat"], "lon": c["lon"], **e.get("tags", {})})
poi = pd.DataFrame(rows)
pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
poi["x"], poi["y"] = pxy.x.values, pxy.y.values
col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
GROUPS = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
          "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
          "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
          "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
          "tai_chinh": am.isin(["bank", "atm"]), "du_lich": to.notna(), "giai_tri": le.notna(),
          "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()}
water = load("water")
def lines(pred):
    out = [LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in water if pred(e.get("tags", {})) and len(e.get("geometry", [])) >= 2]
    return gpd.GeoSeries(out, crs=4326).to_crs(UTM)
coast, river, lake = lines(lambda t: t.get("natural") == "coastline"), lines(lambda t: t.get("waterway") in ("river", "canal")), lines(lambda t: t.get("natural") == "water")
U_coast, U_river, U_lake = shapely.union_all(coast.values), shapely.union_all(river.values), shapely.union_all(lake.values)
beach = poi[col("natural").eq("beach")]
air = poi[col("aeroway").eq("aerodrome")]
air = air[air.get("iata").eq("DAD")] if "iata" in air and air.get("iata").eq("DAD").any() else air
road = [e for e in json.load(open("data/external/osm/osm_named_highways_danang.json", encoding="utf-8"))["elements"] if e["type"] == "way" and len(e.get("geometry", [])) >= 2]
rr = gpd.GeoDataFrame({"name": [NFC(e["tags"]["name"]) for e in road], "highway": [e["tags"].get("highway") for e in road]},
                      geometry=[LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in road], crs=4326).to_crs(UTM)
center = rr[rr.name.str.fullmatch(r"(?i)cầu rồng")].geometry.union_all().centroid
seg = rr.reset_index(drop=True)
bd = load("buildings")
bg = gpd.GeoSeries([Polygon([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in bd if len(e.get("geometry", [])) >= 4], crs=4326).to_crs(UTM)
bg = bg[bg.is_valid & (bg.area > 5)]
barea = bg.area.values; btree = cKDTree(np.c_[bg.centroid.x, bg.centroid.y])
lu_ = load("landuse")
lg = gpd.GeoDataFrame({"lu": [e["tags"]["landuse"] for e in lu_ if len(e.get("geometry", [])) >= 4]},
                      geometry=[Polygon([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in lu_ if len(e.get("geometry", [])) >= 4], crs=4326).to_crs(UTM)
lg = lg[lg.is_valid]
LU = {"dan_cu": ["residential"], "thuong_mai": ["commercial", "retail"], "cong_nghiep": ["industrial"],
      "xanh": ["forest", "farmland", "grass", "meadow", "orchard", "farmyard", "recreation_ground", "village_green"]}

def osm_diem(XY):
    F = pd.DataFrame(index=range(len(XY)))
    for name, mask in GROUPS.items():
        tree = cKDTree(poi.loc[mask, ["x", "y"]].values)
        for r in (500, 1000):
            F[f"n_{name}_{r}m"] = [len(i) for i in tree.query_ball_point(XY, r)]
    F["n_poi_500m"] = [len(i) for i in cKDTree(poi[["x", "y"]].values).query_ball_point(XY, 500)]
    for name, mask in [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", GROUPS["cho_sieu_thi"])]:
        F[f"kc_{name}_m"] = cKDTree(poi.loc[mask, ["x", "y"]].values).query(XY)[0]
    P = shapely.points(XY)
    F["kc_bien_m"] = shapely.distance(P, U_coast); F["kc_song_m"] = shapely.distance(P, U_river); F["kc_mat_nuoc_m"] = shapely.distance(P, U_lake)
    F["kc_bai_tam_m"] = cKDTree(beach[["x", "y"]].values).query(XY)[0]
    F["kc_san_bay_m"] = cKDTree(air[["x", "y"]].values).query(XY)[0]
    F["kc_trung_tam_m"] = shapely.distance(P, center)
    for r in (250, 500):
        buf = shapely.buffer(P, r)
        i, j = seg.sindex.query(buf, predicate="intersects")
        F[f"dai_duong_{r}m_km"] = np.bincount(i, shapely.length(shapely.intersection(seg.geometry.values[j], buf[i])), len(P)) / 1000
    for r in (250, 500):
        idx = btree.query_ball_point(XY, r)
        F[f"n_cong_trinh_{r}m"] = [len(i) for i in idx]
        F[f"ti_le_phu_cong_trinh_{r}m"] = [barea[i].sum() / (np.pi * r * r) for i in idx]
    F["dt_cong_trinh_tv_500m"] = [np.median(barea[i]) if len(i) else np.nan for i in btree.query_ball_point(XY, 500)]
    buf = shapely.buffer(P, 500)
    for name, vals in LU.items():
        sub = lg[lg.lu.isin(vals)].reset_index(drop=True)
        i, j = sub.sindex.query(buf, predicate="intersects")
        F[f"ti_le_dat_{name}_500m"] = np.clip(np.bincount(i, shapely.area(shapely.intersection(sub.geometry.values[j], buf[i])), len(P)) / (np.pi * 500 ** 2), 0, 1)
    return F

# kiểm chép mã: 20 đơn vị nhà đất (seed 42), gộp trung bình các điểm 250 m, so bộ nhớ đệm
cache = pd.read_parquet("cache/w2/osm_unit_cache_p1.parquet")
pts = gpd.read_file("data/interim/unit_points_p1.gpkg").to_crs(UTM)
chk_u = pd.Index(sorted(cache.index))[np.random.default_rng(SEED).permutation(len(cache))[:20]]
pp = pts[pts.unit_id.isin(chk_u)].reset_index(drop=True)
Fc = osm_diem(np.c_[pp.geometry.x, pp.geometry.y]); Fc["unit_id"] = pp.unit_id.values
diem_cols = [c for c in Fc.columns if c != "unit_id"]
mc = Fc.groupby("unit_id")[diem_cols].mean()
dd = np.nanmax(np.abs(mc.values - cache.loc[mc.index, diem_cols].values.astype(float)))
say(f"Kiểm chép mã OSM: {len(diem_cols)} cột mức điểm, {len(mc)} đơn vị, {len(pp)} điểm; sai lệch tuyệt đối lớn nhất so với bộ nhớ đệm {dd:.2e}")
assert dd < 1e-6, "mã chép lệch bộ nhớ đệm"

# điểm dự án bậc 1, 2
m12 = bac <= 2
DP = pd.DataFrame({"du_an": S.du_an.values[m12], "x": T.xb.values[m12], "y": T.yb.values[m12]}).drop_duplicates("du_an").reset_index(drop=True)
XYb = DP[["x", "y"]].values
Fb = osm_diem(XYb)
for c in ["kc_bien_m", "kc_song_m", "kc_trung_tam_m", "kc_bai_tam_m", "kc_truong_m", "kc_cho_m"]: Fb[c + "_min"] = Fb[c]
for c in ["ti_le_phu_cong_trinh_250m", "n_poi_500m"]: Fb[c + "_dolech"] = 0.0
RANK = {"motorway": 6, "trunk": 6, "motorway_link": 6, "trunk_link": 6, "primary": 5, "primary_link": 5, "secondary": 4, "secondary_link": 4,
        "tertiary": 3, "tertiary_link": 3, "residential": 2, "unclassified": 2, "living_street": 1, "service": 1, "track": 1, "path": 1,
        "footway": 1, "pedestrian": 1, "steps": 1, "cycleway": 1, "road": 2}
near = seg.sindex.nearest(shapely.points(XYb), return_all=False)[1]
Fb["cap_duong"] = seg.highway.iloc[near].map(RANK).fillna(1).values
Fb["ten_duong_gan"] = seg.name.iloc[near].values
wards = gpd.read_file("data/interim/wards_danang_47.gpkg").to_crs(UTM).reset_index(drop=True)
wi = wards.sindex.nearest(shapely.points(XYb), return_all=False)[1]
DP["phuong_b"] = wards.ten_moi_2025.iloc[wi].map(NFC).values
Fb["dt_phuong_km2"] = wards.geometry.area.iloc[wi].values / 1e6
Fb["mat_do_dan_so"] = wards.population.iloc[wi].values / Fb.dt_phuong_km2.values
Fb["dac_trung_muc_phuong"] = 0

# =================== nguồn (b): ảnh tại điểm (chép p1_sat_features.py) ===================
TIF, DEM = "data/external/sentinel2/s2_median_2025.tif", "data/external/dem/dem_danang.tif"
WIN = 224
with rasterio.open(TIF) as src:
    tf = src.transform; SS = src.read().astype(np.float32)
with rasterio.open(DEM) as src:
    dem = src.read(1)
blue, green, red, nir, swir = SS[:5]
valid = (red > 0).astype(np.float32)
def nd(a, b): return np.where((a + b) > 0, (a - b) / (a + b + 1e-6), 0).astype(np.float32)
def box_mean(a, r_m, res=10):
    s = int(2 * r_m / res) + 1
    w = uniform_filter(valid, s, mode="constant")
    return uniform_filter(a * valid, s, mode="constant") / np.maximum(w, 1e-6)
ndvi, ndbi, mndwi = nd(nir, red), nd(swir, nir), nd(green, swir)
bright = (red + green + blue) / 3 / 10000
built = ((ndbi > -0.05) & (ndvi < 0.3) & (mndwi < 0.2)).astype(np.float32)
wat = (mndwi > 0.2).astype(np.float32)
rb, cb = map(np.array, rasterio.transform.rowcol(tf, XYb[:, 0], XYb[:, 1]))
rp, cp_ = map(np.array, rasterio.transform.rowcol(tf, pts.geometry.x.values, pts.geometry.y.values))
Ib = pd.DataFrame(index=range(len(XYb)))
for name, a in [("ndvi", ndvi), ("ndbi", ndbi), ("mndwi", mndwi), ("do_sang", bright), ("ti_le_xay_dung", built), ("ti_le_nuoc", wat)]:
    for r in (150, 500, 1500):
        Ib[f"s2_{name}_{r}m"] = box_mean(a, r)[rb, cb]
Ib["s2_ndvi_dolech_500m"] = np.sqrt(np.maximum(box_mean(ndvi ** 2, 500) - box_mean(ndvi, 500) ** 2, 0))[rb, cb]
d0 = np.nan_to_num(dem, nan=0.0)
Ib["do_cao_m"] = d0[rb, cb]; Ib["do_cao_tb_500m"] = box_mean(d0, 500)[rb, cb]
Ib["do_cao_so_voi_1500m"] = Ib.do_cao_tb_500m - box_mean(d0, 1500)[rb, cb]
Ib["do_doc_tb_500m"] = box_mean(np.hypot(sobel(d0, 0), sobel(d0, 1)) / (8 * 10), 500)[rb, cb]
# kiểm chỉ số: cùng mã tại điểm nhà đất phải khớp point_indices_p1
PI = pd.read_parquet("data/interim/sat/point_indices_p1.parquet")
k8 = np.random.default_rng(SEED).choice(len(pts), 50, replace=False)
v = box_mean(ndvi, 500)[rp[k8], cp_[k8]]
say(f"Kiểm chỉ số ảnh (s2_ndvi_500m, 50 điểm nhà đất): sai lệch lớn nhất {np.abs(v - PI.s2_ndvi_500m.values[k8]).max():.2e}")
assert np.allclose(v, PI.s2_ndvi_500m.values[k8], atol=1e-6)

import torch, torch.nn.functional as TF
from torchvision.models import resnet50
torch.manual_seed(SEED)
RGB = np.stack([red, green, blue]).astype(np.float32); del SS
def build():
    sd = torch.load("data/external/weights/resnet50_sentinel2_rgb_moco.pth", map_location="cpu", weights_only=True)
    m = resnet50(weights=None); mk = m.load_state_dict(sd, strict=False)
    assert all(k.startswith("fc.") for k in mk.missing_keys), mk
    m.fc = torch.nn.Identity(); return m.eval()
def embed(rows_, cols_):
    torch.set_num_threads(8); h = WIN // 2
    pad = np.pad(RGB, ((0, 0), (h, h), (h, h))); model, out = build(), []
    with torch.inference_mode():
        for s in range(0, len(rows_), 32):
            r, c = rows_[s:s + 32] + h, cols_[s:s + 32] + h
            x = torch.from_numpy(np.stack([pad[:, a - h:a + h, b - h:b + h] for a, b in zip(r, c)]))
            x = TF.interpolate((x / 10000).clamp(0, 1), 224, mode="bilinear", align_corners=False)
            out.append(model(x).numpy())
    return np.concatenate(out)
z = np.load("cache/w2/emb_ssl4eo_224_p1.npz", allow_pickle=False); ec = dict(zip(z["keys"], z["emb"]))
KEY_BASE = hashlib.md5(Path(TIF).read_bytes()).hexdigest() + f"|ssl4eo|{WIN}|"
keys = [hashlib.md5((KEY_BASE + f"{p.x:.6f},{p.y:.6f}").encode()).hexdigest() for p in pts.geometry]
E = np.stack([ec[k] for k in keys])
chk8 = np.random.default_rng(SEED).choice(len(pts), 8, replace=False)
t0 = time.time()
Eall = embed(np.r_[rp[chk8], rb], np.r_[cp_[chk8], cb])
say(f"Encoder: {len(chk8)} điểm kiểm + {len(XYb)} điểm dự án, {time.time() - t0:.0f} giây; sai lệch lớn nhất ở điểm kiểm {np.abs(Eall[:8] - E[chk8]).max():.2e}")
assert np.allclose(Eall[:8], E[chk8], rtol=1e-4, atol=1e-5)
pca = PCA(32, random_state=SEED, whiten=True).fit(E)
Z = pd.DataFrame(pca.transform(E), columns=[f"pc{i:02d}_tb" for i in range(32)]); Z["unit_id"] = pts.unit_id.values
zu = Z.groupby("unit_id").mean()
dz = np.abs(zu.loc[SU.index, [f"pc{i:02d}_tb" for i in range(32)]].values - SU[[f"pc{i:02d}_tb" for i in range(32)]].values).max()
say(f"Kiểm PCA khớp lại: trung bình PCA theo đơn vị so với listing_sat_p1, sai lệch lớn nhất {dz:.2e}")
assert dz < 1e-4
Zb = pd.DataFrame(pca.transform(Eall[8:]), columns=[f"pc{i:02d}_tb" for i in range(32)])
FB = pd.concat([Fb, Ib, Zb], axis=1)
FB.insert(0, "du_an", DP.du_an.values); FB.insert(1, "x", DP.x.values); FB.insert(2, "y_utm", DP.y.values); FB.insert(3, "phuong_b", DP.phuong_b.values)
FB.to_parquet("data/interim/cc_vi_tri_diem_du_an.parquet")

# =================== bảng (b) cho từng tin ===================
Bt = A.copy()
fb = FB.set_index("du_an")
loc_cols = [c for c in OSM_P1 + SAT_P1 if c not in ("chieu_dai_don_vi_m", "so_diem")]
idx = np.flatnonzero(m12); da = S.du_an.values[idx]
Bt.loc[idx, "x"] = T.xb.values[idx]; Bt.loc[idx, "y_utm"] = T.yb.values[idx]
Bt.loc[idx, loc_cols] = fb.loc[da, loc_cols].values
assert np.allclose(Bt.x.values[idx], fb.loc[da, "x"].values) and np.allclose(Bt.y_utm.values[idx], fb.loc[da, "y_utm"].values)
assert (Bt.loc[~m12, OSM_P1 + SAT_P1].fillna(-9e9).values == A.loc[~m12, OSM_P1 + SAT_P1].fillna(-9e9).values).all()
A.to_parquet("data/interim/cc_vi_tri_a.parquet"); Bt.to_parquet("data/interim/cc_vi_tri_b.parquet")
say(f"Đã lưu cc_vi_tri_a / cc_vi_tri_b: {len(A):,} tin × ({len(OSM_P1)} OSM + {len(SAT_P1)} ảnh + 2 tọa độ); tin dùng điểm dự án {int(m12.sum()):,}; {len(FB)} điểm dự án")
say(f"Tin nguồn (a) mức phường: {int((~co_u).sum()):,}; thiếu lớn nhất (a) {A[OSM_P1 + SAT_P1].isna().mean().max():.2%}, (b) {Bt[OSM_P1 + SAT_P1].isna().mean().max():.2%}")

# =================== cờ lệch vị trí (điểm 278), chỉ phần CV ===================
cv = (S.tap == "cv").values
dist = np.hypot(T.xb.values - T.xa.values, T.yb.values - T.ya.values)
wg = wards.assign(k=wards.ten_moi_2025.map(NFC)).set_index("k").geometry
lech = np.full(len(S), np.nan)
for i in np.flatnonzero(cv & m12):
    if co_u[i]: lech[i] = float(dist[i] > 2000)
    else: lech[i] = float(wg[S.phuong.values[i]].distance(shapely.Point(T.xb.values[i], T.yb.values[i])) > 500)
L = pd.DataFrame({"id": S.id.values, "du_an": S.du_an.values, "bac": bac, "tap": S.tap.values, "a_cap_duong": co_u.astype(int), "kc_ab_m": dist, "lech_vi_tri": lech})
L.to_parquet("data/interim/cc_lech_vi_tri.parquet")
g = L[cv & m12].groupby("du_an").agg(bac=("bac", "first"), n_cv=("lech_vi_tri", "size"), n_lech=("lech_vi_tri", "sum"))
g["ti_le"] = g.n_lech / g.n_cv; g["co_ghi_nham"] = (g.ti_le >= 0.10).astype(int)
g.sort_values("ti_le", ascending=False).to_csv("results/w4/cc_du_an_ghi_nham.csv", encoding="utf-8-sig")
say(f"\nĐiểm 278: tin phần CV bậc 1, 2 lệch vị trí {int(np.nansum(lech)):,}/{int((cv & m12).sum()):,}; dự án có tin ghi nhầm (≥ 10%): {int(g.co_ghi_nham.sum())}/{len(g)}, "
    f"chứa {int(g.n_cv[g.co_ghi_nham == 1].sum()):,} tin phần CV")
say(g[g.co_ghi_nham == 1].sort_values("ti_le", ascending=False).round(3).to_string())
say(f"Masteri Rivera bị gắn cờ: {bool(g.co_ghi_nham.get('masteri rivera', 0))}")
say("\nĐiểm dự án (b): đường gần nhất, phường chứa điểm")
say(FB[["du_an", "ten_duong_gan", "phuong_b", "cap_duong", "kc_bien_m", "kc_trung_tam_m"]].round(0).to_string(index=False))
LOG.close()

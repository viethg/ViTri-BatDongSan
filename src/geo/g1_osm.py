# geo_g G1: cột OSM cấp đơn vị cho TP. HCM / Hà Nội — CÙNG ĐỊNH NGHĨA src/w2/p1_osm_features.py (chép logic, không sửa file cũ).
# Khác Đà Nẵng (ghi lại): mốc trung tâm = tâm thành phố của src/w5/c1a_vi_tri.py (thay Cầu Rồng); sân bay theo mã IATA (SGN / HAN);
#   cột không tính được (không có đối tượng trong khung, vd. bờ biển ở Hà Nội) bị bỏ; khoảng cách tới đường/mặt nước tính bằng cây STRtree
#   (cùng giá trị với distance tới hình hợp); công trình: way kín building, hợp lệ, > 5 m².
#   Phường không có đơn vị khớp nhưng có tâm: tính đặc trưng tại tâm phường (đơn vị giả "phuong:<phường>").
# Ra: data/interim/geo_g/{tp}_osm_don_vi.parquet, {tp}_osm_phuong.parquet, {tp}_tin_osm.parquet (mỗi tin phần CV một dòng: id + cột OSM)
# Chạy: python src/geo/g1_osm.py hcm|hn [--thu]
import sys, os, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
from street_norm import norm_key
from g_lib import TP, CRS_M, ROOT_IN, NFC, ghi_pq, Log, cho_ram

tp = sys.argv[1]; assert tp in TP
HAU = "_thu" if "--thu" in sys.argv else ""
log = Log("results/geo/g_log.txt")
t0 = time.time()
log(f"\n===== g1_osm {tp}{HAU} {time.strftime('%Y-%m-%d %H:%M:%S')} (RAM trống {cho_ram(log):.1f} GB) =====")
rd = lambda l: pd.read_parquet(f"{ROOT_IN}{tp}_{l}.parquet")
def gdf(df):
    return gpd.GeoDataFrame(df.drop(columns="wkb"), geometry=shapely.from_wkb(df.wkb.values), crs=4326).to_crs(CRS_M)

units = rd("don_vi" + HAU); pts = rd("diem" + HAU); P = rd("phuong" + HAU); X = rd("tin_xy" + HAU)
co_dv = set(pts.unit_id)
P["co_dv"] = P.phuong.isin(units[units.unit_id.isin(co_dv)].phuong)
gia = P[(~P.co_dv) & P.cx.notna()]                        # phường có tâm nhưng không đơn vị nào khớp → điểm giả tại tâm
pts_all = pd.concat([pts[["unit_id", "x", "y"]], pd.DataFrame({"unit_id": "phuong:" + gia.phuong, "x": gia.cx.values, "y": gia.cy.values})], ignore_index=True)
XY = pts_all[["x", "y"]].values
P_ = shapely.points(XY)
log(f"Điểm: {len(pts):,} của {len(co_dv):,} đơn vị + {len(gia)} tâm phường không có đơn vị khớp")
F = pd.DataFrame({"unit_id": pts_all.unit_id})
BO = []
LO = 2000

# ---------- POI ----------
poi = rd("poi")
pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(CRS_M)
poi["x"], poi["y"] = pxy.x.values, pxy.y.values
am, sh, to, le = poi.amenity, poi.shop, poi.tourism, poi.leisure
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
log("Số POI theo nhóm: " + str({k: int(v.sum()) for k, v in GROUPS.items()}) + f" | tổng {len(poi):,}")
for name, mask in GROUPS.items():
    tree = cKDTree(poi.loc[mask, ["x", "y"]].values)
    for r in (500, 1000):
        F[f"n_{name}_{r}m"] = tree.query_ball_point(XY, r, return_length=True)
F["n_poi_500m"] = cKDTree(poi[["x", "y"]].values).query_ball_point(XY, 500, return_length=True)
for name, mask in [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", GROUPS["cho_sieu_thi"])]:
    F[f"kc_{name}_m"] = cKDTree(poi.loc[mask, ["x", "y"]].values).query(XY)[0]

# ---------- khoảng cách tới biển, sông, mặt nước, bãi tắm, sân bay, trung tâm ----------
nu = gdf(rd("nuoc"))
for c, lo_ in [("kc_bien_m", "coastline"), ("kc_song_m", None), ("kc_mat_nuoc_m", "water")]:
    g = nu[nu.loai.isin(["river", "canal"])] if lo_ is None else nu[nu.loai == lo_]
    g = g[g.geometry.length > 0]
    if len(g) == 0:
        BO.append(c); log(f"  {c}: không có đối tượng trong khung → bỏ cột"); continue
    tree = shapely.STRtree(g.geometry.values)
    F[c] = tree.query_nearest(P_, return_distance=True, all_matches=False)[1]
    log(f"  {c}: {len(g):,} đường")
beach = poi[poi.natural.eq("beach")]
if len(beach):
    F["kc_bai_tam_m"] = cKDTree(beach[["x", "y"]].values).query(XY)[0]; log(f"  bãi tắm: {len(beach)}")
else:
    BO.append("kc_bai_tam_m"); log("  kc_bai_tam_m: không có bãi tắm trong khung → bỏ cột")
air = poi[poi.aeroway.eq("aerodrome")]
if air.iata.eq(TP[tp]["iata"]).any():
    air = air[air.iata.eq(TP[tp]["iata"])]; axy = air[["x", "y"]].values
    log(f"  sân bay: {air.name.tolist()} ({air.iata.tolist()})")
else:
    la, lo = TP[tp]["san_bay"]; a_ = gpd.GeoSeries(gpd.points_from_xy([lo], [la]), crs=4326).to_crs(CRS_M).iloc[0]; axy = np.array([[a_.x, a_.y]])
    log(f"  sân bay: không có node/way IATA {TP[tp]['iata']} → điểm mốc cố định {TP[tp]['san_bay']}")
F["kc_san_bay_m"] = cKDTree(axy).query(XY)[0]
lat, lon = TP[tp]["tam"]
c = gpd.GeoSeries(gpd.points_from_xy([lon], [lat]), crs=4326).to_crs(CRS_M).iloc[0]
F["kc_trung_tam_m"] = shapely.distance(P_, c)

# ---------- mật độ đường quanh điểm (đường có tên, như Đà Nẵng) ----------
rr = gdf(rd("duong")); rr = rr[rr.name.notna()].reset_index(drop=True)
rr["name"] = rr.name.map(NFC)
seg = rr.geometry.values; tree = shapely.STRtree(seg)
for r in (250, 500):
    out = np.zeros(len(XY))
    for a in range(0, len(XY), LO):
        buf = shapely.buffer(P_[a:a + LO], r)
        i, j = tree.query(buf, predicate="intersects")
        out[a:a + LO] = np.bincount(i, shapely.length(shapely.intersection(seg[j], buf[i])), len(buf))
    F[f"dai_duong_{r}m_km"] = out / 1000
log(f"  mật độ đường xong ({time.time() - t0:.0f} s)")

# ---------- công trình ----------
cho_ram(log)
bd = rd("cong_trinh"); bg = shapely.from_wkb(bd.wkb.values); del bd
bg = gpd.GeoSeries(bg, crs=4326).to_crs(CRS_M).values
n0 = len(bg)
ok = shapely.is_valid(bg); bg = bg[ok]; ar = shapely.area(bg); bg, barea = bg[ar > 5], ar[ar > 5]
cen = shapely.centroid(bg); bxy = np.c_[shapely.get_x(cen), shapely.get_y(cen)]; del bg, cen
btree = cKDTree(bxy)
log(f"Công trình dùng được: {len(barea):,}/{n0:,}; diện tích nền trung vị {np.median(barea):.0f} m²")
for r in (250, 500):
    n_, s_ = np.zeros(len(XY)), np.zeros(len(XY))
    md = np.full(len(XY), np.nan)
    for a in range(0, len(XY), LO):
        idx = btree.query_ball_point(XY[a:a + LO], r)
        n_[a:a + LO] = [len(i) for i in idx]; s_[a:a + LO] = [barea[i].sum() for i in idx]
        if r == 500:
            md[a:a + LO] = [np.median(barea[i]) if len(i) else np.nan for i in idx]
    F[f"n_cong_trinh_{r}m"] = n_; F[f"ti_le_phu_cong_trinh_{r}m"] = s_ / (np.pi * r * r)
    if r == 500: F["dt_cong_trinh_tv_500m"] = md
del btree, bxy, barea

# ---------- sử dụng đất trong bán kính 500 m ----------
lu = gdf(rd("dat")); lu = lu[lu.is_valid].reset_index(drop=True)
log("Sử dụng đất (top 8): " + str(lu.lu.value_counts().head(8).to_dict()))
LU = {"dan_cu": ["residential"], "thuong_mai": ["commercial", "retail"], "cong_nghiep": ["industrial"],
      "xanh": ["forest", "farmland", "grass", "meadow", "orchard", "farmyard", "recreation_ground", "village_green"]}
for name, vals in LU.items():
    sub = lu[lu.lu.isin(vals)].geometry.values
    out = np.zeros(len(XY))
    if len(sub):
        tr = shapely.STRtree(sub)
        for a in range(0, len(XY), LO):
            buf = shapely.buffer(P_[a:a + LO], 500)
            i, j = tr.query(buf, predicate="intersects")
            out[a:a + LO] = np.bincount(i, shapely.area(shapely.intersection(sub[j], buf[i])), len(buf))
    F[f"ti_le_dat_{name}_500m"] = np.clip(out / (np.pi * 500 ** 2), 0, 1)
log(f"  sử dụng đất xong ({time.time() - t0:.0f} s)")

# ---------- gộp điểm → đơn vị ----------
feat = [c for c in F.columns if c != "unit_id"]
g = F.groupby("unit_id")
U = g[feat].mean()
for c in ["kc_bien_m", "kc_song_m", "kc_trung_tam_m", "kc_bai_tam_m", "kc_truong_m", "kc_cho_m"]:
    if c in F: U[c + "_min"] = g[c].min()
    else: BO.append(c + "_min")
for c in ["ti_le_phu_cong_trinh_250m", "n_poi_500m"]:
    U[c + "_dolech"] = g[c].std().fillna(0)
RANK = {"motorway": 6, "trunk": 6, "motorway_link": 6, "trunk_link": 6, "primary": 5, "primary_link": 5, "secondary": 4, "secondary_link": 4,
        "tertiary": 3, "tertiary_link": 3, "residential": 2, "unclassified": 2, "living_street": 1, "service": 1, "track": 1, "path": 1,
        "footway": 1, "pedestrian": 1, "steps": 1, "cycleway": 1, "road": 2}
rr["key"] = rr.name.map(norm_key); rr["cap"] = rr.highway.map(RANK).fillna(1)
KI = {k: np.asarray(v) for k, v in rr.groupby("key").indices.items()}
PG = {r.phuong: shapely.from_wkb(r.wkb) for r in P.itertuples() if r.wkb is not None}
ug = units[units.unit_id.isin(co_dv)].set_index("unit_id")
cap = {}
for uid, r in ug.iterrows():
    geom = shapely.from_wkb(r.wkb)
    cand = KI.get(r.key) if r.nguon == "exact" else None
    if cand is None or len(cand) == 0:
        cand = tree.query(geom, predicate="intersects")
    buf_ward = PG[r.phuong].buffer(300 if r.co_giap_ranh == 1 else 30)
    L = shapely.length(shapely.intersection(seg[cand], buf_ward))
    if L.sum() > 0:
        cap[uid] = pd.Series(L).groupby(rr.cap.values[cand]).sum().idxmax()
U["cap_duong"] = pd.Series(cap)
U["chieu_dai_don_vi_m"] = ug.chieu_dai_m
U["so_diem"] = ug.so_diem
log("Đơn vị theo cấp đường: " + str(U.cap_duong.value_counts(dropna=False).sort_index().to_dict()))

# ---------- phường ----------
Pi = P.set_index("phuong")
wfeat = pd.DataFrame({"dt_phuong_km2": Pi.dt_phuong_km2, "mat_do_dan_so": Pi.dan_so / Pi.dt_phuong_km2})
thuc = U.loc[U.index.isin(co_dv)].join(ug[["phuong", "n_tin"]])
cols = [c for c in U.columns]
wmean = thuc.groupby("phuong").apply(lambda x: pd.Series(np.average(x[cols].fillna(x[cols].mean()), axis=0, weights=x.n_tin), index=cols),
                                    include_groups=False)
tam = U.loc[U.index.str.startswith("phuong:")].copy(); tam.index = tam.index.str[len("phuong:"):]
W = pd.concat([wmean, tam[cols]]).join(wfeat, how="left")
Uo = U.loc[U.index.isin(co_dv)].join(ug.phuong).merge(wfeat, left_on="phuong", right_index=True, how="left").drop(columns="phuong")
ghi_pq(Uo.reset_index().rename(columns={"index": "unit_id"}), f"{ROOT_IN}{tp}_osm_don_vi{HAU}.parquet")
ghi_pq(W.reset_index().rename(columns={"index": "phuong"}), f"{ROOT_IN}{tp}_osm_phuong{HAU}.parquet")

# ---------- mỗi tin ----------
ph_tin = X.unit_id.map(units.set_index("unit_id").phuong)
has = X.unit_id.isin(Uo.index).values
A = Uo.reindex(X.unit_id.where(has)).reset_index(drop=True)
B = W.reindex(ph_tin.values).reset_index(drop=True)[Uo.columns]
out = A.where(np.repeat(has[:, None], A.shape[1], axis=1), B)
out.insert(0, "id", X.id.values)
out["dac_trung_muc_phuong"] = (~has).astype(int)
out.loc[X.muc_toa_do.eq("khong").values, [c for c in out.columns if c not in ("id",)]] = np.nan
ghi_pq(out, f"{ROOT_IN}{tp}_tin_osm{HAU}.parquet")
log(f"Đã lưu: {len(Uo):,} đơn vị × {Uo.shape[1]} cột; {len(W)} phường; {len(out):,} tin; dùng đặc trưng mức phường {int(out.dac_trung_muc_phuong.eq(1).sum()):,}; "
    f"không có {int(X.muc_toa_do.eq('khong').sum()):,}")
log(f"Cột bỏ so với Đà Nẵng: {BO if BO else 'không'}")
log("Tỉ lệ thiếu lớn nhất: " + str(out.drop(columns="id").isna().mean().sort_values(ascending=False).head(5).round(4).to_dict()))
log(f"g1_osm {tp} xong ({time.time() - t0:.0f} s)")

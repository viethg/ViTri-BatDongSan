# geo_ov3: tiện ích đầy đủ hơn ở cấp từng BĐS (bộ thứ hai, tọa độ từng tin). Giao việc docs/giao_viec/20261209_geo_ov3.md; decision_log điểm 504.
# Khung như geo_sim Việc 1 (src/geo/sim1_simex.py, chép logic, không sửa): (B, E+), LightGBM PARAMS_V4 n_jobs 3, GroupKFold 5 theo đơn vị,
# mức giá phường trong fold lồng; phần phát triển 38.480 tin (r_lib.nap_dev loại tập kiểm tra cuối geo_q). Chỉ E+.
# 22 cột tiện ích tính tại tọa độ từng tin (như q_osm_diem.osm_tai); các cột OSM khác, vi mô hẻm giữ nguyên.
# Bản: goc (OSM), bo_poi (bỏ 22 cột), gop05 / gop08 (OSM ∪ Overture độ tin ≥ 0,5 / ≥ 0,8; điểm Overture thuộc bảng results/geo/ov_bang_loai.csv,
# không có điểm OSM cùng nhóm trong 50 m → thêm, mang thẻ OSM của bảng). Mỗi bản: cột lưu data/interim/geo_ov/q_<bản>.parquet; OOF results/geo/ov3_oof/.
# Chạy: python src/geo/ov3_mo_hinh.py   (log results/geo/ov3_chay_log.txt)
import sys, os, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import r_lib
import numpy as np, pandas as pd, psutil
from scipy.spatial import cKDTree
import q_mo_hinh as M
from q_osm import poi as nap_poi, tf
from ov_lib import NHOM7, nhom7_cua, OV_FILE, TRUNG_GIAN, cho_ram, ram_trong

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
RES = "results/geo/"; OO = RES + "ov3_oof/"; os.makedirs(OO, exist_ok=True); os.makedirs(TRUNG_GIAN, exist_ok=True)
log = r_lib.Log(RES + "ov3_chay_log.txt")
t0 = time.time()
log(f"\n===== ov3 {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) | RAM trống {ram_trong():.1f} GB =====")
cho_ram(log)

b = r_lib.nap_dev()
X0, y = M.khung(b)
OE = M.nap_dt(b, "q1_osm_E.parquet"); V = M.nap_dt(b, "q1_vimo_E.parquet")
OSMC = [c for c in OE.columns if c != "listing_id"]
log(f"Tin phát triển: {len(b):,}; TP. HCM cũ {int(b.hcm_cu.sum()):,}, ngoài {int((~b.hcm_cu).sum()):,}")


def nhom_cot(poi):
    col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
    am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
    G = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
         "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
         "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
         "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
         "tai_chinh": am.isin(["bank", "atm"]), "du_lich": to.notna(), "giai_tri": le.notna(),
         "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()}
    KC = [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", G["cho_sieu_thi"])]
    return G, KC


def cot_poi(poi, XY):
    """22 cột tiện ích tại các điểm XY (như sim1_simex.cot_poi / q_osm_diem.osm_tai)."""
    G, KC = nhom_cot(poi); PXY = poi[["x", "y"]].values
    u, inv = np.unique(XY, axis=0, return_inverse=True)
    F = {}
    for g, m in G.items():
        tr = cKDTree(PXY[m.values])
        for r in (500, 1000):
            F[f"n_{g}_{r}m"] = tr.query_ball_point(u, r, return_length=True)
    F["n_poi_500m"] = cKDTree(PXY).query_ball_point(u, 500, return_length=True)
    for n, m in KC:
        F[f"kc_{n}_m"] = cKDTree(PXY[m.values]).query(u)[0]
    return pd.DataFrame(F).iloc[inv.ravel()].reset_index(drop=True), {k: int(v.sum()) for k, v in G.items()}


poi = nap_poi()
G0, KC0 = nhom_cot(poi)
COT_POI = [f"n_{g}_{r}m" for g in G0 for r in (500, 1000)] + ["n_poi_500m"] + [f"kc_{n}_m" for n, _ in KC0]
XY_E = OE[["x", "y_utm"]].values


def overture_vung(poi):
    """Điểm Overture thuộc 7 nhóm trong khung tin phát triển nới 0,2° (≈ 22 km), giao khung điểm OSM."""
    import duckdb
    lon, lat = tf().transform(XY_E[:, 0], XY_E[:, 1], direction="INVERSE")
    x0, x1 = max(np.nanmin(lon) - 0.2, poi.lon.min()), min(np.nanmax(lon) + 0.2, poi.lon.max())
    y0, y1 = max(np.nanmin(lat) - 0.2, poi.lat.min()), min(np.nanmax(lat) + 0.2, poi.lat.max())
    c = duckdb.connect(); c.sql("SET memory_limit='1.5GB'; SET threads=2;")
    o = c.sql(f"SELECT id, lon, lat, confidence, nguon, loai_chinh FROM read_parquet('{OV_FILE.as_posix()}') "
              f"WHERE lon BETWEEN {x0} AND {x1} AND lat BETWEEN {y0} AND {y1}").df()
    n_all = len(o)
    BL = pd.read_csv(RES + "ov_bang_loai.csv")
    o = o.merge(BL[["loai_overture", "nhom", "the_osm"]], left_on="loai_chinh", right_on="loai_overture", how="inner")
    o["tu_osm"] = [("OpenStreetMap" in list(n)) for n in o.nguon]
    o["x"], o["y"] = tf().transform(o.lon.values, o.lat.values)
    log(f"Overture khung lon {x0:.3f}–{x1:.3f}, lat {y0:.3f}–{y1:.3f}: {n_all:,} điểm; thuộc 7 nhóm {len(o):,}; nguồn OSM {int(o.tu_osm.sum())}")
    return o


def bo_gop(poi, o, nguong):
    """Như src/geo/ov_gop.bo_gop (D2 geo_ov), áp cho POI geo_q (UTM 48N)."""
    o = o[(o.confidence >= nguong) & (~o.tu_osm)].reset_index(drop=True)
    p = poi.copy(); p["nhom7"] = nhom7_cua(p).values
    giu = np.ones(len(o), bool)
    for g in NHOM7:
        m = (o.nhom == g).values; po = p[p.nhom7 == g]
        if m.any() and len(po):
            giu[np.flatnonzero(m)] = cKDTree(po[["x", "y"]].values).query(o.loc[m, ["x", "y"]].values)[0] > 50
    log(f"  ≥ {nguong}: Overture {len(o):,}; có OSM cùng nhóm trong 50 m {int((~giu).sum()):,}; thêm {int(giu.sum()):,}; OSM 7 nhóm {int(p.nhom7.notna().sum()):,} | "
        f"thêm theo nhóm {o[giu].nhom.value_counts().to_dict()}")
    t = o[giu]; kv = t.the_osm.str.split("=", n=1, expand=True)
    add = pd.DataFrame({"lat": t.lat.values, "lon": t.lon.values, "x": t.x.values, "y": t.y.values})
    for k in ["amenity", "shop", "leisure"]:
        add[k] = np.where(kv[0].values == k, kv[1].values, None)
    return pd.concat([p.drop(columns="nhom7"), add], ignore_index=True)


# ---------------- bản đặc trưng ----------------
F = {}
f_goc = TRUNG_GIAN / "q_goc.parquet"
if f_goc.exists():
    F["goc"] = pd.read_parquet(f_goc)
else:
    F["goc"], dem = cot_poi(poi, XY_E)
    F["goc"].to_parquet(f_goc)
lech = max(float(np.nanmax(np.abs(F["goc"][c].values.astype(float) - OE[c].values.astype(float)))) for c in COT_POI)
log(f"Kiểm tái tạo 22 cột tiện ích so với q1_osm_E: lệch lớn nhất {lech:.3g}")
assert lech < 1e-6, "không tái tạo được cột tiện ích của geo_q; dừng"
o = None
for bt, ng in [("gop05", 0.5), ("gop08", 0.8)]:
    f = TRUNG_GIAN / f"q_{bt}.parquet"
    if f.exists():
        F[bt] = pd.read_parquet(f); continue
    if o is None:
        o = overture_vung(poi)
    P = bo_gop(poi, o, ng)
    F[bt], dem = cot_poi(P, XY_E)
    F[bt].to_parquet(f)
    log(f"  {bt}: POI {len(P):,} (OSM {len(poi):,}); nhóm cột gốc {dem}; n_poi_500m trung vị {np.median(F[bt].n_poi_500m):.0f} (OSM {np.median(F['goc'].n_poi_500m):.0f})")


def thay(O, Fv):
    O = O.copy()
    for c in COT_POI:
        O[c] = Fv[c].values
    return O


def chay_E(ten, O, FOLDS, TE, sfx):
    f = f"{OO}{ten}_Ep{sfx}.npy"
    if os.path.exists(f):
        return np.load(f)
    cho_ram(log)
    X = X0.copy()
    cols = ["vung"] + M.gan(X, O, "E", [c for c in OSMC if c in O.columns]) + M.gan(X, V, "E", M.VIMO)
    p = M.oof(X, y, M.BASE["B"] + cols, FOLDS, TE)
    np.save(f + ".tmp.npy", p); os.replace(f + ".tmp.npy", f)
    return p


SEEDS = [int(s) for s in sys.argv[1].split(",")] if len(sys.argv) > 1 else [42, 43]     # vd. 44,45,46 (điểm 507: chỉ mô tả độ ổn định)
for seed_fold in SEEDS:
    sfx = "" if seed_fold == 42 else f"_f{seed_fold}"
    FOLDS, TE = M.chia(b, y, seed_fold)
    ts = time.time()
    p = chay_E("goc", OE, FOLDS, TE, sfx)
    md = M.chi_so(y, p)["MdAPE"]
    log(f"[fold {seed_fold}] goc (OSM): (B,E+) MdAPE {md:.3f}% ({time.time() - ts:.0f} s)")
    if seed_fold == 42:
        q1 = pd.read_parquet("data/interim/geo_q/q1_oof.parquet")
        assert (q1.listing_id.values == b.listing_id.values).all()
        lch = abs(md - 26.453)
        log(f"ĐIỂM DỪNG 1: (B,E+) {md:.3f}% so với 26,453% → lệch {lch:.3f} điểm %; lệch dự đoán lớn nhất so OOF geo_q {np.abs(p - q1['(B,E+)'].values).max():.2e}")
        if lch > 0.1:
            log("KHÔNG KHỚP (> 0,1 điểm %) → DỪNG"); sys.exit(2)
    for ten, O in [("bo_poi", OE.drop(columns=COT_POI)), ("gop05", thay(OE, F["gop05"])), ("gop08", thay(OE, F["gop08"]))]:
        ts = time.time()
        p = chay_E(ten, O, FOLDS, TE, sfx)
        log(f"[fold {seed_fold}] {ten}: (B,E+) MdAPE {M.chi_so(y, p)['MdAPE']:.3f}% ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")
log(f"ov3 xong ({time.time() - t0:.0f} s)")

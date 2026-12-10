# geo_sim Việc 1: SIMEX cho tiện ích OSM, bộ thứ hai (phần phát triển 38.480 tin; tập kiểm tra geo_q loại qua r_lib).
# Giao việc docs/giao_viec/20261209_geo_sim.md (mục "Bổ sung của điều phối"), khai báo decision_log điểm 496 (do điều phối ghi).
# Chỉ xóa điểm tiện ích (poi.parquet), giữ sân bay có IATA. 22 cột tính từ điểm tiện ích được tính lại; mọi cột khác giữ nguyên.
# Mô hình như geo_q: họ B + vùng, LightGBM PARAMS_V4, GroupKFold 5 theo đơn vị, mức giá phường trong fold lồng.
# Mỗi (kiểu, p, seed xóa) lưu OOF ra file riêng → chạy lại thì bỏ qua phần đã có.
# Chạy: python src/geo/sim1_simex.py → results/geo/sim1_oof/*.npy, sim1_log.txt; phân tích: src/geo/sim1_tong_hop.py
import sys, os, time, json
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import r_lib                                        # bộ lọc loại tập kiểm tra cuối mới khi đọc q_scope
import numpy as np, pandas as pd, psutil
from scipy.spatial import cKDTree
import q_mo_hinh as M
from q_osm import poi as nap_poi

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
RES = "results/geo/"; OO = RES + "sim1_oof/"; os.makedirs(OO, exist_ok=True)
log = r_lib.Log(RES + "sim1_log.txt")
t0 = time.time()
log(f"\n===== sim1 SIMEX tiện ích OSM {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")

P_LIST = [0.1, 0.2, 0.4]
SEED_XOA = [42, 43, 44]
KIEU = ["ngau_nhien", "lech"]

# ---------------- dữ liệu, mô hình nền ----------------
b = r_lib.nap_dev()
X0, y = M.khung(b)
OE = M.nap_dt(b, "q1_osm_E.parquet"); OU = M.nap_dt(b, "q1_osm_U.parquet"); V = M.nap_dt(b, "q1_vimo_E.parquet")
OSMC = [c for c in OE.columns if c != "listing_id"]

# ---------------- tiện ích ----------------
poi = nap_poi()
col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
GROUPS = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
          "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
          "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
          "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
          "tai_chinh": am.isin(["bank", "atm"]), "du_lich": to.notna(), "giai_tri": le.notna(),
          "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()}
KC = [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", GROUPS["cho_sieu_thi"])]
GIU = (col("aeroway").eq("aerodrome") & col("iata").notna()).values          # sân bay: không xóa
PXY = poi[["x", "y"]].values
COT_POI = [f"n_{g}_{r}m" for g in GROUPS for r in (500, 1000)] + ["n_poi_500m"] + [f"kc_{n}_m" for n, _ in KC]
COT_GIU = [c for c in OSMC if c not in COT_POI]
log(f"Điểm tiện ích: {len(poi):,}; giữ cố định (sân bay IATA): {int(GIU.sum())}")
log(f"Cột đổi theo p ({len(COT_POI)}): {', '.join(COT_POI)}")
log(f"Cột giữ nguyên ({len(COT_GIU)}): {', '.join(COT_GIU)}; vi mô hẻm: {', '.join(M.VIMO)}")


def cot_poi(XY, con):
    """22 cột tiện ích tại các điểm XY khi chỉ còn các điểm tiện ích có con == True (như q_osm_diem.osm_tai)."""
    u, inv = np.unique(XY, axis=0, return_inverse=True)
    F = {}
    for g, m in GROUPS.items():
        tr = cKDTree(PXY[m.values & con])
        for r in (500, 1000):
            F[f"n_{g}_{r}m"] = tr.query_ball_point(u, r, return_length=True)
    F["n_poi_500m"] = cKDTree(PXY[con]).query_ball_point(u, 500, return_length=True)
    for n, m in KC:
        F[f"kc_{n}_m"] = cKDTree(PXY[m.values & con]).query(u)[0]
    return pd.DataFrame(F).iloc[inv.ravel()].reset_index(drop=True)


XY_E = OE[["x", "y_utm"]].values; XY_U = OU[["x", "y_utm"]].values
# Kiểm p = 0: tính lại phải khớp q1_osm_E/U
for ten, XY, O in [("E", XY_E, OE), ("U", XY_U, OU)]:
    F0 = cot_poi(XY, np.ones(len(poi), bool))
    lech = max(float(np.nanmax(np.abs(F0[c].values.astype(float) - O[c].values.astype(float)))) for c in COT_POI)
    log(f"KIỂM p = 0 ({ten}): lệch lớn nhất 22 cột so với q1_osm_{ten}: {lech:.3g}")
    assert lech < 1e-6, "không tái tạo được cột tiện ích của geo_q; dừng"

# ---------------- trọng số xóa lệch ----------------
f_w = RES + "sim1_trong_so_lech.parquet"
if os.path.exists(f_w):
    W = pd.read_parquet(f_w).w.values
else:
    t1 = pd.read_parquet("data/interim/geo_t/t1_dt.parquet", columns=["listing_id", "TD__n_120"])
    t1 = t1.set_index("listing_id").reindex(b.listing_id.values)          # chỉ tin phát triển
    nb = t1.TD__n_120.values.astype(float)
    s = np.log((OE.n_poi_500m.values + 1) / (nb + 1))
    ok = ~np.isnan(s)
    log(f"Chỉ số vẽ thưa: {ok.sum():,}/{len(s):,} tin phát triển có số khối Open Buildings trong 120 m")
    tr = cKDTree(XY_E[ok]); sv = s[ok]
    nb_ds = tr.query_ball_point(PXY, 1000)
    sc = np.array([np.median(sv[i]) if len(i) else np.nan for i in nb_ds])
    co = ~np.isnan(sc)
    w = np.ones(len(poi))
    rk = pd.Series(sc[co]).rank(pct=True).values
    w[co] = 2 * (1 - rk)
    w[GIU] = 0
    W = w
    pd.DataFrame({"w": W, "co_tin_1km": co}).to_parquet(f_w)
    log(f"Trọng số lệch: {co.sum():,} điểm tiện ích có tin trong 1 km (w từ 0 đến 2 theo hạng, thưa → w lớn); {(~co).sum():,} điểm w = 1")


def con_lai(kieu, p, sd):
    rng = np.random.default_rng(sd)
    u = rng.random(len(poi))
    pr = np.full(len(poi), p) if kieu == "ngau_nhien" else np.clip(p * W, 0, 1)
    pr[GIU] = 0
    return u >= pr


def mo_hinh(ten, OEp, OUp, FOLDS, TE, sfx):
    """OOF (B,E+) và (B,U) với bộ cột OSM cho trước; lưu từng file."""
    out = {}
    for lv, O, extra in [("E+", OEp, True), ("U", OUp, False)]:
        if lv == "U" and OUp is None:
            continue
        f = f"{OO}{ten}_{lv.replace('+', 'p')}{sfx}.npy"
        if os.path.exists(f):
            out[lv] = np.load(f); continue
        X = X0.copy()
        cols = ["vung"] + M.gan(X, O, lv[0], [c for c in OSMC if c in O.columns])
        if extra:
            cols += M.gan(X, V, "E", M.VIMO)
        p = M.oof(X, y, M.BASE["B"] + cols, FOLDS, TE)
        np.save(f + ".tmp.npy", p); os.replace(f + ".tmp.npy", f)
        out[lv] = p
    return out


def thay(O, F):
    O = O.copy()
    for c in COT_POI:
        O[c] = F[c].values
    return O


for seed_fold in (42, 43):
    sfx = "" if seed_fold == 42 else "_f43"
    FOLDS, TE = M.chia(b, y, seed_fold)
    ts = time.time()
    g = mo_hinh("p0", OE, OU, FOLDS, TE, sfx)
    md = M.chi_so(y, g["E+"])["MdAPE"]
    log(f"[fold {seed_fold}] p = 0: (B,E+) MdAPE {md:.3f}%, (B,U) {M.chi_so(y, g['U'])['MdAPE']:.3f}% ({time.time() - ts:.0f} s)")
    if seed_fold == 42:
        q1 = pd.read_parquet("data/interim/geo_q/q1_oof.parquet")
        assert (q1.listing_id.values == b.listing_id.values).all()
        lch = abs(md - 26.45)
        log(f"ĐIỂM DỪNG 1: (B,E+) {md:.3f}% so với 26,45% của geo_q → lệch {lch:.3f} điểm %; "
            f"so OOF đã lưu: lệch dự đoán lớn nhất E+ {np.abs(g['E+'] - q1['(B,E+)'].values).max():.2e}, U {np.abs(g['U'] - q1['(B,U)'].values).max():.2e}")
        if lch > 0.1:
            log("KHÔNG KHỚP (> 0,1 điểm %) → DỪNG"); sys.exit(2)
    # mốc: bỏ hết 22 cột tiện ích
    g = mo_hinh("bo_poi", OE.drop(columns=COT_POI), OU.drop(columns=COT_POI), FOLDS, TE, sfx)
    log(f"[fold {seed_fold}] bỏ hết cột tiện ích: (B,E+) {M.chi_so(y, g['E+'])['MdAPE']:.3f}%, (B,U) {M.chi_so(y, g['U'])['MdAPE']:.3f}%")
    cau_hinh = [(k, p, sd) for p in P_LIST for k in KIEU for sd in SEED_XOA] if seed_fold == 42 else [(k, 0.4, 43) for k in KIEU]
    for k, p, sd in cau_hinh:
        ten = f"{k}_p{int(p * 100):02d}_s{sd}"
        if all(os.path.exists(f"{OO}{ten}_{lv}{sfx}.npy") for lv in ["Ep", "U"]):
            continue
        ts = time.time()
        con = con_lai(k, p, sd)
        Fe, Fu = cot_poi(XY_E, con), cot_poi(XY_U, con)
        g = mo_hinh(ten, thay(OE, Fe), thay(OU, Fu), FOLDS, TE, sfx)
        log(f"[fold {seed_fold}] {ten}: xóa {(~con).mean():.1%} điểm; n_poi_500m trung vị {np.median(Fe.n_poi_500m):.0f} "
            f"(gốc {np.median(OE.n_poi_500m):.0f}); (B,E+) {M.chi_so(y, g['E+'])['MdAPE']:.3f}%, (B,U) {M.chi_so(y, g['U'])['MdAPE']:.3f}% "
            f"({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")
log(f"sim1 chạy mô hình xong ({time.time() - t0:.0f} s)")

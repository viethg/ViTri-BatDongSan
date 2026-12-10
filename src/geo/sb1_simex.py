# geo_sim2 A: SIMEX cho tiện ích OSM ở Đà Nẵng, ba mốc của geo_n (decision_log điểm 499, điều phối ghi; giao việc 20261209_geo_sim2.md).
#   (i)  K3 − L0, S1 (fold_don_vi_s42)  — K3 = L0 + 53 cột OSM, PARAMS_V4 n_jobs 3 (như src/geo/e1_cham.py)
#   (ii) K3 − L0, S2 (fold_phuong)
#   (iii) L3 − L2, S2 — L3 = L0 + tọa độ + 53 cột OSM + mức giá khu vực trong fold, V6_PARAMS n_jobs 6 (như src/geo/a_lib.chay)
# Mô hình nền L0, L2 giữ nguyên OOF đã lưu; chỉ học lại K3/L3 với cột tiện ích đã nhiễu. Chỉ phần CV; tập kiểm tra cuối không dùng.
# Bốn kiểu nhiễu trên điểm tiện ích (pois.json trừ sân bay, bãi tắm): xóa ngẫu nhiên, xóa lệch (p = 10, 20, 40, 60%),
# dời điểm (50, 100, 200 m), thêm điểm giả (10, 20, 40%). Mỗi mức 3 lần (seed 42, 43, 44).
# Mỗi cấu hình: đặc trưng → results/geo/sb1_dt/<cfg>.parquet; OOF → results/geo/sb1_oof/<mô hình>_<kb>__<cfg>.npy. Chạy lại thì bỏ qua.
# Chạy: python src/geo/sb1_simex.py K3   (mốc i, ii)   |   python src/geo/sb1_simex.py L3   (mốc iii)
import sys, os, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, psutil, lightgbm as lgb
from eval_lib import load_p1, iter_folds_p1, location_features_p1, ROOT
from features import V2, XY as XYC, OSM_P1, CAT_P1, V6_PARAMS
import p1_model_lib as PM
import sb_lib as S

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
NHOM_MH = sys.argv[1]; assert NHOM_MH in ("K3", "L3")
RES = ROOT / "results/geo"; DT = RES / "sb1_dt"; OO = RES / "sb1_oof"
DT.mkdir(exist_ok=True); OO.mkdir(exist_ok=True)
LOGF = open(RES / f"sb1_log_{NHOM_MH}.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOGF, flush=True)
t0 = time.time()
say(f"\n===== sb1 SIMEX Đà Nẵng, nhóm {NHOM_MH} {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")

VT = ["co_gan_bien", "co_khu_do_thi"]
L0 = [c for c in V2 if c not in VT]; assert len(L0) == 22
P4 = dict(PM.PARAMS_V4, n_jobs=3); P6 = dict(V6_PARAMS, n_jobs=6)
MH = {"K3": [("K3", "S1", "fold_don_vi_s42", L0 + OSM_P1, False, P4), ("K3", "S2", "fold_phuong", L0 + OSM_P1, False, P4)],
      "L3": [("L3", "S2", "fold_phuong", L0 + XYC + OSM_P1, True, P6)]}[NHOM_MH]
GOC = {("K3", "S1"): "results/geo/e_oof/K3__S1.parquet", ("K3", "S2"): "results/geo/e_oof/K3__S2.parquet",
       ("L3", "S2"): "results/geo/a_oof/a0_L3__S2.parquet"}

b = load_p1(with_osm=True)
for c in CAT_P1:
    b[c] = b[c].astype("category")
y = b.y.values; cv = (b.tap == "cv").values; assert cv.sum() == 43187
FOLDS = {kb: list(iter_folds_p1(b, col)) for _, kb, col, _, _, _ in MH}
LOC = {}

# ---------------- điểm tiện ích ----------------
P0 = S.nap_poi()
col = lambda c: P0[c] if c in P0 else pd.Series(np.nan, index=P0.index)
CO_DINH = (col("aeroway").eq("aerodrome") | col("natural").eq("beach")).values
TI = np.flatnonzero(~CO_DINH)
say(f"pois.json: {len(P0):,} điểm; tiện ích bị nhiễu: {len(TI):,}; giữ cố định (sân bay, bãi tắm): {int(CO_DINH.sum())}")
F0 = S.cot_tin(P0)
assert (F0.scope_row.values == b.scope_row.values).all()
COT_POI = [c for c in F0.columns if c not in ("scope_row", "id")]
COT_DOI = [c for c in COT_POI if c not in ("kc_bai_tam_m", "kc_san_bay_m", "kc_bai_tam_m_min")]
assert set(COT_POI) <= set(OSM_P1)
lech = max(float(np.nanmax(np.abs(F0[c].values.astype(float) - b[c].values.astype(float)))) for c in COT_POI)
nan_khac = sum(int((np.isnan(F0[c].values.astype(float)) != np.isnan(b[c].values.astype(float))).sum()) for c in COT_POI)
say(f"KIỂM tính lại {len(COT_POI)} cột POI từ pois.json so với listing_osm_features_p1: lệch lớn nhất {lech:.3g}, số ô NaN khác {nan_khac}")
if lech > 1e-9 or nan_khac:
    say("ĐIỂM DỪNG: không tính lại được cột OSM từ điểm thô → DỪNG"); sys.exit(2)
say(f"Cột đổi theo nhiễu ({len(COT_DOI)}): {', '.join(COT_DOI)}")
say(f"Cột OSM giữ nguyên ({len(OSM_P1) - len(COT_DOI)}): {', '.join(c for c in OSM_P1 if c not in COT_DOI)}")
NUT = S.nut_duong()
say(f"Đỉnh đường có tên (nơi đặt điểm giả): {len(NUT):,}")

# trọng số xóa lệch (từ tin phần CV có điểm đơn vị; không dùng giá)
f_w = RES / "sb1_trong_so_lech.parquet"
if f_w.exists():
    W = pd.read_parquet(f_w).w.values
else:
    from scipy.spatial import cKDTree
    m = cv & (b.muc_vi_tri.values != "phuong") & np.isfinite(b.x.values) & np.isfinite(b.n_cong_trinh_500m.values)
    s = np.log((b.n_poi_500m.values[m] + 1) / (b.n_cong_trinh_500m.values[m] + 1))
    tr = cKDTree(np.c_[b.x.values[m], b.y_utm.values[m]])
    nb = tr.query_ball_point(P0[["x", "y"]].values, 1000)
    sc = np.array([np.median(s[i]) if len(i) else np.nan for i in nb])
    co = np.isfinite(sc)
    W = np.ones(len(P0)); W[co] = 2 * (1 - pd.Series(sc[co]).rank(pct=True).values); W[CO_DINH] = 0
    pd.DataFrame({"w": W, "co_tin_1km": co}).to_parquet(f_w)
    say(f"Trọng số lệch: {m.sum():,} tin dựng chỉ số; {co.sum():,} điểm có tin trong 1 km, {(~co).sum():,} điểm w = 1")


def nhieu(kieu, muc, sd):
    rng = np.random.default_rng(sd); P = P0.copy()
    if kieu in ("xoa", "lech"):
        pr = np.full(len(P), muc) if kieu == "xoa" else np.clip(muc * W, 0, 1)
        pr[CO_DINH] = 0
        bo = rng.random(len(P)) < pr
        return P[~bo].reset_index(drop=True), f"xóa {bo.sum():,} điểm ({bo.sum() / len(TI):.1%} tiện ích)"
    if kieu == "doi":
        g = rng.uniform(0, 2 * np.pi, len(TI))
        P.loc[TI, "x"] = P.x.values[TI] + muc * np.cos(g); P.loc[TI, "y"] = P.y.values[TI] + muc * np.sin(g)
        return P, f"dời {len(TI):,} điểm {muc:.0f} m"
    if kieu == "gia":
        k = int(round(muc * len(TI)))
        chon = rng.choice(TI, k, replace=False)
        G = P.iloc[chon].copy()
        xy = NUT[rng.integers(0, len(NUT), k)]
        G["x"], G["y"] = xy[:, 0], xy[:, 1]
        return pd.concat([P, G], ignore_index=True), f"thêm {k:,} điểm giả"
    raise ValueError(kieu)


CAU_HINH = [("p0", None, None, None)]
for kieu, muc_ds in [("xoa", [0.1, 0.2, 0.4, 0.6]), ("lech", [0.1, 0.2, 0.4, 0.6]), ("doi", [50, 100, 200]), ("gia", [0.1, 0.2, 0.4])]:
    for muc in muc_ds:
        for sd in (42, 43, 44):
            CAU_HINH.append((f"{kieu}_{muc:g}_s{sd}", kieu, muc, sd))


def chay_mo_hinh(ten, kb, cols, loc, params):
    p = np.full(len(b), np.nan)
    for f, tr, te in FOLDS[kb]:
        Xtr, Xte = b.iloc[tr][cols], b.iloc[te][cols]
        if loc:
            if (kb, f) not in LOC:
                LOC[(kb, f)] = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], "phuong")
            Ltr, Lte = LOC[(kb, f)]; Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        p[te] = lgb.LGBMRegressor(**params).fit(Xtr, y[tr]).predict(Xte)
    pc = p[cv]; assert np.isfinite(pc).all()
    return pc


def mdape(pc):
    return float(np.median(np.abs(np.exp(pc - y[cv]) - 1)) * 100)


for cfg, kieu, muc, sd in CAU_HINH:
    can = [(t, kb, c, l, pr) for t, kb, _, c, l, pr in MH if not (OO / f"{t}_{kb}__{cfg}.npy").exists()]
    if not can:
        continue
    ts = time.time()
    f_dt = DT / f"{cfg}.parquet"
    if cfg == "p0":
        F = F0[COT_DOI]; mo_ta = "gốc"
    elif f_dt.exists():
        F = pd.read_parquet(f_dt); mo_ta = "đặc trưng đã có"
    else:
        Pn, mo_ta = nhieu(kieu, muc, sd)
        F = S.cot_tin(Pn)[COT_DOI]
        tmp = str(f_dt) + ".tmp.parquet"; F.to_parquet(tmp); os.replace(tmp, f_dt)
    for c in COT_DOI:
        b[c] = F[c].values
    out = []
    for t, kb, cols, loc, params in can:
        pc = chay_mo_hinh(t, kb, cols, loc, params)
        f = OO / f"{t}_{kb}__{cfg}.npy"; np.save(str(f) + ".tmp.npy", pc); os.replace(str(f) + ".tmp.npy", f)
        out.append(f"{t} {kb} {mdape(pc):.3f}%")
        if cfg == "p0":
            g = pd.read_parquet(ROOT / GOC[(t, kb)]); assert (g.scope_row.values == b.scope_row.values[cv]).all()
            say(f"  KIỂM p = 0 {t} {kb}: MdAPE {mdape(pc):.3f}% (OOF đã lưu {mdape(g.pred.values):.3f}%), lệch dự đoán lớn nhất {np.abs(pc - g.pred.values).max():.2e}")
            if abs(mdape(pc) - mdape(g.pred.values)) > 0.15:
                say("ĐIỂM DỪNG 1: p = 0 lệch > 0,15 điểm % so với mốc geo_n → DỪNG"); sys.exit(3)
    say(f"{cfg}: {mo_ta}; {'; '.join(out)} ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")
for c in COT_DOI:
    b[c] = F0[c].values
say(f"sb1 {NHOM_MH} xong ({time.time() - t0:.0f} s)")

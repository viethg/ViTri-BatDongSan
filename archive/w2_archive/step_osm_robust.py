# Độ vững của phần OSM đóng góp: nhiều lần chia fold, nhiều seed, hai cấu hình mô hình.
# So sánh theo cặp (cùng fold, cùng seed, chỉ khác có/không OSM):
#   A "Mốc + tọa độ"            vs B = A + OSM      (câu hỏi chính: OSM thêm gì ngoài vị trí)
#   C "Bảng + tọa độ"           vs D = C + OSM      (không dùng mức giá khu vực)
#   F "Bảng (không vị trí)"     vs E = F + OSM      (OSM thay được vị trí đến đâu)
# Lần 0 = fold gốc (W2/eval/folds.parquet) + seed 42, để đối chiếu với summary_table.csv.
# Lần 1–4 = chia lại fold: ngẫu nhiên (KFold), đường (GroupKFold xáo trộn), phường (gán phường vào fold cân bằng số tin);
# tin tương lai giữ nguyên mốc 01/2026, chỉ đổi seed mô hình.
# Chạy: python W2/step_osm_robust.py → W2/eval/osm_robust.csv, W2/eval/osm_robust_delta.csv, W2/eval/log_osm_robust.txt
import sys, time
sys.path.insert(0, "W2")
import numpy as np, pandas as pd, geopandas as gpd, lightgbm as lgb
from sklearn.model_selection import KFold, GroupKFold
from eval_lib import *

b = load_base()
folds0 = load_folds()
y = b.y.values
o = pd.read_parquet("W2/listing_osm_features.parquet").sort_values("scope_row")
assert (o.id.values == b.id.values).all()
OSM = [c for c in o.columns if c not in ("scope_row", "id")]
for c in OSM:
    b[c] = o[c].values
# tọa độ đơn vị: chép đúng cách của step_summary.py
pts = gpd.read_file("W2/unit_points.gpkg").to_crs(32649)
xy = pd.DataFrame({"unit_id": pts.unit_id, "x": pts.geometry.x, "y_utm": pts.geometry.y}).groupby("unit_id").mean()
meta = gpd.read_file("W2/units_geom.gpkg").set_index("unit_id")[["ward", "n_tin"]]
t = xy.join(meta)
wm = t.groupby("ward").apply(lambda g: pd.Series({"x": np.average(g.x, weights=g.n_tin), "y_utm": np.average(g.y_utm, weights=g.n_tin)}), include_groups=False)
has = b.unit_id.isin(xy.index).values
b["x"] = np.where(has, b.unit_id.map(xy.x), b.phuong.map(wm.x))
b["y_utm"] = np.where(has, b.unit_id.map(xy.y_utm), b.phuong.map(wm.y_utm))
assert b.x.notna().all()

from features import FLAGS, TAB   # danh sách đặc trưng dùng chung (W2/features.py)
for c in ["loai", "huong"]:
    b[c] = b[c].astype("category")
XY = ["x", "y_utm"]
MODELS = {"F Bảng": (TAB, False), "E Bảng + OSM": (TAB + OSM, False),
          "C Bảng + tọa độ": (TAB + XY, False), "D Bảng + tọa độ + OSM": (TAB + XY + OSM, False),
          "A Mốc + tọa độ": (TAB + XY, True), "B Mốc + tọa độ + OSM": (TAB + XY + OSM, True)}
PAIRS = [("B Mốc + tọa độ + OSM", "A Mốc + tọa độ"), ("D Bảng + tọa độ + OSM", "C Bảng + tọa độ"), ("E Bảng + OSM", "F Bảng")]
CFG = {"thường": dict(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
                      colsample_bytree=0.8, n_jobs=8, verbose=-1),
       "lớn": dict(n_estimators=1500, learning_rate=0.02, num_leaves=63, min_child_samples=40, subsample=0.8, subsample_freq=1,
                   colsample_bytree=0.6, reg_lambda=1.0, n_jobs=8, verbose=-1)}
RUNS = [(0, "thường"), (1, "thường"), (2, "thường"), (3, "thường"), (4, "thường"), (0, "lớn"), (1, "lớn"), (2, "lớn")]


def make_folds(rep):
    if rep == 0:
        return folds0
    seed = SEED + rep
    f = pd.DataFrame({"scope_row": b.scope_row.values, "fold_time": folds0.fold_time.values})
    idx = np.arange(len(b))
    for col, split in [("fold_random", KFold(5, shuffle=True, random_state=seed).split(idx)),
                       ("fold_unit", GroupKFold(5, shuffle=True, random_state=seed).split(idx, groups=b.unit_cv.values))]:
        v = np.empty(len(b), int)
        for k, (_, te) in enumerate(split):
            v[te] = k
        f[col] = v
    # phường: thứ tự ngẫu nhiên, mỗi phường vào fold đang ít tin nhất → cỡ fold cân bằng
    sz = b.phuong.value_counts()
    order = np.random.default_rng(seed).permutation(sz.index.values)
    tot, assign = np.zeros(5), {}
    for w in order:
        k = int(tot.argmin()); assign[w] = k; tot[k] += sz[w]
    f["fold_ward"] = b.phuong.map(assign).values
    return f


def run(features, use_loc, scheme, folds, params, seed):
    p = np.full(len(b), np.nan)
    for _, tr, te in iter_folds(folds, scheme):
        Xtr, Xte = b.iloc[tr][features], b.iloc[te][features]
        if use_loc:
            Ltr, Lte = location_features(b.iloc[tr], b.iloc[te], y[tr], scheme)
            Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        p[te] = lgb.LGBMRegressor(**params, random_state=seed).fit(Xtr, y[tr]).predict(Xte)
    return p


rows, drows = [], []
log = open("W2/eval/log_osm_robust.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=log, flush=True)

for rep, cfg in RUNS:
    folds = make_folds(rep)
    seed = SEED + rep
    for s in SCHEMES:
        t0 = time.time()
        if s == "fold_ward":
            say(f"[lần {rep}] cỡ fold phường:", np.bincount(folds.fold_ward.values).tolist())
        names = list(MODELS) if cfg == "thường" else ["A Mốc + tọa độ", "B Mốc + tọa độ + OSM"]
        P = {k: run(*MODELS[k], s, folds, CFG[cfg], seed) for k in names}
        mask = ~np.isnan(P[names[0]])
        cl = (b.phuong if s == "fold_ward" else b.unit_cv).values[mask]
        for k, p in P.items():
            m = metrics(y[mask], p[mask])
            rows.append(dict(lan=rep, cau_hinh=cfg, kich_ban=SCHEME_VI[s], mo_hinh=k, R2=m["R2"], MdAPE_pct=m["MdAPE_pct"]))
        for hi, lo in PAIRS:
            if hi not in P:
                continue
            bs = bootstrap_r2(y[mask], {lo: P[lo][mask], hi: P[hi][mask]}, cl, base=lo, B=1000, seed=SEED + rep)
            r = bs[bs.mô_hình == hi].iloc[0]
            m_hi, m_lo = metrics(y[mask], P[hi][mask]), metrics(y[mask], P[lo][mask])
            # tách nhà/đất và tin có vị trí mức đường×phường
            sub = {}
            for name, mm in [("nha", (b.la_dat.values == 0)), ("dat", (b.la_dat.values == 1)), ("muc_duong", (b.muc_vi_tri.values == "duong_phuong"))]:
                mm = mm & mask
                sub[f"dR2_{name}"] = metrics(y[mm], P[hi][mm])["R2"] - metrics(y[mm], P[lo][mm])["R2"]
            drows.append(dict(lan=rep, cau_hinh=cfg, kich_ban=SCHEME_VI[s], cap=f"{hi} − {lo}", R2_khong_osm=m_lo["R2"], R2_co_osm=m_hi["R2"],
                              dR2=m_hi["R2"] - m_lo["R2"], dR2_lo=r.dR2_lo, dR2_hi=r.dR2_hi,
                              dMdAPE=m_hi["MdAPE_pct"] - m_lo["MdAPE_pct"], **sub))
            say(f"[lần {rep} | {cfg}] {SCHEME_VI[s]:16s} {hi[:1]}−{lo[:1]}: R² {m_lo['R2']:.4f} → {m_hi['R2']:.4f}  ΔR² {m_hi['R2'] - m_lo['R2']:+.4f} "
                f"[{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}]  ΔMdAPE {m_hi['MdAPE_pct'] - m_lo['MdAPE_pct']:+.2f} điểm %")
        say(f"   ({time.time() - t0:.0f} giây)")
        pd.DataFrame(rows).to_csv("W2/eval/osm_robust.csv", index=False, encoding="utf-8-sig")
        pd.DataFrame(drows).to_csv("W2/eval/osm_robust_delta.csv", index=False, encoding="utf-8-sig")

D = pd.DataFrame(drows)
D["ktc_tren_0"] = D.dR2_lo > 0
say("\n=== Tổng hợp ΔR² theo cặp, kịch bản, cấu hình (qua các lần) ===")
say(D.groupby(["cau_hinh", "cap", "kich_ban"]).agg(so_lan=("dR2", "size"), dR2_tb=("dR2", "mean"), dR2_min=("dR2", "min"), dR2_max=("dR2", "max"),
                                                    so_lan_ktc_tren_0=("ktc_tren_0", "sum"), R2_khong_osm_tb=("R2_khong_osm", "mean"),
                                                    dMdAPE_tb=("dMdAPE", "mean"), dR2_nha=("dR2_nha", "mean"), dR2_dat=("dR2_dat", "mean")).round(4).to_string())
log.close()

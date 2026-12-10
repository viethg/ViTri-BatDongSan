# Mô hình mốc trên fold cố định: đo phần vị trí và đặc trưng bảng giải thích được, ở 4 kịch bản kiểm tra.
# Chạy: python W2/step_baseline.py  → W2/eval/results.csv, W2/eval/oof_baseline.parquet, W2/eval/feature_groups.csv
import sys, time
sys.path.insert(0, "W2")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.linear_model import LinearRegression
from eval_lib import *

b = load_base()
folds = load_folds()
assert (folds.scope_row.values == b.scope_row.values).all()
y = b.y.values
from features import FLAGS, PHONG, CAT, TAB, M5  # danh sách đặc trưng dùng chung (W2/features.py)
for c in CAT:
    b[c] = b[c].astype("category")
LOC = ["te_quan", "te_phuong", "te_unit", "n_unit_train"]
PARAMS = dict(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
              colsample_bytree=0.8, random_state=SEED, n_jobs=8, verbose=-1)


def run_gbm(features, scheme, use_loc):
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds(folds, scheme):
        Xtr, Xte = b.iloc[tr][features].copy(), b.iloc[te][features].copy()
        if use_loc:
            Ltr, Lte = location_features(b.iloc[tr], b.iloc[te], y[tr], scheme)
            Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        p[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, y[tr]).predict(Xte)
    return p


def run_linear(scheme, levels):
    """Hồi quy tuyến tính: ln diện tích × loại hình + mức giá vị trí đến cấp `levels` (hệ số vị trí cố định = 1)."""
    p = np.full(len(b), np.nan)
    dummies = pd.get_dummies(b.loai.astype(str), drop_first=True).astype(float)
    X = pd.concat([b[["ln_area"]], dummies, dummies.mul(b.ln_area, axis=0).add_suffix("_x_dt")], axis=1).values
    for f, tr, te in iter_folds(folds, scheme):
        lm = LinearRegression().fit(X[tr], y[tr])
        res = y[tr] - lm.predict(X[tr])
        pred = lm.predict(X[te])
        if levels:
            enc = LocationEncoder()
            enc.LEVELS = LocationEncoder.LEVELS[:levels]
            pred = pred + enc.fit(b.iloc[tr], res).transform(b.iloc[te])[enc.LEVELS[-1][1]].values
        p[te] = pred
    return p


MODELS = {
    "M0 Diện tích + loại hình": lambda s: run_linear(s, 0),
    "M1 + mức giá quận": lambda s: run_linear(s, 1),
    "M2 + mức giá phường": lambda s: run_linear(s, 2),
    "M3 + mức giá đơn vị": lambda s: run_linear(s, 3),
    "M4 Đặc trưng bảng, không vị trí": lambda s: run_gbm(TAB, s, False),
    "M5 Cột gốc + vị trí": lambda s: run_gbm(M5, s, True),
    "M6 Đầy đủ: gốc + regex + vị trí": lambda s: run_gbm(TAB, s, True),
}

rows, oof, boot_rows = [], pd.DataFrame({"scope_row": b.scope_row, "id": b.id, "y": y, "unit_cv": b.unit_cv}), []
for s in SCHEMES:
    t0 = time.time()
    P = {}
    for name, fn in MODELS.items():
        P[name] = fn(s)
    mask = ~np.isnan(next(iter(P.values())))
    for name, p in P.items():
        oof[f"{s}|{name.split()[0]}"] = p
    bs = bootstrap_r2(y[mask], {k: v[mask] for k, v in P.items()}, b.unit_cv.values[mask], base="M2 + mức giá phường")
    for name, p in P.items():
        m = metrics(y[mask], p[mask])
        r = bs[bs["mô_hình"] == name].iloc[0]
        rows.append(dict(mô_hình=name, kịch_bản=SCHEME_VI[s], n=int(mask.sum()), R2=m["R2"], R2_lo=r.R2_lo, R2_hi=r.R2_hi, MAE_ln=m["MAE_ln"], MdAPE_pct=m["MdAPE_pct"]))
        print(f"{SCHEME_VI[s]:17s} {name:34s} R²={m['R2']:.4f} [{r.R2_lo:.4f}, {r.R2_hi:.4f}] MdAPE={m['MdAPE_pct']:.1f}%  theo fold: " +
              " ".join(f"{metrics(y[te], p[te])['R2']:.3f}" for _, _, te in iter_folds(folds, s)), flush=True)
    print(f"   ({time.time() - t0:.0f} giây)", flush=True)
record(rows)
oof.to_parquet("W2/eval/oof_baseline.parquet")

# ---------- Đóng góp từng nhóm đặc trưng: bỏ một nhóm khỏi M6, đo hiệu R² theo cặp (trả lời ΔR² còn nợ từ báo cáo tuần 1) ----------
print("\nBỏ từng nhóm khỏi mô hình đầy đủ (M6): hiệu R² = R²(bỏ nhóm) − R²(đầy đủ), KTC 95% bootstrap theo đơn vị")
FULL = TAB
GROUPS = {"Số phòng ngủ và phòng vệ sinh": PHONG, "Số phòng ngủ": ["bedroom_count"], "Phòng vệ sinh": ["bathroom_count"], "Số tầng": ["floor_count"],
          "Độ rộng đường": ["ln_road"], "Mặt tiền": ["mt_tren_can_dt"], "Các cờ từ mô tả": FLAGS, "Hướng nhà": ["huong"], "Tháng đăng": ["thang_idx"]}
out = []
for s in ["fold_random", "fold_unit"]:
    base = oof[f"{s}|M6"].values
    P = {"Đầy đủ": base}
    for g, cols in GROUPS.items():
        P[g] = run_gbm([c for c in FULL if c not in cols], s, True)
    bs = bootstrap_r2(y, P, b.unit_cv.values, base="Đầy đủ")
    for _, r in bs.iterrows():
        if r["mô_hình"] != "Đầy đủ":
            print(f"  {SCHEME_VI[s]:17s} bỏ {r['mô_hình']:32s}: {r.dR2:+.4f} [{r.dR2_lo:+.4f}, {r.dR2_hi:+.4f}]", flush=True)
            out.append(dict(kịch_bản=SCHEME_VI[s], nhóm_bỏ=r["mô_hình"], dR2=r.dR2, lo=r.dR2_lo, hi=r.dR2_hi))
pd.DataFrame(out).to_csv("W2/eval/feature_groups.csv", index=False, encoding="utf-8-sig")
print("Xong")

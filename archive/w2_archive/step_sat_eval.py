# Đo phần ảnh vệ tinh (Sentinel-2 + độ cao) thêm được, trên đúng fold cố định.
# So với M7 (bảng + vị trí + OSM) và M6 (bảng + vị trí). Chạy: python W2/step_sat_eval.py
# Đầu ra: W2/eval/results.csv (thêm dòng), W2/eval/oof_sat.parquet, W2/eval/sat_compare.csv
import sys, time
from pathlib import Path
sys.path.insert(0, "W2")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import *

b = load_base()
folds = load_folds()
o = pd.read_parquet("W2/listing_osm_features.parquet").sort_values("scope_row")
assert (o.id.values == b.id.values).all()
OSM = [c for c in o.columns if c not in ("scope_row", "id")]
for c in OSM:
    b[c] = o[c].values
SETS = {}
for path in sorted(Path("W2/sat").glob("listing_sat_*.parquet")):
    s = pd.read_parquet(path).sort_values("scope_row")
    assert (s.id.values == b.id.values).all()
    name = path.stem.replace("listing_sat_", "")
    cols = [f"{name}__{c}" for c in s.columns[2:]]
    for c, src in zip(cols, s.columns[2:]):
        b[c] = s[src].values
    SETS[name] = cols
print("Bộ đặc trưng ảnh:", {k: len(v) for k, v in SETS.items()})
y = b.y.values
oof6 = pd.read_parquet("W2/eval/oof_baseline.parquet")
oof7 = pd.read_parquet("W2/eval/oof_osm.parquet")
from features import FLAGS, TAB   # danh sách đặc trưng dùng chung (W2/features.py)
for c in ["loai", "huong"]:
    b[c] = b[c].astype("category")
PARAMS = dict(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
              colsample_bytree=0.8, random_state=SEED, n_jobs=8, verbose=-1)
STEP2 = dict(n_estimators=250, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.7, subsample_freq=1,
             colsample_bytree=0.5, reg_lambda=5.0, random_state=SEED, n_jobs=8, verbose=-1)


def direct(features, scheme, use_loc=True):
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds(folds, scheme):
        Xtr, Xte = b.iloc[tr][features], b.iloc[te][features]
        if use_loc:
            Ltr, Lte = location_features(b.iloc[tr], b.iloc[te], y[tr], scheme)
            Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
        p[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, y[tr]).predict(Xte)
    return p


def two_step(base_cols, extra, scheme):
    """Như paper gốc: bước 1 (base_cols + vị trí), bước 2 học phần dư từ `extra`."""
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds(folds, scheme):
        dtr = b.iloc[tr]
        res = np.zeros(len(tr))
        for a, c in inner_splits(dtr, scheme):
            La, Lc = location_features(dtr.iloc[a], dtr.iloc[c], y[tr][a], scheme)
            m = lgb.LGBMRegressor(**PARAMS).fit(dtr.iloc[a][base_cols].join(La), y[tr][a])
            res[c] = y[tr][c] - m.predict(dtr.iloc[c][base_cols].join(Lc))
        Ltr, Lte = location_features(dtr, b.iloc[te], y[tr], scheme)
        s1 = lgb.LGBMRegressor(**PARAMS).fit(dtr[base_cols].join(Ltr), y[tr])
        s2 = lgb.LGBMRegressor(**STEP2).fit(dtr[extra], res)
        p[te] = s1.predict(b.iloc[te][base_cols].join(Lte)) + s2.predict(b.iloc[te][extra])
    return p


rows, out, cmp_rows = [], pd.DataFrame({"scope_row": b.scope_row, "id": b.id}), []
for s in SCHEMES:
    t0 = time.time()
    P = {"M4 Đặc trưng bảng, không vị trí": oof6[f"{s}|M4"].values, "M6 Đầy đủ: gốc + regex + vị trí": oof6[f"{s}|M6"].values, "M7 M6 + OSM": oof7[f"{s}|M7"].values}
    for name, cols in SETS.items():
        P[f"S {name} (M6 + ảnh)"] = direct(TAB + cols, s)
        P[f"O {name} (M7 + ảnh)"] = direct(TAB + OSM + cols, s)
        print(f"  {SCHEME_VI[s]} {name}: {time.time() - t0:.0f} giây", flush=True)
    mask = ~np.isnan(P["M7 M6 + OSM"])
    cl = (b.phuong if s == "fold_ward" else b.unit_cv).values[mask]
    bs7 = bootstrap_r2(y[mask], {k: v[mask] for k, v in P.items()}, cl, base="M7 M6 + OSM").set_index("mô_hình")
    bs6 = bootstrap_r2(y[mask], {k: v[mask] for k, v in P.items()}, cl, base="M6 Đầy đủ: gốc + regex + vị trí").set_index("mô_hình")
    for k, p in P.items():
        m = metrics(y[mask], p[mask])
        r7, r6 = bs7.loc[k], bs6.loc[k]
        print(f"{SCHEME_VI[s]:17s} {k:38s} R²={m['R2']:.4f} [{r7.R2_lo:.4f}, {r7.R2_hi:.4f}] | so M7 {r7.dR2:+.4f} [{r7.dR2_lo:+.4f}, {r7.dR2_hi:+.4f}] | so M6 {r6.dR2:+.4f} [{r6.dR2_lo:+.4f}, {r6.dR2_hi:+.4f}] | MdAPE {m['MdAPE_pct']:.1f}%", flush=True)
        cmp_rows.append(dict(kịch_bản=SCHEME_VI[s], mô_hình=k, R2=m["R2"], R2_lo=r7.R2_lo, R2_hi=r7.R2_hi, so_M7=r7.dR2, so_M7_lo=r7.dR2_lo, so_M7_hi=r7.dR2_hi, so_M6=r6.dR2, so_M6_lo=r6.dR2_lo, so_M6_hi=r6.dR2_hi, MdAPE_pct=m["MdAPE_pct"]))
        if k[0] in "SO":
            out[f"{s}|{k.split(' (')[0]}"] = p
    print(f"   ({time.time() - t0:.0f} giây)", flush=True)
pd.DataFrame(cmp_rows).to_csv("W2/eval/sat_compare.csv", index=False, encoding="utf-8-sig")
out.to_parquet("W2/eval/oof_sat.parquet")

# hai bước theo phần dư cho bộ ảnh tốt nhất ở "đường chưa thấy"
c = pd.DataFrame(cmp_rows)
best = c[(c["kịch_bản"] == "Đường chưa thấy") & c["mô_hình"].str.startswith("O ")].sort_values("R2").iloc[-1]["mô_hình"].split()[1]
print(f"\nBộ ảnh tốt nhất khi cộng vào M7: {best}. Thử cách hai bước (M7 rồi ảnh theo phần dư):", flush=True)
for s in ["fold_unit", "fold_ward"]:
    p = two_step(TAB + OSM, SETS[best], s)
    base = oof7[f"{s}|M7"].values
    cl = (b.phuong if s == "fold_ward" else b.unit_cv).values
    bs = bootstrap_r2(y, {"M7": base, "hai_buoc": p}, cl, base="M7").set_index("mô_hình").loc["hai_buoc"]
    print(f"  {SCHEME_VI[s]}: R²={metrics(y, p)['R2']:.4f}; so M7 {bs.dR2:+.4f} [{bs.dR2_lo:+.4f}, {bs.dR2_hi:+.4f}]", flush=True)
print("Xong")

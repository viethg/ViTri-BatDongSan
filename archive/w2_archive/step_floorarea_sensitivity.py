# Phương án 3 (diện tích sàn): độ nhạy của mô hình nền khi bỏ 136 tin nhà nghi ghi diện tích sàn.
# Không đổi df_scope. Mô hình nền = M6 (bảng gốc + regex + mức giá khu vực), fold cố định "đường chưa thấy" (fold_unit).
#   Giữ : học trên mọi tin.          Bỏ : học trên tin không nghi.
# So trên CÙNG tập kiểm tra (tin không nghi), để hiệu chỉ do dữ liệu học; báo thêm R² của "giữ" trên mọi tin.
# Cờ nghi lấy từ W2/eval/mentor_C_flags.parquet (step_mentor_checks.py C). 3 seed mô hình.
# Chạy: python W2/step_floorarea_sensitivity.py → W2/eval/floorarea_sensitivity.csv, W2/eval/log_floorarea_sensitivity.txt
import sys
sys.path.insert(0, "W2")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import *

b = load_base()
folds = load_folds()
y = b.y.values
fl = pd.read_parquet("W2/eval/mentor_C_flags.parquet")
nghi = b.scope_row.isin(fl.loc[fl.nghi_manh, "scope_row"]).values
from features import FLAGS, TAB   # danh sách đặc trưng dùng chung (W2/features.py)
for c in ["loai", "huong"]:
    b[c] = b[c].astype("category")
PARAMS = dict(n_estimators=400, learning_rate=0.04, num_leaves=31, min_child_samples=30, subsample=0.8, subsample_freq=1,
              colsample_bytree=0.8, n_jobs=8, verbose=-1)
S = "fold_unit"
log = open("W2/eval/log_floorarea_sensitivity.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=log, flush=True)
say(f"Tin nghi: {int(nghi.sum())} | theo loại: {b.loc[nghi, 'loai'].value_counts().to_dict()}")


def run(drop, seed):
    p = np.full(len(b), np.nan)
    for _, tr, te in iter_folds(folds, S):
        if drop:
            tr = tr[~nghi[tr]]
        Ltr, Lte = location_features(b.iloc[tr], b.iloc[te], y[tr], S)
        m = lgb.LGBMRegressor(**PARAMS, random_state=seed).fit(b.iloc[tr][TAB].join(Ltr), y[tr])
        p[te] = m.predict(b.iloc[te][TAB].join(Lte))
    return p


shop = (b.loai == "Shophouse").values
nha = (b.la_dat == 0).values
rows = []
for seed in (SEED, SEED + 1, SEED + 2):
    pg, pb = run(False, seed), run(True, seed)
    for lab, mk in [("Tất cả", np.ones(len(b), bool)), ("Nhà (gồm biệt thự, shophouse)", nha), ("Shophouse", shop)]:
        ev = mk & ~nghi                                            # tập kiểm tra chung: tin không nghi
        bs = bootstrap_r2(y[ev], {"giu": pg[ev], "bo": pb[ev]}, b.unit_cv.values[ev], base="giu", B=1000, seed=seed)
        r = bs[bs.mô_hình == "bo"].iloc[0]
        row = dict(seed=seed, nhom=lab, n_kiem_tra=int(ev.sum()), n_nghi_trong_nhom=int((mk & nghi).sum()),
                   R2_giu_tren_moi_tin=metrics(y[mk], pg[mk])["R2"], R2_giu=metrics(y[ev], pg[ev])["R2"], R2_bo=metrics(y[ev], pb[ev])["R2"],
                   dR2=r.dR2, dR2_lo=r.dR2_lo, dR2_hi=r.dR2_hi,
                   MdAPE_giu=metrics(y[ev], pg[ev])["MdAPE_pct"], MdAPE_bo=metrics(y[ev], pb[ev])["MdAPE_pct"],
                   R2_giu_chi_tin_nghi=metrics(y[mk & nghi], pg[mk & nghi])["R2"] if (mk & nghi).sum() > 2 else np.nan)
        rows.append(row)
        say(f"seed {seed} | {lab:30s} n={row['n_kiem_tra']:,} | R² giữ (mọi tin) {row['R2_giu_tren_moi_tin']:.4f} | trên tin không nghi: giữ {row['R2_giu']:.4f} → bỏ {row['R2_bo']:.4f} "
            f"Δ {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] | MdAPE {row['MdAPE_giu']:.2f}% → {row['MdAPE_bo']:.2f}%")
R = pd.DataFrame(rows)
R.to_csv("W2/eval/floorarea_sensitivity.csv", index=False, encoding="utf-8-sig")
say("\nTrung bình 3 seed:")
say(R.groupby("nhom", sort=False)[["n_kiem_tra", "n_nghi_trong_nhom", "R2_giu_tren_moi_tin", "R2_giu", "R2_bo", "dR2", "MdAPE_giu", "MdAPE_bo"]].mean().round(4).to_string())
log.close()

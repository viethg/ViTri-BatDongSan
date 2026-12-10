# 7b, phép quyết định (decision_log điểm 313): lọc đặc trưng theo ba luật ghi trước, tính trong từng fold, chỉ trên tin học. Nền: v7 (7a không giữ, điểm 320).
# L1: giá trị phổ biến nhất (NaN là một giá trị) ≥ 99% tin học → bỏ.
# L2: cặp cột số (trừ 32 PCA văn bản; cột phân loại không xét) |Spearman| ≥ 0,95 trên tin học (bỏ dòng NaN theo cặp) → bỏ cột thiếu nhiều hơn;
#     bằng nhau thì bỏ cột đứng sau; duyệt tham lam theo thứ tự cột.
# L3: học V6_PARAMS trên tin học với cột còn lại; bỏ cột có gain < 0,1% tổng gain. Rồi học lại trên cột còn giữ.
# Quy tắc (a). Chạy: python src/w4/w4_7b_loc.py → results/w4/w4_7b.csv, w4_7b_cot_bo.csv, log_w4_7b.txt; OOF + registry.
import sys, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import bootstrap_p1, metrics, iter_folds_p1, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L

LOG = open(ROOT / "results/w4/log_w4_7b.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

D, V = L.nap(); b = D.b; cv = D.cv; y = D.y[cv]; bcv = b[cv].reset_index(drop=True)
luu = L.oof_luu(D, "w4_2b_D_txt")

def loc(Xtr, ytr):
    cols = list(Xtr.columns); bo = {}
    # L1
    for c in cols:
        if Xtr[c].value_counts(dropna=False, normalize=True).iloc[0] >= 0.99: bo[c] = "L1"
    con = [c for c in cols if c not in bo]
    # L2
    so = [c for c in con if c not in L.TXT and not isinstance(Xtr[c].dtype, pd.CategoricalDtype)]
    R = Xtr[so].rank()                                     # hạng trên tin học (NaN giữ NaN)
    thieu = Xtr[so].isna().sum()
    giu = set(so)
    for i, a in enumerate(so):
        if a not in giu: continue
        for c in so[i + 1:]:
            if c not in giu: continue
            m = R[a].notna() & R[c].notna()
            if m.sum() < 3: continue
            ra, rc = R.loc[m, a].rank(), R.loc[m, c].rank()   # Spearman trên các dòng đủ cặp
            rho = np.corrcoef(ra, rc)[0, 1]
            if np.isfinite(rho) and abs(rho) >= 0.95:
                bo_c = a if thieu[a] > thieu[c] else c
                bo[bo_c] = f"L2 (|ρ| {abs(rho):.3f} với {c if bo_c == a else a})"; giu.discard(bo_c)
                if bo_c == a: break
    con = [c for c in cols if c not in bo]
    # L3
    m = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr[con], ytr)
    g = pd.Series(m.booster_.feature_importance("gain"), index=con); g = g / g.sum()
    for c in con:
        if g[c] < 0.001: bo[c] = f"L3 (gain {100 * g[c]:.3f}%)"
    return [c for c in cols if c not in bo], bo

p = np.full(len(b), np.nan); rows = []; t0 = time.time()
for f, tr, te in iter_folds_p1(b, L.COL):
    Ltr, Lte = D.loc_feats(L.COL, f, tr, te)
    Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
    giu, bo = loc(Xtr, D.y[tr])
    p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr[giu], D.y[tr]).predict(Xte[giu])
    say(f"fold {f}: {Xtr.shape[1]} cột → giữ {len(giu)}; bỏ L1 {sum(v == 'L1' for v in bo.values())}, L2 {sum(v.startswith('L2') for v in bo.values())}, "
        f"L3 {sum(v.startswith('L3') for v in bo.values())} ({time.time() - t0:.0f} giây)")
    rows += [dict(fold=f, cot=c, luat=v) for c, v in bo.items()]
B = pd.DataFrame(rows); B.to_csv(ROOT / "results/w4/w4_7b_cot_bo.csv", index=False, encoding="utf-8-sig")
n = B.groupby("cot").fold.nunique().sort_values(ascending=False)
say("Cột bị bỏ ở ≥ 3/5 fold: " + "; ".join(f"{c} ({k}/5, {B[B.cot == c].luat.iloc[0].split(' ')[0]})" for c, k in n[n >= 3].items()))
r = D.save_run("w4_7b_loc", L.COL, p, "7b (điểm 313): v7 + lọc đặc trưng L1–L3 trong fold học")
bs = bootstrap_p1(y, {"v7": luu, "7b": p[cv]}, bcv, "don_vi", base="v7").set_index("mô_hình").loc["7b"]
m7, mb = metrics(y, luu), metrics(y, p[cv]); dr = mb["R2"] - m7["R2"]
kl = "GIỮ → bậc nền của 7c" if bs.dR2_lo > 0 else ("làm kém → không giữ" if bs.dR2_hi < 0 else "không phân biệt được với 0 → không giữ")
pd.DataFrame([dict(phep="7b: v7 lọc − v7", loai="QĐ", R2_nen=m7["R2"], R2=mb["R2"], dR2=dr, lo=bs.dR2_lo, hi=bs.dR2_hi,
                   MdAPE_nen=m7["MdAPE_pct"], MdAPE=mb["MdAPE_pct"], ket_luan=kl)]).to_csv(ROOT / "results/w4/w4_7b.csv", index=False, encoding="utf-8-sig")
say(f"7b: R² {m7['R2']:.4f} → {mb['R2']:.4f}; ΔR² {dr:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}]; MdAPE {m7['MdAPE_pct']:.2f}% → {mb['MdAPE_pct']:.2f}% → {kl}")
LOG.close()

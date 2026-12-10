# W4 chung cư: thang mô hình (decision_log điểm 261–263; docs/w4/SPEC_CHUNG_CU.md mục 6). Chỉ PHẦN CV của df_scope_cc; fold_du_an_s42.
# Bước này: c0, c1, c2 (không cần tọa độ dự án). c3 trở đi và d1–d3 chờ file tọa độ của người dùng.
# Chạy: python src/w4/cc_mo_hinh.py c0c2 → results/w4/cc_c0_c2.csv, log_cc_c0_c2.txt; dự đoán ngoài fold results/w4/oof_cc/<bậc>.parquet
import sys
sys.path.insert(0, "src/lib")
from pathlib import Path
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import GroupKFold
from p1_model_lib import PARAMS_V4
from eval_lib import SEED, ROOT

CHE_DO = sys.argv[1]; assert CHE_DO == "c0c2"
COL = "fold_du_an_s42"
OOF = ROOT / "results/w4/oof_cc"; OOF.mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / "results/w4/log_cc_c0_c2.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

S = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet")
F = pd.read_parquet(ROOT / "results/w4/cc_folds.parquet")
assert (F.id.values == S.id.values).all()
R = pd.read_parquet(ROOT / "data/interim/cc_regex_features.parquet").set_index("id").loc[S.id].reset_index(drop=True)
cv = (S.tap == "cv").values
B = S[cv].reset_index(drop=True); fold = F.loc[cv, COL].values; Rg = R[cv].reset_index(drop=True)
assert len(B) == 7848 and (fold >= 0).all()
y = B.y.values
X0 = pd.DataFrame({"ln_dien_tich": np.log(B.area.values),
                   "so_phong_ngu": pd.to_numeric(B.bedroom_count, errors="coerce").values,
                   "so_phong_tam": pd.to_numeric(B.bathroom_count, errors="coerce").values,
                   "huong_nha": B.house_direction.fillna("(trống)").astype("category").values,
                   "huong_ban_cong": B.balcony_direction.fillna("(trống)").astype("category").values,
                   "thang_idx": ((B.published_at.dt.year - 2025) * 12 + B.published_at.dt.month - 6).values})
REGEX = ["view_bien", "view_song", "view_tp", "ph_so", "ph_lau_dai", "nt_co_ban", "can_goc", "condotel", "nt_day_du"]
X1 = pd.concat([X0, Rg[REGEX]], axis=1)
say(f"Phần CV chung cư: {len(B):,} tin, {B.nhom_du_an.nunique()} nhóm dự án; phương sai y {y.var():.4f}; cột c0 {X0.shape[1]}, c1 {X1.shape[1]}")

def ma_hoa(tr, te, cot, m=20):
    """mức giá trung bình làm mượt theo cột cot: (trung bình của tin học, số tin) cho tin học (ngoài fold trong) và tin kiểm tra."""
    g = y[tr].mean()
    def bang(idx):
        d = pd.DataFrame({"k": B[cot].values[idx], "y": y[idx]}).groupby("k").y.agg(["sum", "count"])
        return d
    def ap(d, idx):
        s, n = d["sum"].reindex(B[cot].values[idx]).fillna(0).values, d["count"].reindex(B[cot].values[idx]).fillna(0).values
        return (s + m * g) / (n + m), n
    out_tr_m, out_tr_n = np.zeros(len(tr)), np.zeros(len(tr))
    for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=B.nhom_du_an.values[tr]):
        mm, nn = ap(bang(tr[a]), tr[c]); out_tr_m[c], out_tr_n[c] = mm, nn
    te_m, te_n = ap(bang(tr), te)
    return out_tr_m, out_tr_n, te_m, te_n

def chay(X, khu_vuc):
    p = np.full(len(B), np.nan)
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        Xtr, Xte = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True)
        if khu_vuc:
            for cot in ["phuong", "quan"]:
                a, b_, c, d = ma_hoa(tr, te, cot)
                Xtr[f"gia_{cot}"], Xtr[f"n_{cot}"], Xte[f"gia_{cot}"], Xte[f"n_{cot}"] = a, b_, c, d
        p[te] = lgb.LGBMRegressor(**PARAMS_V4).fit(Xtr, y[tr]).predict(Xte)
    assert np.isfinite(p).all()
    return p

P = {"c0": chay(X0, False), "c1": chay(X1, False), "c2": chay(X1, True)}
for k, p in P.items():
    pd.DataFrame({"id": B.id, "y": y, "pred": p}).to_parquet(OOF / f"{k}__{COL}.parquet")
r2 = lambda yy, pp, w: 1 - (w * (yy - pp) ** 2).sum() / (w * (yy - np.average(yy, weights=w)) ** 2).sum()
cl = pd.factorize(B.nhom_du_an)[0]; K = cl.max() + 1
Wb = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, cl]
one = np.ones(len(y))
bs = {k: np.array([r2(y, p, w) for w in Wb]) for k, p in P.items()}
rows = []
for k, p in P.items():
    e = y - p
    rows.append(dict(bac=k, R2=r2(y, p, one), R2_lo=np.percentile(bs[k], 2.5), R2_hi=np.percentile(bs[k], 97.5),
                     MdAPE_pct=100 * np.median(np.abs(np.exp(p - y) - 1)), RMSE_log=np.sqrt((e ** 2).mean())))
T = pd.DataFrame(rows)
for a, c in [("c1", "c0"), ("c2", "c1")]:
    d = bs[a] - bs[c]; lo, hi = np.percentile(d, [2.5, 97.5]); dr = T.set_index("bac").R2[a] - T.set_index("bac").R2[c]
    T.loc[T.bac == a, ["dR2", "dR2_lo", "dR2_hi", "ket_luan"]] = [dr, lo, hi, "GIỮ" if lo > 0 else ("làm kém" if hi < 0 else "không phân biệt được với 0 → không giữ")]
T.to_csv(ROOT / "results/w4/cc_c0_c2.csv", index=False, encoding="utf-8-sig")
say("\n=== Chung cư, fold_du_an_s42 (dự án chưa thấy) ===")
for r in T.itertuples():
    s = f"  {r.bac}: R² {r.R2:.4f} [{r.R2_lo:.4f}; {r.R2_hi:.4f}] | MdAPE {r.MdAPE_pct:.2f}% | RMSE log {r.RMSE_log:.4f}"
    if r.bac != "c0": s += f" | ΔR² {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] → {r.ket_luan}"
    say(s)
# đặt cạnh nhà đất v0–v2 (s42, registry)
reg = pd.read_csv(ROOT / "results/w2/registry.csv", encoding="utf-8-sig")
nd = {v: reg[(reg.bac == v) & (reg.lan_chia == "fold_don_vi_s42")].iloc[-1] for v in ["v0", "v1", "v2"]}
say("Nhà đất (đơn vị chưa thấy, s42): " + "; ".join(f"{v} R² {r.R2:.4f}, MdAPE {r.MdAPE_pct:.2f}%" for v, r in nd.items()))
LOG.close()

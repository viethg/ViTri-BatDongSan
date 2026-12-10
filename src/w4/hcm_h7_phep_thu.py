# TP. HCM h7 − h2p (decision_log điểm 304). Chỉ phần CV, fold_don_vi_s42. PCA 32 chiều khớp trong từng fold, chỉ trên tin học (như w4_2b_phep_thu.py).
# Chạy SAU src/w4/hcm_h7_nhung.py: python src/w4/hcm_h7_phep_thu.py → results/w4/hcm_h7.csv, hcm_h7_phan_ra.csv, log_hcm_h7.txt; OOF results/w4/oof_hcm/h7__fold_don_vi_s42.parquet
# Dùng lại dữ liệu, cột và mức giá khu vực của src/w4/hcm_mo_hinh.py bằng cách nạp module (không chạy lại thang).
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.decomposition import PCA
from eval_lib import bootstrap_r2, metrics, SEED, ROOT
from features import V6_PARAMS

COL, K = "fold_don_vi_s42", 32
LOG = open(ROOT / "results/w4/log_hcm_h7.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

# ---- dữ liệu như hcm_mo_hinh.py (chép phần dựng b; không chạy mô hình) ----
src = open(ROOT / "src/w4/hcm_mo_hinh.py", encoding="utf-8").read()
dung = src[src.index("d = pd.read_parquet"):src.index("def loc(tr, te, nhom):")]
dung = dung.replace('say(f"Phần CV', '_ = (f"Phần CV').replace('say(f"h1:', '_ = (f"h1:')
import unicodedata
g = {"np": np, "pd": pd, "ROOT": ROOT, "NFC": lambda s: unicodedata.normalize("NFC", str(s)).strip(), "BO": ["co_mat_tien", "co_khu_do_thi"]}   # BO: điểm 297
exec("from features import V1, V2, CAT_P1\n" + dung, g)
b, F, y, H2 = g["b"], g["F"], g["y"], g["H2"]
from sklearn.model_selection import GroupKFold
from eval_lib import LocationEncoder
def loc(tr, te):
    sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=b["nhom_don_vi"].values[tr])
    parts = [LocationEncoder().fit(b.iloc[tr[a]], y[tr[a]]).transform(b.iloc[tr[c]]) for a, c in sp]
    return pd.concat(parts).loc[b.index[tr]], LocationEncoder().fit(b.iloc[tr], y[tr]).transform(b.iloc[te])

# ---- vector ----
vb = pd.read_parquet(ROOT / "cache/w4/hcm/h7_van_ban_che.parquet", columns=["id"])
E = np.load(ROOT / "cache/w4/hcm/h7_vec_che.npy")
assert E.shape == (len(vb), 768) and (vb.id.values == b.id.values).all(), "thứ tự vector khác thứ tự phần CV"
TXT = [f"txt_{i:02d}" for i in range(K)]
h2p = pd.read_parquet(ROOT / f"results/w4/oof_hcm/h2p__{COL}.parquet")
assert (h2p.id.values == b.id.values).all() and np.allclose(h2p.y.values, y)

# kiểm: chạy lại h2p bằng đường này phải khớp dự đoán đã lưu (cùng mức giá khu vực, cùng cột)
p2, p7 = np.full(len(b), np.nan), np.full(len(b), np.nan); fold = F[COL].values; pv = []
for f in sorted(np.unique(fold)):
    tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
    Ltr, Lte = loc(tr, te)
    Xtr, Xte = b.iloc[tr][H2].join(Ltr), b.iloc[te][H2].join(Lte)
    p2[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
    pca = PCA(K, random_state=SEED).fit(E[tr]); pv.append(float(pca.explained_variance_ratio_.sum()))
    Xtr = Xtr.join(pd.DataFrame(pca.transform(E[tr]), columns=TXT, index=b.index[tr]))
    Xte = Xte.join(pd.DataFrame(pca.transform(E[te]), columns=TXT, index=b.index[te]))
    p7[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
    say(f"  fold {f}: PCA giữ {pv[-1]:.1%} phương sai")
say(f"Kiểm h2p chạy lại khớp đã lưu: sai lệch lớn nhất {np.abs(p2 - h2p.pred.values).max():.2e}")
assert np.allclose(p2, h2p.pred.values, atol=1e-9)
pd.DataFrame({"id": b.id, "y": y, "pred": p7}).to_parquet(ROOT / f"results/w4/oof_hcm/h7__{COL}.parquet")
cl = b.nhom_don_vi.values
bs = bootstrap_r2(y, {"h2p": p2, "h7": p7}, cl, base="h2p").set_index("mô_hình")
m2, m7 = metrics(y, p2), metrics(y, p7); dr = m7["R2"] - m2["R2"]; lo, hi = bs.loc["h7", "dR2_lo"], bs.loc["h7", "dR2_hi"]
kl = ("GIỮ → h7 là bậc cuối TP. HCM" if dr >= 0.005 else "KTC trên 0 nhưng ΔR² < 0,005 → không giữ") if lo > 0 else ("làm kém" if hi < 0 else "không phân biệt được với 0 → không giữ")
R = pd.DataFrame([dict(phep="h7 − h2p", loai="QĐ", R2_h2p=m2["R2"], R2_h7=m7["R2"], dR2=dr, lo=lo, hi=hi, MdAPE_h2p=m2["MdAPE_pct"], MdAPE_h7=m7["MdAPE_pct"], ket_luan=kl)])
R.to_csv(ROOT / "results/w4/hcm_h7.csv", index=False, encoding="utf-8-sig")
say(f"\nh7 − h2p: R² {m2['R2']:.4f} → {m7['R2']:.4f}; ΔR² {dr:+.4f} [{lo:+.4f}; {hi:+.4f}]; MdAPE {m2['MdAPE_pct']:.2f}% → {m7['MdAPE_pct']:.2f}% → {kl}")
# phân rã G* (như hcm_mo_hinh.py)
V = y.var(); g_code = pd.factorize(b.nhom_don_vi)[0]; Kg = g_code.max() + 1
rng = np.random.default_rng(SEED); W = np.stack([np.bincount(rng.integers(0, Kg, Kg), minlength=Kg) for _ in range(1000)]).astype(float)
r = y - p7; dd = pd.DataFrame({"u": b.unit_cv.values, "g": g_code, "r": r})
s = dd.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), tong_bp=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.tong_bp.values, s.g.values
def tinh(c):
    N, J = (c * n_j).sum(), c.sum(); Gg = (c * t_j ** 2 / n_j).sum(); Tt = (c * (q_j - t_j ** 2 / n_j)).sum(); Sx = (c * q_j).sum()
    s2 = Tt / (N - J); Gs = Gg - J * s2
    return dict(Gs_NV=Gs / (N * V), trong_NV=(Tt + J * s2) / (N * V), Gs_S=Gs / Sx)
o = tinh(np.ones(len(s))); bsd = pd.DataFrame([tinh(w[g_j]) for w in W])
lo2, hi2 = np.percentile(bsd.Gs_S, [2.5, 97.5])
pd.DataFrame([dict(bac="h7", **o, Gs_S_lo=lo2, Gs_S_hi=hi2)]).to_csv(ROOT / "results/w4/hcm_h7_phan_ra.csv", index=False, encoding="utf-8-sig")
say(f"Phân rã h7: giữa {o['Gs_NV']:.4f} + trong {o['trong_NV']:.4f}; phần giữa {100 * o['Gs_S']:.1f}% [{100 * lo2:.1f}; {100 * hi2:.1f}]")
LOG.close()

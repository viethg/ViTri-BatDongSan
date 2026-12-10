# W4 2b, phép đo (decision_log điểm 256): hiệu phân rã sai số giữa/trong đơn vị v7 (D-txt) − v6, KTC theo cặp; trần cấp đơn vị của v7.
# Định nghĩa và bộ lấy mẫu lại như src/w3/t11b_phan_ra.py. Chỉ đọc dự đoán ngoài fold đã lưu (s42). Không học mô hình.
# Chạy: python src/w4/w4_2b_phan_ra_hieu.py → results/w4/w4_2b_phan_ra_hieu.csv, log_w4_2b_phan_ra_hieu.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, read_oof, SEED, ROOT

COL, NB = "fold_don_vi_s42", 1000
LOG = open(ROOT / "results/w4/log_w4_2b_phan_ra_hieu.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
b = load_p1(with_osm=True); B = b[b.tap == "cv"].reset_index(drop=True); y = B.y.values; V = y.var()
g_code, g_uni = pd.factorize(B.nhom_don_vi); NG = len(g_uni)
rng = np.random.default_rng(SEED)
W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(NB)]).astype(float)
def oof(tag):
    d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[B.scope_row]
    assert np.allclose(d.y.values, y) and d.pred.notna().all(); return d.pred.values
def phan_ra(pred):
    r = y - pred
    s = pd.DataFrame({"u": B.unit_cv.values, "g": g_code, "r": r}).groupby("u").agg(n=("r", "size"), t=("r", "sum"), q=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    n, t, q, gj = s.n.values.astype(float), s.t.values, s.q.values, s.g.values
    def tinh(c):
        N, J = (c * n).sum(), c.sum(); G = (c * t ** 2 / n).sum(); T = (c * (q - t ** 2 / n)).sum(); S = (c * q).sum(); s2 = T / (N - J); Gs = G - J * s2
        return np.array([Gs / (N * V), (T + J * s2) / (N * V), Gs / S, S / (N * V)])
    return tinh(np.ones(len(s))), np.array([tinh(w[gj]) for w in W])
TEN = ["giữa đơn vị G*/(NV) (= trần cấp đơn vị)", "trong đơn vị (T + J s²)/(NV)", "tỉ lệ phần giữa G*/Σr²", "1 − R² (Σr²/(NV))"]
o6, b6 = phan_ra(oof("v6")); o7, b7 = phan_ra(oof("w4_2b_D_txt"))
q = lambda a: np.percentile(a, [2.5, 97.5])
rows = []
for i, t in enumerate(TEN):
    rows.append(dict(chi_so=t, v6=o6[i], v6_lo=q(b6[:, i])[0], v6_hi=q(b6[:, i])[1], v7=o7[i], v7_lo=q(b7[:, i])[0], v7_hi=q(b7[:, i])[1],
                     hieu=o7[i] - o6[i], hieu_lo=q(b7[:, i] - b6[:, i])[0], hieu_hi=q(b7[:, i] - b6[:, i])[1]))
R = pd.DataFrame(rows); R.to_csv(ROOT / "results/w4/w4_2b_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
for r in R.itertuples():
    say(f"{r.chi_so:42s} v6 {r.v6:.4f} [{r.v6_lo:.4f}; {r.v6_hi:.4f}] | v7 {r.v7:.4f} [{r.v7_lo:.4f}; {r.v7_hi:.4f}] | v7 − v6 {r.hieu:+.4f} [{r.hieu_lo:+.4f}; {r.hieu_hi:+.4f}]")
d_g, d_t = R.hieu[0], R.hieu[1]
say(f"Phần giảm của 1 − R² ({-(d_g + d_t):.4f}): giữa đơn vị {-d_g:.4f} ({d_g / (d_g + d_t):.0%}), trong đơn vị {-d_t:.4f} ({d_t / (d_g + d_t):.0%})")
LOG.close()

# Phân rã sai số giữa/trong đơn vị (G*, định nghĩa T11b, decision_log điểm 195–198) kèm KTC cho HIỆU giữa hai mô hình (decision_log điểm 352).
# Bộ rút mẫu như T11b / w4_2b_phep_thu.py: factorize nhom_don_vi, default_rng(42), integers(0, NG, NG), 1.000 lần; V giữ phương sai toàn mẫu.
import numpy as np, pandas as pd


def phan_ra(bcv, y, preds: dict, base=None, B=1000, seed=42):
    """bcv: các dòng (unit_cv, nhom_don_vi) cùng thứ tự với y. Trả (bảng từng mô hình, bảng hiệu so với base)."""
    y = np.asarray(y, float)
    assert bcv.groupby("unit_cv").nhom_don_vi.nunique().max() == 1, "một unit_cv thuộc nhiều nhóm đơn vị"
    g_code, g_uni = pd.factorize(bcv.nhom_don_vi.values); NG = len(g_uni)
    rng = np.random.default_rng(seed)
    W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(B)]).astype(float)
    Vy = y.var(); out, boot = {}, {}
    for ten, p in preds.items():
        r = y - np.asarray(p)
        dd = pd.DataFrame({"u": bcv.unit_cv.values, "g": g_code, "r": r})
        s = dd.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), q=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
        n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.q.values, s.g.values
        def tinh(c):
            N, J = (c * n_j).sum(), c.sum()
            G = (c * t_j ** 2 / n_j).sum(); T = (c * (q_j - t_j ** 2 / n_j)).sum(); S = (c * q_j).sum()
            s2 = T / (N - J); Gs = G - J * s2
            return np.array([Gs / (N * Vy), (T + J * s2) / (N * Vy), Gs / S]), G, T, S
        o, G, T, S = tinh(np.ones(len(s)))
        assert np.isclose(G + T, (r ** 2).sum(), rtol=1e-10), "G + T ≠ Σr²"
        assert np.isclose(o[0] + o[1], (r ** 2).sum() / ((y - y.mean()) ** 2).sum(), rtol=1e-10)
        out[ten] = o; boot[ten] = np.stack([tinh(w[g_j])[0] for w in W])
    M = pd.DataFrame([dict(mo_hinh=k, giua=v[0], giua_lo=np.percentile(boot[k][:, 0], 2.5), giua_hi=np.percentile(boot[k][:, 0], 97.5),
                           trong=v[1], trong_lo=np.percentile(boot[k][:, 1], 2.5), trong_hi=np.percentile(boot[k][:, 1], 97.5),
                           phan_giua_pct=v[2] * 100) for k, v in out.items()])
    H = None
    if base is not None:
        H = pd.DataFrame([dict(so_sanh=f"{k} − {base}", d_giua=out[k][0] - out[base][0],
                               d_giua_lo=np.percentile(boot[k][:, 0] - boot[base][:, 0], 2.5), d_giua_hi=np.percentile(boot[k][:, 0] - boot[base][:, 0], 97.5),
                               d_trong=out[k][1] - out[base][1],
                               d_trong_lo=np.percentile(boot[k][:, 1] - boot[base][:, 1], 2.5), d_trong_hi=np.percentile(boot[k][:, 1] - boot[base][:, 1], 97.5))
                          for k in preds if k != base])
    return M, H

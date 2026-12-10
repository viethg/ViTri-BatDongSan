# geo_q nhóm F (giá lân cận): đặc trưng cho hàng A từ tin B (phần học), BỎ tin cùng đơn vị (và chính tin đó). Dùng chung cho Q2 và Q3.
# Ngữ cảnh: XY (n×2, UTM), UC (mã đơn vị), DAT (là Đất) của toàn bộ hàng; A, B là chỉ số hàng.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree


class NguCanh:
    def __init__(s, XY, UC, DAT):
        s.XY, s.UC, s.DAT = XY, UC, DAT


def _cap_day_du(C, A, B, r):
    ta, tb = cKDTree(C.XY[A]), cKDTree(C.XY[B])
    L = ta.query_ball_tree(tb, r)
    i = np.repeat(np.arange(len(A)), [len(x) for x in L]); j = np.fromiter((q for x in L for q in x), int, len(i))
    v = np.hypot(*(C.XY[A[i]] - C.XY[B[j]]).T)
    ok = C.UC[A[i]] != C.UC[B[j]]
    return i[ok], j[ok], v[ok]


def f_dac_trung(C, A, B, yB, can, resB=None):
    """Đặc trưng F cho hàng A từ tin B (phần học), bỏ tin cùng đơn vị. can: tập mã ý F cần."""
    out = pd.DataFrame(index=range(len(A)))
    i, j, v = _cap_day_du(C, A, B, 300)
    P = pd.DataFrame({"i": i, "y": yB[j], "v": v, "dat": C.DAT[B[j]], "cung": C.DAT[B[j]] == C.DAT[A[i]]})
    for ma, r in [("F1", 100), ("F2", 200), ("F3", 300)]:
        if ma in can or (ma == "F3" and "F3x" in can):
            g = P[P.v <= r].groupby("i").y
            out[f"{ma}__trung_vi_{r}m"] = g.median().reindex(range(len(A))).values
            out[f"{ma}__so_tin_{r}m"] = g.size().reindex(range(len(A))).fillna(0).values
    if "F4" in can:
        tb = cKDTree(C.XY[B]); dd, jj = tb.query(C.XY[A], k=min(60, len(B)))
        ok = C.UC[B[jj]] != C.UC[A][:, None]
        ok &= np.cumsum(ok, 1) <= 10
        w = np.where(ok, 1 / (dd + 10), 0)
        out["F4__tb_10_gan"] = np.where(w.sum(1) > 0, (w * yB[jj]).sum(1) / np.maximum(w.sum(1), 1e-12), np.nan)
        out["F4__kc_tb_10_gan_m"] = np.where(ok.sum(1) > 0, (dd * ok).sum(1) / np.maximum(ok.sum(1), 1), np.nan)
    if "F5" in can:
        q = P.assign(r=resB[j]).groupby("i").r
        out["F5__du_tb_300m"] = q.mean().reindex(range(len(A))).values
        out["F5__so_tin_300m"] = q.size().reindex(range(len(A))).fillna(0).values
    if "F6" in can:
        out["F6__mat_do_300m"] = P.groupby("i").size().reindex(range(len(A))).fillna(0).values
    if "F7" in can:
        out["F7__ti_le_dat_300m"] = P.groupby("i").dat.mean().reindex(range(len(A))).values
    if "F8" in can:
        g = P[P.cung].groupby("i").y
        out["F8__trung_vi_cung_loai_300m"] = g.median().reindex(range(len(A))).values
        out["F8__so_tin_cung_loai_300m"] = g.size().reindex(range(len(A))).fillna(0).values
    return out



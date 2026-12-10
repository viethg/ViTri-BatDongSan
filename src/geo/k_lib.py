# geo_k: hàm chung — hiệu chỉnh mức cục bộ ở thành phố mới (S4). Giao việc: docs/giao_viec/20261206_geo_k.md;
# ước đoán + luật đọc: decision_log.md điểm 457. Không học lại mô hình: dùng dự đoán thô results/geo/i_oof/{tp}_T{0..3}.parquet.
#   H0: pred + a, a = trung vị phần dư r = y − pred trên tin hiệu chỉnh (= geo_i cách (b)).
#   H1: pred + a + n_q/(n_q + k)·TB_q(e), e = r − a; k = σ̂²_trong/τ̂²_giữa (ANOVA một chiều, mô-men) trên e theo quận, kẹp [1; 200].
#   H2: pred + a + Σ w_i e_i/(Σ w_i + k), w = exp(−d²/(2h²)), d = khoảng cách tâm đơn vị (km); h chọn bỏ-một-ra trong tin hiệu chỉnh.
#       Tin đích không có tọa độ → dùng H1. Tin hiệu chỉnh không có tọa độ → chỉ góp vào a và k.
# Mọi tham số chỉ tính từ tin hiệu chỉnh; chấm trên tin đích không thuộc mẫu hiệu chỉnh.
import sys
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from i_lib import OUT, HUONG, BAC, TEN, N_HC, LAP, chi_so  # noqa: F401
from g_lib import ghi_csv, Log, cho_ram  # noqa: F401

N_LIST = [50, 100, 200, 500, 1000]
LUOI_H = [0.5, 1.0, 2.0, 4.0, 8.0]          # km
K_MIN, K_MAX = 1.0, 200.0
B = 1000
CACH = ["H0", "H1", "H2"]
CS = ["R2", "MdAPE", "PPE10"]


def ape(y, p):
    return np.abs(np.exp(p - y) - 1)


def nap(tp):
    """Dự đoán thô 4 bậc, y, nhóm đơn vị, quận (mã số), tọa độ tâm đơn vị (km). Thứ tự dòng = i_oof."""
    O = {b: pd.read_parquet(OUT + f"i_oof/{tp}_{b}.parquet") for b in BAC}
    ids = O["T0"].id.astype(str).values; y = O["T0"].y.values
    for b in BAC:
        assert (O[b].id.astype(str).values == ids).all() and np.allclose(O[b].y.values, y), f"{tp} {b}: thứ tự/y lệch"
    d = pd.read_parquet(OUT + f"i_dl_{tp}.parquet", columns=["id", "y", "quan"])
    assert (d.id.astype(str).values == ids).all() and np.allclose(d.y.values, y), f"{tp}: i_dl lệch thứ tự"
    if tp == "dn":
        u = pd.read_parquet("data/interim/unit_xy_p1.parquet", columns=["id", "x", "y_utm", "xy_muc_phuong"])
        u["id"] = u.id.astype(str); u = u.set_index("id").loc[ids]
        muc = np.where(u.x.isna().values, "khong", np.where(u.xy_muc_phuong.values == 1, "tam_phuong", "duong"))
    else:
        u = pd.read_parquet(f"data/interim/geo_g/{tp}_tin_xy.parquet", columns=["id", "x", "y_utm", "muc_toa_do"])
        assert (u.id.astype(str).values == ids).all(), f"{tp}: tin_xy lệch thứ tự"
        muc = u.muc_toa_do.fillna("khong").values
    xy = np.c_[u.x.values, u.y_utm.values] / 1000.0
    ok = np.isfinite(xy).all(1)
    qcode, quq = pd.factorize(d.quan.astype(str).values)
    U, inv = np.unique(xy[ok], axis=0, return_inverse=True)
    return dict(tp=tp, ids=ids, y=y, n=len(y), P={b: O[b].pred.values for b in BAC}, nhom=O["T0"].nhom.values,
                quan=d.quan.astype(str).values, qcode=qcode, Q=len(quq), xy=xy, ok=ok, U=U, inv=inv.ravel(), muc=muc)


# ---------- cách rút mẫu hiệu chỉnh ----------
def rut_nn(n, N, lap):
    """Như i3_tong_hop: default_rng(42), lần lượt lap lần choice(n, N, replace=False)."""
    rng = np.random.default_rng(42)
    return [rng.choice(n, N, replace=False) for _ in range(lap)]


def phan_bo(quan, N):
    """Phân bổ N theo tỉ lệ số tin mỗi quận, làm tròn phần dư lớn nhất (bảo toàn tổng)."""
    vc = pd.Series(quan).value_counts().sort_index()
    q = vc.values / vc.values.sum() * N
    base = np.floor(q).astype(int); du = int(N - base.sum())
    order = np.argsort(-(q - base), kind="stable")
    base[order[:du]] += 1
    assert base.sum() == N and (base <= vc.values).all()
    return {str(q): int(m) for q, m in zip(vc.index, base)}


def rut_pt(quan, N, lap):
    pb = phan_bo(quan, N); rng = np.random.default_rng(42)
    idx = {q: np.flatnonzero(quan == q) for q in pb}
    return [np.concatenate([rng.choice(idx[q], m, replace=False) for q, m in pb.items() if m > 0]) for _ in range(lap)], pb


# ---------- tham số ----------
def k_anova(e, g, Q):
    """k = MSW / τ̂², τ̂² = (MSB − MSW)/n0 (ANOVA một chiều, phương pháp mô-men); τ̂² ≤ 0 hoặc < 2 quận → K_MAX; kẹp [1; 200]."""
    cnt = np.bincount(g, minlength=Q).astype(float); s = np.bincount(g, e, Q)
    co = cnt > 0; Qc = int(co.sum()); N = len(e)
    if Qc < 2 or N - Qc <= 0:
        return K_MAX, Qc
    mq = np.zeros(Q); mq[co] = s[co] / cnt[co]
    msw = ((e - mq[g]) ** 2).sum() / (N - Qc)
    msb = (cnt[co] * (mq[co] - e.mean()) ** 2).sum() / (Qc - 1)
    n0 = (N - (cnt[co] ** 2).sum() / N) / (Qc - 1)
    tau2 = (msb - msw) / n0
    if not np.isfinite(tau2) or tau2 <= 0:
        return K_MAX, Qc
    return float(np.clip(msw / tau2, K_MIN, K_MAX)), Qc


def _d2(A, C):
    return np.maximum((A ** 2).sum(1)[:, None] + (C ** 2).sum(1)[None, :] - 2 * A @ C.T, 0.0)


def chon_h(e, xyc, k):
    """Bỏ-một-ra trong tin hiệu chỉnh có tọa độ; tiêu chí trung vị |e_j − ê_{−j}|. Hòa → h lớn hơn (thận trọng)."""
    if len(e) < 3:
        return max(LUOI_H), np.nan
    d2 = _d2(xyc, xyc); best = None
    for h in sorted(LUOI_H, reverse=True):
        w = np.exp(-d2 / (2 * h * h)); np.fill_diagonal(w, 0.0)
        tc = float(np.median(np.abs(e - (w @ e) / (w.sum(1) + k))))
        if best is None or tc < best[0]:
            best = (tc, h)
    return best[1], best[0]


def lam_tron(e, xyc, U, k, h, lo=6000):
    out = np.empty(len(U))
    for i in range(0, len(U), lo):
        w = np.exp(-_d2(U[i:i + lo], xyc) / (2 * h * h))
        out[i:i + lo] = (w @ e) / (w.sum(1) + k)
    return out


def hieu_chinh(D, p, r, cach=("H0", "H1", "H2")):
    """Một lần rút r (chỉ số tin hiệu chỉnh) → {cách: dự đoán đã hiệu chỉnh cho mọi tin}, tham số."""
    y = D["y"]; res = y[r] - p[r]; a = float(np.median(res)); e = res - a
    out, ts = {}, dict(a=a)
    if "H0" in cach:
        out["H0"] = p + a
    if "H1" in cach or "H2" in cach:
        g = D["qcode"][r]; k, Qc = k_anova(e, g, D["Q"])
        cnt = np.bincount(g, minlength=D["Q"]).astype(float); s = np.bincount(g, e, D["Q"])
        wq = np.zeros(D["Q"]); co = cnt > 0; wq[co] = cnt[co] / (cnt[co] + k) * (s[co] / cnt[co])
        adj1 = a + wq[D["qcode"]]
        ts.update(k=k, Q_hc=Qc, ti_le_dich_quan_trong=float((~co[D["qcode"]]).mean()))
        out["H1"] = p + adj1
        if "H2" in cach:
            okc = D["ok"][r]; ec, xyc = e[okc], D["xy"][r][okc]
            h, tc = chon_h(ec, xyc, k)
            adj2 = adj1.copy()
            if len(ec) > 0:
                adj2[D["ok"]] = a + lam_tron(ec, xyc, D["U"], k, h)[D["inv"]]
            ts.update(h=h, tieu_chi_h=tc, n_hc_co_toa_do=int(okc.sum()))
            out["H2"] = p + adj2
    return out, ts


# ---------- chấm ----------
def cham(D, pm, mk, cl, W):
    """Chỉ số điểm trên mặt nạ mk + bootstrap (R², MdAPE, PPE10) theo nhóm đơn vị với trọng số W (B × số nhóm)."""
    import d_lib as DL
    y = D["y"]; c = chi_so(y[mk], pm[mk]); a = ape(y, pm)
    bR2 = DL.r2_boot(y[mk], pm[mk], cl[mk], W)
    bMd = DL.tv_boot(a, cl, W, mk) * 100
    bP = DL.tb_boot((a <= 0.10).astype(float), cl, W, mk) * 100
    return np.array([c["R2"], c["MdAPE"], c["PPE10"]]), np.stack([bR2, bMd, bP]).astype(np.float32)


def p_boot(b):
    return float(min(1.0, 2 * min((b >= 0).mean(), (b <= 0).mean())))


def holm(p):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p); adj = np.empty(m); run = 0.0
    for i, j in enumerate(o):
        run = max(run, min(1.0, (m - i) * p[j])); adj[j] = run
    return adj

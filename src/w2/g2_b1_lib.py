# Thế hệ 2, B1 (khoảng dự đoán): hàm thuần dùng chung cho src/w2/g2_b1_xem_nhanh.py, g2_b1_sai_so_trong.py, g2_b1_khoang.py.
# Đặc tả: docs/w2/specs/B1_khoang_du_doan.md (mục 3, 4, 7). Quy ước: docs/w2/specs/00_quy_uoc_chung.md.
# File này KHÔNG đọc dữ liệu thật. Chạy `python src/w2/g2_b1_lib.py --kiem`: chạy các phép thử của đặc tả B1 mục 7 trên dữ liệu giả,
# cộng vài phép kiểm code (bootstrap, trung vị có trọng số, mật độ Z2 so với cách đếm vét cạn), in đạt / không đạt.
import sys, math
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

SEED = 42
MUC = {90: 0.10, 80: 0.20}                     # mức cam kết (%) -> α
COT_CAM = ["gia_m2_bien", "n_nhom", "y", "price_vnd", "ppm"]   # cột bị cấm làm đầu vào của mô hình độ khó (đặc tả mục 4, bước 2)
Z1 = ["loai", "la_dat", "ln_area", "gia_doan", "so_o_trong", "nhieu_so_m2", "nghi_duong_rong", "mat_tien_goc_sau_lt3", "so_lan_dang"]
Z2 = ["n_300m", "n_1km", "kc_gan_nhat_m", "do_phan_tan_1km", "n_cung_phuong", "xy_muc_phuong", "chieu_dai_don_vi_m"]
for _z in (Z1, Z1 + Z2):
    assert not set(_z) & set(COT_CAM), "đầu vào mô hình độ khó chứa cột tính từ giá của chính tin"
DK_PARAMS = dict(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=50, subsample=0.8, subsample_freq=1,
                 colsample_bytree=0.8, random_state=SEED, n_jobs=8, verbose=-1)   # mô hình độ khó (đặc tả mục 4, bước 3.2)


# ---------------- nhật ký, định dạng số ----------------
class Log:
    """In ra màn hình và ghi file cùng lúc (như hàm say của src/w2/g2_do_re.py)."""
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        print(s, flush=True); print(s, file=self.f, flush=True)


def vn(x, k=4):
    """Số kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "trống"
    return f"{x:,.{k}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def so(n):
    """Số nguyên kiểu Việt Nam: dấu chấm hàng nghìn."""
    return f"{int(n):,}".replace(",", ".")


def pct(x, k=1):
    return vn(100 * x, k) + "%"


# ---------------- phân vị hiệu chuẩn, điểm Winkler, chỉ số khoảng ----------------
def phan_vi(e, alpha):
    """Hai phân vị có hiệu chỉnh mẫu hữu hạn (đặc tả mục 4, bước 3.6). Xếp e tăng dần, n = số phần tử:
    q_trên = phần tử thứ min(n, ⌈(n + 1)(1 − α/2)⌉); q_dưới = phần tử thứ max(1, ⌊(n + 1)(α/2)⌋) (đánh số từ 1).
    Trừ/cộng 1e-9 trước khi làm tròn để tích số thực như 100 × 0,95 không lệch một bậc vì sai số dấu phẩy động."""
    e = np.sort(np.asarray(e, float))
    assert not np.isnan(e).any()
    n = len(e)
    k_tren = min(n, math.ceil((n + 1) * (1 - alpha / 2) - 1e-9))
    k_duoi = max(1, math.floor((n + 1) * (alpha / 2) + 1e-9))
    return e[k_duoi - 1], e[k_tren - 1]


def winkler(L, U, y, alpha):
    """Điểm Winkler (thang ln): (U − L) + (2/α)·max(L − y, 0) + (2/α)·max(y − U, 0)."""
    L, U, y = (np.asarray(v, float) for v in (L, U, y))
    return (U - L) + (2 / alpha) * np.maximum(L - y, 0) + (2 / alpha) * np.maximum(y - U, 0)


def chi_so(y, L, U, alpha):
    """Độ phủ, hụt dưới (y < L), hụt trên (y > U), điểm Winkler trung bình."""
    y, L, U = (np.asarray(v, float) for v in (y, L, U))
    return dict(phu=float(((L <= y) & (y <= U)).mean()), hut_duoi=float((y < L).mean()), hut_tren=float((y > U).mean()),
                winkler=float(winkler(L, U, y, alpha).mean()))


def do_rong_pct(q_duoi, q_tren, s):
    """Độ rộng tính bằng % giá đoán: (exp(q_trên·s) − exp(q_dưới·s)) × 100 (đặc tả mục 4, bước 4)."""
    s = np.asarray(s, float)
    return (np.exp(q_tren * s) - np.exp(q_duoi * s)) * 100


def ape(y, yhat):
    """|giá đoán − giá thật| / giá thật (MdAPE = trung vị × 100), như eval_lib.metrics."""
    return np.abs(np.exp(np.asarray(yhat) - np.asarray(y)) - 1)


# ---------------- bootstrap theo nhóm đơn vị ----------------
def ma_tran_bs(nhom, B=1000, seed=SEED):
    """Mã nhóm của từng tin và ma trận W (B × số nhóm): số lần mỗi nhóm được rút. Cách dựng như src/w2/g2_do_re.py."""
    g, uni = pd.factorize(np.asarray(nhom))
    NG = len(uni)
    rng = np.random.default_rng(seed)
    W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(B)]).astype(float)
    return g, W


def bs_tb(v, g, W, mask=None):
    """Trung bình của v (trên các tin có mask) ở từng lần bootstrap: Σ w·tổng nhóm / Σ w·số tin nhóm."""
    v = np.asarray(v, float)
    m = np.ones(len(v), bool) if mask is None else np.asarray(mask, bool)
    NG = W.shape[1]
    S = np.bincount(g[m], weights=v[m], minlength=NG)
    N = np.bincount(g[m], minlength=NG).astype(float)
    return (W @ S) / (W @ N)


def trung_vi_trong_so(v_sorted, w):
    """Trung vị có trọng số; v_sorted tăng dần, w là trọng số theo cùng thứ tự (mảng 1 chiều).
    Với trọng số nguyên, ra đúng như np.median trên mẫu đã nhân bản (trung bình hai phần tử giữa khi tổng chẵn)."""
    cw = np.cumsum(w)
    half = cw[-1] / 2
    i = np.searchsorted(cw, half, "left")
    j = min(np.searchsorted(cw, half, "right"), len(cw) - 1)
    while j < len(cw) - 1 and w[j] == 0:          # bỏ qua phần tử có trọng số 0 (không được rút)
        j += 1
    return (v_sorted[i] + v_sorted[j]) / 2 if cw[i] == half else v_sorted[i]


def bs_trung_vi(v, g, W, mask=None):
    """Trung vị của v ở từng lần bootstrap (trọng số tin = số lần nhóm của nó được rút)."""
    v = np.asarray(v, float)
    m = np.ones(len(v), bool) if mask is None else np.asarray(mask, bool)
    vv, gg = v[m], g[m]
    o = np.argsort(vv, kind="stable")
    vs, gs = vv[o], gg[o]
    return np.array([trung_vi_trong_so(vs, W[b, gs]) for b in range(W.shape[0])])


def ci(a):
    lo, hi = np.percentile(a, [2.5, 97.5])
    return float(lo), float(hi)


# ---------------- đường tự định giá ----------------
TI_LE_TU_DINH_GIA = [0.25, 0.50, 0.75, 1.00]


def tu_dinh_gia(s, a, fracs=TI_LE_TU_DINH_GIA, w=None):
    """Xếp tin theo độ khó s tăng dần (thứ tự ổn định); MdAPE (%) của phần f tin dễ nhất, với mỗi f.
    Phần f = các tin có trọng số tích lũy (theo thứ tự s) ≤ f × tổng trọng số; w = None nghĩa là trọng số 1
    (khi đó phần f gồm ⌊f·n⌋ tin đầu). a: sai số tương đối (ape)."""
    s, a = np.asarray(s, float), np.asarray(a, float)
    w = np.ones(len(s)) if w is None else np.asarray(w, float)
    o_s = np.argsort(s, kind="stable")
    cw = np.empty(len(s)); cw[o_s] = np.cumsum(w[o_s])
    o_a = np.argsort(a, kind="stable")
    out = []
    for f in fracs:
        chon = cw <= f * cw[o_s[-1]] + 1e-9
        out.append(100 * trung_vi_trong_so(a[o_a], (w * chon)[o_a]))
    return np.array(out)


def bs_tu_dinh_gia(s, a, g, W, fracs=TI_LE_TU_DINH_GIA):
    return np.stack([tu_dinh_gia(s, a, fracs, W[b, g]) for b in range(W.shape[0])])


# ---------------- đầu vào của mô hình độ khó ----------------
def so_o_trong(df):
    """Số ô thiếu trong 5 cột số hợp nhất, cộng 1 nếu hướng nhà là "thieu" (0–6)."""
    cols = ["frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count"]
    return df[cols].isna().sum(axis=1).values + (df["huong"].values == "thieu").astype(int)


def dem_lan_dang(raw_row_giu, nd, nd_giu_map, do_dai_toi_thieu=50):
    """Số lần đăng theo mô tả cho từng tin được giữ.
    raw_row_giu, nd: hai mảng cùng độ dài, mỗi phần tử là một tin gốc của nhóm trùng (tin được giữ của nó, mô tả đã chuẩn hóa).
    nd_giu_map: dict tin được giữ -> mô tả chuẩn hóa của chính nó. Đếm tin gốc có mô tả giống hệt tin được giữ (tính cả nó);
    mô tả của tin được giữ ngắn hơn do_dai_toi_thieu ký tự thì gán 1. Trả Series theo raw_row_giu."""
    d = pd.DataFrame({"g": raw_row_giu, "nd": nd})
    d["giong"] = d.nd.values == d.g.map(nd_giu_map).values
    c = d.groupby("g").giong.sum()
    ngan = c.index.map(lambda k: len(nd_giu_map[k]) < do_dai_toi_thieu)
    c[np.asarray(ngan)] = 1
    return c.astype(int)


def mat_do(q_xy, q_flag, q_phuong, r_xy, r_flag, r_phuong, r_y, he_so):
    """Z2 (đặc tả mục 4, bước 2) cho các tin truy vấn q, so với tập tham chiếu R (các mảng r_*).
    Đếm theo bán kính chỉ dùng tin của R có xy_muc_phuong == 0; tin truy vấn có xy_muc_phuong == 1 để trống 4 cột đầu.
    he_so = |T_k| / |R|: nhân cho ba cột đếm. Gộp tin theo tọa độ duy nhất cho nhanh (tọa độ là của đơn vị)."""
    q_xy, r_xy = np.asarray(q_xy, float), np.asarray(r_xy, float)
    q_flag, r_flag, r_y = np.asarray(q_flag), np.asarray(r_flag), np.asarray(r_y, float)
    nq = len(q_xy)
    out = {c: np.full(nq, np.nan) for c in ["n_300m", "n_1km", "kc_gan_nhat_m", "do_phan_tan_1km"]}
    # gộp R (mức đường) theo tọa độ: số tin, tổng y, tổng y²
    rm = r_flag == 0
    ru, rinv = np.unique(r_xy[rm], axis=0, return_inverse=True)
    rinv = rinv.ravel()
    cnt = np.bincount(rinv, minlength=len(ru)).astype(float)
    s1 = np.bincount(rinv, weights=r_y[rm], minlength=len(ru))
    s2 = np.bincount(rinv, weights=r_y[rm] ** 2, minlength=len(ru))
    qm = q_flag == 0
    if qm.any():
        qu, qinv = np.unique(q_xy[qm], axis=0, return_inverse=True)
        qinv = qinv.ravel()
        tq, tr = cKDTree(qu), cKDTree(ru)
        p = tq.sparse_distance_matrix(tr, 1000.0, output_type="ndarray")      # gồm cả cặp khoảng cách 0
        i, j, d = p["i"], p["j"], p["v"]
        n300 = np.bincount(i, weights=cnt[j] * (d <= 300.0), minlength=len(qu))
        n1k = np.bincount(i, weights=cnt[j], minlength=len(qu))
        a1 = np.bincount(i, weights=s1[j], minlength=len(qu))
        a2 = np.bincount(i, weights=s2[j], minlength=len(qu))
        with np.errstate(invalid="ignore", divide="ignore"):
            sd = np.sqrt(np.maximum(a2 - a1 ** 2 / n1k, 0) / (n1k - 1))         # độ lệch chuẩn mẫu (ddof = 1)
        sd[n1k < 5] = np.nan
        kc, _ = tr.query(qu, k=1)
        out["n_300m"][qm] = n300[qinv] * he_so
        out["n_1km"][qm] = n1k[qinv] * he_so
        out["kc_gan_nhat_m"][qm] = kc[qinv]
        out["do_phan_tan_1km"][qm] = sd[qinv]
    cp = pd.Series(np.asarray(r_phuong)).value_counts()
    out["n_cung_phuong"] = pd.Series(np.asarray(q_phuong)).map(cp).fillna(0).values * he_so
    return pd.DataFrame(out)


# ======================================= phép thử (--kiem) =======================================
def _du_lieu_gia(seed=SEED, so_dv=400, moi_dv=20):
    """Đặc tả mục 7: y = u + ε; u ~ N(0; 0,2²) theo đơn vị; ε = 0,25 × (X − 1), X ~ mũ(1) (lệch phải)."""
    rng = np.random.default_rng(seed)
    dv = np.repeat(np.arange(so_dv), moi_dv)
    u = rng.normal(0, 0.2, so_dv)
    y = u[dv] + 0.25 * (rng.exponential(1.0, len(dv)) - 1)
    return dv, y, rng


def _doan(y_tr, dv_tr, dv_te):
    """'Mô hình' giả: trung bình y của đơn vị trong tập học; đơn vị chưa có thì trung bình chung."""
    m = pd.Series(y_tr).groupby(dv_tr).mean()
    return pd.Series(dv_te).map(m).fillna(y_tr.mean()).values


def _mo_phong(alpha=0.10, seed=SEED):
    """Làm đúng quy trình B1 trên dữ liệu giả: 5 fold ngoài theo đơn vị; trong mỗi tập học, 4 fold trong theo đơn vị (r_nhom)
    hoặc chia ngẫu nhiên từng tin (r_thuong); tin kiểm tra thuộc đơn vị mới. Trả y, giá đoán, và khoảng của ba cách."""
    dv, y, rng = _du_lieu_gia(seed)
    fo = rng.permutation(np.arange(dv.max() + 1) % 5)[dv]                    # fold ngoài theo đơn vị
    Y, LU = [], {k: [] for k in ["nhom", "thuong", "doi_xung"]}
    for k in range(5):
        tr, te = np.flatnonzero(fo != k), np.flatnonzero(fo == k)
        yh_te = _doan(y[tr], dv[tr], dv[te])
        # r_nhom: fold trong theo đơn vị
        fi_dv = rng.permutation(np.unique(dv[tr]).size) % 4
        fi = pd.Series(fi_dv, index=np.unique(dv[tr])).loc[dv[tr]].values
        r_nhom = np.empty(len(tr))
        for j in range(4):
            a, b = fi != j, fi == j
            assert not set(dv[tr][a]) & set(dv[tr][b])
            r_nhom[b] = y[tr][b] - _doan(y[tr][a], dv[tr][a], dv[tr][b])
        # r_thuong: fold trong ngẫu nhiên theo tin
        ft = rng.permutation(len(tr)) % 4
        r_th = np.empty(len(tr))
        for j in range(4):
            a, b = ft != j, ft == j
            r_th[b] = y[tr][b] - _doan(y[tr][a], dv[tr][a], dv[tr][b])
        for ten, r in [("nhom", r_nhom), ("thuong", r_th)]:
            ql, qh = phan_vi(r, alpha)
            LU[ten].append((yh_te + ql, yh_te + qh))
        # khoảng đối xứng ± phân vị (1 − α) của |r_nhom| (chỉ để chứng minh phép thử hai phía có sức phát hiện)
        n = len(r_nhom)
        q = np.sort(np.abs(r_nhom))[min(n, math.ceil((n + 1) * (1 - alpha) - 1e-9)) - 1]
        LU["doi_xung"].append((yh_te - q, yh_te + q))
        Y.append(y[te])
    y_all = np.concatenate(Y)
    return y_all, {t: (np.concatenate([a for a, _ in v]), np.concatenate([b for _, b in v])) for t, v in LU.items()}


def kiem():
    ok_all = []

    def bao(ten, ok, chi_tiet):
        ok_all.append(bool(ok))
        print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {ten}: {chi_tiet}", flush=True)

    # 1. hàm phân vị
    ql, qh = phan_vi(np.arange(1, 100), 0.10)
    bao("Phân vị, e = 1…99, α = 0,10", ql == 5 and qh == 95, f"q_dưới = {ql:g}, q_trên = {qh:g} (phải 5 và 95)")
    ql8, qh8 = phan_vi(np.arange(1, 100), 0.20)
    bao("Phân vị, e = 1…99, α = 0,20 (kiểm code thêm)", ql8 == 10 and qh8 == 90, f"q_dưới = {ql8:g}, q_trên = {qh8:g} (phải 10 và 90)")
    ql1, qh1 = phan_vi(np.arange(1, 6), 0.10)
    bao("Phân vị, n = 5 nhỏ, bị chặn ở hai đầu (kiểm code thêm)", ql1 == 1 and qh1 == 5, f"q_dưới = {ql1:g}, q_trên = {qh1:g} (phải 1 và 5)")

    # 2. điểm Winkler, ba trường hợp tính tay: L = 0, U = 1, α = 0,1 → 2/α = 20
    w = winkler([0, 0, 0], [1, 1, 1], [0.5, -0.2, 1.3], 0.10)
    tay = np.array([1.0, 1.0 + 20 * 0.2, 1.0 + 20 * 0.3])                    # 1; 5; 7
    bao("Điểm Winkler, 3 trường hợp tính tay", np.max(np.abs(w - tay)) < 1e-12,
        f"trong khoảng {w[0]:.12g} (tay 1), dưới L {w[1]:.12g} (tay 5), trên U {w[2]:.12g} (tay 7); lệch lớn nhất {np.max(np.abs(w - tay)):.1e}")

    # 3–6. mô phỏng
    y, LU = _mo_phong()
    cn = chi_so(y, *LU["nhom"], 0.10)
    ct = chi_so(y, *LU["thuong"], 0.10)
    cd = chi_so(y, *LU["doi_xung"], 0.10)
    bao("Hiệu chuẩn theo nhóm, mức 90%, kiểm trên đơn vị mới", 0.88 <= cn["phu"] <= 0.92, f"độ phủ {pct(cn['phu'], 2)} (phải trong [88%; 92%]); n {so(len(y))} tin, 400 đơn vị")
    bao("Hiệu chuẩn thông thường, kiểm trên đơn vị mới", ct["phu"] < 0.86, f"độ phủ {pct(ct['phu'], 2)} (phải dưới 86%)")
    bao("Hụt hai phía của hiệu chuẩn theo nhóm", 0.035 <= cn["hut_duoi"] <= 0.065 and 0.035 <= cn["hut_tren"] <= 0.065,
        f"hụt dưới {pct(cn['hut_duoi'], 2)}, hụt trên {pct(cn['hut_tren'], 2)} (mỗi phía phải trong [3,5%; 6,5%])")
    lech_dx = abs(cd["hut_duoi"] - cd["hut_tren"])
    lech_nh = abs(cn["hut_duoi"] - cn["hut_tren"])
    bao("Khoảng đối xứng ± phân vị |e|: hai phía hụt lệch nhau rõ", lech_dx >= 0.02 and lech_dx > 2 * lech_nh,
        f"hụt dưới {pct(cd['hut_duoi'], 2)}, hụt trên {pct(cd['hut_tren'], 2)}, chênh {vn(100 * lech_dx, 2)} điểm "
        f"(ngưỡng đặt khi viết phép thử: ≥ 2 điểm và > 2 lần chênh của khoảng theo nhóm, {vn(100 * lech_nh, 2)} điểm); độ phủ {pct(cd['phu'], 2)}")

    # 7. kiểm code thêm: bootstrap theo nhóm và trung vị có trọng số
    rng = np.random.default_rng(1)
    v = rng.normal(size=501); grp = rng.integers(0, 60, 501)
    g, W = ma_tran_bs(grp, B=20, seed=3)
    tb = bs_tb(v, g, W)
    tv = bs_trung_vi(v, g, W)
    ok_tb, ok_tv = True, True
    for b in range(20):
        rep = np.concatenate([v[g == k].repeat(1) for k in range(W.shape[1]) for _ in range(int(W[b, k]))])
        ok_tb &= abs(rep.mean() - tb[b]) < 1e-12
        ok_tv &= abs(np.median(rep) - tv[b]) < 1e-12
    bao("Bootstrap theo nhóm (trung bình, trung vị) so với nhân bản mẫu thật (kiểm code thêm)", ok_tb and ok_tv, f"20 lần rút, trung bình {ok_tb}, trung vị {ok_tv}")
    a_ = rng.exponential(size=200); s_ = rng.normal(size=200)
    o = np.argsort(s_, kind="stable")
    tay_td = [100 * np.median(a_[o[: int(f * 200)]]) for f in TI_LE_TU_DINH_GIA]
    bao("Đường tự định giá so với cách tính trực tiếp (kiểm code thêm)", np.allclose(tu_dinh_gia(s_, a_), tay_td, atol=1e-12),
        f"{[round(x, 4) for x in tu_dinh_gia(s_, a_)]} so với {[round(x, 4) for x in tay_td]}")

    # 8. kiểm code thêm: mật độ Z2 so với đếm vét cạn
    rng = np.random.default_rng(2)
    pts = rng.uniform(0, 4000, (40, 2))                                      # 40 "đơn vị"
    r_i = rng.integers(0, 40, 600); q_i = rng.integers(0, 40, 150)
    r_xy, q_xy = pts[r_i], pts[q_i] + rng.choice([0, 1], (150, 1)) * rng.uniform(-200, 200, (150, 2))
    r_fl, q_fl = rng.choice([0, 1], 600, p=[.8, .2]), rng.choice([0, 1], 150, p=[.8, .2])
    r_ph, q_ph = rng.choice(list("abcd"), 600), rng.choice(list("abcde"), 150)
    r_y = rng.normal(size=600)
    z = mat_do(q_xy, q_fl, q_ph, r_xy, r_fl, r_ph, r_y, he_so=1.5)
    ok = True
    for t in range(150):
        dd = np.hypot(*(r_xy[r_fl == 0] - q_xy[t]).T)
        yy = r_y[r_fl == 0][dd <= 1000]
        mong = dict(n_300m=1.5 * (dd <= 300).sum(), n_1km=1.5 * (dd <= 1000).sum(), kc_gan_nhat_m=dd.min(),
                    do_phan_tan_1km=yy.std(ddof=1) if len(yy) >= 5 else np.nan, n_cung_phuong=1.5 * (r_ph == q_ph[t]).sum())
        if q_fl[t] == 1:
            mong.update(n_300m=np.nan, n_1km=np.nan, kc_gan_nhat_m=np.nan, do_phan_tan_1km=np.nan)
        for c, m in mong.items():
            ok &= (np.isnan(m) and np.isnan(z[c].iloc[t])) or abs(m - z[c].iloc[t]) < 1e-8
    bao("Mật độ Z2 so với đếm vét cạn, 150 tin truy vấn (kiểm code thêm)", ok, "5 cột, gồm tin chỉ biết phường và phường không có trong R")

    # 9. kiểm code thêm: số lần đăng theo mô tả
    nd_map = {10: "a" * 60, 20: "b" * 10, 30: "c" * 60}
    c = dem_lan_dang(np.array([10, 10, 10, 20, 20, 30]), np.array(["a" * 60, "a" * 60, "x" * 60, "b" * 10, "b" * 10, "c" * 60]), nd_map)
    bao("Số lần đăng theo mô tả (kiểm code thêm)", c.to_dict() == {10: 2, 20: 1, 30: 1}, f"{c.to_dict()} (phải {{10: 2, 20: 1, 30: 1}})")

    print(f"\nTổng: {sum(ok_all)}/{len(ok_all)} phép thử đạt.")
    return all(ok_all)


if __name__ == "__main__":
    if "--kiem" in sys.argv:
        sys.exit(0 if kiem() else 1)
    print("Thư viện; chạy với --kiem để chạy phép thử.")

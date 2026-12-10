"""Thư viện đo đợt 1 (w5): nạp mẫu một phần, mô hình cấp căn có FE dự án, bootstrap theo khu, nhóm B hai bước, L0.
Cách đo chép từ src/w5/c1a_kham_pha_dot1.py (Bước 1a) — giữ nguyên công thức; thêm đặc trưng đọc từ mô tả theo Bước 1c.
Dùng chung cho c1c_kham_pha.py (khám phá) và c1d_kiem_chung_dot1.py (kiểm chứng). Import không có tác dụng phụ.
"""
import hashlib, re
from pathlib import Path
import numpy as np, pandas as pd

F_IN, MD5_IN = Path("data/processed/w5/df_cc_b0b.parquet"), "a938b43155983dedacefe74d69b996a4"
F_RX, MD5_RX = Path("data/processed/w5/dac_diem_regex.parquet"), "ca9bb89a2267b4b5fe2590a587212988"
F_VT = Path("results/w5/c1a_vi_tri_du_an.csv")
HUONG8 = ["Đông", "Tây", "Nam", "Bắc", "Đông Nam", "Đông Bắc", "Tây Nam", "Tây Bắc"]
NH = [h for h in HUONG8 if h != "Đông Nam"] + ["không ghi"]      # biến hướng, mốc Đông Nam
TINH = ["Hà Nội", "Hồ Chí Minh"]
MO_HINH_DEEPSEEK = ["deepseek-flash", "deepseek/deepseek-v4.1-flash-1017"]

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

# ---------------- nạp mẫu ----------------
def nap_mau(phan, f_llm, md5_llm, nguon_goc="regex", nguon_view="llm"):
    """Mẫu cấp tin của MỘT phần (kham_pha / kiem_chung), chỉ tin có dự án. Đọc df_cc_b0b bằng bộ lọc pyarrow theo phần.
    Đặc trưng (Bước 1c): tang_so = LLM (ernie hoặc DeepSeek); tang_nhom = chỉ DeepSeek (ernie → 'thieu_ernie'); can_goc, view_dep theo nguồn;
    nhieu_can = cờ LLM (tin không gửi LLM = 0)."""
    import pyarrow.parquet as pq
    assert phan in ("kham_pha", "kiem_chung")
    assert md5(F_IN) == MD5_IN and md5(F_RX) == MD5_RX and md5(f_llm) == md5_llm
    cols = ["id", "tinh", "phan", "du_an", "khu", "nhom_chia", "y", "area", "bedroom_count", "balcony_direction", "quang_cao", "thang"]
    A = pq.read_table(F_IN, columns=cols, filters=[("phan", "==", phan)]).to_pandas()
    assert (A.phan == phan).all()
    S = A[A.du_an != ""].reset_index(drop=True); del A
    S["id"] = S.id.astype(str)
    RX = pd.read_parquet(F_RX, columns=["id", "do_dai_mo_ta", "so_uu_diem", "view", "can_goc"]); RX["id"] = RX.id.astype(str)
    RX = RX.rename(columns={"view": "view_rx", "can_goc": "can_goc_rx"})
    S = S.merge(RX, on="id", how="left", validate="one_to_one"); assert S.so_uu_diem.notna().all()
    L = pd.read_parquet(f_llm); L["id"] = L.id.astype(str); L = L[L.phan == phan]
    L = L[["id", "tang_so", "tang_nhom", "view", "can_goc", "nhieu_can", "mo_hinh"]].rename(
        columns={c: c + "_llm" for c in ["tang_so", "tang_nhom", "view", "can_goc", "nhieu_can"]})
    S = S.merge(L, on="id", how="left", validate="one_to_one")
    VT = pd.read_csv(F_VT, encoding="utf-8-sig", keep_default_na=False, na_values=[""])
    S = S.merge(VT[["tinh", "du_an", "quan_chinh", "phuong_chinh"]], on=["tinh", "du_an"], how="left", validate="many_to_one"); assert S.quan_chinh.notna().all()
    # đặc trưng mô tả
    S["da_doc_llm"] = S.mo_hinh.notna().astype(int)
    S["la_deepseek"] = S.mo_hinh.isin(MO_HINH_DEEPSEEK).astype(int)   # DeepSeek gọi thẳng hoặc qua OpenRouter (điểm 433)
    S["nhieu_can"] = (S.nhieu_can_llm == "co").astype(int)
    S["tang_so"] = S.tang_so_llm
    S["tang_nhom"] = np.where(S.la_deepseek == 1, S.tang_nhom_llm.fillna("khong_ro"), np.where(S.da_doc_llm == 1, "thieu_ernie", "khong_ro"))
    S["can_goc"] = ((S.can_goc_rx == "co") if nguon_goc == "regex" else (S.can_goc_llm == "co")).astype(int)
    S["view_dep_rx"] = S.view_rx.isin(["mat_nuoc", "cong_vien"]).astype(int)
    S["view_dep_llm"] = S.view_llm.isin(["mat_nuoc", "cong_vien"]).astype(int)
    S["view_dep"] = S["view_dep_" + ("rx" if nguon_view == "regex" else "llm")]
    # biến kiểm soát (như 1a)
    S["dv"] = S.tinh + "|" + S.du_an
    S["k"] = pd.factorize(S.nhom_chia)[0]
    S["dt_nhom"] = S.groupby("tinh").area.transform(lambda a: pd.qcut(a, 5, labels=False, duplicates="drop")).astype(int)
    pn = S.bedroom_count
    S["pn"] = np.where(pn.isna() | (pn <= 0), "thieu", np.where(pn >= 4, "4+", pn.fillna(0).astype(int).astype(str)))
    S["huong"] = S.balcony_direction.fillna("").map(lambda x: re.sub(r"\s*-\s*", " ", x).strip()).replace("", "không ghi")
    assert set(S.huong) <= set(HUONG8 + ["không ghi"]), set(S.huong)
    S["log_mt"] = np.log1p(S.do_dai_mo_ta)
    return S

def nap_vt():
    return pd.read_csv(F_VT, encoding="utf-8-sig", keep_default_na=False, na_values=[""])

# ---------------- hồi quy ----------------
def fe_ols(y, X, g, w, G):
    """y ~ X + FE(g), trọng số w (đếm bootstrap). Trả (beta, alpha[G], tổng trọng số theo g). (y hệt c1a)"""
    sw = np.bincount(g, weights=w, minlength=G)
    ok = sw > 0
    my = np.bincount(g, weights=w * y, minlength=G); my[ok] /= sw[ok]
    MX = np.column_stack([np.bincount(g, weights=w * X[:, j], minlength=G) for j in range(X.shape[1])]); MX[ok] /= sw[ok, None]
    yt, Xt = y - my[g], X - MX[g]
    r = np.sqrt(w)
    beta = np.linalg.lstsq(Xt * r[:, None], yt * r, rcond=None)[0]
    alpha = np.full(G, np.nan); alpha[ok] = my[ok] - MX[ok] @ beta
    return beta, alpha, sw

def wls(y, X, w):
    r = np.sqrt(w); m = w > 0
    return np.linalg.lstsq(X[m] * r[m, None], y[m] * r[m], rcond=None)[0]

def X_co_ban(D):
    """Kiểm soát của 1a: tỉnh × tháng, diện tích ngũ phân vị (theo tỉnh), phòng ngủ (mốc 2), quảng cáo, log(1 + độ dài mô tả), số ưu điểm."""
    cols, names = [], []
    for t in sorted(D.tinh.unique()):
        ths = sorted(D.thang[D.tinh == t].unique())
        for th in ths[1:]: cols.append(((D.tinh == t) & (D.thang == th)).values.astype(float)); names.append(f"thang:{t}:{th}")
    for b in range(1, 5): cols.append((D.dt_nhom == b).values.astype(float)); names.append(f"dt_q{b + 1}")
    for c in ["1", "3", "4+", "thieu"]: cols.append((D.pn == c).values.astype(float)); names.append(f"pn:{c}")
    cols += [D.quang_cao.values.astype(float), D.log_mt.values, D.so_uu_diem.values.astype(float)]; names += ["quang_cao", "log_mo_ta", "so_uu_diem"]
    return np.column_stack(cols), names

def X_huong(D):
    return np.column_stack([(D.huong == h).values.astype(float) for h in NH]), list(NH)

def a3_tuong_phan(bh, D, w):
    """Tương phản (Tây + Tây Nam) so với (Đông Nam + Nam), trung bình có trọng số số tin (như 1a)."""
    b = dict(zip(NH, bh)); b["Đông Nam"] = 0.0
    n = {h: w[(D.huong == h).values].sum() for h in HUONG8}
    tay = (n["Tây"] * b["Tây"] + n["Tây Nam"] * b["Tây Nam"]) / max(n["Tây"] + n["Tây Nam"], 1e-9)
    dong = (n["Nam"] * b["Nam"]) / max(n["Nam"] + n["Đông Nam"], 1e-9)
    return tay - dong

# ---------------- bootstrap theo khu, phân tầng theo tỉnh ----------------
class TrongSo:
    """W[b] hoặc W[b, mặt nạ]; b = 0 là mẫu gốc. Lấy mẫu lại khu (nhom_chia) trong từng tỉnh, seed cố định (như 1a)."""
    def __init__(self, S, nb, seed):
        rng = np.random.default_rng(seed); self.n = len(S); self.CNT = []
        k_tinh = S.groupby("k").tinh.first(); self.so_khu = {t: int((k_tinh == t).sum()) for t in TINH}
        for t in TINH:
            ks = k_tinh.index[k_tinh == t].values
            if len(ks) == 0: continue
            cnt = rng.multinomial(len(ks), np.ones(len(ks)) / len(ks), size=nb).astype(np.float32)
            mapk = np.full(S.k.max() + 1, -1); mapk[ks] = np.arange(len(ks))
            msk = (S.tinh == t).values
            self.CNT.append((msk, mapk[S.k.values[msk]], cnt))
    def __getitem__(self, key):
        b, sl = key if isinstance(key, tuple) else (key, slice(None))
        w = np.ones(self.n)
        if b > 0:
            for msk, ik, cnt in self.CNT: w[msk] = cnt[b - 1, ik]
        return w[sl]

def chay_mo_hinh(S, W, nb, msk, them, co_huong=False, ham_them=None):
    """Ước mô hình cấp căn trên tin msk: kiểm soát 1a + FE dự án + các cột `them` (dict tên → mảng cả mẫu) [+ hướng].
    Trả (dict tên → mảng NB+1 hệ số log; khóa 'A3' nếu co_huong). ham_them(beta_them, D, w) → dict đại lượng dẫn xuất."""
    D = S[msk]; Xb, _ = X_co_ban(D)
    ten = list(them); Xt = np.column_stack([np.asarray(them[k], float)[msk] for k in ten]) if ten else np.zeros((len(D), 0))
    Xh = X_huong(D)[0] if co_huong else np.zeros((len(D), 0))
    X = np.column_stack([Xb, Xt, Xh]); g = pd.factorize(D.dv)[0]; G = g.max() + 1; y = D.y.values
    out = {k: [] for k in ten}
    if co_huong: out["A3"] = []; out.update({f"huong:{h}": [] for h in NH})
    extra = {}
    for b in range(nb + 1):
        w = W[b, msk]
        beta = fe_ols(y, X, g, w, G)[0]
        bt = beta[Xb.shape[1]:Xb.shape[1] + len(ten)]
        for k, v in zip(ten, bt): out[k].append(v)
        if co_huong:
            bh = beta[Xb.shape[1] + len(ten):]
            out["A3"].append(a3_tuong_phan(bh, D, w))
            for h, v in zip(NH, bh): out[f"huong:{h}"].append(v)
        if ham_them:
            for k, v in ham_them(dict(zip(ten, bt)), D, w).items(): extra.setdefault(k, []).append(v)
    out.update(extra)
    return {k: np.array(v, float) for k, v in out.items()}

def so_du_an_khac(S, msk, col):
    """Số dự án có ≥ 2 tin khác giá trị của col (trong mặt nạ) — số dự án thực sự góp vào phép so trong dự án."""
    x = S.loc[msk, ["dv", col]].dropna()
    return int((x.groupby("dv")[col].nunique() >= 2).sum())

def tom_tat(B, la_pct=True):
    """B: mảng NB+1 (phần tử 0 = mẫu gốc). Trả (ước, lo, hi) ở thang % nếu la_pct."""
    B = np.asarray(B, float); v0, hop = B[0], B[1:][np.isfinite(B[1:])]
    lo, hi = (np.percentile(hop, 2.5), np.percentile(hop, 97.5)) if len(hop) else (np.nan, np.nan)
    f = (lambda v: 100 * (np.exp(v) - 1)) if la_pct else (lambda v: v)
    return f(v0), f(lo), f(hi), len(hop)

# ---------------- L0 ----------------
def tach4(y, q, p, d, w):
    """Phân rã phương sai lồng nhau quận → phường → dự án → trong dự án, có trừ phần ảo do nhóm ít tin (y hệt c1a)."""
    m = w > 0; y, q, p, d, w = y[m], q[m], p[m], d[m], w[m]
    N = w.sum(); yb = (w * y).sum() / N
    def mean_by(k):
        s = pd.Series(w).groupby(k).sum(); sy = pd.Series(w * y).groupby(k).sum(); return sy / s, s
    mq, wq = mean_by(q); mp, wp = mean_by(p); md_, wd = mean_by(d)
    p2q = pd.Series(q).groupby(p).first(); d2p = pd.Series(p).groupby(d).first()
    sst = (w * (y - yb) ** 2).sum()
    ssq = (wq * (mq - yb) ** 2).sum()
    ssp = (wp * (mp - mq.reindex(p2q.reindex(mp.index).values).values) ** 2).sum()
    ssd = (wd * (md_ - mp.reindex(d2p.reindex(md_.index).values).values) ** 2).sum()
    ssw = (w * (y - md_.reindex(d).values) ** 2).sum()
    assert np.isclose(ssq + ssp + ssd + ssw, sst)
    Q, P, D = len(mq), len(mp), len(md_); s2 = ssw / (N - D)
    cq, cp, cd = ssq - (Q - 1) * s2, ssp - (P - Q) * s2, ssd - (D - P) * s2
    cw = sst - cq - cp - cd
    return 100 * np.array([cq, cp, cd, cw, ssq, ssp, ssd, ssw]) / sst

# ---------------- nhóm B (hai bước, như 1a) ----------------
def nhom_b(S, W, nb, VT, bien, n_min=20, tran_n=200, gay_km=15.0):
    """Bước 1: FE dự án từ mô hình cấp căn gộp hai tỉnh, không có hướng (ước lại mỗi lần bootstrap).
    Bước 2: WLS trên dự án ≥ n_min tin, trọng số min(n, tran_n): B1 = kc_tt gãy khúc (mọi dự án; 'chung' có biến tỉnh);
    biến B2.. (chỉ dự án toa_do_chinh_xac = 1) + kc_tt gãy khúc + FE quận. Trả (dict (ma, tinh, chi_tieu) → mảng NB+1, bảng dự án, mặt nạ el)."""
    gcode, gidx = pd.factorize(S.dv); G = len(gidx)
    X0, _ = X_co_ban(S); y = S.y.values
    DA = pd.DataFrame({"dv": gidx, "n": np.bincount(gcode, minlength=G)})
    DA[["tinh", "du_an"]] = DA.dv.str.split("|", n=1, expand=True)
    DA = DA.merge(VT, on=["tinh", "du_an"], how="left", validate="one_to_one")
    DA["khu_n"] = DA.dv.map(S.groupby("dv").nhom_chia.first())
    el = (DA.n >= n_min).values
    s1 = np.minimum(DA.kc_tt_km.values, gay_km); s2 = np.maximum(DA.kc_tt_km.values - gay_km, 0)
    hcm = (DA.tinh == "Hồ Chí Minh").values.astype(float)
    quan = pd.get_dummies(DA.tinh + "|" + DA.quan_chinh).values.astype(float)
    def buoc2(alpha, nbw):
        o = {}
        w = np.minimum(nbw, tran_n) * el * (nbw > 0) * np.isfinite(alpha); a = np.nan_to_num(alpha)
        for t, mt in [("chung", np.ones(G, bool)), ("Hà Nội", hcm == 0), ("Hồ Chí Minh", hcm == 1)]:
            ww = w * mt
            if ww.sum() == 0: continue
            X = np.column_stack([np.ones(G), s1, s2] + ([hcm] if t == "chung" else []))
            bb = wls(a, X, ww); o[("B1", t, "dốc 0–15 km (mỗi km)")] = bb[1]; o[("B1", t, "dốc > 15 km (mỗi km)")] = bb[2]
            wc = ww * (DA.toa_do_chinh_xac.values == 1)
            for ma, v in bien.items():
                x = DA[v].values.astype(float)
                if (wc * x).sum() == 0 or (wc * (1 - x)).sum() == 0: o[(ma, t, v)] = np.nan; continue
                o[(ma, t, v)] = wls(a, np.column_stack([x, s1, s2, quan]), wc)[0]
        return o
    RB = []
    for b in range(nb + 1):
        _, alpha, sw = fe_ols(y, X0, gcode, W[b], G)
        RB.append(buoc2(alpha, sw))
    keys = RB[0].keys()
    return {k: np.array([r.get(k, np.nan) for r in RB], float) for k in keys}, DA, el

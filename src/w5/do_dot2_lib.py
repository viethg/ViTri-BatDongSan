"""Thư viện đo đợt 2 (w5): nạp mẫu + đặc điểm regex cấp tin, biến cấp dự án (c2a_bien_du_an.csv), mô hình cấp căn có bỏ bớt kiểm soát,
bước 2 giữa dự án nhiều đặc tả. Tái dùng do_dot1_lib (không sửa). Đợt 2 KHÔNG gọi LLM: cột LLM do nap_mau nạp kèm không được dùng.
Dùng chung cho c2a_kham_pha.py (khám phá) và c2b_kiem_chung_dot2.py (kiểm chứng). Import không có tác dụng phụ.
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import do_dot1_lib as L

F_LLM_CUOI, MD5_LLM_CUOI = Path("data/processed/w5/dac_diem_llm.parquet"), "9a64da315ab65bfc5232b988d1b2f29c"   # chỉ để nap_mau chạy; không dùng cột LLM
F_BIEN_DA = Path("results/w5/c2a_bien_du_an.csv")
TINH3 = ["Hà Nội", "Hồ Chí Minh", "chung"]
COT_RX2 = ["noi_that", "so_hong", "nguoi_dang", "uu_dai", "chiet_khau_pct", "tinh_trang"]

# ---------------- nạp ----------------
def nap_mau2(phan, md5_bien_da=None):
    """Mẫu cấp tin một phần + 6 đặc điểm regex đợt 2 + biến dẫn xuất cấp tin."""
    S = L.nap_mau(phan, F_LLM_CUOI, MD5_LLM_CUOI, nguon_goc="regex", nguon_view="regex")
    RX = pd.read_parquet(L.F_RX, columns=["id"] + COT_RX2); RX["id"] = RX.id.astype(str)
    S = S.merge(RX, on="id", how="left", validate="one_to_one"); assert S.noi_that.notna().all()
    nt, sh, nd, tt = S.noi_that, S.so_hong, S.nguoi_dang, S.tinh_trang
    S["log_dt"] = np.log(S.area.astype(float))
    # A8: (đầy đủ + cao cấp) so với (thô + cơ bản); khong_ro giữ, có cờ riêng. Bản từng mức: mốc co_ban.
    S["nt_tot"] = nt.isin(["day_du", "cao_cap"]).astype(float); S["nt_kr"] = (nt == "khong_ro").astype(float)
    for m in ["tho", "day_du", "cao_cap"]: S["nt_" + m] = (nt == m).astype(float)
    # A9: co_so so với (hdmb + cho_so); khong_ro có cờ riêng.
    S["so_co"] = (sh == "co_so").astype(float); S["so_kr"] = (sh == "khong_ro").astype(float)
    # A10: chu_dau_tu so với ban_lai; khong_ro có cờ riêng.
    S["nd_cdt"] = (nd == "chu_dau_tu").astype(float); S["nd_kr"] = (nd == "khong_ro").astype(float)
    # A11, P6
    S["ud"] = (S.uu_dai == "co").astype(float)
    S["tt_xay"] = (tt == "dang_xay").astype(float); S["tt_kr"] = (tt == "khong_ro").astype(float)
    # P5 cấp tin (phụ, điểm 437): cờ officetel / condotel / 50 năm của regex cấp tin
    LH = pd.read_parquet(L.F_RX, columns=["id", "loai_hinh"]); LH["id"] = LH.id.astype(str)
    S = S.merge(LH, on="id", how="left", validate="one_to_one"); S["nam50_tin"] = (S.loai_hinh == "condotel_50nam").astype(float)
    return S

def nap_mau_phuong(phan):
    """P3 cấp tin (phụ, điểm 437): MỌI tin của phần (có hoặc không có dự án), nhóm FE = phường (tỉnh|quận|phường);
    cờ tập thể cấp tin = từ khóa tập thể trong tiêu đề + mô tả (bỏ 'tập thể dục/thao/hình'), như c2a_bien. Kiểm soát như 1a."""
    import pyarrow.parquet as pq, re
    from c2a_bien import RE_LH, RE_LOAI_TAP_THE
    assert phan in ("kham_pha", "kiem_chung") and L.md5(L.F_IN) == L.MD5_IN and L.md5(L.F_RX) == L.MD5_RX
    cols = ["id", "tinh", "phan", "du_an", "nhom_chia", "y", "area", "bedroom_count", "quang_cao", "thang", "quan", "ward_name", "name", "description"]
    S = pq.read_table(L.F_IN, columns=cols, filters=[("phan", "==", phan)]).to_pandas(); assert (S.phan == phan).all()
    S["id"] = S.id.astype(str)
    RX = pd.read_parquet(L.F_RX, columns=["id", "do_dai_mo_ta", "so_uu_diem"]); RX["id"] = RX.id.astype(str)
    S = S.merge(RX, on="id", how="left", validate="one_to_one"); assert S.so_uu_diem.notna().all()
    txt = (S.name.fillna("") + " \n " + S.description.fillna("")).str.lower().str.replace(RE_LOAI_TAP_THE, " ", regex=True)
    S["tt_tin"] = txt.str.contains(RE_LH["tap_the"]).astype(float); S["co_du_an"] = (S.du_an != "").astype(int)
    S = S.drop(columns=["name", "description"])
    S["dv"] = S.tinh + "|" + S.quan.fillna("") + "|" + S.ward_name.fillna("")    # nhóm FE = phường
    S["k"] = pd.factorize(S.nhom_chia)[0]
    S["dt_nhom"] = S.groupby("tinh").area.transform(lambda a: pd.qcut(a, 5, labels=False, duplicates="drop")).astype(int)
    pn = S.bedroom_count
    S["pn"] = np.where(pn.isna() | (pn <= 0), "thieu", np.where(pn >= 4, "4+", pn.fillna(0).astype(int).astype(str)))
    S["log_mt"] = np.log1p(S.do_dai_mo_ta)
    return S.reset_index(drop=True)

# hai nhóm của mỗi phép so trong dự án (để đếm dự án có cả hai nhóm)
NHOM_SO = {"nt_tot": (lambda S: S.noi_that.isin(["day_du", "cao_cap"]), lambda S: S.noi_that.isin(["tho", "co_ban"])),
           "nt_tho": (lambda S: S.noi_that == "tho", lambda S: S.noi_that == "co_ban"),
           "nt_day_du": (lambda S: S.noi_that == "day_du", lambda S: S.noi_that == "co_ban"),
           "nt_cao_cap": (lambda S: S.noi_that == "cao_cap", lambda S: S.noi_that == "co_ban"),
           "so_co": (lambda S: S.so_hong == "co_so", lambda S: S.so_hong.isin(["hdmb", "cho_so"])),
           "nd_cdt": (lambda S: S.nguoi_dang == "chu_dau_tu", lambda S: S.nguoi_dang == "ban_lai"),
           "ud": (lambda S: S.uu_dai == "co", lambda S: S.uu_dai != "co"),
           "tt_xay": (lambda S: S.tinh_trang == "dang_xay", lambda S: S.tinh_trang == "da_ban_giao"),
           "nam50_tin": (lambda S: S.nam50_tin == 1, lambda S: S.nam50_tin == 0),
           "tt_tin": (lambda S: S.tt_tin == 1, lambda S: S.tt_tin == 0)}

def so_du_an_ca_hai(S, msk, bien):
    """Số dự án có ≥ 1 tin ở mỗi nhóm của phép so (trong mặt nạ). Biến liên tục (log_dt) → số dự án có ≥ 2 diện tích khác nhau."""
    if bien not in NHOM_SO: return L.so_du_an_khac(S, msk, bien)
    a, b = NHOM_SO[bien]; D = S[msk]
    g1 = set(D.dv[a(D).values]); g0 = set(D.dv[b(D).values])
    return len(g1 & g0)

# ---------------- mô hình cấp căn ----------------
def X_nen(D, bo=()):
    """Kiểm soát 1a, bỏ các khối trong `bo`: 'dt' (ngũ phân vị diện tích), 'pn' (phòng ngủ), 'qc' (cờ quảng cáo)."""
    X, ten = L.X_co_ban(D)
    giu = [i for i, n in enumerate(ten) if not (("dt" in bo and n.startswith("dt_q")) or ("pn" in bo and n.startswith("pn:")) or ("qc" in bo and n == "quang_cao"))]
    return X[:, giu], [ten[i] for i in giu]

def rcs(x, nut):
    """Spline bậc ba giới hạn (Harrell), các nút `nut` → len(nut) − 2 cột phi tuyến (cột tuyến tính là x)."""
    k = np.asarray(nut, float); K = len(k); d = (k[-1] - k[0]) ** 2
    p = lambda u: np.maximum(u, 0) ** 3
    return np.column_stack([(p(x - k[j]) - p(x - k[K - 2]) * (k[-1] - k[j]) / (k[-1] - k[K - 2]) + p(x - k[-1]) * (k[K - 2] - k[j]) / (k[-1] - k[K - 2])) / d
                            for j in range(K - 2)])

def chay_mo_hinh2(S, W, nb, msk, them, bo=(), ham_them=None):
    """Như do_dot1_lib.chay_mo_hinh (FE dự án, không hướng) nhưng bỏ được khối kiểm soát. Trả dict tên → mảng NB+1 hệ số log."""
    D = S[msk]; Xb, _ = X_nen(D, bo)
    ten = list(them); Xt = np.column_stack([np.asarray(them[k], float)[msk] for k in ten]) if ten else np.zeros((len(D), 0))
    X = np.column_stack([Xb, Xt]); g = pd.factorize(D.dv)[0]; G = g.max() + 1; y = D.y.values
    out = {k: [] for k in ten}; extra = {}
    for b in range(nb + 1):
        beta = L.fe_ols(y, X, g, W[b, msk], G)[0]; bt = beta[Xb.shape[1]:]
        for k, v in zip(ten, bt): out[k].append(v)
        if ham_them:
            for k, v in ham_them(dict(zip(ten, bt))).items(): extra.setdefault(k, []).append(v)
    out.update(extra)
    return {k: np.array(v, float) for k, v in out.items()}

MASK2 = {"tất cả tin": lambda S: np.ones(len(S), bool)}

# ---------------- giữa dự án ----------------
def bang_du_an(S, md5_bien_da=None):
    """Bảng dự án của mẫu (thứ tự = factorize(S.dv)) + vị trí (c1a) + biến cấp dự án (c2a_bien_du_an.csv)."""
    if md5_bien_da: assert L.md5(F_BIEN_DA) == md5_bien_da, "md5 c2a_bien_du_an.csv khác cấu hình"
    gcode, gidx = pd.factorize(S.dv); G = len(gidx)
    DA = pd.DataFrame({"dv": gidx, "n": np.bincount(gcode, minlength=G)})
    DA[["tinh", "du_an"]] = DA.dv.str.split("|", n=1, expand=True)
    DA = DA.merge(L.nap_vt(), on=["tinh", "du_an"], how="left", validate="one_to_one")
    BD = pd.read_csv(F_BIEN_DA, encoding="utf-8-sig", keep_default_na=False, na_values=[""])
    DA = DA.merge(BD.drop(columns=[c for c in ["so_tin"] if c in BD]), on=["tinh", "du_an"], how="left", validate="one_to_one")
    assert DA.ma_du_an.notna().all(), "có dự án thiếu trong c2a_bien_du_an.csv"
    return gcode, DA

def buoc1(S, W, nb, gcode, G):
    """FE dự án từ mô hình cấp căn gộp hai tỉnh (kiểm soát 1a, không hướng) cho mỗi lần bootstrap: (alpha[NB+1, G], sw[NB+1, G])."""
    X0, _ = L.X_co_ban(S); y = S.y.values
    A = np.empty((nb + 1, G)); SW = np.empty((nb + 1, G))
    for b in range(nb + 1):
        _, A[b], SW[b] = L.fe_ols(y, X0, gcode, W[b], G)
    return A, SW

MAU_DA = {"tất cả dự án": lambda DA: np.ones(len(DA), bool),
          "dự án có chủ đầu tư rõ (B3) hoặc V": lambda DA: (DA.cdt_lon.notna() | (DA.la_V == 1)).values,
          "dự án tọa độ chính xác, có vùng khớp > 0": lambda DA: ((DA.toa_do_chinh_xac == 1) & (DA.dien_tich_vung_khop_km2 > 0)).values}

def bien_da(DA, ten):
    if ten == "cdt_lon_tru_V": return np.where(DA.la_V.values == 1, 0.0, DA.cdt_lon.fillna(0).values)   # V = 1 thì cdt_lon = 0
    if ten == "cdt_kr": return ((DA.cdt_lon.isna()) & (DA.la_V.values != 1)).astype(float).values   # ngoài bảng B3 (đo chung trên mọi dự án)
    if ten == "log_dt_vung": return np.log(np.where(DA.dien_tich_vung_khop_km2.values > 0, DA.dien_tich_vung_khop_km2.values, np.nan))
    return DA[ten].astype(float).values

def buoc2(DA, A, SW, dac_ta, tran_n=200, gay_km=15.0):
    """dac_ta: dict có bien (list), mau_du_an, n_min. Trả dict (tỉnh, biến) → mảng NB+1 hệ số, và bảng đếm."""
    G = len(DA); el = (DA.n.values >= dac_ta["n_min"]) & MAU_DA[dac_ta["mau_du_an"]](DA)
    Xv = np.column_stack([bien_da(DA, b) for b in dac_ta["bien"]])
    el &= np.isfinite(Xv).all(axis=1) & np.isfinite(DA.kc_tt_km.values)
    Xv = np.nan_to_num(Xv)
    s1 = np.minimum(DA.kc_tt_km.values, gay_km); s2 = np.maximum(DA.kc_tt_km.values - gay_km, 0)
    quan = pd.get_dummies(DA.tinh + "|" + DA.quan_chinh).values.astype(float)
    hcm = (DA.tinh == "Hồ Chí Minh").values
    R, dem = {}, {}
    for t in TINH3:
        mt = np.ones(G, bool) if t == "chung" else (hcm if t == "Hồ Chí Minh" else ~hcm)
        X = np.column_stack([Xv, np.nan_to_num(s1), np.nan_to_num(s2), quan[:, quan[mt].any(axis=0)]])
        out = []
        nb_ = len(dac_ta["bien"])
        for b in range(A.shape[0]):
            w = np.minimum(SW[b], tran_n) * el * mt * (SW[b] > 0) * np.isfinite(A[b])
            if w.sum() == 0: out.append(np.full(nb_, np.nan)); continue
            bb = L.wls(np.nan_to_num(A[b]), X, w)[:nb_].astype(float)
            # Sửa lỗi (decision_log điểm 439): như nhom_b đợt 1, lần bootstrap mà biến không đổi trên các dự án có trọng số > 0
            # (vd. rút mất mọi khu có V) → bỏ (NaN), không lấy nghiệm chuẩn nhỏ nhất = 0.
            m = w > 0
            for j in range(nb_):
                xj = Xv[m, j]
                if len(xj) == 0 or np.ptp(xj) == 0: bb[j] = np.nan
            out.append(bb)
        out = np.array(out)
        sel = el & mt
        for j, bn in enumerate(dac_ta["bien"]):
            R[(t, bn)] = out[:, j]; x = Xv[sel, j]
            nhi_phan = set(np.unique(x)) <= {0.0, 1.0}
            if len(np.unique(x)) < 2: R[(t, bn)] = np.full(A.shape[0], np.nan)   # không đổi trong mẫu → không ước (tránh nghiệm chuẩn nhỏ nhất = 0)
            dem[(t, bn)] = dict(so_du_an=int(sel.sum()), so_tin=int(DA.n.values[sel].sum()),
                                so_du_an_bien_1=int((x == 1).sum()) if nhi_phan else None, so_du_an_bien_0=int((x == 0).sum()) if nhi_phan else None)
    return R, dem

# ---------------- bộ chạy song song (dùng chung khám phá / kiểm chứng) ----------------
_G = {}

def khoi_tao(phan, nb, seed, md5_bien_da=None, co_phuong=False):
    """Initializer của Pool: nạp mẫu một phần, trọng số bootstrap, bảng dự án (mỗi tiến trình một bản).
    co_phuong: nạp thêm mẫu mọi tin (P3 so trong phường) với trọng số bootstrap riêng (cùng seed, cụm = nhom_chia)."""
    S = nap_mau2(phan); W = L.TrongSo(S, nb, seed); gcode, DA = bang_du_an(S, md5_bien_da)
    _G.update(S=S, W=W, nb=nb, gcode=gcode, DA=DA)
    if co_phuong:
        Sp = nap_mau_phuong(phan); _G.update(S_ph=Sp, W_ph=L.TrongSo(Sp, nb, seed))

def lam_trong(job):
    """job = (json đặc tả cấp căn, tỉnh). Đặc tả: bien (list), bo (list), [duong_cong {phan_vi_nut, luoi_m2}].
    Trả (job, dict tên → mảng NB+1, thông tin)."""
    key, tinh = job; dt = json.loads(key); S, W, nb = _G["S"], _G["W"], _G["nb"]
    if dt.get("mau") == "phuong": S, W = _G["S_ph"], _G["W_ph"]   # nhóm FE = phường; 'so_du_an' khi đó là số phường
    msk = np.ones(len(S), bool) if tinh == "chung" else (S.tinh == tinh).values
    them = {b: S[b].values for b in dt["bien"]}
    info = dict(so_tin=int(msk.sum()), so_du_an=int(S.dv[msk].nunique()), so_khu=int(S.k[msk].nunique()),
                ca_hai={b: so_du_an_ca_hai(S, msk, b) for b in dt["bien"]})
    ham = None
    if "duong_cong" in dt:
        dc = dt["duong_cong"]; x = S.log_dt.values
        nut = np.percentile(x[msk], dc["phan_vi_nut"]); Z = rcs(x, nut)
        for j in range(Z.shape[1]): them[f"rcs{j}"] = Z[:, j]
        x0 = np.log(np.median(S.area.values[msk])); lu = np.log(np.asarray(dc["luoi_m2"], float))
        dZ = rcs(lu, nut) - rcs(np.array([x0]), nut)
        info.update(nut_m2=[round(float(np.exp(v)), 1) for v in nut], moc_m2=round(float(np.exp(x0)), 1))
        def ham(bt):
            v = bt["log_dt"] * (lu - x0) + dZ @ np.array([bt[f"rcs{j}"] for j in range(Z.shape[1])])
            return {f"cong:{m}": vv for m, vv in zip(dc["luoi_m2"], v)}
    bien_ok = [b for b in them if b.startswith("rcs") or L.so_du_an_khac(S, msk, b) > 0]
    if not bien_ok: return job, {}, info
    R = chay_mo_hinh2(S, W, nb, msk, {b: them[b] for b in bien_ok}, bo=tuple(dt.get("bo", [])), ham_them=ham if set(them) <= set(bien_ok) else None)
    return job, R, info

def lam_giua(dac_ta_list):
    """Bước 1 một lần, bước 2 cho mọi đặc tả. Trả list (đặc tả, R, đếm)."""
    S, W, nb, gcode, DA = _G["S"], _G["W"], _G["nb"], _G["gcode"], _G["DA"]
    A, SW = buoc1(S, W, nb, gcode, len(DA))
    return [(dt,) + buoc2(DA, A, SW, dt) for dt in dac_ta_list]

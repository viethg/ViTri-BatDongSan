# Thư viện geo_j (docs/giao_viec/20261206_geo_j.md; nhật ký docs/geo/NHAT_KY_geo_j.md; điểm 456 decision_log.md).
# Giá lân cận qua ranh hành chính: trung bình ln(giá/m²) (J1) hoặc phần dư L0 (J2) của 10 đơn vị gần nhất trong tập huấn luyện của fold,
# loại các đơn vị thuộc NHÓM LOẠI TRỪ của chính hàng (S1, S3: nhóm đơn vị; S2: phường).
# Dùng lại a_lib (chỉ ĐỌC, không sửa) theo kiểu h_lib: đổi thư mục ghi sang results/geo/j_oof/ (thử: results/geo/j_thu/j_oof/),
# n_jobs 2, chờ RAM trống ≥ 1,5 GB trước bước nặng.
import sys, os, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd
import a_lib as A
from a_lib import (Du, Log, ghi_parquet, ghi_json, ghi_csv, danh_gia, holm, KB, NHOM_KB, L0, THU, SEED, ROOT, metrics, git_commit)
from features import XY, OSM_P1, V6_PARAMS

OUT = ROOT / "results/geo"
BASE = OUT / "j_thu" if THU else OUT
A.OOF = BASE / "j_oof"; A.DIEM = BASE / "j_oof"; A.KQ = BASE          # không ghi vào a_oof / a_diem
KQ = BASE; OOF = A.OOF
for _d in (KQ, OOF):
    _d.mkdir(parents=True, exist_ok=True)
A.PARAMS = dict(V6_PARAMS, n_jobs=2)
if THU:
    A.PARAMS["n_estimators"] = 30
PARAMS = A.PARAMS
K_LG = 10                                   # số đơn vị láng giềng
L3 = L0 + XY + OSM_P1                       # như a0_thuoc_do.py: L3 = L0 + tọa độ + OSM, có mức giá khu vực
THU_TU_KB = ["S2", "S3_02", "S3_10", "S1"]  # thứ tự chạy (giao việc)


def ha_uu_tien():
    try:
        import psutil
        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass


def cho_ram(log=print, nguong_gb=1.5, cho_giay=300):
    """Trước bước nặng: RAM trống < 1,5 GB thì chờ 5 phút rồi thử lại (như h_lib.cho_ram)."""
    import psutil
    n = 0
    while psutil.virtual_memory().available / 1e9 < nguong_gb:
        if n % 6 == 0:
            log(f"  RAM trống {psutil.virtual_memory().available / 1e9:.2f} GB < {nguong_gb} GB → chờ {cho_giay // 60} phút")
        n += 1; time.sleep(cho_giay)
    return n


def chay(D, kb, ten, cols, loc=True, them=(), log=print, ghi_chu=""):
    """a_lib.chay (ghi vào results/geo/j_oof/) có chờ RAM trước khi khớp."""
    if not (A.OOF / f"{ten}__{kb}.parquet").exists():
        cho_ram(log)
    return A.chay(D, kb, ten, cols, loc, them=them, log=log, ghi_chu=ghi_chu)


# ---------- kho láng giềng ----------
class Kho:
    """Mã đơn vị, mã nhóm loại trừ cho MỌI hàng của bảng; tâm đơn vị (trung bình x, y trên các hàng `mask` có tọa độ).
    Đơn vị không có tọa độ: tâm NaN → không vào kho, hàng của nó nhận giá trị trống."""
    def __init__(self, unit, grp, x, y, mask):
        u = pd.factorize(np.asarray(unit, dtype=object))[0]; g = pd.factorize(np.asarray(grp, dtype=object))[0]
        nu = u.max() + 2; u = np.where(u < 0, nu - 1, u)              # đơn vị trống → mã riêng, tâm NaN
        self.G = g.max() + 2; g = np.where(g < 0, self.G - 1, g)
        self.u, self.g = u.astype(np.int64), g.astype(np.int64)
        x, y = np.asarray(x, float), np.asarray(y, float); mask = np.asarray(mask, bool)
        ok = mask & np.isfinite(x) & np.isfinite(y) & (u != nu - 1)
        c = np.bincount(u[ok], minlength=nu)
        with np.errstate(invalid="ignore", divide="ignore"):
            self.UX = np.bincount(u[ok], x[ok], nu) / c; self.UY = np.bincount(u[ok], y[ok], nu) / c
        self.UX[c == 0] = np.nan; self.UY[c == 0] = np.nan
        t = pd.DataFrame({"u": u[mask], "g": g[mask]}).drop_duplicates()
        sd = pd.DataFrame({"u": u[ok], "x": x[ok], "y": y[ok]}).groupby("u")[["x", "y"]].std().fillna(0).values
        um = np.unique(u[mask])
        self.mo_ta = dict(so_don_vi=int(len(um)), don_vi_khong_toa_do=int((c[um] == 0).sum()),
                          hang_khong_toa_do=int((mask & ~np.isfinite(self.UX[u])).sum()),
                          don_vi_thuoc_nhieu_nhom=int(t.u.duplicated().sum()), lech_chuan_tam_lon_nhat_m=float(sd.max()) if len(sd) else 0.0,
                          hang_thieu_xy_trong_don_vi_co_tam=int((mask & ~ok & (c[u] > 0)).sum()))


def lag(K, tr, te, v, k=K_LG, kiem=0, khoi=2000):
    """Đặc trưng láng giềng cho hàng học tr và hàng kiểm tra te.
    v: mảng (dài như bảng) — CHỈ đọc tại tr (y hoặc phần dư OOF lồng). Kho = (đơn vị, nhóm) của hàng học có tọa độ,
    giá trị = (tổng v, số tin). Với mỗi (đơn vị, nhóm) cần tính: k đơn vị gần nhất trong kho KHÔNG cùng nhóm loại trừ.
    lag = tổng v / tổng số tin của k đơn vị (trung bình có trọng số = số tin học); kc = khoảng cách trung bình (km).
    kiem > 0: kiểm độc lập trên `kiem` (đơn vị, nhóm) của hàng học (tính vét cạn, so với KDTree; đếm láng giềng cùng nhóm).
    Trả (lag_tr, kc_tr, lag_te, kc_te, chan_doan)."""
    from scipy.spatial import cKDTree
    u, g, G = K.u, K.g, K.G
    vt = np.asarray(v, float)[tr]; assert np.isfinite(vt).all()
    s = pd.DataFrame({"k": u[tr] * G + g[tr], "v": vt}).groupby("k").v.agg(["sum", "count"])
    sk = s.index.values.astype(np.int64); su, sg = sk // G, sk % G
    co = np.isfinite(K.UX[su])
    sk, su, sg = sk[co], su[co], sg[co]; ss, sc = s["sum"].values[co], s["count"].values[co].astype(float)
    P = np.c_[K.UX[su], K.UY[su]]; tree = cKDTree(P)
    rows = np.r_[tr, te]; rk = u[rows] * G + g[rows]
    qk = np.unique(rk); qu, qg = qk // G, qk % G
    qok = np.isfinite(K.UX[qu])
    nk = pd.Series(sg).value_counts()
    ex = pd.Series(qg).map(nk).fillna(0).astype(int).values           # số đơn vị trong kho cùng nhóm → hỏi dư bấy nhiêu
    lv = np.full(len(qk), np.nan); kc = np.full(len(qk), np.nan); nl = np.zeros(len(qk), int)
    idx_ok = np.flatnonzero(qok)
    # mẫu kiểm độc lập: (đơn vị, nhóm) của hàng học
    chon_mau = {}
    if kiem:
        trk = np.unique(u[tr] * G + g[tr])
        cand = np.flatnonzero(qok & np.isin(qk, trk))
        mau = set(np.random.default_rng(SEED).choice(cand, min(kiem, len(cand)), replace=False).tolist())
    else:
        mau = set()
    for st in range(0, len(idx_ok), khoi):
        ii = idx_ok[st:st + khoi]
        kq = int(min(len(sk), k + ex[ii].max()))
        d, j = tree.query(np.c_[K.UX[qu[ii]], K.UY[qu[ii]]], k=kq)
        d = np.asarray(d).reshape(len(ii), -1); j = np.asarray(j).reshape(len(ii), -1)
        m = sg[j] != qg[ii][:, None]
        t = m & (np.cumsum(m, 1) <= k)
        nl[ii] = t.sum(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            lv[ii] = (ss[j] * t).sum(1) / (sc[j] * t).sum(1)
            kc[ii] = (d * t).sum(1) / t.sum(1) / 1000.0
        for r, q in enumerate(ii):
            if q in mau:
                chon_mau[q] = j[r][t[r]]
    pos = np.searchsorted(qk, rk); L, C = lv[pos], kc[pos]
    n = len(tr)
    te_u = np.unique(u[te])
    cd = dict(n_kho=int(len(sk)), n_truy_van=int(qok.sum()), n_lay_min=int(nl[qok].min()) if qok.any() else 0,
              n_lay_max=int(nl[qok].max()) if qok.any() else 0, kho_giao_don_vi_kiem_tra=int(np.isin(su, te_u).sum()),
              ty_le_co_gia_tri_hoc=float(np.isfinite(L[:n]).mean()), ty_le_co_gia_tri_kt=float(np.isfinite(L[n:]).mean()))
    if kiem:
        cung = 0; lech_kc = 0.0; lech_lag = 0; lech_lag_hoa = 0; hoa = 0
        for q, ch in chon_mau.items():
            cung += int((sg[ch] == qg[q]).sum())
            dd = np.hypot(P[:, 0] - K.UX[qu[q]], P[:, 1] - K.UY[qu[q]]); dd[sg == qg[q]] = np.inf
            o = np.argsort(dd, kind="stable"); o = o[np.isfinite(dd[o])]
            co_hoa = bool(len(o) > k and dd[o[k - 1]] == dd[o[k]])          # khoảng cách bằng nhau ở biên → chọn đơn vị nào là tùy ý
            hoa += int(co_hoa)
            o = o[:k]
            lech_kc = max(lech_kc, abs(dd[o].mean() / 1000 - kc[q]))
            khac = int(abs(ss[o].sum() / sc[o].sum() - lv[q]) > 1e-9)
            if co_hoa:
                lech_lag_hoa += khac
            else:
                lech_lag += khac
        cd.update(kiem_so_mau=len(chon_mau), kiem_lang_gieng_cung_nhom=cung, kiem_lech_kc_lon_nhat_km=float(lech_kc),
                  kiem_so_lag_khac_vet_can=lech_lag, kiem_so_mau_co_khoang_cach_bang_nhau_o_bien=hoa, kiem_so_lag_khac_khi_bang_nhau=lech_lag_hoa)
    return L[:n], C[:n], L[n:], C[n:], cd


# ---------- phần dư L0 OOF lồng (cho J2) ----------
def du_l0(X, y, tr, grp, params, path, log=print, khoa=None):
    """ŷ_L0 của hàng học tr: OOF lồng GroupKFold(5, shuffle, seed 42) trong tập học, nhóm = nhóm loại trừ; mô hình L0 (X: cột L0), cùng tham số.
    Ghi path (parquet: khoa, yhat_L0, r). Có rồi thì đọc lại. Trả mảng r = y − ŷ_L0 (dài như tr)."""
    import lightgbm as lgb
    from sklearn.model_selection import GroupKFold
    path = os.fspath(path); kh = np.asarray(khoa)[tr]
    if os.path.exists(path):
        d = pd.read_parquet(path); assert (d.khoa.values == kh).all(), path
        return d.r.values
    cho_ram(log); t0 = time.time()
    yh = np.full(len(tr), np.nan)
    for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=grp[tr]):
        yh[c] = lgb.LGBMRegressor(**params).fit(X.iloc[tr[a]], y[tr[a]]).predict(X.iloc[tr[c]])
    assert np.isfinite(yh).all()
    r = y[tr] - yh
    tmp = path + ".tmp"; pd.DataFrame({"khoa": kh, "yhat_L0": yh, "r": r}).to_parquet(tmp, index=False); os.replace(tmp, path)
    log(f"    phần dư L0 lồng: {len(tr):,} hàng học, {time.time() - t0:.0f} giây → {os.path.basename(path)}")
    return r


def dat(r):
    """'Đạt' (điểm 456): Δ MdAPE < 0 và ΔR² > 0, cả hai KTC 95% không chứa 0, Δ MdAPE qua Holm (p Holm < 0,05)."""
    return bool(r["dMdAPE"] < 0 and r["dR2"] > 0 and r["dMdAPE_hi"] < 0 and r["dR2_lo"] > 0 and r["p_MdAPE_holm"] < 0.05)

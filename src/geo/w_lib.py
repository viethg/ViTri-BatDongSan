# geo_w: khung chung (giao việc docs/giao_viec/20261208_geo_w.md; decision_log điểm 491). PHÂN TÍCH MÔ TẢ, không đổi mô hình.
# CHỈ phần phát triển của bộ thứ hai (38.480 tin): nạp qua r_lib (tự loại tập kiểm tra cuối bằng cột id của data/lockbox/geo_q_test_ids.csv).
# Hồi quy tuyến tính ln(giá/m²) có hiệu ứng cố định đơn vị (khử trung bình theo đơn vị), như src/geo/r1_anh_huong.py:
#   biến kiểm soát họ B (ln diện tích, loại, mặt tiền, chiều dài, phòng ngủ, số tầng, hướng tự khai; thiếu → trung vị + cột chỉ báo; chặn 1–99%)
#   + gan_hem + quãng đi ra đường không phải hẻm (A1, đơn vị 100 m). Mỗi thuộc tính một hồi quy riêng.
#   KTC 95%: bootstrap 1.000 lần theo đơn vị (seed 42, trọng số đa thức như r1). Phép giả: xáo thuộc tính giữa các tin trong cùng đơn vị 500 lần
#   (seed 42); p hai phía = tỉ lệ lần xáo có |β giả| ≥ |β thật|. Thuộc tính có < 50 đơn vị thay đổi bên trong: chỉ đếm, không ước.
# Không đọc Description và 4 cột người đăng; không in dữ liệu từng tin.
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import sys, time
sys.path.insert(0, "src/geo")
import r_lib
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.linalg import lstsq as _lstsq
import q_mo_hinh as M

RES = "results/geo/"
DL = "data/external/geo_w/"
N_BOOT, N_GIA, SEED, NGUONG_DV = 1000, 500, 42, 50
Log = r_lib.Log
COT = ["phan", "ma", "ma_so", "thuoc_tinh", "so_sanh", "vai", "pham_vi", "n_tin", "n_don_vi", "n_dv_thay_doi", "n_tin_trong_dv_thay_doi",
       "n_dv_co_ca_hai_muc", "beta", "se_cum", "pct", "pct_lo", "pct_hi", "pct_lo_cum", "pct_hi_cum", "p_cum", "p_gia", "ma_hoi_quy", "ghi_chu"]


def khu_tb(X, code, G):
    """Trừ trung bình theo đơn vị (code = mã đơn vị 0..G-1) cho từng cột."""
    cnt = np.bincount(code, minlength=G).astype(float)
    out = np.empty(X.shape, dtype=float)
    for j in range(X.shape[1]):
        out[:, j] = X[:, j] - (np.bincount(code, weights=X[:, j], minlength=G) / cnt)[code]
    return out


def giai(X, y):
    return _lstsq(X, y, lapack_driver="gelsy", check_finite=False)[0]


class Khung:
    def __init__(s, log):
        s.log = log
        b = r_lib.nap_dev(); s.b = b
        s.y = np.log(b.Price / b.Area).values
        A = M.nap_dt(b, "q2_A.parquet"); V = M.nap_dt(b, "q1_vimo_E.parquet")
        a1 = A["A1__di_khong_hem_m"].values / 100; gh = V["gan_hem"].values.astype(float)
        s.huu = np.isfinite(a1) & np.isfinite(gh)
        log(f"Phần phát triển: {len(b):,} tin, {b.unit.nunique():,} đơn vị; tin thiếu/vô hạn ở biến kiểm soát vị trí (bị loại): {int((~s.huu).sum())}")
        K = pd.DataFrame({"ln_area": np.log(b.Area.values), "la_dat": (b["Property Type"] == "Đất").astype(float).values})
        for c in ["Width", "Length", "Bedrooms", "Floors"]:
            v = b[c].astype(float).values
            lo, hi = np.nanpercentile(v, [1, 99])
            K[f"{c}_thieu"] = np.isnan(v).astype(float); K[c] = np.clip(np.where(np.isnan(v), np.nanmedian(v), v), lo, hi)
        K["gan_hem"] = np.where(s.huu, gh, 0.0); K["di_khong_hem_100m"] = np.where(s.huu, a1, 0.0)
        s.K = K.values.astype(float); s.K_ten = list(K.columns)
        s.KH = pd.get_dummies(b.Direction.fillna("thiếu"), prefix="huong", drop_first=True, dtype=float).values
        s.unit = b.unit.values; s.hcm = b.hcm_cu.values.astype(bool)
        s.PV = [("Gộp", np.ones(len(b), bool)), ("TP. HCM cũ", s.hcm), ("Ngoài TP. HCM cũ", ~s.hcm)]
        log(f"Biến kiểm soát: {s.K.shape[1]} cột (+ {s.KH.shape[1]} cột hướng tự khai khi không phải phần B)")

    def chay(s, phan, ma, nhan, x, tuong_phan, hop_le=None, bo_huong=False, moc=None):
        """x: mảng số (thuộc tính nhị phân/liên tục) hoặc mảng nhãn (phân loại; moc = mức gốc).
        tuong_phan: list dict(ma_so, so_sanh, vai, w={mức hoặc 'x': hệ số}). Ghi results/geo/w_tam_<ma>.csv; đã có thì đọc lại."""
        log = s.log; f = f"{RES}w_tam_{ma}.csv"
        if os.path.exists(f):
            log(f"[{ma}] đã có {f}, bỏ qua"); return pd.read_csv(f)
        t0 = time.time()
        hl = s.huu.copy() if hop_le is None else (np.asarray(hop_le, bool) & s.huu)
        if moc is not None:
            x = np.asarray(x, dtype=object); hl &= pd.notna(x)
            muc = [m for m in sorted(set(x[hl])) if m != moc]
            D = np.column_stack([(x == m).astype(float) for m in muc])
            xid = pd.factorize(x)[0].astype(float)
        else:
            x = np.asarray(x, dtype=float); hl &= np.isfinite(x)
            muc = ["x"]; D = np.where(np.isfinite(x), x, 0.0)[:, None]; xid = x
        Kc = s.K if bo_huong else np.c_[s.K, s.KH]
        p = len(muc); rows = []
        for ten, pv in s.PV:
            m = hl & pv
            c0 = pd.factorize(s.unit[m])[0]
            idx = np.flatnonzero(m)[np.bincount(c0)[c0] >= 2]
            code, uni = pd.factorize(s.unit[idx]); o = np.argsort(code, kind="stable"); idx = idx[o]; code = code[o]; G = len(uni); n = len(idx)
            nun = pd.Series(xid[idx]).groupby(code).nunique().values
            n_td = int((nun > 1).sum()); n_tin_td = int((nun[code] > 1).sum())

            def ca_hai(tp):
                if moc is None:
                    return n_td
                lv = [k for k, w in tp["w"].items() if w != 0]
                if abs(sum(tp["w"].values())) > 1e-9:
                    lv.append(moc)
                co = np.ones(G, bool)
                for k in lv:
                    co &= np.bincount(code[x[idx] == k], minlength=G) > 0
                return int(co.sum())

            goc = dict(phan=phan, ma=ma, thuoc_tinh=nhan, pham_vi=ten, n_tin=n, n_don_vi=G, n_dv_thay_doi=n_td, n_tin_trong_dv_thay_doi=n_tin_td,
                       ma_hoi_quy=f"{ma}|{ten}")
            if n_td < NGUONG_DV:
                for tp in tuong_phan:
                    rows.append({**goc, "ma_so": tp["ma_so"], "so_sanh": tp["so_sanh"], "vai": tp["vai"], "n_dv_co_ca_hai_muc": ca_hai(tp),
                                 "ma_hoi_quy": "", "ghi_chu": f"dưới {NGUONG_DV} đơn vị thay đổi bên trong: chỉ đếm, không ước"})
                log(f"[{ma}] {ten}: {n:,} tin, {G:,} đơn vị, {n_td} đơn vị thay đổi bên trong (< {NGUONG_DV}) → không ước")
                continue
            Z = khu_tb(np.c_[D[idx], Kc[idx]], code, G); yz = s.y[idx] - (np.bincount(code, weights=s.y[idx]) / np.bincount(code))[code]
            cols = np.flatnonzero(np.abs(Z).max(0) > 1e-12); Zs = Z[:, cols]
            pos = {muc[j]: i for i, j in enumerate(cols) if j < p}; pa = len(pos)
            res = sm.OLS(yz, Zs).fit(cov_type="cluster", cov_kwds={"groups": code})
            beta = np.asarray(res.params); Vc = np.asarray(res.cov_params())
            # bootstrap theo đơn vị: nhân trọng số cả đơn vị không đổi phép khử trung bình → WLS trên Z
            W = np.random.default_rng(SEED).multinomial(G, np.ones(G) / G, size=N_BOOT)
            BB = np.empty((N_BOOT, len(cols)))
            for i in range(N_BOOT):
                sw = np.sqrt(W[i][code].astype(float)); BB[i] = giai(Zs * sw[:, None], yz * sw)
            # phép giả: xáo các dòng của khối thuộc tính trong cùng đơn vị (trung bình đơn vị không đổi nên xáo sau khi khử trung bình là tương đương);
            # biến kiểm soát giữ nguyên → loại phần của biến kiểm soát (Frisch–Waugh) rồi hồi quy trên khối thuộc tính đã xáo
            Q = np.linalg.qr(Zs[:, pa:])[0]; yr = yz - Q @ (Q.T @ yz); Da = Zs[:, :pa]
            rng = np.random.default_rng(SEED); GIA = np.empty((N_GIA, pa))
            for i in range(N_GIA):
                Dp = Da[np.argsort(code + rng.random(n), kind="stable")]
                GIA[i] = giai(Dp - Q @ (Q.T @ Dp), yr)
            from scipy.stats import norm
            for tp in tuong_phan:
                c = np.zeros(len(cols)); du = True
                for k, w in tp["w"].items():
                    if k == moc:
                        continue
                    if k not in pos:
                        du = False; break
                    c[pos[k]] = w
                r = {**goc, "ma_so": tp["ma_so"], "so_sanh": tp["so_sanh"], "vai": tp["vai"], "n_dv_co_ca_hai_muc": ca_hai(tp), "ghi_chu": ""}
                if not du:
                    r["ghi_chu"] = "mức so sánh không đổi trong đơn vị nào"; rows.append(r); continue
                est = float(c @ beta); se = float(np.sqrt(c @ Vc @ c)); bb = BB @ c; gg = GIA @ c[:pa]
                r |= dict(beta=est, se_cum=se, pct=(np.exp(est) - 1) * 100,
                          pct_lo=(np.exp(np.percentile(bb, 2.5)) - 1) * 100, pct_hi=(np.exp(np.percentile(bb, 97.5)) - 1) * 100,
                          pct_lo_cum=(np.exp(est - 1.96 * se) - 1) * 100, pct_hi_cum=(np.exp(est + 1.96 * se) - 1) * 100,
                          p_cum=float(2 * norm.sf(abs(est / se))), p_gia=float((np.abs(gg) >= abs(est)).mean()))
                rows.append(r)
            log(f"[{ma}] {ten}: {n:,} tin, {G:,} đơn vị, {n_td:,} đơn vị thay đổi bên trong ({n_tin_td:,} tin) — xong ({time.time() - t0:.0f} s)")
        R = pd.DataFrame(rows).reindex(columns=COT)
        R.to_csv(f + ".tmp", index=False, encoding="utf-8-sig"); os.replace(f + ".tmp", f)
        c = ["so_sanh", "vai", "pham_vi", "n_tin", "n_dv_thay_doi", "n_dv_co_ca_hai_muc", "pct", "pct_lo", "pct_hi", "p_gia", "p_cum"]
        with pd.option_context("display.width", 250):
            log(f"[{ma}] {nhan}:\n" + R[c].round(3).to_string(index=False))
        return R


def gop(phan, ds, log):
    R = pd.concat(ds, ignore_index=True)
    f = f"{RES}w_{phan}.csv"
    R.to_csv(f + ".tmp", index=False, encoding="utf-8-sig"); os.replace(f + ".tmp", f)
    log(f"Đã ghi {f}: {len(R)} dòng; số hồi quy đã chạy ở phần {phan}: {R.ma_hoi_quy.replace('', np.nan).dropna().nunique()}")
    return R

# geo_hb: thư viện chung (H1 đường bay, H2 hạ tầng sắp có). Giao việc docs/giao_viec/20261209_geo_hb.md; decision_log điểm 511, 512.
# Lựa chọn tự đặt: docs/geo/NHAT_KY_geo_hb.md (ghi trước khi chạy hồi quy). CHỈ phần phát triển:
#   Đà Nẵng: eval_lib.load_p1, tap == "cv" (eval_lib tự đánh dấu tập kiểm tra cuối); bộ thứ hai: r_lib.nap_dev (loại tập kiểm tra geo_q).
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import sys, time, json
sys.path[:0] = ["src/geo", "src/lib", "src/kaggle"]
import numpy as np, pandas as pd, shapely
from scipy.linalg import lstsq as _lstsq
from ov_lib import Log, cho_ram, ram_trong

RES = "results/geo/"; GOC = "data/interim/geo_hb/"
B_BOOT, SEED = 1000, 42
CRS = {"dn": 32649, "hcm": 32648}
TEN_TP = {"dn": "Đà Nẵng", "hcm": "TP. HCM cũ"}


def ghi_csv(df, path):
    tmp = path + ".tmp"; df.to_csv(tmp, index=False, encoding="utf-8-sig"); os.replace(tmp, path)


def chieu(lon, lat, crs):
    from pyproj import Transformer
    x, y = Transformer.from_crs(4326, crs, always_xy=True).transform(np.asarray(lon, float), np.asarray(lat, float))
    return np.asarray(x), np.asarray(y)


# ---------------- dữ liệu ----------------
def _kiem_soat(df_num, df_cat):
    """Cột số: thiếu → trung vị + chỉ báo, chặn 1–99%; cột phân loại → biến giả (bỏ mức đầu)."""
    K = {}
    for c in df_num.columns:
        v = pd.to_numeric(df_num[c], errors="coerce").astype(float).values
        if np.isnan(v).all():
            continue
        lo, hi = np.nanpercentile(v, [1, 99])
        if np.isnan(v).any():
            K[f"{c}_thieu"] = np.isnan(v).astype(float)
        K[c] = np.clip(np.where(np.isnan(v), np.nanmedian(v), v), lo, hi)
    K = pd.DataFrame(K)
    for c in df_cat.columns:
        K = pd.concat([K, pd.get_dummies(df_cat[c].astype(str).fillna("thiếu"), prefix=c, drop_first=True, dtype=float).reset_index(drop=True)], axis=1)
    return K


def nap_dn():
    """Tin phát triển Đà Nẵng có tọa độ đơn vị. Trả dict: y, x, yy (UTM 49N), K (kiểm soát), cum (nhom_don_vi), phuong, quan, gia_can, scope_row."""
    from eval_lib import load_p1
    from features import V2
    b = load_p1()
    cv = (b.tap == "cv").values
    xy = pd.read_parquet("data/interim/unit_xy_p1.parquet").set_index("scope_row").loc[b.scope_row.values]
    L0 = [c for c in V2 if c not in ("co_gan_bien", "co_khu_do_thi")]; assert len(L0) == 22
    m = cv & (xy.xy_muc_phuong.values == 0) & np.isfinite(xy.x.values)
    d = b[m].reset_index(drop=True)
    num = d[[c for c in L0 if c not in ("loai", "huong", "thang_idx")]]
    K = _kiem_soat(num, d[["loai", "huong", "thang_idx"]])
    return dict(tp="dn", n_cv=int(cv.sum()), n_bo_xy=int(cv.sum() - m.sum()), y=d.y.values, x=xy.x.values[m], yy=xy.y_utm.values[m], K=K.values, K_ten=list(K.columns),
                cum=d.nhom_don_vi.values, phuong=d.phuong.astype(str).values, quan=d.quan.astype(str).values,
                gia_can=np.exp(d.y.values + d.ln_area.values), scope_row=d.scope_row.values,
                gia_can_md_cv=float(np.median(np.exp(b.y.values[cv] + b.ln_area.values[cv]))))


def nap_hcm():
    """Tin phát triển bộ thứ hai thuộc TP. HCM cũ; kiểm soát như w_lib.Khung; quận theo đa giác phường hcm_phuong."""
    import geopandas as gpd
    import w_lib
    import q_mo_hinh as M
    Kh = w_lib.Khung(lambda *a: None)
    b = Kh.b
    OE = M.nap_dt(b, "q1_osm_E.parquet")
    m = Kh.hcm & Kh.huu
    p = pd.read_parquet("data/interim/geo_g/hcm_phuong.parquet"); p = p[p.wkb.notna()]
    W = gpd.GeoDataFrame(p[["phuong", "quan"]], geometry=shapely.from_wkb(p.wkb.values), crs=32648)
    g = gpd.GeoDataFrame({"i": np.arange(len(b))}, geometry=gpd.points_from_xy(OE.x.values, OE.y_utm.values), crs=32648)
    j = gpd.sjoin(g, W, how="left", predicate="within"); j = j[~j.index.duplicated()]
    quan = j.sort_values("i").quan.values
    K = np.c_[Kh.K, Kh.KH]
    return dict(tp="hcm", n_cv=int(Kh.hcm.sum()), n_bo_xy=int((Kh.hcm & ~Kh.huu).sum()), y=Kh.y[m], x=OE.x.values[m], yy=OE.y_utm.values[m], K=K[m],
                K_ten=Kh.K_ten + [f"huong_{i}" for i in range(Kh.KH.shape[1])], cum=b.unit.values[m], phuong=b.phuong_k.astype(str).values[m],
                quan=np.asarray(quan, dtype=object)[m], gia_can=b.Price.values[m].astype(float), listing_id=b.listing_id.values[m],
                gia_can_md_cv=float(np.median(b.Price.values[Kh.hcm].astype(float))))


def ranh(tp):
    """Đa giác ranh thành phố (CRS mét)."""
    import geopandas as gpd
    if tp == "dn":
        return gpd.read_file("data/interim/wards_danang_47.gpkg").to_crs(32649).geometry.union_all()
    p = pd.read_parquet("data/interim/geo_g/hcm_phuong.parquet"); p = p[p.wkb.notna()]
    return shapely.union_all(shapely.from_wkb(p.wkb.values))


def way_hinh(tp, W):
    """LineString (CRS mét) cho từng dòng của bảng way."""
    out = []
    for lo, la in zip(W.lon.values, W.lat.values):
        x, y = chieu(lo, la, CRS[tp]); out.append(shapely.linestrings(np.c_[x, y]))
    return np.array(out, dtype=object)


# ---------------- hồi quy hiệu ứng cố định ----------------
def _within(Z, y, fe, w, G):
    sw = np.bincount(fe, w, G); sw[sw == 0] = 1
    Zm = np.empty_like(Z)
    for j in range(Z.shape[1]):
        Zm[:, j] = Z[:, j] - (np.bincount(fe, w * Z[:, j], G) / sw)[fe]
    return Zm, y - (np.bincount(fe, w * y, G) / sw)[fe]


def he_so(y, D, K, fe_lab, w=None):
    """Chỉ điểm ước β của các cột D (dùng cho phép giả)."""
    fe = pd.factorize(fe_lab)[0]; G = fe.max() + 1
    w = np.ones(len(y)) if w is None else w
    Z, yd = _within(np.c_[D, K], y, fe, w, G)
    keep = np.flatnonzero(np.abs(Z).max(0) > 1e-10)
    s = np.sqrt(w)
    b = _lstsq(Z[:, keep] * s[:, None], yd * s, lapack_driver="gelsy", check_finite=False)[0]
    out = np.full(Z.shape[1], np.nan); out[keep] = b
    return out[:D.shape[1]]


def hoi_quy(y, D, K, fe_lab, cum, B=B_BOOT, seed=SEED):
    """β của cột D[:, 0] (các cột D khác là kiểm soát đi kèm), KTC bootstrap theo cụm (đa thức, khử trung bình có trọng số lại mỗi lần),
    sai số chuẩn cụm (statsmodels). Trả dict."""
    import statsmodels.api as sm
    from scipy.stats import norm
    fe = pd.factorize(fe_lab)[0]; G = fe.max() + 1
    cl = pd.factorize(cum)[0]; C = cl.max() + 1
    Zall = np.c_[D, K]
    Z, yd = _within(Zall, y, fe, np.ones(len(y)), G)
    keep = np.flatnonzero(np.abs(Z).max(0) > 1e-10); assert keep[0] == 0, "cột chính không đổi trong nhóm hiệu ứng cố định nào"
    res = sm.OLS(yd, Z[:, keep]).fit(cov_type="cluster", cov_kwds={"groups": cl})
    beta = float(res.params[0]); se = float(res.bse[0])
    Wc = np.random.default_rng(seed).multinomial(C, np.ones(C) / C, size=B)
    bb = np.empty(B)
    for i in range(B):
        w = Wc[i][cl].astype(float); m = w > 0
        Zi, yi = _within(Zall[m][:, keep], y[m], fe[m], w[m], G)
        s = np.sqrt(w[m])
        bb[i] = _lstsq(Zi * s[:, None], yi * s, lapack_driver="gelsy", check_finite=False)[0][0]
    d1 = D[:, 0]
    nhom_ca_hai = int(pd.Series(d1).groupby(fe).agg(lambda v: (v.min() != v.max())).sum())
    return dict(beta=beta, pct=(np.exp(beta) - 1) * 100, pct_lo=(np.exp(np.percentile(bb, 2.5)) - 1) * 100,
                pct_hi=(np.exp(np.percentile(bb, 97.5)) - 1) * 100, se_cum=se, pct_lo_cum=(np.exp(beta - 1.96 * se) - 1) * 100,
                pct_hi_cum=(np.exp(beta + 1.96 * se) - 1) * 100, p_cum=float(2 * norm.sf(abs(beta / se))), n_tin=int(len(y)), n_don_vi=int(C),
                n_nhom_fe=int(G), n_nhom_fe_co_ca_hai=nhom_ca_hai, n_tin_1=int((d1 == 1).sum()), n_don_vi_1=int(pd.Series(cum[d1 == 1]).nunique()))

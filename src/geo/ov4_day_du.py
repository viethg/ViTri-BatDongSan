# geo_ov D1: độ đầy đủ của OSM so với Overture Places (bắt–thả–bắt lại), Đà Nẵng và TP. HCM cũ. Chỉ mô tả.
# Giả định của Lincoln–Petersen: hai nguồn lập độc lập, mỗi điểm có cùng xác suất được ghi. Overture lấy một phần từ OSM → loại điểm
# Overture có dataset nguồn là OpenStreetMap khỏi phép ghép (báo tỉ lệ). Phần còn lại vẫn có thể phụ thuộc (cùng hay bỏ sót nơi
# vắng) → ước tổng là cận dưới nếu hai nguồn cùng bỏ sót một kiểu điểm.
# Ghép: cùng nhóm, một–một, tham lam theo khoảng cách tăng dần, trong r = 50 m (độ nhạy 25, 100 m).
# Độ đầy đủ OSM = số khớp / số Overture; ước tổng N = n_OSM × n_Overture / số khớp. KTC 95%: bootstrap 1.000 lần theo ô 1 km (seed 42).
# Bảng chuyển loại: results/geo/ov_bang_loai.csv (ghi TRƯỚC khi ghép, src/geo/ov4a_bang_loai.py).
# Chạy: python src/geo/ov4_day_du.py → results/geo/ov_d1_nhom.csv, ov_d1_quan.csv, ov_d1_mau_kiem.parquet (ngoài báo cáo), log ov4_log.txt
import sys
sys.path.insert(0, "src/geo")
from ov_lib import *
import geopandas as gpd, shapely

log = Log(KQ / "ov4_log.txt")
log(f"\n===== ov4 D1 {time.strftime('%Y-%m-%d %H:%M:%S')} | RAM trống {ram_trong():.1f} GB =====")
B, SEED = 1000, 42
BK = [25, 50, 100]
NGUON_OSM = "OpenStreetMap"


def vung(tp):
    """(GeoDataFrame phường có quận, CRS mét)."""
    if tp == "dn":
        w = gpd.read_file(ROOT / "data/interim/wards_danang_47.gpkg")[["ten_moi_2025", "quan", "geometry"]].rename(columns={"ten_moi_2025": "phuong"})
        return w.to_crs(32649), 32649
    p = pd.read_parquet(ROOT / "data/interim/geo_g/hcm_phuong.parquet")
    p = p[p.wkb.notna()]
    w = gpd.GeoDataFrame(p[["phuong", "quan"]], geometry=shapely.from_wkb(p.wkb.values), crs=32648)      # wkb đã ở CRS mét (cx, cy UTM 48N)
    return w, 32648


def gan_vung(df, w, crs):
    g = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.lon, df.lat), crs=4326).to_crs(crs)
    j = gpd.sjoin(g, w, how="inner", predicate="within")
    j = j[~j.index.duplicated()]
    out = pd.DataFrame(j.drop(columns=["geometry", "index_right"]))
    out["x"], out["y"] = j.geometry.x.values, j.geometry.y.values
    return out


def osm_tp(tp):
    if tp == "dn":
        p = poi_osm_dn().drop(columns=["x", "y"])
    else:
        p = pd.read_parquet(ROOT / "data/interim/geo_g/hcm_poi.parquet")[["lon", "lat", "amenity", "shop", "tourism", "leisure", "name"]]
    p["nhom"] = nhom7_cua(p).values
    return p[p.nhom.notna()].reset_index(drop=True)


def overture_tp(BL, w, crs, log, ten):
    import duckdb
    c = duckdb.connect(); c.sql("SET memory_limit='1.5GB'; SET threads=2;")
    x0, y0, x1, y1 = w.to_crs(4326).total_bounds
    o = c.sql(f"SELECT id, lon, lat, confidence, ten, nguon, operating_status, loai_chinh, loai_phu FROM read_parquet('{OV_FILE.as_posix()}') "
              f"WHERE lon BETWEEN {x0} AND {x1} AND lat BETWEEN {y0} AND {y1}").df()
    o = gan_vung(o, w, crs)
    o["tu_osm"] = [NGUON_OSM in list(n) for n in o.nguon]
    mp = dict(zip(BL.loai_overture, BL.nhom))
    o["nhom"] = o.loai_chinh.map(mp)
    log(f"{ten}: Overture trong vùng {len(o):,} điểm; có nguồn OSM {int(o.tu_osm.sum()):,} ({o.tu_osm.mean():.1%}); thuộc 7 nhóm {int(o.nhom.notna().sum()):,}; "
        f"thuộc 7 nhóm và có nguồn OSM {int((o.nhom.notna() & o.tu_osm).sum()):,} ({(o.tu_osm[o.nhom.notna()]).mean():.1%} của 7 nhóm)")
    return o


def ghep(a_xy, b_xy, r):
    """Ghép một–một tham lam theo khoảng cách. Trả mảng chỉ số b khớp cho từng a (−1 nếu không)."""
    ka = np.full(len(a_xy), -1)
    if len(a_xy) == 0 or len(b_xy) == 0:
        return ka
    sm = cKDTree(a_xy).sparse_distance_matrix(cKDTree(b_xy), r, output_type="coo_matrix")
    o = np.argsort(sm.data, kind="stable")
    da, db = np.zeros(len(a_xy), bool), np.zeros(len(b_xy), bool)
    for i, j in zip(sm.row[o], sm.col[o]):
        if not da[i] and not db[j]:
            da[i] = db[j] = True; ka[i] = j
    return ka


def thong_ke(n_osm_o, n_ov_o, m_o, rng_W):
    """Điểm và KTC bootstrap theo ô: mảng theo ô (n_osm, n_ov, khớp)."""
    so = lambda a, b, c: dict(day_du=c / b if b else np.nan, lp=a * b / c if c else np.nan)
    d = so(n_osm_o.sum(), n_ov_o.sum(), m_o.sum())
    A, Bv, C = rng_W @ n_osm_o, rng_W @ n_ov_o, rng_W @ m_o
    with np.errstate(divide="ignore", invalid="ignore"):
        dd, lp = C / Bv, A * Bv / C
    return dict(n_osm=int(n_osm_o.sum()), n_overture=int(n_ov_o.sum()), khop=int(m_o.sum()),
                day_du=d["day_du"], day_du_lo=np.nanpercentile(dd, 2.5), day_du_hi=np.nanpercentile(dd, 97.5),
                tong_lp=d["lp"], tong_lp_lo=np.nanpercentile(lp[np.isfinite(lp)], 2.5) if np.isfinite(lp).any() else np.nan,
                tong_lp_hi=np.nanpercentile(lp[np.isfinite(lp)], 97.5) if np.isfinite(lp).any() else np.nan)


BL = pd.read_csv(KQ / "ov_bang_loai.csv")
rows, rows_q, mau = [], [], []
for tp, ten in [("dn", "Đà Nẵng"), ("hcm", "TP. HCM cũ")]:
    w, crs = vung(tp)
    O = gan_vung(osm_tp(tp), w, crs)
    V = overture_tp(BL, w, crs, log, ten)
    V7 = V[V.nhom.notna()]
    Vd = V7[~V7.tu_osm].reset_index(drop=True)                      # độc lập với OSM
    log(f"{ten}: OSM 7 nhóm {len(O):,}; Overture 7 nhóm không nguồn OSM {len(Vd):,}")
    # ô 1 km
    cell = lambda d: (np.floor(d.x / 1000).astype(int).astype(str) + "_" + np.floor(d.y / 1000).astype(int).astype(str)).values
    O["o"], Vd["o"] = cell(O), cell(Vd)
    cells = pd.Index(sorted(set(O.o) | set(Vd.o)))
    W = np.random.default_rng(SEED).multinomial(len(cells), np.ones(len(cells)) / len(cells), size=B).astype(float)
    ci = lambda d: cells.get_indexer(d.o)
    for r in BK:
        Vd[f"khop_{r}"] = False
        for g in NHOM7:
            a = Vd.index[Vd.nhom == g]; bo = O[O.nhom == g]
            k = ghep(Vd.loc[a, ["x", "y"]].values, bo[["x", "y"]].values, r)
            Vd.loc[a, f"khop_{r}"] = k >= 0
            if r == 50 and tp == "dn":
                Vd.loc[a, "osm_khop_idx"] = np.where(k >= 0, bo.index.values[np.maximum(k, 0)], -1)
        for g in list(NHOM7) + ["tat_ca"]:
            Os = O if g == "tat_ca" else O[O.nhom == g]; Vs = Vd if g == "tat_ca" else Vd[Vd.nhom == g]
            st = thong_ke(np.bincount(ci(Os), minlength=len(cells)).astype(float), np.bincount(ci(Vs), minlength=len(cells)).astype(float),
                          np.bincount(ci(Vs), Vs[f"khop_{r}"].values.astype(float), len(cells)), W)
            rows.append(dict(tp=ten, nhom=g, ten_nhom=TEN_NHOM7.get(g, "Cả 7 nhóm"), ban_kinh_m=r, **st))
        if r == 50:
            for q in sorted(set(O.quan) | set(Vd.quan)):
                Oq, Vq = O[O.quan == q], Vd[Vd.quan == q]
                for g in list(NHOM7) + ["tat_ca"]:
                    Os = Oq if g == "tat_ca" else Oq[Oq.nhom == g]; Vs = Vq if g == "tat_ca" else Vq[Vq.nhom == g]
                    st = thong_ke(np.bincount(ci(Os), minlength=len(cells)).astype(float), np.bincount(ci(Vs), minlength=len(cells)).astype(float),
                                  np.bincount(ci(Vs), Vs["khop_50"].values.astype(float), len(cells)), W)
                    rows_q.append(dict(tp=ten, quan=q, nhom=g, ten_nhom=TEN_NHOM7.get(g, "Cả 7 nhóm"), **st))
    if tp == "dn":       # mẫu kiểm tay: 20 cặp khớp, 20 điểm Overture không khớp (seed 42) — lưu riêng, không đưa tên vào báo cáo
        rng = np.random.default_rng(SEED)
        k_ = Vd[Vd.khop_50]; u_ = Vd[~Vd.khop_50]
        mk = k_.iloc[rng.choice(len(k_), min(20, len(k_)), replace=False)].assign(loai_mau="khop")
        mu = u_.iloc[rng.choice(len(u_), min(20, len(u_)), replace=False)].assign(loai_mau="khong_khop")
        M_ = pd.concat([mk, mu])
        oi = M_.osm_khop_idx.fillna(-1).astype(int).values
        for c_ in ["amenity", "shop", "leisure", "name"]:
            M_[f"osm_{c_}"] = [O.loc[i, c_] if i >= 0 else None for i in oi]
        M_[["loai_mau", "id", "lon", "lat", "quan", "nhom", "loai_chinh", "confidence", "ten", "osm_amenity", "osm_shop", "osm_leisure", "osm_name"]] \
            .assign(loai_phu=M_.loai_phu.astype(str)).to_parquet(KQ / "ov_d1_mau_kiem.parquet", index=False)

R = pd.DataFrame(rows); RQ = pd.DataFrame(rows_q)
ghi_csv(R, KQ / "ov_d1_nhom.csv"); ghi_csv(RQ, KQ / "ov_d1_quan.csv")
for _, r in R[R.ban_kinh_m == 50].iterrows():
    log(f"  {r.tp:11s} {r.ten_nhom:28s} OSM {r.n_osm:6,} | Overture {r.n_overture:6,} | khớp {r.khop:5,} | đầy đủ {r.day_du:6.1%} "
        f"[{r.day_du_lo:.1%}; {r.day_du_hi:.1%}] | ước tổng {r.tong_lp:9,.0f} [{r.tong_lp_lo:,.0f}; {r.tong_lp_hi:,.0f}]")
for r in BK:
    s = R[(R.ban_kinh_m == r) & (R.nhom == "tat_ca")]
    log(f"  độ nhạy {r} m: " + "; ".join(f"{x.tp} {x.day_du:.1%}" for _, x in s.iterrows()))
log("đã ghi results/geo/ov_d1_nhom.csv, ov_d1_quan.csv, ov_d1_mau_kiem.parquet")

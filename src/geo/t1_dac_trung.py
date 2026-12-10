# geo_t T1: đặc trưng hình thái công trình tại từng căn (7 nhóm A–G), tính trên UTM 48N, mỗi vùng (tỉnh cũ) một lượt.
# Nguồn: data/interim/geo_t/ob_*.parquet (Open Buildings v3, đã lọc ≤ 150 m quanh tin), đường OSM data/interim/geo_t/duong_gan.parquet.
# Không dùng giá. Dùng cột Area của tin (chỉ nhóm G). Ra data/interim/geo_t/t1_<vùng>.parquet → t1_dt.parquet, results/geo/t1_do_phu.csv.
# Chạy: python src/geo/t1_dac_trung.py [mã vùng ...]
#
# Quy ước (chốt trước khi chạy):
#  A. Khối tại căn: khối chứa điểm tin (khop = 1) hoặc khối gần nhất ≤ 15 m (khop = 2); không có → khop = 0, các cột A, B, C, G = NaN.
#     thuon = L/W của hình chữ nhật xoay nhỏ nhất; dac = diện tích / diện tích bao lồi;
#     goc_duong = góc (0–90°) giữa trục dài của khối và hướng đoạn đường OSM gần khối nhất (90 = trục dài vuông góc đường = nhà sâu).
#  B. lui = khoảng cách khối → tim đường OSM gần nhất (OSM không có bề rộng đường). sat_duong = lui ≤ 5 m + nửa bề rộng ước theo cấp đường.
#     canh_gan_ngan = cạnh (của hình chữ nhật xoay) gần đường nhất là cạnh ngắn; mat_tien_thuc = canh_gan_ngan và sat_duong;
#     dai_mat_tien = độ dài cạnh song song với đường (lệch < 20°) và trong 5 m so với cạnh gần nhất, chỉ khi sat_duong (không thì 0).
#  C. n_chung_tuong = số khối khác chạm hoặc cách ≤ 0,5 m.
#  D. Quanh điểm tin, bán kính 30/60/120 m, khối có tâm trong vòng: số khối, trung vị và hệ số biến thiên diện tích, tỉ lệ phủ
#     (tổng diện tích khối có tâm trong vòng / πr², chặn ở 1), trung bình độ thuôn, entropy hướng (góc trục dài mod 90°, 9 ngăn 10°,
#     chuẩn hóa về 0–1; cần ≥ 5 khối).
#  E. kc_khoi_lon = khoảng cách tới khối > 2.000 m² (NaN nếu không có trong 150 m: dữ liệu chỉ giữ 150 m quanh tin);
#     n_biet_thu_120 = số khối 150–400 m² không chung tường (không khối nào trong 0,5 m) có tâm trong 120 m; ti_le_biet_thu_120 = phần đó / số khối.
#  F. kc_trong = khoảng cách từ tin tới ô lưới 20 m gần nhất thuộc một vùng trống (không khối nào cắt ô) ≥ 2.000 m² (≥ 5 ô liền nhau, 4 hướng)
#     có ít nhất một khối 2×2 ô trống (40 × 40 m, để không tính dải đường rộng); xét trong vòng 150 m (NaN nếu không có).
#  G. ti_le_khoi_dat = diện tích khối khớp / diện tích đất của tin.
import sys, os, time, glob
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, shapely, psutil, pyarrow.parquet as pq
from scipy.spatial import cKDTree
from scipy import ndimage
import t_lib as T
from khoa_nang import buoc_nang

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
log = T.Log(T.RES + "t_log.txt")
NUA = {"motorway": 12, "trunk": 12, "motorway_link": 6, "trunk_link": 6, "primary": 10, "primary_link": 6, "secondary": 8, "secondary_link": 5,
       "tertiary": 6, "tertiary_link": 4, "residential": 4, "unclassified": 4, "road": 4, "living_street": 3, "service": 3}
OB = [f for f in sorted(glob.glob(T.GOC_T + "ob_*.parquet")) if pq.ParquetFile(f).metadata.num_rows > 0]     # ô 319: 0 khối
b_all = T.nap_tin(("listing_id", "X", "Y", "vung", "vung_ma", "Area"))
VM = sys.argv[1:] or list(b_all.vung_ma.value_counts().sort_values().index)


def goc_gap(a, c):
    """Góc (0–90°) giữa hai hướng (độ, mod 180)."""
    return np.abs((a - c + 90) % 180 - 90)


def duong():
    d = pd.read_parquet(T.GOC_T + "duong_gan.parquet")
    return shapely.from_wkb(d.wkb.values), d.highway.map(NUA).fillna(2).values.astype(np.float32)


def nhom_AB_C_G(G, B, tree, P, area, RD, NW, RT):
    n = len(P); out = {}
    ip, ig = tree.query(P, predicate="intersects")
    kh = np.full(n, -1); khop = np.zeros(n, np.int8)
    if len(ip):
        _, f = np.unique(ip, return_index=True); kh[ip[f]] = ig[f]; khop[ip[f]] = 1
    con = np.where(kh < 0)[0]
    if len(con):
        (a, c), _ = tree.query_nearest(P[con], max_distance=15.0, return_distance=True, all_matches=False)
        kh[con[a]] = c; khop[con[a]] = 2
    out["TA__khop"] = khop
    m = kh >= 0; k = kh[m]
    def col(v):
        z = np.full(n, np.nan, np.float32); z[m] = v; return z
    out["TA__dt_khoi"] = col(B.dt.values[k]); out["TA__chu_vi"] = col(B.cv.values[k])
    out["TA__thuon"] = col(B.L.values[k] / np.maximum(B.W.values[k], 0.5)); out["TA__dac"] = col(B.dt.values[k] / np.maximum(B.dt_loi.values[k], 1e-6))
    out["TA__conf"] = col(B.conf.values[k])
    # đường gần khối
    gk = G[k]; goc_k = B.goc.values[k]
    (ib, ir), dl = RT.query_nearest(gk, max_distance=250.0, return_distance=True, all_matches=False)
    lui = np.full(len(k), np.nan); lui[ib] = dl
    goc_r = np.full(len(k), np.nan); canh_ngan = np.full(len(k), np.nan); dai = np.full(len(k), np.nan); sat = np.full(len(k), np.nan)
    if len(ib):
        R = RD[ir]; cen = shapely.centroid(gk[ib])
        s = shapely.line_locate_point(R, cen)
        p1 = shapely.get_coordinates(shapely.line_interpolate_point(R, np.maximum(s - 3, 0)))
        p2 = shapely.get_coordinates(shapely.line_interpolate_point(R, s + 3))
        gr = np.degrees(np.arctan2(p2[:, 1] - p1[:, 1], p2[:, 0] - p1[:, 0])) % 180
        goc_r[ib] = gr
        c = shapely.get_coordinates(shapely.get_exterior_ring(shapely.oriented_envelope(gk[ib]))).reshape(-1, 5, 2)
        E = c[:, 1:] - c[:, :-1]; L = np.hypot(E[..., 0], E[..., 1]); M = (c[:, 1:] + c[:, :-1]) / 2
        dm = np.stack([shapely.distance(shapely.points(M[:, j]), R) for j in range(4)], 1)
        ge = np.degrees(np.arctan2(E[..., 1], E[..., 0])) % 180
        j0 = dm.argmin(1); r_ = np.arange(len(ib))
        cn = L[r_, j0] <= L[r_, (j0 + 1) % 4]
        st = dl <= 5.0 + NW[ir]
        song = (goc_gap(ge, gr[:, None]) < 20) & (dm <= dm.min(1, keepdims=True) + 5)
        canh_ngan[ib] = cn; sat[ib] = st
        dai[ib] = np.where(st, np.where(song, L, 0).max(1), 0.0)
    out["TA__goc_duong"] = col(goc_gap(goc_k, goc_r))
    out["TB__lui"] = col(lui); out["TB__sat_duong"] = col(sat); out["TB__canh_gan_ngan"] = col(canh_ngan)
    out["TB__mat_tien_thuc"] = col(np.where(np.isnan(sat), np.nan, (sat == 1) & (canh_ngan == 1)))
    out["TB__dai_mat_tien"] = col(dai)
    # C: chung tường
    a, _ = tree.query(gk, predicate="dwithin", distance=0.5)
    out["TC__n_chung_tuong"] = col(np.bincount(a, minlength=len(k)) - 1)
    # G
    out["TG__ti_le_khoi_dat"] = col(B.dt.values[k] / area[m])
    return out


def nhom_D_E(G, B, tree, P, CK):
    n = len(P); out = {}
    L = CK.query_ball_point(P, 150.0, return_sorted=False)
    i = np.repeat(np.arange(n), [len(x) for x in L]); j = np.fromiter((q for x in L for q in x), np.int64, len(i))
    d = np.hypot(B.cx.values[j] - P[:, 0][i], B.cy.values[j] - P[:, 1][i])
    dt = B.dt.values[j].astype(np.float64); th = (B.L.values[j] / np.maximum(B.W.values[j], 0.5)).astype(np.float64)
    hb = (np.floor((B.goc.values[j] % 90) / 10).astype(int)).clip(0, 8)
    for r in (30, 60, 120):
        q = d <= r; ii = i[q]
        cnt = np.bincount(ii, minlength=n).astype(np.float64)
        s1 = np.bincount(ii, dt[q], n); s2 = np.bincount(ii, dt[q] ** 2, n)
        with np.errstate(all="ignore"):
            mu = s1 / cnt; sd = np.sqrt(np.maximum(s2 / cnt - mu ** 2, 0))
            out[f"TD__n_{r}"] = cnt
            out[f"TD__cv_dt_{r}"] = np.where(cnt >= 2, sd / mu, np.nan)
            out[f"TD__phu_{r}"] = np.minimum(s1 / (np.pi * r * r), 1.0)
            out[f"TD__thuon_tb_{r}"] = np.where(cnt > 0, np.bincount(ii, th[q], n) / cnt, np.nan)
            H = np.zeros((n, 9)); np.add.at(H, (ii, hb[q]), 1)
            pr = H / np.maximum(H.sum(1, keepdims=True), 1)
            ent = -(np.where(pr > 0, pr * np.log(pr), 0)).sum(1) / np.log(9)
            out[f"TD__entropy_huong_{r}"] = np.where(cnt >= 5, ent, np.nan)
        med = pd.Series(dt[q]).groupby(ii).median()
        out[f"TD__trung_vi_dt_{r}"] = med.reindex(range(n)).values
    # E: khối lớn (khoảng cách tới đa giác), biệt thự (150–400 m², không chung tường) trong 120 m
    lon = np.where(B.dt.values > 2000)[0]
    kc = np.full(n, np.nan)
    if len(lon):
        (a, c), dd = shapely.STRtree(G[lon]).query_nearest(shapely.points(P), max_distance=150.0, return_distance=True, all_matches=False)
        kc[a] = dd
    out["TE__kc_khoi_lon"] = kc
    vua = np.where((B.dt.values >= 150) & (B.dt.values <= 400))[0]
    doc_lap = np.zeros(len(B), bool)
    if len(vua):
        a, _ = tree.query(G[vua], predicate="dwithin", distance=0.5)
        doc_lap[vua] = np.bincount(a, minlength=len(vua)) == 1
    q = (d <= 120); nb = np.bincount(i[q], doc_lap[j[q]].astype(float), n)
    out["TE__n_biet_thu_120"] = nb
    with np.errstate(all="ignore"):
        out["TE__ti_le_biet_thu_120"] = np.where(out["TD__n_120"] > 0, nb / out["TD__n_120"], np.nan)
    return out


# lưới khoảng trống: 15 × 15 ô 20 m quanh tin, chỉ ô có tâm ≤ 150 m
K = np.arange(-7, 8) * 20.0
GX, GY = np.meshgrid(K, K, indexing="ij")
TRONG_VONG = np.hypot(GX, GY) <= 150
KC_O = np.hypot(GX, GY)


def nhom_F(tree, P):
    n = len(P); out = np.full(n, np.nan)
    ox, oy = GX[TRONG_VONG], GY[TRONG_VONG]; m = len(ox)
    for s in range(0, n, 2000):
        Q = P[s:s + 2000]; q = len(Q)
        cx = (Q[:, 0:1] + ox[None]).ravel(); cy = (Q[:, 1:2] + oy[None]).ravel()
        bx = shapely.box(cx - 10, cy - 10, cx + 10, cy + 10)
        ib, _ = tree.query(bx, predicate="intersects")
        co = np.zeros(q * m, bool); co[ib] = True
        for t in range(q):
            em = np.zeros((15, 15), bool); em[TRONG_VONG] = ~co[t * m:(t + 1) * m]
            lab, nl = ndimage.label(em)
            if nl == 0:
                continue
            sz = np.bincount(lab.ravel())
            b22 = em[:-1, :-1] & em[1:, :-1] & em[:-1, 1:] & em[1:, 1:]
            co22 = set(np.unique(np.concatenate([lab[:-1, :-1][b22], lab[1:, 1:][b22]])))
            ok = [L_ for L_ in range(1, nl + 1) if sz[L_] >= 5 and L_ in co22]
            if ok:
                out[s + t] = KC_O[np.isin(lab, ok)].min()
    return out


THU = os.environ.get("T1_THU") == "1"      # chạy thử: ghi t1thu_<vùng>.parquet, không gộp


def mot_vung(v, RD, NW, RT):
    f_ra = f"{T.GOC_T}t1{'thu' if THU else ''}_{v}.parquet"
    if os.path.exists(f_ra):
        log(f"T1 {v}: đã có, bỏ qua"); return
    ts = time.time()
    bv = b_all[b_all.vung_ma == v].reset_index(drop=True)
    B = pd.concat([pd.read_parquet(f, filters=[("vm", "==", v)]) for f in OB], ignore_index=True)
    P = bv[["X", "Y"]].values
    if len(B) == 0:
        log(f"T1 {v}: không có công trình nào ({len(bv)} tin) → mọi cột NaN"); T.ghi_pq(bv[["listing_id"]].assign(TA__khop=np.int8(0)), f_ra); return
    G = shapely.from_wkb(B.wkb.values); B = B.drop(columns="wkb")
    tree = shapely.STRtree(G); CK = cKDTree(B[["cx", "cy"]].values)
    o1 = nhom_AB_C_G(G, B, tree, shapely.points(P), bv.Area.values.astype(float), RD, NW, RT)
    t1 = time.time()
    o2 = nhom_D_E(G, B, tree, P, CK)
    t2 = time.time()
    f = nhom_F(tree, P)
    D = pd.DataFrame({"listing_id": bv.listing_id.values, **o1, **o2, "TF__kc_trong": f})
    T.ghi_pq(D, f_ra)
    log(f"T1 {v}: {len(bv):,} tin, {len(B):,} công trình; khớp {(D.TA__khop > 0).mean():.1%} (chứa điểm {(D.TA__khop == 1).mean():.1%}); "
        f"A–C,G {t1 - ts:.0f} s, D–E {t2 - t1:.0f} s, F {time.time() - t2:.0f} s; RAM {psutil.Process().memory_info().rss / 1e9:.2f} GB")


t0 = time.time()
log(f"\n===== T1 đặc trưng hình thái {time.strftime('%Y-%m-%d %H:%M:%S')}; vùng: {VM} =====")
RD, NW = duong(); RT = shapely.STRtree(RD)
for v in VM:
    nb = int((b_all.vung_ma == v).sum())
    with buoc_nang(f"geo_t:T1_{v}", ram_gb=2.5 if nb > 5000 else 1.5):
        mot_vung(v, RD, NW, RT)
if len(sys.argv) == 1 and not THU:
    fs =[f"{T.GOC_T}t1_{v}.parquet" for v in b_all.vung_ma.unique()]
    assert all(os.path.exists(f) for f in fs)
    D = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    assert D.listing_id.is_unique and len(D) == len(b_all)
    pp = b_all[["listing_id", "vung"]].merge(D[["listing_id", "TA__khop"]], on="listing_id")
    dp = pp.groupby("vung").agg(n_tin=("listing_id", "size"), ti_le_khop=("TA__khop", lambda s: (s > 0).mean()),
                                 ti_le_chua_diem=("TA__khop", lambda s: (s == 1).mean())).reset_index()
    dp = pd.concat([dp, pd.DataFrame([{"vung": "Gộp", "n_tin": len(pp), "ti_le_khop": (pp.TA__khop > 0).mean(),
                                       "ti_le_chua_diem": (pp.TA__khop == 1).mean()}])], ignore_index=True)
    dp.to_csv(T.RES + "t1_do_phu.csv", index=False, encoding="utf-8-sig")
    T.ghi_pq(D, T.GOC_T + "t1_dt.parquet")
    log("Độ phủ khớp khối theo vùng:\n" + dp.round(3).to_string(index=False))
    log(f"T1 xong: {len(D):,} tin × {D.shape[1] - 1} cột ({time.time() - t0:.0f} s)")

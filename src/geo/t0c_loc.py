# geo_t T0c: đọc một ô csv.gz theo khối 200.000 dòng, chỉ giữ công trình có tâm cách một tin bất kỳ ≤ 150 m
# (KD-tree trên tọa độ tin, UTM 48N; mỗi vùng một cây → công trình ghi kèm mã vùng, có thể lặp ở vùng giáp ranh).
# Tính sẵn hình học từng khối (diện tích, chu vi, hình chữ nhật xoay nhỏ nhất, bao lồi). Ra data/interim/geo_t/ob_<o>.parquet.
# Không dùng giá. Chạy: python src/geo/t0c_loc.py <ô>
import sys, os, time
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, shapely, psutil
from scipy.spatial import cKDTree
from pyproj import Transformer
import t_lib as T
from khoa_nang import buoc_nang

o = sys.argv[1]
log = T.Log(T.RES + "t_log.txt")
nguon = T.tim_file(o); dich = f"{T.GOC_T}ob_{o}.parquet"
if os.path.exists(dich):
    log(f"T0c {o}: đã có {dich}, bỏ qua"); sys.exit(0)
assert nguon, f"chưa có file tải của ô {o}"
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
TF = Transformer.from_crs(4326, 32648, always_xy=True)
b = T.nap_tin()
VM = sorted(b.vung_ma.unique())
CAY = {v: cKDTree(b.loc[b.vung_ma == v, ["X", "Y"]].values) for v in VM}
# lọc thô theo lưới 0,004° (~440 m): ô lưới có tin hoặc kề ô có tin
lo, la = T.lonlat(b.X.values, b.Y.values)
BUOC = 0.004
gi, gj = np.floor(lo / BUOC).astype(np.int64), np.floor(la / BUOC).astype(np.int64)
KHOA = np.unique(np.concatenate([(gi + a) * 100000 + (gj + c) for a in (-1, 0, 1) for c in (-1, 0, 1)]))


def hinh_hoc(g):
    """Diện tích, chu vi, cạnh dài/ngắn và góc trục dài (độ, 0–180) của hình chữ nhật xoay nhỏ nhất, diện tích bao lồi, tâm."""
    env = shapely.oriented_envelope(g)
    c = shapely.get_coordinates(shapely.get_exterior_ring(env)).reshape(-1, 5, 2)
    e1 = c[:, 1] - c[:, 0]; e2 = c[:, 2] - c[:, 1]
    l1 = np.hypot(e1[:, 0], e1[:, 1]); l2 = np.hypot(e2[:, 0], e2[:, 1])
    dai = np.where((l1 >= l2)[:, None], e1, e2)
    goc = np.degrees(np.arctan2(dai[:, 1], dai[:, 0])) % 180
    cen = shapely.get_coordinates(shapely.centroid(g))
    return dict(cx=cen[:, 0], cy=cen[:, 1], dt=shapely.area(g), cv=shapely.length(g), L=np.maximum(l1, l2), W=np.minimum(l1, l2), goc=goc,
                dt_loi=shapely.area(shapely.convex_hull(g)))


def chay():
    t0 = time.time(); n_doc = n_tho = n_hong = 0; ra = []
    for kh in pd.read_csv(nguon, compression="gzip", chunksize=200_000, usecols=["latitude", "longitude", "confidence", "geometry"],
                          dtype={"latitude": np.float64, "longitude": np.float64, "confidence": np.float32, "geometry": str}):
        n_doc += len(kh)
        k = np.floor(kh.longitude.values / BUOC).astype(np.int64) * 100000 + np.floor(kh.latitude.values / BUOC).astype(np.int64)
        kh = kh[np.isin(k, KHOA)]
        if len(kh) == 0:
            continue
        n_tho += len(kh)
        x, y = TF.transform(kh.longitude.values, kh.latitude.values); P = np.c_[x, y]
        for v in VM:
            d, _ = CAY[v].query(P, k=1, distance_upper_bound=T.BK)
            m = np.isfinite(d)
            if not m.any():
                continue
            g = shapely.from_wkt(kh.geometry.values[m])
            g = shapely.transform(g, lambda c: np.c_[TF.transform(c[:, 0], c[:, 1])])
            la_poly = shapely.get_type_id(g) == 3
            if not la_poly.all():                      # đa giác nhiều phần: lấy phần lớn nhất
                g = np.array([max(shapely.get_parts(q), key=shapely.area) if not ok else q for q, ok in zip(g, la_poly)], dtype=object)
            g = shapely.make_valid(g)
            tot = (shapely.get_type_id(g) == 3) & (shapely.area(g) > 1.0) & (shapely.get_type_id(shapely.oriented_envelope(g)) == 3)
            n_hong += int((~tot).sum())
            if not tot.any():
                continue
            g = g[tot]
            h = hinh_hoc(g)
            ra.append(pd.DataFrame({"vm": v, "o": o, **{c: h[c].astype(np.float32) if c not in ("cx", "cy") else h[c] for c in h},
                                    "conf": kh.confidence.values[m][tot], "kc_tin": d[m][tot].astype(np.float32), "wkb": shapely.to_wkb(g)}))
        if n_doc % 5_000_000 == 0:
            log(f"  T0c {o}: đọc {n_doc / 1e6:.0f} triệu dòng, giữ {sum(len(r) for r in ra):,} ({time.time() - t0:.0f} s, "
                f"RAM tiến trình {psutil.Process().memory_info().rss / 1e9:.2f} GB)")
    cot = ["vm", "o", "cx", "cy", "dt", "cv", "L", "W", "goc", "dt_loi", "conf", "kc_tin", "wkb"]
    D = pd.concat(ra, ignore_index=True) if ra else pd.DataFrame({c: [] for c in cot})
    D = D.sort_values(["vm", "cx"], kind="stable").reset_index(drop=True)
    from khoa_nang import kiem_dia
    kiem_dia(T.GOC_T, 3.0)
    D.to_parquet(dich + ".tmp.parquet", row_group_size=100_000)
    import pyarrow.parquet as pq
    assert pq.ParquetFile(dich + ".tmp.parquet").metadata.num_rows == len(D), "số dòng file ghi không khớp"
    os.replace(dich + ".tmp.parquet", dich)
    if n_doc > 0:      # giao việc T0 (sửa): lọc xong, đã kiểm số dòng → được xóa csv.gz gốc (tải lại được)
        os.remove(nguon); log(f"T0c {o}: đã kiểm số dòng ({len(D):,}) → XÓA file gốc {nguon} để lấy lại chỗ")
    log(f"T0c {o}: đọc {n_doc:,} dòng → qua lưới thô {n_tho:,} → giữ {len(D):,} công trình ≤ {T.BK:.0f} m quanh tin "
        f"(loại {n_doc - len(D):,}: xa tin; trong đó {n_hong:,} hình hỏng hoặc < 1 m²); theo vùng: {D.vm.value_counts().to_dict()}; "
        f"{os.path.getsize(dich) / 1e6:.0f} MB; {time.time() - t0:.0f} s")


with buoc_nang(f"geo_t:loc_{o}", ram_gb=1.2):
    chay()

# geo_t T1a: rút các đường OSM (đã trích ở geo_q: data/interim/geo_q/osm/duong.parquet) có đoạn cách một tin ≤ 250 m.
# Đọc theo lô để đỡ RAM. Ra data/interim/geo_t/duong_gan.parquet (highway, wkb UTM). Không dùng giá.
# Chạy: python src/geo/t1a_duong.py
import sys, os, time
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, shapely, pyarrow.parquet as pq
import t_lib as T
from q_lib import BO_HIGHWAY
from q_osm import utm
from khoa_nang import buoc_nang

log = T.Log(T.RES + "t_log.txt")
dich = T.GOC_T + "duong_gan.parquet"
if os.path.exists(dich):
    log("T1a: đã có, bỏ qua"); sys.exit(0)
t0 = time.time()
with buoc_nang("geo_t:duong_gan", ram_gb=1.2):
    b = T.nap_tin()
    P = shapely.points(b[["X", "Y"]].values)
    cay_tin = shapely.STRtree(P)
    ra = []; n_doc = 0
    f = pq.ParquetFile("data/interim/geo_q/osm/duong.parquet")
    for lo in f.iter_batches(batch_size=40_000, columns=["highway", "lon", "lat"]):
        d = lo.to_pandas(); n_doc += len(d)
        d = d[~d.highway.isin(BO_HIGHWAY)].reset_index(drop=True)
        if len(d) == 0:
            continue
        n = d.lat.map(len).values
        x, y = utm(np.concatenate(d.lon.values), np.concatenate(d.lat.values))
        g = shapely.linestrings(np.c_[x, y], indices=np.repeat(np.arange(len(d)), n))
        ig, _ = cay_tin.query(g, predicate="dwithin", distance=250.0)      # hàng 0 = chỉ số đường, hàng 1 = chỉ số tin
        giu = np.unique(ig)
        if len(giu):
            ra.append(pd.DataFrame({"highway": d.highway.values[giu], "wkb": shapely.to_wkb(g[giu])}))
    D = pd.concat(ra, ignore_index=True)
    T.ghi_pq(D, dich)
    log(f"T1a: đọc {n_doc:,} way → giữ {len(D):,} đường có đoạn ≤ 250 m quanh tin ({os.path.getsize(dich) / 1e6:.0f} MB; {time.time() - t0:.0f} s)")

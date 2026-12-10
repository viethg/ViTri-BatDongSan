# geo_w phần E: đường dây điện cao thế. Trích way power=line từ PBF Geofabrik đã có (CHỈ ĐỌC, hai lượt: way rồi nút; không cần chỉ mục nút),
#   cờ "có đường dây power=line trong 50 m" (khoảng cách thẳng từ tọa độ BĐS). Số chính: có so với không.
# Chạy: python src/geo/w3_dien.py → results/geo/w_dt_dien_line.parquet (hình học đường dây), w_dt_dien.parquet, w_E.csv
import sys, os, json, time
sys.path.insert(0, "src/geo")
import w_lib
import numpy as np, pandas as pd, shapely
from q_lib import PBF, ghi_pq
from q_osm import utm

log = w_lib.Log("results/geo/w_log.txt")
t0 = time.time()
log(f"\n===== geo_w phần E (đường dây điện cao thế trong 50 m) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
F_LINE = "results/geo/w_dt_dien_line.parquet"; F_DT = "results/geo/w_dt_dien.parquet"
if not os.path.exists(F_LINE):
    import osmium

    class W(osmium.SimpleHandler):
        def __init__(s):
            super().__init__(); s.w = []

        def way(s, w):
            if w.tags.get("power") == "line":
                s.w.append((w.id, w.tags.get("voltage"), [n.ref for n in w.nodes]))

    hw = W(); hw.apply_file(PBF)
    can = set(r for _, _, nd in hw.w for r in nd)
    log(f"Lượt 1: {len(hw.w):,} way power=line, {len(can):,} nút cần tọa độ ({time.time() - t0:.0f} s)")

    class N(osmium.SimpleHandler):
        def __init__(s):
            super().__init__(); s.xy = {}

        def node(s, n):
            if n.id in can:
                s.xy[n.id] = (n.location.lon, n.location.lat)

    hn = N(); hn.apply_file(PBF)
    log(f"Lượt 2: có tọa độ {len(hn.xy):,}/{len(can):,} nút ({time.time() - t0:.0f} s)")
    rows = []
    for wid, vol, nd in hw.w:
        p = [hn.xy[r] for r in nd if r in hn.xy]
        if len(p) >= 2:
            rows.append({"way_id": wid, "voltage": vol, "lon": [q[0] for q in p], "lat": [q[1] for q in p]})
    ghi_pq(pd.DataFrame(rows), F_LINE)
L = pd.read_parquet(F_LINE)
n = L.lat.map(len).values
x, y = utm(np.concatenate(L.lon.values), np.concatenate(L.lat.values))
G = shapely.linestrings(np.c_[x, y], indices=np.repeat(np.arange(len(L)), n))
log(f"Đường dây power=line cả nước: {len(L):,} way, tổng dài {shapely.length(G).sum() / 1000:,.0f} km")
K = w_lib.Khung(log); b = K.b
P = shapely.points(b[["X", "Y"]].values)
(ip, ig), d = shapely.STRtree(G).query_nearest(P, max_distance=2000, return_distance=True, all_matches=False)
kc = np.full(len(b), np.inf); kc[ip] = d
co = (kc <= 50).astype(float)
ghi_pq(pd.DataFrame({"listing_id": b.listing_id.values, "kc_day_dien_m": np.where(np.isfinite(kc), kc, np.nan), "day_dien_50m": co}), F_DT)
log(f"Tin có đường dây cao thế trong 50 m: {int(co.sum()):,} ({co.mean():.2%}); trong 100 m: {int((kc <= 100).sum()):,}; trong 200 m: {int((kc <= 200).sum()):,}")
R = K.chay("E", "E_dien50", "Đường dây điện cao thế trong 50 m", co, [dict(ma_so="dien_50", so_sanh="có so với không", vai="chinh", w={"x": 1})])
w_lib.gop("E", [R], log)
log(f"Phần E xong ({time.time() - t0:.0f} s)")

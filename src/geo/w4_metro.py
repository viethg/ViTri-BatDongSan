# geo_w phần C: ga metro TP. HCM (tuyến 1, 14 ga). Nguồn: data/external/osm_vin/metro.json (OSM qua Overpass, đã có từ trước; chỉ đọc),
#   ga có network = "Ho Chi Minh City Metro" và station = subway. Cờ "trong 500 m quanh ga" (khoảng cách thẳng). Dưới 50 đơn vị thay đổi bên trong
#   thì chỉ báo số đếm (w_lib tự xử lý).
# Chạy: python src/geo/w4_metro.py → results/geo/w_dt_metro.parquet, w_C.csv
import sys, json, time
sys.path.insert(0, "src/geo")
import w_lib
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from q_lib import ghi_pq
from q_osm import utm

log = w_lib.Log("results/geo/w_log.txt")
t0 = time.time()
log(f"\n===== geo_w phần C (ga metro tuyến 1 TP. HCM, 500 m) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
el = json.load(open("data/external/osm_vin/metro.json", encoding="utf-8"))["elements"]
ga = []
for e in el:
    t = e.get("tags", {})
    if t.get("station") == "subway" and t.get("network") == "Ho Chi Minh City Metro":
        c = e if "lat" in e else e.get("center")
        if c:
            ga.append((t.get("name"), c["lon"], c["lat"]))
ga = pd.DataFrame(ga, columns=["ten", "lon", "lat"]).drop_duplicates("ten")
log(f"{len(ga)} ga metro TP. HCM trong OSM (tuyến 1 có 14 ga): {', '.join(ga.ten)}")
gx, gy = utm(ga.lon.values, ga.lat.values)
K = w_lib.Khung(log); b = K.b
kc, _ = cKDTree(np.c_[gx, gy]).query(b[["X", "Y"]].values)
co = (kc <= 500).astype(float)
ghi_pq(pd.DataFrame({"listing_id": b.listing_id.values, "kc_ga_m": kc, "ga_500m": co}), "results/geo/w_dt_metro.parquet")
log(f"Tin trong 500 m quanh ga: {int(co.sum()):,}; trong 1.000 m: {int((kc <= 1000).sum()):,} (TP. HCM cũ có {int(K.hcm.sum()):,} tin)")
R = K.chay("C", "C_metro500", "Trong 500 m quanh ga metro tuyến 1 TP. HCM", co, [dict(ma_so="metro_500", so_sanh="có so với không", vai="chinh", w={"x": 1})])
w_lib.gop("C", [R], log)
log(f"Phần C xong ({time.time() - t0:.0f} s)")

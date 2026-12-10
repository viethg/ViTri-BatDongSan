# geo_g G1: kiểm 30 đơn vị ngẫu nhiên mức đường mỗi thành phố (seed 42) — bảng để đọc tay + luật tự động:
#   (a) điểm đơn vị nằm trong phường của tin (nới 300 m, như giáp ranh)? (b) đường OSM có tên gần điểm nhất có cùng khóa tên với đơn vị?
#   (c) khoảng cách điểm → tâm phường so với bán kính tương đương của phường (r = √(diện tích/π)); "xa" nếu > 2r.
#   Luật "sai": (a) không đạt, hoặc (b) không đạt và đường cùng tên cách điểm > 50 m. Không có tọa độ tin, không giá.
# Ra: results/geo/g1_kiem_30_{tp}.csv; tóm tắt vào results/geo/g_log.txt
# Chạy: python src/geo/g1_kiem.py hcm|hn
import sys
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd, shapely
from street_norm import norm_key
from g_lib import TP, CRS_M, ROOT_IN, NFC, ghi_csv, Log

tp = sys.argv[1]; log = Log("results/geo/g_log.txt")
u = pd.read_parquet(f"{ROOT_IN}{tp}_don_vi.parquet"); pts = pd.read_parquet(f"{ROOT_IN}{tp}_diem.parquet")
P = pd.read_parquet(f"{ROOT_IN}{tp}_phuong.parquet").set_index("phuong")
xy = pts.groupby("unit_id")[["x", "y"]].mean()
cand = u[u.unit_id.isin(xy.index)].reset_index(drop=True)
mau = cand.iloc[np.random.default_rng(42).permutation(len(cand))[:30]].copy()
rr = pd.read_parquet(f"{ROOT_IN}{tp}_duong.parquet"); rr = rr[rr.name.notna()].reset_index(drop=True)
rg = gpd.GeoSeries(shapely.from_wkb(rr.wkb.values), crs=4326).to_crs(CRS_M).values
rkey = rr.name.map(lambda s: norm_key(NFC(s))).values
tree = shapely.STRtree(rg)
out = []
for r in mau.itertuples():
    x, y = xy.loc[r.unit_id]; p = shapely.Point(x, y)
    wg = shapely.from_wkb(P.wkb[r.phuong]); tam = wg.representative_point() if P.nguon_phuong[r.phuong] != "dia_danh" else wg.centroid
    req = np.sqrt(wg.area / np.pi)
    j = tree.query_nearest(p, return_distance=True)
    jn, dn = (j[0][1][0] if np.ndim(j[0]) == 2 else j[0][0]), j[1][0]
    cung = np.flatnonzero(rkey == r.key)
    d_cung = float(shapely.distance(p, rg[cung]).min()) if len(cung) else np.nan
    ll = gpd.GeoSeries([p], crs=CRS_M).to_crs(4326).iloc[0]
    a = wg.buffer(300).contains(p); b = rkey[jn] == r.key or (d_cung <= 50)
    out.append(dict(unit_id=r.unit_id, ten_duong=r.street_name, phuong=r.phuong, nguon_phuong=r.nguon_phuong, ly_do=r.ly_do, n_tin=r.n_tin,
                    chieu_dai_m=round(r.chieu_dai_m), lat=round(ll.y, 5), lon=round(ll.x, 5),
                    trong_phuong_300m=bool(a), duong_gan_nhat=NFC(rr.name[jn]), kc_duong_gan_nhat_m=round(dn, 1), kc_duong_cung_ten_m=round(d_cung, 1),
                    kc_tam_phuong_m=round(p.distance(tam)), ban_kinh_tuong_duong_m=round(req), xa_tam=bool(p.distance(tam) > 2 * req),
                    sai=bool((not a) or (not b))))
o = pd.DataFrame(out)
ghi_csv(o, f"results/geo/g1_kiem_30_{tp}.csv")
log(f"g1_kiem {tp}: 30 đơn vị — sai theo luật {int(o.sai.sum())}; ngoài phường (nới 300 m) {int((~o.trong_phuong_300m).sum())}; "
    f"đường gần nhất khác tên (đường cùng tên > 50 m) {int((o.kc_duong_cung_ten_m > 50).sum())}; xa tâm phường > 2r {int(o.xa_tam.sum())}; "
    f"nguồn ranh giới {o.nguon_phuong.value_counts().to_dict()}")

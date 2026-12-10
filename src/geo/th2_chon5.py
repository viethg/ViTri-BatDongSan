"""geo_thua bước 2a (điểm 505): chọn tối đa 5 điểm trong th_mau.csv ở 5 quận cũ khác nhau (ranh Kontur cấp 7),
theo thứ tự thu_tu, bỏ điểm đã gọi. Ra: data/raw/geo_thua/tham5.csv (ngoài git). Chỉ in tên quận và số đếm."""
import json, os
import pandas as pd, geopandas as gpd
m = pd.read_csv("data/raw/geo_thua/mau_toa.csv")
da = {json.loads(l)["listing_id"] for l in open("data/raw/geo_thua/thua.jsonl", encoding="utf-8") if l.strip()}
g = gpd.GeoDataFrame(m, geometry=gpd.points_from_xy(m.lon, m.lat), crs=4326)
kb = gpd.read_file("data/external/kontur/kontur_boundaries_VN_20230628.gpkg", columns=["name", "admin_level"])
kb = kb[kb.admin_level == 7][["name", "geometry"]].rename(columns={"name": "quan"})
g = gpd.sjoin(g, kb, how="left", predicate="within").drop_duplicates("thu_tu").sort_values("thu_tu")
print("so quan trong 50 diem:", g.quan.nunique(), "| khong gan duoc quan:", int(g.quan.isna().sum()))
chon, qd = [], set()
for r in g.itertuples():
    if r.listing_id in da or pd.isna(r.quan) or r.quan in qd:
        continue
    chon.append(r.thu_tu); qd.add(r.quan)
    if len(chon) == 5:
        break
t = g[g.thu_tu.isin(chon)][["thu_tu", "listing_id", "loai", "lat", "lon", "dien_tich_tin", "quan"]]
t.to_csv("data/raw/geo_thua/tham5.csv", index=False, encoding="utf-8-sig")
print("chon", len(t), "diem, thu_tu", sorted(chon), "quan", sorted(qd))

"""geo_b B2 — kiểm tọa độ mẫu có phải của từng tin không.
Chạy từ thư mục gốc:  python src/geo/b2_kiem_toa.py
Vào: results/geo/b2_mau_tin.csv ; data/external/osm/osm_named_highways_danang.gpkg
Ra:  results/geo/b2_kiem_toa.csv (từng tin: cờ, khoảng cách tới đường có tên trong tin)
     results/geo/b2_kiem_toa_tom_tat.csv
Phép kiểm: (1) có tọa độ khác 0; (2) nằm trong khung Đà Nẵng; (3) trùng tọa độ giữa các tin;
(4) khoảng cách tới đường OSM mang tên đường nêu trong tin (tên trích tay từ tiêu đề Homedy — không có trường địa chỉ;
    Meeyland lấy từ addressCrawl "Đường X, Phường Y").
"""
import sys, re
sys.path.insert(0, "src/lib")
import pandas as pd, geopandas as gpd
from shapely.geometry import Point
from street_norm import norm_key

# Homedy: tên đường đọc từ tiêu đề (chỉ số dòng trong b2_mau_tin.csv phần homedy, theo ma_tin)
HOMEDY_DUONG = {"3228358": "Lê Văn Hưu", "3169160": "Thạch Sơn 3", "2939541": "Nguyễn Văn Cừ", "3082582": "Thạch Sơn 7"}

def main():
    d = pd.read_csv("results/geo/b2_mau_tin.csv", dtype={"ma_tin": str})
    def duong(r):
        if r.nguon == "homedy":
            return HOMEDY_DUONG.get(str(r.ma_tin))
        m = re.match(r"Đường ([^,]+),", str(r.vi_tri_chu or ""))
        return m.group(1).strip() if m else None
    d["duong"] = d.apply(duong, axis=1)
    d["co_toa"] = d.lat.notna() & (d.lat.abs() > 1)
    d["trong_dn"] = d.co_toa & d.lat.between(15.9, 16.25) & d.lon.between(107.8, 108.35)
    d["trung"] = d.duplicated(["nguon", "lat", "lon"], keep=False) & d.co_toa
    osm = gpd.read_file("data/external/osm/osm_named_highways_danang.gpkg")
    col = "name" if "name" in osm.columns else [c for c in osm.columns if "name" in c.lower()][0]
    osm["key"] = osm[col].map(norm_key)
    osm = osm.to_crs(32649)
    kc = []
    for r in d.itertuples():
        if not (r.trong_dn and r.duong):
            kc.append(None); continue
        g = osm[osm.key == norm_key(r.duong)]
        if g.empty:
            kc.append(-1); continue
        p = gpd.GeoSeries([Point(r.lon, r.lat)], crs=4326).to_crs(32649).iloc[0]
        kc.append(round(float(g.distance(p).min()), 1))
    d["kc_toi_duong_m"] = kc
    d.to_csv("results/geo/b2_kiem_toa.csv", index=False, encoding="utf-8-sig")
    tt = d.groupby("nguon").apply(lambda g: pd.Series({
        "n_mau": len(g), "co_toa": int(g.co_toa.sum()), "trong_DN": int(g.trong_dn.sum()),
        "ngoai_DN_hoac_0": int((~g.trong_dn).sum()), "so_toa_khac_nhau_trong_DN": g[g.trong_dn][["lat", "lon"]].drop_duplicates().shape[0],
        "tin_trung_toa": int(g.trung.sum()), "co_ten_duong_de_do": int(pd.Series(g.kc_toi_duong_m).notna().sum()),
        "kc_trung_vi_m": pd.Series([x for x in g.kc_toi_duong_m if x is not None and x >= 0]).median(),
        "kc_max_m": pd.Series([x for x in g.kc_toi_duong_m if x is not None and x >= 0]).max()}))
    tt.to_csv("results/geo/b2_kiem_toa_tom_tat.csv", encoding="utf-8-sig")
    print(tt.T.to_string())
    print(d[["nguon", "duong", "trong_dn", "trung", "kc_toi_duong_m"]].to_string())

if __name__ == "__main__":
    main()

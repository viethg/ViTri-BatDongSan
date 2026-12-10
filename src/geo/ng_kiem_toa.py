"""geo_ng — kiểm chất lượng tọa độ trên mẫu nhỏ (giao việc 20261209_geo_ng, phần A; ngưỡng đặt trước ở điểm 497).
Chạy: python src/geo/ng_kiem_toa.py
Vào : data/raw/geo_ng/mau_<trang>.csv (ng_mau.py)
      OSM đường có tên: Đà Nẵng data/external/osm/osm_named_highways_danang.gpkg; TP. HCM, Hà Nội data/interim/geo_q/osm/duong.parquet
      Ranh phường cũ: data/external/kontur/kontur_boundaries_VN_20230628.gpkg (admin_level 10)
Ra  : results/geo/ng_kiem_toa.csv (số tổng hợp theo trang × thành phố)
      data/raw/geo_ng/kiem_toa_tung_tin.csv (cờ từng tin, ngoài git; không in ra báo cáo)
Phép kiểm:
 (1) rơi ngoài thành phố (khung bao thành phố mới sau sáp nhập 2025);
 (2) khoảng cách tới đường OSM mang tên đường ghi trong tin (≤ 50 m?);
 (3) tin cùng (đường, phường) có tọa độ trùng (< 5 m) — phép phân biệt chính (mã hóa từ chữ → mọi tin cùng đường về một điểm);
 (4) trùng tâm phường: cách tâm đa giác phường cũ cùng tên ≤ 100 m.
Ngưỡng "tốt": ≥ 50% tin đo được cách đường ≤ 50 m VÀ ≤ 20% tin trong nhóm cùng (đường, phường) trùng tọa độ VÀ ≥ 3.000 tin ở ≥ 1 thành phố.
"""
import sys, re, glob, os
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import Point, LineString
from street_norm import norm_key

KHUNG = {"DN": (14.9, 16.4, 107.2, 108.9), "HCM": (10.3, 11.8, 106.3, 107.65), "HN": (20.5, 21.45, 105.25, 106.05)}
EPSG = {"DN": 32649, "HCM": 32648, "HN": 32648}
KHUNG_OSM = {"HCM": (10.3, 11.3, 106.3, 107.1), "HN": (20.5, 21.45, 105.25, 106.05)}


def tach(trang, vt):
    """→ (tên đường, tên phường) từ chữ địa chỉ trong tin."""
    vt = str(vt or "")
    if trang == "guland":
        m = re.match(r"\s*(?:Đường|Phố)\s+(.+?)\s*,\s*(?:Phường|Xã|Thị trấn)\s+(.+?)\s*,", vt)
        if m:
            return m.group(1), m.group(2)
        m = re.search(r"(?:Phường|Xã|Thị trấn)\s+(.+?)\s*,", vt)
        return None, (m.group(1) if m else None)
    p = [x.strip() for x in vt.split(",") if x.strip()]
    if len(p) >= 3:
        return p[0], p[1]
    if len(p) == 2:
        return None, p[0]
    return None, None


def osm_duong(tp, keys):
    if tp == "DN":
        g = gpd.read_file("data/external/osm/osm_named_highways_danang.gpkg")
        col = "name" if "name" in g.columns else [c for c in g.columns if "name" in c.lower()][0]
        g["key"] = g[col].map(norm_key)
        return g[g.key.isin(keys)][["key", "geometry"]].to_crs(EPSG[tp])
    ten = pd.read_parquet("data/interim/geo_q/osm/duong.parquet", columns=["name"])["name"].dropna().unique()
    raw = [t for t in ten if norm_key(t) in keys]
    if not raw:
        return gpd.GeoDataFrame({"key": [], "geometry": []}, crs=EPSG[tp])
    d = pd.read_parquet("data/interim/geo_q/osm/duong.parquet", columns=["name", "lat", "lon"], filters=[("name", "in", raw)])
    S, N, W, E = KHUNG_OSM[tp]
    geo, k = [], []
    for r in d.itertuples():
        la, lo = np.asarray(r.lat), np.asarray(r.lon)
        if len(la) < 2 or not ((la.mean() > S) & (la.mean() < N) & (lo.mean() > W) & (lo.mean() < E)):
            continue
        geo.append(LineString(zip(lo, la))); k.append(norm_key(r.name))
    return gpd.GeoDataFrame({"key": k}, geometry=geo, crs=4326).to_crs(EPSG[tp])


def main():
    d = pd.concat([pd.read_csv(f, dtype={"ma_tin": str}) for f in sorted(glob.glob("data/raw/geo_ng/mau_*.csv")) if not f.endswith("_loai.csv")], ignore_index=True)
    d = d.drop_duplicates(["trang", "tp", "ma_tin"])
    d[["duong", "phuong"]] = [tach(t, v) for t, v in zip(d.trang, d.vi_tri)]
    d["k_duong"] = d.duong.map(lambda x: norm_key(x) if isinstance(x, str) else None)
    d["k_phuong"] = d.phuong.map(lambda x: norm_key(x) if isinstance(x, str) else None)
    d["co_toa"] = d.lat.notna() & (d.lat.abs() > 1)
    d["trong_tp"] = [bool(c) and KHUNG[t][0] <= a <= KHUNG[t][1] and KHUNG[t][2] <= o <= KHUNG[t][3]
                     for c, t, a, o in zip(d.co_toa, d.tp, d.lat.fillna(0), d.lon.fillna(0))]
    kb = gpd.read_file("data/external/kontur/kontur_boundaries_VN_20230628.gpkg", columns=["name", "admin_level"])
    kb = kb[kb.admin_level == 10].copy()
    kb["k"] = kb["name"].str.replace(r"^(Phường|Xã|Thị trấn)\s+", "", regex=True).map(norm_key)
    d["kc_duong_m"] = np.nan; d["kc_tam_phuong_m"] = np.nan; d["trung_cung_nhom"] = np.nan; d["trung_bat_ky"] = np.nan; d["trong_dung_phuong"] = np.nan
    for tp in d.tp.unique():
        m = d.tp.eq(tp) & d.trong_tp
        if not m.any():
            continue
        pts = gpd.GeoSeries([Point(o, a) for a, o in zip(d.loc[m, "lat"], d.loc[m, "lon"])], index=d.index[m], crs=4326).to_crs(EPSG[tp])
        osm = osm_duong(tp, set(d.loc[m, "k_duong"].dropna()))
        for i, p in pts.items():
            g = osm[osm.key == d.at[i, "k_duong"]] if isinstance(d.at[i, "k_duong"], str) else osm.iloc[:0]
            if len(g):
                d.at[i, "kc_duong_m"] = round(float(g.distance(p).min()), 1)
        # tâm phường: đa giác phường cùng tên gần điểm nhất (trong 15 km)
        kbp = kb.to_crs(EPSG[tp])
        for i, p in pts.items():
            g = kbp[kbp.k == d.at[i, "k_phuong"]] if isinstance(d.at[i, "k_phuong"], str) else kbp.iloc[:0]
            if len(g):
                c = g.geometry.centroid; kc = c.distance(p)
                if kc.min() < 15000:
                    d.at[i, "kc_tam_phuong_m"] = round(float(kc.min()), 1)
                    d.at[i, "trong_dung_phuong"] = float(g.geometry.iloc[int(np.argmin(kc.values))].buffer(200).contains(p))
        # trùng tọa độ (< 5 m)
        for tr in d.loc[m, "trang"].unique():
            idx = [i for i in pts.index if d.at[i, "trang"] == tr]
            xy = np.array([[pts[i].x, pts[i].y] for i in idx])
            if len(xy) < 2:
                continue
            D = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1)); np.fill_diagonal(D, np.inf)
            kd = [(d.at[i, "k_duong"] if isinstance(d.at[i, "k_duong"], str) else None,
                   d.at[i, "k_phuong"] if isinstance(d.at[i, "k_phuong"], str) else None) for i in idx]
            for a, i in enumerate(idx):
                d.at[i, "trung_bat_ky"] = float(D[a].min() < 5)
                cung = [b for b in range(len(idx)) if b != a and kd[b] == kd[a] and kd[a][0]]
                if cung:
                    d.at[i, "trung_cung_nhom"] = float(D[a, cung].min() < 5)
    os.makedirs("data/raw/geo_ng", exist_ok=True)
    d.drop(columns=["url"], errors="ignore").to_csv("data/raw/geo_ng/kiem_toa_tung_tin.csv", index=False, encoding="utf-8-sig")

    def tt(g):
        kc = g.kc_duong_m.dropna(); tn = g.trung_cung_nhom.dropna(); tpw = g.kc_tam_phuong_m.dropna()
        return pd.Series({
            "n_mau": len(g), "n_co_toa": int(g.co_toa.sum()), "n_trong_tp": int(g.trong_tp.sum()),
            "n_ngoai_tp": int((g.co_toa & ~g.trong_tp).sum()),
            "n_co_ten_duong": int(g.k_duong.map(lambda x: isinstance(x, str)).sum()), "n_do_kc_duong": len(kc),
            "kc_duong_trung_vi_m": round(kc.median(), 1) if len(kc) else np.nan,
            "ty_le_kc_le_50m": round((kc <= 50).mean(), 3) if len(kc) else np.nan,
            "ty_le_kc_le_100m": round((kc <= 100).mean(), 3) if len(kc) else np.nan,
            "ty_le_kc_le_200m": round((kc <= 200).mean(), 3) if len(kc) else np.nan,
            "n_trong_nhom_cung_duong_phuong": len(tn), "n_trung_trong_nhom": int(tn.sum()),
            "ty_le_trung_cung_duong_phuong": round(tn.mean(), 3) if len(tn) else np.nan,
            "ty_le_trung_bat_ky": round(g.trung_bat_ky.dropna().mean(), 3) if g.trung_bat_ky.notna().any() else np.nan,
            "n_do_tam_phuong": len(tpw),
            "ty_le_trong_dung_phuong_dem200m": round(g.trong_dung_phuong.dropna().mean(), 3) if g.trong_dung_phuong.notna().any() else np.nan,
            "kc_duong_trung_vi_m_tin_dung_phuong": round(g.loc[g.trong_dung_phuong.eq(1), "kc_duong_m"].median(), 1) if g.trong_dung_phuong.eq(1).any() else np.nan,
            "ty_le_kc_le_50m_tin_dung_phuong": round((g.loc[g.trong_dung_phuong.eq(1), "kc_duong_m"].dropna() <= 50).mean(), 3) if g.loc[g.trong_dung_phuong.eq(1), "kc_duong_m"].notna().any() else np.nan, "n_trung_tam_phuong_100m": int((tpw <= 100).sum()),
            "so_toa_khac_nhau": int(g[g.trong_tp][["lat", "lon"]].round(5).drop_duplicates().shape[0]),
            "n_toa_lap_nhieu_nhat": int(g[g.co_toa][["lat", "lon"]].round(5).value_counts().max()) if g.co_toa.any() else 0,
            "n_ngoai_tp_cung_mot_diem": int(g[g.co_toa & ~g.trong_tp][["lat", "lon"]].round(4).value_counts().max()) if (g.co_toa & ~g.trong_tp).any() else 0})
    kq = d.groupby(["trang", "tp"]).apply(tt).reset_index()
    kq["dat_kc"] = kq.ty_le_kc_le_50m >= 0.5
    kq["dat_trung"] = kq.ty_le_trung_cung_duong_phuong <= 0.2
    kq.to_csv("results/geo/ng_kiem_toa.csv", index=False, encoding="utf-8-sig")
    print(kq.T.to_string())


if __name__ == "__main__":
    main()

"""geo_gl bước 1c: kiểm chất lượng tọa độ guland trên mẫu 100 tin/thành phố (ngưỡng điểm 508 = điểm 497).
Vào: data/raw/guland/gl_mau.csv ; OSM (như ng_kiem_toa) ; ranh phường cũ Kontur.
Ra : results/geo/gl_kiem_toa.csv (tổng hợp theo thành phố) ; data/raw/guland/gl_kiem_tung_tin.csv (ngoài git).
Đường tham chiếu = đường của TRANG (slug), phường = phường cũ trong thẻ tin.
Ngưỡng "tốt": ≥ 50% tin đo được cách đường ≤ 50 m VÀ ≤ 20% tin trong nhóm cùng (đường, phường) trùng tọa độ (< 5 m).
Chạy: python src/geo/gl2_kiem.py"""
import sys, math
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import Point
from street_norm import norm_key
from ng_kiem_toa import tach, osm_duong, KHUNG, EPSG


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - s) / d, 3), round((c + s) / d, 3))


def main():
    d = pd.read_csv("data/raw/guland/gl_mau.csv", dtype={"ma_tin": str})
    d[["duong_the", "phuong"]] = [tach("guland", v) for v in d.dia_chi_cu]
    d["k_duong"] = d.duong_trang_key.astype(str).str.strip()
    d["k_duong_the"] = d.duong_the.map(lambda x: norm_key(x) if isinstance(x, str) else None)
    d["k_phuong"] = d.phuong.map(lambda x: norm_key(x) if isinstance(x, str) else None)
    d["duong_the_khop_trang"] = d.k_duong_the == d.k_duong
    d["trong_tp"] = [KHUNG[t][0] <= a <= KHUNG[t][1] and KHUNG[t][2] <= o <= KHUNG[t][3] for t, a, o in zip(d.tp, d.lat, d.lon)]
    kb = gpd.read_file("data/external/kontur/kontur_boundaries_VN_20230628.gpkg", columns=["name", "admin_level"])
    kb = kb[kb.admin_level == 10].copy()
    kb["k"] = kb["name"].str.replace(r"^(Phường|Xã|Thị trấn)\s+", "", regex=True).map(norm_key)
    for c in ["kc_duong_m", "kc_tam_phuong_m", "trong_dung_phuong", "trung_cung_nhom", "trung_bat_ky"]:
        d[c] = np.nan
    for tp in d.tp.unique():
        m = d.tp.eq(tp) & d.trong_tp
        pts = gpd.GeoSeries([Point(o, a) for a, o in zip(d.loc[m, "lat"], d.loc[m, "lon"])], index=d.index[m], crs=4326).to_crs(EPSG[tp])
        osm = osm_duong(tp, set(d.loc[m, "k_duong"]))
        kbp = kb.to_crs(EPSG[tp])
        for i, p in pts.items():
            g = osm[osm.key == d.at[i, "k_duong"]]
            if len(g):
                d.at[i, "kc_duong_m"] = round(float(g.distance(p).min()), 1)
            kp = d.at[i, "k_phuong"]
            if isinstance(kp, str):
                g = kbp[kbp.k == kp]
                if len(g):
                    kc = g.geometry.centroid.distance(p)
                    if kc.min() < 15000:
                        j = int(np.argmin(kc.values))
                        d.at[i, "kc_tam_phuong_m"] = round(float(kc.iloc[j]), 1)
                        d.at[i, "trong_dung_phuong"] = float(g.geometry.iloc[j].buffer(200).contains(p))
        idx = list(pts.index); xy = np.array([[pts[i].x, pts[i].y] for i in idx])
        D = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1)); np.fill_diagonal(D, np.inf)
        kd = [(d.at[i, "k_duong"], d.at[i, "k_phuong"] if isinstance(d.at[i, "k_phuong"], str) else None) for i in idx]
        for a, i in enumerate(idx):
            d.at[i, "trung_bat_ky"] = float(D[a].min() < 5)
            cung = [b for b in range(len(idx)) if b != a and kd[b] == kd[a] and kd[a][1]]
            if cung:
                d.at[i, "trung_cung_nhom"] = float(D[a, cung].min() < 5)
    d.drop(columns=["url"], errors="ignore").to_csv("data/raw/guland/gl_kiem_tung_tin.csv", index=False, encoding="utf-8-sig")

    def tt(g):
        kc = g.kc_duong_m.dropna(); tn = g.trung_cung_nhom.dropna(); k50 = int((kc <= 50).sum())
        kck = g.loc[g.duong_the_khop_trang, "kc_duong_m"].dropna()
        return pd.Series({
            "n_mau": len(g), "n_trang_duong": g.trang_duong.nunique(), "n_ngoai_tp": int((~g.trong_tp).sum()),
            "ty_le_duong_the_khop_duong_trang": round(g.duong_the_khop_trang.mean(), 3),
            "n_do_kc_duong": len(kc), "kc_duong_trung_vi_m": round(kc.median(), 1) if len(kc) else np.nan,
            "n_kc_le_50m": k50, "ty_le_kc_le_50m": round(k50 / len(kc), 3) if len(kc) else np.nan,
            "ktc95_ty_le_kc_le_50m": str(wilson(k50, len(kc))),
            "ty_le_kc_le_100m": round((kc <= 100).mean(), 3) if len(kc) else np.nan,
            "ty_le_kc_le_200m": round((kc <= 200).mean(), 3) if len(kc) else np.nan,
            "n_do_kc_duong_the_khop": len(kck), "ty_le_kc_le_50m_duong_the_khop": round((kck <= 50).mean(), 3) if len(kck) else np.nan,
            "n_trong_nhom_cung_duong_phuong": len(tn), "n_trung_trong_nhom": int(tn.sum()),
            "ty_le_trung_cung_duong_phuong": round(tn.mean(), 3) if len(tn) else np.nan,
            "ty_le_trung_bat_ky": round(g.trung_bat_ky.dropna().mean(), 3),
            "n_do_phuong": int(g.trong_dung_phuong.notna().sum()),
            "ty_le_trong_dung_phuong_dem200m": round(g.trong_dung_phuong.dropna().mean(), 3) if g.trong_dung_phuong.notna().any() else np.nan,
            "n_trung_tam_phuong_100m": int((g.kc_tam_phuong_m <= 100).sum())})
    kq = d.groupby("tp").apply(tt).T
    for tp in kq.columns:
        a = kq.at["ty_le_kc_le_50m", tp]; b = kq.at["ty_le_trung_cung_duong_phuong", tp]
        kq.at["dat_kc_ge_50", tp] = bool(a >= 0.5); kq.at["dat_trung_le_20", tp] = bool(b <= 0.2) if b == b else "khong_do_duoc"
        kq.at["dat_nguong_508", tp] = bool(a >= 0.5 and b == b and b <= 0.2)
    kq.to_csv("results/geo/gl_kiem_toa.csv", encoding="utf-8-sig")
    print(kq.to_string())


if __name__ == "__main__":
    main()

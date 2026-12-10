"""geo_gl bước 1d — PHÂN TÍCH SAU (không thuộc luật điểm 508): mô tả các cụm trùng tọa độ.
Gộp "tin đăng lại": các tin cùng thành phố, cùng đường tham chiếu, cách nhau < 5 m VÀ cùng diện tích và cùng giá → coi là một BĐS, giữ 1 tin.
Tính lại tỉ lệ trùng trong nhóm cùng (đường, phường) sau khi gộp. Chỉ in số tổng hợp.
Vào: data/raw/guland/gl_kiem_tung_tin.csv (gl2_kiem.py). Ra: results/geo/gl_kiem_phu.csv
Chạy: python src/geo/gl3_phu.py"""
import numpy as np, pandas as pd, geopandas as gpd

d = pd.read_csv("data/raw/guland/gl_kiem_tung_tin.csv", dtype={"ma_tin": str})
EPSG = {"DN": 32649, "HCM": 32648}
out = []
for tp, g in d.groupby("tp"):
    g = g[g.trong_tp].reset_index(drop=True)
    p = gpd.GeoSeries(gpd.points_from_xy(g.lon, g.lat), crs=4326).to_crs(EPSG[tp]); xy = np.c_[p.x, p.y]
    D = np.sqrt(((xy[:, None] - xy[None]) ** 2).sum(-1)); np.fill_diagonal(D, np.inf)
    n = len(g); lab = list(range(n))

    def f(i):
        while lab[i] != i:
            i = lab[i]
        return i
    # cụm < 5 m cùng đường (mọi tin trùng)
    for i in range(n):
        for j in range(i + 1, n):
            if D[i, j] < 5 and g.k_duong[i] == g.k_duong[j]:
                lab[f(i)] = f(j)
    g["cum"] = [f(i) for i in range(n)]
    c = g[g.trung_cung_nhom == 1].groupby("cum").agg(n=("ma_tin", "size"), n_dt=("dien_tich", "nunique"), n_gia=("gia", "nunique"))
    # gộp tin đăng lại: cùng cụm, cùng diện tích, cùng giá
    g["khoa_gop"] = g.cum.astype(str) + "|" + g.dien_tich.astype(str) + "|" + g.gia.astype(str)
    h = g.drop_duplicates("khoa_gop").reset_index(drop=True)
    idx = h.index.values; xy2 = xy[g.drop_duplicates("khoa_gop").index.values]
    D2 = np.sqrt(((xy2[:, None] - xy2[None]) ** 2).sum(-1)); np.fill_diagonal(D2, np.inf)
    tn = []
    for a in range(len(h)):
        cung = [b for b in range(len(h)) if b != a and h.k_duong[b] == h.k_duong[a] and isinstance(h.k_phuong[a], str) and h.k_phuong[b] == h.k_phuong[a]]
        if cung:
            tn.append(D2[a, cung].min() < 5)
    out.append({"tp": tp, "n_tin": n, "n_cum_trung": len(c), "co_cum": str(c.n.value_counts().sort_index().to_dict()),
                "n_cum_cung_dt_va_gia": int(((c.n_dt == 1) & (c.n_gia == 1)).sum()),
                "n_cum_cung_dt_khac_gia": int(((c.n_dt == 1) & (c.n_gia > 1)).sum()),
                "n_cum_khac_dt": int((c.n_dt > 1).sum()),
                "n_tin_sau_gop": len(h), "n_trong_nhom_sau_gop": len(tn), "n_trung_sau_gop": int(sum(tn)),
                "ty_le_trung_sau_gop": round(float(np.mean(tn)), 3) if tn else np.nan})
kq = pd.DataFrame(out).set_index("tp").T
kq.to_csv("results/geo/gl_kiem_phu.csv", encoding="utf-8-sig")
print(kq.to_string())

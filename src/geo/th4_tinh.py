"""geo_thua bước 3: tính số đo theo luật điểm 503 trên 50 điểm.
Vào: data/raw/geo_thua/thua.jsonl, data/raw/geo_thua/mau_toa.csv
Ra : results/geo/th_tong_hop.csv (số tổng hợp: chung / nhà riêng / đất) ; data/raw/geo_thua/th_tung_diem.csv (ngoài git)
Số đo: tỉ lệ có thửa; khoảng cách điểm tới ranh thửa (0 nếu nằm trong); tỉ lệ diện tích thửa / diện tích tin;
       tỉ lệ |tỉ lệ − 1| ≤ 20% và ≤ 50%; trung vị. Điểm "locked" tính là không có thửa và đếm riêng.
Luật đọc (điểm 503): ≥ 40% khớp ≤ 20% → đủ để ghép thửa; < 25% → không đủ; ở giữa → báo điều phối trước khi tăng lên 200.
Chạy: python src/geo/th4_tinh.py"""
import json
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import shape, Point

m = pd.read_csv("data/raw/geo_thua/mau_toa.csv")
L = [json.loads(l) for l in open("data/raw/geo_thua/thua.jsonl", encoding="utf-8") if l.strip()]
t = pd.DataFrame(L).drop_duplicates("listing_id", keep="last")
d = m.merge(t, on=["listing_id", "thu_tu"], how="left")
d["co_thua"] = d.co_thua.fillna(False).astype(bool)
d["khoa"] = d.get("khoa", pd.Series(False, index=d.index)).fillna(False).astype(bool)
d["da_goi"] = d.ma_http.notna() | d.khoa


def so(x):
    try:
        return float(str(x).replace(",", "."))
    except Exception:
        return np.nan


d["dt_thua"] = d.get("dien_tich_thua", pd.Series(np.nan, index=d.index)).map(so)
kc, dt_hh = [], []
for r in d.itertuples():
    if not r.co_thua or not isinstance(r.ranh, str):
        kc.append(np.nan); dt_hh.append(np.nan); continue
    g = shape({"type": "MultiPolygon", "coordinates": json.loads(r.ranh)})
    gs = gpd.GeoSeries([g, Point(r.lon, r.lat)], crs=4326).to_crs(32648)
    kc.append(round(float(gs.iloc[0].distance(gs.iloc[1])), 2)); dt_hh.append(round(float(gs.iloc[0].area), 1))
d["kc_toi_ranh_m"] = kc; d["dt_hinh_hoc_m2"] = dt_hh
d["ty_le_dt"] = d.dt_thua / d.dien_tich_tin
d["lech"] = (d.ty_le_dt - 1).abs()
d.drop(columns=["ranh", "lat", "lon"], errors="ignore").to_csv("data/raw/geo_thua/th_tung_diem.csv", index=False, encoding="utf-8-sig")


def tt(g):
    n = len(g); c = g[g.co_thua]
    return pd.Series({
        "n_mau": n, "n_da_goi": int(g.da_goi.sum()), "n_co_thua": int(g.co_thua.sum()), "n_locked": int(g.khoa.sum()),
        "n_khac": int((g.da_goi & ~g.co_thua & ~g.khoa).sum()),
        "ty_le_co_thua": round(g.co_thua.mean(), 3),
        "n_diem_trong_thua": int((c.kc_toi_ranh_m == 0).sum()),
        "kc_toi_ranh_trung_vi_m": round(c.kc_toi_ranh_m.median(), 1) if len(c) else np.nan,
        "ty_le_dt_trung_vi": round(c.ty_le_dt.median(), 3) if len(c) else np.nan,
        "n_lech_le_20": int((c.lech <= 0.2).sum()), "n_lech_le_50": int((c.lech <= 0.5).sum()),
        "ty_le_lech_le_20_tren_mau": round((c.lech <= 0.2).sum() / n, 3),
        "ty_le_lech_le_50_tren_mau": round((c.lech <= 0.5).sum() / n, 3),
        "ty_le_lech_le_20_tren_co_thua": round((c.lech <= 0.2).mean(), 3) if len(c) else np.nan,
        "n_thua_gap_2_tro_len": int((c.ty_le_dt >= 2).sum()), "n_thua_nho_hon_nua": int((c.ty_le_dt <= 0.5).sum()),
        "dt_ghi_vs_hinh_hoc_trung_vi": round((c.dt_thua / c.dt_hinh_hoc_m2).median(), 3) if len(c) else np.nan})


kq = pd.concat([tt(d).rename("chung"), tt(d[d.loai == "nha_rieng"]).rename("nha_rieng"), tt(d[d.loai == "dat"]).rename("dat")], axis=1)
r20 = kq.loc["ty_le_lech_le_20_tren_mau", "chung"]
doc = "du de ghep thua (>= 40%)" if r20 >= 0.4 else ("khong du (< 25%)" if r20 < 0.25 else "o giua (25-40%) -> bao dieu phoi")
kq.loc["doc_theo_luat_503"] = [doc, "", ""]
kq.to_csv("results/geo/th_tong_hop.csv", encoding="utf-8-sig")
print(kq.to_string())

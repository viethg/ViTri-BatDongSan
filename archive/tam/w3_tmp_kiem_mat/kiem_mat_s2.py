# Kiểm bằng mắt chỉ số Sentinel-2 của v5 (KHÔNG phải phép thử; thư mục tạm, không ghi sổ, không commit).
# Chỉ đọc: ảnh ghép, DEM, điểm lấy mẫu, chỉ số đã lưu. Công thức chép đúng W2/p1_sat_features.py dòng 35, 41–50, 57–58.
# Ô 500 m trong p1_sat_features: s = int(2*500/10)+1 = 101 điểm ảnh = 1,01 km, tâm là điểm lấy mẫu.
# Chọn điểm KHÔNG dựa vào chỉ số ảnh (tránh vòng vo), chỉ dùng quận và cột OSM của đơn vị:
#   Hải Châu: đơn vị quận Hải Châu, ≥ 20 tin, tỉ lệ phủ công trình OSM 250 m lớn nhất.
#   Hòa Vang: đơn vị huyện Hòa Vang, ≥ 5 tin, xa trung tâm nhất.
#   Ven nước: đơn vị ≥ 20 tin có khoảng cách nhỏ nhất tới biển (kc_bien_m_min) nhỏ nhất.
#   Trong đơn vị lấy điểm giữa (thu_tu = so_diem // 2).
# Chạy: python W3/tmp_kiem_mat/kiem_mat_s2.py
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.windows import Window
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

OUT = "W3/tmp_kiem_mat"
H = 50                                   # nửa cạnh ô: 101 điểm ảnh
pts = gpd.read_file("W2/unit_points_p1.gpkg").to_crs(32649)
F = pd.read_parquet("W2/sat/point_indices_p1.parquet")
assert (F.unit_id.values == pts.unit_id.values).all()

# ---------- chọn điểm ----------
s = pd.read_parquet("df_scope_p1.parquet", columns=["district_name", "ward_name"])
quan = s.groupby("ward_name").district_name.agg(lambda x: x.value_counts().index[0])
u = gpd.read_file("W2/units_geom_p1.gpkg").drop(columns="geometry").set_index("unit_id")
t = u[["ward", "n_tin", "so_diem"]].join(pd.read_parquet("W2/osm_features_unit_p1.parquet")[["ti_le_phu_cong_trinh_250m", "kc_bien_m", "kc_bien_m_min", "kc_trung_tam_m"]])
t["quan"] = t.ward.map(quan)
chon = {
    "hai_chau": ("Khu phố dày đặc (Hải Châu)", t[(t.quan == "Hải Châu") & (t.n_tin >= 20)].ti_le_phu_cong_trinh_250m.idxmax()),
    "hoa_vang": ("Vùng ven, xa trung tâm (Hòa Vang)", t[(t.quan == "Hòa Vang") & (t.n_tin >= 5)].kc_trung_tam_m.idxmax()),
    # Lần 1 dùng kc_bien_m_min (nhỏ nhất trên các điểm) → le duc tho|Thọ Quang, nhưng điểm giữa cách bờ 499 m nên ô 1 km không có nước
    # (xem xem_ven_bien.py). Đổi sang kc_bien_m (trung bình các điểm của đơn vị) để điểm giữa cũng sát bờ.
    "ven_nuoc": ("Sát biển (gần bờ biển nhất theo OSM)", t[t.n_tin >= 20].kc_bien_m.idxmin()),
}

src = rasterio.open("data_ext/sentinel2/s2_median_2025.tif"); dem = rasterio.open("data_ext/dem/dem_danang.tif")
assert src.transform == dem.transform


def nd(a, b):                                           # p1_sat_features.py:41–42
    return np.where((a + b) > 0, (a - b) / (a + b + 1e-6), 0).astype(np.float32)


rows = []
for key, (nhan, uid) in chon.items():
    sub = pts[pts.unit_id == uid].sort_values("thu_tu")
    i = sub.index[len(sub) // 2]                        # điểm giữa của đơn vị
    p = pts.geometry[i]
    r, c = rasterio.transform.rowcol(src.transform, p.x, p.y)
    w = Window(c - H, r - H, 2 * H + 1, 2 * H + 1)
    S = src.read([1, 2, 3, 4, 5], window=w, boundless=True, fill_value=0).astype(np.float32)
    blue, green, red, nir, swir = S
    valid = red > 0                                     # :35
    ndvi, ndbi, mndwi = nd(nir, red), nd(swir, nir), nd(green, swir)    # :47
    built = (ndbi > -0.05) & (ndvi < 0.3) & (mndwi < 0.2)               # :49
    water = mndwi > 0.2                                                  # :50
    m = lambda a: float((a * valid).sum() / max(valid.sum(), 1))        # = box_mean tại tâm (bỏ điểm thiếu)
    d = float(np.nan_to_num(dem.read(1, window=Window(c, r, 1, 1)), nan=0.0)[0, 0])   # :57–58
    luu = F.loc[i]
    ss = [("NDVI", "s2_ndvi_500m", m(ndvi)), ("NDBI", "s2_ndbi_500m", m(ndbi)), ("MNDWI", "s2_mndwi_500m", m(mndwi)),
          ("Tỉ lệ xây dựng", "s2_ti_le_xay_dung_500m", m(built)), ("Tỉ lệ nước", "s2_ti_le_nuoc_500m", m(water)), ("Độ cao (m)", "do_cao_m", d)]
    for ten, col, v in ss:
        rows.append(dict(diem=key, unit_id=uid, diem_so=i, chi_so=col, da_luu=float(luu[col]), tinh_lai=v, lech=v - float(luu[col])))
    print(f"{key}: {uid} | điểm #{i} (thu_tu {pts.thu_tu[i]}) | hàng {r}, cột {c} | điểm ảnh hợp lệ {valid.mean():.1%}")

    # ---------- hình ----------
    rgb = np.stack([red, green, blue], -1)
    lo, hi = np.percentile(rgb[valid], 2, axis=0), np.percentile(rgb[valid], 98, axis=0)
    rgb = np.clip((rgb - lo) / (hi - lo), 0, 1); rgb[~valid] = 0.85
    ext = [-505, 505, -505, 505]
    fig, ax = plt.subplots(1, 4, figsize=(17, 4.6), gridspec_kw=dict(width_ratios=[1, 1, 1, 0.8]))
    ax[0].imshow(rgb, extent=ext); ax[0].set_title("(a) Màu thật (đỏ, lục, lam)\nkéo giãn phân vị 2–98%", fontsize=10)
    nv = np.ma.masked_where(~valid, ndvi)
    im = ax[1].imshow(nv, cmap="YlGn", vmin=-0.2, vmax=0.8, extent=ext)
    ax[1].set_title("(b) NDVI (độ xanh thực vật)", fontsize=10)
    fig.colorbar(im, ax=ax[1], fraction=0.046, pad=0.03, label="NDVI")
    lop = np.zeros(valid.shape, int); lop[valid] = 1; lop[valid & built] = 2; lop[valid & water] = 3
    ax[2].imshow(lop, cmap=ListedColormap(["#bdbdbd", "#f2efe6", "#c0392b", "#2471a3"]), vmin=0, vmax=3, extent=ext, interpolation="nearest")
    ax[2].set_title("(c) Mặt nạ: đỏ = xây dựng, lam = nước\n(xám = điểm ảnh thiếu)", fontsize=10)
    for a in ax[:3]:
        a.plot(0, 0, marker="+", ms=16, mew=2.2, color="black"); a.plot(0, 0, marker="+", ms=12, mew=1, color="white")
        a.set_xlabel("Đông – tây so với điểm (m)"); a.set_xticks([-500, 0, 500]); a.set_yticks([-500, 0, 500])
    ax[0].set_ylabel("Bắc – nam so với điểm (m)")
    ax[3].axis("off")
    txt = "Giá trị đã lưu trong bảng đặc trưng\n(ô 1,01 km quanh điểm)\n\n" + "\n".join(
        f"{ten}: {float(luu[col]):.3f}".replace(".", ",") if col != "do_cao_m" else f"Độ cao tại điểm: {float(luu[col]):.1f} m".replace(".", ",")
        for ten, col, _ in ss) + "\n\n" + f"Tính lại từ ảnh: lệch lớn nhất\n{max(abs(r_['lech']) for r_ in rows[-6:]):.1e}".replace(".", ",")
    ax[3].text(0, 0.95, txt, va="top", fontsize=10.5, family="DejaVu Sans")
    fig.suptitle(f"{nhan}: đơn vị {uid}. Ảnh Sentinel-2 10 m, mùa khô 2025", fontsize=12)
    fig.tight_layout()
    fig.savefig(f"{OUT}/kiem_mat_{key}.png", dpi=200); plt.close(fig)

R = pd.DataFrame(rows)
R.to_csv(f"{OUT}/kiem_khop.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 200)
print(R.to_string(index=False, float_format=lambda x: f"{x:.6g}"))
print("Sai lệch tuyệt đối lớn nhất:", R.lech.abs().max())

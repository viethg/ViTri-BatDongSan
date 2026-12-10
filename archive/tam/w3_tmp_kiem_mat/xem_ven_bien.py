# Kiểm phụ (thư mục tạm): vì sao điểm "gần biển nhất theo OSM" (le duc tho|Thọ Quang) không có nước trong ô 1 km.
# Đọc đường bờ biển OSM đúng như W2/p1_osm_features.py:89–96; vẽ ô 3 km quanh điểm: màu thật + mặt nạ nước Sentinel-2 + bờ biển OSM.
import json
import numpy as np, geopandas as gpd, rasterio, shapely
from rasterio.windows import Window
from shapely.geometry import LineString
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

UID = "le duc tho|Thọ Quang"
pts = gpd.read_file("W2/unit_points_p1.gpkg").to_crs(32649)
water = json.load(open("data_ext/osm/features/water.json", encoding="utf-8"))["elements"]
coast = gpd.GeoSeries([LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in water
                       if e.get("tags", {}).get("natural") == "coastline" and len(e.get("geometry", [])) >= 2], crs=4326).to_crs(32649)
cu = shapely.union_all(coast.values)
sub = pts[pts.unit_id == UID].sort_values("thu_tu")
d = shapely.distance(shapely.points(np.c_[sub.geometry.x, sub.geometry.y]), cu)
for (i, r), dd in zip(sub.iterrows(), d):
    print(f"điểm #{i} thu_tu {r.thu_tu}: cách bờ biển OSM {dd:.0f} m")
print(f"trung bình {d.mean():.0f} m, nhỏ nhất {d.min():.0f} m")

i = sub.index[len(sub) // 2]; p = pts.geometry[i]
H = 150
with rasterio.open("data_ext/sentinel2/s2_median_2025.tif") as src:
    r0, c0 = rasterio.transform.rowcol(src.transform, p.x, p.y)
    S = src.read([1, 2, 3, 4, 5], window=Window(c0 - H, r0 - H, 2 * H + 1, 2 * H + 1), boundless=True, fill_value=0).astype(np.float32)
blue, green, red, nir, swir = S
valid = red > 0
mndwi = np.where((green + swir) > 0, (green - swir) / (green + swir + 1e-6), 0)
rgb = np.stack([red, green, blue], -1); lo, hi = np.percentile(rgb[valid], 2, axis=0), np.percentile(rgb[valid], 98, axis=0)
rgb = np.clip((rgb - lo) / (hi - lo), 0, 1)
E = (2 * H + 1) * 10 / 2
fig, ax = plt.subplots(1, 2, figsize=(12, 6))
ax[0].imshow(rgb, extent=[-E, E, -E, E]); ax[0].set_title("Màu thật, ô 3 km quanh điểm")
ax[1].imshow(np.where(valid & (mndwi > 0.2), 1, 0), cmap="Blues", vmin=0, vmax=1.3, extent=[-E, E, -E, E]); ax[1].set_title("Mặt nạ nước Sentinel-2 (MNDWI > 0,2)")
cl = gpd.GeoSeries([cu], crs=32649).translate(-p.x, -p.y).clip(shapely.box(-E, -E, E, E))
for a in ax:
    cl.plot(ax=a, color="orange", lw=1.5)
    a.add_patch(plt.Rectangle((-505, -505), 1010, 1010, fill=False, ec="red", lw=1.5, ls="--"))
    a.plot(0, 0, "k+", ms=14, mew=2); a.set_xlim(-E, E); a.set_ylim(-E, E)
    a.set_xlabel("Đông – tây so với điểm (m)")
for a in ax:
    a.set_ylabel("Bắc – nam so với điểm (m)")
fig.suptitle(f"{UID}: cam = đường bờ biển OSM, khung đỏ = ô 1,01 km dùng cho chỉ số 500 m", fontsize=11)
fig.tight_layout(); fig.savefig("W3/tmp_kiem_mat/xem_ven_bien_tho_quang.png", dpi=200)

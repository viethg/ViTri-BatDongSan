# Ảnh tổng hợp Sentinel-2 không mây cho Đà Nẵng (mùa khô 03–09/2025) và độ cao Copernicus DEM. Nguồn mở, miễn phí, không cần tài khoản.
# Nguồn: Copernicus Sentinel-2 L2A và Copernicus DEM GLO-30 qua AWS Open Data (danh mục Earth Search).
# Chỉ đọc phần ảnh trong khung (COG), lấy trung vị các điểm ảnh không mây, lưu một file.
# Chạy: python src/w2/step_s2_composite.py → data/external/sentinel2/s2_median_2025.tif, data/external/dem/dem_danang.tif, figures/fig_s2_composite.png
import sys, time, os, shutil, warnings
from collections import defaultdict
from pathlib import Path
import numpy as np, geopandas as gpd, rasterio, pystac_client
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.merge import merge
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", AWS_NO_SIGN_REQUEST="YES", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3",
                  CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", GDAL_CACHEMAX="1024")

UTM, RES, PAD = 32649, 10, 2000
PER_TILE = 4            # số cảnh ít mây nhất mỗi ô lưới
BANDS = ["blue", "green", "red", "nir", "swir16"]
OUT = Path("data/external/sentinel2"); OUT.mkdir(parents=True, exist_ok=True)
OUT_TIF = OUT / "s2_median_2025.tif"

pts = gpd.read_file("data/interim/unit_points.gpkg").to_crs(UTM)
x0, y0, x1, y1 = pts.total_bounds
x0, y0 = np.floor((x0 - PAD) / RES) * RES, np.floor((y0 - PAD) / RES) * RES
x1, y1 = np.ceil((x1 + PAD) / RES) * RES, np.ceil((y1 + PAD) / RES) * RES
W, H = int((x1 - x0) / RES), int((y1 - y0) / RES)
tf = from_origin(x0, y1, RES, RES)
print(f"Khung {W}×{H} điểm ảnh ({W * RES / 1000:.1f} × {H * RES / 1000:.1f} km), 10 m/điểm ảnh")
ll = gpd.GeoSeries(gpd.points_from_xy([x0, x1], [y0, y1]), crs=UTM).to_crs(4326)
bbox = [ll.x.min(), ll.y.min(), ll.x.max(), ll.y.max()]

cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
items = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime="2025-03-01/2025-09-30", query={"eo:cloud_cover": {"lt": 30}}, max_items=300).items())
by = defaultdict(list)
for it in items:
    if it.properties.get("s2:nodata_pixel_percentage", 100) < 85:
        by[it.properties["grid:code"]].append(it)
chosen = [i for k, v in by.items() for i in sorted(v, key=lambda t: t.properties["eo:cloud_cover"])[:PER_TILE]]
print(f"Tìm thấy {len(items)} cảnh; chọn {len(chosen)} cảnh; ô lưới: { {k: len(v) for k, v in by.items()} }")


def read(href, resampling):
    with rasterio.open(href) as src, WarpedVRT(src, crs=f"EPSG:{UTM}", transform=tf, width=W, height=H, resampling=resampling, nodata=0) as v:
        return v.read(1)


TMP = OUT / "tmp_canh"; TMP.mkdir(exist_ok=True)     # mỗi cảnh, mỗi kênh một file uint16 (0 = thiếu/mây); xóa khi xong. Chạy lại thì bỏ qua cảnh đã có.
if OUT_TIF.exists():
    print("Đã có", OUT_TIF)
else:
    used = []
    t0 = time.time()
    for n, it in enumerate(chosen):
        files = {b: TMP / f"{it.id}_{b}.npy" for b in BANDS}
        if all(f.exists() for f in files.values()):
            used.append(it.id)
            continue
        try:
            scl = read(it.assets["scl"].href, Resampling.nearest)
            clear = np.isin(scl, [4, 5, 6])     # thực vật, không thực vật, nước; bỏ mây, bóng mây, tuyết, ô thiếu
            if clear.mean() < 0.02:
                print(f"  {it.id}: quá ít điểm ảnh sạch trong khung ({clear.mean():.1%}), bỏ", flush=True)
                continue
            for b in BANDS:
                a = read(it.assets[b].href, Resampling.bilinear).astype(np.uint16)
                a[~clear] = 0
                np.save(files[b], a)
            used.append(it.id)
            print(f"  {n + 1}/{len(chosen)} {it.id}: sạch {clear.mean():.1%} khung ({time.time() - t0:.0f} giây)", flush=True)
        except Exception as e:
            print(f"  {it.id}: lỗi {type(e).__name__}: {str(e)[:120]}, bỏ", flush=True)
    prof = dict(driver="GTiff", width=W, height=H, count=len(BANDS) + 1, dtype="uint16", crs=f"EPSG:{UTM}", transform=tf, compress="deflate", predictor=2, tiled=True, nodata=0)
    tmp_tif = OUT_TIF.with_suffix(".tmp.tif")
    STEP = 256
    with rasterio.open(tmp_tif, "w", **prof) as dst:
        nobs = np.zeros((H, W), np.uint16)
        for i, b in enumerate(BANDS, 1):
            maps = [np.load(TMP / f"{u}_{b}.npy", mmap_mode="r") for u in used]
            out = np.zeros((H, W), np.uint16)
            for r0 in range(0, H, STEP):                 # trung vị theo khối để không nạp cả ảnh vào bộ nhớ
                blk = np.stack([m[r0:r0 + STEP] for m in maps]).astype(np.float32)
                blk[blk == 0] = np.nan
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)      # ô không có quan sát nào -> NaN -> 0
                    out[r0:r0 + STEP] = np.nan_to_num(np.nanmedian(blk, axis=0), nan=0).clip(0, 65535).astype(np.uint16)
                if i == 1:
                    nobs[r0:r0 + STEP] = np.sum(~np.isnan(blk), axis=0)
            dst.write(out, i)
            dst.set_band_description(i, b)
            del maps
            print(f"  xong kênh {b} ({time.time() - t0:.0f} giây)", flush=True)
        dst.write(nobs, len(BANDS) + 1)
        dst.set_band_description(len(BANDS) + 1, "so_quan_sat_sach")
        dst.update_tags(scenes=",".join(used), source="Copernicus Sentinel-2 L2A via AWS Open Data (Earth Search), median of clear pixels, 2025-03..2025-09")
    tmp_tif.replace(OUT_TIF)
    shutil.rmtree(TMP)
    print(f"Đã lưu {OUT_TIF}: {OUT_TIF.stat().st_size / 1e6:.0f} MB, {len(used)} cảnh dùng được, {time.time() - t0:.0f} giây")

# ---------- độ cao ----------
DEM = Path("data/external/dem"); DEM.mkdir(parents=True, exist_ok=True)
dem_tif = DEM / "dem_danang.tif"
if not dem_tif.exists():
    hrefs = [i.assets["data"].href for i in cat.search(collections=["cop-dem-glo-30"], bbox=bbox, max_items=10).items()]
    print("Ô DEM:", hrefs)
    arr = [read(h, Resampling.bilinear).astype(np.float32) for h in hrefs]
    a = np.nanmax(np.stack([np.where(x == 0, np.nan, x) for x in arr]), axis=0)     # 0 = ngoài ô hoặc mặt biển
    with rasterio.open(dem_tif, "w", driver="GTiff", width=W, height=H, count=1, dtype="float32", crs=f"EPSG:{UTM}", transform=tf, compress="deflate", tiled=True, nodata=np.nan) as dst:
        dst.write(a, 1)
    print(f"Đã lưu {dem_tif}: {dem_tif.stat().st_size / 1e6:.0f} MB")

# ---------- kiểm tra ----------
with rasterio.open(OUT_TIF) as src:
    n = src.read(6)
    rgb = np.stack([src.read(i) for i in (3, 2, 1)], axis=-1).astype(np.float32)
    print("Cảnh dùng:", src.tags().get("scenes", "").count(",") + 1)
r, c = rasterio.transform.rowcol(tf, pts.geometry.x.values, pts.geometry.y.values)
print(f"Số quan sát sạch tại 6.349 điểm: trung vị {np.median(n[r, c]):.0f}, min {n[r, c].min()}, số điểm có 0 quan sát {(n[r, c] == 0).sum()}")
print(f"Tỉ lệ khung có ≥1 quan sát: {(n > 0).mean():.1%}")

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
valid = rgb[rgb.sum(2) > 0]
lo, hi = np.percentile(valid, 2), np.percentile(valid, 98)
img = np.clip((rgb - lo) / (hi - lo), 0, 1) ** 0.8
wards = gpd.read_file("data/interim/wards_danang_47.gpkg").to_crs(UTM)
fig, ax = plt.subplots(1, 2, figsize=(14, 7), gridspec_kw={"width_ratios": [1.2, 1]})
ext = (x0, x1, y0, y1)
mx, my = np.median(pts.geometry.x), np.median(pts.geometry.y)       # khung phóng to quanh trung vị các điểm lấy mẫu
for a, lim, title in [(ax[0], None, "Toàn khung"), (ax[1], (mx - 6000, mx + 6000, my - 7000, my + 7000), "Trung tâm (12 × 14 km)")]:
    a.imshow(img, extent=ext)
    wards.boundary.plot(ax=a, color="white", lw=0.5, alpha=0.8)
    if lim:
        a.set_xlim(lim[0], lim[1]); a.set_ylim(lim[2], lim[3])
        pts.plot(ax=a, color="#ffd400", markersize=1.2)
    a.set_title(title, loc="left", fontsize=11); a.set_aspect("equal", adjustable="box"); a.set_axis_off()
fig.suptitle("Ảnh Sentinel-2 tổng hợp không mây (03–09/2025, 10 m); viền trắng: ranh giới phường; chấm vàng: điểm lấy mẫu", x=0.01, ha="left", fontsize=12)
fig.text(0.01, 0.01, "Nguồn: Copernicus Sentinel-2 (ESA), xử lý tại dự án.", fontsize=8.5, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 0.96))
fig.savefig("figures/fig_s2_composite.png", dpi=220)
print("Đã lưu figures/fig_s2_composite.png")

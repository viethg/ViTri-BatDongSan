# Đặc trưng ảnh theo đơn vị, từ ảnh tổng hợp Sentinel-2 và độ cao:
#  (1) chỉ số dễ giải thích: NDVI (cây xanh), NDBI (xây dựng), MNDWI (nước), độ sáng, tỉ lệ điểm ảnh xây dựng, độ cao, độ dốc;
#  (2) vector của encoder đóng băng (ResNet50 ImageNet và ResNet50 huấn luyện trên Sentinel-2 SSL4EO-S12) + PCA, gộp theo đơn vị.
# Chạy: python src/w2/step_s2_features.py
# Đầu ra: data/interim/sat/point_indices.parquet, data/interim/sat/emb_<encoder>_<cửa sổ>.npy, data/interim/sat/listing_sat_indices.parquet, data/interim/sat/listing_sat_<encoder>_<cửa sổ>.parquet
import os, sys, time
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from scipy.ndimage import uniform_filter, sobel
from sklearn.decomposition import PCA
import torch, torch.nn.functional as TF
from torchvision.models import resnet50, ResNet50_Weights

SEED = 42
np.random.seed(SEED); torch.manual_seed(SEED)
OUT = Path("data/interim/sat"); OUT.mkdir(parents=True, exist_ok=True)
WEIGHTS = Path("data/external/weights"); WEIGHTS.mkdir(parents=True, exist_ok=True)
pts = gpd.read_file("data/interim/unit_points.gpkg").to_crs(32649)
units = gpd.read_file("data/interim/units_geom.gpkg")
loc = pd.read_parquet("data/interim/listing_location.parquet").sort_values("scope_row")

with rasterio.open("data/external/sentinel2/s2_median_2025.tif") as src:
    tf = src.transform
    S = src.read().astype(np.float32)           # blue, green, red, nir, swir16, số quan sát
with rasterio.open("data/external/dem/dem_danang.tif") as src:
    dem = src.read(1)
blue, green, red, nir, swir = S[:5]
valid = (red > 0).astype(np.float32)
rows, cols = rasterio.transform.rowcol(tf, pts.geometry.x.values, pts.geometry.y.values)
rows, cols = np.array(rows), np.array(cols)
print(f"Ảnh {S.shape}; điểm ảnh hợp lệ {valid.mean():.1%}; điểm lấy mẫu {len(pts):,}")


def nd(a, b):
    return np.where((a + b) > 0, (a - b) / (a + b + 1e-6), 0).astype(np.float32)


def box_mean(a, r_m, res=10):
    """Trung bình trong ô vuông cạnh 2r, bỏ qua điểm ảnh thiếu."""
    s = int(2 * r_m / res) + 1
    w = uniform_filter(valid, s, mode="constant")
    return uniform_filter(a * valid, s, mode="constant") / np.maximum(w, 1e-6)


ndvi, ndbi, mndwi = nd(nir, red), nd(swir, nir), nd(green, swir)
bright = (red + green + blue) / 3 / 10000
built = ((ndbi > -0.05) & (ndvi < 0.3) & (mndwi < 0.2)).astype(np.float32)
water = (mndwi > 0.2).astype(np.float32)
F = pd.DataFrame({"unit_id": pts.unit_id})
for name, a in [("ndvi", ndvi), ("ndbi", ndbi), ("mndwi", mndwi), ("do_sang", bright), ("ti_le_xay_dung", built), ("ti_le_nuoc", water)]:
    for r in (150, 500, 1500):
        F[f"s2_{name}_{r}m"] = box_mean(a, r)[rows, cols]
    print(f"  {name}: trung vị tại điểm (500 m) {np.median(F[f's2_{name}_500m']):.3f}", flush=True)
ndvi_std = np.sqrt(np.maximum(box_mean(ndvi ** 2, 500) - box_mean(ndvi, 500) ** 2, 0))
F["s2_ndvi_dolech_500m"] = ndvi_std[rows, cols]
d = np.nan_to_num(dem, nan=0.0)
F["do_cao_m"] = d[rows, cols]
F["do_cao_tb_500m"] = box_mean(d, 500)[rows, cols]
F["do_cao_so_voi_1500m"] = F.do_cao_tb_500m - box_mean(d, 1500)[rows, cols]
slope = np.hypot(sobel(d, 0), sobel(d, 1)) / (8 * 10)
F["do_doc_tb_500m"] = box_mean(slope, 500)[rows, cols]
F.to_parquet(OUT / "point_indices.parquet")


def to_listing(unit_df, path):
    """Điểm → đơn vị đã gộp sẵn trong unit_df; tin mức phường nhận trung bình phường (trọng số số tin)."""
    meta = units.set_index("unit_id")[["ward", "n_tin"]]
    t = unit_df.join(meta)
    wm = t.groupby("ward").apply(lambda x: pd.Series(np.average(x[unit_df.columns], axis=0, weights=x.n_tin), index=unit_df.columns), include_groups=False)
    has = loc.unit_id.isin(unit_df.index).values
    A = unit_df.reindex(loc.unit_id.where(has)).reset_index(drop=True)
    B = wm.reindex(loc.phuong).reset_index(drop=True)
    o = A.where(np.repeat(has[:, None], A.shape[1], axis=1), B)
    o.insert(0, "scope_row", loc.scope_row.values)
    o.insert(1, "id", loc.id.values)
    o.to_parquet(path)
    print(f"  {path}: {o.shape}; thiếu {o.iloc[:, 2:].isna().mean().max():.2%}", flush=True)


cols_idx = [c for c in F.columns if c != "unit_id"]
gi = F.groupby("unit_id")[cols_idx]
to_listing(gi.mean(), OUT / "listing_sat_indices.parquet")

# ---------- encoder đóng băng ----------
torch.set_num_threads(8)
IMN_MEAN, IMN_STD = torch.tensor([0.485, 0.456, 0.406])[None, :, None, None], torch.tensor([0.229, 0.224, 0.225])[None, :, None, None]
RGB = np.stack([red, green, blue]).astype(np.float32)
del S
valid_rgb = RGB[:, red > 0]
LO, HI = np.percentile(valid_rgb, 1, axis=1)[:, None, None], np.percentile(valid_rgb, 99, axis=1)[:, None, None]
print("Khoảng kéo giãn RGB (p1–p99):", LO.ravel().round(0).tolist(), HI.ravel().round(0).tolist())


def build(name):
    if name == "imagenet":
        m = resnet50(weights=ResNet50_Weights.IMAGENET1K_V2)
    else:
        path = WEIGHTS / "resnet50_sentinel2_rgb_moco.pth"
        if not path.exists():
            url = "https://hf.co/torchgeo/resnet50_sentinel2_rgb_moco/resolve/efd9723b59a88e9dc1420dc1e96afb25b0630a3c/resnet50_sentinel2_rgb_moco-2b57ba8b.pth"
            torch.hub.download_url_to_file(url, str(path), progress=False)
        sd = torch.load(path, map_location="cpu", weights_only=True)
        m = resnet50(weights=None)
        miss = m.load_state_dict(sd, strict=False)
        assert all(k.startswith("fc.") for k in miss.missing_keys), miss
        print(f"  SSL4EO: thiếu {miss.missing_keys}, thừa {miss.unexpected_keys[:4]}", flush=True)
    m.fc = torch.nn.Identity()
    return m.eval()


def chips(win):
    """Cắt cửa sổ win×win điểm ảnh quanh mỗi điểm; thiếu ngoài biên thì đệm 0. Trả tensor thang phản xạ gốc."""
    h = win // 2
    pad = np.pad(RGB, ((0, 0), (h, h), (h, h)))
    for i in range(0, len(rows), 32):
        r, c = rows[i:i + 32] + h, cols[i:i + 32] + h
        yield torch.from_numpy(np.stack([pad[:, a - h:a + h, b - h:b + h] for a, b in zip(r, c)]))


def embed(model, name, win):
    path = OUT / f"emb_{name}_{win}.npy"
    if path.exists():
        return np.load(path)
    out, t0 = [], time.time()
    with torch.inference_mode():
        for x in chips(win):
            if name == "imagenet":
                x = ((x - torch.from_numpy(LO)) / torch.from_numpy(HI - LO)).clamp(0, 1)
                x = (TF.interpolate(x, 224, mode="bilinear", align_corners=False) - IMN_MEAN) / IMN_STD
            else:                       # SSL4EO: phản xạ / 10000, đúng cách huấn luyện gốc
                x = TF.interpolate((x / 10000).clamp(0, 1), 224, mode="bilinear", align_corners=False)
            out.append(model(x).numpy())
    e = np.concatenate(out)
    np.save(path, e)
    print(f"  {name} cửa sổ {win * 10} m: {e.shape}, {time.time() - t0:.0f} giây", flush=True)
    return e


for enc in ["imagenet", "ssl4eo"]:
    try:
        model = build(enc)
    except Exception as ex:
        print(f"Không nạp được {enc}: {type(ex).__name__}: {str(ex)[:200]}", flush=True)
        continue
    for win in (112, 224):              # cửa sổ 1,12 km và 2,24 km
        e = embed(model, enc, win)
        pca = PCA(32, random_state=SEED, whiten=True).fit(e)
        print(f"  {enc} {win * 10} m: PCA 32 chiều giữ {pca.explained_variance_ratio_.sum():.1%} phương sai; 8 chiều đầu {pca.explained_variance_ratio_[:8].sum():.1%}", flush=True)
        z = pd.DataFrame(pca.transform(e), columns=[f"pc{i:02d}" for i in range(32)])
        z["unit_id"] = pts.unit_id.values
        g = z.groupby("unit_id")
        u = g.mean().add_suffix("_tb")
        pcs8 = [f"pc{i:02d}" for i in range(8)]
        u = u.join(g[pcs8].std().fillna(0).add_suffix("_dl")).join(g[pcs8].min().add_suffix("_min"))
        between = u[[f"pc{i:02d}_tb" for i in range(8)]].var().mean()
        within = z.groupby("unit_id")[pcs8].var().mean().mean()
        print(f"    biến thiên giữa đơn vị / trong đơn vị (8 chiều đầu): {between:.3f} / {within:.3f}", flush=True)
        to_listing(u, OUT / f"listing_sat_{enc}_{win}.parquet")
print("Xong")

# Giai đoạn 2 (PROTOCOL mục C3): đặc trưng ảnh Sentinel-2 cho df_scope_p1, chỉ biến thể của v5 (SSL4EO-S12, cửa sổ 2,24 km, PCA 32 chiều) + bộ chỉ số.
# Quy tắc và tham số chép từ src/w2/step_s2_features.py (dòng 22–62 chỉ số; 85–158 encoder, chips, PCA, gộp đơn vị, to_listing).
# Embedding: lấy lại từ data/interim/sat/emb_ssl4eo_224.npy cho điểm trùng tọa độ (bộ nhớ đệm khóa md5 ảnh + tọa độ điểm + cửa sổ),
#   chỉ chạy encoder cho điểm mới; chạy lại 8 điểm cũ để kiểm.
# PCA 32 chiều (whiten, seed 42) khớp trên TOÀN BỘ điểm lấy mẫu của df_scope_p1 (data/interim/unit_points_p1.gpkg), như bản cũ khớp trên toàn bộ điểm cũ.
#   PCA không dùng y; điểm của đơn vị thuộc tập kiểm tra cuối cũng nằm trong tập khớp.
# Chạy: python src/w2/p1_sat_features.py → data/interim/sat/listing_sat_p1.parquet, data/interim/sat/point_indices_p1.parquet, cache/w2/emb_ssl4eo_224_p1.npz, results/w2/log_p1_sat_features.txt
import hashlib, time
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from scipy.ndimage import uniform_filter, sobel
from sklearn.decomposition import PCA
import torch, torch.nn.functional as TF
from torchvision.models import resnet50

SEED = 42
np.random.seed(SEED); torch.manual_seed(SEED)
LOG = open("results/w2/log_p1_sat_features.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
OUT, CACHE = Path("data/interim/sat"), Path("cache/w2"); CACHE.mkdir(exist_ok=True)
TIF, DEM = "data/external/sentinel2/s2_median_2025.tif", "data/external/dem/dem_danang.tif"
md5f = lambda f: hashlib.md5(Path(f).read_bytes()).hexdigest()
WIN = 224
pts = gpd.read_file("data/interim/unit_points_p1.gpkg").to_crs(32649)
units = gpd.read_file("data/interim/units_geom_p1.gpkg")
loc = pd.read_parquet("data/interim/listing_location_p1.parquet").sort_values("scope_row")
pkey = lambda g: [f"{p.x:.6f},{p.y:.6f}" for p in g.geometry]                 # tọa độ UTM, 1 µm

with rasterio.open(TIF) as src:
    tf = src.transform; S = src.read().astype(np.float32)
with rasterio.open(DEM) as src:
    dem = src.read(1)
blue, green, red, nir, swir = S[:5]
valid = (red > 0).astype(np.float32)
rows, cols = rasterio.transform.rowcol(tf, pts.geometry.x.values, pts.geometry.y.values)
rows, cols = np.array(rows), np.array(cols)
say(f"Ảnh {S.shape}; điểm lấy mẫu {len(pts):,}; đơn vị {pts.unit_id.nunique():,}")

# ---------- chỉ số (như step_s2_features.py) ----------
def nd(a, b):
    return np.where((a + b) > 0, (a - b) / (a + b + 1e-6), 0).astype(np.float32)
def box_mean(a, r_m, res=10):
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
ndvi_std = np.sqrt(np.maximum(box_mean(ndvi ** 2, 500) - box_mean(ndvi, 500) ** 2, 0))
F["s2_ndvi_dolech_500m"] = ndvi_std[rows, cols]
d = np.nan_to_num(dem, nan=0.0)
F["do_cao_m"] = d[rows, cols]
F["do_cao_tb_500m"] = box_mean(d, 500)[rows, cols]
F["do_cao_so_voi_1500m"] = F.do_cao_tb_500m - box_mean(d, 1500)[rows, cols]
slope = np.hypot(sobel(d, 0), sobel(d, 1)) / (8 * 10)
F["do_doc_tb_500m"] = box_mean(slope, 500)[rows, cols]
F.to_parquet(OUT / "point_indices_p1.parquet")
# đối chiếu chỉ số điểm với bản cũ trên điểm trùng tọa độ
po = gpd.read_file("data/interim/unit_points.gpkg").to_crs(32649)
Fo = pd.read_parquet(OUT / "point_indices.parquet")
ko = pd.Series(np.arange(len(po)), index=pd.Index(po.unit_id + "§" + pd.Series(pkey(po))))
kn = pd.Index(pts.unit_id + "§" + pd.Series(pkey(pts)))
j = ko.reindex(kn).to_numpy()
both = ~np.isnan(j.astype(float))
ci = [c for c in F.columns if c != "unit_id"]
same_idx = np.allclose(F.loc[both, ci].values, Fo.loc[j[both].astype(int), ci].values, rtol=1e-6, atol=1e-6, equal_nan=True)
say(f"Chỉ số: {len(ci)} cột; điểm trùng bản cũ {int(both.sum()):,}/{len(pts):,}; giá trị trùng bản cũ: {same_idx}")

# ---------- embedding SSL4EO 2,24 km: bộ nhớ đệm ----------
KEY_BASE = md5f(TIF) + f"|ssl4eo|{WIN}|"
keys = np.array([hashlib.md5((KEY_BASE + k).encode()).hexdigest() for k in pkey(pts)])
cf = CACHE / "emb_ssl4eo_224_p1.npz"
if cf.exists():
    z = np.load(cf, allow_pickle=False); cache = dict(zip(z["keys"], z["emb"])); say(f"Đọc bộ nhớ đệm {cf}: {len(cache):,} điểm")
else:   # gieo từ data/interim/sat/emb_ssl4eo_224.npy (cùng thứ tự với data/interim/unit_points.gpkg cũ); hợp lệ khi ảnh không đổi sau lần tính cũ
    assert Path(TIF).stat().st_mtime < Path(OUT / "emb_ssl4eo_224.npy").stat().st_mtime
    e_old = np.load(OUT / "emb_ssl4eo_224.npy"); assert len(e_old) == len(po)
    cache = {hashlib.md5((KEY_BASE + k).encode()).hexdigest(): e_old[i] for i, k in enumerate(pkey(po))}
    say(f"Gieo bộ nhớ đệm từ data/interim/sat/emb_ssl4eo_224.npy: {len(cache):,} điểm")
miss = np.array([k not in cache for k in keys])
hit_idx = np.flatnonzero(~miss)
check = np.random.default_rng(SEED).choice(hit_idx, size=min(8, len(hit_idx)), replace=False)
todo = np.sort(np.concatenate([np.flatnonzero(miss), check]))
say(f"Embedding: trúng bộ nhớ đệm {int((~miss).sum()):,}, điểm mới phải tính {int(miss.sum())}, tính lại để kiểm {len(check)}")

RGB = np.stack([red, green, blue]).astype(np.float32)
del S
def build():
    path = Path("data/external/weights/resnet50_sentinel2_rgb_moco.pth")
    sd = torch.load(path, map_location="cpu", weights_only=True)
    m = resnet50(weights=None)
    miss_k = m.load_state_dict(sd, strict=False)
    assert all(k.startswith("fc.") for k in miss_k.missing_keys), miss_k
    m.fc = torch.nn.Identity()
    return m.eval()
def embed_points(ix):
    torch.set_num_threads(8)
    h = WIN // 2
    pad = np.pad(RGB, ((0, 0), (h, h), (h, h)))
    model, out, t0 = build(), [], time.time()
    with torch.inference_mode():
        for s in range(0, len(ix), 32):
            r, c = rows[ix[s:s + 32]] + h, cols[ix[s:s + 32]] + h
            x = torch.from_numpy(np.stack([pad[:, a - h:a + h, b - h:b + h] for a, b in zip(r, c)]))
            x = TF.interpolate((x / 10000).clamp(0, 1), 224, mode="bilinear", align_corners=False)
            out.append(model(x).numpy())
    say(f"  chạy encoder cho {len(ix)} điểm: {time.time() - t0:.0f} giây")
    return np.concatenate(out)
if len(todo):
    E_new = embed_points(todo)
    for i, e in zip(todo, E_new):
        if i in set(check):
            ok = np.allclose(e, cache[keys[i]], rtol=1e-4, atol=1e-5)
            say(f"  kiểm điểm cũ #{i}: khớp bộ nhớ đệm {ok}; sai lệch tuyệt đối lớn nhất {np.abs(e - cache[keys[i]]).max():.2e}")
        else:
            cache[keys[i]] = e
E = np.stack([cache[k] for k in keys])
np.savez(cf, keys=np.array(list(cache.keys())), emb=np.stack(list(cache.values())))

# ---------- PCA 32 chiều trên toàn bộ điểm của df_scope_p1, gộp đơn vị (như step_s2_features.py) ----------
pca = PCA(32, random_state=SEED, whiten=True).fit(E)
say(f"PCA khớp trên {len(E):,} điểm lấy mẫu (mọi đơn vị có hình học của df_scope_p1); 32 chiều giữ {pca.explained_variance_ratio_.sum():.1%} phương sai; "
    f"8 chiều đầu {pca.explained_variance_ratio_[:8].sum():.1%}")
Z = pd.DataFrame(pca.transform(E), columns=[f"pc{i:02d}" for i in range(32)])
Z["unit_id"] = pts.unit_id.values
g = Z.groupby("unit_id")
pcs8 = [f"pc{i:02d}" for i in range(8)]
u_emb = g.mean().add_suffix("_tb").join(g[pcs8].std().fillna(0).add_suffix("_dl")).join(g[pcs8].min().add_suffix("_min"))
u_idx = F.groupby("unit_id")[ci].mean()
U = u_idx.join(u_emb)

meta = units.set_index("unit_id")[["ward", "n_tin"]]
t = U.join(meta)
wm = t.groupby("ward").apply(lambda x: pd.Series(np.average(x[U.columns], axis=0, weights=x.n_tin), index=U.columns), include_groups=False)
has = loc.unit_id.isin(U.index).values
A = U.reindex(loc.unit_id.where(has)).reset_index(drop=True)
B = wm.reindex(loc.phuong).reset_index(drop=True)
o = A.where(np.repeat(has[:, None], A.shape[1], axis=1), B)
o.insert(0, "scope_row", loc.scope_row.values)
o.insert(1, "id", loc.id.values)
o["dac_trung_muc_phuong"] = (~has).astype(int)
o.to_parquet(OUT / "listing_sat_p1.parquet")
say(f"Đã lưu data/interim/sat/listing_sat_p1.parquet: {o.shape}; {len(ci)} cột chỉ số + {u_emb.shape[1]} cột embedding; tin dùng mức phường {int((~has).sum()):,}; "
    f"thiếu lớn nhất {o.iloc[:, 2:].isna().mean().max():.2%}")
LOG.close()

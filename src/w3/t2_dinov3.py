# T2 (sổ việc tuần 3): DINOv3 so với ResNet50 (SSL4EO). Khai báo: decision_log.md điểm 156–166 (commit b9ece30).
# Chế độ:
#   buoc0 : (a) tái lập PCA + gộp của SSL4EO từ vector đã lưu, so data/interim/sat/listing_sat_p1.parquet (≤ 1e-9);
#           (b) trích DINOv3 cho 64 điểm, báo thời gian mỗi ảnh và ước tổng. Ghi results/w3/t2_buoc0.json (điều kiện điểm 159).
#   trich : trích toàn bộ 6.357 điểm theo khối 256 (cache/w3/dinov3_parts/), bỏ qua khối đã có; xong thì kiểm đủ, ghép,
#           PCA + gộp (data/interim/sat_dinov3_p1.parquet) và vẽ hai hình kiểm vector (điểm 161). Chạy độc lập với phiên LLM.
# Chạy từ thư mục gốc: C:\Users\ADMIN\miniconda3\python.exe src\w3\t2_dinov3.py <chế độ>
import os, sys, json, time, hashlib
os.environ["HF_HUB_OFFLINE"] = "1"                     # trọng số đã tải; không gọi mạng
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "src" / "lib"))
import numpy as np, pandas as pd, geopandas as gpd, rasterio, torch
from sklearn.decomposition import PCA

MODE = sys.argv[1]
SEED, WIN, KHOI, BATCH = 42, 224, 256, 16
REPO, REV = "facebook/dinov3-vitl16-pretrain-sat493m", "f692fa42da72c6797b67cd73494a168d1120d3ee"
MEAN = torch.tensor([0.430, 0.411, 0.296])[None, :, None, None]
STD = torch.tensor([0.213, 0.156, 0.143])[None, :, None, None]
TIF = "data/external/sentinel2/s2_median_2025.tif"
OUT, CACHE, PARTS = ROOT / "results/w3", ROOT / "cache/w3", ROOT / "cache/w3/dinov3_parts"
PARTS.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / ("log_t2_trich.txt" if MODE == "trich" else "log_t2_dinov3.txt"), "a", encoding="utf-8")


def say(s=""):
    s = f"[{time.strftime('%H:%M:%S')}] {s}"
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def git_commit():
    import subprocess
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()


say(f"===== T2 chế độ {MODE} | commit {git_commit()} | torch {torch.__version__} | luồng CPU {os.cpu_count()} =====")

# ---------- dữ liệu dùng chung: điểm lấy mẫu (thứ tự cố định = thứ tự dòng của file), ảnh, kéo giãn ----------
pts = gpd.read_file("data/interim/unit_points_p1.gpkg").to_crs(32649)
N = len(pts)
assert N == 6357, N
with rasterio.open(TIF) as src:
    tf = src.transform
    S = src.read([3, 2, 1]).astype(np.float32)           # đỏ, lục, lam (thứ tự kênh của ảnh: lam, lục, đỏ, nir, swir, số quan sát)
red = S[0]
rows, cols = rasterio.transform.rowcol(tf, pts.geometry.x.values, pts.geometry.y.values)
rows, cols = np.array(rows), np.array(cols)
valid_rgb = S[:, red > 0]
LO = np.percentile(valid_rgb, 1, axis=1)[:, None, None]
HI = np.percentile(valid_rgb, 99, axis=1)[:, None, None]
del valid_rgb
h = WIN // 2
PAD = np.pad(S, ((0, 0), (h, h), (h, h)))


def chip(i):
    a, b = rows[i] + h, cols[i] + h
    return PAD[:, a - h:a + h, b - h:b + h]


def tien_xu_ly(ix):
    x = torch.from_numpy(np.stack([chip(i) for i in ix]))
    x = ((x - torch.from_numpy(LO)) / torch.from_numpy(HI - LO)).clamp(0, 1)
    return (x - MEAN) / STD


def nap_mo_hinh():
    from transformers import AutoModel
    torch.set_num_threads(8)
    return AutoModel.from_pretrained(REPO, revision=REV).eval()


def trich(model, ix):
    out = []
    with torch.inference_mode():
        for s in range(0, len(ix), BATCH):
            out.append(model(pixel_values=tien_xu_ly(ix[s:s + BATCH])).pooler_output.numpy())
    return np.concatenate(out).astype(np.float32)


# ---------- gộp vector → đơn vị → phường → tin (chép từ src/w2/p1_sat_features.py dòng 126–147) ----------
units = gpd.read_file("data/interim/units_geom_p1.gpkg")
loc = pd.read_parquet("data/interim/listing_location_p1.parquet").sort_values("scope_row")


def gop(E, tien_to=""):
    pca = PCA(32, random_state=SEED, whiten=True).fit(E)
    Z = pd.DataFrame(pca.transform(E), columns=[f"{tien_to}pc{i:02d}" for i in range(32)])
    Z["unit_id"] = pts.unit_id.values
    U = Z.groupby("unit_id").mean().add_suffix("_tb")
    t = U.join(units.set_index("unit_id")[["ward", "n_tin"]])
    wm = t.groupby("ward").apply(lambda x: pd.Series(np.average(x[U.columns], axis=0, weights=x.n_tin), index=U.columns), include_groups=False)
    has = loc.unit_id.isin(U.index).values
    A = U.reindex(loc.unit_id.where(has)).reset_index(drop=True)
    B = wm.reindex(loc.phuong).reset_index(drop=True)
    o = A.where(np.repeat(has[:, None], A.shape[1], axis=1), B)
    o.insert(0, "scope_row", loc.scope_row.values)
    o.insert(1, "id", loc.id.values)
    return pca, Z, U, o


def ssl4eo_vectors():
    md5f = lambda f: hashlib.md5(Path(f).read_bytes()).hexdigest()
    base = md5f(TIF) + f"|ssl4eo|{WIN}|"
    keys = [hashlib.md5((base + f"{p.x:.6f},{p.y:.6f}").encode()).hexdigest() for p in pts.geometry]
    z = np.load("cache/w2/emb_ssl4eo_224_p1.npz", allow_pickle=False)
    cache = dict(zip(z["keys"], z["emb"]))
    assert all(k in cache for k in keys), "thiếu vector SSL4EO trong bộ nhớ đệm"
    return np.stack([cache[k] for k in keys])


# điểm thuộc đơn vị phần CV (để chỉ in thống kê trên phần CV, điểm 142)
khoa = set(pd.read_csv("W2/eval/lockbox_ids.csv").scope_row)
grp = pd.read_parquet("results/w2/groups_p1.parquet")[["scope_row", "unit_cv"]]
ncv = grp[~grp.scope_row.isin(khoa)].groupby("unit_cv").size()
diem_cv = pts.unit_id.isin(ncv.index).values


def ti_le_phuong_sai_cv(pca, E):
    """Tỉ lệ phương sai mà 32 thành phần giữ lại, tính trên điểm của đơn vị phần CV."""
    X = E[diem_cv] - pca.mean_
    tot = (X ** 2).sum()
    proj = X @ pca.components_.T
    return float((proj ** 2).sum() / tot), float((proj[:, :8] ** 2).sum() / tot)


if MODE == "buoc0":
    # (a) tái lập PCA + gộp của SSL4EO
    E = ssl4eo_vectors()
    pca, Z, U, o = gop(E)
    W = pd.read_parquet("data/interim/sat/listing_sat_p1.parquet").sort_values("scope_row").reset_index(drop=True)
    assert (W.scope_row.values == o.scope_row.values).all() and (W.id.values == o.id.values).all()
    pcs = [f"pc{i:02d}_tb" for i in range(32)]
    d = float(np.abs(o[pcs].values - W[pcs].values).max())
    ok_a = d <= 1e-9
    say(f"(a) Tái lập PCA + gộp SSL4EO từ cache/w2/emb_ssl4eo_224_p1.npz: 32 cột × {len(o):,} tin; lệch tuyệt đối lớn nhất {d:.3e} → {'khớp' if ok_a else 'LỆCH'}")
    # (b) đo thời gian DINOv3 trên 64 điểm
    model = nap_mo_hinh()
    say(f"Khoảng kéo giãn RGB p1–p99 (đỏ, lục, lam): {LO.ravel().round(0).tolist()} – {HI.ravel().round(0).tolist()}")
    trich(model, np.arange(4))                                          # khởi động, không tính giờ
    ix = np.sort(np.random.default_rng(SEED).choice(N, 64, replace=False))
    t0 = time.time()
    e = trich(model, ix)
    mg = (time.time() - t0) / len(ix)
    tong_h = mg * N / 3600
    ok_b = tong_h <= 6
    say(f"(b) DINOv3 64 điểm: {mg:.2f} giây mỗi ảnh; vector {e.shape}, hữu hạn {bool(np.isfinite(e).all())}; ước tổng 6.357 điểm: {tong_h:.1f} giờ → "
        f"{'≤ 6 giờ' if ok_b else 'TRÊN 6 giờ'}")
    tiep = ok_a and ok_b
    json.dump(dict(lech_a=d, khop_a=ok_a, giay_moi_anh=mg, uoc_gio=tong_h, duoi_6_gio=ok_b, chay_tiep=tiep),
              open(OUT / "t2_buoc0.json", "w", encoding="utf-8"), indent=1)
    say(f"Điều kiện điểm 159: {'ĐẠT → chạy tiếp phần trích toàn bộ' if tiep else 'KHÔNG ĐẠT → dừng báo người dùng'}")
    sys.exit()

if MODE == "trich":
    n_khoi = (N + KHOI - 1) // KHOI
    con = [k for k in range(n_khoi) if not (PARTS / f"khoi_{k:03d}.npy").exists()]
    say(f"{n_khoi} khối × {KHOI} điểm; đã có {n_khoi - len(con)}, còn {len(con)}")
    if con:
        model = nap_mo_hinh()
        t_bat_dau, xong = time.time(), 0
        for k in con:
            ix = np.arange(k * KHOI, min((k + 1) * KHOI, N))
            e = trich(model, ix)
            assert e.shape == (len(ix), 1024) and np.isfinite(e).all()
            tmp = PARTS / f"khoi_{k:03d}.tmp.npy"
            np.save(tmp, e); os.replace(tmp, PARTS / f"khoi_{k:03d}.npy")      # ghi xong mới đổi tên: khối dở không bị tính là có
            xong += 1
            tb = (time.time() - t_bat_dau) / xong
            say(f"Khối {k + 1}/{n_khoi} (điểm {ix[0]}–{ix[-1]}) xong; còn {len(con) - xong} khối, ước còn {tb * (len(con) - xong) / 60:.0f} phút")
    # kiểm đủ, không trùng, không thiếu
    parts = [np.load(PARTS / f"khoi_{k:03d}.npy") for k in range(n_khoi)]
    for k, p in enumerate(parts):
        assert p.shape == (min((k + 1) * KHOI, N) - k * KHOI, 1024), (k, p.shape)
    E = np.concatenate(parts)
    assert E.shape == (N, 1024) and np.isfinite(E).all()
    trung = int(pd.DataFrame(E).duplicated().sum())
    say(f"Kiểm: {E.shape[0]:,} điểm × {E.shape[1]} chiều, đủ {N:,}; hàng trùng hệt nhau: {trung} (điểm khác nhau có thể cùng cửa sổ nếu sát nhau)")
    np.save(CACHE / "emb_dinov3_224.npy", E)
    say(f"Đã lưu cache/w3/emb_dinov3_224.npy, md5 {hashlib.md5((CACHE / 'emb_dinov3_224.npy').read_bytes()).hexdigest()}")
    # PCA + gộp
    pca, Z, U, o = gop(E, "dv3_")
    o.to_parquet(ROOT / "data/interim/sat_dinov3_p1.parquet")
    a32, a8 = ti_le_phuong_sai_cv(pca, E)
    say(f"PCA DINOv3 khớp trên {N:,} điểm; trên điểm phần CV, 32 chiều giữ {a32:.1%} phương sai, 8 chiều đầu {a8:.1%}. "
        f"Đã lưu data/interim/sat_dinov3_p1.parquet {o.shape}")

    # ---------- hai hình kiểm vector (điểm 161), chỉ dùng đơn vị phần CV ----------
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    E_ssl = ssl4eo_vectors()
    pca_s, Z_s, U_s, _ = gop(E_ssl)
    wards = gpd.read_file("data/interim/wards_danang_47.gpkg").set_index("ten_moi_2025")
    um = units.set_index("unit_id")
    xy = pd.DataFrame({"unit_id": pts.unit_id, "x": pts.geometry.x, "y": pts.geometry.y}).groupby("unit_id").mean()
    cvu = xy.index[xy.index.isin(ncv.index)]
    du = pd.DataFrame({"n_cv": ncv.reindex(cvu).values, "quan": um.loc[cvu, "ward"].map(wards.quan).values}, index=cvu)
    du = du[du.n_cv >= 10].sort_index()
    rng = np.random.default_rng(SEED)
    quans = sorted(du.quan.unique())
    chon_q = sorted(rng.choice(quans, 6, replace=False))
    goc = [du[du.quan == q].index[rng.integers((du.quan == q).sum())] for q in chon_q]
    say(f"Hình láng giềng: 6 quận {chon_q}; đơn vị gốc {goc}")

    def vec_don_vi(Eraw):
        v = pd.DataFrame(Eraw).groupby(pts.unit_id.values).mean().loc[cvu]
        return v.values / np.linalg.norm(v.values, axis=1, keepdims=True)
    XYc = xy.loc[cvu].values
    ten = lambda u: f"{um.loc[u, 'street_name']}, {um.loc[u, 'ward']}"
    diem_dau = pd.Series(np.arange(N)).groupby(pts.unit_id.values).first()

    def hien(ax, u, tieu_de):
        c = chip(diem_dau[u])
        img = np.clip((c - LO) / (HI - LO), 0, 1).transpose(1, 2, 0)
        ax.imshow(img); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(tieu_de, fontsize=6)
    fig, axs = plt.subplots(12, 6, figsize=(12, 25))
    for khoi, (nhan, Eraw) in enumerate([("DINOv3", E), ("SSL4EO (ResNet50)", E_ssl)]):
        V = vec_don_vi(Eraw)
        for r, u in enumerate(goc):
            i = list(cvu).index(u)
            cos = V @ V[i]
            xa = np.hypot(*(XYc - XYc[i]).T) > 2240
            nb = np.argsort(-np.where(xa, cos, -np.inf))[:5]
            row = khoi * 6 + r
            hien(axs[row, 0], u, f"{nhan} | gốc:\n{ten(u)}")
            for j, k in enumerate(nb, 1):
                hien(axs[row, j], cvu[k], f"{ten(cvu[k])}\ncosin {cos[k]:.3f}".replace(".", ","))
    fig.suptitle("Ảnh Sentinel-2 (cửa sổ 2,24 km) của 6 đơn vị gốc và 5 đơn vị có vector gần nhất (cách xa hơn 2,24 km)\n"
                 "6 hàng trên: DINOv3; 6 hàng dưới: SSL4EO (ResNet50). Chỉ đơn vị phần CV.", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(ROOT / "figures/fig_w3_t2_lang_gieng.png", dpi=200)
    plt.close(fig)
    # tương quan hạng 8 thành phần đầu với 19 chỉ số phổ, mức đơn vị phần CV
    sys.path.insert(0, str(ROOT / "src" / "lib"))
    from features import SAT_IDX
    PHO = SAT_IDX[:19]
    pi = pd.read_parquet("data/interim/sat/point_indices_p1.parquet")
    I = pi.groupby("unit_id")[PHO].mean().loc[cvu]
    TEN_CS = {"ndvi": "NDVI (cây xanh)", "ndbi": "NDBI (xây dựng)", "mndwi": "MNDWI (nước)", "do_sang": "Độ sáng",
              "ti_le_xay_dung": "Tỉ lệ xây dựng", "ti_le_nuoc": "Tỉ lệ nước"}
    CO = {"150m": "ô 300 m", "500m": "ô 1 km", "1500m": "ô 3 km"}
    def nhan_cs(c):
        if c == "s2_ndvi_dolech_500m":
            return "Độ lệch NDVI, ô 1 km"
        b = c[3:]; k = b.rsplit("_", 1)
        return f"{TEN_CS[k[0]]}, {CO[k[1]]}"
    fig, axs = plt.subplots(1, 2, figsize=(15, 8))
    for ax, (nhan, Uu, tt) in zip(axs, [("DINOv3", U, "dv3_"), ("SSL4EO (ResNet50)", U_s, "")]):
        P = Uu.loc[cvu, [f"{tt}pc{i:02d}_tb" for i in range(8)]]
        R = pd.concat([P, I], axis=1).rank().corr().loc[P.columns, PHO]
        im = ax.imshow(R.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
        for a in range(R.shape[0]):
            for b in range(R.shape[1]):
                ax.text(b, a, f"{R.values[a, b]:.2f}".replace(".", ","), ha="center", va="center", fontsize=5.5)
        ax.set_yticks(range(8)); ax.set_yticklabels([f"Thành phần {i + 1}" for i in range(8)], fontsize=8)
        ax.set_xticks(range(len(PHO))); ax.set_xticklabels([nhan_cs(c) for c in PHO], rotation=75, ha="right", fontsize=7)
        ax.set_title(f"{nhan}: tương quan hạng Spearman\n({len(cvu):,} đơn vị phần CV)".replace(",", "."), fontsize=10)
    fig.colorbar(im, ax=axs, shrink=0.6, label="Hệ số tương quan hạng")
    fig.savefig(ROOT / "figures/fig_w3_t2_tuong_quan.png", dpi=200, bbox_inches="tight")
    say("Hình: figures/fig_w3_t2_lang_gieng.png, figures/fig_w3_t2_tuong_quan.png. XONG. Điểm dừng 2.")
    (OUT / "t2_trich_xong.flag").write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")

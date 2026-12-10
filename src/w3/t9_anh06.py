# T9 (sổ việc tuần 3): ảnh 0,6 m (được cung cấp, dùng cục bộ). Khai báo: decision_log.md điểm 167–181 (commit 575934d).
# Ràng buộc: không ghi ô ảnh cắt/ghép ra đĩa; chỉ lưu vector (cache/w3/, không vào git); hình có chứa ảnh chỉ lưu trong cache/w3/.
# Chế độ:
#   buoc0 : (a) tái lập PCA + gộp trên vector DINOv3 Sentinel-2 đã lưu, so data/interim/sat_dinov3_p1.parquet; (b) kiểm vị trí ô 5 điểm;
#           (c) nhúng 64 ô, ước tổng. Ghi results/w3/t9_buoc0.json (điều kiện điểm 174).
#   trich : nhúng 7.869 ô theo khối 256 (cache/w3/t9_parts/), chạy tiếp được; kiểm tự động (điểm 176); vector điểm; PCA + gộp;
#           hai hình kiểm. Ghi cờ results/w3/t9_trich_xong.flag (đạt) hoặc t9_trich_loi.flag (bất thường).
#   mota  : E1, E2 (điểm 177), phép so có điều kiện với v6 (điểm 178).
# Chạy từ thư mục gốc: C:\Users\ADMIN\miniconda3\python.exe src\w3\t9_anh06.py <chế độ>
import os, sys, json, time, math
os.environ["HF_HUB_OFFLINE"] = "1"
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "src" / "lib"))
import numpy as np, pandas as pd, geopandas as gpd, torch, torch.nn.functional as TF
from PIL import Image
from sklearn.decomposition import PCA

MODE = sys.argv[1]
SEED, KHOI, BATCH = 42, 256, 16
REPO, REV = "facebook/dinov3-vitl16-pretrain-sat493m", "f692fa42da72c6797b67cd73494a168d1120d3ee"
MEAN = torch.tensor([0.430, 0.411, 0.296])[None, :, None, None]
STD = torch.tensor([0.213, 0.156, 0.143])[None, :, None, None]
ANH = "D:/Download/anh-ve-tinh-da-nang/tiles_z18"
OUT, CACHE, PARTS = ROOT / "results/w3", ROOT / "cache/w3", ROOT / "cache/w3/t9_parts"
PARTS.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / {"trich": "log_t9_trich.txt", "mota": "log_t9_mota.txt"}.get(MODE, "log_t9_anh06.txt"), "a", encoding="utf-8")


def say(s=""):
    s = f"[{time.strftime('%H:%M:%S')}] {s}"
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def git_commit():
    import subprocess
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()


say(f"===== T9 chế độ {MODE} | commit {git_commit()} =====")

# ---------- điểm lấy mẫu → ô z18; danh sách ô cố định ----------
pts = gpd.read_file("data/interim/unit_points_p1.gpkg")
N = len(pts); assert N == 6357
ll = pts.to_crs(4326)
lon, la = ll.geometry.x.values, ll.geometry.y.values
n18 = 2 ** 18
TX = np.floor((lon + 180) / 360 * n18).astype(int)
TY = np.floor((1 - np.log(np.tan(np.radians(la)) + 1 / np.cos(np.radians(la))) / math.pi) / 2 * n18).astype(int)
O_DIEM = [[(a + dx, b + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1)] for a, b in zip(TX, TY)]
O_LIST = sorted({o for ds in O_DIEM for o in ds})
O_IDX = {o: i for i, o in enumerate(O_LIST)}
fname = lambda o: f"{ANH}/18_{o[0]}_{o[1]}.jpg"


def tien_xu_ly(os_):
    x = torch.from_numpy(np.stack([np.asarray(Image.open(fname(o)).convert("RGB"), dtype=np.float32) / 255 for o in os_])).permute(0, 3, 1, 2)
    x = TF.interpolate(x, size=(224, 224), mode="bilinear", align_corners=False, antialias=True)
    return (x - MEAN) / STD


def nap_mo_hinh():
    from transformers import AutoModel
    torch.set_num_threads(8)
    return AutoModel.from_pretrained(REPO, revision=REV).eval()


def nhung(model, os_):
    out = []
    with torch.inference_mode():
        for s in range(0, len(os_), BATCH):
            out.append(model(pixel_values=tien_xu_ly(os_[s:s + BATCH])).pooler_output.numpy())
    return np.concatenate(out).astype(np.float32)


# ---------- gộp (chép nguyên hàm gop của src/w3/t2_dinov3.py) ----------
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


khoa = set(pd.read_csv("W2/eval/lockbox_ids.csv").scope_row)
grp = pd.read_parquet("results/w2/groups_p1.parquet")[["scope_row", "unit_cv"]]
ncv = grp[~grp.scope_row.isin(khoa)].groupby("unit_cv").size()
diem_cv = pts.unit_id.isin(ncv.index).values


def ti_le_phuong_sai_cv(pca, E):
    X = E[diem_cv] - pca.mean_; proj = X @ pca.components_.T
    return float((proj ** 2).sum() / (X ** 2).sum()), float((proj[:, :8] ** 2).sum() / (X ** 2).sum())


if MODE == "buoc0":
    # (a) tái lập gộp trên vector DINOv3 Sentinel-2 của T2
    E2 = np.load(CACHE / "emb_dinov3_224.npy")
    _, _, _, o = gop(E2, "dv3_")
    W = pd.read_parquet("data/interim/sat_dinov3_p1.parquet").sort_values("scope_row").reset_index(drop=True)
    cs = [f"dv3_pc{i:02d}_tb" for i in range(32)]
    assert (W.scope_row.values == o.scope_row.values).all()
    d = float(np.abs(o[cs].values - W[cs].values).max()); ok_a = d <= 1e-9
    say(f"(a) Tái lập PCA + gộp trên vector DINOv3 Sentinel-2: 32 cột × {len(o):,} tin; lệch lớn nhất {d:.3e} → {'khớp' if ok_a else 'LỆCH'}")
    # (b) vị trí ô của 5 điểm
    ix = np.random.default_rng(SEED).choice(N, 5, replace=False)
    ok_b = True
    for i in ix:
        a, b = TX[i], TY[i]
        clon = (a + 0.5) / n18 * 360 - 180
        clat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (b + 0.5) / n18))))
        dm = math.hypot((lon[i] - clon) * 111320 * math.cos(math.radians(la[i])), (la[i] - clat) * 111320)
        du = all(os.path.exists(fname(o)) for o in O_DIEM[i])
        ok_b &= (dm <= 104) and du
        say(f"(b) điểm #{i}: tâm ô 18_{a}_{b} cách điểm {dm:.1f} m (≤ 104 m); đủ 9 file quanh điểm: {du}")
    say(f"Danh sách ô cần nhúng: {len(O_LIST):,} (khai báo 7.869)")
    ok_b &= len(O_LIST) == 7869
    # (c) đo thời gian
    model = nap_mo_hinh()
    nhung(model, O_LIST[:4])
    sub = [O_LIST[k] for k in np.sort(np.random.default_rng(SEED).choice(len(O_LIST), 64, replace=False))]
    t0 = time.time(); e = nhung(model, sub); mg = (time.time() - t0) / 64
    tong = mg * len(O_LIST) / 3600; ok_c = tong <= 3
    say(f"(c) 64 ô: {mg:.2f} giây mỗi ảnh; vector {e.shape}, hữu hạn {bool(np.isfinite(e).all())}; ước tổng {len(O_LIST):,} ô: {tong:.2f} giờ")
    tiep = ok_a and ok_b and ok_c
    json.dump(dict(lech_a=d, khop_a=ok_a, khop_b=ok_b, giay_moi_anh=mg, uoc_gio=tong, chay_tiep=tiep), open(OUT / "t9_buoc0.json", "w", encoding="utf-8"), indent=1)
    say(f"Điều kiện điểm 174: {'ĐẠT → chạy tiếp phần trích' if tiep else 'KHÔNG ĐẠT → dừng báo người dùng'}")
    sys.exit()

if MODE == "trich":
    n_khoi = (len(O_LIST) + KHOI - 1) // KHOI
    con = [k for k in range(n_khoi) if not (PARTS / f"khoi_{k:03d}.npy").exists()]
    say(f"{len(O_LIST):,} ô; {n_khoi} khối × {KHOI}; đã có {n_khoi - len(con)}, còn {len(con)}")
    if con:
        model = nap_mo_hinh()
        t_bd, xong = time.time(), 0
        for k in con:
            os_ = O_LIST[k * KHOI:(k + 1) * KHOI]
            e = nhung(model, os_)
            assert e.shape == (len(os_), 1024) and np.isfinite(e).all()
            tmp = PARTS / f"khoi_{k:03d}.tmp.npy"; np.save(tmp, e); os.replace(tmp, PARTS / f"khoi_{k:03d}.npy")
            xong += 1
            say(f"Khối {k + 1}/{n_khoi} xong; còn {len(con) - xong} khối, ước còn {(time.time() - t_bd) / xong * (len(con) - xong) / 60:.0f} phút")
    loi = []
    try:
        parts = [np.load(PARTS / f"khoi_{k:03d}.npy") for k in range(n_khoi)]
        for k, p in enumerate(parts):
            if p.shape != (len(O_LIST[k * KHOI:(k + 1) * KHOI]), 1024): loi.append(f"khối {k} sai kích thước {p.shape}")
        EO = np.concatenate(parts)
        if EO.shape != (7869, 1024): loi.append(f"số ô {EO.shape[0]} ≠ 7.869")
        if not np.isfinite(EO).all(): loi.append("có giá trị không hữu hạn")
        if len(set(O_LIST)) != len(O_LIST): loi.append("danh sách ô có trùng")
        say(f"Kiểm ô: {EO.shape[0]:,} ô × {EO.shape[1]}; ô trùng trong danh sách {len(O_LIST) - len(set(O_LIST))}; hữu hạn {bool(np.isfinite(EO).all())}; "
            f"vector ô trùng hệt nhau {int(pd.DataFrame(EO).duplicated().sum())}")
        E = np.stack([EO[[O_IDX[o] for o in ds]].mean(axis=0) for ds in O_DIEM])
        if E.shape != (N, 1024) or not np.isfinite(E).all(): loi.append("vector điểm không đủ 6.357 hoặc không hữu hạn")
        np.save(CACHE / "t9_emb_o.npy", EO); np.save(CACHE / "t9_emb_diem.npy", E)
        pca, Z, U, o = gop(E, "a06_")
        o.to_parquet(ROOT / "data/interim/sat_anh06_p1.parquet")
        a32, a8 = ti_le_phuong_sai_cv(pca, E)
        say(f"Vector điểm {E.shape}; PCA ảnh 0,6 m trên điểm phần CV: 32 chiều giữ {a32:.1%} phương sai, 8 chiều đầu {a8:.1%}. Đã lưu data/interim/sat_anh06_p1.parquet {o.shape}")
        # điểm phần CV có ô trắng/một màu trong 3×3 ô
        xau = pd.read_csv(OUT / "t9_o_loi.csv", encoding="utf-8-sig").file_name
        xau = {tuple(int(v) for v in f[3:-4].split("_")) for f in xau}
        bi = np.array([any(o in xau for o in ds) for ds in O_DIEM])
        say(f"Điểm phần CV có ít nhất 1 ô trắng hoặc gần như một màu trong 3×3 ô: {int(bi[diem_cv].sum())}/{int(diem_cv.sum()):,}")
    except Exception as ex:
        loi.append(f"{type(ex).__name__}: {ex}")
    if loi:
        say(f"BẤT THƯỜNG: {loi}. Dừng báo người dùng.")
        (OUT / "t9_trich_loi.flag").write_text("; ".join(loi), encoding="utf-8")
        sys.exit(1)
    # ---------- hai hình kiểm ----------
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from features import SAT_IDX
    PHO = SAT_IDX[:19]
    xy = pd.DataFrame({"unit_id": pts.unit_id, "x": pts.geometry.x, "y": pts.geometry.y}).groupby("unit_id").mean()
    cvu = xy.index[xy.index.isin(ncv.index)]
    I = pd.read_parquet("data/interim/sat/point_indices_p1.parquet").groupby("unit_id")[PHO].mean().loc[cvu]
    TEN_CS = {"ndvi": "NDVI (cây xanh)", "ndbi": "NDBI (xây dựng)", "mndwi": "MNDWI (nước)", "do_sang": "Độ sáng",
              "ti_le_xay_dung": "Tỉ lệ xây dựng", "ti_le_nuoc": "Tỉ lệ nước"}
    CO = {"150m": "ô 300 m", "500m": "ô 1 km", "1500m": "ô 3 km"}
    nhan_cs = lambda c: "Độ lệch NDVI, ô 1 km" if c == "s2_ndvi_dolech_500m" else f"{TEN_CS[c[3:].rsplit('_', 1)[0]]}, {CO[c[3:].rsplit('_', 1)[1]]}"
    P = U.loc[cvu, [f"a06_pc{i:02d}_tb" for i in range(8)]]
    R = pd.concat([P, I], axis=1).rank().corr().loc[P.columns, PHO]
    fig, ax = plt.subplots(figsize=(9, 6))
    im = ax.imshow(R.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    for a in range(R.shape[0]):
        for b in range(R.shape[1]):
            ax.text(b, a, f"{R.values[a, b]:.2f}".replace(".", ","), ha="center", va="center", fontsize=5.5)
    ax.set_yticks(range(8)); ax.set_yticklabels([f"Thành phần {i + 1}" for i in range(8)], fontsize=8)
    ax.set_xticks(range(len(PHO))); ax.set_xticklabels([nhan_cs(c) for c in PHO], rotation=75, ha="right", fontsize=7)
    ax.set_title(f"DINOv3 trên ảnh 0,6 m (3×3 ô): tương quan hạng Spearman với chỉ số phổ Sentinel-2\n({len(cvu):,} đơn vị phần CV)".replace(",", ".").replace("0.6", "0,6"), fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.8, label="Hệ số tương quan hạng")
    fig.savefig(ROOT / "figures/fig_w3_t9_tuong_quan.png", dpi=200, bbox_inches="tight"); plt.close(fig)
    # láng giềng (chứa ô ảnh): CHỈ lưu cục bộ trong cache/w3/
    wards = gpd.read_file("data/interim/wards_danang_47.gpkg").set_index("ten_moi_2025")
    um = units.set_index("unit_id")
    du = pd.DataFrame({"n_cv": ncv.reindex(cvu).values, "quan": um.loc[cvu, "ward"].map(wards.quan).values}, index=cvu)
    du = du[du.n_cv >= 10].sort_index()
    rng = np.random.default_rng(SEED)
    chon_q = sorted(rng.choice(sorted(du.quan.unique()), 6, replace=False))
    goc = [du[du.quan == q].index[rng.integers((du.quan == q).sum())] for q in chon_q]
    V = pd.DataFrame(E).groupby(pts.unit_id.values).mean().loc[cvu].values
    V = V / np.linalg.norm(V, axis=1, keepdims=True)
    XYc = xy.loc[cvu].values
    diem_dau = pd.Series(np.arange(N)).groupby(pts.unit_id.values).first()
    ten = lambda u: f"{um.loc[u, 'street_name']}, {um.loc[u, 'ward']}"
    fig, axs = plt.subplots(6, 6, figsize=(12, 13))
    for r, u in enumerate(goc):
        i = list(cvu).index(u); cos = V @ V[i]
        nb = np.argsort(-np.where(np.hypot(*(XYc - XYc[i]).T) > 440, cos, -np.inf))[:5]
        for j, (uu, tt) in enumerate([(u, f"gốc: {ten(u)}")] + [(cvu[k], f"{ten(cvu[k])}\ncosin {cos[k]:.3f}".replace(".", ",")) for k in nb]):
            axs[r, j].imshow(Image.open(fname((TX[diem_dau[uu]], TY[diem_dau[uu]]))).convert("RGB"))
            axs[r, j].set_xticks([]); axs[r, j].set_yticks([]); axs[r, j].set_title(tt, fontsize=6)
    fig.suptitle("Ảnh 0,6 m (ô chứa điểm đầu của đơn vị): 6 đơn vị gốc và 5 đơn vị có vector gần nhất (cách xa hơn 440 m). CHỈ LƯU CỤC BỘ.", fontsize=9)
    fig.tight_layout(rect=[0, 0, 1, 0.97]); fig.savefig(CACHE / "t9_lang_gieng.png", dpi=200); plt.close(fig)
    say(f"Hình: figures/fig_w3_t9_tuong_quan.png; hình láng giềng chỉ lưu cục bộ cache/w3/t9_lang_gieng.png (6 quận {[str(q) for q in chon_q]}). "
        "Kiểm tự động đạt (điểm 176) → đi tiếp E1, E2.")
    (OUT / "t9_trich_xong.flag").write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")

if MODE == "mota":
    # E1, E2 (điểm 177) và phép so có điều kiện với v6 (điểm 178). Nền v4, PARAMS_V4, s42; bộ lấy mẫu lại chung với T1, T2.
    from eval_lib import load_p1, read_oof, cluster_p1, metrics, bootstrap_p1
    from features import V4, V6, V6_PARAMS, CAT_P1
    from p1_model_lib import Data, PARAMS_V4
    COL, TRAN = "fold_don_vi_s42", 0.036
    A06 = [f"a06_pc{i:02d}_tb" for i in range(32)]

    class DataA06(Data):
        def __init__(self):
            b = load_p1(with_osm=True, with_sat=False)
            t = pd.read_parquet(ROOT / "data/interim/sat_anh06_p1.parquet").sort_values("scope_row").reset_index(drop=True)
            assert (t.scope_row.values == b.scope_row.values).all() and (t.id.values == b.id.values).all()
            for c in A06:
                b[c] = t[c].values
            for c in CAT_P1:
                b[c] = b[c].astype("category")
            self.b, self.y = b, b.y.values
            self.cv = (b.tap == "cv").values
            assert self.cv.sum() == 43187
            self._loc = {}

    D = DataA06(); m = D.cv; y, b = D.y[m], D.b[m]

    def saved(tag):
        t = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet")
        p = np.full(len(D.b), np.nan); p[t.scope_row.values] = t.pred.values
        assert (~np.isnan(p) == m).all(); return p[m]

    t0 = time.time()
    p = D.run_gbm(V4 + A06, COL, PARAMS_V4)
    r = D.save_run("w3_t9_v4_a06", COL, p, "T9 (decision_log điểm 177): v4 + 32 PCA DINOv3 trên ảnh 0,6 m (3×3 ô), PARAMS_V4")
    say(f"w3_t9_v4_a06: {len(V4 + A06)} cột, R² {r['R2']:.4f}, MdAPE {r['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây)")
    P = {"a06": p[m], "v4": saved("v4"), "resnet": saved("w3_t1_v4_pca"), "dv3": saved("w3_t2_v4_dv3")}
    cl = pd.factorize(cluster_p1(b, "don_vi"))[0]; K = cl.max() + 1
    Wm = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
    n_, sy, syy = np.bincount(cl, minlength=K), np.bincount(cl, y, K), np.bincount(cl, y * y, K)
    sst = Wm @ syy - (Wm @ sy) ** 2 / (Wm @ n_)
    RB = {k: 1 - (Wm @ np.bincount(cl, (y - q) ** 2, K)) / sst for k, q in P.items()}
    R = {k: metrics(y, q) for k, q in P.items()}
    delta = lambda a, c: (R[a]["R2"] - R[c]["R2"], np.percentile(RB[a] - RB[c], 2.5), np.percentile(RB[a] - RB[c], 97.5))
    T1 = pd.read_csv(OUT / "t1_anh.csv", encoding="utf-8-sig").set_index("phep").loc["M1"]
    dm1 = delta("resnet", "v4")
    assert np.allclose(dm1, (T1.dR2, T1.lo, T1.hi)), "bộ lấy mẫu lại không khớp T1"
    say(f"Kiểm: M1 tính lại {dm1[0]:+.4f} [{dm1[1]:+.4f}; {dm1[2]:+.4f}] khớp results/w3/t1_anh.csv")
    E = np.load(CACHE / "t9_emb_diem.npy"); E2 = np.load(CACHE / "emb_dinov3_224.npy")
    pv = {}
    for ten, X in [("ảnh 0,6 m (DINOv3, 3×3 ô)", E), ("Sentinel-2 (DINOv3, 2,24 km)", E2)]:
        pv[ten] = ti_le_phuong_sai_cv(PCA(32, random_state=SEED, whiten=True).fit(X), X)
        say(f"PCA {ten}: trên điểm phần CV, 32 chiều giữ {pv[ten][0]:.1%} phương sai; 8 chiều đầu {pv[ten][1]:.1%}")
    rows = []
    for ten, a, c, mo_ta in [("M1 (T1, đặt cạnh)", "resnet", "v4", "(v4 + 32 PCA ResNet50, Sentinel-2) − v4"),
                             ("D1 (T2, đặt cạnh)", "dv3", "v4", "(v4 + 32 PCA DINOv3, Sentinel-2) − v4"),
                             ("E1", "a06", "v4", "(v4 + 32 PCA DINOv3, ảnh 0,6 m) − v4"),
                             ("E2", "a06", "dv3", "(v4 + DINOv3 ảnh 0,6 m) − (v4 + DINOv3 Sentinel-2)")]:
        d, lo, hi = delta(a, c)
        if ten == "E2":
            doc = "ảnh 0,6 m hơn Sentinel-2" if lo > 0 else ("kém" if hi < 0 else "không phân biệt được")
        else:
            doc = "có đóng góp riêng" if lo > 0 else ("làm kém" if hi < 0 else "không phân biệt được với 0")
        rows.append(dict(phep=ten, mo_ta=mo_ta, R2_mo_hinh=R[a]["R2"], R2_moc=R[c]["R2"], MdAPE_mo_hinh=R[a]["MdAPE_pct"], dR2=d, lo=lo, hi=hi,
                         ti_le_tran_pct=d / TRAN * 100, doc_theo_luat=doc))
        say(f"{ten}: {mo_ta}: ΔR² {d:+.4f} [{lo:+.4f}; {hi:+.4f}] ({d / TRAN * 100:+.1f}% của 0,036) → {doc}")
    e1 = rows[2]
    if e1["lo"] > 0:
        say("Điểm 178: KTC của E1 nằm trên 0 → chạy (v6 + 32 PCA ảnh 0,6 m) − v6.")
        p6n = D.run_gbm(V6 + A06, COL, V6_PARAMS)
        r6n = D.save_run("w3_t9_v6_a06", COL, p6n, "T9 (decision_log điểm 178): v6 + 32 PCA ảnh 0,6 m, tham số v6_thu_24")
        P6 = saved("v6")
        bs = bootstrap_p1(y, {"v6": P6, "x": p6n[m]}, b, "don_vi", base="v6").set_index("mô_hình").loc["x"]
        d = r6n["R2"] - metrics(y, P6)["R2"]; ok = bs.dR2_lo > 0 and d >= 0.005
        rows.append(dict(phep="v6 + ảnh 0,6 m − v6", mo_ta="(v6 + 32 PCA ảnh 0,6 m) − v6", R2_mo_hinh=r6n["R2"], dR2=d, lo=bs.dR2_lo, hi=bs.dR2_hi,
                         doc_theo_luat="qua luật 7.2 (a) và (c)" if ok else "không qua luật 7.2 (a) và (c)"))
        say(f"(v6 + ảnh 0,6 m) − v6: ΔR² {d:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}] → {rows[-1]['doc_theo_luat']}")
    else:
        say("Điểm 178: KTC của E1 không nằm trên 0 → không chạy phép so với v6.")
    T = pd.DataFrame(rows)
    T["pca_a06_32_pct"] = pv["ảnh 0,6 m (DINOv3, 3×3 ô)"][0] * 100; T["pca_dv3_s2_32_pct"] = pv["Sentinel-2 (DINOv3, 2,24 km)"][0] * 100
    T.to_csv(OUT / "t9_anh06.csv", index=False, encoding="utf-8-sig")
    say(f"Số phép thử T9 đã chạy: {len(rows) - 2}. Điểm dừng 3.")

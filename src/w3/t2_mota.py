# T2, sau điểm dừng 2: hai phép mô tả D1, D2 (decision_log điểm 162) và phép so có điều kiện với v6 (điểm 163).
# Chỉ PHẦN CV, kịch bản chính, lần chia s42, seed 42; nền v4, tham số bậc thang PARAMS_V4; một bộ lấy mẫu lại chung với T1.
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t2_mota.py
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd, hashlib
from pathlib import Path
from sklearn.decomposition import PCA
from eval_lib import load_p1, read_oof, cluster_p1, metrics, git_commit, SEED, ROOT
from features import V4, V6, V6_PARAMS, CAT_P1
from p1_model_lib import Data, PARAMS_V4

COL = "fold_don_vi_s42"
OUT = ROOT / "results/w3"
LOG = open(OUT / "log_t2_mota.txt", "a", encoding="utf-8")
TRAN = 0.036
DV3 = [f"dv3_pc{i:02d}_tb" for i in range(32)]


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T2 D1, D2 | commit {git_commit()} =====")


class DataDV3(Data):
    """Như p1_model_lib.Data, thêm 32 cột PCA DINOv3 từ data/interim/sat_dinov3_p1.parquet. Không sửa W2."""
    def __init__(self):
        b = load_p1(with_osm=True, with_sat=False)
        t = pd.read_parquet(ROOT / "data/interim/sat_dinov3_p1.parquet").sort_values("scope_row").reset_index(drop=True)
        assert (t.scope_row.values == b.scope_row.values).all() and (t.id.values == b.id.values).all()
        for c in DV3:
            b[c] = t[c].values
        for c in CAT_P1:
            b[c] = b[c].astype("category")
        self.b, self.y = b, b.y.values
        self.cv = (b.tap == "cv").values
        assert self.cv.sum() == 43187
        self._loc = {}


D = DataDV3()
m = D.cv
y, b = D.y[m], D.b[m]


def saved(tag):
    t = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet")
    p = np.full(len(D.b), np.nan); p[t.scope_row.values] = t.pred.values
    assert (~np.isnan(p) == m).all()
    return p[m]


# lượt mới
t0 = time.time()
p = D.run_gbm(V4 + DV3, COL, PARAMS_V4)
r = D.save_run("w3_t2_v4_dv3", COL, p, "T2 (decision_log điểm 162): v4 + 32 PCA DINOv3, PARAMS_V4")
say(f"w3_t2_v4_dv3: {len(V4 + DV3)} cột, R² {r['R2']:.4f}, MdAPE {r['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây)")
P = {"dv3": p[m], "v4": saved("v4"), "resnet": saved("w3_t1_v4_pca")}

# một bộ lấy mẫu lại chung với T1 (cách tính như src/w3/t1_anh.py)
cl = pd.factorize(cluster_p1(b, "don_vi"))[0]
K = cl.max() + 1
W = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
n_, sy, syy = np.bincount(cl, minlength=K), np.bincount(cl, y, K), np.bincount(cl, y * y, K)
sst = W @ syy - (W @ sy) ** 2 / (W @ n_)
RB = {k: 1 - (W @ np.bincount(cl, (y - q) ** 2, K)) / sst for k, q in P.items()}
R = {k: metrics(y, q) for k, q in P.items()}


def delta(a, c):
    d = R[a]["R2"] - R[c]["R2"]; bs = RB[a] - RB[c]
    return d, np.percentile(bs, 2.5), np.percentile(bs, 97.5)


# kiểm: M1 tính lại khớp T1
T1 = pd.read_csv(OUT / "t1_anh.csv", encoding="utf-8-sig").set_index("phep").loc["M1"]
dm1, lo1, hi1 = delta("resnet", "v4")
assert np.isclose(dm1, T1.dR2) and np.isclose(lo1, T1.lo) and np.isclose(hi1, T1.hi), "bộ lấy mẫu lại không khớp T1"
say(f"Kiểm: M1 tính lại {dm1:+.4f} [{lo1:+.4f}; {hi1:+.4f}] khớp results/w3/t1_anh.csv")

# tỉ lệ phương sai PCA giữ lại trên điểm phần CV, hai bộ mã hóa (cùng cách đo)
pts = gpd.read_file("data/interim/unit_points_p1.gpkg").to_crs(32649)
khoa = set(pd.read_csv("W2/eval/lockbox_ids.csv").scope_row)
grp = pd.read_parquet("results/w2/groups_p1.parquet")[["scope_row", "unit_cv"]]
diem_cv = pts.unit_id.isin(set(grp[~grp.scope_row.isin(khoa)].unit_cv)).values
md5f = lambda f: hashlib.md5(Path(f).read_bytes()).hexdigest()
base = md5f("data/external/sentinel2/s2_median_2025.tif") + "|ssl4eo|224|"
z = np.load("cache/w2/emb_ssl4eo_224_p1.npz", allow_pickle=False); cache = dict(zip(z["keys"], z["emb"]))
E_ssl = np.stack([cache[hashlib.md5((base + f"{q.x:.6f},{q.y:.6f}").encode()).hexdigest()] for q in pts.geometry])
E_dv3 = np.load("cache/w3/emb_dinov3_224.npy")
pv = {}
for ten, E in [("DINOv3", E_dv3), ("ResNet50 SSL4EO", E_ssl)]:
    pca = PCA(32, random_state=SEED, whiten=True).fit(E)
    X = E[diem_cv] - pca.mean_; proj = X @ pca.components_.T
    pv[ten] = ((proj ** 2).sum() / (X ** 2).sum(), (proj[:, :8] ** 2).sum() / (X ** 2).sum(), E.shape[1])
    say(f"PCA {ten} ({E.shape[1]} chiều): trên {int(diem_cv.sum()):,} điểm phần CV, 32 chiều giữ {pv[ten][0]:.1%} phương sai; 8 chiều đầu {pv[ten][1]:.1%}")

# D1, D2 (điểm 162)
rows = []
for ten, a, c, mo_ta in [("M1 (T1, đặt cạnh)", "resnet", "v4", "(v4 + 32 PCA ResNet50) − v4"),
                         ("D1", "dv3", "v4", "(v4 + 32 PCA DINOv3) − v4"),
                         ("D2", "dv3", "resnet", "(v4 + 32 PCA DINOv3) − (v4 + 32 PCA ResNet50)")]:
    d, lo, hi = delta(a, c)
    if ten == "D2":
        doc = "DINOv3 hơn ResNet" if lo > 0 else ("kém ResNet" if hi < 0 else "không phân biệt được")
    else:
        doc = "có đóng góp riêng" if lo > 0 else ("làm kém" if hi < 0 else "không phân biệt được với 0")
    rows.append(dict(phep=ten, mo_ta=mo_ta, R2_mo_hinh=R[a]["R2"], R2_moc=R[c]["R2"], MdAPE_mo_hinh=R[a]["MdAPE_pct"], MdAPE_moc=R[c]["MdAPE_pct"],
                     dR2=d, lo=lo, hi=hi, ti_le_tran_pct=d / TRAN * 100, doc_theo_luat=doc))
    say(f"{ten}: {mo_ta}: ΔR² {d:+.4f} [{lo:+.4f}; {hi:+.4f}] ({d / TRAN * 100:+.1f}% của 0,036) → {doc}")

# phép so có điều kiện với v6 (điểm 163)
d1 = rows[1]
if d1["lo"] > 0:
    say("Điểm 163: KTC của D1 nằm trên 0 → chạy (v6 + 32 PCA DINOv3) − v6.")
    p6n = D.run_gbm(V6 + DV3, COL, V6_PARAMS)
    r6n = D.save_run("w3_t2_v6_dv3", COL, p6n, "T2 (decision_log điểm 163): v6 + 32 PCA DINOv3, tham số v6_thu_24")
    P6 = saved("v6")
    from eval_lib import bootstrap_p1
    bs = bootstrap_p1(y, {"v6": P6, "x": p6n[m]}, b, "don_vi", base="v6").set_index("mô_hình").loc["x"]
    d = r6n["R2"] - metrics(y, P6)["R2"]
    ok = bs.dR2_lo > 0 and d >= 0.005
    rows.append(dict(phep="v6 + DINOv3 − v6", mo_ta="(v6 + 32 PCA DINOv3) − v6", R2_mo_hinh=r6n["R2"], dR2=d, lo=bs.dR2_lo, hi=bs.dR2_hi,
                     doc_theo_luat="qua luật 7.2 (a) và (c)" if ok else "không qua luật 7.2 (a) và (c)"))
    say(f"(v6 + DINOv3) − v6: ΔR² {d:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}] → {rows[-1]['doc_theo_luat']}")
else:
    say("Điểm 163: KTC của D1 không nằm trên 0 → không chạy phép so với v6.")
T = pd.DataFrame(rows)
T["pca_dinov3_32_pct"] = pv["DINOv3"][0] * 100; T["pca_resnet_32_pct"] = pv["ResNet50 SSL4EO"][0] * 100
T.to_csv(OUT / "t2_dinov3.csv", index=False, encoding="utf-8-sig")
say(f"Số phép thử T2 đã chạy: {len(rows) - 1}. Điểm dừng 3.")

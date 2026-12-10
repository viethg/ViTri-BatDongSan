# T10 (sổ việc tuần 3): chỉ số trên giá/m² không log. Khai báo: decision_log.md điểm 182–186 (commit 575934d).
# Chỉ số phụ để báo cáo; không học lại mô hình; tính từ OOF đã lưu; giá/m² dự đoán = exp(OOF), không hiệu chỉnh độ lệch.
# Chỉ PHẦN CV, lần chia s42. Thiếu file OOF nào thì dừng báo, không chạy lại mô hình.
# Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t10_thang_goc.py
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, read_oof, cluster_p1, git_commit, SEED, ROOT

COL = "fold_don_vi_s42"
OUT = ROOT / "results/w3"
LOG = open(OUT / "log_t10_thang_goc.txt", "a", encoding="utf-8")


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T10 | commit {git_commit()} =====")
# mô hình: v0–v6 và mọi mô hình của các phép so tuần 3 (điểm 185)
MO_HINH = {"v0": "v0", "v1": "v1", "v2": "v2", "v3": "v3", "v4": "v4", "v5": "v5", "v6": "v6",
           "T1: v4 + PCA ResNet50": "w3_t1_v4_pca", "T1: v4 + chỉ số phổ": "w3_t1_v4_pho", "T1: v4 + địa hình": "w3_t1_v4_dh",
           "T1: v3 + ảnh đủ": "w3_t1_v3_anh", "T1: v2 + ảnh đủ": "w3_t1_v2_anh", "T2: v4 + DINOv3 Sentinel-2": "w3_t2_v4_dv3",
           "T3: XGBoost": "w3_t3", "T6: v6 + 39 cột OSM": "w3_t6_v6_39", "T9: v4 + DINOv3 ảnh 0,6 m": "w3_t9_v4_a06"}
for tag in ["w3_t2_v6_dv3", "w3_t6_v6_250", "w3_t6_v6_1000_2000", "w3_t9_v6_a06"]:      # chỉ có nếu phép có điều kiện đã chạy
    if (ROOT / f"results/w2/oof_p1/{tag}__{COL}.parquet").exists():
        MO_HINH[{"w3_t2_v6_dv3": "T2: v6 + DINOv3", "w3_t6_v6_250": "T6: v6 + cột 250 m", "w3_t6_v6_1000_2000": "T6: v6 + cột 1–2 km",
                 "w3_t9_v6_a06": "T9: v6 + ảnh 0,6 m"}[tag]] = tag
thieu = [t for t in MO_HINH.values() if not (ROOT / f"results/w2/oof_p1/{t}__{COL}.parquet").exists()]
if thieu:
    say(f"DỪNG: thiếu file OOF {thieu}. Không chạy lại mô hình để bù."); sys.exit(1)
# phép so theo cặp: các bước v0 → v6 và các phép so tuần 3
CAP = [("v1 − v0", "v1", "v0"), ("v2 − v1", "v2", "v1"), ("v3 − v2", "v3", "v2"), ("v4 − v3", "v4", "v3"), ("v5 − v4", "v5", "v4"), ("v6 − v4", "v6", "v4"),
       ("T1 M1", "T1: v4 + PCA ResNet50", "v4"), ("T1 M2", "T1: v4 + chỉ số phổ", "v4"), ("T1 M3", "T1: v4 + địa hình", "v4"),
       ("T1 M4", "T1: v3 + ảnh đủ", "v3"), ("T1 M5", "T1: v2 + ảnh đủ", "v3"), ("T1 M6", "T1: v2 + ảnh đủ", "v2"),
       ("T2 D1", "T2: v4 + DINOv3 Sentinel-2", "v4"), ("T2 D2", "T2: v4 + DINOv3 Sentinel-2", "T1: v4 + PCA ResNet50"),
       ("T3", "T3: XGBoost", "v6"), ("T6", "T6: v6 + 39 cột OSM", "v6"),
       ("T9 E1", "T9: v4 + DINOv3 ảnh 0,6 m", "v4"), ("T9 E2", "T9: v4 + DINOv3 ảnh 0,6 m", "T2: v4 + DINOv3 Sentinel-2")]
CAP += [(f"{k} − v6", k, "v6") for k in MO_HINH if k.endswith(("v6 + DINOv3", "cột 250 m", "cột 1–2 km", "v6 + ảnh 0,6 m"))]

b = load_p1()
cv = (b.tap == "cv").values
B = b[cv].reset_index(drop=True)
gia = np.exp(B.y.values)                                           # giá/m² thật, triệu đồng/m²
P = {}
for k, tag in MO_HINH.items():
    t = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet")
    p = np.full(len(b), np.nan); p[t.scope_row.values] = t.pred.values
    assert (~np.isnan(p) == cv).all(), tag
    P[k] = np.exp(p[cv])                                          # không hiệu chỉnh độ lệch (điểm 183)
NHOM = {"Chung": np.ones(len(B), bool), "Nhà (Nhà + Biệt thự/Nhà liền kề)": B.loai.isin(["Nhà", "Biệt thự/Nhà liền kề"]).values,
        "Đất": (B.loai == "Đất").values, "Shophouse": (B.loai == "Shophouse").values}
cl_all = pd.factorize(cluster_p1(B, "don_vi"))[0]
K = cl_all.max() + 1
Wm = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)       # một bộ lấy mẫu lại cho mọi phép


def wmedian(v, w):
    """Trung vị có trọng số cho từng hàng của w (B × n)."""
    o = np.argsort(v); v = v[o]; w = w[:, o]
    c = np.cumsum(w, axis=1); half = c[:, -1:] / 2
    return v[np.argmax(c >= half, axis=1)]


def chi_so(gt, du, cl, W):
    """Giá trị điểm và mẫu bootstrap của MAE, MdAE, RMSE, R² thang gốc, MdAPE."""
    e = du - gt; ae = np.abs(e); ape = np.abs(du / gt - 1) * 100
    Kc = cl.max() + 1
    nw = W @ np.bincount(cl, minlength=Kc)
    mae_b = (W @ np.bincount(cl, ae, Kc)) / nw
    rmse_b = np.sqrt((W @ np.bincount(cl, e ** 2, Kc)) / nw)
    sst_b = W @ np.bincount(cl, gt ** 2, Kc) - (W @ np.bincount(cl, gt, Kc)) ** 2 / nw
    r2_b = 1 - (W @ np.bincount(cl, e ** 2, Kc)) / sst_b
    rw = W[:, cl]
    mdae_b = np.concatenate([wmedian(ae, rw[s:s + 100]) for s in range(0, len(W), 100)])
    mdape_b = np.concatenate([wmedian(ape, rw[s:s + 100]) for s in range(0, len(W), 100)])
    diem = dict(MAE=ae.mean(), MdAE=np.median(ae), RMSE=np.sqrt((e ** 2).mean()), R2_goc=1 - (e ** 2).sum() / ((gt - gt.mean()) ** 2).sum(),
                MdAPE=np.median(ape))
    return diem, dict(MAE=mae_b, MdAE=mdae_b, RMSE=rmse_b, R2_goc=r2_b, MdAPE=mdape_b)


rows, mau = [], {}
t0 = time.time()
for g, mk in NHOM.items():
    cl = pd.factorize(cl_all[mk])[0]
    # cùng bộ lấy mẫu lại: trọng số của nhóm đơn vị lấy từ Wm theo chỉ số nhóm toàn phần CV
    idx = pd.factorize(cl_all[mk])[1]
    W = Wm[:, idx]
    for k, du in P.items():
        diem, bs = chi_so(gia[mk], du[mk], cl, W)
        mau[(g, k)] = bs
        for c in diem:
            rows.append(dict(nhom=g, n=int(mk.sum()), mo_hinh=k, bac=MO_HINH[k], chi_so=c, gia_tri=diem[c],
                             lo=np.percentile(bs[c], 2.5), hi=np.percentile(bs[c], 97.5)))
say(f"Tính chỉ số cho {len(P)} mô hình × {len(NHOM)} nhóm ({time.time() - t0:.0f} giây)")
Tm = pd.DataFrame(rows)
# ΔMAE theo cặp (nhóm chung, cùng bộ lấy mẫu lại)
dr = []
for ten, a, c in CAP:
    da, dc = Tm[(Tm.nhom == "Chung") & (Tm.mo_hinh == a) & (Tm.chi_so == "MAE")].gia_tri.iloc[0], Tm[(Tm.nhom == "Chung") & (Tm.mo_hinh == c) & (Tm.chi_so == "MAE")].gia_tri.iloc[0]
    d = mau[("Chung", a)]["MAE"] - mau[("Chung", c)]["MAE"]
    dr.append(dict(nhom="Chung", n=int(cv.sum()), mo_hinh=f"Δ {ten}: {a} − {c}", bac="", chi_so="ΔMAE", gia_tri=da - dc,
                   lo=np.percentile(d, 2.5), hi=np.percentile(d, 97.5)))
T = pd.concat([Tm, pd.DataFrame(dr)], ignore_index=True)
T.to_csv(OUT / "t10_thang_goc.csv", index=False, encoding="utf-8-sig")
f = lambda v: f"{v:.2f}"
for k in P:
    r = Tm[(Tm.nhom == "Chung") & (Tm.mo_hinh == k)].set_index("chi_so")
    say(f"{k}: MAE {f(r.gia_tri.MAE)} [{f(r.lo.MAE)}; {f(r.hi.MAE)}] | MdAE {f(r.gia_tri.MdAE)} | RMSE {f(r.gia_tri.RMSE)} | "
        f"R² gốc {r.gia_tri.R2_goc:.4f} [{r.lo.R2_goc:.4f}; {r.hi.R2_goc:.4f}] | MdAPE {f(r.gia_tri.MdAPE)}%")
for r in dr:
    say(f"{r['mo_hinh']}: ΔMAE {r['gia_tri']:+.3f} [{r['lo']:+.3f}; {r['hi']:+.3f}] triệu đồng/m²")
say("Đơn vị: triệu đồng/m². Xong T10.")

# geo_t T2b (kiểm thêm SAU khi thấy bảng T2, chỉ mô tả, không đổi luật/kết luận):
#  1) phép giả cho nhóm D: xáo nguyên khối cột D giữa các tin phần phát triển (seed 42), CV fold seed 42 → Δ MdAPE phải quanh 0;
#  2) vẽ lại figures/fig_geo_t_nhom.png (bản đầu bị cắt chữ).
# Chạy: python src/geo/t2b_kiem_them.py → results/geo/t2b_kiem_them.csv
import sys, os, time
sys.path.insert(0, "src/geo")
import r_lib
import numpy as np, pandas as pd, psutil
import t_lib as T
import q_mo_hinh as M
from khoa_nang import buoc_nang

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
log = T.Log(T.RES + "t_log.txt")
log(f"\n===== T2b kiểm thêm {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
OOF = T.GOC_T + "t2_oof/"
b = r_lib.nap_dev(); X, y, COLS = T.khung_epp(b); Y, D = T.nap_t(b, X); n = len(b)
FOLDS, TE = M.chia(b, y, 42)
p0 = np.full(n, np.nan)
for k in range(5):
    p0[FOLDS[k][1]] = np.load(f"{OOF}nen_s42_f{k}.npy")
f = f"{OOF}Dxao_s42.npy"
if os.path.exists(f):
    p = np.load(f)
else:
    perm = np.random.default_rng(42).permutation(n)
    for c in Y["D"]:
        X[c] = X[c].values[perm]
    p = np.full(n, np.nan)
    with buoc_nang("geo_t:T2b_Dxao", ram_gb=1.5):
        for k in range(5):
            (tr, te), (etr, ete) = FOLDS[k], TE[k]
            p[te] = M.fit_pred(X.iloc[tr][COLS + Y["D"]].assign(te_phuong=etr), y[tr], X.iloc[te][COLS + Y["D"]].assign(te_phuong=ete))
    np.save(f, p)
h = M.hieu(y, p, p0, M.Boot(b.unit.values, y), "E++ + D xáo − E++ (seed 42)"); h.pop("_dd")
pd.DataFrame([h]).to_csv(T.RES + "t2b_kiem_them.csv", index=False, encoding="utf-8-sig")
log(f"Phép giả D xáo: Δ MdAPE {h['dMdAPE']:+.3f} [{h['dMdAPE_lo']:+.3f}; {h['dMdAPE_hi']:+.3f}], ΔR² {h['dR2']:+.4f} [{h['dR2_lo']:+.4f}; {h['dR2_hi']:+.4f}]")

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
A = pd.read_csv(T.RES + "t_bang.csv")
TEN = {"A": "A. Khối nhà tại căn", "B": "B. Quan hệ với đường", "C": "C. Chung tường", "D": "D. Hạt đô thị quanh căn", "E": "E. Khối lớn lân cận",
       "F": "F. Khoảng trống", "G": "G. Khối / diện tích đất", "GOI": "Cả gói A–G"}
ds = list(TEN)[::-1]
a = A[A.seed == 42].set_index("y").loc[ds]
dat = {k: str(v).startswith("đạt") for k, v in a.ket_luan.items()}
fig, ax = plt.subplots(figsize=(10, 5.2))
yy = np.arange(len(a))
ax.errorbar(a.dMdAPE, yy, xerr=[a.dMdAPE - a.dMdAPE_lo_holm, a.dMdAPE_hi_holm - a.dMdAPE], fmt="none", ecolor="#555555", capsize=3, lw=1.2)
ax.scatter(a.dMdAPE, yy, c=["#2a7f62" if dat[i] else "#9a9a9a" for i in a.index], zorder=3, s=55)
ax.axvline(0, color="k", lw=.8)
ax.set_yticks(yy); ax.set_yticklabels([f"{TEN[i]}   ({int(a.n_vung_cai_thien[i])}/{int(a.n_vung[i])} vùng tốt hơn)" for i in a.index])
ax.set_xlabel("Thay đổi sai số trung vị so với mô hình vị trí hiện có (điểm %; âm = tốt hơn)")
ax.set_title("Đặc trưng hình thái công trình (Open Buildings): nhóm nào giúp định giá?", loc="left", fontsize=12)
fig.text(0.01, 0.01, "Chấm xanh: đạt luật giữ; vạch: KTC 95% sau hiệu chỉnh Holm. CV 5 fold theo đơn vị, 38.480 tin phần phát triển.",
         ha="left", va="bottom", fontsize=8.5, color="#444444")
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig("figures/fig_geo_t_nhom.png", dpi=200); plt.close(fig)
log("Đã vẽ lại figures/fig_geo_t_nhom.png")

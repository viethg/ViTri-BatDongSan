# geo_ov3: tổng hợp từ OOF đã lưu (ov3_mo_hinh.py). Bootstrap 1.000 lần theo đơn vị (q_mo_hinh.Boot, seed 42), cùng trọng số cho mọi mô hình.
# Số chính (điểm 504): Δ(gộp) − Δ(OSM) = MdAPE(gộp) − MdAPE(OSM), Δ tính so với E+ bỏ 22 cột tiện ích. Tách gộp / TP. HCM cũ / ngoài.
# Ra: results/geo/ov3_bang.csv, figures/fig_geo_ov3_hieu.png
import sys, os
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import r_lib
import numpy as np, pandas as pd
import q_mo_hinh as M

RES = "results/geo/"; OO = RES + "ov3_oof/"
log = r_lib.Log(RES + "ov3_chay_log.txt")
log("\n===== ov3 tổng hợp =====")
b = r_lib.nap_dev()
_, y = M.khung(b)
TEN = {"goc": "OSM", "gop05": "OSM ∪ Overture (≥ 0,5)", "gop08": "OSM ∪ Overture (≥ 0,8)", "bo_poi": "bỏ cột tiện ích"}
CAP = [("gop05", "goc"), ("gop08", "goc"), ("goc", "bo_poi"), ("gop05", "bo_poi"), ("gop08", "bo_poi")]
rows = []
for sfx, sd in [("", 42), ("_f43", 43)]:
    P = {k: np.load(f"{OO}{k}_Ep{sfx}.npy") for k in TEN if os.path.exists(f"{OO}{k}_Ep{sfx}.npy")}
    if len(P) < 4:
        log(f"fold {sd}: thiếu OOF, bỏ qua"); continue
    for pv, m in [("Gộp", np.ones(len(b), bool)), ("TP. HCM cũ", b.hcm_cu.values), ("Ngoài TP. HCM cũ", ~b.hcm_cu.values)]:
        bt = M.Boot(b.unit.values[m], y[m])
        for a, c in CAP:
            h = M.hieu(y[m], P[a][m], P[c][m], bt, f"{a} − {c}"); h.pop("_dd")
            rows.append(dict(seed_fold=sd, pham_vi=pv, n=int(m.sum()), moi=a, nen=c, ten_moi=TEN[a], ten_nen=TEN[c],
                             MdAPE_moi=M.chi_so(y[m], P[a][m])["MdAPE"], MdAPE_nen=M.chi_so(y[m], P[c][m])["MdAPE"], **h))
            r = rows[-1]
            if c == "goc" or (a == "goc"):
                log(f"[fold {sd}] {pv:17s} {TEN[a]} − {TEN[c]}: ΔMdAPE {r['dMdAPE']:+.3f} [{r['dMdAPE_lo']:+.3f}; {r['dMdAPE_hi']:+.3f}] | "
                    f"ΔPPE10 {r['dPPE10']:+.2f} [{r['dPPE10_lo']:+.2f}; {r['dPPE10_hi']:+.2f}]")
T = pd.DataFrame(rows)
r_lib.ghi_csv(T, RES + "ov3_bang.csv") if hasattr(r_lib, "ghi_csv") else T.to_csv(RES + "ov3_bang.csv", index=False, encoding="utf-8-sig")
log(f"đã ghi {RES}ov3_bang.csv ({len(T)} dòng)")

# ---------------- hình ----------------
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
PV = ["Gộp", "TP. HCM cũ", "Ngoài TP. HCM cũ"]
MAU = {"goc": "#2a78d6", "gop05": "#eb6834", "gop08": "#1baf7a"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.3))
S = T[T.seed_fold == 42]
for j, k in enumerate(["goc", "gop05", "gop08"]):
    for i, pv in enumerate(PV):
        r = S[(S.pham_vi == pv) & (S.moi == k) & (S.nen == "bo_poi")].iloc[0]
        x = i + (j - 1) * 0.25
        a1.errorbar([x], [-r.dMdAPE], yerr=[[r.dMdAPE_hi - r.dMdAPE], [r.dMdAPE - r.dMdAPE_lo]], fmt="o", color=MAU[k], ms=7, elinewidth=2,
                    capsize=3, label=TEN[k] if i == 0 else None)
a1.axhline(0, color="#666", linewidth=1)
a1.set_ylabel("Mức giảm MdAPE so với bỏ cột tiện ích (điểm %)\n(dương = tiện ích giúp)")
a1.set_title("Cột tiện ích tại tọa độ từng bất động sản", loc="left", fontsize=10)
for j, k in enumerate(["gop05", "gop08"]):
    for i, pv in enumerate(PV):
        r = S[(S.pham_vi == pv) & (S.moi == k) & (S.nen == "goc")].iloc[0]
        x = i + (j - 0.5) * 0.25
        a2.errorbar([x], [r.dMdAPE], yerr=[[r.dMdAPE - r.dMdAPE_lo], [r.dMdAPE_hi - r.dMdAPE]], fmt="o", color=MAU[k], ms=7, elinewidth=2,
                    capsize=3, label=TEN[k] if i == 0 else None)
a2.axhline(0, color="#666", linewidth=1)
a2.set_ylabel("Thay đổi MdAPE so với dùng OSM (điểm %)\n(âm = sai số giảm thêm)")
a2.set_title("So với OSM (so cặp, KTC 95%)", loc="left", fontsize=10)
for a in (a1, a2):
    a.set_xticks(range(len(PV))); a.set_xticklabels([f"{pv}\n({int(S[S.pham_vi == pv].n.iloc[0]):,} tin)".replace(",", ".") for pv in PV])
    a.grid(axis="y", color="#ddd", linewidth=0.6); a.set_axisbelow(True); a.legend(frameon=False, fontsize=8)
    a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", "−").replace(".", ",")))
fig.text(0.01, 0.01, "Bộ thứ hai (có tọa độ từng tin), phần phát triển, mô hình đặc điểm BĐS + mức giá khu vực + tọa độ + OSM (E+), chia fold "
         "theo đơn vị seed 42. KTC 95%: bootstrap 1.000 lần theo đơn vị. Phân tích sau.", fontsize=7, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig("figures/fig_geo_ov3_hieu.png", dpi=220)
log("đã ghi figures/fig_geo_ov3_hieu.png")

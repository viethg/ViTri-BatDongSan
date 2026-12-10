# geo_n N3: ba hình nháp cho slide, đọc results/geo/n_bang_slide.csv (chạy sau n2_bang.py, n4_luat.py, n6_bang_ngau_nhien.py).
# Nhãn tiếng Việt, không tên biến, dpi 220, chữ to để chiếu.
import sys
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from pathlib import Path

T = pd.read_csv("results/geo/n_bang_slide.csv")
FIG = Path("figures"); DPI = 220
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "axes.titlesize": 17, "axes.labelsize": 15,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#52514e", "axes.labelcolor": "#0b0b0b",
                     "xtick.color": "#52514e", "ytick.color": "#52514e", "figure.facecolor": "#ffffff", "axes.facecolor": "#ffffff"})
XANH, CAM, AQUA, VANG = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
CHU, CHU2 = "#0b0b0b", "#52514e"


def so(v, k=1, dau=False):
    t = f"{abs(v):,.{k}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return ("−" if v < 0 else ("+" if dau and v > 0 else "")) + t


def ty(trieu):
    return so(trieu / 1000, 2) + " tỷ"


# ---------------- 1. năm tình huống, Đà Nẵng ----------------
def lay(kb, bac):
    if kb == "S0":
        return T[(T.phan == "f") & (T.bo == "dn") & (T.chi_tieu == bac)].iloc[0]
    return T[(T.phan == "a") & (T.tinh_huong == kb) & (T.chi_tieu == bac)].iloc[0]

KB = [("S0", "Đường đã có\ngiao dịch"), ("S1", "Đường chưa có tin\n(phường đã có)"), ("S3_10", "Còn 10%\nlịch sử giá"),
      ("S3_02", "Còn 2%\nlịch sử giá"), ("S2", "Khu mới\n(phường chưa có tin)")]
fig, ax = plt.subplots(figsize=(14, 7.4))
w = 0.36; ymax = 0
for j, (bac, ten, mau) in enumerate([("L1", "Không có thông tin vị trí từ bản đồ", XANH), ("L3", "Có tọa độ + OSM", CAM)]):
    for i, (kb, _) in enumerate(KB):
        r = lay(kb, bac); x = i + (j - 0.5) * (w + 0.03); ymax = max(ymax, r.MdAPE_hi)
        ax.bar(x, r.MdAPE, w, color=mau, label=ten if i == 0 else None, zorder=2)
        ax.errorbar(x, r.MdAPE, yerr=[[r.MdAPE - r.MdAPE_lo], [r.MdAPE_hi - r.MdAPE]], color=CHU2, lw=1.4, capsize=4, zorder=3)
        ax.text(x, r.MdAPE_hi + 0.6, f"{so(r.MdAPE)}%\n{ty(r.tien)}", ha="center", va="bottom", fontsize=12.5, color=CHU)
nhan = []
for kb, ten in KB:
    p1, p3 = lay(kb, "L1").PPE10, lay(kb, "L3").PPE10
    nhan.append(f"{ten}\n\nPPE10: {so(p1, 0)}% → {so(p3, 0)}%")
ax.set_xticks(range(len(KB))); ax.set_xticklabels(nhan, fontsize=13.5)
ax.set_ylabel("Sai số % trung vị (MdAPE, %)")
ax.set_ylim(0, ymax * 1.30)
ax.yaxis.grid(True, color="#e6e5e1", lw=0.8, zorder=0); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper left", fontsize=13.5)
ax.set_title("Đà Nẵng: sai số định giá theo lượng lịch sử giá có sẵn", loc="left")
fig.tight_layout(); fig.savefig(FIG / "fig_geo_n_bon_tinh_huong.png", dpi=DPI); plt.close(fig)

# ---------------- 2. bốn bộ, Δ MdAPE (K5 − K1) theo mức dữ liệu ----------------
b = T[(T.phan == "b") & (T.chi_tieu == "K5 − K1")]
BO = [("dn", "Đà Nẵng", XANH, "o"), ("kg", "TP. HCM (Kaggle, tọa độ từng tin)", CAM, "s"), ("hcm", "TP. HCM (HF)", AQUA, "^"), ("hn", "Hà Nội (HF)", VANG, "D")]
MUC = [100.0, 25.0, 10.0, 2.0]
fig, ax = plt.subplots(figsize=(11.5, 6.6))
ax.axhline(0, color=CHU2, lw=1)
for k, (ma, ten, mau, dau) in enumerate(BO):
    g = b[b.bo == ma].set_index("muc_pct").loc[MUC]
    x = np.arange(len(MUC)) + (k - 1.5) * 0.06
    ax.plot(x, g.dMdAPE, color=mau, lw=2.2, marker=dau, ms=9, label=ten, zorder=3, markeredgecolor="#ffffff", markeredgewidth=1.5)
    ax.errorbar(x, g.dMdAPE, yerr=[g.dMdAPE - g.dMdAPE_lo, g.dMdAPE_hi - g.dMdAPE], fmt="none", ecolor=mau, lw=1.2, capsize=3, alpha=0.8, zorder=2)
ax.set_xticks(range(len(MUC))); ax.set_xticklabels(["100%", "25%", "10%", "2%"])
ax.set_xlabel("Phần lịch sử giá còn giữ trong tập huấn luyện")
ax.set_ylabel("Thay đổi MdAPE khi thêm\ntọa độ + OSM (điểm %)")
ax.yaxis.grid(True, color="#e6e5e1", lw=0.8, zorder=0); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower left", fontsize=13)
ax.set_title("Thay đổi sai số khi thêm tọa độ + OSM, theo lượng lịch sử giá", loc="left")
fig.tight_layout(); fig.savefig(FIG / "fig_geo_n_bon_bo.png", dpi=DPI); plt.close(fig)

# ---------------- 3. nguồn × tình huống (Đà Nẵng), tô theo luật của thí nghiệm gốc ----------------
c = T[(T.phan == "c") & (T.bo == "dn")]
NGUON = ["tọa độ", "OSM", "ảnh vệ tinh 10 m", "ảnh vệ tinh 0,6 m", "SatCLIP", "GeoCLIP", "bảng giá đất nhà nước", "giá đơn vị lân cận"]
TEN_NG = {"tọa độ": "Tọa độ", "OSM": "Bản đồ OSM", "ảnh vệ tinh 10 m": "Ảnh vệ tinh 10 m", "ảnh vệ tinh 0,6 m": "Ảnh vệ tinh 0,6 m",
          "SatCLIP": "SatCLIP", "GeoCLIP": "GeoCLIP", "bảng giá đất nhà nước": "Bảng giá đất nhà nước", "giá đơn vị lân cận": "Giá đơn vị lân cận"}
COT = [("S1", "i", "Đường chưa có tin\nđứng riêng"), ("S1", "ii", "Đường chưa có tin\nthêm vào khi đã có\ntọa độ/OSM"),
       ("S2", "i", "Khu mới\nđứng riêng"), ("S2", "ii", "Khu mới\nthêm vào khi đã có\ntọa độ/OSM")]
MAU_O = {"giúp": "#7fcf98", "không qua luật gốc": "#e3e2de", "làm kém": "#f2a08f"}
fig, ax = plt.subplots(figsize=(13.5, 9.2))
ax.set_xlim(0, len(COT)); ax.set_ylim(len(NGUON), 0)
for i, ng in enumerate(NGUON):
    for j, (kb, ca, _) in enumerate(COT):
        q = c[(c.nguon_vi_tri == ng) & (c.tinh_huong == kb) & (c.cach == ca) & (c.trang_thai == "đo")]
        dau = ""
        if not len(q) and ca == "i":
            q = c[(c.nguon_vi_tri == ng) & (c.tinh_huong == kb) & (c.cach == "i_L1") & (c.trang_thai == "đo")]; dau = "*"
        if len(q):
            r = q.iloc[0]
            ax.add_patch(plt.Rectangle((j + 0.04, i + 0.06), 0.92, 0.88, color=MAU_O[r.doc_luat_goc], lw=0))
            ax.text(j + 0.5, i + 0.42, f"{so(r.dMdAPE, 2, True)} điểm %{dau}", ha="center", va="center", fontsize=14, color=CHU, fontweight="bold")
            ax.text(j + 0.5, i + 0.74, f"{so(r.dtien, 0, True)} triệu đ/căn", ha="center", va="center", fontsize=11.5, color="#33322f")
        else:
            ax.add_patch(plt.Rectangle((j + 0.04, i + 0.06), 0.92, 0.88, facecolor="#ffffff", edgecolor="#b8b7b2", lw=1.2, ls="--"))
            ax.text(j + 0.5, i + 0.5, "chưa đo", ha="center", va="center", fontsize=12.5, color="#77766f")
ax.set_xticks(np.arange(len(COT)) + 0.5); ax.set_xticklabels([k[2] for k in COT], fontsize=13)
ax.xaxis.tick_top(); ax.tick_params(length=0)
ax.set_yticks(np.arange(len(NGUON)) + 0.5); ax.set_yticklabels([TEN_NG[n] for n in NGUON], fontsize=14)
for s in ax.spines.values():
    s.set_visible(False)
ax.legend(handles=[Patch(color=MAU_O["giúp"], label="Giảm sai số, qua luật của thí nghiệm gốc"),
                   Patch(color=MAU_O["không qua luật gốc"], label="Không qua luật của thí nghiệm gốc"),
                   Patch(facecolor="#ffffff", edgecolor="#b8b7b2", ls="--", label="Chưa đo")],
          loc="upper center", bbox_to_anchor=(0.5, -0.005), ncol=3, frameon=False, fontsize=12.5)
fig.text(0.02, 0.012, "Luật: KTC 95% của thay đổi MdAPE không chứa 0, qua Holm nếu thí nghiệm gốc có Holm, lặp lại ở lần chia seed 43, 44 nếu có.\n"
         "* so với mô hình có mức giá khu vực (không có bản so với chỉ đặc điểm BĐS). Đứng riêng: so với chỉ đặc điểm BĐS.",
         fontsize=11, color=CHU2, ha="left", va="bottom")
fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(FIG / "fig_geo_n_nguon.png", dpi=DPI); plt.close(fig)
print("Đã vẽ 3 hình.")

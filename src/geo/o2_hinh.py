# geo_o: hai hình từ results/geo/o_bang.csv (chạy sau o1_do.py). Nhãn tiếng Việt, không tên biến, dpi 220, chữ to để chiếu.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from pathlib import Path

T = pd.read_csv("results/geo/o_bang.csv")
FIG = Path("figures"); DPI = 220
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "axes.titlesize": 17, "axes.labelsize": 15,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#52514e", "axes.labelcolor": "#0b0b0b",
                     "xtick.color": "#52514e", "ytick.color": "#52514e", "figure.facecolor": "#ffffff", "axes.facecolor": "#ffffff"})
XANH, CAM = "#2a78d6", "#eb6834"
CHU, CHU2 = "#0b0b0b", "#52514e"
TH = [("S0", "Đường đã có giao dịch"), ("S1", "Đường chưa có tin,\nphường đủ lịch sử giá"), ("S3_10", "Còn 10% lịch sử giá"),
      ("S3_02", "Còn 2% lịch sử giá"), ("S2", "Khu mới\n(phường chưa có tin)")]
TH2 = ["Đường đã có\ngiao dịch", "Đường chưa\ncó tin, phường\nđủ lịch sử giá", "Còn 10%\nlịch sử giá", "Còn 2%\nlịch sử giá", "Khu mới\n(phường\nchưa có tin)"]
MH = [("L1", "Mức giá khu vực", XANH), ("L3", "Mức giá khu vực + tọa độ + bản đồ OSM", CAM)]
GIA = 9.6      # tỷ đồng, căn ví dụ (≈ giá cả căn trung vị Đà Nẵng 9,64 tỷ)


def so(v, k=1):
    return f"{v:,.{k}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def lay(phan, bo, th, m):
    r = T[(T.phan == phan) & (T.bo == bo) & (T.tinh_huong == th) & (T.mo_hinh == m)]
    assert len(r) == 1, (phan, bo, th, m)
    return r.iloc[0]


# ---------------- 1. khoảng 80% cho căn dự đoán 9,6 tỷ, Đà Nẵng ----------------
fig, ax = plt.subplots(figsize=(13, 7.6))
ymax = 0
for i, (th, ten) in enumerate(TH):
    for j, (m, tm, mau) in enumerate(MH):
        r = lay("khoang_80", "dn", th, m)
        lo, hi = GIA * r.he_so_duoi, GIA * r.he_so_tren
        y = -(i * 1.0 + j * 0.36)
        ax.plot([lo, hi], [y, y], color=mau, lw=9, solid_capstyle="butt", label=tm if i == 0 else None, zorder=2)
        ax.text(hi + 0.25, y, f"từ {so(lo)} đến {so(hi)} tỷ (phủ {so(r.do_phu_pct, 0)}%)", va="center", fontsize=12.5, color=CHU)
        ymax = max(ymax, hi)
ax.axvline(GIA, color=CHU2, lw=1.2, ls="--", zorder=1)
ax.set_yticks([-(i + 0.18) for i in range(len(TH))]); ax.set_yticklabels([t for _, t in TH], fontsize=13.5)
ax.tick_params(axis="y", length=0)
ax.set_xlim(0, ymax + 8.5)
ax.set_xlabel(f"Giá cả căn (tỷ đồng); đường đứt: giá dự đoán {so(GIA)} tỷ")
ax.set_title(f"Khoảng 80% quanh giá dự đoán {so(GIA)} tỷ, nhà đất Đà Nẵng", loc="left")
ax.xaxis.grid(True, color="#e6e5e1", lw=0.8, zorder=0); ax.set_axisbelow(True)
ax.spines["left"].set_visible(False)
ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=13)
ax.set_title(ax.get_title(loc="left"), loc="left", pad=44)
fig.tight_layout(); fig.savefig(FIG / "fig_geo_o_khoang.png", dpi=DPI); plt.close(fig)

# ---------------- 2. Spearman xếp hạng đơn vị theo tình huống ----------------
fig, axs = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw={"width_ratios": [5, 3.2]})
ax = axs[0]
for j, (m, tm, mau) in enumerate(MH):
    for i, (th, _) in enumerate(TH):
        r = lay("xep_hang_don_vi", "dn", th, m); x = i + (j - 0.5) * 0.26
        ax.errorbar(x, r.spearman, yerr=[[r.spearman - r.spearman_lo], [r.spearman_hi - r.spearman]], fmt="o", color=mau, ms=10,
                    capsize=4, lw=1.6, label=tm if i == 0 else None, zorder=3, markeredgecolor="#ffffff", markeredgewidth=1.4)
        ax.text(x + (-0.09 if j == 0 else 0.09), r.spearman, so(r.spearman, 2), ha="right" if j == 0 else "left", va="center", fontsize=12, color=CHU)
ax.axhline(0.8, color=CHU2, lw=1.2, ls="--", zorder=1, label="Ngưỡng 0,8 (chốt trước)")
ax.set_xticks(range(len(TH))); ax.set_xticklabels(TH2, fontsize=12.5)
ax.set_ylabel("Tương quan thứ hạng Spearman\n(giá thật và giá dự đoán theo đơn vị)")
ax.set_title("Đà Nẵng", loc="left")
ax.set_ylim(0.3, 1.02); ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: so(v, 1))); ax.yaxis.grid(True, color="#e6e5e1", lw=0.8, zorder=0); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="lower left", fontsize=12.5)
ax = axs[1]
MH2 = [("K1", XANH), ("K5", CAM)]
X2 = [("hcm", "S0", "TP. HCM\nđã có\ngiao dịch"), ("hcm", "S2", "TP. HCM\nkhu mới"), ("hn", "S0", "Hà Nội\nđã có\ngiao dịch"), ("hn", "S2", "Hà Nội\nkhu mới")]
for j, (m, mau) in enumerate(MH2):
    for i, (bo, th, _) in enumerate(X2):
        r = lay("xep_hang_don_vi", bo, th, m); x = i + (j - 0.5) * 0.26
        ax.errorbar(x, r.spearman, yerr=[[r.spearman - r.spearman_lo], [r.spearman_hi - r.spearman]], fmt="o", color=mau, ms=10,
                    capsize=4, lw=1.6, zorder=3, markeredgecolor="#ffffff", markeredgewidth=1.4)
        ax.text(x + (-0.09 if j == 0 else 0.09), r.spearman, so(r.spearman, 2), ha="right" if j == 0 else "left", va="center", fontsize=12, color=CHU)
ax.axhline(0.8, color=CHU2, lw=1.2, ls="--", zorder=1)
ax.set_xticks(range(len(X2))); ax.set_xticklabels([t for *_, t in X2], fontsize=12)
ax.set_title("TP. HCM, Hà Nội", loc="left")
ax.set_ylim(0.3, 1.02); ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: so(v, 1))); ax.yaxis.grid(True, color="#e6e5e1", lw=0.8, zorder=0); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(FIG / "fig_geo_o_xep_hang.png", dpi=DPI); plt.close(fig)
print("Ghi figures/fig_geo_o_khoang.png, figures/fig_geo_o_xep_hang.png")

# Vẽ hình tổng hợp từ W2/eval/summary_table.csv, feature_groups.csv, osm_groups.csv.
# Chạy: python W2/fig_summary.py → figures/fig_model_compare.png, figures/fig_feature_groups.png
import numpy as np, pandas as pd
from matplotlib.ticker import FuncFormatter
SCHEMES = ["Ngẫu nhiên", "Đường chưa thấy", "Phường chưa thấy", "Tin tương lai"]
S = pd.read_csv("W2/eval/summary_table.csv")
N = int(S.n.max())
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
INK, MUTED, GRID, ACC, BASE = "#222222", "#666666", "#E6E6E6", "#1F6FB2", "#8A8A8A"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#BBBBBB"})
SHOW = ["Diện tích + loại hình", "Thêm mức giá khu vực", "Bảng + mức giá khu vực (mốc)", "Bảng + tọa độ", "Mốc + tọa độ", "Mốc + ảnh Sentinel-2", "Mốc + OSM", "Mốc + OSM + ảnh Sentinel-2"]
fig, axes = plt.subplots(1, 4, figsize=(15, 5.2), sharey=True)
for ax, s in zip(axes, SCHEMES):
    d = S[S["kịch_bản"] == s].set_index("mô_hình").loc[SHOW]
    pos = np.arange(len(SHOW))[::-1]
    for yy, (k, r) in zip(pos, d.iterrows()):
        col = ACC if "OSM" in k or "ảnh" in k else BASE
        ax.plot([r.R2_lo, r.R2_hi], [yy, yy], color=col, lw=2, solid_capstyle="round")
        ax.plot(r.R2, yy, "o", color=col, ms=7, mec="white", mew=1.5, zorder=3)
        ax.text(max(r.R2_hi, r.R2) + 0.025, yy, f"{r.R2:.3f}".replace(".", ","), va="center", fontsize=9, color=INK)
    ax.set_xlim(-0.05, 1.12)
    ax.set_xticks([0, .25, .5, .75, 1])
    ax.set_xticklabels(["0", "0,25", "0,5", "0,75", "1"], color=MUTED)
    ax.xaxis.grid(True, color=GRID, lw=.8)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0)
    ax.set_title(s, loc="left", fontsize=11, color=INK, fontweight="bold")
    ax.set_xlabel("R² (càng gần 1 càng tốt)", color=MUTED)
axes[0].set_yticks(np.arange(len(SHOW))[::-1])
axes[0].set_yticklabels(SHOW, color=INK)
fig.suptitle("Mô hình giải thích được bao nhiêu chênh lệch log(giá/m²) trên dữ liệu chưa thấy", x=0.01, ha="left", fontsize=13, color=INK, fontweight="bold")
fig.text(0.01, 0.01, f"n = {N:,} tin".replace(",", ".") + ". Vạch ngang: khoảng tin cậy 95% (bootstrap theo đơn vị; riêng phường chưa thấy theo phường). Xanh: có thêm dữ liệu bản đồ hoặc ảnh.", fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 0.94))
fig.savefig("figures/fig_model_compare.png", dpi=220)
plt.close(fig)

fg = pd.read_csv("W2/eval/feature_groups.csv")
fg = fg[(fg["kịch_bản"] == "Đường chưa thấy") & ~fg["nhóm_bỏ"].isin(["Số phòng ngủ", "Phòng vệ sinh"])].copy()
fg["v"], fg["l"], fg["h"] = -fg.dR2, -fg.hi, -fg.lo
fg = fg.sort_values("v")
og = pd.read_csv("W2/eval/osm_groups.csv")
og = og[og["kịch_bản"] == "Đường chưa thấy"].sort_values("dR2")
fig, ax = plt.subplots(1, 2, figsize=(14, 4.4))
for a, names, v, lo, hi, title in [(ax[0], fg["nhóm_bỏ"], fg.v, fg.l, fg.h, "Đặc trưng của tin: R² giảm khi bỏ nhóm"),
                                   (ax[1], og["nhóm"], og.dR2, og.lo, og.hi, "OSM: R² tăng khi thêm riêng một nhóm")]:
    pos = np.arange(len(v))
    for yy, (x, l, h) in zip(pos, zip(v, lo, hi)):
        a.plot([l, h], [yy, yy], color=ACC, lw=2, solid_capstyle="round")
        a.plot(x, yy, "o", color=ACC, ms=7, mec="white", mew=1.5, zorder=3)
        a.text(max(h, x) + 0.001, yy, f"{x:+.3f}".replace(".", ","), va="center", fontsize=9, color=INK)
    a.axvline(0, color="#999999", lw=1)
    a.set_yticks(pos)
    a.set_yticklabels(names)
    a.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold")
    a.set_xlabel("Hiệu R²", color=MUTED)
    a.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",")))
    a.xaxis.grid(True, color=GRID, lw=.8)
    a.set_axisbelow(True)
    a.tick_params(length=0, colors=MUTED)
    for sp in ("top", "right", "left"):
        a.spines[sp].set_visible(False)
    a.margins(x=0.14)
fig.text(0.01, 0.01, "Kịch bản đường chưa thấy, n = 50.537 tin. Vạch ngang: khoảng tin cậy 95% (bootstrap theo đơn vị).", fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig("figures/fig_feature_groups.png", dpi=220)
print("Đã lưu hình")

# geo_u U3: hình "vị trí cấp căn giúp nhiều nhất ở đâu". Chỉ đọc results/geo/u_bang.csv (do u1_do.py ghi); không tính lại gì.
# Mỗi cách chia một khối hàng; mỗi nhóm một dòng: Δ MdAPE (điểm %) ở CV (chấm đặc, KTC 95%) và ở tập kiểm tra (hình thoi rỗng, KTC 95%).
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

R = pd.read_csv("results/geo/u_bang.csv", encoding="utf-8-sig")
R = R[R.cach_chia != "0. Gộp"]
so = lambda v: f"{v:+.1f}".replace(".", ",").replace("-", "−")
XANH, CAM, MUC, NHAT = "#2b7bba", "#c2571a", "#1a1a1a", "#6b7280"      # đã qua validate_palette (2 màu, nền sáng)
TEN = {"1. Loại bất động sản": "Loại bất động sản", "2. Vùng": "Vùng", "3. Loại đơn vị": "Loại đơn vị vị trí",
       "4. Khoảng cách tới trung tâm vùng": "Khoảng cách tới trung tâm tỉnh, thành", "5. Số điểm tiện ích trong 500 m quanh căn": "Số điểm tiện ích trong 500 m quanh căn",
       "6. Phân khúc giá (giá dự đoán khi chỉ biết đơn vị)": "Phân khúc giá/m² (theo giá mô hình đoán khi chỉ biết đơn vị)", "7. Diện tích": "Diện tích",
       "8. Số tin của đơn vị": "Số tin rao của đơn vị"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 14})
fig, ax = plt.subplots(figsize=(13.5, 15.5))
y = 0; yt, yl = [], []
gop = pd.read_csv("results/geo/u_bang.csv", encoding="utf-8-sig").query("cach_chia == '0. Gộp' and tap == 'CV'").dMdAPE.iloc[0]
for ten in TEN:
    c = R[(R.cach_chia == ten) & (R.tap == "CV")].sort_values("thu_tu"); k = R[(R.cach_chia == ten) & (R.tap == "kiểm tra")].set_index("thu_tu")
    ax.text(-0.36, y, TEN[ten], transform=ax.get_yaxis_transform(), fontsize=15, fontweight="bold", color=MUC, va="center", ha="left")
    ax.axhspan(y - .5, y + .5, color="#f1f3f5", zorder=0)
    y += 1
    for _, r in c.iterrows():
        ax.plot([r.dMdAPE_lo, r.dMdAPE_hi], [y - .15, y - .15], color=XANH, lw=2.2, solid_capstyle="round", zorder=2)
        ax.plot(r.dMdAPE, y - .15, "o", color=XANH, ms=10, mec="white", mew=1.5, zorder=3)
        ax.text(1.35, y - .15, so(r.dMdAPE), fontsize=14, fontweight="bold", color=MUC, va="center", ha="right")
        t = k.loc[r.thu_tu]
        if t.n > 0:
            ax.plot([t.dMdAPE_lo, t.dMdAPE_hi], [y + .2, y + .2], color=CAM, lw=1.4, solid_capstyle="round", zorder=2)
            ax.plot(t.dMdAPE, y + .2, "D", mfc="white", mec=CAM, mew=1.8, ms=7.5, zorder=3)
            ax.text(2.75, y + .2, so(t.dMdAPE), fontsize=12.5, color=NHAT, va="center", ha="right")
        else:
            ax.text(2.75, y + .2, "không có", fontsize=11.5, color=NHAT, va="center", ha="right", style="italic")
        yt.append(y); yl.append(r.nhom + "  ·  " + f"{int(r.n):,}".replace(",", ".") + " tin")
        y += 1
    y += .25
ax.axvline(0, color="#374151", lw=1.2, zorder=1)
ax.axvline(gop, color=XANH, lw=1.2, ls=(0, (4, 4)), alpha=.7, zorder=1)
ax.text(gop, -1.0, f"cả tập: {so(gop)}", color=NHAT, fontsize=12.5, ha="center", va="bottom")
ax.text(1.35, -1.0, "phát triển", fontsize=12.5, fontweight="bold", color=MUC, ha="right", va="bottom")
ax.text(2.75, -1.0, "kiểm tra", fontsize=12.5, color=NHAT, ha="right", va="bottom")
ax.set_yticks(yt, yl, fontsize=13.5); ax.tick_params(axis="y", length=0)
ax.set_ylim(y - .4, -1.1); ax.set_xlim(-12, 2.9)
ax.set_xticks(np.arange(-12, 1, 2), [str(v).replace("-", "−") for v in np.arange(-12, 1, 2)])
ax.set_xlabel("Thay đổi sai số trung vị (MdAPE), điểm %; càng sang trái càng giảm sai số", fontsize=14, color=MUC, x=.4)
ax.grid(axis="x", color="#e5e7eb", lw=.8); ax.set_axisbelow(True)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.legend(handles=[Line2D([], [], marker="o", color=XANH, mec="white", mew=1.5, ms=10, lw=2.2, label="Phần phát triển, dự đoán ngoài fold (38.480 tin, 18 tỉnh thành)"),
                   Line2D([], [], marker="D", color=CAM, mfc="white", mec=CAM, mew=1.8, ms=7.5, lw=1.4, label="Tập kiểm tra cuối mới (5.927 tin, không có TP. HCM cũ) — chỉ để xem chiều")],
          loc="lower center", bbox_to_anchor=(.32, 1.02), ncol=1, frameon=False, fontsize=13)
fig.suptitle("Thêm vị trí từng căn giảm sai số nhiều nhất ở đâu", fontsize=19, fontweight="bold", x=.02, ha="left", y=.995)
fig.text(.02, .962, "So với chỉ biết vị trí cấp đơn vị. Thanh ngang: khoảng tin cậy 95% (bootstrap 1.000 lần theo đơn vị). Phân tích sau, mô tả.", fontsize=13, color=NHAT, ha="left")
fig.subplots_adjust(left=.36, right=.985, top=.895, bottom=.055)
fig.savefig("figures/fig_geo_u_o_dau.png", dpi=200, facecolor="white"); plt.close(fig)
print("Đã vẽ figures/fig_geo_u_o_dau.png")

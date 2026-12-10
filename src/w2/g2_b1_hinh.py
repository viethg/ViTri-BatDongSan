# Thế hệ 2, B1: hình chủ lực H2 (đặc tả docs/w2/specs/B1_khoang_du_doan.md mục 8). Chỉ đọc bảng số do src/w2/g2_b1_khoang.py ghi.
#   Khung trái: độ phủ thực tế ở đường chưa thấy của hiệu chuẩn thông thường và hiệu chuẩn theo nhóm đường, mức cam kết 80% và 90%,
#               thanh sai số = khoảng tin cậy 95%; độ rộng trung vị ghi dưới cột.
#   Khung phải: đường tự định giá của hai biến thể có độ khó; vạch ngang = sai số trung vị của cả tập.
# Chạy từ thư mục dự án: python src/w2/g2_b1_hinh.py
# Đầu ra: figures/fig_g2_b_do_phu.png (220 dpi), results/w2/fig_g2_b_do_phu.csv (đúng số đã vẽ)
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DP = pd.read_csv("results/w2/g2_b1_do_phu.csv")
TD = pd.read_csv("results/w2/g2_b1_tu_dinh_gia.csv")
vn = lambda x, k=1: f"{x:.{k}f}".replace(".", ",")

# bảng màu: thứ tự cố định, đã kiểm bằng validate_palette.js (chế độ sáng, mọi kiểm tra đạt; xanh ngọc < 3:1 nên có nhãn trực tiếp)
MAU = {"T0": "#eb6834", "U0": "#2a78d6", "U1": "#1baf7a", "U2": "#6250d6"}
TEN_TRAI = {"T0": "Hiệu chuẩn thông thường (chia ngẫu nhiên)", "U0": "Hiệu chuẩn theo nhóm đường"}
TEN_PHAI = {"U1": "Độ rộng theo đặc điểm tin", "U2": "Thêm mật độ dữ liệu giá xung quanh"}
CHU, CHU_PHU, LUOI = "#0b0b0b", "#52514e", "#e4e3df"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": CHU_PHU, "axes.labelcolor": CHU,
                     "xtick.color": CHU_PHU, "ytick.color": CHU_PHU, "axes.spines.top": False, "axes.spines.right": False})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.8), gridspec_kw=dict(width_ratios=[1, 1.15], wspace=0.28))
fig.patch.set_facecolor("#fcfcfb")
rows = []

# ---------- khung trái ----------
w = 0.34
for i, muc in enumerate([80, 90]):
    for j, v in enumerate(["T0", "U0"]):
        r = DP.query("bien_the == @v and muc == @muc").iloc[0]
        x = i + (j - 0.5) * (w + 0.03)
        a1.bar(x, 100 * r.phu, w, color=MAU[v], edgecolor="#fcfcfb", linewidth=2, zorder=2, label=TEN_TRAI[v] if i == 0 else None)
        a1.errorbar(x, 100 * r.phu, yerr=[[100 * (r.phu - r.phu_lo)], [100 * (r.phu_hi - r.phu)]], fmt="none", ecolor=CHU, elinewidth=1.2, capsize=4, zorder=3)
        a1.text(x, 100 * r.phu_lo - 2, f"{vn(100 * r.phu)}%", ha="center", va="top", color="white", fontsize=9, fontweight="bold", zorder=4)
        a1.text(x, 3, f"rộng\n{vn(r.do_rong_trung_vi_pct, 0)}%", ha="center", va="bottom", color="white", fontsize=8, fontweight="bold", zorder=4)
        rows.append(dict(khung="trái", duong=TEN_TRAI[v].replace("\n", " "), truc_ngang=f"cam kết {muc}%", gia_tri=100 * r.phu,
                         ci_lo=100 * r.phu_lo, ci_hi=100 * r.phu_hi, do_rong_trung_vi_pct=r.do_rong_trung_vi_pct))
    a1.hlines(muc, i - 0.42, i + 0.42, colors=CHU, linestyles=(0, (4, 3)), linewidth=1.2, zorder=4)
    a1.text(i - 0.42, muc + 1.5, f"cam kết {muc}%", va="bottom", ha="left", fontsize=8, color=CHU_PHU, zorder=4)
a1.set_xticks([0, 1], ["Mức cam kết 80%", "Mức cam kết 90%"])
a1.set_xlim(-0.55, 1.55)
a1.set_ylim(0, 122)
a1.set_yticks(range(0, 101, 20))
a1.set_ylabel("Tỉ lệ giá thật nằm trong khoảng (%)")
a1.set_title("Độ phủ thực tế ở đường chưa có dữ liệu giá", loc="left", fontsize=10.5, color=CHU)
a1.yaxis.grid(True, color=LUOI, linewidth=0.8, zorder=0)
a1.legend(loc="upper left", frameon=False, fontsize=8.5, ncol=1)

# ---------- khung phải ----------
x_all = None
for v, mk in [("U1", "o"), ("U2", "s")]:
    d = TD.query("bien_the == @v").sort_values("ti_le_tin")
    x = 100 * d.ti_le_tin.values
    a2.plot(x, d.mdape_pct, color=MAU[v], linewidth=2, marker=mk, markersize=7, markeredgecolor="#fcfcfb", markeredgewidth=1.5, label=TEN_PHAI[v], zorder=3)
    a2.errorbar(x, d.mdape_pct, yerr=[d.mdape_pct - d.lo, d.hi - d.mdape_pct], fmt="none", ecolor=MAU[v], elinewidth=1.2, capsize=3, zorder=2)
    a2.annotate(TEN_PHAI[v], (x[2], d.mdape_pct.iloc[2]) if v == "U1" else (x[1], d.mdape_pct.iloc[1]), xytext=(-12, 12) if v == "U1" else (12, -16), textcoords="offset points",
                fontsize=8, color=CHU, ha="right" if v == "U1" else "left")
    for r in d.itertuples():
        rows.append(dict(khung="phải", duong=TEN_PHAI[v], truc_ngang=f"{int(100 * r.ti_le_tin)}% tin dễ nhất", gia_tri=r.mdape_pct, ci_lo=r.lo, ci_hi=r.hi))
    x_all = x
tong = TD.query("ti_le_tin == 1.0").mdape_pct.iloc[0]
a2.axhline(tong, color=CHU, linestyle=(0, (4, 3)), linewidth=1.2, zorder=1)
a2.text(26, tong + 0.25, f"sai số trung vị của cả tập: {vn(tong)}%", fontsize=8, color=CHU_PHU, va="bottom")
rows.append(dict(khung="phải", duong="vạch ngang: cả tập", truc_ngang="100%", gia_tri=tong))
a2.set_xticks(x_all, [f"{int(t)}%" for t in x_all])
a2.set_xlim(18, 104)
lo = min(TD.lo.min(), tong) - 1.0
a2.set_ylim(max(0, np.floor(lo)), max(TD.hi.max(), tong) + 1.5)
a2.set_xlabel("Tỉ lệ tin được tự định giá (các tin mô hình đánh giá là dễ nhất)")
a2.set_ylabel("Sai số trung vị của giá/m² (%)")
a2.set_title("Tự định giá: sai số khi chỉ nhận các tin dễ", loc="left", fontsize=10.5, color=CHU)
a2.yaxis.grid(True, color=LUOI, linewidth=0.8, zorder=0)
a2.legend(loc="lower right", frameon=False, fontsize=8.5, ncol=1)
fig.text(0.01, -0.04, "Thanh sai số: khoảng tin cậy 95%, bootstrap theo nhóm đơn vị (đường × phường). 43.187 tin, mỗi tin được đoán bởi mô hình chưa thấy đường của nó.\n"
         "\"rộng\": độ rộng trung vị của khoảng, tính bằng % giá đoán.", fontsize=7.5, color=CHU_PHU, va="top")
fig.savefig("figures/fig_g2_b_do_phu.png", dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
pd.DataFrame(rows).to_csv("results/w2/fig_g2_b_do_phu.csv", index=False, encoding="utf-8-sig")
print("Lưu figures/fig_g2_b_do_phu.png và results/w2/fig_g2_b_do_phu.csv")

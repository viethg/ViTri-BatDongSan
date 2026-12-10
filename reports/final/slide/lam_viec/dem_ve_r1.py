# Phiên đêm 07/12, việc V6: vẽ NHÁP hình cho trang "Vị trí của từng căn ảnh hưởng tới giá thế nào" (chưa đưa vào slide).
# Số: results/geo/r1_anh_huong.csv (geo_r R1, bản b = mọi yếu tố cùng lúc, so trong cùng đơn vị, KTC gom cụm theo đơn vị).
# Mật độ giao lộ đổi thang: từ +1 độ lệch chuẩn toàn bộ (44 giao lộ, chuẩn hóa của geo_r) sang +1 độ lệch chuẩn TRONG đơn vị,
#   tính lại ở đây từ phần phát triển (lọc tap == "phat_trien" khi đọc; không đọc tập kiểm tra cuối). Đổi thang tuyến tính trên β và hai cận.
# Closeness không vẽ (khó diễn giải, đề nghị để phụ lục); cao tốc/quốc lộ lớn không vẽ (trái dấu giữa hai nhóm).
# Chạy từ thư mục gốc: python reports/final/slide/lam_viec/dem_ve_r1.py → figures/fig_dem_r1_nhap.png
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 14, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.edgecolor": "#555555", "xtick.color": "#333333", "ytick.color": "#111111"})
XANH, CAM, XAM, XAM_NHAT, CHU, CHU2 = "#2E5EAA", "#E07B39", "#9E9E9E", "#D9D9D9", "#111111", "#555555"

R = pd.read_csv("results/geo/r1_anh_huong.csv", encoding="utf-8-sig")
B = R[(R.ban == "b")].set_index(["pham_vi", "bien"])
G = B.loc["Gộp"]

# ---- độ lệch chuẩn của mật độ giao lộ trong đơn vị (phần phát triển, đơn vị ≥ 2 tin) ----
GQ = "data/interim/geo_q/"
s = pd.read_parquet(GQ + "q_scope.parquet", filters=[("tap", "==", "phat_trien")], columns=["listing_id", "unit", "tap"])
assert len(s) == 38480 and (s.tap == "phat_trien").all()
c4 = pd.read_parquet(GQ + "q2_C.parquet", columns=["listing_id", "C4__mat_do_giao_lo_300m"]).set_index("listing_id")
v = c4.loc[s.listing_id.values, "C4__mat_do_giao_lo_300m"].astype(float).values
k2 = s.unit.map(s.unit.value_counts()).values >= 2
ok = np.isfinite(v) & k2
lech = (v - pd.Series(v).groupby(s.unit.values).transform("mean").values)[ok]
sd_trong, sd_toan = float(np.sqrt(np.mean(lech ** 2))), float(np.nanstd(v))
he = sd_trong / sd_toan
print(f"Mật độ giao lộ: độ lệch chuẩn toàn bộ {sd_toan:.2f}, trong đơn vị {sd_trong:.2f} giao lộ (hệ số đổi thang {he:.3f})")

def doi(r, h=1.0):
    b, se = r.beta * h, r.se * h
    return [(np.exp(x) - 1) * 100 for x in (b, b - 1.96 * se, b + 1.96 * se)]

DONG = [  # (nhãn, (pct, lo, hi), đạt luật lên slide)
    ("Sát hẻm\n(so với căn cùng đơn vị không sát hẻm)", doi(G.loc["gan_hem"]), True),
    (f"Mạng đường quanh căn dày hơn\n(+{sd_trong:.0f} giao lộ trong 300 m)", doi(G.loc["C4"], he), True),
    ("Xa đường không phải hẻm thêm 100 m\n(đi theo mạng đường)", doi(G.loc["A1"]), True),
    ("Công viên, mảng xanh trong 300 m", doi(G.loc["E7"]), False),
    ("Kênh rạch trong 100 m", doi(G.loc["E5"]), False),
    ("Khu công nghiệp trong 300 m", doi(G.loc["E2"]), False),
]
for t, (p, lo, hi), dat in DONG:
    print(f"{t.splitlines()[0]:40s} {p:+6.1f} [{lo:+6.1f}; {hi:+6.1f}] {'đạt' if dat else 'KTC chứa 0'}")

def so(x):
    return (f"{x:+.1f}".replace(".", ",").replace("-", "−")) + "%"

fig, ax = plt.subplots(figsize=(12, 6.2))
ys = np.arange(len(DONG))[::-1]
for y, (t, (p, lo, hi), dat) in zip(ys, DONG):
    mau = (CAM if p < 0 else XANH) if dat else XAM
    ax.plot([lo, hi], [y, y], color=mau if dat else XAM_NHAT, lw=4 if dat else 3, solid_capstyle="round", zorder=2)
    ax.scatter([p], [y], s=140 if dat else 90, color=mau, zorder=3, edgecolor="white", linewidth=2)
    trai = dat and hi < 0      # khoảng nằm hẳn bên âm: ghi số bên trái để không đè trục 0
    ax.text(lo - 0.8 if trai else hi + 0.8, y, so(p), va="center", ha="right" if trai else "left", fontsize=15 if dat else 12.5,
            color=CHU if dat else CHU2, fontweight="bold" if dat else "normal")
ax.axvline(0, color="#333333", lw=1.2, zorder=1)
ax.axhline(ys[2] - 0.5, color=XAM_NHAT, lw=1, ls=(0, (4, 3)))
ax.text(-26.5, ys[2] - 0.58, "Dưới đường kẻ: khoảng tin cậy chứa 0, chưa kết luận được", fontsize=11.5, color=CHU2, va="top")
ax.set_yticks(ys, [d[0] for d in DONG], fontsize=13)
for lab, d in zip(ax.get_yticklabels(), DONG):
    lab.set_color(CHU if d[2] else CHU2)
ax.tick_params(axis="y", length=0)
ax.set_xlim(-27, 27)
ax.xaxis.set_major_locator(mt.MultipleLocator(10))
ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda x, _: "0" if abs(x) < 1e-9 else f"{x:+.0f}%".replace("-", "−")))
ax.set_xlabel("Giá/m² khác bao nhiêu so với căn khác trong cùng đơn vị (đường ngang: khoảng tin cậy 95%)", fontsize=12.5, color=CHU2)
ax.grid(axis="x", color="#EEEEEE", lw=1); ax.set_axisbelow(True)
fig.text(0.01, 0.01, "Tính cùng lúc mọi yếu tố, giữ cố định diện tích, loại, mặt tiền, chiều dài, số tầng, phòng ngủ, hướng.\n"
         "Tin rao có tọa độ, 18 tỉnh, 04–09/2025, 34.597 tin. Đây là khác biệt quan sát được, không phải quan hệ nhân quả.", fontsize=10.5, color=CHU2)
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig("figures/fig_dem_r1_nhap.png", dpi=220)
print("Đã vẽ figures/fig_dem_r1_nhap.png")

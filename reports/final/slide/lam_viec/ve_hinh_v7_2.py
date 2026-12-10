"""Hình mới cho slide v7_2 (SLIDE_v7_2.tex). Chạy từ thư mục gốc:
    C:\\Users\\ADMIN\\miniconda3\\python.exe reports/final/slide/lam_viec/ve_hinh_v7_2.py
Ghi reports/final/slide/hinh/v7_2_*.png. Chỉ đọc file kết quả (results/geo/*.csv), không đọc dữ liệu tin.
Nguồn số:
  v7_2_s6_cot     : results/geo/q3_mo_hinh.csv (Gộp, họ B: (B,U), (B,E+), (B,E++)), results/geo/q_kiem_tra_moi.csv (tiền mỗi căn)
  v7_2_s7_r1      : results/geo/r1_anh_huong.csv (bản b, Gộp). Riêng mật độ giao lộ: số đã đổi sang thang "độ lệch chuẩn
                    trong đơn vị" (9,18 giao lộ) do lam_viec/dem_ve_r1.py tính từ phần phát triển: +5,0% [+3,4; +6,7]
                    (docs/geo/DEM_trang_r1.md, docs/geo/NHAT_KY_DEM_0712.md). Gõ tay, không tính lại để không đọc dữ liệu.
  v7_2_plE_toa_do : results/geo/r2_nhieu.csv (Gộp, (B,E+) và (B,E++))
  v7_2_plM_tinh   : results/geo/q_bang.csv ((B,E+) − (B,U), xác thực chéo, theo vùng; bỏ vùng < 300 tin)
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

GEO = Path("results/geo")
RA = Path("reports/final/slide/hinh")
DPI = 250
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.labelsize": 13,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555",
                     "xtick.color": "#333333", "ytick.color": "#333333", "legend.fontsize": 12.5})
XANH, CAM, LUC, XAM, XAM_NHAT = "#2E5EAA", "#E07B39", "#2E8B57", "#9E9E9E", "#D9D9D9"
CHU, CHU2 = "#111111", "#555555"


def so(v, k=1, dau=False):
    t = f"{abs(v):,.{k}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    khac0 = round(abs(v), k) > 0
    return ("−" if v < 0 and khac0 else ("+" if dau and v > 0 and khac0 else "")) + t


def luu(fig, ten):
    fig.savefig(RA / ten, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("đã lưu", RA / ten)


def luoi(ax, truc="y"):
    ax.grid(axis=truc, color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)


# ======================= Trang 6: 3 cột MdAPE trên tập kiểm tra cuối mới =======================
Q3 = pd.read_csv(GEO / "q3_mo_hinh.csv")
QK = pd.read_csv(GEO / "q_kiem_tra_moi.csv")


def md(mh):
    r = Q3[(Q3.pham_vi == "Gộp") & (Q3.mo_hinh == mh)]
    assert len(r) == 1, mh
    return r.iloc[0]


def hieu(phep):
    r = QK[(QK.pham_vi == "Gộp") & (QK.phep == phep)]
    assert len(r) == 1, phep
    return r.iloc[0]


COT = [("(B,U)", "Chỉ vị trí\nđơn vị", XAM), ("(B,E+)", "+ vị trí\ntừng căn", XANH), ("(B,E++)", "+ bối cảnh\nquanh căn", LUC)]
HIEU = [None, "(B,E+) − (B,U)", "(B,E++) − (B,E+)"]
fig, ax = plt.subplots(figsize=(6.4, 5.2))
for i, ((mh, ten, mau), ph) in enumerate(zip(COT, HIEU)):
    r = md(mh)
    ax.bar(i, r.MdAPE, 0.62, color=mau, zorder=2)
    ax.text(i, r.MdAPE / 2, f"{so(r.MdAPE)}%", ha="center", va="center", fontsize=16, fontweight="bold",
            color="white" if i else CHU)
    if ph:
        h = hieu(ph)
        ax.text(i, r.MdAPE + 0.8, f"{so(h.tien_trieu_moi_can, 0)} triệu", ha="center", va="bottom", fontsize=15,
                fontweight="bold", color=CAM)
        print(f"trang 6: {ph}: ΔMdAPE {h.dMdAPE:+.2f} [{h.dMdAPE_lo:+.2f}; {h.dMdAPE_hi:+.2f}], tiền {h.tien_trieu_moi_can:.0f} triệu")
ax.set_xticks(range(3)); ax.set_xticklabels([c[1] for c in COT], fontsize=14)
ax.set_ylabel("MdAPE (%)"); ax.set_ylim(0, 38)
luoi(ax)
luu(fig, "v7_2_s6_cot.png")
print("trang 6: MdAPE", [round(md(c[0]).MdAPE, 2) for c in COT], "PPE10", [round(md(c[0]).PPE10, 1) for c in COT])

# ======================= Trang 7: trong cùng đơn vị (R1) =======================
R1 = pd.read_csv(GEO / "r1_anh_huong.csv", encoding="utf-8-sig")
G = R1[(R1.ban == "b") & (R1.pham_vi == "Gộp")].set_index("bien")


def ba(bien):
    r = G.loc[bien]
    return (r.pct, r.pct_lo, r.pct_hi)


C4_TRONG_DV = (5.0, 3.4, 6.7)   # +1 độ lệch chuẩn trong đơn vị (9,18 giao lộ); xem docstring
DONG = [("Sát hẻm", ba("gan_hem"), True),
        ("Mạng đường quanh căn dày hơn\n(+9 giao lộ trong 300 m)", C4_TRONG_DV, True),
        ("Xa đường không phải hẻm\nthêm 100 m", ba("A1"), True),
        ("Công viên, mảng xanh trong 300 m", ba("E7"), False),
        ("Kênh rạch trong 100 m", ba("E5"), False),
        ("Khu công nghiệp trong 300 m", ba("E2"), False)]
for t, (p, lo, hi), dat in DONG:
    assert dat == (lo > 0 or hi < 0), t       # tô màu khớp với KTC
fig, ax = plt.subplots(figsize=(11.5, 5.4))
ys = np.arange(len(DONG))[::-1].astype(float)
for y, (t, (p, lo, hi), dat) in zip(ys, DONG):
    mau = (CAM if p < 0 else XANH) if dat else XAM
    ax.plot([lo, hi], [y, y], color=mau if dat else XAM_NHAT, lw=5 if dat else 3.5, solid_capstyle="round", zorder=2)
    ax.scatter([p], [y], s=170 if dat else 100, color=mau, zorder=3, edgecolor="white", linewidth=2)
    trai = hi < 0
    ax.text(lo - 0.8 if trai else hi + 0.8, y, so(p, 1, True) + "%", va="center", ha="right" if trai else "left",
            fontsize=17 if dat else 13, color=CHU if dat else CHU2, fontweight="bold" if dat else "normal")
ax.axvline(0, color="#333333", lw=1.2, zorder=1)
ax.axhline(ys[2] - 0.5, color="#BBBBBB", lw=1.2, ls=(0, (4, 3)))
ax.text(26.5, ys[2] - 0.62, "khoảng tin cậy chứa 0", fontsize=12.5, color=CHU2, va="top", ha="right")
ax.set_yticks(ys); ax.set_yticklabels([d[0] for d in DONG], fontsize=14.5)
for lab, d in zip(ax.get_yticklabels(), DONG):
    lab.set_color(CHU if d[2] else CHU2)
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.set_xlim(-27, 27)
ax.xaxis.set_major_locator(mt.MultipleLocator(10))
ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda x, _: "0" if abs(x) < 1e-9 else so(x, 0, True) + "%"))
ax.set_xlabel("Giá/m² khác bao nhiêu so với căn khác trong cùng đơn vị (khoảng tin cậy 95%)", fontsize=13.5)
luoi(ax, "x")
luu(fig, "v7_2_s7_r1.png")

# ======================= Phụ lục E: tọa độ lệch bao nhiêu (18 tỉnh) =======================
N2 = pd.read_csv(GEO / "r2_nhieu.csv")
fig, ax = plt.subplots(figsize=(9.5, 4.6))
for muc, ten, mau, dau in [("(B,E+)", "Vị trí từng căn", XANH, "o"), ("(B,E++)", "+ bối cảnh quanh căn", LUC, "s")]:
    t = N2[(N2.pham_vi == "Gộp") & (N2.muc == muc)].sort_values("R_m")
    x = t.R_m.replace(0, 10).values
    ax.fill_between(x, t.con_lai_lo, t.con_lai_hi, color=mau, alpha=0.15, lw=0)
    ax.plot(x, t.con_lai_pct, color=mau, lw=2.4, marker=dau, ms=8, label=ten, markeredgecolor="white")
    print("phụ lục E:", muc, dict(zip(t.R_m, t.con_lai_pct.round(0))))
ax.set_xscale("log"); ax.set_xticks([10, 25, 50, 100, 200]); ax.minorticks_off()
ax.set_xticklabels(["0", "25", "50", "100", "200"])
ax.axhline(100, color=CHU2, lw=1, ls=":")
ax.set_ylim(0, 112)
ax.set_xlabel("Tọa độ lệch ngẫu nhiên trong bán kính (m)")
ax.set_ylabel("Phần mức giảm MdAPE còn giữ (%)")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
luoi(ax)
ax.legend(frameon=False, loc="lower left")
luu(fig, "v7_2_plE_toa_do.png")

# ======================= Phụ lục M: theo vùng (xác thực chéo) =======================
QB = pd.read_csv(GEO / "q_bang.csv")
b = QB[QB.phep == "(B,E+) − (B,U)"].copy()
b = b[b.n >= 300]
dau = ["Gộp", "TP. HCM cũ", "Ngoài TP. HCM cũ"]
b["thu_tu"] = b.pham_vi.map({k: i for i, k in enumerate(dau)}).fillna(10)
b = b.sort_values(["thu_tu", "dMdAPE"])
b = b[b.pham_vi != "Thành phố Hồ Chí Minh"]   # trùng nghĩa với các dòng TP. HCM cũ / nhãn tỉnh mới; giữ 3 dòng gộp ở đầu
ten = (b.pham_vi.str.replace("Tỉnh ", "", regex=False).str.replace("Thành phố ", "", regex=False)
       + " (" + b.n.map(lambda v: so(v, 0)) + ")").tolist()
fig, ax = plt.subplots(figsize=(12.5, 4.4))
x = np.arange(len(b))
for xi, (_, r) in zip(x, b.iterrows()):
    mau = XANH if r.pham_vi in dau else "#6F9BD1"
    ax.errorbar(xi, r.dMdAPE, yerr=[[r.dMdAPE - r.dMdAPE_lo], [r.dMdAPE_hi - r.dMdAPE]], fmt="o", color=mau, ms=8,
                capsize=3, lw=1.6, markeredgecolor="white")
ax.axhline(0, color=CHU2, lw=1)
ax.axvline(2.5, color="#BBBBBB", lw=1, ls=":")
ax.set_xticks(x); ax.set_xticklabels(ten, rotation=35, ha="right", fontsize=13.5); ax.tick_params(axis="y", labelsize=13.5)
ax.set_ylabel("Thay đổi MdAPE khi thêm\nvị trí từng căn (điểm %)")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: so(v, 0)))
luoi(ax)
luu(fig, "v7_2_plM_tinh.png")
print("phụ lục M: các vùng", list(b.pham_vi))
print("xong")

# ======================= Phụ lục M (tiếp): vị trí từng căn giúp nhiều nhất ở đâu =======================
# results/geo/u_bang.csv (geo_u): ΔMdAPE của "+ vị trí từng căn" so với "chỉ vị trí đơn vị", theo 8 cách chia nhóm.
# Vẽ lại figures/fig_geo_u_o_dau.png sang khổ ngang, hai cột, chữ to hơn; xác thực chéo có KTC, tập kiểm tra chỉ vẽ điểm.
U = pd.read_csv(GEO / "u_bang.csv")
TEN_CC = {"1": "Loại bất động sản", "2": "Vùng", "3": "Loại đơn vị", "4": "Khoảng cách tới trung tâm tỉnh, thành",
          "5": "Số điểm tiện ích trong 500 m quanh căn", "6": "Phân khúc giá/m²", "7": "Diện tích", "8": "Số tin rao của đơn vị"}
cv = U[U.tap == "CV"]; kt = U[U.tap == "kiểm tra"].set_index(["cach_chia", "nhom"])
gop = float(cv[cv.cach_chia == "0. Gộp"].dMdAPE.iloc[0])
tien = -cv[cv.cach_chia != "0. Gộp"].tien_trieu_moi_can
print(f"phụ lục M (tiếp): cả tập {gop:.2f}; tiền 110–210 triệu ở {int(((tien >= 110) & (tien <= 210)).sum())}/{len(tien)} nhóm")
fig, axs = plt.subplots(1, 2, figsize=(13.6, 6.0), sharex=True)
for ax, ds in zip(axs, (["1", "2", "3", "4"], ["5", "6", "7", "8"])):
    y = 0.0; yt, yl, dam = [], [], []
    for ma in ds:
        g = cv[cv.cach_chia.str.startswith(ma + ".")].sort_values("thu_tu")
        yt.append(y); yl.append(TEN_CC[ma]); dam.append(len(yt) - 1)      # tiêu đề nhóm nằm ở cột nhãn
        y -= 1.0
        for _, r in g.iterrows():
            ax.plot([r.dMdAPE_lo, r.dMdAPE_hi], [y, y], color=XANH, lw=3, solid_capstyle="round", zorder=2)
            ax.scatter([r.dMdAPE], [y], s=75, color=XANH, zorder=3, edgecolor="white", linewidth=1.2)
            k = kt.loc[(r.cach_chia, r.nhom)]
            if np.isfinite(k.dMdAPE):
                ax.scatter([k.dMdAPE], [y], s=60, marker="D", facecolor="white", edgecolor=CAM, linewidth=1.8, zorder=4)
            ax.text(1.1, y, so(r.dMdAPE), fontsize=12.5, fontweight="bold", color=CHU, va="center", ha="left")
            yt.append(y); yl.append(f"{r.nhom}  ·  {so(r.n, 0)} tin")
            y -= 1.0
        y -= 0.35
    ax.axvline(0, color="#333333", lw=1.1, zorder=1)
    ax.axvline(gop, color=XANH, lw=1.1, ls=(0, (4, 3)), zorder=1)
    ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=11.5)
    for k_, lab in enumerate(ax.get_yticklabels()):
        if k_ in dam:
            lab.set_fontweight("bold"); lab.set_color(CHU); lab.set_fontsize(12.5)
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    ax.set_xlim(-12.8, 2.6); ax.set_ylim(y + 0.6, 0.7)
    ax.text(gop, 0.75, f"cả tập {so(gop)}", fontsize=11, color=XANH, ha="center", va="bottom", clip_on=False)
    ax.set_xticks([-12, -9, -6, -3, 0]); ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: so(v, 0)))
    ax.tick_params(axis="x", labelsize=12)
    luoi(ax, "x")
    ax.set_xlabel("Thay đổi MdAPE (điểm %)", fontsize=12.5)
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([0], [0], color=XANH, lw=3, marker="o", ms=8, markeredgecolor="white", label="Xác thực chéo (38.480 tin), khoảng tin cậy 95%"),
                    Line2D([0], [0], color="none", marker="D", ms=7, markerfacecolor="white", markeredgecolor=CAM, markeredgewidth=1.8,
                           label="Tập kiểm tra cuối mới (5.927 tin), chỉ để xem chiều")],
           loc="upper center", bbox_to_anchor=(0.5, 1.03), ncol=2, frameon=False, fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.97), w_pad=2.5)
luu(fig, "v7_2_plM2_o_dau.png")

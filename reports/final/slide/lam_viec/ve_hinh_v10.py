"""Hình mới cho slide v10 (SLIDE_v10.tex), 07/12/2026. Chạy từ thư mục gốc:
    C:\\Users\\ADMIN\\miniconda3\\python.exe reports/final/slide/lam_viec/ve_hinh_v10.py
Ghi reports/final/slide/hinh/v10_*.png. Các hình khác của v10 dùng lại v9_*.png và v9p_*.png (ve_hinh_v9.py).
Nguồn số:
  v10_s3_bac_thang : reports/final/slide/lam_viec/mdape_vi_tri.csv (phân tích sau 03/12: hồi quy ln diện tích + loại hình,
                     thêm lần lượt trung bình phần dư của các tin KHÁC cùng quận / phường / đơn vị; phần xác thực chéo Đà Nẵng)
  v10_s5_nguon     : results/geo/n_bang_slide.csv phần c, màu theo n4_luat_to.csv; ô ảnh 0,6 m ở S2: results/geo/v_bang.csv
  v10_s6_tach      : BAO_CAO_TUAN4 Bảng 26 (phần xác thực chéo: 15,5 / 10,4 / 12,9%), gõ tay như các bản trước
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
from matplotlib.patches import Patch

GEO = Path("results/geo")
RA = Path("reports/final/slide/hinh")
DPI = 250
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.labelsize": 13, "axes.titlesize": 14,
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


# ======================= Trang 3: bậc thang quận → phường → đơn vị =======================
B = pd.read_csv("reports/final/slide/lam_viec/mdape_vi_tri.csv", encoding="utf-8-sig").set_index("muc")
BAC = [("Diện tích, loại hình", "Không biết\nvị trí", XAM), ("+ quận", "Biết BĐS thuộc\nquận nào", "#9DB4DA"),
       ("+ phường", "Biết thuộc\nphường nào", "#5F86C4"), ("+ đơn vị", "Biết thuộc\nđơn vị nào", XANH)]
fig, ax = plt.subplots(figsize=(8.6, 4.7))
gt = []
for i, (muc, ten, mau) in enumerate(BAC):
    v = float(B.loc[muc, "MdAPE"]); gt.append(v)
    ax.bar(i, v, 0.64, color=mau, zorder=2)
    ax.text(i, v / 2, f"{so(v)}%", ha="center", va="center", fontsize=17, fontweight="bold", color="white" if i >= 2 else CHU, zorder=4)
# bậc tiếp theo: từng BĐS (không ghi số: đo trên bộ dữ liệu khác, trang 7)
ax.bar(4, gt[-1] * 0.72, 0.64, facecolor="white", edgecolor=LUC, lw=2.0, ls=(0, (4, 3)), zorder=2)
ax.text(4, gt[-1] * 0.36, "?", ha="center", va="center", fontsize=22, fontweight="bold", color=LUC)
ax.annotate("", xy=(3.62, gt[-1] * 0.80), xytext=(3.36, gt[-1] + 1.2), arrowprops=dict(arrowstyle="->", color=LUC, lw=2.0))
ax.set_xticks(range(5)); ax.set_xticklabels([b[1] for b in BAC] + ["Biết vị trí của\ntừng BĐS\n(trang 7)"], fontsize=13)
ax.get_xticklabels()[4].set_color(LUC)
ax.set_ylabel("Sai số (MdAPE, %)"); ax.set_ylim(0, 46)
luoi(ax)
luu(fig, "v10_s3_bac_thang.png")
print("trang 3:", [round(v, 2) for v in gt])

# ======================= Trang 5: bảng ô màu các nguồn (thêm ảnh vệ tinh và bảng giá đất dùng riêng) =======================
T = pd.read_csv(GEO / "n_bang_slide.csv")
C_ALL = T[(T.phan == "c") & (T.bo == "dn") & (T.trang_thai == "đo")]
LUAT = pd.read_csv(GEO / "n4_luat_to.csv")
MAU_O = {"giúp": "#8FD1A0", "khác": "#E3E2DE"}


def o_bang(ax, j, i, ng, kb, ca):
    q = C_ALL[(C_ALL.nguon_vi_tri == ng) & (C_ALL.tinh_huong == kb) & (C_ALL.cach == ca)]
    if not len(q):
        assert ng == "ảnh vệ tinh 0,6 m" and kb == "S2", (ng, kb, ca)
        r0 = pd.read_csv(GEO / "v_bang.csv", encoding="utf-8-sig").iloc[0]
        assert int(r0["cach_chia"]) == 42
        giup = str(r0["nhan_luat"]).strip().lower().startswith("giảm")
        ax.add_patch(plt.Rectangle((j + 0.03, i + 0.05), 0.94, 0.90, color=MAU_O["giúp"] if giup else MAU_O["khác"], lw=0))
        ax.text(j + 0.5, i + 0.5, so(float(r0["dMdAPE"]), 1, True), ha="center", va="center", fontsize=19, color=CHU, fontweight="bold")
        return
    r = q.iloc[0]
    l = LUAT[(LUAT.bo == "dn") & (LUAT.tinh_huong == kb) & (LUAT.nguon_vi_tri == ng) & (LUAT.cach == ca)]
    assert len(l) == 1 and abs(l.iloc[0].dMdAPE - r.dMdAPE) < 1e-9, (ng, kb, ca)
    mau = MAU_O["giúp"] if l.iloc[0].doc_luat_goc == "giúp" else MAU_O["khác"]
    ax.add_patch(plt.Rectangle((j + 0.03, i + 0.05), 0.94, 0.90, color=mau, lw=0))
    ax.text(j + 0.5, i + 0.5, so(r.dMdAPE, 1, True), ha="center", va="center", fontsize=19, color=CHU, fontweight="bold")


def khung(ax, ncot, nhang, ten_cot, ten_hang, tieu_de):
    ax.set_xlim(0, ncot); ax.set_ylim(nhang, 0)
    ax.set_xticks(np.arange(ncot) + 0.5); ax.set_xticklabels(ten_cot, fontsize=15)
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    ax.set_yticks(np.arange(nhang) + 0.5); ax.set_yticklabels(ten_hang, fontsize=17)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(tieu_de, fontsize=17, fontweight="bold", pad=66, linespacing=1.3)


fig = plt.figure(figsize=(14.6, 5.6))
gs = fig.add_gridspec(1, 2, width_ratios=[1, 2], wspace=1.25)
ax1 = fig.add_subplot(gs[0, 0])
K1 = [("tọa độ", "Tọa độ"), ("OSM", "Tiện ích OSM"), ("ảnh vệ tinh 10 m", "Ảnh vệ tinh 10 m"), ("bảng giá đất nhà nước", "Bảng giá đất nhà nước")]
for i, (ng, _) in enumerate(K1):
    o_bang(ax1, 0, i, ng, "S1", "i")
khung(ax1, 1, len(K1), ["Đơn vị chưa có\ntin rao"], [t for _, t in K1], "Dùng riêng từng nguồn\n(so với chỉ có đặc điểm BĐS)")
ax1.set_ylim(5, 0); ax1.set_yticks(np.arange(len(K1)) + 0.5)
ax2 = fig.add_subplot(gs[0, 1])
K2 = [("ảnh vệ tinh 10 m", "Ảnh vệ tinh 10 m"), ("ảnh vệ tinh 0,6 m", "Ảnh vệ tinh 0,6 m"),
      ("SatCLIP", "Mô hình học sẵn SatCLIP"), ("GeoCLIP", "Mô hình học sẵn GeoCLIP"), ("bảng giá đất nhà nước", "Bảng giá đất nhà nước")]
for i, (ng, _) in enumerate(K2):
    for j, kb in enumerate(["S1", "S2"]):
        o_bang(ax2, j, i, ng, kb, "ii")
khung(ax2, 2, len(K2), ["Đơn vị chưa có\ntin rao", "Phường chưa có\ntin rao"], [t for _, t in K2],
      "Thêm vào khi đã có tọa độ + tiện ích OSM")
fig.legend(handles=[Patch(color=MAU_O["giúp"], label="Giảm sai số rõ"),
                    Patch(color=MAU_O["khác"], label="Không khác 0, hoặc không lặp lại ở lần chia khác")],
           loc="lower center", bbox_to_anchor=(0.5, -0.04), ncol=2, frameon=False, fontsize=15)
luu(fig, "v10_s5_nguon.png")

# ======================= Trang 6: tách sai số còn lại =======================
TP = ["Đà Nẵng", "TP. HCM", "Hà Nội"]; GIUA = [15.5, 10.4, 12.9]
fig, ax = plt.subplots(figsize=(7.4, 3.9))
y = np.arange(3)[::-1]
ax.barh(y, GIUA, 0.6, color=XANH, label="Phần tối đa giảm được bằng\nthông tin cấp đơn vị", zorder=2)
ax.barh(y, [100 - g for g in GIUA], 0.6, left=GIUA, color=XAM_NHAT, label="Phần cần thông tin\ncủa từng BĐS", zorder=2)
for yi, g in zip(y, GIUA):
    ax.text(g / 2, yi, f"{so(g, 0)}%", ha="center", va="center", color="white", fontsize=13.5, fontweight="bold")
    ax.text(g + (100 - g) / 2, yi, f"{so(100 - g, 0)}%", ha="center", va="center", color=CHU, fontsize=13.5, fontweight="bold")
ax.set_yticks(y); ax.set_yticklabels(TP, fontsize=13.5)
ax.set_xlim(0, 100); ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.set_xlabel("Sai số còn lại của mô hình tốt nhất ở mỗi thành phố")
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, fontsize=12)
luu(fig, "v10_s6_tach.png")

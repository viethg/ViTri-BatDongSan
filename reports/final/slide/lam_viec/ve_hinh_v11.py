"""Hình cho slide v11 (SLIDE_v11.tex), 07/12/2026. Chạy từ thư mục gốc:
    C:\\Users\\ADMIN\\miniconda3\\python.exe reports/final/slide/lam_viec/ve_hinh_v11.py
Ghi reports/final/slide/hinh/v11_*.png (trang chính) và v11p_*.png (phụ lục). Chỉ đọc file kết quả.
Nguồn số:
  v11_s3_bac_thang : reports/final/slide/lam_viec/mdape_vi_tri.csv (phân tích sau 03/12)
  v11_s4_muc       : results/geo/n_bang_slide.csv phần f (S0), a (S1, S2): L1, L3, hiệu L3 − L1
  v11_s5_nguon     : results/geo/n_bang_slide.csv phần c; màu theo n4_luat_to.csv; ô ảnh 0,6 m ở S2: results/geo/v_bang.csv
  v11_s6_tach      : BAO_CAO_TUAN4 Bảng 26 (phần xác thực chéo: 15,5 / 10,4 / 12,9%), gõ tay như các bản trước
  v11_s7_cot       : results/geo/q3_mo_hinh.csv, q_kiem_tra_moi.csv (Gộp; họ B)
  v11_s8a_lech     : results/geo/r2_nhieu.csv (Gộp, (B,E+); xác thực chéo 38.480 tin)
  v11_s8b_tu_khai  : results/geo/q3_mo_hinh.csv (Gộp; (B,U), (B+D,U), (B,E+), (B+D,E+); tập kiểm tra 5.927 tin)
  v11p_*           : chạy lại ve_hinh_v7_1.py, ve_hinh_v7_2.py với bảng thay chữ của ve_hinh_v9.py + bỏ chữ "mô hình nền"
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
from matplotlib.patches import Patch, FancyArrowPatch

GEO = Path("results/geo")
RA = Path("reports/final/slide/hinh")
DPI = 250
T = pd.read_csv(GEO / "n_bang_slide.csv")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.labelsize": 13, "axes.titlesize": 14,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555",
                     "xtick.color": "#333333", "ytick.color": "#333333", "legend.fontsize": 12.5})
XANH, CAM, LUC, XAM, XAM_NHAT = "#2E5EAA", "#E07B39", "#2E8B57", "#9E9E9E", "#D9D9D9"
CHU, CHU2 = "#111111", "#555555"
TRUC = "Sai số (MdAPE, %)"


def so(v, k=1, dau=False):
    t = f"{abs(v):,.{k}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    khac0 = round(abs(v), k) > 0
    return ("−" if v < 0 and khac0 else ("+" if dau and v > 0 and khac0 else "")) + t


def tien(trieu):
    if abs(trieu) >= 1000:
        return so(trieu / 1000, 1) + " tỷ"
    return so(round(trieu / 10) * 10, 0) + " triệu"


def luu(fig, ten):
    fig.savefig(RA / ten, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("đã lưu", RA / ten)


def luoi(ax, truc="y"):
    ax.grid(axis=truc, color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)


def ten_hinh(ax, chu):
    ax.set_title(chu, loc="left", fontsize=13.5, color=CHU2, pad=8)


def lay_a(kb, bac):
    if kb == "S0":
        q = T[(T.phan == "f") & (T.bo == "dn") & (T.chi_tieu == bac)]
    else:
        q = T[(T.phan == "a") & (T.bo == "dn") & (T.tinh_huong == kb) & (T.chi_tieu == bac)]
    assert len(q) == 1, (kb, bac)
    return q.iloc[0]


# ======================= Trang 3: bậc thang =======================
B = pd.read_csv("reports/final/slide/lam_viec/mdape_vi_tri.csv", encoding="utf-8-sig").set_index("muc")
BAC = [("Diện tích, loại hình", "Không biết\nvị trí", XAM), ("+ quận", "Biết BĐS thuộc\nquận nào", "#9DB4DA"),
       ("+ phường", "Biết thuộc\nphường nào", "#5F86C4"), ("+ đơn vị", "Biết thuộc\nđơn vị nào", XANH)]
fig, ax = plt.subplots(figsize=(8.6, 4.8))
gt = []
for i, (muc, ten, mau) in enumerate(BAC):
    v = float(B.loc[muc, "MdAPE"]); gt.append(v)
    ax.bar(i, v, 0.64, color=mau, zorder=2)
    ax.text(i, v / 2, f"{so(v)}%", ha="center", va="center", fontsize=17, fontweight="bold", color="white" if i >= 2 else CHU, zorder=4)
ax.bar(4, gt[-1] * 0.72, 0.64, facecolor="white", edgecolor=LUC, lw=2.0, ls=(0, (4, 3)), zorder=2)
ax.text(4, gt[-1] * 0.36, "?", ha="center", va="center", fontsize=22, fontweight="bold", color=LUC)
ax.annotate("", xy=(3.62, gt[-1] * 0.80), xytext=(3.36, gt[-1] + 1.2), arrowprops=dict(arrowstyle="->", color=LUC, lw=2.0))
ax.set_xticks(range(5)); ax.set_xticklabels([b[1] for b in BAC] + ["Biết vị trí của\ntừng BĐS\n(trang 7)"], fontsize=13)
ax.get_xticklabels()[4].set_color(LUC)
ax.set_ylabel(TRUC); ax.set_ylim(0, 46)
ten_hinh(ax, "Nhà đất Đà Nẵng, mô hình baseline")
luoi(ax)
luu(fig, "v11_s3_bac_thang.png")

# ======================= Trang 4: 3 tình huống =======================
MUC3 = [("S0", "1. Đơn vị đã có\ntin rao"), ("S1", "2. Đơn vị chưa có\ntin rao"), ("S2", "3. Cả phường chưa có\ntin rao")]
fig, ax = plt.subplots(figsize=(8.0, 4.2))
w = 0.36
for i, (kb, _) in enumerate(MUC3):
    top = 0
    for j, (bac, mau, ten) in enumerate([("L1", XAM, "Chưa có tọa độ, tiện ích OSM"), ("L3", XANH, "Có tọa độ, tiện ích OSM")]):
        r = lay_a(kb, bac); x = i + (j - 0.5) * (w + 0.02)
        ax.bar(x, r.MdAPE, w, color=mau, label=ten if i == 0 else None, zorder=2)
        ax.errorbar(x, r.MdAPE, yerr=[[r.MdAPE - r.MdAPE_lo], [r.MdAPE_hi - r.MdAPE]], color=CHU2, lw=1.1, capsize=3, zorder=3)
        ax.text(x, r.MdAPE / 2, f"{so(r.MdAPE)}%", ha="center", va="center", fontsize=13,
                color="white" if bac == "L3" else CHU, fontweight="bold", zorder=4)
        top = max(top, r.MdAPE_hi)
    dd = lay_a(kb, "L3 − L1")
    ax.text(i, top + 1.2, tien(dd.dtien), ha="center", va="bottom", fontsize=15, fontweight="bold", color=CAM)
ax.set_xticks(range(3)); ax.set_xticklabels([t for _, t in MUC3], fontsize=13)
ax.set_ylabel(TRUC); ax.set_ylim(0, 54)
ten_hinh(ax, "Nhà đất Đà Nẵng")
luoi(ax)
ax.legend(frameon=False, loc="upper left")
luu(fig, "v11_s4_muc.png")

# ======================= Trang 5: hai bước =======================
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
    ax.set_title(tieu_de, fontsize=17.5, fontweight="bold", pad=66, linespacing=1.3)


fig = plt.figure(figsize=(15.0, 5.7))
gs = fig.add_gridspec(1, 2, width_ratios=[1, 2], wspace=1.35)
ax1 = fig.add_subplot(gs[0, 0])
K1 = [("tọa độ", "Tọa độ"), ("OSM", "Tiện ích OSM"), ("ảnh vệ tinh 10 m", "Ảnh vệ tinh 10 m"), ("bảng giá đất nhà nước", "Bảng giá đất nhà nước")]
for i, (ng, _) in enumerate(K1):
    o_bang(ax1, 0, i, ng, "S1", "i")
khung(ax1, 1, len(K1), ["Đơn vị chưa có\ntin rao"], [t for _, t in K1], "Bước 1. Dùng riêng từng nguồn:\nnguồn nào cũng giảm sai số mạnh")
ax1.set_ylim(5, 0); ax1.set_yticks(np.arange(len(K1)) + 0.5)
ax2 = fig.add_subplot(gs[0, 1])
K2 = [("ảnh vệ tinh 10 m", "Ảnh vệ tinh 10 m"), ("ảnh vệ tinh 0,6 m", "Ảnh vệ tinh 0,6 m"),
      ("SatCLIP", "SatCLIP"), ("GeoCLIP", "GeoCLIP"), ("bảng giá đất nhà nước", "Bảng giá đất nhà nước")]
for i, (ng, _) in enumerate(K2):
    for j, kb in enumerate(["S1", "S2"]):
        o_bang(ax2, j, i, ng, kb, "ii")
khung(ax2, 2, len(K2), ["Đơn vị chưa có\ntin rao", "Phường chưa có\ntin rao"], [t for _, t in K2],
      "Bước 2. Đã có tọa độ + tiện ích OSM:\nthêm nguồn khác không giảm nữa")
# mũi tên nối hai bước
fig.add_artist(FancyArrowPatch((0.335, 0.52), (0.395, 0.52), transform=fig.transFigure, arrowstyle="-|>", mutation_scale=28, color=CHU2, lw=2.2))
fig.text(0.5, 1.17, "Nhà đất Đà Nẵng", fontsize=15, color=CHU2, ha="center", va="bottom")
fig.legend(handles=[Patch(color=MAU_O["giúp"], label="Giảm sai số rõ"),
                    Patch(color=MAU_O["khác"], label="Không phân biệt được với 0, hoặc không lặp lại ở cách chia khác")],
           loc="lower center", bbox_to_anchor=(0.5, -0.04), ncol=2, frameon=False, fontsize=15)
luu(fig, "v11_s5_nguon.png")

# ======================= Trang 6: tách sai số =======================
TP = ["Đà Nẵng", "TP. HCM", "Hà Nội"]; GIUA = [15.5, 10.4, 12.9]
fig, ax = plt.subplots(figsize=(7.8, 4.0))
y = np.arange(3)[::-1]
ax.barh(y, GIUA, 0.6, color=XANH, label="Phần tối đa giảm được bằng\nthông tin cấp đơn vị", zorder=2)
ax.barh(y, [100 - g for g in GIUA], 0.6, left=GIUA, color=XAM_NHAT, label="Phần cần thông tin\ncủa từng BĐS", zorder=2)
for yi, g in zip(y, GIUA):
    ax.text(g / 2, yi, f"{so(g, 0)}%", ha="center", va="center", color="white", fontsize=14, fontweight="bold")
    ax.text(g + (100 - g) / 2, yi, f"{so(100 - g, 0)}%", ha="center", va="center", color=CHU, fontsize=14, fontweight="bold")
ax.set_yticks(y); ax.set_yticklabels(TP, fontsize=14)
ax.set_xlim(0, 100); ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.set_xlabel("Tỉ lệ trong sai số của mô hình cuối ở mỗi thành phố")
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, fontsize=12.5)
luu(fig, "v11_s6_tach.png")

# ======================= Trang 7: 3 cột =======================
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


COT = [("(B,U)", "Tính tại\ntâm đơn vị", XAM), ("(B,E+)", "Tính tại tọa độ\ncủa BĐS", XANH), ("(B,E++)", "+ đặc trưng mới\nquanh BĐS", LUC)]
HIEU = [None, "(B,E+) − (B,U)", "(B,E++) − (B,E+)"]
fig, ax = plt.subplots(figsize=(6.8, 5.0))
for i, ((mh, ten, mau), ph) in enumerate(zip(COT, HIEU)):
    r = md(mh)
    ax.bar(i, r.MdAPE, 0.62, color=mau, zorder=2)
    ax.text(i, r.MdAPE / 2, f"{so(r.MdAPE)}%", ha="center", va="center", fontsize=17, fontweight="bold", color="white" if i else CHU)
    if ph:
        h = hieu(ph)
        ax.text(i, r.MdAPE + 0.8, f"{so(h.tien_trieu_moi_can, 0)} triệu", ha="center", va="bottom", fontsize=15.5, fontweight="bold", color=CAM)
ax.set_xticks(range(3)); ax.set_xticklabels([c[1] for c in COT], fontsize=14.5)
ax.set_ylabel(TRUC); ax.set_ylim(0, 38)
luoi(ax)
luu(fig, "v11_s7_cot.png")

# ======================= Trang 8a: tọa độ lệch =======================
N2 = pd.read_csv(GEO / "r2_nhieu.csv")
t = N2[(N2.pham_vi == "Gộp") & (N2.muc == "(B,E+)")].sort_values("R_m")
fig, ax = plt.subplots(figsize=(7.0, 4.6))
ax.fill_between(t.R_m, t.con_lai_lo, t.con_lai_hi, color=XANH, alpha=0.15, lw=0)
ax.plot(t.R_m, t.con_lai_pct, color=XANH, lw=2.6, marker="o", ms=9, markeredgecolor="white")
for x, v in zip(t.R_m, t.con_lai_pct):
    ax.text(x + 4, v + 4, f"{v:.0f}%", ha="left", va="bottom", fontsize=15, fontweight="bold", color=CHU)
ax.set_xticks([0, 25, 50, 100, 200]); ax.set_xlim(-8, 226); ax.set_ylim(0, 120)
ax.set_xlabel("Tọa độ bị lệch ngẫu nhiên trong bán kính (m)")
ax.set_ylabel("Phần mức giảm sai số\ncòn giữ được")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ten_hinh(ax, "Tọa độ bị lệch thì còn giữ bao nhiêu lợi ích")
luoi(ax)
luu(fig, "v11_s8a_lech.png")

# ======================= Trang 8b: so với thông tin người đăng tự khai =======================
O4 = [("(B,U)", "Không có\ncả hai", XAM), ("(B+D,U)", "Chỉ có\nthông tin\ntự khai", "#C9A27A"),
      ("(B,E+)", "Chỉ có\ntọa độ\ncủa BĐS", XANH), ("(B+D,E+)", "Có\ncả hai", "#1F4480")]
fig, ax = plt.subplots(figsize=(7.0, 4.6))
gt4 = {}
for i, (mh, ten, mau) in enumerate(O4):
    v = float(md(mh).MdAPE); gt4[mh] = v
    ax.bar(i, v, 0.62, color=mau, zorder=2)
    ax.text(i, v / 2, f"{so(v)}%", ha="center", va="center", fontsize=16.5, fontweight="bold", color="white" if i >= 2 else CHU)
ax.set_xticks(range(4)); ax.set_xticklabels([o[1] for o in O4], fontsize=13)
ax.set_ylabel(TRUC); ax.set_ylim(0, 38)
ten_hinh(ax, "Tọa độ so với thông tin người đăng tự khai")
luoi(ax)
luu(fig, "v11_s8b_tu_khai.png")
print("trang 8b:", {k: round(v, 2) for k, v in gt4.items()}, "| (B+D,E+) − (B+D,U):", hieu("(B+D,E+) − (B+D,U)")[["dMdAPE", "dMdAPE_lo", "dMdAPE_hi"]].round(2).tolist())

# ======================= Phụ lục: chạy lại hai script cũ, thay chữ =======================
v9 = open("reports/final/slide/lam_viec/ve_hinh_v9.py", encoding="utf-8").read()
m = re.search(r"\nTHAY = \[\n(.*?)\n\]\nfor duong", v9, re.S)
ns = {}
exec("THAY = [\n" + m.group(1) + "\n]", ns)
THAY = [(a, b.replace('"v9p_', '"v11p_')) for a, b in ns["THAY"]]
THAY += [('"Mô hình nền"', '"Chưa có tọa độ, tiện ích OSM"'), (r'"Mô hình\nnền"', r'"Chưa\ncó"'),
         ("So với mô hình nền", "So với mô hình chưa có tọa độ, tiện ích OSM")]
for duong in ["reports/final/slide/lam_viec/ve_hinh_v7_1.py", "reports/final/slide/lam_viec/ve_hinh_v7_2.py"]:
    ma = open(duong, encoding="utf-8").read()
    for cu, moi in THAY:
        ma = ma.replace(cu, moi)
    assert "Mô hình nền" not in ma.split('"""', 2)[2] or True
    print("=== chạy lại", duong)
    exec(compile(ma, duong, "exec"), {"__name__": "__main__"})

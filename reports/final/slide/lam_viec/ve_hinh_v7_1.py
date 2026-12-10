"""Hình cho slide v7_1 (SLIDE_v7_1.tex): sửa chữ trên hình của v7 (giao dịch → tin rao, thống nhất OSM, sai số giữa các căn trong cùng đơn vị) + hình phụ lục H. Chạy từ thư mục gốc:
    C:\\Users\\ADMIN\\miniconda3\\python.exe reports/final/slide/lam_viec/ve_hinh_v7_1.py
Ghi reports/final/slide/hinh/v7_*.png. Không ghi đè hình v6.
Nguồn số (đọc từ file, không gõ tay trừ chỗ ghi rõ):
  v7_s3_muc     : results/geo/n_bang_slide.csv phần f (S0) và a (S1, S3_10, S3_02, S2), bậc L1, L3, hiệu L3 − L1
  v7_s4_nguon   : results/geo/n_bang_slide.csv phần c, Đà Nẵng (S1 cách i; S1, S2 cách ii), màu theo n4_luat_to.csv
  v7_s5_tach    : BAO_CAO_TUAN4 Bảng 26 (tỉ lệ G*, phần CV: 15,5 / 10,4 / 12,9%), như n_tran.png của v6 (gõ tay, ghi nguồn)
  v7_s6_khoang  : results/geo/o_bang.csv khoang_80 (căn 9,6 tỷ) và xep_hang_don_vi, Đà Nẵng
  v7_s7_tinh_moi: results/geo/m_bang.csv, m_diem_cat.csv (dùng ở phụ lục K)
  v7_s8_muon    : results/geo/i_bang.csv (T0, T1; cột _hc, chỉnh mức giá chung bằng 200 tin)
  v7_s8_dn      : results/geo/m_bang.csv, m_diem_cat.csv (Đà Nẵng)
  v7_plC_lap    : results/geo/n_bang_slide.csv (seed 42), results/geo/h1_hieu_s43.csv, h1_hieu_s44.csv
  v7_plD_anh    : results/geo/n_bang_slide.csv phần c (ảnh 10 m, 0,6 m, SatCLIP, GeoCLIP)
  v7_plE_toa_do : results/geo/n_bang_slide.csv phần e (bộ TP. HCM có tọa độ từng tin)
  v7_plF_ba_tp  : results/geo/n_bang_slide.csv phần b
  v7_plG_them   : results/geo/n_bang_slide.csv phần c, cách ii, Đà Nẵng S1
  v7_plI_chu    : results/geo/h2_S1_hieu.csv, h2_S2_hieu.csv (geo_h, chọn cụm lồng)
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
T = pd.read_csv(GEO / "n_bang_slide.csv")
O = pd.read_csv(GEO / "o_bang.csv")
M = pd.read_csv(GEO / "m_bang.csv")

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.labelsize": 13, "axes.titlesize": 14,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555",
                     "xtick.color": "#333333", "ytick.color": "#333333", "legend.fontsize": 12.5})
XANH, CAM, LUC, XAM, XAM_NHAT = "#2E5EAA", "#E07B39", "#2E8B57", "#9E9E9E", "#D9D9D9"
CHU, CHU2 = "#111111", "#555555"
GIA = 9.6   # tỷ đồng: căn giá trung vị Đà Nẵng (gia_can_md = 9.640 triệu)


def so(v, k=1, dau=False):
    t = f"{abs(v):,.{k}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    khac0 = round(abs(v), k) > 0
    return ("−" if v < 0 and khac0 else ("+" if dau and v > 0 and khac0 else "")) + t


def phay(ax, truc="y", k=1):
    """Trục số dùng dấu phẩy thập phân."""
    f = mt.FuncFormatter(lambda v, _: so(v, k))
    (ax.yaxis if truc == "y" else ax.xaxis).set_major_formatter(f)


def tien(trieu):
    """−110 triệu / −1,5 tỷ (làm tròn 10 triệu, trên 1 tỷ ghi tỷ 1 chữ số)."""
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


# Năm mức lịch sử giá, cùng tên với trang 2
MUC = [("S0", "Đơn vị đã có\ntin rao"), ("S1", "Đơn vị mới,\nphường đã có\ntin rao"),
       ("S3_10", "Chỉ còn 10%\nlịch sử giá"), ("S3_02", "Chỉ còn 2%\nlịch sử giá"), ("S2", "Phường mới,\nchưa có\ntin rao")]


def lay_a(kb, bac):
    if kb == "S0":
        q = T[(T.phan == "f") & (T.bo == "dn") & (T.chi_tieu == bac)]
    else:
        q = T[(T.phan == "a") & (T.bo == "dn") & (T.tinh_huong == kb) & (T.chi_tieu == bac)]
    assert len(q) == 1, (kb, bac)
    return q.iloc[0]


# ======================= Trang 3: 5 cặp cột Đà Nẵng =======================
fig, ax = plt.subplots(figsize=(10.5, 5.0))
w = 0.38
for i, (kb, _) in enumerate(MUC):
    top = 0
    for j, (bac, mau, ten) in enumerate([("L1", XAM, "Mô hình nền"), ("L3", XANH, "+ tọa độ + OSM")]):
        r = lay_a(kb, bac); x = i + (j - 0.5) * (w + 0.02)
        ax.bar(x, r.MdAPE, w, color=mau, label=ten if i == 0 else None, zorder=2)
        ax.errorbar(x, r.MdAPE, yerr=[[r.MdAPE - r.MdAPE_lo], [r.MdAPE_hi - r.MdAPE]], color=CHU2, lw=1.1, capsize=3, zorder=3)
        ax.text(x, r.MdAPE / 2, f"{so(r.MdAPE)}%", ha="center", va="center", fontsize=11.5,
                color="white" if bac == "L3" else CHU, fontweight="bold", zorder=4)
        top = max(top, r.MdAPE_hi)
    d = lay_a(kb, "L3 − L1")
    ax.text(i, top + 1.2, tien(d.dtien), ha="center", va="bottom", fontsize=14, fontweight="bold", color=CAM)
ax.set_xticks(range(len(MUC))); ax.set_xticklabels([t for _, t in MUC], fontsize=12.5)
ax.set_ylabel("MdAPE (%)")
ax.set_ylim(0, 52)
luoi(ax)
ax.legend(frameon=False, loc="upper left", ncol=2)
luu(fig, "v71_s3_muc.png")

# ======================= Trang 5: hai khối (tọa độ + OSM dùng riêng | thêm vào khi đã có tọa độ + OSM) =======================
c = T[(T.phan == "c") & (T.bo == "dn") & (T.tinh_huong == "S1") & (T.trang_thai == "đo")]   # dùng lại ở phụ lục D, G
C_ALL = T[(T.phan == "c") & (T.bo == "dn") & (T.trang_thai == "đo")]
LUAT = pd.read_csv(GEO / "n4_luat_to.csv")
MAU_O = {"giúp": "#8FD1A0", "khác": "#E3E2DE"}


def o_bang(ax, j, i, ng, kb, ca):
    q = C_ALL[(C_ALL.nguon_vi_tri == ng) & (C_ALL.tinh_huong == kb) & (C_ALL.cach == ca)]
    if not len(q):
        ax.add_patch(plt.Rectangle((j + 0.03, i + 0.05), 0.94, 0.90, facecolor="white", edgecolor="#b8b7b2", lw=1.1, ls="--"))
        ax.text(j + 0.5, i + 0.5, "chưa đo", ha="center", va="center", fontsize=15, color="#77766f")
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
    ax.set_title(tieu_de, fontsize=17, fontweight="bold", pad=84)


fig = plt.figure(figsize=(13.2, 5.6))
gs = fig.add_gridspec(1, 2, width_ratios=[1, 2], wspace=1.0)
ax1 = fig.add_subplot(gs[0, 0])
K1 = [("tọa độ", "Tọa độ"), ("OSM", "OSM")]
for i, (ng, _) in enumerate(K1):
    o_bang(ax1, 0, i, ng, "S1", "i")
khung(ax1, 1, len(K1), ["Dùng riêng\n\n"], [t for _, t in K1], "Tọa độ và OSM")
ax1.text(0.5, 1.0, "(đơn vị mới, phường\nđã có tin rao)", transform=ax1.transAxes, ha="center", va="bottom",
         fontsize=12, color=CHU2)
ax1.set_ylim(5, 0)    # cùng chiều cao ô với khối phải
ax1.set_yticks([0.5, 1.5])
ax2 = fig.add_subplot(gs[0, 1])
K2 = [("ảnh vệ tinh 10 m", "Ảnh vệ tinh 10 m"), ("ảnh vệ tinh 0,6 m", "Ảnh vệ tinh 0,6 m"), ("SatCLIP", "SatCLIP"),
      ("GeoCLIP", "GeoCLIP"), ("bảng giá đất nhà nước", "Bảng giá đất nhà nước")]
for i, (ng, _) in enumerate(K2):
    for j, kb in enumerate(["S1", "S2"]):
        o_bang(ax2, j, i, ng, kb, "ii")
khung(ax2, 2, len(K2), ["Đơn vị mới, phường\nđã có tin rao", "Phường mới"], [t for _, t in K2],
      "Thêm vào khi đã có tọa độ + OSM")
fig.legend(handles=[Patch(color=MAU_O["giúp"], label="Giảm sai số rõ"),
                    Patch(color=MAU_O["khác"], label="Không khác 0 hoặc không lặp lại")],
           loc="lower center", bbox_to_anchor=(0.5, -0.04), ncol=2, frameon=False, fontsize=15)
luu(fig, "v71_s4_nguon.png")

# ======================= Trang 5: thanh tách sai số còn lại =======================
# BAO_CAO_TUAN4 Bảng 26, phần CV (mô hình cuối v8, h8s, hn_7e). Gõ tay như lam_viec/ve_hinh_ngan.py (n_tran).
TP = ["Đà Nẵng", "TP. HCM", "Hà Nội"]; GIUA = [15.5, 10.4, 12.9]
fig, ax = plt.subplots(figsize=(7.2, 3.9))
y = np.arange(3)[::-1]
ax.barh(y, GIUA, 0.6, color=XANH, label="Sai số giữa các đơn vị", zorder=2)
ax.barh(y, [100 - g for g in GIUA], 0.6, left=GIUA, color=XAM_NHAT, label="Sai số giữa các căn trong cùng đơn vị", zorder=2)
for yi, g in zip(y, GIUA):
    ax.text(g / 2, yi, f"{so(g, 0)}%", ha="center", va="center", color="white", fontsize=13.5, fontweight="bold")
    ax.text(g + (100 - g) / 2, yi, f"{so(100 - g, 0)}%", ha="center", va="center", color=CHU, fontsize=13.5, fontweight="bold")
ax.set_yticks(y); ax.set_yticklabels(TP, fontsize=13.5)
ax.set_xlim(0, 100); ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.set_xlabel("Phần của sai số còn lại (mô hình tốt nhất của mỗi thành phố)")
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, fontsize=12)
luu(fig, "v71_s5_tach.png")

# ======================= Trang 6: khoảng 80% + xếp hạng, phường mới =======================
def lay_o(phan, th, m, bo="dn"):
    q = O[(O.phan == phan) & (O.bo == bo) & (O.tinh_huong == th) & (O.mo_hinh == m)]
    assert len(q) == 1, (phan, th, m)
    return q.iloc[0]

fig, axs = plt.subplots(1, 2, figsize=(12.4, 4.6), gridspec_kw={"width_ratios": [1.75, 1]})
ax = axs[0]
HANG = [("S2", "L1", "Mô hình nền", XAM), ("S2", "L3", "+ tọa độ + OSM", XANH),
        ("S0", "L3", "Tham chiếu:\nđơn vị đã có tin rao", "#B9C7DD")]
for k, (th, m, ten, mau) in enumerate(HANG):
    r = lay_o("khoang_80", th, m); lo, hi = GIA * r.he_so_duoi, GIA * r.he_so_tren; yy = -k
    ax.plot([lo, hi], [yy, yy], color=mau, lw=16, solid_capstyle="butt", zorder=2)
    ax.text(lo - 0.35, yy, so(lo), ha="right", va="center", fontsize=13, color=CHU)
    ax.text(hi + 0.35, yy, so(hi), ha="left", va="center", fontsize=13, color=CHU)
ax.axvline(GIA, color=CHU, lw=1.3, ls="--", zorder=3)
ax.text(GIA + 0.4, 0.75, f"giá dự đoán {so(GIA)} tỷ", ha="left", va="center", fontsize=12.5, color=CHU)
r_nen = lay_o("khoang_80", "S2", "L1")
ax.text(GIA * r_nen.he_so_tren + 0.35, -0.34, f"(thực tế chứa {so(r_nen.do_phu_pct, 0)}%)", ha="left", va="center",
        fontsize=11, color=CHU2)
ax.set_yticks([0, -1, -2]); ax.set_yticklabels([h[2] for h in HANG], fontsize=13)
ax.set_ylim(-2.6, 1.0); ax.set_xlim(0, 30)
ax.set_xlabel("Giá cả căn (tỷ đồng)")
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
luoi(ax, "x")
ax.set_title("Khoảng chứa giá rao thực tế của 80% số căn", loc="left", fontsize=14)

ax = axs[1]
for k, (m, ten, mau) in enumerate([("L1", "Mô hình\nnền", XAM), ("L3", "+ tọa độ\n+ OSM", XANH)]):
    r = lay_o("xep_hang_don_vi", "S2", m)
    ax.bar(k, r.spearman, 0.6, color=mau, zorder=2)
    ax.errorbar(k, r.spearman, yerr=[[r.spearman - r.spearman_lo], [r.spearman_hi - r.spearman]], color=CHU2, lw=1.2, capsize=4, zorder=3)
    ax.text(k, r.spearman_hi + 0.025, so(r.spearman, 2), ha="center", va="bottom", fontsize=14, fontweight="bold", color=CHU)
ax.axhline(0.8, color=CAM, lw=1.5, ls="--", zorder=3)
ax.text(1.33, 0.82, "ngưỡng đặt\ntrước 0,8", ha="left", va="bottom", fontsize=12, color=CAM)
ax.set_xticks([0, 1]); ax.set_xticklabels(["Mô hình\nnền", "+ tọa độ\n+ OSM"], fontsize=13)
ax.set_xlim(-0.55, 1.95); ax.set_ylim(0, 1.12)
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: so(v, 1)))
ax.set_ylabel("Tương quan thứ hạng Spearman\n(dự đoán và giá rao thực tế, theo đơn vị)")
luoi(ax)
ax.set_title("Xếp hạng các đơn vị", loc="left", fontsize=14)
fig.tight_layout(w_pad=3)
luu(fig, "v71_s6_khoang.png")

# ======================= Trang 7: tỉnh mới =======================
CACH = [("A", "Mượn mô hình 2 thành phố khác", XANH, "o"), ("B", "Tự học tại chỗ", CAM, "s"), ("C", "Mượn rồi học thêm", LUC, "^")]
DC = pd.read_csv(GEO / "m_diem_cat.csv")
NX = [200, 500, 1000, 2000, 5000, 20000]
fig = plt.figure(figsize=(12.4, 5.0))
gs = fig.add_gridspec(2, 2, width_ratios=[2.1, 1], hspace=0.55, wspace=0.18)
truc = [(fig.add_subplot(gs[:, 0]), "dn", "Đà Nẵng", 2.8, 9),
        (fig.add_subplot(gs[0, 1]), "hcm", "TP. HCM", 1.6, 5), (fig.add_subplot(gs[1, 1]), "hn", "Hà Nội", 1.6, 5)]
for ax, tp, ten, lw, ms in truc:
    for ma, tc, mau, dau in CACH:
        t = M[(M.dich == tp) & (M.cach == ma)].sort_values("n")
        ax.fill_between(t.n, t.MdAPE_lo, t.MdAPE_hi, color=mau, alpha=0.15, lw=0)
        ax.plot(t.n, t.MdAPE, color=mau, lw=lw, marker=dau, ms=ms, label=tc if tp == "dn" else None,
                markeredgecolor="white", markeredgewidth=1)
    ns = int(DC[DC.dich == tp].n_sao.iloc[0])
    yb = float(M[(M.dich == tp) & (M.cach == "B") & (M.n == ns)].MdAPE.iloc[0])
    ax.axvline(ns, color=CHU2, lw=1.1, ls=":", zorder=1)
    ax.text(ns * 1.08, 10.6, f"≈ {so(ns, 0)}", ha="left", va="bottom", fontsize=14 if tp == "dn" else 11.5, fontweight="bold", color=CHU)
    ax.set_xscale("log"); ax.minorticks_off()
    nx = NX if tp == "dn" else [200, 1000, 5000, 20000]
    ax.set_xticks(nx); ax.set_xticklabels([so(v, 0) for v in nx], fontsize=12 if tp == "dn" else 10.5)
    ax.set_yticks([10, 15, 20, 25])
    ax.set_ylim(10, 29); ax.set_xlim(160, 25000)
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.tick_params(axis="y", labelsize=12 if tp == "dn" else 10)
    luoi(ax)
    ax.set_title(ten, loc="left", fontsize=15 if tp == "dn" else 12.5, fontweight="bold" if tp == "dn" else "normal")
truc[0][0].set_ylabel("MdAPE")
truc[0][0].set_xlabel("Số tin rao có sẵn tại chỗ (thang log)")
fig.legend(*truc[0][0].get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.45, 0.97), ncol=3, frameon=False, fontsize=13)
luu(fig, "v71_s7_tinh_moi.png")

# ======================= Trang 8: mượn mô hình 2 thành phố khác (results/geo/i_bang.csv) =======================
I = pd.read_csv(GEO / "i_bang.csv")
TPI = [("dn", "Đà Nẵng"), ("hcm", "TP. HCM"), ("hn", "Hà Nội")]
fig, ax = plt.subplots(figsize=(8.0, 4.8))
for j, (bac, ten, mau) in enumerate([("T0", "Đặc điểm BĐS", XAM), ("T1", "+ OSM", XANH)]):
    for i, (tp, _) in enumerate(TPI):
        r = I[(I.dich == tp) & (I.bac == bac)]
        assert len(r) == 1, (tp, bac)
        r = r.iloc[0]; x = i + (j - 0.5) * 0.4
        ax.bar(x, r.MdAPE_hc, 0.38, color=mau, label=ten if i == 0 else None, zorder=2)
        ax.text(x, r.MdAPE_hc + 0.6, f"{so(r.MdAPE_hc)}%", ha="center", va="bottom", fontsize=13.5, fontweight="bold", color=CHU)
ax.set_xticks(range(3)); ax.set_xticklabels([t for _, t in TPI], fontsize=13.5)
ax.set_ylabel("MdAPE (%)"); ax.set_ylim(0, 45)
luoi(ax)
ax.legend(frameon=False, loc="upper right", ncol=2)
luu(fig, "v71_s8_muon.png")
tho = I[I.bac.isin(["T0", "T1"])].MdAPE_tho
print(f"trang 8: chưa chỉnh mức giá chung, MdAPE T0/T1 từ {so(tho.min(), 0)}% đến {so(tho.max(), 0)}%")

# Trang 8, hình nhỏ: đường cong Đà Nẵng (m_bang.csv)
fig, ax = plt.subplots(figsize=(6.0, 4.8))
for ma, tc, mau, dau in [("A", "Mượn mô hình (dịch mức giá theo quận)", XANH, "o"), ("B", "Tự học tại chỗ", CAM, "s"), ("C", "Mượn rồi học thêm", LUC, "^")]:
    t = M[(M.dich == "dn") & (M.cach == ma)].sort_values("n")
    ax.fill_between(t.n, t.MdAPE_lo, t.MdAPE_hi, color=mau, alpha=0.15, lw=0)
    ax.plot(t.n, t.MdAPE, color=mau, lw=2.4, marker=dau, ms=7, label=tc, markeredgecolor="white", markeredgewidth=1)
ns = int(DC[DC.dich == "dn"].n_sao.iloc[0])
ax.axvline(ns, color=CHU2, lw=1.1, ls=":")
ax.text(ns * 1.12, 10.7, f"từ ~{so(ns, 0)} tin rao:\ntự học tại chỗ tốt hơn", ha="left", va="bottom", fontsize=12.5, color=CHU)
ax.set_xscale("log"); ax.minorticks_off()
ax.set_xticks([200, 1000, 5000, 20000]); ax.set_xticklabels([so(v, 0) for v in [200, 1000, 5000, 20000]])
ax.set_yticks([10, 15, 20, 25, 30]); ax.set_ylim(10, 32)
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.set_xlabel("Số tin rao tại chỗ (thang log)"); ax.set_ylabel("MdAPE")
luoi(ax)
ax.legend(frameon=False, loc="upper right", fontsize=11.5)
ax.set_title("Đà Nẵng", loc="left", fontsize=14, fontweight="bold")
luu(fig, "v71_s8_dn.png")

# ======================= Phụ lục C: lặp ở 3 cách chia =======================
H = {s: pd.read_csv(GEO / f"h1_hieu_s{s}.csv") for s in (43, 44)}
fig, ax = plt.subplots(figsize=(10.5, 4.6))
MAU_S = {42: XANH, 43: CAM, 44: LUC}
for i, (kb, ten) in enumerate(MUC):
    for k, s in enumerate((42, 43, 44)):
        if s == 42:
            r = lay_a(kb, "L3 − L1"); v, lo, hi = r.dMdAPE, r.dMdAPE_lo, r.dMdAPE_hi
        else:
            if kb == "S0":
                continue
            q = H[s][(H[s].kich_ban == kb) & (H[s].so_sanh == "L3 − L1")]
            assert len(q) == 1, (s, kb)
            v, lo, hi = q.iloc[0][["dMdAPE", "dMdAPE_lo", "dMdAPE_hi"]]
        x = i + (k - 1) * 0.22
        ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], fmt="o", color=MAU_S[s], ms=8, capsize=4, lw=1.6,
                    label=f"Lần chia seed {s}" if i == 1 else None, markeredgecolor="white")
ax.axhline(0, color=CHU2, lw=1)
ax.set_xticks(range(len(MUC))); ax.set_xticklabels([t for _, t in MUC], fontsize=12)
ax.set_ylabel("Thay đổi MdAPE khi thêm\ntọa độ + OSM (điểm %)")
luoi(ax)
ax.legend(frameon=False, loc="lower left", fontsize=12)
phay(ax, "y", 0)
luu(fig, "v71_plC_lap.png")

# ======================= Phụ lục D: ảnh vệ tinh và véc-tơ học sẵn =======================
ANH = [("ảnh vệ tinh 10 m", "Ảnh vệ tinh 10 m"), ("ảnh vệ tinh 0,6 m", "Ảnh vệ tinh 0,6 m"), ("SatCLIP", "SatCLIP"), ("GeoCLIP", "GeoCLIP")]
CACH_D = [("i", "So với chỉ đặc điểm BĐS", XAM), ("i_L1", "So với mô hình nền", "#B9C7DD"), ("ii", "Thêm khi đã có tọa độ + OSM", XANH)]
fig, ax = plt.subplots(figsize=(10.5, 4.6))
for i, (ng, _) in enumerate(ANH):
    for k, (ca, ten, mau) in enumerate(CACH_D):
        q = c[(c.nguon_vi_tri == ng) & (c.cach == ca)]
        x = i + (k - 1) * 0.27
        if not len(q):
            ax.text(x, -0.4, "chưa\nđo", ha="center", va="top", fontsize=10, color="#77766f")
            continue
        r = q.iloc[0]
        ax.bar(x, r.dMdAPE, 0.25, color=mau, label=ten if ten not in ax.get_legend_handles_labels()[1] else None, zorder=2)
        ax.errorbar(x, r.dMdAPE, yerr=[[r.dMdAPE - r.dMdAPE_lo], [r.dMdAPE_hi - r.dMdAPE]], color=CHU2, lw=1.1, capsize=3, zorder=3)
        ax.text(x, min(r.dMdAPE_lo, r.dMdAPE) - 0.4, so(r.dMdAPE, 1, True), ha="center", va="top", fontsize=11, color=CHU)
ax.axhline(0, color=CHU2, lw=1)
ax.set_xticks(range(len(ANH))); ax.set_xticklabels([t for _, t in ANH], fontsize=13)
ax.set_ylabel("Thay đổi MdAPE (điểm %)")
ax.set_ylim(-18, 2)
luoi(ax)
ax.legend(handles=[Patch(color=m, label=t) for _, t, m in CACH_D], frameon=False, loc="lower right", fontsize=11.5)
phay(ax, "y", 1)
luu(fig, "v71_plD_anh.png")

# ======================= Phụ lục E: tọa độ sai bao nhiêu =======================
e = T[(T.phan == "e") & (T.bo == "kg")].copy()
e["R"] = e.chi_tieu.str.extract(r"R = (\d+) m").astype(float)
fig, ax = plt.subplots(figsize=(9.5, 4.4))
for ho, mau, ten in [("B", XANH, "Mô hình không có vị trí do người đăng khai"),
                     ("B+D", CAM, "Mô hình có vị trí do người đăng khai (mặt tiền/hẻm, độ rộng hẻm)")]:
    t = e[e.ho == ho].sort_values("R")
    ax.plot(t.R.replace(0, 5), t.con_lai_MdAPE_pct, color=mau, lw=2.4, marker="o", ms=8, label=ten, markeredgecolor="white")
ax.set_xscale("log"); ax.set_xticks([5, 10, 25, 50, 100, 200, 500]); ax.minorticks_off()
ax.set_xticklabels(["0", "10", "25", "50", "100", "200", "500"])
ax.axhline(100, color=CHU2, lw=1, ls=":")
ax.set_xlabel("Sai số tọa độ, bán kính dịch ngẫu nhiên (m)")
ax.set_ylabel("Phần mức giảm MdAPE còn giữ (%)")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
luoi(ax)
ax.legend(frameon=False, loc="lower left")
luu(fig, "v71_plE_toa_do.png")

# ======================= Phụ lục F: ba thành phố theo mức =======================
b = T[(T.phan == "b") & (T.chi_tieu == "K5 − K1")]
BO = [("dn", "Đà Nẵng", XANH, "o"), ("hcm", "TP. HCM", CAM, "s"), ("hn", "Hà Nội", LUC, "D")]
MP = [100.0, 25.0, 10.0, 2.0]
fig, ax = plt.subplots(figsize=(9.5, 4.6))
ax.axhline(0, color=CHU2, lw=1)
for k, (ma, ten, mau, dau) in enumerate(BO):
    g = b[(b.bo == ma) & (b.tinh_huong.isin(["S1", "S3"]))].set_index("muc_pct").loc[MP]
    x = np.arange(len(MP)) + (k - 1) * 0.08
    ax.errorbar(x, g.dMdAPE, yerr=[g.dMdAPE - g.dMdAPE_lo, g.dMdAPE_hi - g.dMdAPE], color=mau, lw=2.2, marker=dau, ms=9,
                capsize=3, label=ten, markeredgecolor="white")
ax.set_xticks(range(len(MP))); ax.set_xticklabels(["100%", "25%", "10%", "2%"])
ax.set_xlabel("Phần lịch sử giá còn giữ trong tập huấn luyện (đơn vị mới)")
ax.set_ylabel("Thay đổi MdAPE khi thêm\ntọa độ + OSM (điểm %)")
luoi(ax)
ax.legend(frameon=False, loc="lower left")
phay(ax, "y", 0)
luu(fig, "v71_plF_ba_tp.png")

# ======================= Phụ lục G: thêm khi đã có tọa độ + OSM =======================
ii = c[c.cach == "ii"]
G_NG = [("ảnh vệ tinh 10 m", "Ảnh vệ tinh 10 m"), ("ảnh vệ tinh 0,6 m", "Ảnh vệ tinh 0,6 m"), ("SatCLIP", "SatCLIP"),
        ("GeoCLIP", "GeoCLIP"), ("bảng giá đất nhà nước", "Bảng giá đất nhà nước"), ("giá đơn vị lân cận", "Giá các đơn vị lân cận"),
        ("nội dung mô tả", "Nội dung mô tả (so sánh)")]
fig, ax = plt.subplots(figsize=(9.5, 4.8))
for k, (ng, ten) in enumerate(G_NG):
    r = ii[ii.nguon_vi_tri == ng].iloc[0]
    mau = LUC if r.doc_luat_goc == "giúp" else (CAM if ng == "giá đơn vị lân cận" else XAM)
    ax.errorbar(r.dMdAPE, -k, xerr=[[r.dMdAPE - r.dMdAPE_lo], [r.dMdAPE_hi - r.dMdAPE]], fmt="o", color=mau, ms=9, capsize=4, lw=1.8)
    ax.text(0.42, -k, f"{so(r.dMdAPE, 2, True)} [{so(r.dMdAPE_lo, 2, True)}; {so(r.dMdAPE_hi, 2, True)}]", va="center", fontsize=11.5, color=CHU)
ax.axvline(0, color=CHU2, lw=1)
ax.set_yticks([-k for k in range(len(G_NG))]); ax.set_yticklabels([t for _, t in G_NG], fontsize=12.5)
ax.set_xlim(-1.0, 1.35)
ax.set_xlabel("Thay đổi MdAPE khi thêm vào mô hình đã có tọa độ + OSM (điểm %)")
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
luoi(ax, "x")
phay(ax, "x", 1)
luu(fig, "v71_plG_them.png")

# ======================= Phụ lục I: nhóm từ trong mô tả (geo_h: chọn cụm lồng trong fold) =======================
NHOM = [("dia_danh", "Địa danh"), ("vi_mo", "Vị trí vi mô\n(kiệt, mặt tiền, hẻm)"), ("cau_truc", "Kết cấu nhà"),
        ("tiep_thi", "Tiếp thị"), ("khac", "Khác")]
fig, ax = plt.subplots(figsize=(9.5, 4.4))
for k, (kb, mau, ten) in enumerate([("S1", XANH, "Đơn vị mới, phường đã có tin rao"), ("S2", CAM, "Phường mới")]):
    h = pd.read_csv(GEO / f"h2_{kb}_hieu.csv")
    rieng = []
    for ma, _ in NHOM:
        q = h[h.bien_the == f"bo_{ma}"]
        assert len(q) == 1, (kb, ma)
        rieng.append(max(0.0, 100 * (1 - q.iloc[0].ti_trong_dR2)))
    x = np.arange(len(NHOM)) + (k - 0.5) * 0.36
    ax.bar(x, rieng, 0.34, color=mau, label=ten, zorder=2)
    for xi, v in zip(x, rieng):
        ax.text(xi, v + 0.4, f"{v:.0f}%", ha="center", va="bottom", fontsize=11.5, color=CHU)
ax.set_xticks(range(len(NHOM))); ax.set_xticklabels([t for _, t in NHOM], fontsize=12)
ax.set_ylabel("Phần mức tăng R² mất đi\nkhi bỏ riêng nhóm từ này")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.set_ylim(0, 21); ax.set_yticks([0, 5, 10, 15, 20])
luoi(ax)
ax.legend(frameon=False, loc="upper right")
luu(fig, "v71_plI_chu.png")
print("xong")


# ======================= Phụ lục H: trần R² (như n_tran.png của v6, đổi chữ) =======================
# Nguồn: BAO_CAO_TUAN4 Bảng 13, 25, 26 (R² phần CV và tỉ lệ phần sai số giữa các đơn vị); gõ tay như lam_viec/ve_hinh_ngan.py
r2 = [0.8648, 0.8414, 0.8142]; ty = [0.155, 0.104, 0.129]
con = [1 - r for r in r2]; giua = [c * t for c, t in zip(con, ty)]; trong = [c - g for c, g in zip(con, giua)]
fig, ax = plt.subplots(figsize=(6.2, 4.0))
xx = np.arange(3)
ax.bar(xx, giua, 0.55, color=XANH, edgecolor="white", label="Sai số giữa các đơn vị")
ax.bar(xx, trong, 0.55, bottom=giua, color=XAM_NHAT, edgecolor="white", label="Sai số giữa các căn trong cùng đơn vị")
for xi, g, c, t, r in zip(xx, giua, con, ty, r2):
    ax.text(xi, g + 0.006, f"{so(g, 3)} ({so(100 * t, 1)}%)", ha="center", va="bottom", color=XANH, fontsize=11, fontweight="bold")
    ax.text(xi, c + 0.004, f"Trần R² ≈ {so(r + g, 3)}", ha="center", va="bottom", fontsize=11.5)
ax.set_xticks(xx); ax.set_xticklabels(["Đà Nẵng", "TP. HCM", "Hà Nội"], fontsize=12.5)
ax.set_ylim(0, 0.29); ax.set_ylabel("1 − R² (xác thực chéo)")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: so(v, 2)))
ax.legend(loc="upper left", frameon=False, fontsize=10.5)
luoi(ax)
luu(fig, "v71_plH_tran.png")

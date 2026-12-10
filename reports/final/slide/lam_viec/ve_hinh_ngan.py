"""Hình cho bản slide ngắn (SLIDE_TONG_KET_ngan_v3). Không ghi đè hình của bản chính.
Chạy từ thư mục slide: python3 lam_viec/ve_hinh_ngan.py  ->  hinh/n_*.png
Nguồn số:
  n_do_thua   : như m7 trong ve_hinh_slide.py (TT4 Bảng 4, seed rút 42)
  n_thay_doi  : như ve_hinh_m12.py (TT4 mục 2.4.3), bỏ hai bậc v7, v8
  n_ba_tp     : T4 Bảng 25 (mô hình cuối v8, h8s, hn_7e)
  n_can_ho    : results/w4/cc_chan_doan_d4_du_an.csv (32 dự án có >= 30 tin, phần CV)
  n_thang_sau : results/w4/tuong_lai/tuong_lai_v8_thang.csv (T_sạch, v8)
  n_tran      : T4 Bảng 13, Bảng 25, Bảng 26 (tỉ lệ phần giữa đơn vị G*, phần CV)
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

DAY = Path(__file__).resolve().parents[1]
GOC = Path(__file__).resolve().parents[4]
RA = DAY / "hinh"
XANH, CAM, XAM, XANH_NHAT = "#2E5EAA", "#E07B39", "#A3A3A3", "#9DB8E0"
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})
vn = lambda v, k=3, dau=False: (f"{v:+.{k}f}" if dau else f"{v:.{k}f}").replace("-", "−").replace(".", ",")
def luu(fig, ten):
    fig.savefig(RA / ten, dpi=200, bbox_inches="tight"); plt.close(fig); print("đã lưu", ten)

# ---------- n_do_thua
muc = ["100%", "50%", "25%", "10%", "5%", "2%"]
L0 = [0.445, 0.417, 0.353, 0.294, 0.240, 0.120]
K1 = [0.789, 0.769, 0.750, 0.687, 0.617, 0.418]
K5 = [0.835, 0.814, 0.793, 0.757, 0.693, 0.620]
vb = [0.047, None, 0.036, 0.048, 0.048, 0.043]
K1vb = [k + d if d is not None else None for k, d in zip(K1, vb)]
x = list(range(6))
fig, ax = plt.subplots(figsize=(8.2, 4.1))
ax.plot(x, K5, "-o", color=XANH, lw=2.2, label="Đặc điểm BĐS + mức giá khu vực + tọa độ, OSM, ảnh")
xs = [i for i, v in zip(x, K1vb) if v is not None]
ax.plot(xs, [v for v in K1vb if v is not None], "--s", color=CAM, lw=1.8, label="Đặc điểm BĐS + mức giá khu vực + mô tả")
ax.plot(x, K1, "-o", color="#7F7F7F", lw=2.2, label="Đặc điểm BĐS + mức giá khu vực")
ax.plot(x, L0, ":o", color="black", lw=1.5, label="Chỉ đặc điểm BĐS")
ax.annotate("", xy=(5, K5[5]), xytext=(5, K1[5]), arrowprops=dict(arrowstyle="<->", color=XANH, lw=1.6))
ax.text(5.1, (K5[5] + K1[5]) / 2, "+0,201", ha="left", va="center", color=XANH, fontsize=13, fontweight="bold")
ax.annotate("", xy=(0, K5[0]), xytext=(0, K1[0]), arrowprops=dict(arrowstyle="<->", color=XANH, lw=1.3))
ax.text(0.15, K1[0] - 0.05, "+0,046", ha="left", va="center", color=XANH, fontsize=12)
ax.set_xticks(x); ax.set_xticklabels(muc); ax.set_xlim(-0.3, 5.8)
ax.set_xlabel("Tỉ lệ đơn vị có tin rao trong tập huấn luyện")
ax.set_ylabel("R² (xác thực chéo)"); ax.set_ylim(0, 0.95)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: vn(v, 1)))
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, frameon=False, fontsize=10.5)
luu(fig, "n_do_thua.png")

# ---------- n_thay_doi
P = [("XGBoost thay LightGBM (so với v6)", -0.00142, -0.00279, -0.00017, "kem"),
     ("Thêm 39 cột OSM nhiều bán kính (so với v6)", -0.00011, -0.00212, 0.00178, "khong"),
     ("Sửa định nghĩa OSM, gộp hướng nhà (so với v7)", -0.00068, -0.00155, 0.00012, "khong"),
     ("Lọc bớt đặc trưng (so với v7)", -0.00294, -0.00614, -0.00102, "kem"),
     ("Ghép LightGBM, XGBoost, Ridge (so với v7)", 0.00008, -0.00070, 0.00071, "khong"),
     ("Thêm giá của 10 đơn vị lân cận (so với v7)", 0.00076, -0.00156, 0.00353, "khong"),
     ("Gộp 3 ý tốt nhất từ 50 ý thử nhanh (so với v8)", 0.00283, 0.00137, 0.00429, "khong")]
MAU = {"khong": XAM, "kem": CAM}
fig, ax = plt.subplots(figsize=(11, 4.0))
y = np.arange(len(P))[::-1]
for yi, (t, d, lo, hi, k) in zip(y, P):
    ax.barh(yi, d, height=0.6, color=MAU[k], edgecolor="white")
    ax.errorbar(d, yi, xerr=[[d - lo], [hi - d]], fmt="none", ecolor="#333333", capsize=3, lw=1)
    ax.text(max(hi, 0) + 0.0002, yi, vn(d, 4, True), va="center", fontsize=11)
ax.axvline(0, color="black", lw=0.8)
ax.axvline(0.005, color="#555555", lw=1, ls=(0, (5, 3)))
ax.text(0.0052, len(P) - 0.45, "ngưỡng giữ 0,005", ha="left", va="bottom", fontsize=11, color="#333333")
ax.set_yticks(y); ax.set_yticklabels([p[0] for p in P], fontsize=13)
ax.set_xlim(-0.0075, 0.0085); ax.set_ylim(-0.6, len(P) - 0.05)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: vn(v, 3)))
ax.set_xlabel("Mức thay đổi R² (vạch đen: khoảng tin cậy 95%)")
ax.grid(axis="x", color="#e6e5e0"); ax.set_axisbelow(True)
ax.legend(handles=[Patch(color=XAM, label="Không giữ"), Patch(color=CAM, label="Làm kém đi")],
          loc="upper left", frameon=False, fontsize=12)
luu(fig, "n_thay_doi.png")

# ---------- n_ba_tp
tp = ["Đà Nẵng", "TP. HCM", "Hà Nội"]
R2 = {"cv": [0.8648, 0.8414, 0.8142], "k": [0.8984, 0.8486, 0.8283]}
MD = {"cv": [12.84, 15.04, 14.82], "k": [11.17, 14.88, 14.52]}
fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.6))
xx = np.arange(3); w = 0.36
for ax, D, ten, k, ym in [(axs[0], R2, "R²", 3, 1.0), (axs[1], MD, "MdAPE (%)", 1, 18)]:
    for j, (tap, mau, nhan) in enumerate([("cv", XANH, "Xác thực chéo"), ("k", CAM, "Tập kiểm tra cuối")]):
        v = np.array(D[tap]); xp = xx + (j - 0.5) * w
        ax.bar(xp, v, w, color=mau, edgecolor="white", label=nhan)
        for xi, vi in zip(xp, v): ax.text(xi, vi + ym * 0.015, vn(vi, k), ha="center", va="bottom", fontsize=11.5)
    ax.set_xticks(xx); ax.set_xticklabels(tp, fontsize=12.5); ax.set_ylim(0, ym)
    ax.set_title(ten, loc="left", fontsize=13)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _, k=k: vn(v, 1 if k == 3 else 0)))
    ax.grid(axis="y", color="#e6e5e0"); ax.set_axisbelow(True)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=12, bbox_to_anchor=(0.5, 1.07))
fig.tight_layout()
luu(fig, "n_ba_tp.png")

# ---------- n_can_ho
d = pd.read_csv(GOC / "results/w4/cc_chan_doan_d4_du_an.csv")
d = d[d.n >= 30].sort_values("gm_tv", ascending=False).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(7.4, 3.5))
xx = np.arange(len(d))
ax.vlines(xx, d.gm_p10, d.gm_p90, color=XANH_NHAT, lw=5, label="10%–90% số tin của dự án")
ax.plot(xx, d.gm_tv, "o", color=XANH, ms=5, label="Trung vị của dự án")
ax.axhline(69, color=CAM, lw=1.2, ls="--", label="Trung vị toàn bộ chung cư (69)")
ax.set_yscale("log"); ax.set_yticks([20, 30, 50, 70, 100, 150, 200, 300])
ax.get_yaxis().set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}"))
ax.yaxis.set_minor_formatter(plt.NullFormatter())
ax.set_xticks([]); ax.set_xlabel(f"{len(d)} dự án lớn nhất (mỗi dự án ≥ 30 tin; tổng {d.n.sum():,} tin)".replace(",", "."))
ax.set_ylabel("Giá/m² (triệu đồng)")
ax.legend(loc="upper right", frameon=False, fontsize=10)
luu(fig, "n_can_ho.png")

# ---------- n_thang_sau
t = pd.read_csv(GOC / "results/w4/tuong_lai/tuong_lai_v8_thang.csv")
t = t[(t.mo_hinh == "v8") & t.tap.str.startswith("T_sạch")].reset_index(drop=True)
v = -t.MdPE.values; lo = -t.MdPE_hi.values; hi = -t.MdPE_lo.values
fig, ax = plt.subplots(figsize=(5.4, 3.5))
xx = np.arange(len(t))
ax.bar(xx, v, 0.55, color=XANH, edgecolor="white")
ax.errorbar(xx, v, yerr=[v - lo, hi - v], fmt="none", ecolor="#333333", capsize=4, lw=1)
for xi, vi, h_ in zip(xx, v, hi): ax.text(xi, h_ + 0.12, vn(vi, 1) + "%", ha="center", va="bottom", fontsize=12)
ax.set_xticks(xx); ax.set_xticklabels([f"{a}\nn = {n:,}".replace(",", ".") for a, n in zip(t.thang, t.n)], fontsize=11)
ax.set_ylim(0, 7); ax.set_ylabel("Mô hình đoán thấp hơn\ngiá rao (trung vị, %)")
ax.set_xlabel("Tháng đăng")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}"))
ax.grid(axis="y", color="#e6e5e0"); ax.set_axisbelow(True)
luu(fig, "n_thang_sau.png")

# ---------- n_tran
r2 = [0.8648, 0.8414, 0.8142]; ty = [0.155, 0.104, 0.129]
con = [1 - r for r in r2]; giua = [c * s for c, s in zip(con, ty)]; trong = [c - g for c, g in zip(con, giua)]
fig, ax = plt.subplots(figsize=(6.2, 4.0))
xx = np.arange(3)
ax.bar(xx, giua, 0.55, color=XANH, edgecolor="white", label="Sai số giữa các đơn vị")
ax.bar(xx, trong, 0.55, bottom=giua, color="#D9D9D9", edgecolor="white", label="Sai số trong đơn vị")
for xi, g, c, s, r in zip(xx, giua, con, ty, r2):
    ax.text(xi, g + 0.006, f"{vn(g, 3)} ({vn(100 * s, 1)}%)", ha="center", va="bottom", color=XANH, fontsize=11, fontweight="bold")
    ax.text(xi, c + 0.004, f"Trần R² ≈ {vn(r + g, 3)}", ha="center", va="bottom", fontsize=11.5)
ax.set_xticks(xx); ax.set_xticklabels(tp, fontsize=12.5)
ax.set_ylim(0, 0.29); ax.set_ylabel("1 − R² (xác thực chéo)")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: vn(v, 2)))
ax.legend(loc="upper left", frameon=False, fontsize=10.5)
ax.grid(axis="y", color="#e6e5e0"); ax.set_axisbelow(True)
luu(fig, "n_tran.png")

# ---------- n_vi_tri: MdAPE theo cấp vị trí (lam_viec/mdape_vi_tri.csv, tính 03/12 bằng tinh_mdape_vi_tri.py)
M = pd.read_csv(DAY / "lam_viec/mdape_vi_tri.csv")
tren = M.iloc[:4]; duoi = M.iloc[4:6]
fig, axs = plt.subplots(2, 1, figsize=(9.2, 4.9), gridspec_kw=dict(height_ratios=[4, 2.1], hspace=0.65), sharex=True)
for ax, D, ten, nhan, mau in [
        (axs[0], tren, "Hồi quy tuyến tính", ["Diện tích, loại hình", "+ quận", "+ phường", "+ đơn vị"],
         ["#BDBDBD", "#9DB8E0", "#5B83C4", XANH]),
        (axs[1], duoi, "LightGBM (đơn vị chưa có tin trong tập huấn luyện)", ["Không dùng thông tin vị trí", "Thêm mọi thông tin vị trí"], ["#BDBDBD", XANH])]:
    yy = np.arange(len(D))[::-1]
    ax.barh(yy, D.MdAPE, height=0.62, color=mau)
    for yi, v, r in zip(yy, D.MdAPE, D.R2_loo):
        ax.text(v + 0.6, yi, f"{vn(v, 1)}%", va="center", fontsize=12.5, fontweight="bold")
        ax.text(v + 6.2, yi, f"(R² = {vn(r, 3)})", va="center", fontsize=10.5, color="#666666")
    ax.set_yticks(yy); ax.set_yticklabels(nhan, fontsize=12)
    ax.set_title(ten, loc="left", fontsize=12.5, fontweight="bold")
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
axs[1].set_xlim(0, 55); axs[1].set_xlabel("MdAPE (%)")
axs[1].xaxis.set_tick_params(labelbottom=True)
luu(fig, "n_vi_tri.png")

# ---------- n_ket_qua: tập kiểm tra cuối, trước/sau khi thêm giá ước tính từ mô tả (T4 Bảng 25)
tp = ["Đà Nẵng", "TP. HCM", "Hà Nội"]
MD = {"truoc": [11.67, 16.62, 17.55], "sau": [11.17, 14.88, 14.52]}
R2 = {"truoc": [0.8799, 0.8056, 0.7661], "sau": [0.8984, 0.8486, 0.8283]}
fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.6))
xx = np.arange(3); w = 0.36
for ax, D, ten, k, ym in [(axs[0], MD, "MdAPE trên tập kiểm tra cuối (%)", 1, 21), (axs[1], R2, "R² trên tập kiểm tra cuối", 3, 1.0)]:
    for j, (tap, mau, nhan) in enumerate([("truoc", "#BDBDBD", "Trước khi thêm giá ước tính từ mô tả"), ("sau", XANH, "Mô hình cuối")]):
        v = np.array(D[tap]); xp = xx + (j - 0.5) * w
        ax.bar(xp, v, w, color=mau, edgecolor="white", label=nhan)
        for xi, vi in zip(xp, v): ax.text(xi, vi + ym * 0.015, vn(vi, k), ha="center", va="bottom", fontsize=11.5,
                                          fontweight="bold" if tap == "sau" else "normal")
    ax.set_xticks(xx); ax.set_xticklabels(tp, fontsize=12.5); ax.set_ylim(0, ym)
    ax.set_title(ten, loc="left", fontsize=13)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _, k=k: vn(v, 1 if k == 3 else 0)))
    ax.grid(axis="y", color="#e6e5e0"); ax.set_axisbelow(True)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=12, bbox_to_anchor=(0.5, 1.07))
fig.tight_layout()
luu(fig, "n_ket_qua.png")

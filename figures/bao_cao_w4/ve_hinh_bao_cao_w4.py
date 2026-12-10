# Hình cho báo cáo tóm tắt (tuần 4 → tuần 6). CHỈ ĐỌC csv kết quả, không học mô hình, không đọc tập khóa thô.
# Chạy từ thư mục gốc: python figures/bao_cao_w4/ve_hinh_bao_cao_w4.py → figures/bao_cao_w4/H*.png (200 dpi)
# Phông Times New Roman (không có thì DejaVu Serif). Số thập phân dùng dấu phẩy.
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(".").resolve()
OUT = ROOT / "figures/bao_cao_w4"; OUT.mkdir(parents=True, exist_ok=True)
co_times = any(f.name == "Times New Roman" for f in font_manager.fontManager.ttflist)
plt.rcParams.update({
    "font.family": "Times New Roman" if co_times else "DejaVu Serif",
    "font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11, "legend.fontsize": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#52514e", "axes.labelcolor": "#0b0b0b", "xtick.color": "#52514e", "ytick.color": "#52514e",
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 200,
})
print("Phông:", plt.rcParams["font.family"])
# bảng màu phân loại (thứ tự cố định): xanh, cam, xanh ngọc, vàng; chữ dùng màu mực, không dùng màu chuỗi
C1, C2, C3, C4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
MUC, PHU, LUOI = "#0b0b0b", "#52514e", "#e6e5e0"

def vn(v, k=2, dau=False):
    s = f"{v:+.{k}f}" if dau else f"{v:.{k}f}"
    return s.replace("-", "−").replace(".", ",")
def fmt_truc(k):
    return FuncFormatter(lambda v, _: vn(v, k))
def luoi(ax, truc="y"):
    ax.grid(axis=truc, color=LUOI, lw=0.8); ax.set_axisbelow(True)
def luu(fig, ten):
    fig.savefig(OUT / ten, dpi=200, bbox_inches="tight"); plt.close(fig); print("Đã lưu", OUT / ten)

SO = []   # số đã vẽ, ghi ra so_da_ve.md để đối chiếu

# ====================== H1. Bậc thang Đà Nẵng: CV và tập khóa ======================
ck = pd.read_csv(ROOT / "results/w4/tap_khoa/cv_canh_khoa.csv")
dn = ck[(ck.tap == "nhà đất") & ck.nhom.isna()].set_index("mo_hinh")
BAC = ["v1", "v3", "v6", "v7", "v8"]
NHAN_BAC = {"v1": "v1\ncột gốc, mức\ngiá khu vực,\ntháng", "v3": "v3\n+ đọc từ\nmô tả, tọa độ",
            "v6": "v6\n+ OSM,\ntham số chỉnh", "v7": "v7\n+ vector\nmô tả", "v8": "v8\n+ TF-IDF, cột\nđiều chế"}
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
x = np.arange(len(BAC)); dx = 0.13
for ax, cs, ten, k in [(axs[0], "R2", "R²", 3), (axs[1], "MdAPE", "MdAPE (%)", 1)]:
    for j, (tap, mau, nhan, mk) in enumerate([("cv", C1, "Kiểm định chéo (CV)", "o"), ("khoa", C2, "Tập khóa", "s")]):
        v = dn.loc[BAC, f"{cs}_{tap}"].values; lo = dn.loc[BAC, f"{cs}_lo_{tap}"].values; hi = dn.loc[BAC, f"{cs}_hi_{tap}"].values
        xx = x + (j - 0.5) * 2 * dx
        ax.plot(xx, v, "-", color=mau, lw=1.2, alpha=0.6)
        ax.errorbar(xx, v, yerr=[v - lo, hi - v], fmt=mk, color=mau, ms=7, lw=1.6, capsize=3,
                    mec="white", mew=1.2, label=nhan, zorder=3)
        for xi, vi, b in zip(xx, v, BAC):
            if b in ("v1", "v8"):
                ax.annotate(vn(vi, k), (xi, vi), xytext=(-20 if j == 0 else 6, 0), textcoords="offset points",
                            ha="right" if j == 0 else "left", va="center", fontsize=9.5, color=MUC)
        for b, vi, l, h in zip(BAC, v, lo, hi):
            SO.append(("H1", f"{b} {nhan}", ten, f"{vn(vi, 4)} [{vn(l, 4)}; {vn(h, 4)}]"))
    ax.set_xticks(x); ax.set_xticklabels([NHAN_BAC[b] for b in BAC], fontsize=9.5)
    ax.set_xlim(-0.8, len(BAC) - 0.4); ax.yaxis.set_major_formatter(fmt_truc(2 if cs == "R2" else 0)); luoi(ax)
axs[0].set_ylabel("R² (thang ln giá/m²)"); axs[0].set_title("(a) R², càng cao càng tốt", loc="left")
axs[1].set_ylabel("MdAPE, sai số tuyệt đối trung vị (% giá/m²)"); axs[1].set_title("(b) MdAPE, càng thấp càng tốt", loc="left")
axs[0].legend(loc="lower right", frameon=False)
fig.suptitle("Bậc thang mô hình nhà đất Đà Nẵng: kiểm định chéo và tập khóa", x=0.01, ha="left", fontsize=13)
fig.text(0.01, -0.03, f"n CV = {int(dn.loc['v8', 'n_cv']):,} tin; n tập khóa = {int(dn.loc['v8', 'n_khoa']):,} tin. "
         "Vạch: KTC 95% bootstrap 1.000 lần theo nhóm đơn vị (đường × phường).".replace(",", "."),
         ha="left", fontsize=9.5, color=PHU)
fig.tight_layout(); luu(fig, "H1_bac_thang_da_nang.png")

# ====================== H2. Ba thành phố: nền → cuối có văn bản ======================
hcm_t = pd.read_csv(ROOT / "results/w4/hcm_thang.csv")
h2p = hcm_t[(hcm_t.kich_ban == "fold_don_vi_s42") & (hcm_t.bac == "h2p")].iloc[0]
def lay(tap, mh):
    r = ck[(ck.tap == tap) & ck.nhom.isna() & (ck.mo_hinh == mh)].iloc[0]
    return dict(cv=(r.R2_cv, r.R2_lo_cv, r.R2_hi_cv), khoa=(r.R2_khoa, r.R2_lo_khoa, r.R2_hi_khoa))
TP = [("Đà Nẵng", "v6", "v8", lay("nhà đất", "v6"), lay("nhà đất", "v8")),
      ("TP. HCM", "h2p", "h8s", dict(cv=(h2p.R2, h2p.R2_lo, h2p.R2_hi), khoa=None), lay("TP. HCM", "h8s")),
      ("Hà Nội", "hn_nen", "hn_7e", lay("Hà Nội", "hn_nen"), lay("Hà Nội", "hn_7e"))]
fig, axs = plt.subplots(1, 3, figsize=(11, 4.4), sharey=True)
for ax, (tp, m0, m1, a, b) in zip(axs, TP):
    for j, (tap, mau, nhan, mk) in enumerate([("cv", C1, "Kiểm định chéo (CV)", "o"), ("khoa", C2, "Tập khóa", "s")]):
        xs, vs = [], []
        for i, (mh, d) in enumerate([(m0, a), (m1, b)]):
            xi = i + (j - 0.5) * 0.24
            if d[tap] is None:
                ax.text(xi, 0.725, "chưa chấm\ntập khóa", ha="center", va="bottom", fontsize=8.5, color=PHU, style="italic")
                SO.append(("H2", f"{tp} {mh} {nhan}", "R²", "không có (h2p không chấm trên tập khóa)"))
                continue
            v, lo, hi = d[tap]
            ax.errorbar(xi, v, yerr=[[v - lo], [hi - v]], fmt=mk, color=mau, ms=7, lw=1.6, capsize=3, mec="white", mew=1.2,
                        label=nhan if (tp == "Đà Nẵng" and i == 0) else None, zorder=3)
            ax.annotate(vn(v, 3), (xi, v), xytext=(-8 if j == 0 else 8, 0), textcoords="offset points",
                        ha="right" if j == 0 else "left", va="center", fontsize=9, color=MUC)
            xs.append(xi); vs.append(v)
            SO.append(("H2", f"{tp} {mh} {nhan}", "R²", f"{vn(v, 4)} [{vn(lo, 4)}; {vn(hi, 4)}]"))
        if len(xs) == 2:
            ax.plot(xs, vs, "-", color=mau, lw=1.2, alpha=0.6)
    ax.set_xticks([0, 1]); ax.set_xticklabels([f"{m0}\nnền", f"{m1}\ncuối, có văn bản"])
    ax.set_xlim(-0.6, 1.6); ax.set_title(tp, loc="left"); luoi(ax)
axs[0].set_ylim(0.72, 0.92); axs[0].yaxis.set_major_locator(MultipleLocator(0.05)); axs[0].yaxis.set_major_formatter(fmt_truc(2)); axs[0].set_ylabel("R² (thang ln giá/m²)")
axs[0].legend(loc="upper left", frameon=False, fontsize=9.5)
fig.suptitle("Ba thành phố: mô hình nền so với mô hình cuối có văn bản mô tả", x=0.01, ha="left", fontsize=13)
fig.text(0.01, -0.12, "Lưu ý: mô hình nền của Đà Nẵng (v6) đã có tọa độ và OSM; mô hình nền của TP. HCM (h2p)\n"
         "và Hà Nội (hn_nen) không có, nên mức tăng do văn bản không so trực tiếp giữa các thành phố.\n"
         "Vạch: KTC 95% bootstrap 1.000 lần theo nhóm đơn vị.",
         ha="left", fontsize=9.5, color=PHU)
fig.tight_layout(); luu(fig, "H2_ba_thanh_pho.png")

# ====================== H3. Shapley 4 dạng vị trí ======================
sh = pd.read_csv(ROOT / "results/w4/shapley/shapley_vi_tri.csv")
DANG = [("K1", "Mức giá khu vực", C1), ("K2", "Tọa độ", C2), ("K3", "OSM", C3), ("K4", "Ảnh vệ tinh", C4)]
KB = [("fold_don_vi_s42", "Kịch bản chính\n(đoạn đường chưa thấy)"), ("fold_phuong", "Phường chưa thấy")]
fig, ax = plt.subplots(figsize=(11, 3.6)); AM = {}
for i, (kb, nkb) in enumerate(KB):
    d = sh[sh.kich_ban == kb]; tong = d[d.ten == "tổng vị trí v(K1234)"].iloc[0]
    trai, phai = 0.0, 0.0
    for ma, ten, mau in DANG:
        r = d[d.dang == ma].iloc[0]; w = r.ti_le_pct
        SO.append(("H3", f"{nkb.splitlines()[0]} {ten}", "% Shapley",
                   f"{vn(w, 1)}% [{vn(r.ti_le_lo, 1)}; {vn(r.ti_le_hi, 1)}]; Shapley {vn(r.shapley, 4, True)} R²"))
        if w >= 0:
            ax.barh(i, w, left=phai, color=mau, height=0.55, edgecolor="white", lw=2, label=ten if i == 0 else None)
            ax.text(phai + w / 2, i, f"{vn(w, 1)}%\n[{vn(r.ti_le_lo, 1)}; {vn(r.ti_le_hi, 1)}]", ha="center", va="center",
                    fontsize=9, color=MUC)
            phai += w
        else:
            ax.barh(i, w, left=trai, color=mau, height=0.55, edgecolor="white", lw=2)
            AM[i] = f"{ten.lower()}: {vn(w, 1)}% [{vn(r.ti_le_lo, 1)}; {vn(r.ti_le_hi, 1)}]"
            trai += w
    ax.text(101.5, i, f"tổng vị trí\n{vn(tong.shapley, 3, True)} R²\n[{vn(tong.shapley_lo, 3, True)}; {vn(tong.shapley_hi, 3, True)}]",
            ha="left", va="center", fontsize=9, color=PHU)
    SO.append(("H3", f"{nkb.splitlines()[0]} tổng vị trí", "ΔR²", f"{vn(tong.shapley, 4, True)} [{vn(tong.shapley_lo, 4, True)}; {vn(tong.shapley_hi, 4, True)}]"))
ax.set_yticks([0, 1]); ax.set_yticklabels([k[1] + (f"\n(phần âm ở trái số 0,\n{AM[i]})" if i in AM else "") for i, k in enumerate(KB)])
ax.invert_yaxis()
ax.set_xlim(-3, 114); ax.set_xticks(range(0, 101, 20)); ax.axvline(0, color=PHU, lw=0.8)
ax.set_xlabel("Phần trong tổng đóng góp của vị trí (%), giá trị Shapley; ngoặc vuông: KTC 95%")
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.legend(ncol=4, loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False)
fig.suptitle("Chia đóng góp của bốn dạng vị trí bằng giá trị Shapley (nhà đất Đà Nẵng)", x=0.01, y=1.0, ha="left", fontsize=13)
fig.text(0.01, -0.06, "Shapley: trung bình mức tăng R² của một dạng khi thêm vào mọi tổ hợp các dạng còn lại (16 tổ hợp, mô hình cấu hình rẻ).\n"
         "Khi phường chưa thấy, mức giá khu vực gần như không còn đóng góp.",
         ha="left", fontsize=9.5, color=PHU)
fig.tight_layout(); luu(fig, "H3_shapley_vi_tri.png")

# ====================== H4. Văn bản giảm sai số ở đâu (7e − v7) ======================
pr = {"chính": pd.read_csv(ROOT / "results/w4/7e_phan_ra_hieu.csv").iloc[0],
      "ngẫu nhiên": pd.read_csv(ROOT / "results/w4/7e_ngau_nhien_phan_ra_hieu.csv").iloc[0]}
NHOM = [("chính", "Kịch bản chính\n(đoạn đường chưa thấy)"), ("ngẫu nhiên", "Chia ngẫu nhiên\n(đoạn đường đã thấy)")]
fig, ax = plt.subplots(figsize=(8.5, 4.6))
w = 0.34
for i, (k, nk) in enumerate(NHOM):
    r = pr[k]; tong = -(r.d_giua + r.d_trong)
    for j, (cs, ten, mau) in enumerate([("giua", "Phần giữa các đoạn đường", C1), ("trong", "Phần trong cùng đoạn đường", C2)]):
        v = -r[f"d_{cs}"]; lo = -r[f"d_{cs}_hi"]; hi = -r[f"d_{cs}_lo"]
        xi = i + (j - 0.5) * w
        ax.bar(xi, v, width=w - 0.02, color=mau, edgecolor="white", lw=2, label=ten if i == 0 else None)
        ax.errorbar(xi, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=MUC, lw=1.2, capsize=3)
        ax.text(xi, hi + 0.0004, f"{vn(v, 4)}\n({vn(100 * v / tong, 0)}%)", ha="center", va="bottom", fontsize=9, color=MUC)
        SO.append(("H4", f"{nk.splitlines()[0]} {ten}", "mức giảm 1 − R²", f"{vn(v, 4)} [{vn(lo, 4)}; {vn(hi, 4)}]; {vn(100 * v / tong, 1)}% tổng giảm"))
    SO.append(("H4", f"{nk.splitlines()[0]} tổng", "mức giảm 1 − R²", vn(tong, 4)))
ax.set_xticks([0, 1]); ax.set_xticklabels([n for _, n in NHOM]); ax.set_xlim(-0.6, 1.6)
ax.set_ylim(0, 0.0185); ax.yaxis.set_major_locator(MultipleLocator(0.004)); ax.yaxis.set_major_formatter(fmt_truc(3)); luoi(ax)
ax.set_ylabel("Mức giảm sai số chưa giải thích\n(phần phương sai ln giá/m², cùng đơn vị với R²)")
ax.legend(loc="upper right", frameon=False)
ax.set_title("Thêm văn bản (TF-IDF + cột điều chế, v7 → v8) giảm sai số ở đâu", loc="left", fontsize=13)
fig.text(0.01, -0.05, "Phần giữa: sai số chung của cả đoạn đường (mức giá của đơn vị đoán sai). Phần trong: chênh lệch giữa các tin trên cùng đoạn đường.\n"
         "Vạch: KTC 95% bootstrap theo nhóm đơn vị; trong ngoặc: tỉ lệ trong tổng mức giảm.", ha="left", fontsize=9.5, color=PHU)
fig.tight_layout(); luu(fig, "H4_van_ban_giam_sai_so.png")

# ====================== H5. Tin tương lai: MdPE theo tháng ======================
tl = pd.read_csv(ROOT / "results/w4/tuong_lai/tuong_lai_v8_thang.csv")
tl = tl[tl.tap.str.startswith("T_sạch")]
THANG = ["01/2026", "02/2026", "03/2026"]
fig, ax = plt.subplots(figsize=(8.5, 4.6))
for j, (mh, mau, mk) in enumerate([("v6", C1, "o"), ("v7", C2, "s"), ("v8", C3, "D")]):
    d = tl[tl.mo_hinh == mh].set_index("thang").loc[THANG]
    xx = np.arange(3) + (j - 1) * 0.12
    ax.plot(xx, d.MdPE, "-", color=mau, lw=1.4, alpha=0.7)
    ax.errorbar(xx, d.MdPE, yerr=[d.MdPE - d.MdPE_lo, d.MdPE_hi - d.MdPE], fmt=mk, color=mau, ms=7, lw=1.6, capsize=3,
                mec="white", mew=1.2, label=mh, zorder=3)
    for t, r in d.iterrows():
        SO.append(("H5", f"{t} {mh} (n {int(r.n):,})".replace(",", "."), "MdPE %", f"{vn(r.MdPE, 2)} [{vn(r.MdPE_lo, 2)}; {vn(r.MdPE_hi, 2)}]"))
    ax.text(2.3, {"v6": -4.68, "v8": -5.08, "v7": -5.48}[mh], f"{mh}: {vn(d.MdPE.iloc[-1], 1)}%", ha="left", va="center",
            fontsize=9.5, color=MUC)
n_th = tl[tl.mo_hinh == "v8"].set_index("thang").loc[THANG, "n"]
ax.set_xticks(range(3)); ax.set_xticklabels([f"{t}\nn = {int(n):,}".replace(",", ".") for t, n in zip(THANG, n_th)])
ax.axhline(0, color=PHU, lw=0.9); ax.set_xlim(-0.4, 2.7); ax.set_ylim(-6.5, 0.5)
ax.yaxis.set_major_formatter(fmt_truc(0)); luoi(ax)
ax.set_ylabel("MdPE, sai số có dấu trung vị (%)\nâm = đoán thấp hơn giá rao")
ax.set_xlabel("Tháng đăng của tin kiểm tra (mô hình học trên tin đăng đến 12/2025)")
ax.legend(loc="lower left", frameon=False, ncol=3)
ax.set_title("Tin tương lai: mô hình đoán thấp dần theo thời gian (nhà đất Đà Nẵng)", loc="left", fontsize=13)
fig.text(0.01, -0.06, "Tin kiểm tra đã bỏ 272 tin có bản đăng lại cùng tài sản trong phần học. Vạch: KTC 95% bootstrap.",
         ha="left", fontsize=9.5, color=PHU)
fig.tight_layout(); luu(fig, "H5_tin_tuong_lai.png")

# ====================== H6. Đường cong độ thưa (vẽ lại hình figures/fig_w6_thua_duong_cong.png, đổi phông) ======================
# Mức 100%: results/w4/w4_2a.csv (kịch bản chính); mức 50%..2% và K5 − K1 mọi mức: results/w4/thua/duong_cong_thua.csv
dc = pd.read_csv(ROOT / "results/w4/thua/duong_cong_thua.csv")
a2 = pd.read_csv(ROOT / "results/w4/w4_2a.csv"); a2 = a2[a2.kich_ban == "fold_don_vi_s42"].set_index("ma")
tb = pd.read_csv(ROOT / "results/w4/thua/chi_so_tung_bac.csv")
muc = pd.read_csv(ROOT / "results/w4/thua/muc.csv"); muc = muc[muc.seed == 42].set_index("muc")
MUCS = [1.0, 0.5, 0.25, 0.1, 0.05, 0.02]
# kiểm: điểm ở 100% của w4_2a khớp chi_so_tung_bac (cùng lần chạy)
t1 = tb[tb.muc == 1.0].set_index("bac").R2
for k in ["K1", "K2", "K3", "K4", "K5"]:
    assert abs((t1[k] - t1["L0"]) - a2.loc[k, "dR2"]) < 1e-9, k
def diem(phep, p):
    r = dc[dc.phep == f"{phep} @ {p:.0%}"].iloc[0]; return r.dR2, r.lo, r.hi
# giữ nguyên màu, nhãn, cỡ hình của bản gốc (src/w4/duong_cong_thua.py); chỉ đổi phông
MAU6 = {"K1": "#2a6fdb", "K2": "#e07b00", "K3": "#1a9e5c", "K4": "#c43c8a", "K5": "#5b5b5b", "K5K1": "#000000"}
NHAN6 = {"K1": "Mức giá khu vực", "K2": "Tọa độ", "K3": "OSM", "K4": "Ảnh vệ tinh", "K5": "Cả năm dạng vị trí"}
with plt.rc_context({"axes.spines.top": True, "axes.spines.right": True, "axes.edgecolor": "black",
                     "xtick.color": "black", "ytick.color": "black", "font.size": 10}):
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    xs = [p * 100 for p in MUCS]
    for k in ["K1", "K2", "K3", "K4", "K5"]:
        v, lo, hi = zip(*[(a2.loc[k, "dR2"], a2.loc[k, "lo"], a2.loc[k, "hi"]) if p == 1.0 else diem(f"{k} − L0", p) for p in MUCS])
        ax.plot(xs, v, "-o", color=MAU6[k], lw=2, ms=5, label=NHAN6[k]); ax.fill_between(xs, lo, hi, color=MAU6[k], alpha=0.12, lw=0)
    v, lo, hi = zip(*[diem("K5 − K1", p) for p in MUCS])
    ax.plot(xs, v, "--s", color=MAU6["K5K1"], lw=2, ms=5, label="Tọa độ, OSM, ảnh, cờ thêm vào mức giá khu vực")
    ax.fill_between(xs, lo, hi, color=MAU6["K5K1"], alpha=0.10, lw=0)
    for p, vi, l, h in zip(MUCS, v, lo, hi):
        SO.append(("H6", f"K5 − K1 @ {p:.0%}", "ΔR²", f"{vn(vi, 4, True)} [{vn(l, 4, True)}; {vn(h, 4, True)}]"))
    ax.set_xscale("log"); ax.set_xticks(xs)
    ax.set_xticklabels([(f"{x:g}%\n{muc.loc[p, 'tin_hoc_min'] / 1000:.1f}–{muc.loc[p, 'tin_hoc_max'] / 1000:.1f}").replace(".", ",")
                        for x, p in zip(xs, MUCS)], fontsize=9)
    ax.yaxis.set_major_formatter(fmt_truc(1)); ax.axhline(0, color="#999", lw=0.8)
    ax.set_xlabel("Phần nhóm đơn vị còn dữ liệu giá để học (thang log); dòng dưới: số tin học mỗi fold, nghìn tin")
    ax.set_ylabel("Mức tăng R² so với mô hình chỉ có đặc trưng nội tại")
    ax.set_title("Đóng góp của thông tin vị trí khi dữ liệu giá thưa dần (Đà Nẵng, đơn vị chưa thấy)", fontsize=11)
    ax.grid(alpha=0.25); ax.legend(fontsize=9, loc="center right", bbox_to_anchor=(1.0, 0.30), frameon=True, framealpha=0.9, edgecolor="none")
    fig.tight_layout(); luu(fig, "H6_duong_cong_do_thua.png")
for p in MUCS:
    for k in ["K1", "K2", "K3", "K4", "K5"]:
        v_, lo_, hi_ = (a2.loc[k, "dR2"], a2.loc[k, "lo"], a2.loc[k, "hi"]) if p == 1.0 else diem(f"{k} − L0", p)
        SO.append(("H6", f"{k} − L0 @ {p:.0%}", "ΔR²", f"{vn(v_, 4, True)} [{vn(lo_, 4, True)}; {vn(hi_, 4, True)}]"))

# ---------- ghi số đã vẽ ----------
with open(OUT / "so_da_ve.md", "w", encoding="utf-8") as f:
    f.write("# Số đã vẽ trên các hình báo cáo (figures/bao_cao_w4/)\n\nTạo bởi `figures/bao_cao_w4/ve_hinh_bao_cao_w4.py`; chỉ đọc csv.\n\n")
    f.write("| Hình | Mục | Chỉ số | Giá trị [KTC 95%] |\n|---|---|---|---|\n")
    for h, m, c, g in SO:
        f.write(f"| {h} | {m} | {c} | {g} |\n")
print("Đã ghi", OUT / "so_da_ve.md")

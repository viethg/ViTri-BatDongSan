"""Hình cho slide v9 (SLIDE_v9.tex), 07/12/2026. Chạy từ thư mục gốc:
    C:\\Users\\ADMIN\\miniconda3\\python.exe reports/final/slide/lam_viec/ve_hinh_v9.py
Ghi reports/final/slide/hinh/v9_*.png (trang chính) và v9p_*.png (phụ lục). Chỉ đọc file kết quả, không đọc dữ liệu tin.

Thuật ngữ trên hình theo v9: "BĐS" (không "căn"), "tiện ích OSM" (không "OSM"), "chưa có tin rao" (không "mới"),
"sai số (MdAPE)" trên trục.

Nguồn số (đọc từ file, không gõ tay trừ chỗ ghi rõ):
  v9_s3_mo_hinh : results/geo/n_bang_slide.csv phần a, Đà Nẵng, S1: L0, L1, L3, L5 và hiệu L3 − L0
  v9_s4_muc     : results/geo/n_bang_slide.csv phần f (S0) và a (S1, S2): L1, L3, hiệu L3 − L1
  v9_s5_nguon   : results/geo/n_bang_slide.csv phần c, màu theo n4_luat_to.csv; ô ảnh 0,6 m ở S2: results/geo/v_bang.csv (geo_v)
  v9_s6_tach    : BAO_CAO_TUAN4 Bảng 26 (phần xác thực chéo: 15,5 / 10,4 / 12,9%), gõ tay như các bản trước
  v9_s7_cot     : results/geo/q3_mo_hinh.csv, q_kiem_tra_moi.csv
  v9_s8_toa_do  : results/geo/r2_nhieu.csv (Gộp, (B,E+))
  v9p_*         : chạy lại ve_hinh_v7_1.py và ve_hinh_v7_2.py với bảng thay chữ ở cuối file
"""
from pathlib import Path
import sys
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
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.labelsize": 13, "axes.titlesize": 14,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555",
                     "xtick.color": "#333333", "ytick.color": "#333333", "legend.fontsize": 12.5})
XANH, CAM, LUC, XAM, XAM_NHAT = "#2E5EAA", "#E07B39", "#2E8B57", "#9E9E9E", "#D9D9D9"
CHU, CHU2 = "#111111", "#555555"
TRUC_SAI_SO = "Sai số (MdAPE, %)"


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


def lay_a(kb, bac):
    if kb == "S0":
        q = T[(T.phan == "f") & (T.bo == "dn") & (T.chi_tieu == bac)]
    else:
        q = T[(T.phan == "a") & (T.bo == "dn") & (T.tinh_huong == kb) & (T.chi_tieu == bac)]
    assert len(q) == 1, (kb, bac)
    return q.iloc[0]


CHI_PL = "--chi-phu-luc" in sys.argv
if not CHI_PL:
    # ======================= Trang 3: sai số khi thêm dần thông tin (Đà Nẵng, đơn vị chưa có tin rao) =======================
    BAC = [("L0", "Chỉ đặc điểm\nBĐS", XAM), ("L1", "+ mức giá của\nquận, phường", XANH),
           ("L3", "+ tọa độ,\ntiện ích OSM", XANH), ("L5", "+ nội dung\nmô tả", LUC)]
    fig, ax = plt.subplots(figsize=(8.4, 4.9))
    gt = {}
    for i, (bac, ten, mau) in enumerate(BAC):
        r = lay_a("S1", bac); gt[bac] = r.MdAPE
        ax.bar(i, r.MdAPE, 0.62, color=mau, zorder=2)
        ax.text(i, r.MdAPE / 2, f"{so(r.MdAPE)}%", ha="center", va="center", fontsize=16, fontweight="bold",
                color="white" if i else CHU, zorder=4)
    d = lay_a("S1", "L3 − L0")
    assert abs(d.dMdAPE - (gt["L3"] - gt["L0"])) < 0.05
    ax.plot([0.31, 2.31], [gt["L0"], gt["L0"]], color=CHU2, lw=1.1, ls=(0, (4, 3)), zorder=3)
    ax.annotate("", xy=(2.0, gt["L3"] + 0.3), xytext=(2.0, gt["L0"]), arrowprops=dict(arrowstyle="->", color=CAM, lw=2.2), zorder=5)
    ax.text(2.12, (gt["L0"] + gt["L3"]) / 2 + 2.0, f"Thêm thông tin vị trí:\nsai số giảm {so(abs(d.dMdAPE))} điểm %,\nkhoảng {tien(abs(d.dtien))} mỗi BĐS",
            ha="left", va="center", fontsize=13.5, fontweight="bold", color=CAM)
    ax.set_xticks(range(len(BAC))); ax.set_xticklabels([b[1] for b in BAC], fontsize=13)
    ax.set_ylabel(TRUC_SAI_SO); ax.set_ylim(0, 32); ax.set_xlim(-0.5, 3.9)
    luoi(ax)
    ax.legend(handles=[Patch(color=XANH, label="Thông tin vị trí"), Patch(color=LUC, label="Nội dung mô tả của tin rao")],
              frameon=False, loc="upper right", bbox_to_anchor=(1.0, 1.12), ncol=2)
    luu(fig, "v9_s3_mo_hinh.png")
    print("trang 3:", {k: round(v, 2) for k, v in gt.items()}, "L3−L0", round(d.dMdAPE, 2), "tiền", round(d.dtien))

    # ======================= Trang 4: 3 mức, Đà Nẵng =======================
    MUC3 = [("S0", "1. Đơn vị đã có\ntin rao"), ("S1", "2. Đơn vị chưa có\ntin rao"), ("S2", "3. Cả phường chưa có\ntin rao")]
    fig, ax = plt.subplots(figsize=(8.0, 4.0))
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
        print(f"trang 4: {kb}: L1 {lay_a(kb, 'L1').MdAPE:.2f} → L3 {lay_a(kb, 'L3').MdAPE:.2f}, Δ {dd.dMdAPE:+.2f}, tiền {dd.dtien:.0f}")
    ax.set_xticks(range(3)); ax.set_xticklabels([t for _, t in MUC3], fontsize=13)
    ax.set_ylabel(TRUC_SAI_SO); ax.set_ylim(0, 54)
    luoi(ax)
    ax.legend(frameon=False, loc="upper left")
    luu(fig, "v9_s4_muc.png")

    # ======================= Trang 5: bảng ô màu các nguồn =======================
    C_ALL = T[(T.phan == "c") & (T.bo == "dn") & (T.trang_thai == "đo")]
    LUAT = pd.read_csv(GEO / "n4_luat_to.csv")
    MAU_O = {"giúp": "#8FD1A0", "khác": "#E3E2DE"}
    V_BANG = GEO / "v_bang.csv"

    def o_bang(ax, j, i, ng, kb, ca):
        q = C_ALL[(C_ALL.nguon_vi_tri == ng) & (C_ALL.tinh_huong == kb) & (C_ALL.cach == ca)]
        if not len(q):
            if ng == "ảnh vệ tinh 0,6 m" and kb == "S2" and V_BANG.exists():
                v = pd.read_csv(V_BANG, encoding="utf-8-sig")
                print("geo_v:", v.to_dict("records"))
                r0 = v.iloc[0]
                giup = str(r0.get("nhan_luat", "")).strip().lower().startswith("giảm")
                ax.add_patch(plt.Rectangle((j + 0.03, i + 0.05), 0.94, 0.90, color=MAU_O["giúp"] if giup else MAU_O["khác"], lw=0))
                ax.text(j + 0.5, i + 0.5, so(float(r0["dMdAPE"]), 1, True), ha="center", va="center", fontsize=19, color=CHU, fontweight="bold")
                return
            ax.add_patch(plt.Rectangle((j + 0.03, i + 0.05), 0.94, 0.90, facecolor="white", edgecolor="#b8b7b2", lw=1.1, ls="--"))
            ax.text(j + 0.5, i + 0.5, "đang đo", ha="center", va="center", fontsize=15, color="#77766f")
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

    fig = plt.figure(figsize=(14.0, 5.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1, 2], wspace=1.15)
    ax1 = fig.add_subplot(gs[0, 0])
    K1 = [("tọa độ", "Tọa độ"), ("OSM", "Tiện ích OSM")]
    for i, (ng, _) in enumerate(K1):
        o_bang(ax1, 0, i, ng, "S1", "i")
    khung(ax1, 1, len(K1), ["Đơn vị chưa có\ntin rao"], [t for _, t in K1], "Dùng riêng từng nguồn\n(so với chỉ có đặc điểm BĐS)")
    ax1.set_ylim(5, 0); ax1.set_yticks([0.5, 1.5])
    ax2 = fig.add_subplot(gs[0, 1])
    K2 = [("ảnh vệ tinh 10 m", "Ảnh vệ tinh 10 m"), ("ảnh vệ tinh 0,6 m", "Ảnh vệ tinh 0,6 m"),
          ("SatCLIP", "Mô hình học sẵn SatCLIP"), ("GeoCLIP", "Mô hình học sẵn GeoCLIP"),
          ("bảng giá đất nhà nước", "Bảng giá đất nhà nước")]
    for i, (ng, _) in enumerate(K2):
        for j, kb in enumerate(["S1", "S2"]):
            o_bang(ax2, j, i, ng, kb, "ii")
    khung(ax2, 2, len(K2), ["Đơn vị chưa có\ntin rao", "Phường chưa có\ntin rao"], [t for _, t in K2],
          "Thêm vào khi đã có tọa độ + tiện ích OSM")
    fig.legend(handles=[Patch(color=MAU_O["giúp"], label="Giảm sai số rõ"),
                        Patch(color=MAU_O["khác"], label="Không khác 0, hoặc không lặp lại ở lần chia khác")],
               loc="lower center", bbox_to_anchor=(0.5, -0.04), ncol=2, frameon=False, fontsize=15)
    luu(fig, "v9_s5_nguon.png")

    # ======================= Trang 6: tách sai số còn lại =======================
    TP = ["Đà Nẵng", "TP. HCM", "Hà Nội"]; GIUA = [15.5, 10.4, 12.9]
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    y = np.arange(3)[::-1]
    ax.barh(y, GIUA, 0.6, color=XANH, label="Phần tối đa sửa được bằng\nthông tin cấp đơn vị", zorder=2)
    ax.barh(y, [100 - g for g in GIUA], 0.6, left=GIUA, color=XAM_NHAT, label="Phần cần thông tin\ncủa từng BĐS", zorder=2)
    for yi, g in zip(y, GIUA):
        ax.text(g / 2, yi, f"{so(g, 0)}%", ha="center", va="center", color="white", fontsize=13.5, fontweight="bold")
        ax.text(g + (100 - g) / 2, yi, f"{so(100 - g, 0)}%", ha="center", va="center", color=CHU, fontsize=13.5, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(TP, fontsize=13.5)
    ax.set_xlim(0, 100); ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.set_xlabel("Sai số còn lại của mô hình tốt nhất ở mỗi thành phố")
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, fontsize=12)
    luu(fig, "v9_s6_tach.png")

    # ======================= Trang 7: 3 cột trên tập kiểm tra để riêng =======================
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

    COT = [("(B,U)", "Chỉ biết BĐS\nthuộc đơn vị nào", XAM), ("(B,E+)", "+ tọa độ của\ntừng BĐS", XANH), ("(B,E++)", "+ xung quanh\nBĐS", LUC)]
    HIEU = [None, "(B,E+) − (B,U)", "(B,E++) − (B,E+)"]
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    for i, ((mh, ten, mau), ph) in enumerate(zip(COT, HIEU)):
        r = md(mh)
        ax.bar(i, r.MdAPE, 0.62, color=mau, zorder=2)
        ax.text(i, r.MdAPE / 2, f"{so(r.MdAPE)}%", ha="center", va="center", fontsize=16, fontweight="bold", color="white" if i else CHU)
        if ph:
            h = hieu(ph)
            ax.text(i, r.MdAPE + 0.8, f"{so(h.tien_trieu_moi_can, 0)} triệu", ha="center", va="bottom", fontsize=15, fontweight="bold", color=CAM)
    ax.set_xticks(range(3)); ax.set_xticklabels([c[1] for c in COT], fontsize=13.5)
    ax.set_ylabel(TRUC_SAI_SO); ax.set_ylim(0, 38)
    luoi(ax)
    luu(fig, "v9_s7_cot.png")
    print("trang 7: MdAPE", [round(md(c[0]).MdAPE, 2) for c in COT], "PPE10", [round(md(c[0]).PPE10, 1) for c in COT])

    # ======================= Trang 8: tọa độ lệch bao nhiêu =======================
    N2 = pd.read_csv(GEO / "r2_nhieu.csv")
    t = N2[(N2.pham_vi == "Gộp") & (N2.muc == "(B,E+)")].sort_values("R_m")
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.fill_between(t.R_m, t.con_lai_lo, t.con_lai_hi, color=XANH, alpha=0.15, lw=0)
    ax.plot(t.R_m, t.con_lai_pct, color=XANH, lw=2.6, marker="o", ms=9, markeredgecolor="white")
    for x, v in zip(t.R_m, t.con_lai_pct):
        ax.text(x + 4, v + 4, f"{v:.0f}%", ha="left", va="bottom", fontsize=15, fontweight="bold", color=CHU)
    ax.set_xticks([0, 25, 50, 100, 200]); ax.set_xlim(-8, 222); ax.set_ylim(0, 118)
    ax.set_xlabel("Tọa độ bị lệch ngẫu nhiên trong bán kính (m)")
    ax.set_ylabel("Phần mức giảm sai số\ncòn giữ được")
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    luoi(ax)
    luu(fig, "v9_s8_toa_do.png")
    print("trang 8:", dict(zip(t.R_m, t.con_lai_pct.round(1))))

# ======================= Phụ lục: chạy lại hai script cũ với bảng thay chữ =======================
THAY = [
    ('"v71_', '"v9p_'), ('"v7_2_', '"v9p_'),
    ("tọa độ + OSM", "tọa độ + tiện ích OSM"), (r"+ tọa độ\n+ OSM", r"+ tọa độ +\ntiện ích OSM"),
    ('"+ OSM"', '"+ tiện ích OSM"'), ('("OSM", "OSM")', '("OSM", "Tiện ích OSM")'),
    (r"Đơn vị mới,\nphường đã có\ntin rao", r"Đơn vị chưa có\ntin rao"), (r"Phường mới,\nchưa có\ntin rao", r"Cả phường\nchưa có\ntin rao"),
    (r"Chỉ còn 10%\nlịch sử giá", r"Chỉ giữ 10%\nsố đơn vị"), (r"Chỉ còn 2%\nlịch sử giá", r"Chỉ giữ 2%\nsố đơn vị"),
    ("Đơn vị mới, phường đã có tin rao", "Đơn vị chưa có tin rao"), (r"Đơn vị mới, phường\nđã có tin rao", r"Đơn vị chưa có\ntin rao"),
    ('"Phường mới"', '"Phường chưa có tin rao"'), ("(đơn vị mới, phường\\nđã có tin rao)", "(đơn vị chưa có tin rao)"),
    ("Phần lịch sử giá còn giữ trong tập huấn luyện (đơn vị mới)", "Phần đơn vị còn giữ trong tập huấn luyện"),
    ("Giá cả căn (tỷ đồng)", "Giá của BĐS (tỷ đồng)"), ("80% số căn", "80% số BĐS"),
    (r"Vị trí vi mô\n(kiệt, mặt tiền, hẻm)", r"Vị trí vi mô\n(mặt tiền, hẻm)"),
    ("Sai số giữa các căn trong cùng đơn vị", "Sai số giữa các BĐS trong cùng đơn vị"),
    ('"Vị trí từng căn"', '"Tọa độ của từng BĐS"'), ("+ bối cảnh quanh căn", "+ xung quanh BĐS"),
    (r"+ vị trí\ntừng căn", r"+ tọa độ của\ntừng BĐS"), (r"+ bối cảnh\nquanh căn", r"+ xung quanh\nBĐS"),
    (r"vị trí từng căn (điểm %)", r"tọa độ của từng BĐS (điểm %)"),
    ("quanh căn", "quanh BĐS"), ("căn khác", "BĐS khác"),
    ("Tập kiểm tra cuối mới (5.927 tin)", "Tập kiểm tra để riêng (5.927 tin)"),
]
for duong in ["reports/final/slide/lam_viec/ve_hinh_v7_1.py", "reports/final/slide/lam_viec/ve_hinh_v7_2.py"]:
    ma = open(duong, encoding="utf-8").read()
    for cu, moi in THAY:
        ma = ma.replace(cu, moi)
    print("=== chạy lại", duong)
    exec(compile(ma, duong, "exec"), {"__name__": "__main__"})

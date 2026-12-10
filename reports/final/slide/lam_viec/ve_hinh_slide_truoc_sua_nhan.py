"""Vẽ hình mới cho bộ slide tổng kết và chuẩn bị ảnh chụp app (đã che tên dự án thật).

Chạy từ thư mục gốc:  python reports/final/slide/ve_hinh_slide.py
Đầu ra: reports/final/slide/hinh/*.png (dpi 200).

Mọi con số dưới đây chép từ nguồn ghi cạnh từng khối (không tính lại):
  T2  = reports/w2/VSF_12-11-2026-Week02_LeVietHoang_8.docx
  TT4 = reports/w4/BaoCao_Tuan4_TomTat_LeVietHoang_30-11h.docx
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parents[3]
RA = Path(__file__).resolve().parent / "hinh"
RA.mkdir(exist_ok=True)

XANH, CAM, XAM, XANH_NHAT, DO = "#2E5EAA", "#E07B39", "#8C8C8C", "#9DB8E0", "#B33A3A"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})


def so_vn(x, nd=1):
    """Số kiểu Việt Nam: dấu phẩy thập phân."""
    return f"{x:.{nd}f}".replace(".", ",")


def luu(fig, ten):
    fig.savefig(RA / ten, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("đã lưu", ten)


# ---------------------------------------------------------------------------
# M5. Phân rã phương sai của ln(giá/m²) sau khi trừ diện tích và loại hình (T2 mục 3.3.2)
phan = [("Quận", 42.2, XANH), ("Phường", 19.6, "#5B83C4"), ("Đơn vị", 14.2, XANH_NHAT),
        ("Còn lại (từng tin)", 24.0, "#D9D9D9")]
fig, ax = plt.subplots(figsize=(8, 1.9))
trai = 0
for ten, v, mau in phan:
    ax.barh(0, v, left=trai, color=mau, edgecolor="white", height=0.6)
    mau_chu = "white" if mau in (XANH, "#5B83C4") else "black"
    ax.text(trai + v / 2, 0, f"{ten}\n{so_vn(v)}%", ha="center", va="center", fontsize=11, color=mau_chu)
    trai += v
ax.annotate("", xy=(0, 0.48), xytext=(76.0, 0.48), arrowprops=dict(arrowstyle="<->", color="black", lw=1))
ax.text(38, 0.58, "vị trí: 76%", ha="center", va="bottom", fontsize=11)
ax.set_xlim(0, 100); ax.set_ylim(-0.4, 0.85)
ax.set_yticks([]); ax.set_xlabel("% phương sai của ln(giá/m²) sau khi trừ diện tích và loại hình")
ax.spines["left"].set_visible(False)
luu(fig, "m5_phan_ra.png")

# ---------------------------------------------------------------------------
# M6. Phần chia theo giá trị Shapley của bốn dạng vị trí (TT4 Bảng 3)
dang = ["Mức giá khu vực", "Tọa độ", "OSM", "Ảnh vệ tinh"]
chinh = [23, 25, 27, 25]        # đơn vị chưa thấy (kịch bản chính), % tổng +0,385
phuong = [-1, 31, 43, 27]       # phường chưa thấy, % tổng +0,411
fig, ax = plt.subplots(figsize=(7.2, 3.4))
y = range(len(dang))
h = 0.38
ax.barh([i - h / 2 for i in y], chinh, height=h, color=XANH, label="Đơn vị chưa thấy (chính)")
ax.barh([i + h / 2 for i in y], phuong, height=h, color=CAM, label="Phường chưa thấy")
for i in y:
    ax.text(chinh[i] + 0.8, i - h / 2, f"{chinh[i]}%", va="center", fontsize=10)
    ax.text(max(phuong[i], 0) + 0.8, i + h / 2, f"{phuong[i]}%".replace("-", "−"), va="center", fontsize=10)
ax.axvline(0, color="black", lw=0.8)
ax.set_yticks(list(y)); ax.set_yticklabels(dang); ax.invert_yaxis()
ax.set_xlim(-3, 50)
ax.set_xlabel("Phần của tổng giá trị vị trí (giá trị Shapley, %)")
ax.legend(loc="upper right", frameon=False, fontsize=10)
luu(fig, "m6_shapley.png")

# ---------------------------------------------------------------------------
# M7. Đường cong độ thưa (TT4 Bảng 4, seed rút 42)
muc = ["100%", "50%", "25%", "10%", "5%", "2%"]
L0 = [0.445, 0.417, 0.353, 0.294, 0.240, 0.120]
K1 = [0.789, 0.769, 0.750, 0.687, 0.617, 0.418]
K5 = [0.835, 0.814, 0.793, 0.757, 0.693, 0.620]
van_ban = [0.047, None, 0.036, 0.048, 0.048, 0.043]   # ΔR² văn bản thêm vào K1 (50%: không chạy)
K1_vb = [k + d if d is not None else None for k, d in zip(K1, van_ban)]
x = list(range(len(muc)))
fig, ax = plt.subplots(figsize=(7.6, 3.9))
ax.plot(x, K5, "-o", color=XANH, lw=2, label="K5 = K1 + tọa độ, OSM, ảnh, hai cờ vị trí")
xs = [i for i, v in zip(x, K1_vb) if v is not None]
ax.plot(xs, [v for v in K1_vb if v is not None], "--s", color=CAM, lw=1.6, label="K1 + văn bản")
ax.plot(x, K1, "-o", color=XAM, lw=2, label="K1 = L0 + mức giá khu vực")
ax.plot(x, L0, ":o", color="black", lw=1.4, label="L0: chỉ đặc trưng căn nhà")
ax.annotate("", xy=(5, K5[5]), xytext=(5, K1[5]), arrowprops=dict(arrowstyle="<->", color=XANH, lw=1.5))
ax.text(5.1, (K5[5] + K1[5]) / 2, "+0,201", ha="left", va="center", color=XANH, fontsize=11, fontweight="bold")
ax.annotate("", xy=(0, K5[0]), xytext=(0, K1[0]), arrowprops=dict(arrowstyle="<->", color=XANH, lw=1.2))
ax.text(0.15, K1[0] - 0.045, "+0,046", ha="left", va="center", color=XANH, fontsize=10)
ax.set_xticks(x); ax.set_xticklabels(muc); ax.set_xlim(-0.3, 5.75)
ax.set_xlabel("Phần nhóm đơn vị còn tin rao trong dữ liệu học")
ax.set_ylabel("R² (phần CV)")
ax.set_ylim(0, 0.95)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: so_vn(v, 1)))
ax.legend(loc="lower left", frameon=False, fontsize=9)
luu(fig, "m7_do_thua.png")

# ---------------------------------------------------------------------------
# M14. Phần phương sai ln(giá/m²) của căn hộ
#   chung cư Đà Nẵng: giữa dự án 67,6% (results/w4/log_vin_do_nhanh.txt dòng 20; T4 6.4 ghi 68%)
#   căn hộ chủ đầu tư V: 71,2 / 1,1 / 27,6% (results/vin/log_vin_phan_ra_pv.txt dòng 1; TT4 ghi 71 / 1–2 / 28)
hang = [("Chung cư Đà Nẵng", [("giữa dự án", 67.6, XANH), ("trong dự án", 32.4, "#D9D9D9")]),
        ("Căn hộ chủ đầu tư V", [("giữa đại đô thị", 71.2, XANH), ("giữa phân khu\ncùng ĐT", 1.1, CAM),
                                 ("trong phân khu", 27.6, "#D9D9D9")])]
fig, ax = plt.subplots(figsize=(7.6, 2.4))
for i, (ten, phan) in enumerate(hang):
    trai = 0
    for nhan, v, mau in phan:
        ax.barh(i, v, left=trai, color=mau, edgecolor="white", height=0.55)
        if v > 5:
            ax.text(trai + v / 2, i, f"{nhan}\n{so_vn(v)}%", ha="center", va="center", fontsize=10,
                    color="white" if mau == XANH else "black")
        else:
            ax.annotate(f"{nhan.replace(chr(10), ' ')}: {so_vn(v)}%", xy=(trai + v / 2, i + 0.28),
                        xytext=(trai - 12, i + 0.62), fontsize=9, color=CAM,
                        arrowprops=dict(arrowstyle="-", color=CAM, lw=0.8))
        trai += v
ax.set_yticks([0, 1]); ax.set_yticklabels([h[0] for h in hang]); ax.invert_yaxis()
ax.set_xlim(0, 100); ax.set_ylim(1.85, -0.45)
ax.set_xlabel("% phương sai của ln(giá/m²)")
luu(fig, "m14_can_ho.png")

# ---------------------------------------------------------------------------
# Ảnh chụp app: cắt ba phần mỗi kịch bản; ảnh Hà Nội che tên dự án thật.
# Tọa độ ô che đo trên ảnh gốc 1400 px (xem bằng mắt 02/12).
CHUP = GOC / "results/w4/poc/chup_man_hinh"
duong_font = font_manager.findfont("DejaVu Sans")
font = ImageFont.truetype(duong_font, 15)


def che(anh, hop, chu):
    d = ImageDraw.Draw(anh)
    d.rectangle(hop, fill="#D0D0D0")
    x0, y0, x1, y1 = hop
    w = d.textlength(chu, font=font)
    d.text(((x0 + x1 - w) / 2, y0 + (y1 - y0 - 17) / 2), chu, fill="black", font=font)


kich_ban = {
    # tên file mới: (file gốc, [(y0, y1) của 5 phần], [ô che])
    # 5 phần: 1 ô nhập; 2 kết quả + khoảng giá khu vực; 3 vì sao khác khu vực; 4 lịch sử giá; 5 lý do chính, cụm từ, độ tin cậy
    "app_da_nang_kiet": ("kich_ban_nha_kiet_da_nang.png",
                         [(100, 985), (985, 1525), (1525, 2075), (2080, 2420), (2425, 3040)], []),
    "app_ha_noi_biet_thu": ("kich_ban_vinhomes_riverside.png",
                            [(100, 985), (1050, 1600), (1600, 2150), (2150, 2500), (2500, 3110)],
                            [((533, 703, 731, 722), "[tên dự án]"),
                             ((952, 2673, 1030, 2697), "[che]"),
                             ((952, 2813, 1030, 2837), "[che]")]),
}
for moi, (goc, phan, o_che) in kich_ban.items():
    anh = Image.open(CHUP / goc).convert("RGB")
    for hop, chu in o_che:
        che(anh, hop, chu)
    for k, (y0, y1) in enumerate(phan, start=1):
        anh.crop((360, y0, 1345, y1)).save(RA / f"{moi}_{k}.png")
        print("đã lưu", f"{moi}_{k}.png")

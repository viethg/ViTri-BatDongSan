# geo_ov D2: hình. Trái: mức giảm MdAPE (điểm %) khi thêm cột tiện ích, theo mốc × bộ tiện ích, kèm KTC 95%.
# Phải: hiệu so với OSM gốc (Δ bộ khác − Δ OSM; âm = giảm sai số nhiều hơn OSM), kèm KTC 95%.
# Chạy: python src/geo/ov5_hinh.py → figures/fig_geo_ov_d2.png
import sys
sys.path.insert(0, "src/geo")
from ov_lib import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

B = pd.read_csv(KQ / "ov_d2_bang.csv")
MOC = [("i", "Có lịch sử giá\n(đơn vị chưa thấy),\nchỉ tiện ích"), ("ii", "Khu chưa có tin\n(phường chưa thấy),\nchỉ tiện ích"),
       ("iii", "Khu chưa có tin,\nthêm tiện ích\nsau tọa độ")]
BT = [("osm", "OSM gốc"), ("gop05", "OSM + Overture (độ tin ≥ 0,5)"), ("gop08", "OSM + Overture (độ tin ≥ 0,8)"), ("ov05", "Chỉ Overture ở 7 nhóm")]
MAU = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]          # 4 ô đầu bảng màu phân loại mặc định, thứ tự cố định
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})
w = 0.19
for j, (bt, ten) in enumerate(BT):
    xs, v, lo, hi = [], [], [], []
    for i, (m, _) in enumerate(MOC):
        r = B[(B.moc == m) & (B.moi == bt) & (B.nen == "nen")]
        if len(r):
            r = r.iloc[0]; xs.append(i + (j - 1.5) * w); v.append(-r.dMdAPE); lo.append(-r.dMdAPE_hi); hi.append(-r.dMdAPE_lo)
    v, lo, hi = map(np.array, (v, lo, hi))
    a1.bar(xs, v, w * 0.9, color=MAU[j], label=ten, edgecolor="white", linewidth=1)
    a1.errorbar(xs, v, yerr=[v - lo, hi - v], fmt="none", ecolor="#444", elinewidth=1, capsize=2)
a1.set_xticks(range(len(MOC))); a1.set_xticklabels([t for _, t in MOC])
a1.set_ylabel("Mức giảm MdAPE so với mô hình nền (điểm %)")
a1.set_title("Mức giảm sai số khi thêm cột tiện ích", loc="left", fontsize=10)
a1.grid(axis="y", color="#ddd", linewidth=0.6); a1.set_axisbelow(True)
a1.legend(frameon=False, fontsize=8, loc="upper center", ncol=2); a1.set_ylim(0, 22.5)
for j, (bt, ten) in enumerate(BT[1:], start=1):
    for i, (m, _) in enumerate(MOC):
        r = B[(B.moc == m) & (B.moi == bt) & (B.nen == "osm")]
        if len(r):
            r = r.iloc[0]; x = i + (j - 2) * 0.25
            a2.errorbar([x], [r.dMdAPE], yerr=[[r.dMdAPE - r.dMdAPE_lo], [r.dMdAPE_hi - r.dMdAPE]], fmt="o", color=MAU[j], ms=7,
                        elinewidth=2, capsize=3, label=ten if i == 0 else None)
a2.axhline(0, color="#666", linewidth=1)
a2.set_xticks(range(len(MOC))); a2.set_xticklabels([t for _, t in MOC])
a2.set_ylabel("Thay đổi MdAPE so với dùng OSM gốc (điểm %)\n(âm = sai số giảm thêm)")
a2.set_title("So với OSM gốc (so cặp, KTC 95%)", loc="left", fontsize=10)
a2.grid(axis="y", color="#ddd", linewidth=0.6); a2.set_axisbelow(True)
a2.legend(frameon=False, fontsize=8)
from matplotlib.ticker import FuncFormatter
for a in (a1, a2):
    a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", "−").replace(".", ",")))
fig.text(0.01, 0.01, "Đà Nẵng, nhà đất, phần phát triển (43.187 tin), chia fold seed 42. KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị "
         "(có lịch sử giá) hoặc theo phường (khu chưa có tin). Phân tích sau.", fontsize=7, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(ROOT / "figures/fig_geo_ov_d2.png", dpi=220)
print("đã ghi figures/fig_geo_ov_d2.png")

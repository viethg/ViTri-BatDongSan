# Dựng 47 phường/xã Đà Nẵng theo NQ 1251 (hiệu lực 01/01/2025) từ ranh giới cũ (56 đơn vị).
# Nguồn: Kontur Boundaries Vietnam 2023-06-28 (dựng từ OSM, ODbL), tải từ HDX.
# Đầu vào : data/external/kontur/kontur_boundaries_VN_20230628.gpkg, data/reference/ward_crosswalk_2020_to_2025.csv, df_scope.parquet
# Đầu ra  : data/interim/wards_danang_56_old.gpkg, data/interim/wards_danang_47.gpkg, figures/fig_wards47_map.png
# Chạy    : python src/w2/build_wards.py (từ thư mục dự án)
import unicodedata
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

SEED = 42
N = lambda s: unicodedata.normalize("NFC", str(s)).strip()
strip_ward = lambda s: N(s).replace("Phường ", "").replace("Xã ", "").replace("Thị trấn ", "").strip()
strip_dist = lambda s: N(s).replace("Quận ", "").replace("Huyện ", "").strip()

# 1) Đọc Kontur, lấy đa giác Đà Nẵng, rồi các đơn vị con nằm trong (theo điểm đại diện)
g = gpd.read_file("data/external/kontur/kontur_boundaries_VN_20230628.gpkg")
dn_poly = g[(g.admin_level == 4) & g.name.str.contains("Đà Nẵng")].geometry.iloc[0]
inside = g.geometry.representative_point().within(dn_poly)
dist = g[inside & (g.admin_level == 7)].copy()
ward = g[inside & (g.admin_level == 10)].copy()
print("Cấp hành chính trong Đà Nẵng:", g[inside & (g.admin_level > 4)].admin_level.value_counts().sort_index().to_dict())
print("Số quận/huyện:", len(dist), "| số phường/xã cũ:", len(ward))

dist["quan"] = dist.name.map(strip_dist)
ward["ten_cu"] = ward.name.map(strip_ward)
ward["population"] = ward.population.fillna(0)

# 2) Gán quận cho từng phường cũ theo vị trí (điểm đại diện nằm trong quận nào)
wp = ward.copy(); wp["geometry"] = ward.geometry.representative_point()
wp = gpd.sjoin(wp, dist[["quan", "geometry"]], predicate="within", how="left")
ward["quan"] = wp["quan"].values
print("Phường cũ không gán được quận:", ward.quan.isna().sum())

# 3) Áp bảng quy đổi: tên cũ -> tên 2025 (không có trong bảng = giữ nguyên)
cw = pd.read_csv("data/reference/ward_crosswalk_2020_to_2025.csv")
cw["ten_cu"] = cw.ten_cu.map(N); cw["ten_moi_2025"] = cw.ten_moi_2025.map(N)
m = dict(zip(cw.ten_cu, cw.ten_moi_2025))
miss_cw = sorted(set(cw.ten_cu) - set(ward.ten_cu))
print("Tên cũ trong bảng quy đổi nhưng không có trong Kontur:", miss_cw)
ward["ten_moi_2025"] = ward.ten_cu.map(lambda s: m.get(s, s))
# kiểm tra quận theo bảng và quận theo vị trí
chk = ward.merge(cw[["ten_cu", "quan"]], on="ten_cu", how="inner", suffixes=("", "_bang"))
print("Lệch quận (bảng vs vị trí):", chk[chk.quan != chk.quan_bang][["ten_cu", "quan", "quan_bang"]].values.tolist())

ward_out = ward[["ten_cu", "ten_moi_2025", "quan", "population", "geometry"]]
ward_out.to_file("data/interim/wards_danang_56_old.gpkg", driver="GPKG")

# 4) Gộp đa giác (dissolve) thành 47 đơn vị
w47 = ward_out.dissolve(by="ten_moi_2025", aggfunc={"quan": "first", "population": "sum", "ten_cu": lambda s: ", ".join(sorted(s))})
w47 = w47.reset_index().rename(columns={"ten_cu": "gom_tu_ten_cu"})
w47["n_manh"] = w47.geometry.map(lambda x: len(getattr(x, "geoms", [x])))
print("Số đơn vị sau gộp:", len(w47), "| đơn vị nhiều mảnh rời:", w47[w47.n_manh > 1][["ten_moi_2025", "n_manh"]].values.tolist())

# 5) Kiểm tra hình học: phủ kín quận? chồng lấn?
utm = 32649  # UTM 49N cho tính diện tích (m²)
a_w = ward_out.to_crs(utm).area.sum(); a_d = dist.to_crs(utm).area.sum()
u = ward_out.to_crs(utm).union_all()
print(f"Tổng diện tích 56 phường: {a_w/1e6:.1f} km² | 7 quận/huyện: {a_d/1e6:.1f} km² | tỉ lệ {a_w/a_d:.4f}")
print(f"Chồng lấn giữa các phường (tổng − hợp): {(a_w - u.area)/1e6:.3f} km²")
print("Hình học không hợp lệ:", (~ward_out.is_valid).sum())

# 6) So tên với 47 phường trong dữ liệu
d = pd.read_parquet("df_scope.parquet", columns=["district_name", "ward_name"])
d["w"] = d.ward_name.map(strip_ward); d["q"] = d.district_name.map(strip_dist)
dw = d.groupby(["q", "w"]).size().rename("n_tin").reset_index()
j = dw.merge(w47[["ten_moi_2025", "quan"]], left_on="w", right_on="ten_moi_2025", how="outer", indicator=True)
print("Khớp tên dữ liệu ↔ ranh giới:", j._merge.value_counts().to_dict())
print("Chỉ có trong dữ liệu:", j[j._merge == "left_only"].w.tolist())
print("Chỉ có trong ranh giới:", j[j._merge == "right_only"].ten_moi_2025.tolist())
both = j[j._merge == "both"]
print("Khớp tên nhưng lệch quận:", both[both.q != both.quan][["w", "q", "quan"]].values.tolist())
print("Số tin khớp được ranh giới:", int(both.n_tin.sum()), "/", len(d))

w47 = w47.merge(dw.rename(columns={"w": "ten_moi_2025"})[["ten_moi_2025", "n_tin"]], on="ten_moi_2025", how="left")
w47.to_file("data/interim/wards_danang_47.gpkg", driver="GPKG")

# 7) Bản đồ: toàn thành phố + phóng to nội thành, tô màu theo quận, nhãn tên phường
order = ["Hải Châu", "Thanh Khê", "Sơn Trà", "Ngũ Hành Sơn", "Liên Chiểu", "Cẩm Lệ", "Hòa Vang"]
pal = ["#4C78A8", "#F58518", "#54A24B", "#B279A2", "#E45756", "#72B7B2", "#BAB0AC"]
col = dict(zip(order, pal))
changed = set(cw.ten_moi_2025)
w47p = w47.to_crs(utm)
from matplotlib.patches import Rectangle
# Khung phóng to: các phường nội thành (bỏ bán đảo Thọ Quang và Hòa Quý rộng để giữ tỉ lệ)
core = w47p[w47p.quan.isin(["Hải Châu", "Thanh Khê", "Cẩm Lệ"]) |
            w47p.ten_moi_2025.isin(["Hòa Minh", "An Hải Bắc", "An Hải Nam", "Phước Mỹ", "Mân Thái",
                                     "Nại Hiên Đông", "Mỹ An", "Khuê Mỹ"])]
zx0, zy0, zx1, zy1 = core.total_bounds; pad = 400
ZOOM = (zx0 - pad, zy0 - pad, zx1 + pad, zy1 + pad)
LEFT_LABEL = ("Hòa Vang", "Liên Chiểu")          # hình trái chỉ ghi tên huyện ngoại thành và Liên Chiểu
OFFSET = {"Hòa Sơn": (-2500, -800), "Hòa Liên": (-2500, 800), "Hòa Hiệp Nam": (1800, 0),
          "Hòa Khánh Nam": (500, -900), "Hòa Tiến": (-1500, 0), "Hòa Phước": (1200, -900), "Hòa Châu": (0, 700)}
# Khung trung tâm: các phường nhỏ của Hải Châu và Thanh Khê (nhãn chỉ ghi ở khung này)
CENTER_W = w47p[w47p.quan.isin(["Hải Châu", "Thanh Khê"]) &
                ~w47p.ten_moi_2025.isin(["Hòa Thuận Tây", "Hòa Cường Bắc", "Hòa Cường Nam", "An Khê"])]
cx0, cy0, cx1, cy1 = CENTER_W.total_bounds; cp = 250
CENTER = (cx0 - cp, cy0 - cp, cx1 + cp, cy1 + cp)
center_names = set(CENTER_W.ten_moi_2025)

def box(ax, b, ls="--"):
    ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=False, edgecolor="#111111", linewidth=1, linestyle=ls))

fig, axes = plt.subplots(1, 3, figsize=(22, 9), gridspec_kw={"width_ratios": [1.25, 1, 1]})
for ax, mode in zip(axes, ["all", "zoom", "center"]):
    w47p.plot(ax=ax, color=w47p.quan.map(col), edgecolor="white", linewidth=0.8)
    ward_out.to_crs(utm).boundary.plot(ax=ax, color="#333333", linewidth=0.3, linestyle=":")
    dist.to_crs(utm).boundary.plot(ax=ax, color="#222222", linewidth=1.2)
    if mode == "all":
        box(ax, ZOOM)
    elif mode == "zoom":
        ax.set_xlim(ZOOM[0], ZOOM[2]); ax.set_ylim(ZOOM[1], ZOOM[3]); box(ax, CENTER, ":")
    else:
        ax.set_xlim(CENTER[0], CENTER[2]); ax.set_ylim(CENTER[1], CENTER[3])
    ax.set_aspect("equal", adjustable="box")  # giữ đúng khung đã đặt, không nới giới hạn trục
    lim = {"zoom": ZOOM, "center": CENTER}.get(mode)
    for _, r in w47p.iterrows():
        name = r.ten_moi_2025
        if mode == "all" and r.quan not in LEFT_LABEL:
            continue
        if mode == "zoom" and name in center_names:
            continue
        if mode == "center" and name not in center_names:
            continue
        p = r.geometry.representative_point()
        if lim and not (lim[0] <= p.x <= lim[2] and lim[1] <= p.y <= lim[3]):
            continue
        dx, dy = OFFSET.get(name, (0, 0)) if mode == "all" else (0, 0)
        ax.annotate(r.ten_moi_2025 + ("*" if r.ten_moi_2025 in changed else ""), (p.x + dx, p.y + dy),
                    ha="center", va="center", fontsize=8 if mode == "center" else 7.5, color="#111111",
                    fontweight="bold" if r.ten_moi_2025 in changed else "normal")
    ax.set_axis_off()
axes[0].set_title("Toàn thành phố (khung nét đứt: vùng ở hình giữa)", fontsize=11)
axes[1].set_title("Nội thành (khung chấm: vùng trung tâm ở hình phải)", fontsize=11)
axes[2].set_title("Trung tâm: Hải Châu và Thanh Khê", fontsize=11)
handles = [Patch(facecolor=col[q], edgecolor="white", label=q) for q in order]
fig.legend(handles=handles, loc="lower center", ncol=7, frameon=False, fontsize=10, title="Quận/huyện")
fig.suptitle("47 phường/xã Đà Nẵng theo Nghị quyết 1251 (hiệu lực 01/01/2025)", fontsize=14, y=0.98)
fig.text(0.5, 0.075, "Dựng bằng cách gộp 56 phường/xã cũ (ranh giới OSM qua Kontur, 06/2023). Nét chấm: ranh giới phường cũ; "
         "nét đậm: ranh giới quận.\n* và chữ đậm: phường có thay đổi theo nghị quyết. Hai điều chỉnh một phần "
         "(Hòa Minh → Thanh Khê Tây, Thuận Phước → Thanh Bình) chưa thể hiện được.", ha="center", fontsize=9, color="#444444")
plt.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.13, wspace=0.02)
plt.savefig("figures/fig_wards47_map.png", dpi=220, bbox_inches="tight")
print("Đã lưu figures/fig_wards47_map.png")

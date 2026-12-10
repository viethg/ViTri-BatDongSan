# 7a (decision_log điểm 312; docs/w4/SPEC_NHA_DAT_7ABC.md mục 1): điều chế các cột OSM tính từ điểm tiện ích (POI); gộp cách viết của cột hướng nhà.
# Chỉ đổi các cột lấy từ pois.json; mọi cột OSM khác giữ nguyên. Hàm chép từ src/w2/p1_osm_features.py (không sửa bản gốc).
# Kiểm 1: tính lại các cột POI theo định nghĩa CŨ bằng đường này phải khớp data/interim/listing_osm_features_p1.parquet, lệch 0.
# Kiểm 2: kiểm bằng mắt 6 đơn vị → figures/fig_w4_7a_kiem_osm.png (chỉ lưu cục bộ). Không học mô hình ở đây; không dùng y.
# Chạy: python src/w4/w4_7a_osm_dieu_che.py → data/interim/osm_7a_p1.parquet, results/w4/w4_7a_huong_anh_xa.csv, results/w4/log_w4_7a_osm.txt
import json, sys, unicodedata, re
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from eval_lib import ROOT, SEED, load_p1

UTM = 32649
FD = ROOT / "data/external/osm/features"
LOG = open(ROOT / "results/w4/log_w4_7a_osm.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

# ---------- điểm lấy mẫu, đơn vị, phường (như p1_osm_features.py) ----------
pts = gpd.read_file(ROOT / "data/interim/unit_points_p1.gpkg").to_crs(UTM)
units = gpd.read_file(ROOT / "data/interim/units_geom_p1.gpkg").to_crs(UTM)
XY = np.c_[pts.geometry.x, pts.geometry.y]
say(f"Điểm lấy mẫu: {len(pts):,}; đơn vị: {pts.unit_id.nunique():,}")

# ---------- POI ----------
rows = []
for e in json.load(open(FD / "pois.json", encoding="utf-8"))["elements"]:
    c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
    if c:
        rows.append({"osm_type": e["type"], "osm_id": e["id"], "lat": c["lat"], "lon": c["lon"], **e.get("tags", {})})
poi = pd.DataFrame(rows)
pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
poi["x"], poi["y"] = pxy.x.values, pxy.y.values

def nhom(P, moi):
    col = lambda c: P[c] if c in P else pd.Series(np.nan, index=P.index)
    am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
    G = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
         "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"])}
    if moi:
        G["cho"] = am.eq("marketplace")
        G["sieu_thi"] = sh.isin(["supermarket", "mall", "department_store"])
    else:
        G["cho_sieu_thi"] = am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"])
    G.update({"an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]), "tai_chinh": am.isin(["bank", "atm"]),
              "du_lich": to.notna(), "giai_tri": le.notna(), "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()})
    return G, am, col

def dac_trung_diem(P, moi):
    """Cột POI ở mức điểm lấy mẫu (như p1_osm_features.py; moi=True: định nghĩa 7a)."""
    G, am, col = nhom(P, moi)
    F = pd.DataFrame({"unit_id": pts.unit_id.values})
    for name, mask in G.items():
        tree = cKDTree(P.loc[mask, ["x", "y"]].values)
        for r in (500, 1000):
            F[f"n_{name}_{r}m"] = [len(i) for i in tree.query_ball_point(XY, r)]
    tong = P[np.logical_or.reduce([m.values for m in G.values()])] if moi else P      # 7a: chỉ 10 nhóm, mỗi đối tượng một lần
    F["n_poi_500m"] = [len(i) for i in cKDTree(tong[["x", "y"]].values).query_ball_point(XY, 500)]
    kc = [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"]))]
    kc += [("cho", G["cho"]), ("sieu_thi", G["sieu_thi"])] if moi else [("cho", G["cho_sieu_thi"])]
    for name, mask in kc:
        F[f"kc_{name}_m"] = cKDTree(P.loc[mask, ["x", "y"]].values).query(XY)[0]
    beach = P[col("natural").eq("beach")]
    F["kc_bai_tam_m"] = cKDTree(beach[["x", "y"]].values).query(XY)[0]
    air = P[col("aeroway").eq("aerodrome")]
    air = air[air.get("iata").eq("DAD")] if "iata" in air and air.get("iata").eq("DAD").any() else air
    F["kc_san_bay_m"] = cKDTree(air[["x", "y"]].values).query(XY)[0]
    return F

def gop_don_vi(F, moi):
    feat = [c for c in F.columns if c != "unit_id"]
    g = F.groupby("unit_id"); U = g[feat].mean()
    for c in ["kc_bai_tam_m", "kc_truong_m", "kc_cho_m"] + (["kc_sieu_thi_m"] if moi else []):
        U[c + "_min"] = g[c].min()
    U["n_poi_500m_dolech"] = g["n_poi_500m"].std().fillna(0)
    return U

def ve_tin(U):
    """đơn vị → phường (trung bình trọng số n_tin, điền NaN bằng trung bình cột trong phường) → tin (như p1_osm_features.py)."""
    pw = units.set_index("unit_id")[["ward", "n_tin"]]
    tmp = U.join(pw)
    W = tmp.groupby("ward").apply(lambda x: pd.Series(np.average(x[U.columns].fillna(x[U.columns].mean()), axis=0, weights=x.n_tin), index=U.columns), include_groups=False)
    loc = pd.read_parquet(ROOT / "data/interim/listing_location_p1.parquet").sort_values("scope_row")
    has = loc.unit_id.isin(U.index)
    A = U.reindex(loc.unit_id.where(has)).reset_index(drop=True)
    B = W.reindex(loc.phuong).reset_index(drop=True)[U.columns]
    out = A.where(np.repeat(has.values[:, None], A.shape[1], axis=1), B)
    out.insert(0, "scope_row", loc.scope_row.values); out.insert(1, "id", loc.id.values)
    return out

# ---------- kiểm 1: định nghĩa cũ khớp bản đã lưu ----------
U_cu = gop_don_vi(dac_trung_diem(poi, False), False)
T_cu = ve_tin(U_cu)
goc = pd.read_parquet(ROOT / "data/interim/listing_osm_features_p1.parquet").sort_values("scope_row").reset_index(drop=True)
assert (goc.scope_row.values == T_cu.scope_row.values).all()
COT_CU = [c for c in U_cu.columns]
lech = np.nanmax(np.abs(T_cu[COT_CU].values.astype(float) - goc[COT_CU].values.astype(float)))
nan_khac = int((np.isnan(T_cu[COT_CU].values.astype(float)) != np.isnan(goc[COT_CU].values.astype(float))).sum())
say(f"Kiểm 1: {len(COT_CU)} cột POI tính lại theo định nghĩa cũ so với listing_osm_features_p1: lệch lớn nhất {lech:.2e}; số ô NaN khác nhau {nan_khac}")
assert lech <= 1e-9 and nan_khac == 0, "định nghĩa cũ không tái lập được; dừng"

# ---------- khử trùng lặp node/way ----------
chuan = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s)).lower()).strip() if isinstance(s, str) and s.strip() else None
poi["ten_chuan"] = poi.get("name").map(chuan)
W_ = poi[(poi.osm_type == "way") & poi.ten_chuan.notna()]
N_ = poi[(poi.osm_type == "node") & poi.ten_chuan.notna()]
wt = cKDTree(W_[["x", "y"]].values)
bo, cap = [], []
for i, r in N_.iterrows():
    for j in wt.query_ball_point([r.x, r.y], 50):
        w = W_.iloc[j]
        if w.ten_chuan == r.ten_chuan:
            bo.append(i); cap.append((r.osm_id, w.osm_id, r.get("name"), float(np.hypot(r.x - w.x, r.y - w.y)))); break
G_cu, _, _ = nhom(poi, True)
say(f"\nKhử trùng lặp: {len(bo)} node trùng tên với way trong 50 m bị bỏ (giữ way). Theo nhóm 7a: " +
    ", ".join(f"{k} {int(m.loc[bo].sum())}" for k, m in G_cu.items()))
for nid, wid, ten, d in cap[:20]:
    say(f"  node {nid} ↔ way {wid}: '{ten}', cách {d:.0f} m")
poi_moi = poi.drop(index=bo).reset_index(drop=True)

# ---------- định nghĩa mới ----------
G_moi, _, _ = nhom(poi_moi, True)
say("\nSố đối tượng theo nhóm 7a (sau khử trùng): " + ", ".join(f"{k} {int(m.sum())}" for k, m in G_moi.items()) +
    f"; thuộc ít nhất một nhóm {int(np.logical_or.reduce([m.values for m in G_moi.values()]).sum())} / {len(poi_moi)}")
U_moi = gop_don_vi(dac_trung_diem(poi_moi, True), True)
T_moi = ve_tin(U_moi)
T_moi.to_parquet(ROOT / "data/interim/osm_7a_p1.parquet")
say(f"Đã lưu data/interim/osm_7a_p1.parquet: {len(T_moi):,} tin × {len(U_moi.columns)} cột POI mới; NaN lớn nhất {T_moi[U_moi.columns].isna().mean().max():.4f}")
for c in ["n_cho_500m", "n_sieu_thi_500m", "n_poi_500m", "kc_cho_m", "kc_sieu_thi_m"]:
    say(f"  {c}: trung vị {np.nanmedian(T_moi[c]):.1f}, p90 {np.nanpercentile(T_moi[c], 90):.1f}")
say(f"  so với cũ: n_cho_sieu_thi_500m trung vị {goc.n_cho_sieu_thi_500m.median():.1f}; n_poi_500m cũ trung vị {goc.n_poi_500m.median():.1f}; kc_cho_m cũ trung vị {goc.kc_cho_m.median():.0f}")

# ---------- hướng nhà ----------
b = load_p1()
moi_h = b.huong.str.replace(r"\s*-\s*", " ", regex=True)
H = pd.DataFrame({"cu": b.huong, "moi": moi_h, "cv": b.tap == "cv"}).groupby(["cu", "moi"]).agg(so_tin=("cv", "size"), so_tin_cv=("cv", "sum")).reset_index().sort_values(["moi", "cu"])
H.to_csv(ROOT / "results/w4/w4_7a_huong_anh_xa.csv", index=False, encoding="utf-8-sig")
say(f"\nHướng nhà: {b.huong.nunique()} giá trị → {moi_h.nunique()} giá trị (toàn df_scope_p1). Bảng ánh xạ cũ → mới:")
for r in H.itertuples(): say(f"  {r.cu:<12} → {r.moi:<10} {r.so_tin:6,} tin ({r.so_tin_cv:,} phần CV){'   ← đổi' if r.cu != r.moi else ''}")

# ---------- kiểm 2: bằng mắt 6 đơn vị ----------
rng = np.random.default_rng(SEED)
ch = (U_moi.n_cho_500m - U_cu.n_cho_sieu_thi_500m.reindex(U_moi.index)).abs()
ngau = list(rng.choice(U_moi.index.values, 3, replace=False))
lon = [u for u in ch.sort_values(ascending=False).index if u not in ngau][:3]
_, am_m, col_m = nhom(poi_moi, True)
fig, axs = plt.subplots(2, 3, figsize=(15, 10))
for ax, u in zip(axs.ravel(), ngau + lon):
    p = pts[pts.unit_id == u]; cx, cy = p.geometry.x.mean(), p.geometry.y.mean()
    near = lambda P: P[np.hypot(P.x - cx, P.y - cy) < 1200]
    ax.plot(p.geometry.x, p.geometry.y, "k^", ms=7, label="điểm lấy mẫu của đơn vị")
    for _, q in p.iterrows(): ax.add_patch(plt.Circle((q.geometry.x, q.geometry.y), 500, fill=False, ls=":", lw=.8, color="0.4"))
    cho = near(poi_moi[G_moi["cho"]]); st = near(poi_moi[G_moi["sieu_thi"]]); tl = near(poi_moi[col_m("shop").eq("convenience")])
    dup = near(poi.loc[bo])
    ax.scatter(tl.x, tl.y, s=14, c="0.6", label=f"cửa hàng tiện lợi ({len(tl)})")
    ax.scatter(st.x, st.y, s=40, c="#1f77b4", marker="s", label=f"siêu thị/TTTM ({len(st)})")
    ax.scatter(cho.x, cho.y, s=60, c="#d62728", marker="o", label=f"chợ ({len(cho)})")
    ax.scatter(dup.x, dup.y, s=80, c="none", edgecolors="purple", marker="X", label=f"node bị gộp vào way ({len(dup)})")
    ax.set_xlim(cx - 1200, cx + 1200); ax.set_ylim(cy - 1200, cy + 1200); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{u}\nchợ+siêu thị+tiện lợi cũ {U_cu.n_cho_sieu_thi_500m[u]:.1f} → chợ {U_moi.n_cho_500m[u]:.1f}, siêu thị {U_moi.n_sieu_thi_500m[u]:.1f}\n"
                 f"tổng tiện ích 500 m cũ {U_cu.n_poi_500m[u]:.1f} → mới {U_moi.n_poi_500m[u]:.1f} ({'ngẫu nhiên' if u in ngau else 'chênh lớn'})", fontsize=8)
    ax.legend(fontsize=6, loc="lower left")
    say(f"Kiểm bằng mắt {u}: chợ/siêu thị cũ {U_cu.n_cho_sieu_thi_500m[u]:.2f} → chợ {U_moi.n_cho_500m[u]:.2f}, siêu thị {U_moi.n_sieu_thi_500m[u]:.2f}; "
        f"kc chợ cũ {U_cu.kc_cho_m[u]:.0f} m → mới {U_moi.kc_cho_m[u]:.0f} m; tổng tiện ích {U_cu.n_poi_500m[u]:.2f} → {U_moi.n_poi_500m[u]:.2f}")
fig.suptitle("Kiểm bằng mắt 7a: đối tượng trong 1,2 km quanh đơn vị; vòng chấm = 500 m quanh từng điểm lấy mẫu (giá trị cột là trung bình qua các điểm)", fontsize=10)
fig.tight_layout(); fig.savefig(ROOT / "figures/fig_w4_7a_kiem_osm.png", dpi=200); plt.close(fig)
LOG.close()

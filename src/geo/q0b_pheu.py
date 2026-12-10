# geo_q Q0b: phễu toàn bộ tin có tọa độ (12 nhãn tỉnh ≥ 1.500 tin có tọa độ) + đơn vị + KHÓA tập kiểm tra cuối mới.
# Theo src/kaggle/kg0_pheu.py (bỏ bước "trong TP. HCM cũ") và kg3_don_vi.py (đơn vị = đường có tên không phải hẻm gần nhất ≤ 300 m × phường).
# KHÔNG đọc Description và 4 cột người đăng. Title chỉ để lọc tin cho thuê và kiểm đơn vị giá, không in. Không in dữ liệu từng tin.
# Chạy: python src/geo/q0b_pheu.py → data/interim/geo_q/q_scope.parquet, results/geo/q0_pheu*.csv,
#        data/lockbox/geo_q_test_ids.csv, results/geo/q_khoa_md5.txt (KHÔNG ghi đè nếu khóa đã có)
import sys, os, re, hashlib, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd
from q_lib import LANH_THO, HCM_CU, GOC_DL, SEED, Log, ma_vung
from q_osm import roads, nearest, utm
from street_norm import norm_key

log = Log("results/geo/q0b_log.txt")
KHOA = "data/lockbox/geo_q_test_ids.csv"; MD5F = "results/geo/q_khoa_md5.txt"
t0 = time.time()
log(f"\n===== q0b phễu + khóa {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
SRC = "data/external/kaggle_vn/VN-real-estate-Apr-Sept-2025.csv"
COLS = ["Title", "Price", "Area", "Location", "Listing ID", "Property Type", "Width", "Length", "Bedrooms", "Bathrooms", "Floors",
        "Position", "Direction", "Alley Width", "Road Type", "Latitude", "Longitude", "Province", "Property Type Slug", "Last Updated Date"]
log("md5 file nguồn:", hashlib.md5(open(SRC, "rb").read()).hexdigest())
d = pd.read_csv(SRC, usecols=COLS)
d["ngay"] = pd.to_datetime(d["Last Updated Date"], format="%d/%m/%Y %H:%M", errors="coerce")
NHAN = list(LANH_THO)
rows = []


def buoc(ten, mask, ly_do):
    global d
    mask = np.asarray(mask, bool)
    n0 = d.Province.value_counts()
    d = d[mask].copy()
    n1 = d.Province.value_counts()
    for p in NHAN:
        rows.append(dict(buoc=ten, nhan=p, truoc=int(n0.get(p, 0)), con_lai=int(n1.get(p, 0)), bi_loai=int(n0.get(p, 0) - n1.get(p, 0)), ly_do=ly_do))
    log(f"{ten:<52} còn {len(d):>8,}  loại {int(n0.sum() - len(d)):>8,}  ({ly_do})")


log(f"0. Toàn bộ file: {len(d):,} dòng")
cot = d.Latitude.notna() & d.Longitude.notna()
dem = d[cot].Province.value_counts()
log("Nhãn tỉnh có ≥ 1.500 tin có tọa độ:", {k: int(v) for k, v in dem[dem >= 1500].items()})
assert set(dem[dem >= 1500].index) == set(NHAN), "danh sách 12 nhãn khác đếm của điều phối"
buoc("1. Nhãn tỉnh có ≥ 1.500 tin có tọa độ", d.Province.isin(NHAN), "tỉnh ít tin có tọa độ")
buoc("2. Có tọa độ", d.Latitude.notna() & d.Longitude.notna(), "thiếu Latitude/Longitude")
ok = d.Latitude.between(8, 24) & d.Longitude.between(102, 110)
buoc("3. Tọa độ trong khung Việt Nam", ok, "tọa độ hỏng hoặc đảo lat/lon")
kb = gpd.read_file("data/external/kontur/kontur_boundaries_VN_20230628.gpkg", columns=["name", "admin_level"])
kb = kb[(kb.admin_level == 4)][["name", "geometry"]].reset_index(drop=True)
pt = gpd.GeoDataFrame(geometry=gpd.points_from_xy(d.Longitude, d.Latitude), crs=4326, index=d.index)
j = gpd.sjoin(pt, kb.to_crs(4326), how="left", predicate="within")
j = j[~j.index.duplicated()]
d["vung"] = j["name"].reindex(d.index).values
hop = np.array([isinstance(v, str) and v in LANH_THO[p] for v, p in zip(d.vung, d.Province)])
log(f"   Cách làm: điểm nằm trong đa giác tỉnh cũ (Kontur 2023, admin_level 4) thuộc lãnh thổ tỉnh mới (sáp nhập 07/2025) của nhãn; "
    f"ngoài mọi đa giác {int(d.vung.isna().sum()):,}, trong tỉnh khác lãnh thổ {int((d.vung.notna() & ~hop).sum()):,}")
buoc("4. Tọa độ trong ranh tỉnh (lãnh thổ tỉnh mới của nhãn)", hop, "tọa độ ngoài ranh tỉnh của nhãn")
log("   Loại hình × slug:", pd.crosstab(d["Property Type"], d["Property Type Slug"]).to_dict())
buoc("5. Đất hoặc Nhà riêng (slug dat-tho-cu, nha-mat-pho-mat-tien)",
     d["Property Type"].isin(["Đất", "Nhà riêng"]) & d["Property Type Slug"].isin(["dat-tho-cu", "nha-mat-pho-mat-tien"]),
     "kho xưởng, căn hộ, nhà trọ, văn phòng, khách sạn")
t = d.Title.fillna("").str.lower()
thue = t.str.contains(r"cho thuê|cần thuê", regex=True) & ~t.str.contains(r"\bbán\b", regex=True)
buoc("6. Tin bán", ~thue, "tiêu đề 'cho thuê'/'cần thuê' không có chữ 'bán'")
buoc("7. Giá > 0 và diện tích > 0", (d.Price > 0) & (d.Area > 0), "giá hoặc diện tích thiếu/≤ 0")
m = d.Title.fillna("").str.lower().str.extract(r"(\d+(?:[.,]\d+)?)\s*tỷ")[0].str.replace(",", ".").astype(float)
has = m.notna(); r = (d.Price[has] / 1000) / m[has]
log(f"   Kiểm đơn vị: {int(has.sum()):,} tiêu đề có 'x tỷ'; Price/1000 ÷ x: trung vị {r.median():.3f}, khớp ±10%: {(r.between(0.9, 1.1)).mean():.1%}")
d["gia_m2"] = d.Price / d.Area
buoc("8. Giá/m² trong [0,5; 1.500] triệu", d.gia_m2.between(0.5, 1500), "giá/m² ngoài ngưỡng tuyệt đối")
d = d.sort_values("ngay", ascending=False, kind="stable")
buoc("9. Khử trùng lặp theo Listing ID", ~d["Listing ID"].duplicated(), "trùng Listing ID, giữ bản mới nhất")
key = pd.Series(list(zip(d.Latitude.round(5), d.Longitude.round(5), d.Area, d.Price)), index=d.index)
buoc("10. Khử trùng lặp (tọa độ 5 chữ số, diện tích, giá)", ~key.duplicated(), "cùng tọa độ làm tròn, diện tích, giá; giữ tin mới nhất")
parts = d.Location.fillna("").str.split(",")
d["phuong"] = parts.map(lambda p: next((s.strip() for s in p if re.match(r"^(Phường|Xã|Thị trấn|Đặc khu)\s", s.strip())), None))
buoc("11. Có phường trong Location", d.phuong.notna(), "Location không có Phường/Xã")
d = d.sort_index()
P = pd.DataFrame(rows)
P.to_csv("results/geo/q0_pheu.csv", index=False, encoding="utf-8-sig")
B = P.pivot_table(index="nhan", columns="buoc", values="con_lai", aggfunc="first")
B.to_csv("results/geo/q0_pheu_bang.csv", encoding="utf-8-sig")
log("Phễu theo nhãn tỉnh (số còn lại sau mỗi bước) → results/geo/q0_pheu_bang.csv")
log(B.iloc[:, [0, 3, 4, 9, 10]].to_string())

# ---------- vùng (tỉnh cũ theo tọa độ) ----------
d["hcm_cu"] = d.vung.eq(HCM_CU)
d["vung_ma"] = d.vung.map(ma_vung)
x, y = utm(d.Longitude.values, d.Latitude.values)
d["X"], d["Y"] = x, y
log("Tin theo vùng (tỉnh cũ theo tọa độ):", d.vung.value_counts().to_dict())
ks = pd.read_parquet("data/interim/kaggle/kg_scope.parquet", columns=["listing_id"])
a, b = set(ks.listing_id), set(d.loc[d.hcm_cu, "Listing ID"])
log(f"Đối chiếu kg0 (TP. HCM cũ): kg_scope {len(a):,} tin; geo_q TP. HCM cũ {len(b):,}; chung {len(a & b):,}; chỉ kg0 {len(a - b):,}; chỉ geo_q {len(b - a):,}")

# ---------- đơn vị (như kg3: đường có tên không phải hẻm gần nhất ≤ 300 m × phường) ----------
R = roads()
nh = R[R.co_ten & ~R.hem].reset_index(drop=True)
log(f"Way highway {len(R):,}; có tên {int(R.co_ten.sum()):,}; có tên không phải hẻm {len(nh):,}")
XY = d[["X", "Y"]].values
kc, i_nh = nearest(XY, nh.geometry)
d["kc_khong_hem_m"] = kc
d["ten_khong_hem"] = nh.ten.values[i_nh]
d["phuong_k"] = d.vung_ma + "|" + d.phuong
d["unit"] = np.where(kc <= 300, d.vung_ma + "|" + d.ten_khong_hem.map(lambda v: norm_key(v) if isinstance(v, str) else "") + "|" + d.phuong,
                     d.vung_ma + "|~phuong|" + d.phuong)
vc = d.unit.value_counts()
log(f"Đơn vị: {d.unit.nunique():,}; mức phường {d.unit.str.contains('|~phuong|', regex=False).mean():.1%} tin; "
    f"tin/đơn vị trung vị {vc.median():.0f}, p75 {vc.quantile(.75):.0f}, max {vc.max()}")

# ---------- KHÓA: 20% đơn vị của vùng ngoài TP. HCM cũ, phân tầng theo vùng, seed 42 ----------
moi = ~d.hcm_cu
U = d[moi].groupby("unit").vung.first()
rng = np.random.default_rng(SEED); khoa = []
for v in sorted(U.unique()):
    us = np.array(sorted(U.index[U == v]))
    us = us[rng.permutation(len(us))]
    khoa += list(us[:int(round(0.2 * len(us)))])
d["tap"] = np.where(d.unit.isin(khoa), "kiem_tra", "phat_trien")
assert not (d.hcm_cu & (d.tap == "kiem_tra")).any()
K = d.loc[d.tap == "kiem_tra", ["Listing ID"]].rename(columns={"Listing ID": "listing_id"}).sort_values("listing_id")
if os.path.exists(KHOA):
    cu = pd.read_csv(KHOA)
    assert set(cu.listing_id) == set(K.listing_id), "KHÓA ĐÃ CÓ KHÁC KHÓA TÍNH LẠI → dừng"
    log("Khóa đã có, trùng khóa tính lại; không ghi đè.")
else:
    os.makedirs("data/lockbox", exist_ok=True)
    K.to_csv(KHOA, index=False)
    md5 = hashlib.md5(open(KHOA, "rb").read()).hexdigest()
    open(MD5F, "w", encoding="utf-8").write(f"{KHOA}\nmd5 {md5}\nghi lúc {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                                            f"{len(K)} tin, {len(khoa)} đơn vị (20% đơn vị vùng ngoài TP. HCM cũ, phân tầng theo vùng, seed 42)\n")
    log(f"ĐÃ GHI KHÓA {KHOA}: {len(K):,} tin, {len(khoa):,} đơn vị; md5 {md5}")
T = d.groupby("vung").agg(tin=("unit", "size"), don_vi=("unit", "nunique"), tin_kiem_tra=("tap", lambda s: int((s == "kiem_tra").sum())))
T.to_csv("results/geo/q0_vung.csv", encoding="utf-8-sig")
log("Theo vùng:\n" + T.to_string())
log(f"Phát triển {(d.tap == 'phat_trien').sum():,} tin (TP. HCM cũ {int(d.hcm_cu.sum()):,}); kiểm tra cuối mới {(d.tap == 'kiem_tra').sum():,} tin")
kgk = pd.read_csv("results/kaggle/kg_tap_khoa.csv", usecols=["listing_id"], encoding="utf-8-sig")
d["kg_cu"] = np.where(d["Listing ID"].isin(kgk.listing_id), "khoa_cu", np.where(d["Listing ID"].isin(ks.listing_id), "cv_cu", ""))
out = d.drop(columns=["Title", "Province", "Property Type Slug", "Last Updated Date", "Location", "ngay"]).rename(columns={"Listing ID": "listing_id"})
out["nhan"] = d.Province.values
out = out.reset_index(drop=True)
out.to_parquet(GOC_DL + "q_scope.parquet")
log(f"Đã lưu {GOC_DL}q_scope.parquet ({len(out):,} dòng, {time.time() - t0:.0f} s)")

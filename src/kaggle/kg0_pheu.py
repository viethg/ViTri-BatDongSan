# Phiên ba (dữ liệu Kaggle, TP. HCM): phễu dữ liệu. Prompt: docs/kaggle/PROMPT_PHIEN_BA.md mục 3. Nhật ký: docs/kaggle/NHAT_KY_KG.md (NK1).
# Dữ liệu cá nhân: KHÔNG đọc các cột Agent Name, Avatar, Agent Role, Agent Listing Count; Title chỉ đọc để kiểm đơn vị giá và lọc tin cho thuê,
# không in. Description không đọc. Mọi thứ in ra là số tổng hợp.
# Chạy: python src/kaggle/kg0_pheu.py   → data/interim/kaggle/kg_scope.parquet, results/kaggle/kg0_pheu.csv, log ở results/kaggle/log_kg0.txt
import re, sys, hashlib
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd

SRC = "data/external/kaggle_vn/VN-real-estate-Apr-Sept-2025.csv"
OUT = Path("data/interim/kaggle"); OUT.mkdir(parents=True, exist_ok=True)
RES = Path("results/kaggle"); RES.mkdir(parents=True, exist_ok=True)
COLS = ["Title", "Price", "Area", "Location", "Listing ID", "Property Type", "Width", "Length", "Bedrooms", "Bathrooms", "Floors",
        "Position", "Direction", "Alley Width", "Road Type", "Latitude", "Longitude", "Province", "Property Type Slug", "Scraped At", "Last Updated Date"]
print("md5 file nguồn:", hashlib.md5(Path(SRC).read_bytes()).hexdigest())
d = pd.read_csv(SRC, usecols=COLS)
d["ngay"] = pd.to_datetime(d["Last Updated Date"], format="%d/%m/%Y %H:%M", errors="coerce")
rows = []
def buoc(ten, mask, ly_do):
    global d
    n0 = len(d); d = d[mask].copy()
    rows.append(dict(buoc=ten, con_lai=len(d), bi_loai=n0 - len(d), ly_do=ly_do))
    print(f"{ten:<48} còn {len(d):>8,}  loại {n0 - len(d):>8,}  ({ly_do})")
rows.append(dict(buoc="0. Toàn bộ file", con_lai=len(d), bi_loai=0, ly_do="")); print(f"0. Toàn bộ file: {len(d):,} dòng")

buoc("1. TP. HCM (Province)", d.Province.eq("tp-ho-chi-minh"), "Province khác tp-ho-chi-minh")
buoc("2. Có tọa độ", d.Latitude.notna() & d.Longitude.notna(), "thiếu Latitude/Longitude")
sw = d.Latitude.between(102, 110) & d.Longitude.between(8, 24)
print(f"   (trong đó tọa độ đảo lat/lon: {int(sw.sum())}; không sửa, loại cùng bước 3)")
ok = d.Latitude.between(8, 24) & d.Longitude.between(102, 110)
print(f"   tọa độ ngoài khung Việt Nam (lat 8–24, lon 102–110, gồm giá trị hỏng): {int((~ok).sum())}")
# khung TP. HCM cũ: đa giác Kontur 2023 (trước sáp nhập 01/07/2025), admin_level 4 "Thành phố Hồ Chí Minh"
kb = gpd.read_file("data/external/kontur/kontur_boundaries_VN_20230628.gpkg")
hcm = kb[(kb.admin_level == 4) & kb["name"].eq("Thành phố Hồ Chí Minh")].geometry.union_all()
pt = gpd.GeoSeries(gpd.points_from_xy(d.Longitude.where(ok, 0), d.Latitude.where(ok, 0)), crs=4326, index=d.index)
inside = ok & pt.within(hcm)
mnx, mny, mxx, mxy = hcm.bounds
in_bbox = ok & d.Longitude.between(mnx, mxx) & d.Latitude.between(mny, mxy)
print(f"   trong hình chữ nhật bao TP. HCM cũ: {int(in_bbox.sum()):,}; trong đa giác: {int(inside.sum()):,} (hình chữ nhật gồm cả phần Bình Dương, Long An, Đồng Nai)")
buoc("3. Tọa độ trong TP. HCM cũ (đa giác Kontur 2023)", inside, "tọa độ hỏng, đảo, hoặc ngoài ranh TP. HCM cũ (Bình Dương, BR-VT…)")
print("   Loại hình trước bước 4:", d["Property Type"].value_counts().to_dict())
buoc("4. Loại hình Đất hoặc Nhà riêng", d["Property Type"].isin(["Đất", "Nhà riêng"]), "kho xưởng, căn hộ, nhà trọ, văn phòng, khách sạn")
# tin bán: slug là danh mục bán (dat-tho-cu, nha-mat-pho-mat-tien); kiểm thêm tiêu đề có 'cho thuê' mà không có 'bán'
t = d.Title.fillna("").str.lower()
thue = t.str.contains(r"cho thuê|cần thuê", regex=True) & ~t.str.contains(r"\bbán\b", regex=True)
print("   Slug:", d["Property Type Slug"].value_counts().to_dict(), f"| tiêu đề 'cho thuê' không có 'bán': {int(thue.sum())}",
      f"| tiêu đề có cả 'thuê' và 'bán': {int((t.str.contains('thuê') & t.str.contains(r'\bbán\b', regex=True)).sum())} (giữ)")
buoc("5. Tin bán", ~thue, "tiêu đề 'cho thuê'/'cần thuê' không có chữ 'bán'")
buoc("6. Giá > 0 và diện tích > 0", (d.Price > 0) & (d.Area > 0), "giá hoặc diện tích thiếu/≤ 0")

# kiểm đơn vị Price (triệu đồng): so với số 'x tỷ' trong tiêu đề (chỉ in tỉ lệ khớp)
m = d.Title.fillna("").str.lower().str.extract(r"(\d+(?:[.,]\d+)?)\s*tỷ")[0].str.replace(",", ".").astype(float)
has = m.notna()
r = (d.Price[has] / 1000) / m[has]
print(f"   Kiểm đơn vị: {int(has.sum()):,} tiêu đề có 'x tỷ'; Price/1000 ÷ x: trung vị {r.median():.3f}, "
      f"khớp ±10%: {(r.between(0.9, 1.1)).mean():.1%}, lệch ~1000 lần: {(r.between(900, 1100) | r.between(0.0009, 0.0011)).mean():.1%}")

d["gia_m2"] = d.Price / d.Area                      # triệu đồng/m²
q = d.gia_m2.quantile([.01, .5, .99])
print(f"   giá/m² (triệu): p1 {q[.01]:.2f}, trung vị {q[.5]:.2f}, p99 {q[.99]:.2f}")
buoc("7. Giá/m² trong [0,5; 1.500] triệu", d.gia_m2.between(0.5, 1500), "giá/m² ngoài ngưỡng tuyệt đối (PROTOCOL 1.2)")
d = d.sort_values("ngay", ascending=False, kind="stable")
buoc("8. Khử trùng lặp theo Listing ID", ~d["Listing ID"].duplicated(), "trùng Listing ID, giữ bản cập nhật mới nhất")
key = list(zip(d.Latitude.round(5), d.Longitude.round(5), d.Area, d.Price))
buoc("9. Khử trùng lặp (tọa độ 5 chữ số, diện tích, giá)", ~pd.Series(key, index=d.index).duplicated(), "cùng tọa độ làm tròn, diện tích, giá; giữ tin mới nhất")

# phường (và tên đường nếu có) từ Location: "[Đường X,]Phường/Xã Y,TP. Hồ Chí Minh(Mới)"
parts = d.Location.fillna("").str.split(",")
d["phuong"] = parts.map(lambda p: next((s.strip() for s in p if re.match(r"^(Phường|Xã|Thị trấn|Đặc khu)\s", s.strip())), None))
d["duong_location"] = parts.map(lambda p: next((s.strip() for s in p if re.match(r"^(Đường|Phố)\s", s.strip())), None))
print(f"   Location: có phường {d.phuong.notna().mean():.1%} ({d.phuong.nunique()} phường/xã); có tên đường {d.duong_location.notna().mean():.1%} (chỉ ghi nhận, không dùng)")
print("   Location có hậu tố '(Mới)':", f"{d.Location.str.contains(r'\(Mới\)', regex=True).mean():.1%}")
buoc("10. Có phường trong Location", d.phuong.notna(), "Location không có Phường/Xã")
d = d.sort_index()
print("\nPhạm vi cuối:", len(d), "| loại:", d["Property Type"].value_counts().to_dict(), "| Position:", d.Position.value_counts(dropna=False).to_dict())
print("Ngày cập nhật: từ", d.ngay.min(), "đến", d.ngay.max(), "| theo tháng:", d.ngay.dt.to_period("M").value_counts().sort_index().to_dict())
print("Tỉ lệ có giá trị:", d[["Width", "Length", "Bedrooms", "Bathrooms", "Floors", "Direction", "Position", "Alley Width", "Road Type"]].notna().mean().round(3).to_dict())
print("Alley Width theo Position (trung vị, n):", d.groupby(d.Position.fillna("thiếu"))["Alley Width"].agg(["median", "count"]).to_dict())
q = d.gia_m2.quantile([.25, .5, .75]); print(f"giá/m² phạm vi cuối (triệu): p25 {q[.25]:.1f}, trung vị {q[.5]:.1f}, p75 {q[.75]:.1f}")
out = d.drop(columns=["Title", "Province", "Property Type Slug", "Last Updated Date"]).rename(columns={"Listing ID": "listing_id"})
out.to_parquet(OUT / "kg_scope.parquet")
pd.DataFrame(rows).to_csv(RES / "kg0_pheu.csv", index=False, encoding="utf-8-sig")
print("Đã lưu", OUT / "kg_scope.parquet", "md5", hashlib.md5((OUT / "kg_scope.parquet").read_bytes()).hexdigest())

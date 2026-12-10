"""geo_thua bước 0: chọn ĐÚNG 50 tin nhà riêng/đất, TP. HCM cũ, phần phát triển bộ thứ hai (seed 42).
Loại id tập kiểm tra cuối geo_q bằng file khóa (chỉ đọc cột listing_id). Ghi danh sách TRƯỚC khi gọi API.
Ra: results/geo/th_mau.csv (thu_tu, listing_id, loai) ; data/raw/geo_thua/mau_toa.csv (thêm lat, lon, dien_tich_tin; ngoài git)
Chạy: python src/geo/th0_mau.py"""
import os
import pandas as pd
d = pd.read_parquet("data/interim/geo_q/q_scope.parquet",
                    columns=["listing_id", "tap", "hcm_cu", "Property Type", "Area", "Latitude", "Longitude"])
khoa = set(pd.read_csv("data/lockbox/geo_q_test_ids.csv", usecols=["listing_id"]).listing_id)
n0 = len(d)
d = d[d.tap.eq("phat_trien")]; n1 = len(d)
d = d[~d.listing_id.isin(khoa)]; n2 = len(d)
d = d[d.hcm_cu.fillna(False)]; n3 = len(d)
d = d[d["Property Type"].isin(["Nhà riêng", "Đất"])]; n4 = len(d)
d = d[d.Area.gt(0) & d.Latitude.notna() & d.Longitude.notna()]; n5 = len(d)
print(f"toan bo {n0} -> phan phat trien {n1} -> bo id khoa {n2} -> TP.HCM cu {n3} -> nha rieng/dat {n4} -> co dien tich, toa do {n5}")
m = d.sample(n=50, random_state=42).reset_index(drop=True)
m["thu_tu"] = range(1, 51)
m["loai"] = m["Property Type"].map({"Nhà riêng": "nha_rieng", "Đất": "dat"})
m["listing_id"] = m.listing_id.astype("int64")
m[["thu_tu", "listing_id", "loai"]].to_csv("results/geo/th_mau.csv", index=False, encoding="utf-8-sig")
os.makedirs("data/raw/geo_thua", exist_ok=True)
m.rename(columns={"Latitude": "lat", "Longitude": "lon", "Area": "dien_tich_tin"})[
    ["thu_tu", "listing_id", "loai", "lat", "lon", "dien_tich_tin"]].to_csv("data/raw/geo_thua/mau_toa.csv", index=False, encoding="utf-8-sig")
print("mau", len(m), m.loai.value_counts().to_dict())

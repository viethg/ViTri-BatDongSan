# Tuần 2, (a) chuẩn hóa tên đường và (e) mẫu gán nhãn. Không sửa df_scope.parquet.
# Chạy từ thư mục dự án: python src/w2/step_a_e.py
# Đầu ra: data/interim/street_keys.csv, data/interim/scope_ids.csv, data/labels/label_sample.csv
import sys, unicodedata
import pandas as pd
sys.path.insert(0, "src/lib")
from street_norm import norm_key, strip_accents, is_numeric_name

SEED = 42
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
d = pd.read_parquet("df_scope.parquet")
print("Số tin df_scope:", len(d))

# ---------- (a) Chuẩn hóa tên đường ----------
d["street_nfc"] = d.street_name.map(NFC)
d["street_key"] = d.street_name.map(norm_key)
d["ward_nfc"] = d.ward_name.map(NFC)
print("Tin có khóa đường rỗng sau chuẩn hóa:", (d.street_key == "").sum())

n_raw = d.street_name.nunique(); n_nfc = d.street_nfc.nunique(); n_key = d.street_key.nunique()
u_raw = d.groupby(["street_name", "ward_name"]).ngroups
u_key = d.groupby(["street_key", "ward_nfc"]).ngroups
print(f"Số tên đường: gốc {n_raw:,} → sau NFC {n_nfc:,} → sau khóa chuẩn hóa {n_key:,}")
print(f"Số đơn vị đường × phường: gốc {u_raw:,} → sau chuẩn hóa {u_key:,} (giảm {u_raw-u_key:,})")
for k in [10]:
    s_raw = (d.groupby(["street_name", "ward_name"]).size() >= k).sum()
    s_key = (d.groupby(["street_key", "ward_nfc"]).size() >= k).sum()
    print(f"Đơn vị có ≥{k} tin: gốc {s_raw:,} → sau chuẩn hóa {s_key:,}")

# bảng ánh xạ tên gốc → khóa
sk = (d.groupby(["street_name", "street_key"]).size().rename("n_tin").reset_index()
        .sort_values(["street_key", "n_tin"], ascending=[True, False]))
sk["is_numeric"] = sk.street_name.map(is_numeric_name)
sk.to_csv("data/interim/street_keys.csv", index=False, encoding="utf-8-sig")
print("Đã lưu data/interim/street_keys.csv:", len(sk), "dòng")

# Khóa gộp nhiều tên gốc: ví dụ có gộp đúng không
multi = sk.groupby("street_key").filter(lambda g: len(g) > 1)
print(f"\nKhóa gộp ≥2 tên gốc: {multi.street_key.nunique():,} khóa, {len(multi):,} tên gốc")
top = multi.groupby("street_key").n_tin.sum().sort_values(ascending=False).head(15).index
for k in top:
    g = multi[multi.street_key == k]
    print(f"  [{k}] ← " + " | ".join(f"{a} ({b})" for a, b in zip(g.street_name, g.n_tin)))

# Đáng ngờ: khóa gộp các tên khác nhau KHÔNG chỉ vì dấu/hoa thường/tiền tố, mà vì bỏ dấu thanh (vd 'Lê Lai' ≠ 'Lê Lài')
def light(s):  # chuẩn hóa nhẹ: NFC, chữ thường, bỏ tiền tố "đường", gộp khoảng trắng; GIỮ dấu
    s = NFC(s).lower().replace("hoà", "hòa").replace("oà", "òa").replace("uỳ", "ùy")
    for p in ("đường ", "phố "):
        if s.startswith(p): s = s[len(p):]
    return " ".join(s.split())
sk["light"] = sk.street_name.map(light)
coll = sk.groupby("street_key").light.nunique()
coll = coll[coll > 1].index
print(f"\nKhóa gộp các tên còn khác nhau sau chuẩn hóa nhẹ (giữ dấu): {len(coll)} khóa")
for k in list(coll)[:30]:
    g = sk[sk.street_key == k]
    print(f"  [{k}] ← " + " | ".join(f"{a} ({b})" for a, b in zip(g.street_name, g.n_tin)))

# ---------- (e) Mẫu gán nhãn 150 tin ----------
# id = vị trí dòng trong data/raw/danang_raw.parquet (nối ngược về tin gốc); lấy bằng khóa nội dung
cols = ["name", "description", "price", "area", "published_at", "street_name", "ward_name"]
r = pd.read_parquet("data/raw/danang_raw.parquet", columns=cols).reset_index(names="raw_row")
# Đổi ngày đúng như notebook R2 (sửa 08/11/2026: format ISO8601, không còn NaT) để khóa khớp với df_scope
r["published_at"] = pd.to_datetime(r.published_at, format="ISO8601", errors="coerce")
m = d[cols].reset_index(names="scope_row").merge(r, on=cols, how="left")
nmap = m.groupby("scope_row").raw_row.nunique()
print(f"\nNối df_scope → danang_raw (khóa 7 cột): {int((nmap >= 1).sum()):,}/{len(d):,} khớp | "
      f"khớp >1 dòng gốc (nội dung y hệt, ngày NaT): {int((nmap > 1).sum())}")
assert m.raw_row.notna().all()
ambiguous = set(nmap[nmap > 1].index)
ids = m.groupby("scope_row").raw_row.min().reset_index().astype(int)   # lấy dòng gốc nhỏ nhất, xác định
ids["nhieu_dong_goc"] = ids.scope_row.isin(ambiguous)
ids.to_csv("data/interim/scope_ids.csv", index=False)
d["raw_row"] = ids.sort_values("scope_row").raw_row.values

d["nhom"] = d.property_type_name.map(lambda t: "Đất" if t == "Đất" else "Nhà")
pool = d[~d.index.isin(ambiguous)]                                   # bỏ tin nối mơ hồ khỏi mẫu
samp = pd.concat([pool[pool.nhom == g].sample(75, random_state=SEED) for g in ["Nhà", "Đất"]])
samp = samp.sample(frac=1, random_state=SEED)  # trộn thứ tự để người gán không gặp theo khối
out = pd.DataFrame({"id": "r" + samp.raw_row.astype(str), "name": samp.name.values,
                    "description": samp.description.values, "property_type_name": samp.property_type_name.values})
# Mẫu gán nhãn phải cố định (nhãn tay gắn với id): nếu đã có file và mọi id còn trong phạm vi thì GIỮ NGUYÊN, không ghi đè.
from pathlib import Path
if Path("data/labels/label_sample.csv").exists():
    old_ids = pd.read_csv("data/labels/label_sample.csv").id
    con = old_ids.isin("r" + ids.raw_row.astype(str)).sum()
    assert con == len(old_ids), f"Mẫu cũ có {len(old_ids)-con} tin ra khỏi phạm vi: cần quyết định lại"
    out = pd.read_csv("data/labels/label_sample.csv")
    print(f"Giữ nguyên data/labels/label_sample.csv: {len(out)} tin, {con} id còn trong phạm vi | loại hình:", out.property_type_name.value_counts().to_dict())
else:
    out.to_csv("data/labels/label_sample.csv", index=False, encoding="utf-8-sig")
    print("Đã lưu data/labels/label_sample.csv:", len(out), "tin |", samp.nhom.value_counts().to_dict(),
          "| loại hình:", samp.property_type_name.value_counts().to_dict())
print("Độ dài mô tả (ký tự): trung vị", int(out.description.str.len().median()), "| min", int(out.description.str.len().min()))
print("id: 'r<số>' = dòng thứ <số> (đếm từ 0) của data/raw/danang_raw.parquet; data/interim/scope_ids.csv nối dòng df_scope ↔ danang_raw")

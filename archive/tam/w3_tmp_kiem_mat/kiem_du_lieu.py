# Đếm nhanh: dữ liệu hiện có cho phép làm gì (chỉ đọc; không học mô hình; không tải gì).
# Chỉ thống kê trên PHẦN CV của df_scope_p1 (bỏ tập kiểm tra cuối theo W2/eval/lockbox_ids.csv), trừ câu 5 (đếm toàn bộ dữ liệu thô).
# Chạy: PYTHONIOENCODING=utf-8 python W3/tmp_kiem_mat/kiem_du_lieu.py
import glob, os, re, json, unicodedata
import numpy as np, pandas as pd, pyarrow.parquet as pq

HF = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet"))
NFC = lambda s: unicodedata.normalize("NFC", str(s))

# ---------- 1. schema bản toàn quốc: có cột ảnh/URL không ----------
cols = pq.ParquetFile(HF[0]).schema_arrow.names
print("1) Số shard:", len(HF), "| cột:", cols)
anh = [c for c in cols if re.search(r"(?i)image|img|photo|anh|url|link|thumb|media", c)]
print("   cột tên giống ảnh/URL:", anh)
s = pd.read_parquet("df_scope_p1.parquet")
lock = set(pd.read_csv("W2/eval/lockbox_ids.csv").scope_row)
grp = pd.read_parquet("W2/eval/groups_p1.parquet")
print("   cột groups_p1:", list(grp.columns))
# scope_row ↔ chỉ số dòng của df_scope_p1 (kiểm)
cv_rows = sorted(set(grp.scope_row) - lock)
cv = s.iloc[cv_rows].copy(); print("   phần CV:", len(cv))
txt = (cv.name.fillna("") + " " + cv.description.fillna(""))
for k, p in [("http", r"https?://"), (".jpg/.png", r"(?i)\.(jpe?g|png|webp)\b"), ("chữ 'ảnh'", r"(?i)\bảnh\b|hình ảnh")]:
    print(f"   văn bản có {k}: {txt.str.contains(p).mean():.2%}")

# ---------- 2. tên dự án ----------
pj = cv.project_name.fillna("").map(NFC).str.strip()
co = pj != ""
print(f"\n2) project_name có giá trị: {co.sum():,}/{len(cv):,} ({co.mean():.2%}); số tên khác nhau: {pj[co].str.lower().nunique():,}")
print("   theo loại hình (tỉ lệ có tên dự án):", cv.assign(c=co).groupby("property_type_name").c.agg(["mean", "size"]).round(4).to_dict("index"))
vc = pj[co].str.lower().value_counts(); print(f"   10 dự án nhiều tin nhất chiếm {vc.head(10).sum() / co.sum():.1%} số tin có tên dự án; dự án có 1 tin: {(vc == 1).sum():,}")
# khớp với OSM có sẵn: mọi phần tử có tag name trong data_ext/osm/features/*.json + đường có tên
def norm(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); x = "".join(ch for ch in x if unicodedata.category(ch) != "Mn").replace("đ", "d")
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|du an|chung cu|can ho|toa|the|khu)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
ten_osm = {}
for f in glob.glob("data_ext/osm/features/*.json"):
    for e in json.load(open(f, encoding="utf-8"))["elements"]:
        t = e.get("tags", {})
        for k in ("name", "name:vi", "alt_name", "old_name"):
            if t.get(k):
                ten_osm.setdefault(norm(t[k]), set()).add(os.path.basename(f))
print(f"   tên OSM (mọi lớp đã tải, đã chuẩn hóa): {len(ten_osm):,}; nguồn: {sorted({b for v in ten_osm.values() for b in v})}")
duan = pd.Series(vc.index)
dn = duan.map(norm)
khop_dung = dn.map(lambda x: len(x) >= 4 and x in ten_osm)
khop_chua = dn.map(lambda x: len(x) >= 6 and any(x in k for k in ten_osm if len(k) >= 6)) & ~khop_dung
w = vc.values
print(f"   khớp ĐÚNG tên (sau chuẩn hóa): {khop_dung.sum():,}/{len(duan):,} dự án ({khop_dung.mean():.1%}); theo tin: {w[khop_dung.values].sum() / w.sum():.1%}")
print(f"   thêm khớp 'tên dự án nằm trong tên OSM' (lỏng, chưa kiểm tay): {khop_chua.sum():,} dự án; theo tin: {w[khop_chua.values].sum() / w.sum():.1%}")
print("   ví dụ khớp đúng:", list(duan[khop_dung].head(8)))
print("   ví dụ khớp lỏng:", list(duan[khop_chua].head(8)))

# ---------- 3. vị trí chi tiết hơn đường × phường ----------
print("\n3) Cột địa chỉ chi tiết trong schema:", [c for c in cols if re.search(r"(?i)address|addr|dia_chi|house_number|lat|lon|coord|location|alley", c)])
st = cv.street_name.fillna("")
pat = {
    "số nhà trước tên đường trong street_name (vd '12 Lê Lợi')": (st, r"^\s*\d+[a-zA-Z]?\s+\D"),
    "kiệt/hẻm/ngõ trong street_name": (st, r"(?i)\b(kiệt|kiet|hẻm|hem|ngõ|ngo)\b|^k\s?\d"),
    "kiệt/hẻm kèm số trong tiêu đề+mô tả (vd 'kiệt 123', 'K123/45')": (txt, r"(?i)\b(kiệt|hẻm|ngõ)\s*(số\s*)?\d+|\bk\d{1,4}(/\d+)+"),
    "số nhà dạng 'số 12 <đường>' / 'nhà số 12' trong tiêu đề+mô tả": (txt, r"(?i)\b(nhà\s+)?số\s+\d+[a-z]?\s+(đường\s+)?[A-ZĐ]"),
    "cụm 'mặt tiền' trong tiêu đề+mô tả": (txt, r"(?i)mặt tiền"),
    "cụm 'kiệt/hẻm/ngõ' bất kỳ trong tiêu đề+mô tả": (txt, r"(?i)\b(kiệt|hẻm|ngõ)\b"),
}
for k, (ser, p) in pat.items():
    print(f"   {k}: {ser.str.contains(p, regex=True).mean():.2%}")
print("   5 ví dụ street_name có chữ số:", list(st[st.str.contains(r"\d")].sample(5, random_state=42)))

# ---------- 4. lịch sử đăng tin ----------
print("\n4) Cột thời gian/định danh trong schema:", [c for c in cols if re.search(r"(?i)date|time|_at$|id$|update|creat|expire|view|seller|user|agent|contact|phone", c)])
print("   cột groups_p1 (bảng nhóm trùng có sẵn):", list(grp.columns))
for f in ["W2/eval/g2_c_san_nhieu_tai_san.parquet", "W2/eval/dup_groups_p1.parquet"]:
    print("  ", f, os.path.exists(f))

# ---------- 5. chung cư, Hà Nội, TP. HCM ----------
pt = pd.concat([pd.read_parquet(f, columns=["province_name", "property_type_name"]) for f in HF])
print(f"\n5) Bản toàn quốc trong bộ nhớ đệm: {len(pt):,} tin")
print(pt.province_name.value_counts().head(6).to_string())
print(pt.property_type_name.value_counts().to_string())
raw = pd.read_parquet("danang_raw.parquet", columns=["property_type_name"])
print("   danang_raw theo loại hình:\n" + raw.property_type_name.value_counts().to_string())

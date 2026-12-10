import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
def md(s): C.append(nbf.v4.new_markdown_cell(s.strip("\n")))
def code(s): C.append(nbf.v4.new_code_cell(s.strip("\n")))

md("""
# R2 — Phễu dữ liệu và kiểm tra khử trùng lặp (Đà Nẵng)

**Định nghĩa phạm vi DUY NHẤT (`df_scope`)** — dùng lại cho mọi bước sau:
tin **bán** (không phải cho thuê) ở Đà Nẵng, loại hình **Đất / Nhà / Biệt thự-Nhà liền kề / Shophouse** (bỏ căn hộ chung cư),
có **giá > 0 và diện tích > 0**, có **đủ tên đường và phường**, giá/m² nằm trong **[p1, p99] theo loại hình**, và đã **khử trùng lặp (phiên bản chặt)**.

Đơn vị giá: dữ liệu gốc là **đồng** (chuỗi). Giá/m² đổi sang **triệu đồng/m²** = giá / diện tích / 1e6.
Seed = 42. Notebook này **chưa vẽ hình nào** — chờ người dùng duyệt code khử trùng lặp và 20 nhóm trùng.
""")

code("""
import re, glob, inspect, unicodedata
from pathlib import Path
import numpy as np, pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
np.random.seed(SEED)
pd.set_option("display.width", 250, "display.max_colwidth", 110, "display.max_columns", 30, "display.max_rows", 200)

ROOT = Path.cwd()
HF_GLOB = str(Path.home() / ".cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")
print("Thư mục làm việc:", ROOT)

def rx(series, pat):
    # Khớp regex bằng module re của Python (Unicode). KHÔNG dùng str.contains vì pandas 3 dùng RE2,
    # trong đó \\b chỉ hiểu ASCII nên không khớp 'thuê', 'bán', 'đường'.
    return series.fillna("").astype(object).map(lambda t: re.search(pat, t) is not None)
""")

md("## Bước 0 — Lọc Đà Nẵng từ bộ HF, lưu `data/raw/danang_raw.parquet`")
code("""
RAW = ROOT / "data/raw/danang_raw.parquet"
if RAW.exists():
    raw = pd.read_parquet(RAW)
    print("Đọc lại từ", RAW.name)
else:
    shards = sorted(glob.glob(HF_GLOB))
    print("Số shard:", len(shards))
    raw = pd.concat([pd.read_parquet(f, filters=[("province_name", "==", "Đà Nẵng")]) for f in shards], ignore_index=True)
    raw.to_parquet(RAW)
print("Số dòng:", f"{len(raw):,}", "| kỳ vọng 185,973 | khớp:", len(raw) == 185_973)
print("Các cột thực:", list(raw.columns))
print(raw.dtypes.to_string())
print("\\nCác giá trị province_name:", raw.province_name.unique().tolist())
""")

md("### Chuẩn bị: đổi `price` (chuỗi) sang số, `published_at` sang ngày")
code("""
df0 = raw.copy()
df0["price_vnd"] = pd.to_numeric(df0["price"], errors="coerce")
df0["published_at"] = pd.to_datetime(df0["published_at"], format="ISO8601", errors="coerce")  # sửa 08/11/2026: không có format thì ngày thiếu phần lẻ giây thành NaT
print("price: NaN gốc =", df0.price.isna().sum(), "| chuỗi không phải số =", (df0.price.notna() & df0.price_vnd.isna()).sum())
print("price = 0:", (df0.price_vnd == 0).sum(), "| price < 0:", (df0.price_vnd < 0).sum())
print("area NaN:", df0.area.isna().sum(), "| area <= 0:", (df0.area <= 0).sum())
print("published_at NaT:", df0.published_at.isna().sum(), "| khoảng:", df0.published_at.min(), "→", df0.published_at.max())
print("Chuỗi rỗng ở street/ward:", (df0.street_name.fillna("").str.strip() == "").sum(), (df0.ward_name.fillna("").str.strip() == "").sum())
""")

md("## R2 — Bước 0 của phễu: toàn bộ Đà Nẵng")
code("""
funnel = []   # (tên bước, số còn lại, số bị loại)
def log_step(name, before, after):
    funnel.append((name, after, before - after))
    print(f"[{name}] trước = {before:,} | sau = {after:,} | bị loại = {before-after:,} ({(before-after)/before:.2%})")

df = df0
funnel.append(("0. Toàn bộ Đà Nẵng", len(df), 0))
print(f"Bước 0: {len(df):,} tin")
""")

md("""
## Bước 1 — Loại tin cho thuê
Bộ dữ liệu **không có cột bán/thuê** nên phải nhận diện qua `name`. Quy tắc dưới đây cố ý **thận trọng**:
chỉ coi là cho thuê khi `name` có “cho thuê / cần thuê / thuê” **và KHÔNG có từ “bán”** (để không loại nhầm “bán nhà đang cho thuê”).
""")
code("""
n = df.name.fillna("")
has_rent = rx(n, r"(?i)\\b(?:cho\\s*thuê|cần\\s*thuê|thuê)\\b")
has_sale = rx(n, r"(?i)\\b(?:bán|sang\\s*nhượng|chuyển\\s*nhượng)\\b")
# Lần thử 1 (SAI, giữ lại để chứng minh): 'có chữ thuê và không có chữ bán' -> loại nhầm tin bán kiểu 'dòng tiền cho thuê 20tr'
rule_v1 = has_rent & ~has_sale
# Quy tắc dùng thật: tên BẮT ĐẦU bằng 'cho thuê / cần thuê / thuê ...' (bỏ ký tự đầu không phải chữ) và không có chữ 'bán'
starts_rent = rx(n, r"(?i)^[\\W_]*(?:cần\\s+|nhận\\s+)?(?:cho\\s*thuê|thuê)\\b")
is_rent = starts_rent & ~has_sale

print("name có 'thuê' ở bất kỳ đâu:", has_rent.sum(), "| trong đó cũng có 'bán/sang nhượng':", (has_rent & has_sale).sum())
print("Quy tắc v1 (có 'thuê' & không 'bán') sẽ loại:", rule_v1.sum(), "→ KHÔNG dùng, vì loại nhầm tin bán ('dòng tiền cho thuê...').")
print("Quy tắc dùng (tên BẮT ĐẦU bằng 'cho thuê/thuê' & không 'bán') loại:", is_rent.sum())
print("Tên có 'thuê' nhưng KHÔNG bị loại (giữ vì là tin bán):", (has_rent & ~is_rent).sum())
print("Phân bố loại hình của tin bị loại:", df[is_rent].property_type_name.value_counts().to_dict())

def show(mask, k=20, title=""):
    print("\\n" + title)
    s = df[mask]
    s = s.sample(min(k, len(s)), random_state=SEED)
    print(s[["name", "property_type_name", "price_vnd", "area"]].to_string())

show(is_rent, 20, "=== 20 ví dụ BỊ LOẠI vì 'cho thuê' ===")
show(~is_rent & ~has_rent, 20, "=== 20 ví dụ tin bán KHÔNG bị loại (name không có 'thuê') ===")
show(has_rent & ~is_rent, 20, "=== 20 ví dụ tên CÓ 'thuê' nhưng GIỮ LẠI (kiểm tra có phải tin bán thật không) ===")
show(rule_v1, 10, "=== 10 ví dụ quy tắc v1 sẽ loại (chứng minh v1 sai) ===")
""")
code("""
# Kiểm tra thêm: tin KHÔNG bị gắn cờ nhưng có thể là cho thuê (giá thấp bất thường, hoặc mô tả mở đầu bằng 'cho thuê')
d = df.description.fillna("").str.slice(0, 120)
desc_rent = rx(d, r"(?i)\\b(?:cho\\s*thuê|cần\\s*cho\\s*thuê)\\b")
low_price = df.price_vnd.between(1, 5e7)
print("Chưa gắn cờ nhưng 120 ký tự đầu mô tả có 'cho thuê':", (desc_rent & ~is_rent).sum())
print("Chưa gắn cờ nhưng 0 < giá < 50 triệu (giá thuê/tháng?):", (low_price & ~is_rent).sum())
show(desc_rent & ~is_rent, 10, "=== 10 ví dụ: mô tả mở đầu 'cho thuê' nhưng name không bị gắn cờ ===")
show(low_price & ~is_rent, 10, "=== 10 ví dụ: giá < 50 triệu, chưa gắn cờ ===")
""")
code("""
before = len(df)
df = df[~is_rent].copy()
log_step("1. Loại tin cho thuê", before, len(df))
""")

md("""
## Bước 2 — Giữ Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse (bỏ căn hộ chung cư)
**Lý do bỏ chung cư** (quyết định phạm vi, có thể đảo lại): (1) đặc trưng khác (không có mặt tiền, độ rộng đường, số tầng của căn nhà…);
(2) thang giá/m² khác hẳn nhà/đất liền thổ; (3) lớp ảnh vệ tinh/OSM cấp (đường × phường) của chung cư mô tả cả tòa nhà, không phải thửa đất.
Số tin chung cư được in bên dưới để bạn cân nhắc.
""")
code("""
print("value_counts property_type_name (sau bước 1):")
print(df.property_type_name.value_counts(dropna=False).to_string())
KEEP = ["Đất", "Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]
n_apt = (df.property_type_name == "Căn hộ chung cư").sum()
print(f"\\nSố tin chung cư bị bỏ: {n_apt:,}")
apt = df[df.property_type_name == "Căn hộ chung cư"]
print("Giá/m² trung vị (triệu đ/m²) — chung cư vs nhà/đất, chỉ tin giá, diện tích > 0:")
tmp = df[(df.price_vnd > 0) & (df.area > 0)].assign(ppm=lambda x: x.price_vnd / x.area / 1e6)
print(tmp.groupby("property_type_name").ppm.median().round(1).to_string())
before = len(df)
df = df[df.property_type_name.isin(KEEP)].copy()
log_step("2. Giữ Đất/Nhà/Biệt thự/Shophouse", before, len(df))
""")

md("""
## Bước 3 — Giá và diện tích > 0
Trước khi lọc: trong các tin thiếu giá hoặc diện tích, bao nhiêu % ghi giá/diện tích trong `description` hoặc `name`?
""")
code("""
bad_price = ~(df.price_vnd > 0)          # NaN hoặc 0 hoặc âm
bad_area = ~(df.area > 0)
bad = bad_price | bad_area
print(f"Thiếu/≤0 giá: {bad_price.sum():,} | thiếu/≤0 diện tích: {bad_area.sum():,} | hợp: {bad.sum():,}")

txt = (df.name.fillna("") + " || " + df.description.fillna(""))
RE_PRICE = r"(?i)\\d[\\d.,]*\\s*(tỷ|tỉ|ty|triệu|tr\\b)"
RE_AREA = r"(?i)\\d[\\d.,]*\\s*(m2|m²|m\\^2|mét\\s*vuông)"
p_in_txt = rx(txt, RE_PRICE)
a_in_txt = rx(txt, RE_AREA)

print("\\n(Các tỷ lệ dưới đây là CẬN TRÊN: chữ 'tỷ/triệu' có thể là giá thuê, doanh thu, giá tham khảo… chứ chưa chắc là giá bán.)")
print(f"Tin thiếu giá ({bad_price.sum():,}): có chữ giá (tỷ/triệu) trong name/description = {(p_in_txt & bad_price).sum():,} ({(p_in_txt & bad_price).sum()/max(bad_price.sum(),1):.1%})")
print(f"Tin thiếu diện tích ({bad_area.sum():,}): có chữ m2 trong name/description = {(a_in_txt & bad_area).sum():,} ({(a_in_txt & bad_area).sum()/max(bad_area.sum(),1):.1%})")
print(f"Tin thiếu CẢ HAI hoặc một: có thể cứu = {((p_in_txt & bad_price) | (a_in_txt & bad_area)).sum():,} / {bad.sum():,}")

def snip(s, pat, w=45):
    m = re.search(pat, s)
    return s[max(0, m.start()-w): m.end()+w].replace("\\n", " ") if m else ""
for lab, mask, pat in [("GIÁ", bad_price & p_in_txt, RE_PRICE), ("DIỆN TÍCH", bad_area & a_in_txt, RE_AREA)]:
    s = df[mask].sample(min(20, mask.sum()), random_state=SEED)
    print(f"\\n=== 20 ví dụ thiếu {lab} nhưng có trong chữ ===")
    out = pd.DataFrame({"price_vnd": s.price_vnd, "area": s.area, "name": s.name.str.slice(0, 70), "trích đoạn": [snip(t, pat) for t in txt.loc[s.index]]})
    print(out.to_string())
""")
code("""
before = len(df)
df = df[(df.price_vnd > 0) & (df.area > 0)].copy()
log_step("3. Giá > 0 và diện tích > 0", before, len(df))
""")

md("## Bước 4 — Đủ tên đường và phường (chỉ đo khả năng suy ra từ mô tả, chưa khôi phục)")
code("""
def blank(s): return s.isna() | (s.fillna("").str.strip() == "")
no_street, no_ward = blank(df.street_name), blank(df.ward_name)
miss = no_street | no_ward
print(f"Thiếu đường: {no_street.sum():,} | thiếu phường: {no_ward.sum():,} | thiếu một trong hai: {miss.sum():,}")

txt = (df.name.fillna("") + " || " + df.description.fillna(""))
# 'đường/phố/mặt tiền' + tên (viết hoa chữ đầu hoặc số), 'phường/P.' + tên
RE_ST = r"(?i)\\b(đường|phố|mặt\\s*tiền|mt|kiệt|hẻm)\\s+[0-9A-ZÀ-Ỹa-zà-ỹ]"
RE_WD = r"(?i)\\b(phường|p\\.)\\s*[0-9A-ZÀ-Ỹa-zà-ỹ]"
st_hint = rx(txt, RE_ST)
wd_hint = rx(txt, RE_WD)
print("\\n(Tỷ lệ suy được TÊN ĐƯỜNG từ mô tả: KHÔNG báo, vì regex bắt nhầm 'đường 10m5' là độ rộng đường.)")
print(f"Trong tin thiếu PHƯỜNG ({no_ward.sum():,}): mô tả/name có cụm 'phường + tên' = {(wd_hint & no_ward).sum():,} ({(wd_hint & no_ward).sum()/max(no_ward.sum(),1):.1%})")
print("(Đây là cận trên thô: có cụm chữ chưa chắc trích đúng được tên.)")
""")
code("""
before = len(df)
df = df[~miss].copy()
log_step("4. Đủ tên đường và phường", before, len(df))
""")

md("## Bước 5 — Loại giá/m² ngoài [p1, p99] theo loại hình")
code("""
df["ppm"] = df.price_vnd / df.area / 1e6        # triệu đồng / m²
q = df.groupby("property_type_name").ppm.quantile([0.01, 0.99]).unstack()
q.columns = ["p1", "p99"]
print("Ngưỡng giá/m² (triệu đồng/m²) theo loại hình:"); print(q.round(2).to_string())
lo = df.property_type_name.map(q.p1); hi = df.property_type_name.map(q.p99)
out_mask = (df.ppm < lo) | (df.ppm > hi)
print("\\nBị loại theo loại hình:"); print(df[out_mask].property_type_name.value_counts().to_string())
print("Thấp hơn p1:", (df.ppm < lo).sum(), "| cao hơn p99:", (df.ppm > hi).sum())
print("\\nVí dụ bị loại (5 thấp, 5 cao):")
cols = ["name", "property_type_name", "price_vnd", "area", "ppm"]
print(df[df.ppm < lo].sample(5, random_state=SEED)[cols].to_string())
print(df[df.ppm > hi].sample(5, random_state=SEED)[cols].to_string())
""")
code("""
before = len(df)
df = df[~out_mask].copy()
df_nodedup = df.copy()
log_step("5. Giá/m² trong [p1, p99] theo loại", before, len(df))
""")

md("""
## Bước 6 — Khử trùng lặp (bước đáng ngờ nhất)
Dưới đây in **đúng đoạn code** của quy tắc. Hai phiên bản:
- **(a) chặt**: mô tả chuẩn hóa **giống hệt** (chuẩn hóa KHÔNG xóa chữ số; mô tả ≥ 50 ký tự mới được so), **hoặc** cùng (đường, phường, giá, diện tích). Hai điều kiện nối bắc cầu thành nhóm; mỗi nhóm giữ tin **mới nhất** theo `published_at`.
- **(b) lỏng** (*tái dựng theo giả thuyết nghi vấn, KHÔNG phải code cũ vì tôi không đọc `old/`*): chuẩn hóa mô tả bằng cách **xóa chữ số**, dùng cùng điều kiện (đường, phường, giá) bỏ diện tích.
""")
code("""
DEDUP_SRC = r'''
def norm_text(s, keep_digits=True):
    # Chuẩn hóa: NFC, chữ thường, ký tự không phải chữ/số -> khoảng trắng, gộp khoảng trắng.
    # keep_digits=True: GIỮ chữ số (số nhà, diện tích, giá nằm trong chữ số).
    s = unicodedata.normalize("NFC", s if isinstance(s, str) else "").lower()
    s = re.sub(r"[\\W_]+" if keep_digits else r"[\\W_\\d]+", " ", s)
    return re.sub(r"\\s+", " ", s).strip()

def components(n, key_series_list):
    # Union-find: nối các dòng cùng khóa (bỏ khóa None) -> nhãn thành phần liên thông.
    parent = np.arange(n)
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for keys in key_series_list:
        first = {}
        for i, k in enumerate(keys):
            if k is None:
                continue
            j = first.setdefault(k, i)
            if j != i:
                ra, rb = find(i), find(j)
                if ra != rb:
                    parent[rb] = ra
    return np.array([find(i) for i in range(n)])

RE_NUM_STREET = re.compile(r"^\s*(số\s*)?\d+\s*$", re.IGNORECASE)   # tên đường chỉ gồm số: "10", "Số 5"

def dedup_labels(d, strict=True, min_desc_len=50, numeric_guard=False):
    desc = d.description.fillna("").map(lambda s: norm_text(s, keep_digits=strict))
    k_desc = [x if len(x) >= min_desc_len else None for x in desc]
    street = d.street_name.fillna("").str.strip().str.lower()
    ward = d.ward_name.fillna("").str.strip().str.lower()
    if strict:   # cùng (đường, phường, giá, diện tích)
        k_attr = [(a, b, p, ar) for a, b, p, ar in zip(street, ward, d.price_vnd, d.area)]
    else:        # lỏng: bỏ diện tích
        k_attr = [(a, b, p) for a, b, p in zip(street, ward, d.price_vnd)]
    if numeric_guard:   # đường kiểu số: KHÔNG gộp theo thuộc tính, chỉ gộp khi mô tả chuẩn hóa giống nhau
        k_attr = [None if RE_NUM_STREET.match(s) else k for s, k in zip(street, k_attr)]
    return components(len(d), [k_desc, k_attr]), k_desc, k_attr

def dedup(d, strict=True, numeric_guard=False):
    lab, _, _ = dedup_labels(d, strict, numeric_guard=numeric_guard)
    d = d.assign(_grp=lab).sort_values("published_at", kind="stable", na_position="first")
    return d.drop_duplicates("_grp", keep="last").drop(columns="_grp")   # giữ tin mới nhất mỗi nhóm
'''
exec(DEDUP_SRC)
print(DEDUP_SRC)
""")
code("""
# Kiểm thử chuẩn hóa: chữ số không bị xóa
t = "Bán nhà 3 tầng, 85m2, số 29/3 Lê Duẩn, giá 7,5 tỷ"
print("strict :", norm_text(t, True))
print("loose  :", norm_text(t, False))
""")
code("""
df_in = df_nodedup.reset_index(drop=True)
strict = dedup(df_in, strict=True)
loose = dedup(df_in, strict=False)
print(f"Trước khử trùng lặp: {len(df_in):,}")
print(f"(a) CHẶT: còn {len(strict):,} | bỏ {len(df_in)-len(strict):,} ({(len(df_in)-len(strict))/len(df_in):.2%})")
print(f"(b) LỎNG: còn {len(loose):,} | bỏ {len(df_in)-len(loose):,} ({(len(df_in)-len(loose))/len(df_in):.2%})")

# tách riêng từng điều kiện của bản chặt
lab, k_desc, k_attr = dedup_labels(df_in, True)
only_desc = (pd.Series(k_desc).notna() & pd.Series(k_desc).duplicated(keep=False)).values
only_attr = pd.Series(k_attr).duplicated(keep=False).values
print("\\nDòng nằm trong nhóm trùng theo MÔ TẢ chuẩn hóa:", int(only_desc.sum()), "| theo (đường, phường, giá, diện tích):", int(only_attr.sum()), "| cả hai:", int((only_desc & only_attr).sum()))
sizes = pd.Series(lab).value_counts()
print("Phân bố kích thước nhóm (chặt):"); print(sizes.value_counts().sort_index().head(15).to_string())
""")

md("### 20 nhóm trùng ngẫu nhiên (bản chặt) — để người dùng đọc")
code("""
lab, k_desc, k_attr = dedup_labels(df_in, True)
g = pd.Series(lab); sz = g.value_counts()
multi = sz[sz >= 2].index.to_numpy()
pick = np.random.default_rng(SEED).choice(multi, size=20, replace=False)

def show_group(i, gid, members_df, d_series, a_series):
    idx = members_df.index
    same_desc = d_series.loc[idx].map(lambda x: x is not None).all() and d_series.loc[idx].nunique() == 1
    same_attr = a_series.loc[idx].nunique() == 1
    print("=" * 110)
    print(f"NHÓM {i+1} | số tin = {len(idx)} | cùng mô tả chuẩn hóa: {same_desc} | cùng (đường,phường,giá,diện tích): {same_attr}")
    for ix, r in members_df.head(5).iterrows():
        print(f"  - [{ix}] {str(r.published_at)[:10]} | {r.property_type_name} | {r.street_name} / {r.ward_name} | {r.price_vnd/1e9:.3f} tỷ | {r.area} m2 | tầng={r.floor_count} mt={r.frontage_width} đường={r.road_width}")
        print(f"      name: {str(r['name'])[:100]}")
        print(f"      mô tả: {str(r.description)[:170].replace(chr(10), ' ')}")
    if len(idx) > 5: print(f"  ... còn {len(idx)-5} tin nữa")

ds, as_ = pd.Series(k_desc, index=df_in.index), pd.Series(k_attr, index=df_in.index)
for i, gid in enumerate(pick):
    m = df_in[lab == gid].sort_values("published_at")
    show_group(i, gid, m, ds, as_)
""")

md("### Nhóm mà bản LỎNG gộp nhưng bản CHẶT không gộp (10 nhóm) — để xem lỏng gộp nhầm thế nào")
code("""
lab_l, _, _ = dedup_labels(df_in, strict=False)
pair = pd.DataFrame({"s": lab, "l": lab_l})
# nhóm lỏng chứa nhiều hơn 1 nhóm chặt
n_strict_in_loose = pair.groupby("l").s.nunique()
merged_l = n_strict_in_loose[n_strict_in_loose >= 2].index.to_numpy()
print(f"Số nhóm lỏng gộp >= 2 nhóm chặt: {len(merged_l):,} (tin thêm bị bỏ do lỏng: {len(strict)-len(loose):,})")
pick2 = np.random.default_rng(SEED).choice(merged_l, size=min(10, len(merged_l)), replace=False)
for i, gid in enumerate(pick2):
    m = df_in[lab_l == gid].sort_values("published_at")
    print("=" * 110); print(f"NHÓM LỎNG {i+1} | số tin = {len(m)} | số nhóm chặt bên trong = {n_strict_in_loose[gid]}")
    for ix, r in m.head(4).iterrows():
        print(f"  - [{ix}] {r.property_type_name} | {r.street_name} / {r.ward_name} | {r.price_vnd/1e9:.3f} tỷ | {r.area} m2 | {str(r['name'])[:90]}")
""")

md("""
## Bước 6b — Chặt + điều kiện cho tên đường kiểu số (quyết định của người dùng)
Nếu tên đường chỉ gồm số ("10", "Số 5"), tin chỉ được gộp khi **mô tả chuẩn hóa giống nhau** (không gộp theo (đường, phường, giá, diện tích)).
Nếu thay đổi < 5% số tin thì dùng bản mới làm `df_scope`; nếu >= 5% thì DỪNG, không lưu đè, không vẽ hình.
""")
code("""
strict2 = dedup(df_in, strict=True, numeric_guard=True)
is_num = df_in.street_name.fillna("").map(lambda s: RE_NUM_STREET.match(s) is not None)
n_in, n_v1, n_v2 = len(df_in), len(strict), len(strict2)
diff = n_v2 - n_v1
pct_of_in = diff / n_in * 100          # so với số tin trước khử trùng lặp
pct_of_v1 = diff / n_v1 * 100          # so với số tin còn lại của bản chặt cũ
print(f"Tin có tên đường kiểu số: {int(is_num.sum()):,} ({is_num.mean():.2%} của {n_in:,})")
print(f"Trước điều kiện (chặt cũ): còn {n_v1:,}")
print(f"Sau điều kiện (chặt mới) : còn {n_v2:,}")
print(f"Tăng thêm {diff:,} tin = {pct_of_in:.2f}% số tin trước khử trùng lặp = {pct_of_v1:.2f}% số tin còn lại của bản cũ")
PROCEED = max(pct_of_in, pct_of_v1) < 5      # lấy mốc nghiêm ngặt hơn
print("→ Dưới 5%, DÙNG bản mới." if PROCEED else "→ Từ 5% trở lên: DỪNG, giữ bản tạm, không vẽ hình.")
""")

md("## Lưu `df_scope.parquet` (chặt + điều kiện đường số) và `data/processed/df_scope_nodedup.parquet`")
code("""
if PROCEED:
    log_step("6. Khử trùng lặp (chặt + đường số)", len(df_in), len(strict2))
    df_scope = strict2.sort_index().reset_index(drop=True)
    df_scope_nodedup = df_in
    df_scope.to_parquet(ROOT / "df_scope.parquet")
    df_scope_nodedup.to_parquet(ROOT / "data/processed/df_scope_nodedup.parquet")
    ft = pd.DataFrame(funnel, columns=["bước", "còn lại", "bị loại"])
    ft["% mất so với bước trước"] = (ft["bị loại"] / (ft["còn lại"] + ft["bị loại"]) * 100).round(2)
    ft["% còn so với ban đầu"] = (ft["còn lại"] / ft["còn lại"].iloc[0] * 100).round(2)
    print(ft.to_string(index=False))
    ft.to_csv(ROOT / "results/w1/funnel.csv", index=False)
    print("Đã lưu df_scope.parquet:", len(df_scope), "| data/processed/df_scope_nodedup.parquet:", len(df_scope_nodedup))
else:
    print("Bỏ qua lưu và vẽ hình (PROCEED = False).")
""")

md("## Hình R2 (chỉ vẽ khi PROCEED)")
code("""
if PROCEED:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    FIG = ROOT / "figures"; FIG.mkdir(exist_ok=True)
    INK, MUTED, BLUE, ACCENT, GRID = "#1f2937", "#6b7280", "#3b82c4", "#c2410c", "#e5e7eb"
    fmt = lambda x: f"{x:,.0f}".replace(",", ".")      # 185.973

    # ---- Hình 1: phễu 7 bước ----
    labels = ["0. Toàn bộ Đà Nẵng", "1. Loại tin cho thuê", "2. Bỏ căn hộ chung cư", "3. Giá & diện tích > 0",
              "4. Đủ tên đường & phường", "5. Giá/m² trong [p1, p99]", "6. Khử trùng lặp"]
    remain = [f[1] for f in funnel]; lost = [f[2] for f in funnel]
    prev = [remain[0]] + remain[:-1]
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ys = np.arange(len(labels))[::-1]
    worst = 4          # bước lọc hao hụt lớn nhất (bước 6 là khử trùng lặp, không phải lọc)
    ax.barh(ys, remain, color=[ACCENT if i == worst else BLUE for i in range(7)], height=0.62)
    for y, r, l, p, i in zip(ys, remain, lost, prev, range(7)):
        txt = f"{fmt(r)}" if i == 0 else f"{fmt(r)}  (−{fmt(l)}; mất {l/p:.1%} so với bước trước)"
        ax.text(r + 2500, y, txt, va="center", fontsize=9.5, color=INK)
    ax.set_yticks(ys); ax.set_yticklabels(labels, fontsize=10, color=INK)
    ax.set_xlim(0, max(remain) * 1.62)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: fmt(x)))
    ax.set_xlabel("Số tin đăng còn lại", color=MUTED); ax.tick_params(colors=MUTED)
    ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title("Phễu dữ liệu Đà Nẵng: từ 185.973 tin còn 50.xxx tin dùng được".replace("50.xxx", fmt(remain[-1])),
                 loc="left", fontsize=13, color=INK, fontweight="bold")
    fig.text(0.01, 0.015, f"Bước 4 (thiếu tên đường/phường, màu cam) là bước hao hụt lớn nhất trong các bước LỌC: −{fmt(lost[4])} tin ({lost[4]/prev[4]:.1%}). "
             f"Bước 6 là khử trùng lặp, bỏ −{fmt(lost[6])} tin.", fontsize=9.5, color=ACCENT)
    fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(FIG / "fig1_funnel.png", dpi=220); plt.close(fig)
    print("Đã lưu fig1_funnel.png | bước có số tin bị loại lớn nhất (không tính chung cư bước 2):", labels[4], fmt(lost[4]))
    print("Số tin bị loại theo bước:", dict(zip(range(7), lost)))
""")
code("""
if PROCEED:
    # ---- Hình: số tin theo tháng (df_scope) ----
    m = df_scope.dropna(subset=["published_at"]).copy()
    m["thang"] = m.published_at.dt.to_period("M")
    cnt = m.groupby("thang").size()
    n_nat = int(df_scope.published_at.isna().sum())
    fig, ax = plt.subplots(figsize=(10, 4.8))
    x = np.arange(len(cnt))
    ax.bar(x, cnt.values, color=BLUE, width=0.62)
    for xi, v in zip(x, cnt.values):
        ax.text(xi, v + cnt.max() * 0.01, fmt(v), ha="center", fontsize=9, color=INK)
    ax.set_xticks(x); ax.set_xticklabels([f"{p.month:02d}/{p.year}" for p in cnt.index], color=MUTED)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
    ax.set_ylabel("Số tin đăng", color=MUTED); ax.set_xlabel("Tháng đăng", color=MUTED)
    ax.tick_params(colors=MUTED); ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title("Số tin theo tháng đăng", loc="left", fontsize=13, color=INK, fontweight="bold")
    ax.text(0, -0.2, f"Không có ngày đăng: {fmt(n_nat)} tin (không hiển thị). Tháng đầu và cuối của dữ liệu có thể chưa đủ tháng.",
            transform=ax.transAxes, fontsize=8.5, color=MUTED)
    fig.tight_layout(); fig.savefig(FIG / "fig_monthly.png", dpi=220); plt.close(fig)
    print("Đã lưu fig_monthly.png | số tháng:", len(cnt), "| tin không có ngày:", n_nat)
    print({str(k): int(v) for k, v in cnt.items()})
""")
code("""
if PROCEED:
    # ---- Hình 3: phân bố giá/m² (triệu đồng/m²), gốc và log ----
    from scipy.stats import skew
    ppm = (df_scope.price_vnd / df_scope.area / 1e6).to_numpy()          # triệu đồng/m²
    lg = np.log(ppm)
    sk_raw, sk_log = float(skew(ppm)), float(skew(lg))
    print(f"Giá/m² (triệu đ/m²): min={ppm.min():.2f} | trung vị={np.median(ppm):.1f} | max={ppm.max():.1f}")
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
    axs[0].hist(ppm, bins=60, color=BLUE, edgecolor="white", lw=0.4)
    axs[0].set_xlabel("Giá/m² (triệu đồng/m²)", color=MUTED); axs[0].set_title("Thang gốc", loc="left", fontsize=12, color=INK, fontweight="bold")
    axs[0].text(0.97, 0.93, f"Skewness = {sk_raw:.2f}", transform=axs[0].transAxes, ha="right", fontsize=11, color=INK)
    axs[1].hist(lg, bins=60, color=BLUE, edgecolor="white", lw=0.4)
    axs[1].set_xlabel("ln(giá/m²), với giá/m² tính bằng triệu đồng/m²", color=MUTED); axs[1].set_title("Thang log", loc="left", fontsize=12, color=INK, fontweight="bold")
    axs[1].text(0.97, 0.93, f"Skewness = {sk_log:.2f}", transform=axs[1].transAxes, ha="right", fontsize=11, color=INK)
    for a in axs:
        a.set_ylabel("Số tin", color=MUTED); a.tick_params(colors=MUTED)
        a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
        a.yaxis.grid(True, color=GRID, lw=0.8); a.set_axisbelow(True)
    fig.suptitle(f"Phân bố giá/m² của {fmt(len(df_scope))} tin sau lọc", x=0.01, ha="left", fontsize=13, color=INK, fontweight="bold")
    fig.tight_layout(); fig.savefig(FIG / "fig3_price_dist.png", dpi=220); plt.close(fig)
    print(f"Đã lưu fig3_price_dist.png | skewness gốc = {sk_raw:.3f} | skewness log = {sk_log:.3f}")
""")
code("""
if PROCEED:
    # ---- Số liệu cho results_summary.md ----
    med_scope = df_scope.assign(ppm=df_scope.price_vnd / df_scope.area / 1e6).groupby("property_type_name").ppm.median().round(1)
    med_all = tmp.groupby("property_type_name").ppm.median().round(1)     # từ bước 2 (gồm chung cư)
    print("Trung vị giá/m² (triệu đ/m²) — df_scope:", med_scope.to_dict())
    print("Trung vị giá/m² — chung cư (trước lọc phạm vi):", med_all.get("Căn hộ chung cư"))
    g = lambda t: med_all.get(t)
    # trung vị nhóm gộp "nhà" (Nhà + Biệt thự + Shophouse) trong df_scope
    ppm_s = df_scope.price_vnd / df_scope.area / 1e6
    print("Trung vị 'nhà' gộp (Nhà+Biệt thự+Shophouse):", round(float(ppm_s[df_scope.property_type_name != "Đất"].median()), 1),
          "| 'đất':", round(float(ppm_s[df_scope.property_type_name == "Đất"].median()), 1))
""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "src/w1/R2_phieu_du_lieu.ipynb")
print("ok", len(C))

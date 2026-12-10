# Kiểm các bước lọc 2, 4, 5 của phễu (12/11/2026). CHỈ ĐỌC; chỉ ghi vào results/w2/audit/.
# Dựng lại bước 1–5 từ data/raw/danang_raw.parquet theo đúng code notebook R2, kiểm tra ra lại 50.537 tin, rồi đo.
# Chạy từ thư mục dự án: python src/w2/audit/audit_1111_e.py
# Đầu ra: results/w2/audit/log_audit_1111_e.txt, results/w2/audit/buoc4_khop_20.txt, results/w2/audit/buoc5_doc_40.txt, results/w2/audit/buoc2_canho_10.txt
import json, re, sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
from street_norm import norm_key

SEED = 42
OUT = Path("results/w2/audit")
LOG = open(OUT / "log_audit_1111_e.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
def hdr(t):
    say("\n" + "=" * 100); say(t); say("=" * 100)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def light(s):   # chuẩn hóa nhẹ, GIỮ dấu (như step_a_e.py): NFC, chữ thường, thống nhất "hoà/hòa"
    return re.sub(r"\s+", " ", NFC(s).lower().replace("hoà", "hòa").replace("oà", "òa").replace("uỳ", "ùy").replace("oá", "óa").replace("uý", "úy"))

# ---------- dựng lại phễu ----------
nb = json.load(open("src/w1/R2_phieu_du_lieu.ipynb", encoding="utf-8"))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
exec(next(c for c in cells if "DEDUP_SRC = r'''" in c).split("DEDUP_SRC = r'''", 1)[1].split("'''", 1)[0])
raw = pd.read_parquet("data/raw/danang_raw.parquet")
raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce")
raw["published_at"] = pd.to_datetime(raw["published_at"], format="ISO8601", errors="coerce")
rx = lambda s, p: s.fillna("").astype(object).map(lambda t: re.search(p, t) is not None)
n = raw.name.fillna("")
is_rent = rx(n, r"(?i)^[\W_]*(?:cần\s+|nhận\s+)?(?:cho\s*thuê|thuê)\b") & ~rx(n, r"(?i)\b(?:bán|sang\s*nhượng|chuyển\s*nhượng)\b")
KEEP = ["Đất", "Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]
blank = lambda s: s.isna() | (s.fillna("").str.strip() == "")
s2 = ~is_rent & raw.property_type_name.isin(KEEP)
s3 = s2 & (raw.price_vnd > 0) & (raw.area > 0)
no_st, no_wd = blank(raw.street_name), blank(raw.ward_name)
s4 = s3 & ~(no_st | no_wd)
raw["ppm"] = raw.price_vnd / raw.area / 1e6
q = raw[s4].groupby("property_type_name").ppm.quantile([0.01, 0.99]).unstack(); q.columns = ["p1", "p99"]
lo, hi = raw.property_type_name.map(q.p1), raw.property_type_name.map(q.p99)
low, high = s4 & (raw.ppm < lo), s4 & (raw.ppm > hi)
s5 = s4 & ~low & ~high
def dedup_n(mask):
    d = raw[mask].reset_index(names="raw_row")
    return dedup(d, strict=True, numeric_guard=True)
base = dedup_n(s5)
say(f"Dựng lại phễu: sau bước 3 {int(s3.sum()):,} | sau bước 4 {int(s4.sum()):,} | sau bước 5 {int(s5.sum()):,} | sau khử trùng lặp {len(base):,} (kỳ vọng 144.876 / 100.934 / 98.920 / 50.537)")
assert len(base) == 50537 and set(base.raw_row) == set(pd.read_csv("data/interim/scope_ids.csv").raw_row)
say("Khớp đúng tập raw_row của df_scope (data/interim/scope_ids.csv).")
sc_rows = set(base.raw_row)
log_ppm = np.log(raw.ppm)

# ============ 5. Bước 4 ============
hdr("5. BƯỚC 4: THIẾU TÊN ĐƯỜNG / PHƯỜNG (trên tin sau bước 3)")
a1, a2, a3 = s3 & no_st & ~no_wd, s3 & ~no_st & no_wd, s3 & no_st & no_wd
say(f"a. Thiếu đường, có phường: {int(a1.sum()):,} | có đường, thiếu phường: {int(a2.sum()):,} | thiếu cả hai: {int(a3.sum()):,} | tổng {int((a1 | a2 | a3).sum()):,} (kỳ vọng 43.942)")
say(f"   theo loại hình (thiếu đường, có phường): {raw[a1].property_type_name.value_counts().to_dict()}")

# b. Tên đường trong tiêu đề/mô tả khớp đúng MỘT street_key đã có trong cùng phường
ref = raw[s4].assign(phuong=lambda x: x.ward_name.map(NFC), key=lambda x: x.street_name.map(lambda s: norm_key(NFC(s))))
pat_by_ward = {}
for w, g in ref.groupby("phuong"):
    names = {}
    for sname, key in zip(g.street_name, g.key):
        nm = light(sname)
        nm = re.sub(r"^(?:đường|phố|tuyến đường)\s+", "", nm)
        if len(nm.split()) < 2 or not re.search(r"[^\W\d_]", nm) or re.fullmatch(r"(?:số\s*)?\d+\w?", nm):
            continue                                      # bỏ tên một chữ và tên chỉ gồm số (dễ khớp nhầm)
        names.setdefault(nm, key)
    if names:
        alts = sorted(names, key=len, reverse=True)
        pat_by_ward[w] = (re.compile(r"(?<!\w)(" + "|".join(map(re.escape, alts)) + r")(?!\w)"), names)
G = raw[a1].assign(phuong=lambda x: x.ward_name.map(NFC))
res = []
for i, r in G.iterrows():
    t = light(f"{r['name'] if isinstance(r['name'], str) else ''} . {r.description if isinstance(r.description, str) else ''}")
    pw = pat_by_ward.get(r.phuong)
    hits = [(m.group(1), m.start()) for m in pw[0].finditer(t)] if pw else []
    keys = sorted({pw[1][h] for h, _ in hits}) if hits else []
    ctx = ""
    if len(keys) == 1:
        h, p = hits[0]; ctx = t[max(0, p - 50): p + len(h) + 40].replace("\n", " ")
    res.append(dict(raw_row=i, n_key=len(keys), key=keys[0] if len(keys) == 1 else None, ten=hits[0][0] if len(keys) == 1 else None, ngu_canh=ctx))
M = pd.DataFrame(res).set_index("raw_row")
say(f"b. Trong {len(M):,} tin có phường mà thiếu đường: khớp đúng 1 street_key của phường: {int((M.n_key == 1).sum()):,} ({(M.n_key == 1).mean():.1%}) | "
    f"khớp ≥2 khóa: {int((M.n_key >= 2).sum()):,} ({(M.n_key >= 2).mean():.1%}) | không khớp: {int((M.n_key == 0).sum()):,} ({(M.n_key == 0).mean():.1%})")
say(f"   phường không có danh sách tên (không tin nào ở bước 4): {int(G.phuong.map(lambda w: w not in pat_by_ward).sum())} tin")
one = M[M.n_key == 1]
with open(OUT / "buoc4_khop_20.txt", "w", encoding="utf-8") as fh:
    print(f"20 tin có phường, thiếu đường, khớp đúng 1 tên đường của phường (ngẫu nhiên seed {SEED} trong {len(one):,}). Ngữ cảnh: 50 ký tự trước, 40 sau.\n", file=fh)
    for k, (i, r) in enumerate(one.sample(20, random_state=SEED).iterrows(), 1):
        print(f"{k:2d}. r{i} | {raw.property_type_name[i]} | phường {raw.ward_name[i]} | tên khớp «{r.ten}»\n    …{r.ngu_canh}…", file=fh)
say("   20 ca để đọc: results/w2/audit/buoc4_khop_20.txt")

# c. Số tin còn lại sau khử trùng lặp nếu đưa nhóm này vào (khóa đường để trống), cùng ngưỡng p1–p99 hiện tại
for lab, add in [("mọi tin có phường thiếu đường", a1), ("chỉ tin khớp đúng 1 tên đường", raw.index.isin(one.index))]:
    addm = add & (raw.ppm >= lo) & (raw.ppm <= hi)
    out = dedup_n(s5 | addm)
    kept_new = int((~out.raw_row.isin(sc_rows)).sum()); lost_old = len(sc_rows - set(out.raw_row))
    say(f"c. Thêm {lab}: {int(add.sum()):,} tin → qua ngưỡng p1–p99 hiện tại {int(addm.sum()):,} → sau khử trùng lặp còn {len(out):,} "
        f"({len(out) - 50537:+,} so với df_scope); tin mới được giữ {kept_new:,}; tin cũ của df_scope bị thay {lost_old:,}")

# d. Trung vị ln(giá/m²)
grp = a1 & (raw.ppm >= lo) & (raw.ppm <= hi)
S = raw[raw.index.isin(sc_rows)]
def med(mask_df, col):
    return mask_df.assign(lp=np.log(mask_df.ppm)).groupby(col).lp.agg(["median", "size"])
for col in ["property_type_name", "district_name"]:
    A, B = med(raw[grp], col), med(S, col)
    T = A.join(B, lsuffix="_thieu_duong", rsuffix="_df_scope", how="outer")
    T["chênh"] = T.median_thieu_duong - T.median_df_scope
    T["chênh_%_giá"] = (np.exp(T["chênh"]) - 1) * 100
    say(f"d. Trung vị ln(giá/m², triệu đ) theo {col}: nhóm thiếu đường (đã qua p1–p99, chưa khử trùng lặp) so với df_scope"); say(T.round(3).to_string())

# ============ 6. Bước 5 ============
hdr("6. BƯỚC 5 (p1–p99)")
say("a. Ngưỡng (triệu đ/m²) theo loại hình:"); say(q.round(3).to_string())
cut = low | high
say(f"   Bị cắt: {int(cut.sum()):,} (dưới p1 {int(low.sum()):,}, trên p99 {int(high.sum()):,})")
tb = pd.DataFrame({"dưới p1": raw[low].property_type_name.value_counts(), "trên p99": raw[high].property_type_name.value_counts(),
                   "sau bước 4": raw[s4].property_type_name.value_counts()}).fillna(0).astype(int)
say(tb.to_string())
td = pd.DataFrame({"dưới p1": raw[low].district_name.value_counts(), "trên p99": raw[high].district_name.value_counts(),
                   "sau bước 4": raw[s4].district_name.value_counts()}).fillna(0).astype(int)
td["% bị cắt"] = ((td["dưới p1"] + td["trên p99"]) / td["sau bước 4"] * 100).round(2)
say(td.to_string())
for lab, mk in [("dưới p1", low), ("trên p99", high)]:
    say(f"   giá/m² {lab}: phân vị 5/25/50/75/95 = " + " / ".join(f"{raw[mk].ppm.quantile(p):.2f}" for p in (.05, .25, .5, .75, .95)) + " triệu/m²")
with open(OUT / "buoc5_doc_40.txt", "w", encoding="utf-8") as fh:
    for lab, mk in [("DƯỚI p1", low), ("TRÊN p99", high)]:
        print(f"\n=== 20 tin {lab} (ngẫu nhiên seed {SEED}) ===", file=fh)
        for k, i in enumerate(raw[mk].sample(20, random_state=SEED).index, 1):
            r = raw.loc[i]
            print(f"{k:2d}. r{i} | {r.property_type_name} | {r.district_name} / {r.ward_name} / {r.street_name} | {r.price_vnd / 1e9:g} tỷ | {r.area:g} m² | {r.ppm:.2f} tr/m²\n"
                  f"    tiêu đề: {str(r['name'])[:120]}\n    mô tả  : {re.sub(chr(92) + 's+', ' ', str(r.description))[:200]}", file=fh)
say("b. 40 tin để đọc: results/w2/audit/buoc5_doc_40.txt")
for a, b_ in [(3, 1500), (5, 1000), (5, 800)]:
    keep = s4 & (raw.ppm >= a) & (raw.ppm <= b_)
    out = dedup_n(keep)
    say(f"c. Ngưỡng tuyệt đối [{a}; {b_:,}] triệu/m² (mọi loại hình): sau bước 5 còn {int(keep.sum()):,} (cắt {int((s4 & ~keep).sum()):,}: dưới {int((s4 & (raw.ppm < a)).sum()):,}, "
        f"trên {int((s4 & (raw.ppm > b_)).sum()):,}) → sau khử trùng lặp {len(out):,} ({len(out) - 50537:+,} so với df_scope)")
    say(f"   cắt theo loại hình: {raw[s4 & ~keep].property_type_name.value_counts().to_dict()}")

# ============ 7. Bước 2 ============
hdr("7. BƯỚC 2: TIN NHÀ / BIỆT THỰ / SHOPHOUSE TRONG df_scope CÓ 'căn hộ', 'chung cư', 'CC' TRONG TIÊU ĐỀ")
sc = pd.read_parquet("df_scope.parquet")
ttl = sc["name"].fillna("").map(lambda s: NFC(s).lower())
nh = sc.property_type_name != "Đất"
f_ch, f_cc, f_CC = ttl.str.contains("căn hộ", regex=False), ttl.str.contains("chung cư", regex=False), ttl.map(lambda s: re.search(r"(?<!\w)cc(?!\w)", s) is not None)
anyf = nh & (f_ch | f_cc | f_CC)
say(f"Nhóm nhà trong df_scope: {int(nh.sum()):,}. Tiêu đề có 'căn hộ': {int((nh & f_ch).sum())} | 'chung cư': {int((nh & f_cc).sum())} | 'cc' (từ đứng riêng): {int((nh & f_CC).sum())} | ít nhất một: {int(anyf.sum())}")
say(f"   theo loại hình: {sc[anyf].property_type_name.value_counts().to_dict()}")
ids = pd.read_csv("data/interim/scope_ids.csv").sort_values("scope_row").raw_row.values
with open(OUT / "buoc2_canho_10.txt", "w", encoding="utf-8") as fh:
    idx = np.flatnonzero(anyf.values)
    print(f"10 tin ngẫu nhiên (seed {SEED}) trong {len(idx)}; dấu: [căn hộ]/[chung cư]/[cc]\n", file=fh)
    for k, i in enumerate(np.random.default_rng(SEED).choice(idx, size=min(10, len(idx)), replace=False), 1):
        tag = "".join(t for t, f in [("[căn hộ]", f_ch[i]), ("[chung cư]", f_cc[i]), ("[cc]", f_CC[i])] if f)
        print(f"{k:2d}. r{ids[i]} | {sc.property_type_name[i]} | {sc.price_vnd[i] / 1e9:g} tỷ | {sc.area[i]:g} m² | {tag}\n    tiêu đề: {sc['name'][i][:150]}\n"
              f"    mô tả  : {re.sub(chr(92) + 's+', ' ', str(sc.description[i]))[:160]}", file=fh)
say("10 ca để đọc: results/w2/audit/buoc2_canho_10.txt")
LOG.close()

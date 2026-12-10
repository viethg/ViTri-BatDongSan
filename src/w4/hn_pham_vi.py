# Hà Nội nhà đất, phễu, khử trùng lặp, đơn vị, mẫu đọc tay (c) (docs/w4/SPEC_HA_NOI.md bản 1 mục 1–3 với bản 2 S1–S7; decision_log điểm 340, 366).
# Chép nguyên src/w4/hcm_pham_vi.py, chỉ đổi: tỉnh; khóa quận bỏ tiền tố Quận/Huyện/Thị xã/Q./H.; bước 4 loại thêm tin nhiễu sai thành phố (> 1% thì dừng);
# mục 2 in thêm phường < 20 tin, nội/ngoại thành; mục 3 chỉ mẫu (c) 30 tin đọc địa chỉ (K-a). Đọc 10 shard trong bộ đệm Hugging Face. Không tải gì.
# Chạy: python src/w4/hn_pham_vi.py → data/processed/df_scope_hn.parquet, df_scope_hn_nodedup.parquet, results/w4/hn/hn_pheu.csv, hn_dup_groups.parquet,
#        hn_flags.parquet, log_hn_pham_vi.txt; mẫu đọc tay cache/w4/hn/hn_doc_mau_c.txt
import glob, os, sys, hashlib, unicodedata, re
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L
import regex_extract as rex
from street_norm import norm_key

SEED = L.SEED
LO, HI = 0.5, 1500.0
BIEN = [(0.5, 1.0), (1000.0, 1500.0)]
NFC = lambda s: unicodedata.normalize("NFC", s).strip() if isinstance(s, str) else ""
CACHE = Path("cache/w4/hn"); CACHE.mkdir(parents=True, exist_ok=True); Path("results/w4/hn").mkdir(parents=True, exist_ok=True)
LOG = open("results/w4/hn/log_hn_pham_vi.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
sp = lambda s, k: " ".join(str(s).split())[:k]

SHARDS = sorted(glob.glob(os.path.expanduser("~/.cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")))
assert len(SHARDS) == 10
COLS = ["name", "description", "property_type_name", "province_name", "district_name", "ward_name", "street_name", "project_name", "price", "area",
        "floor_count", "frontage_width", "house_depth", "road_width", "bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "published_at"]
parts, n0, n_type = [], 0, {}
for f in SHARDS:     # tiết kiệm bộ nhớ: tin ngoài phạm vi bước 1–2 bỏ cột mô tả (chỉ cần để đếm và in ví dụ)
    df = pd.read_parquet(f, columns=COLS, filters=[("province_name", "==", "Hà Nội")])
    df.index = pd.RangeIndex(n0, n0 + len(df)); n0 += len(df)
    for t, c in df.property_type_name.value_counts().items(): n_type[t] = n_type.get(t, 0) + int(c)
    ngoai = L.is_rent(df["name"]) | ~df.property_type_name.isin(L.KEEP_TYPES)
    df.loc[ngoai, "description"] = None
    parts.append(df)
raw = pd.concat(parts); del parts
assert (raw.index == np.arange(len(raw))).all()
raw["raw_row"] = raw.index; raw["id"] = "n" + raw.index.astype(str)
raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce")
raw["published_at"] = pd.to_datetime(raw["published_at"], format="ISO8601", errors="coerce")
raw["ppm"] = raw.price_vnd / raw.area / 1e6
raw["quan"] = raw.district_name.map(NFC).str.replace(r"^(?:Quận|Huyện|Thị xã|Q\.|H\.)\s*", "", regex=True).str.strip()
raw["phuong_ten"] = raw.ward_name.map(NFC)
raw["phuong"] = raw.quan + "|" + raw.phuong_ten
say(f"Hà Nội, 10 shard: {len(raw):,} tin (mọi loại hình). Theo loại hình: {dict(sorted(n_type.items(), key=lambda x: -x[1]))}")

funnel = []
def step(no, rule, before, after, cols=("property_type_name", "quan", "phuong_ten", "street_name")):
    lost = before & ~after
    funnel.append(dict(buoc=no, quy_tac=rule, truoc=int(before.sum()), sau=int(after.sum()), bi_loai=int(lost.sum()), pct_loai=round(lost.sum() / max(before.sum(), 1) * 100, 2)))
    say(f"\n--- Bước {no}. {rule} | trước {int(before.sum()):,} → sau {int(after.sum()):,} | bị loại {int(lost.sum()):,} ({lost.sum() / max(before.sum(), 1):.2%})")
    if lost.sum():
        say("    5 ví dụ bị loại (seed 42):")
        for i in raw[lost].sample(min(5, int(lost.sum())), random_state=SEED).index:
            r = raw.loc[i]
            say(f"    - {r.id} | {r.property_type_name} | {r.street_name} / {r.phuong_ten} / {r.quan} | giá {r.price_vnd} | {r.area} m² | {r.ppm:.3g} tr/m² | {sp(r['name'], 80)}")

m0 = pd.Series(True, index=raw.index)
m1 = m0 & ~L.is_rent(raw["name"]);                                                step(1, "Loại tin có tên bắt đầu bằng 'cho thuê'", m0, m1)
m2 = m1 & raw.property_type_name.isin(L.KEEP_TYPES);                              step(2, "Giữ Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse", m1, m2)
m3 = m2 & (raw.price_vnd > 0) & (raw.area > 0);                                   step(3, "Giá > 0 và diện tích > 0", m2, m3)
m4a = m3 & ~(L.blank(raw.street_name) | L.blank(raw.ward_name)) & (raw.quan != "")
say(f"    trong bước 4: thiếu quận (có đường và phường) {int((m3 & ~(L.blank(raw.street_name) | L.blank(raw.ward_name)) & (raw.quan == '')).sum()):,}")
# nhiễu sai thành phố (spec mục 2): 'quận <số>' hoặc tên quận TP. HCM (bỏ tên trùng quận/huyện Hà Nội) trong tên hoặc mô tả; chỉ đếm, không in văn bản
q_hn = {x.lower() for x in raw.quan.dropna().unique() if x}
q_hcm = sorted({NFC(x) for x in pd.read_parquet("data/processed/df_scope_hcm.parquet", columns=["quan"]).quan.unique()} - {""})
q_hcm_chu = [q for q in q_hcm if not q.isdigit() and q.lower() not in q_hn]
RE_SAI = re.compile(r"(?<![\wÀ-ỹ])(?:quận|q\.?)\s*\d{1,2}(?![\d\wÀ-ỹ])|(?<![\wÀ-ỹ])(?:" + "|".join(re.escape(q) for q in q_hcm_chu) + r")(?![\wÀ-ỹ])", re.I)
tx = (raw["name"].fillna("").astype(str) + " . " + raw.description.fillna("").astype(str)).map(lambda t: unicodedata.normalize("NFC", t))
sai = pd.Series(False, index=raw.index); sai[m4a] = tx[m4a].map(lambda t: bool(RE_SAI.search(t))).values; del tx
ty_sai = sai.sum() / max(int(m4a.sum()), 1)
say(f"    nhiễu sai thành phố: {int(sai.sum()):,} tin = {ty_sai:.3%} số tin có đủ đường/phường/quận (tên quận TP. HCM dùng để dò: {len(q_hcm_chu)}; bỏ tên trùng Hà Nội) → "
    + ("DỪNG HỎI NGƯỜI DÙNG (> 1%)" if ty_sai > 0.01 else "≤ 1%: loại ở bước 4"))
if ty_sai > 0.01:
    LOG.close(); sys.exit("Dừng: tin nhiễu sai thành phố > 1% (điểm dừng của spec)")
m4 = m4a & ~sai; step(4, "Có đủ tên đường, phường và quận; loại tin nhiễu sai thành phố", m3, m4)
m5 = m4 & (raw.ppm >= LO) & (raw.ppm <= HI);                                      step(5, f"Giá/m² trong [{LO:g}; {HI:g}] triệu/m²", m4, m5)
n_tren, n_duoi = int((m4 & (raw.ppm > HI)).sum()), int((m4 & (raw.ppm < LO)).sum())
ty_le_tran = n_tren / int(m4.sum())
say(f"    dưới {LO:g}: {n_duoi:,} | trên {HI:g} (chạm trần): {n_tren:,} = {ty_le_tran:.3%} số tin sau bước 4 → {'DỪNG HỎI NGƯỜI DÙNG (> 0,5%)' if ty_le_tran > 0.005 else 'không dừng (≤ 0,5%)'}")
say(f"    giá/m² sau bước 4: trung vị {raw.ppm[m4].median():.1f}, p99 {raw.ppm[m4].quantile(0.99):.1f}, p99,9 {raw.ppm[m4].quantile(0.999):.1f} triệu/m²")
say("    20 ví dụ chạm trần (seed 42):")
for i in raw[m4 & (raw.ppm > HI)].sample(min(20, n_tren), random_state=SEED).index:
    r = raw.loc[i]
    say(f"    - {r.id} | {r.property_type_name} | {r.street_name} / {r.phuong_ten} / {r.quan} | {r.price_vnd / 1e9:g} tỷ | {r.area:g} m² | {r.ppm:,.0f} tr/m² | {sp(r['name'], 80)}")
if ty_le_tran > 0.005:
    LOG.close(); sys.exit("Dừng: số tin chạm trần > 0,5% (điểm dừng của spec)")

# ---------- bước 6: chỉ gắn cờ diện tích sàn (spec mục 1) ----------
h_idx = raw.index[m5 & raw.property_type_name.isin(L.HOUSE)]
g = pd.to_numeric(raw.loc[h_idx, "floor_count"], errors="coerce"); g = g.where(g.between(1, 15))
re_f = pd.Series([rex.floors(rex.norm_text(a, b)) for a, b in zip(raw.loc[h_idx, "name"], raw.loc[h_idx, "description"])], index=h_idx)
F6 = L.floor_area_flags(raw.loc[h_idx, "description"], raw.loc[h_idx, "area"], g.fillna(re_f))
nghi = pd.Series(False, index=raw.index); nghi[h_idx] = F6.nghi_manh.values
say(f"\n--- Bước 6 (chỉ gắn cờ, không loại): nhà nghi mạnh ghi diện tích sàn {int(nghi.sum()):,}/{len(h_idx):,} ({nghi.sum() / len(h_idx):.2%}). "
    f"Đà Nẵng loại ở bước này 202 tin (0,5%).")
funnel.append(dict(buoc=6, quy_tac="Cờ diện tích sàn (chỉ gắn cờ)", truoc=int(m5.sum()), sau=int(m5.sum()), bi_loai=0, pct_loai=0.0))

# ---------- bước 7: khử trùng lặp quy tắc A, khóa thuộc tính (đường, quận, phường, giá, diện tích) ----------
d7 = raw[m5].reset_index(drop=True)
k_desc = [hashlib.md5(x.encode()).digest() if len(x) >= 50 else None for x in d7.description.map(lambda s: L.norm_text(s, keep_digits=True))]
street = d7.street_name.fillna("").str.strip().str.lower(); quan = d7.quan.str.lower(); ward = d7.phuong_ten.str.lower()
k_attr = [None if L.RE_NUM_STREET.match(s) else (s, q, w, p, a) for s, q, w, p, a in zip(street, quan, ward, d7.price_vnd, d7.area)]
lab = L.components(len(d7), [k_desc, k_attr])
k_attr_cu = [None if L.RE_NUM_STREET.match(s) else (s, w, p, a) for s, w, p, a in zip(street, ward, d7.price_vnd, d7.area)]
n_cu = pd.Series(L.components(len(d7), [k_desc, k_attr_cu])).nunique()
d7 = d7.assign(_grp=lab)
kept = d7.sort_values("published_at", kind="stable", na_position="first").drop_duplicates("_grp", keep="last")
m7 = pd.Series(False, index=raw.index); m7[kept.raw_row.values] = True
step(7, "Khử trùng lặp, quy tắc A, khóa thuộc tính có quận (giữ tin mới nhất)", m5, m7)
G = pd.DataFrame({"raw_row": d7.raw_row, "id": d7.id, "nhom": pd.factorize(lab)[0]})
G["n_nhom"] = G.groupby("nhom").nhom.transform("size"); G["giu"] = G.raw_row.isin(kept.raw_row)
assert G.groupby("nhom").giu.sum().eq(1).all()
G.to_parquet("results/w4/hn/hn_dup_groups.parquet")
say(f"    nhóm ≥ 2 tin: {int((G.groupby('nhom').size() >= 2).sum()):,}; nhóm lớn nhất {int(G.n_nhom.max())} tin; "
    f"so sánh: khóa thuộc tính không có quận (như Đà Nẵng) → còn {n_cu:,} tin")

# ---------- lưu ----------
keep_cols = COLS + ["price_vnd", "ppm", "quan", "phuong_ten", "phuong", "raw_row", "id"]
keep_cols.remove("price"); keep_cols.remove("province_name")
NODE = raw.loc[m5, keep_cols].reset_index(drop=True); NODE.to_parquet("data/processed/df_scope_hn_nodedup.parquet")
S = raw.loc[m7, keep_cols].sort_values("raw_row").reset_index(drop=True)
S["street_key"] = S.street_name.map(lambda s: norm_key(NFC(s)))
S["don_vi"] = S.street_key + "|" + S.phuong
S["y"] = np.log(S.ppm)
S.to_parquet("data/processed/df_scope_hn.parquet")
FN = pd.DataFrame([dict(buoc=0, quy_tac="Toàn bộ Hà Nội", truoc=len(raw), sau=len(raw), bi_loai=0, pct_loai=0.0)] + funnel)
FN["pct_con_so_voi_ban_dau"] = (FN.sau / len(raw) * 100).round(2)
FN.to_csv("results/w4/hn/hn_pheu.csv", index=False, encoding="utf-8-sig")
say(f"\nĐã lưu data/processed/df_scope_hn.parquet: {len(S):,} tin | nhà {int((S.property_type_name != 'Đất').sum()):,} / đất {int((S.property_type_name == 'Đất').sum()):,}")
say(FN.to_string(index=False))
fl = pd.DataFrame({"id": S.id, "raw_row": S.raw_row})
fl["gia_m2_bien"] = (((S.ppm >= BIEN[0][0]) & (S.ppm < BIEN[0][1])) | ((S.ppm > BIEN[1][0]) & (S.ppm <= BIEN[1][1]))).astype(int).values
fl["nhieu_so_m2"] = (S.description.fillna("").map(L.m2_values).map(L.distinct).map(len) >= 2).astype(int).values
fl["nghi_dt_san"] = nghi.reindex(S.raw_row.values).fillna(False).astype(int).values
fl.to_parquet("results/w4/hn/hn_flags.parquet")
say(f"Cờ: gia_m2_bien {int(fl.gia_m2_bien.sum()):,}; nhieu_so_m2 {int(fl.nhieu_so_m2.sum()):,} ({fl.nhieu_so_m2.mean():.1%}); nghi_dt_san {int(fl.nghi_dt_san.sum()):,} ({fl.nghi_dt_san.mean():.2%})")
say(f"y = ln(giá/m², triệu đồng): trung bình {S.y.mean():.3f}, phương sai {S.y.var(ddof=0):.4f}")

# ---------- mục 2: đơn vị hành chính và đơn vị ----------
say("\n=== Đơn vị hành chính và đơn vị (spec mục 2) ===")
nd = S.groupby("don_vi").size()
say(f"Quận {S.quan.nunique()}, phường (quận|phường) {S.phuong.nunique()}, tên phường {S.phuong_ten.nunique()}, đơn vị (đường|quận|phường) {len(nd):,}; "
    f"đơn vị ≥ 10 tin {int((nd >= 10).sum()):,} chứa {int(nd[nd >= 10].sum()):,} tin ({nd[nd >= 10].sum() / len(S):.1%})")
say(f"Tên phường lặp ở ≥ 2 quận: {int((S[['quan', 'phuong_ten']].drop_duplicates().phuong_ten.value_counts() >= 2).sum())}; "
    f"tin có tên phường lặp: {S.phuong_ten.isin(S[['quan', 'phuong_ten']].drop_duplicates().phuong_ten.value_counts().loc[lambda s: s >= 2].index).mean():.1%}")
say("Số tin theo quận: " + "; ".join(f"{k} {v:,}" for k, v in S.quan.value_counts().items()))
gk = S.assign(goc=S.street_name.map(NFC)).groupby("street_key").goc.agg(lambda s: s.nunique()).sort_values(ascending=False)
say("20 khóa đường gộp nhiều tên gốc nhất: " + "; ".join(f"{k!r} ← {v} tên" for k, v in gk.head(20).items()))
say(f"Khóa đường rỗng: {int((S.street_key == '').sum()):,} tin")
npw = S.phuong.value_counts(); say(f"Phường dưới 20 tin: {int((npw < 20).sum())} / {len(npw)} phường")
NOI = {"Ba Đình", "Hoàn Kiếm", "Tây Hồ", "Long Biên", "Cầu Giấy", "Đống Đa", "Hai Bà Trưng", "Hoàng Mai", "Thanh Xuân", "Nam Từ Liêm", "Bắc Từ Liêm", "Hà Đông"}
la_noi = S.quan.isin(NOI)
for ten, mm in [("nội thành (12 quận)", la_noi), ("ngoại thành", ~la_noi)]:
    ndv = S[mm].groupby("don_vi").size()
    say(f"  {ten}: {int(mm.sum()):,} tin, {len(ndv):,} đơn vị, đơn vị 1 tin {int((ndv == 1).sum()):,}")
say(f"  quận không khớp danh sách 12 quận nội thành nhưng có tên lạ (kiểm tra chuẩn hóa): {sorted(set(S.quan) - NOI)[:40]}")

# ---------- mục 3 (K-a): chỉ mẫu (c), 30 tin ngẫu nhiên đọc địa chỉ ----------
pc = S.sample(30, random_state=SEED)
with open(CACHE / "hn_doc_mau_c.txt", "w", encoding="utf-8") as fh:
    print("Mẫu (c): 30 tin ngẫu nhiên của df_scope_hn (seed 42). Đọc địa chỉ trong tiêu đề/mô tả, so với Hà Nội và phường đã ghi.", file=fh)
    print("Nhãn: khớp / khác phường cùng quận / khác quận / khác thành phố / không rõ.", file=fh)
    for k, x in enumerate(pc.itertuples(), 1):
        print(f"\n## {k}. {x.id} | {x.property_type_name} | đã ghi: đường {x.street_name!r} / phường {x.phuong_ten!r} / quận {x.quan!r}"
              f"\n    tiêu đề: {sp(x.name, 160)}\n    mô tả  : {sp(x.description, 700)}", file=fh)
pd.DataFrame({"stt": range(1, 31), "id": pc.id.values, "duong": pc.street_name.values, "phuong": pc.phuong_ten.values, "quan": pc.quan.values, "nhan": ""}).to_csv(
    CACHE / "hn_doc_mau_c_nhan.csv", index=False, encoding="utf-8-sig")
say(f"\nMẫu đọc tay (c): {CACHE / 'hn_doc_mau_c.txt'} (chỉ trên máy, không vào git); bảng nhãn {CACHE / 'hn_doc_mau_c_nhan.csv'}")
LOG.close()

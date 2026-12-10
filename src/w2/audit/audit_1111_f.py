# Vòng kiểm tầng 1 cuối (12/11/2026), mục 1–4. CHỈ ĐỌC dữ liệu gốc; chỉ ghi vào results/w2/audit/.
# Chạy từ thư mục dự án: python src/w2/audit/audit_1111_f.py
# Đầu ra: results/w2/audit/log_audit_1111_f.txt, nguong_doc.txt, thue_lot_doc.txt, mota_chung_doc.txt, nhieu_lo_doc.txt, duong20_goc_doc.txt
import json, re, sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd

SEED = 42
OUT = Path("results/w2/audit")
LOG = open(OUT / "log_audit_1111_f.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
def hdr(t):
    say("\n" + "=" * 100); say(t); say("=" * 100)
NFC = lambda s: unicodedata.normalize("NFC", str(s))
sp = lambda s: re.sub(r"\s+", " ", str(s))

# ---------- dựng lại phễu (như audit_1111_e.py) ----------
nb = json.load(open("src/w1/R2_phieu_du_lieu.ipynb", encoding="utf-8"))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
exec(next(c for c in cells if "DEDUP_SRC = r'''" in c).split("DEDUP_SRC = r'''", 1)[1].split("'''", 1)[0])
raw = pd.read_parquet("data/raw/danang_raw.parquet")
raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce")
raw["published_at"] = pd.to_datetime(raw["published_at"], format="ISO8601", errors="coerce")
rx = lambda s, p: s.fillna("").astype(object).map(lambda t: re.search(p, t) is not None)
n = raw.name.fillna("")
is_rent = rx(n, r"(?i)^[\W_]*(?:cần\s+|nhận\s+)?(?:cho\s*thuê|thuê)\b") & ~rx(n, r"(?i)\b(?:bán|sang\s*nhượng|chuyển\s*nhượng)\b")
blank = lambda s: s.isna() | (s.fillna("").str.strip() == "")
s4 = ~is_rent & raw.property_type_name.isin(["Đất", "Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]) & (raw.price_vnd > 0) & (raw.area > 0) & ~(blank(raw.street_name) | blank(raw.ward_name))
raw["ppm"] = raw.price_vnd / raw.area / 1e6
q = raw[s4].groupby("property_type_name").ppm.quantile([0.01, 0.99]).unstack(); q.columns = ["p1", "p99"]
s5 = s4 & (raw.ppm >= raw.property_type_name.map(q.p1)) & (raw.ppm <= raw.property_type_name.map(q.p99))
def dedup_rows(mask):
    return dedup(raw[mask].reset_index(names="raw_row"), strict=True, numeric_guard=True)
scope_rows = set(pd.read_csv("data/interim/scope_ids.csv").raw_row)
assert set(dedup_rows(s5).raw_row) == scope_rows
say(f"Dựng lại phễu khớp df_scope (50.537 tin). Sau bước 4: {int(s4.sum()):,} tin.")
TXT = (raw["name"].fillna("") + " . " + raw.description.fillna("")).map(lambda s: NFC(s).lower())

def show(fh, i, k=None, extra=""):
    r = raw.loc[i]
    print(f"{'' if k is None else f'{k:2d}. '}r{i} | {r.property_type_name} | {r.district_name} / {r.ward_name} / {r.street_name} | {r.price_vnd / 1e9:g} tỷ | {r.area:g} m² | "
          f"{r.ppm:.3g} tr/m² {extra}\n    tiêu đề: {sp(r['name'])[:110]}\n    mô tả  : {sp(r.description)[:170]}", file=fh)

# ============ 1. Ngưỡng tuyệt đối ============
hdr("1a. PHÂN BỐ GIÁ/m² Ở HAI ĐUÔI (tin sau bước 4, trước khử trùng lặp; triệu đ/m²)")
BINS = [("<0,5", 0, .5), ("0,5–1", .5, 1), ("1–2", 1, 2), ("2–3", 2, 3), ("3–5", 3, 5),
        ("600–800", 600, 800), ("800–1.000", 800, 1000), ("1.000–1.500", 1000, 1500), (">1.500", 1500, np.inf)]
P = raw.ppm.where(s4)
rows = []
for lab, a, b in BINS:
    mk = s4 & (P >= a) & (P < b)
    rows.append(dict(khoang=lab, so_tin=int(mk.sum()), **{t: int((mk & (raw.property_type_name == t)).sum()) for t in ["Đất", "Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]}))
say(pd.DataFrame(rows).to_string(index=False))
with open(OUT / "nguong_doc.txt", "w", encoding="utf-8") as fh:
    for lab, a, b in BINS:
        mk = s4 & (P >= a) & (P < b)
        idx = raw[mk].sample(min(10, int(mk.sum())), random_state=SEED).index
        print(f"\n=== khoảng {lab} triệu/m²: {int(mk.sum())} tin, in {len(idx)} (seed {SEED}) ===", file=fh)
        for k, i in enumerate(idx, 1): show(fh, i, k)
say("1b. Tin để đọc: results/w2/audit/nguong_doc.txt")

def apply_thr(lo, hi):
    return s4 & (raw.ppm >= lo) & (raw.ppm <= hi)
RENT = re.compile(r"/tháng|/th\b|tr/tháng|cho thuê")
for lo, hi in [(1, 1500), (2, 1500), (3, 1500), (0.5, 1500), (1, 1000)]:
    keep = apply_thr(lo, hi)
    out = dedup_rows(keep)
    say(f"   ngưỡng [{lo}; {hi}]: cắt {int((s4 & ~keep).sum())} → sau khử trùng lặp {len(out):,} ({len(out) - 50537:+,})")

LO, HI = float(sys.argv[1]) if len(sys.argv) > 1 else None, float(sys.argv[2]) if len(sys.argv) > 2 else None
if LO is not None:
    hdr(f"1c–d. VỚI NGƯỠNG ĐỀ XUẤT [{LO:g}; {HI:g}] triệu/m²")
    keep = apply_thr(LO, HI)
    rent = keep & (raw.price_vnd < 1e9) & TXT.map(lambda t: RENT.search(t) is not None)
    say(f"c. Tin giá < 1 tỷ có '/tháng', '/th', 'tr/tháng' hoặc 'cho thuê': {int(rent.sum())} (trên {int(keep.sum()):,} tin sau bước 5 mới); "
        f"giá < 1 tỷ nói chung: {int((keep & (raw.price_vnd < 1e9)).sum())}; theo loại: {raw[rent].property_type_name.value_counts().to_dict()}")
    with open(OUT / "thue_lot_doc.txt", "w", encoding="utf-8") as fh:
        idx = raw[rent].sample(min(20, int(rent.sum())), random_state=SEED).index
        print(f"Tin giá < 1 tỷ có từ thuê/tháng, ngưỡng [{LO:g}; {HI:g}]: {int(rent.sum())} tin, in {len(idx)} (seed {SEED})", file=fh)
        for k, i in enumerate(idx, 1):
            m = RENT.search(TXT[i]); show(fh, i, k, f"| khớp «{TXT[i][max(0, m.start() - 40): m.end() + 30]}»")
    out = dedup_rows(keep)
    say(f"d. Sau khử trùng lặp (quy tắc A): {len(out):,} ({len(out) - 50537:+,} so với df_scope); tin mới (không có trong df_scope): {int((~out.raw_row.isin(scope_rows)).sum()):,}; "
        f"tin của df_scope không còn: {len(scope_rows - set(out.raw_row)):,}")
    new = raw.loc[out.raw_row[~out.raw_row.isin(scope_rows)].values]
    tb = pd.DataFrame({"tin thêm": new.district_name.value_counts(), "df_scope": raw.loc[list(scope_rows)].district_name.value_counts()}).fillna(0).astype(int)
    tb["% thêm"] = (tb["tin thêm"] / tb["df_scope"] * 100).round(1)
    say(tb.sort_values("tin thêm", ascending=False).to_string())
    say(f"   tin thêm theo loại: {new.property_type_name.value_counts().to_dict()}; dưới p1 cũ / trên p99 cũ: "
        f"{int((new.ppm < new.property_type_name.map(q.p1)).sum())} / {int((new.ppm > new.property_type_name.map(q.p99)).sum())}")

# ============ 2. Mô tả dùng chung ============
hdr("2. MÔ TẢ DÙNG CHUNG CHO NHIỀU LÔ (df_scope_nodedup)")
nd = pd.read_parquet("data/processed/df_scope_nodedup.parquet").reset_index(drop=True)
assert len(nd) == 98920
lab_A, k_desc, k_attr = dedup_labels(nd, True, numeric_guard=True)
D = pd.DataFrame({"d": k_desc, "area": nd.area, "st": nd.street_name.fillna("").str.strip().str.lower(), "g": lab_A})
D = D[D.d.notna()]
grp = D.groupby("d")
amax, amin, nst, sz = grp.area.transform("max"), grp.area.transform("min"), grp.st.transform("nunique"), grp.area.transform("size")
bad = (sz >= 2) & ((amax / amin > 1.1) | (nst > 1))
bad_desc = set(D.d[bad])
say(f"Mô tả chuẩn hóa (≥50 ký tự) ở ≥2 tin: {int((grp.size() >= 2).sum()):,} mô tả. Trong đó diện tích lệch >10% hoặc khác đường: {len(bad_desc):,} mô tả, {int(bad.sum()):,} tin "
    f"(diện tích lệch >10%: {int(D[bad].groupby('d').area.agg(lambda a: a.max() / a.min() > 1.1).sum())} mô tả; khác đường: {int(D[bad].groupby('d').st.nunique().gt(1).sum())} mô tả)")
# tin mất vì các nhóm này: chạy lại quy tắc A khi bỏ khóa mô tả của các mô tả này
k_desc2 = [None if x in bad_desc else x for x in k_desc]
lab2 = components(len(nd), [k_desc2, k_attr])
kept = lambda lab: set(pd.DataFrame({"g": lab, "t": nd.published_at}).sort_values("t", kind="stable").drop_duplicates("g", keep="last").index)
kA, k2 = kept(lab_A), kept(lab2)
say(f"Bỏ liên kết qua các mô tả này: còn {len(k2):,} tin (+{len(k2) - len(kA):,} so với 50.537), tức {len(k2) - len(kA):,} tin df_scope bị mất vì các nhóm này")
ids = pd.Series(range(len(nd)))
with open(OUT / "mota_chung_doc.txt", "w", encoding="utf-8") as fh:
    pick = pd.Series(sorted(bad_desc)).sample(10, random_state=SEED)
    for k, dsc in enumerate(pick, 1):
        m = nd[[x == dsc for x in k_desc]].sort_values("published_at")
        print(f"\n[M{k:02d}] {len(m)} tin cùng mô tả chuẩn hóa | diện tích {sorted(m.area.unique().tolist())} | đường {sorted(m.street_name.fillna('').unique().tolist())} | giá (tỷ) {sorted((m.price_vnd / 1e9).round(3).unique().tolist())}", file=fh)
        print(f"   mô tả: {sp(m.description.iloc[0])[:260]}", file=fh)
        for i, r in m.head(6).iterrows():
            print(f"   - {r.property_type_name} | {r.street_name} / {r.ward_name} | {r.price_vnd / 1e9:g} tỷ | {r.area:g} m² | {str(r.published_at)[:10]} | {sp(r['name'])[:90]}", file=fh)
say("Đọc 10 nhóm: results/w2/audit/mota_chung_doc.txt")

# ============ 3. Nghi nhiều lô ============
hdr("3. GỘP NHẦM LÔ TIÊU CHUẨN: NHÓM (đường, phường, giá, diện tích) ≥ 3 TIN")
K = pd.Series([str(k) if k is not None else None for k in k_attr])
T = nd.assign(k=K.values, txt=(nd["name"].fillna("") + " . " + nd.description.fillna("")).map(lambda s: NFC(s).lower()))
T = T[T.k.notna()]
T = T[T.groupby("k").k.transform("size") >= 3]
DAT_TRONG = re.compile(r"đất trống")
NHA_TANG = re.compile(r"nhà\s+(?:\S+\s+){0,3}?(?:\d+(?:[.,]5)?|một|hai|ba|bốn|năm)\s*(?:tầng|lầu|mê)\b")
T["dat_trong"] = T.txt.map(lambda t: DAT_TRONG.search(t) is not None)
T["nha_tang"] = T.txt.map(lambda t: NHA_TANG.search(t) is not None)
g = T.groupby("k")
fw = T[T.frontage_width > 0].groupby("k").frontage_width.agg(lambda s: s.max() / s.min())
fl = T[T.floor_count > 0].groupby("k").floor_count.nunique()
S = pd.DataFrame({"n": g.size(), "mt_lech": fw.reindex(g.size().index).gt(1.2), "tang_khac": fl.reindex(g.size().index).gt(1),
                  "dat_nha": g.dat_trong.any() & g.nha_tang.any()}).fillna(False)
S["nghi"] = S.mt_lech | S.tang_khac | S.dat_nha
say(f"Nhóm khóa thuộc tính ≥3 tin: {len(S):,} nhóm, {int(S.n.sum()):,} tin. Nghi nhiều lô: {int(S.nghi.sum()):,} nhóm, {int(S.n[S.nghi].sum()):,} tin "
    f"(mặt tiền lệch >20%: {int(S.mt_lech.sum())}; số tầng khác: {int(S.tang_khac.sum())}; vừa đất trống vừa nhà…tầng: {int(S.dat_nha.sum())})")
nghi_rows = T.index[T.k.isin(S.index[S.nghi])]
lost = [i for i in nghi_rows if i not in kA]
say(f"Tin bị bỏ (không còn trong df_scope) thuộc các nhóm nghi: {len(lost):,} = {len(lost) / 48383:.2%} của 48.383 tin bước 6 bỏ")
k_attr3 = [None if (k is not None and str(k) in set(S.index[S.nghi])) else k for k in k_attr]
k3 = kept(components(len(nd), [k_desc, k_attr3]))
say(f"Nếu không nối qua khóa thuộc tính ở các nhóm nghi (giữ liên kết mô tả): còn {len(k3):,} (+{len(k3) - len(kA):,})")
with open(OUT / "nhieu_lo_doc.txt", "w", encoding="utf-8") as fh:
    for k, key in enumerate(S[S.nghi].sample(10, random_state=SEED).index, 1):
        m = T[T.k == key].sort_values("published_at"); s = S.loc[key]
        print(f"\n[L{k:02d}] {len(m)} tin | {m.street_name.iloc[0]} / {m.ward_name.iloc[0]} | {m.price_vnd.iloc[0] / 1e9:g} tỷ | {m.area.iloc[0]:g} m² | "
              f"mặt tiền {sorted(m.frontage_width.dropna().unique().tolist())} | tầng {sorted(m.floor_count.dropna().unique().tolist())} | loại {m.property_type_name.value_counts().to_dict()} | "
              f"cờ: {'mt ' if s.mt_lech else ''}{'tầng ' if s.tang_khac else ''}{'đất+nhà' if s.dat_nha else ''}", file=fh)
        for i, r in m.head(6).iterrows():
            print(f"   - {r.property_type_name} | mt {r.frontage_width} | tầng {r.floor_count} | {str(r.published_at)[:10]} | {sp(r['name'])[:80]} || {sp(r.description)[:110]}", file=fh)
say("Đọc 10 nhóm: results/w2/audit/nhieu_lo_doc.txt")

# ============ 4. Đường ≥ 20 m nguồn cột gốc ============
hdr("4. ĐỘ RỘNG ĐƯỜNG ≥ 20 m NGUỒN CỘT GỐC, MÔ TẢ CÓ KIỆT/HẺM/NGÕ")
sys.path.insert(0, "src/lib")
import regex_extract as rex
sc = pd.read_parquet("df_scope.parquet")
tf = pd.read_parquet("data/interim/tab_features.parquet").sort_values("scope_row").reset_index(drop=True)
TT = [rex.norm_text(a, c) for a, c in zip(sc["name"], sc["description"])]
kiet = np.array([re.search(r"\b(kiệt|hẻm|ngõ)\b", t) is not None for t in TT])
mk = (tf.road_width.values >= 20) & kiet & (tf.road_width_nguon.values == "goc")
say(f"Số tin: {int(mk.sum())}; phân bố giá trị: {pd.Series(tf.road_width.values[mk]).describe().round(1).to_dict()}")
with open(OUT / "duong20_goc_doc.txt", "w", encoding="utf-8") as fh:
    idx = np.random.default_rng(SEED).choice(np.flatnonzero(mk), size=20, replace=False)
    print(f"20 ca ngẫu nhiên (seed {SEED}) trong {int(mk.sum())}. Dòng 'đường': chỗ nhắc đường/lộ giới; dòng 'kiệt': chỗ có kiệt/hẻm/ngõ.", file=fh)
    for k, i in enumerate(idx, 1):
        t = TT[i]
        rm = re.search(r"(đường|lộ giới|mặt tiền|mt)[^.;]{0,25}?\d", t); km = re.search(r"\b(kiệt|hẻm|ngõ)\b", t)
        print(f"{k:2d}. {tf.id[i]} | {sc.property_type_name[i]} | {sc.area[i]:g} m² | {sc.street_name[i]} | đường gốc {tf.road_width[i]:g} m | regex {tf.re_road_width[i]}\n"
              f"    đường: …{t[max(0, rm.start() - 30): rm.end() + 40] if rm else t[:100]}…\n    kiệt  : …{t[max(0, km.start() - 40): km.end() + 50]}…", file=fh)
say("Đọc 20 ca: results/w2/audit/duong20_goc_doc.txt")
LOG.close()

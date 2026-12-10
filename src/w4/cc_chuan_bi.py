# W4 việc 4, chung cư Đà Nẵng: phép ĐO để viết spec (docs/w4/SPEC_CHUNG_CU.md). KHÔNG học mô hình, KHÔNG dựng tập kiểm tra cuối.
# Chỉ đọc data/raw/danang_raw.parquet. Đọc giá và diện tích chỉ để đếm phễu và so luật khử trùng lặp, không tính sai số.
# Tên dự án KHÔNG ghi vào kho: mọi file có tên dự án hoặc nội dung tin ghi ở cache/w4/chung_cu/ (không vào git); log chỉ ghi số đếm.
# Chạy: PYTHONIOENCODING=utf-8 python src/w4/cc_chuan_bi.py
#   → results/w4/log_cc_chuan_bi.txt
#   → cache/w4/chung_cu/cc_du_an_dinh_vi.csv (dự án ≥ 10 tin, cột trống để định vị tay), cc_doc_khu_trung.txt (nhóm để đọc tay)
import re, sys, unicodedata, difflib
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L
from street_norm import norm_key

SEED = L.SEED
CACHE = Path("cache/w4/chung_cu"); CACHE.mkdir(parents=True, exist_ok=True)
LOG = open("results/w4/log_cc_chuan_bi.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower())
    return "".join(ch for ch in x if unicodedata.category(ch) != "Mn").replace("đ", "d")
def norm_proj(x):                                                    # như src/w4/do_san_sang.py
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang)\b", " ", x)   # khác do_san_sang.py: bỏ thêm "đà nẵng"
    return re.sub(r"[^a-z0-9]+", " ", x).strip()

# ---------- 1. phễu (bước 4 nới: đủ phường và (đường hoặc tên dự án)) ----------
raw = pd.read_parquet("data/raw/danang_raw.parquet")
raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce")
raw["published_at"] = pd.to_datetime(raw["published_at"], format="ISO8601", errors="coerce")
raw["ppm"] = raw.price_vnd / raw.area / 1e6
raw["raw_row"] = raw.index
m1 = ~L.is_rent(raw["name"])
m2 = m1 & (raw.property_type_name == "Căn hộ chung cư")
m3 = m2 & (raw.price_vnd > 0) & (raw.area > 0)
co_duong, co_phuong, co_da = ~L.blank(raw.street_name), ~L.blank(raw.ward_name), ~L.blank(raw.project_name)
m4 = m3 & co_phuong & (co_duong | co_da)
m5 = m4 & (raw.ppm >= 0.5) & (raw.ppm <= 1500)
say("1. Phễu chung cư, bước 4 nới:")
for t, m in [("0. Toàn bộ Đà Nẵng", pd.Series(True, index=raw.index)), ("1. Loại tin cho thuê", m1), ("2. Chỉ căn hộ chung cư", m2),
             ("3. Giá > 0, diện tích > 0", m3), ("4. Có phường và (đường hoặc tên dự án)", m4), ("5. Giá/m² trong [0,5; 1.500] triệu", m5)]:
    say(f"   {t:42s} {int(m.sum()):>8,}")
say(f"   Bước 3 → 4 loại: thiếu phường {int((m3 & ~co_phuong).sum()):,}; có phường nhưng thiếu cả đường lẫn dự án {int((m3 & co_phuong & ~co_duong & ~co_da).sum()):,}")
say(f"   Sau bước 5: có tên dự án {int((m5 & co_da).sum()):,} ({(m5 & co_da).sum() / m5.sum():.1%}); có đường {int((m5 & co_duong).sum()):,}; "
    f"có cả hai {int((m5 & co_da & co_duong).sum()):,}; chỉ dự án {int((m5 & co_da & ~co_duong).sum()):,}; chỉ đường {int((m5 & ~co_da & co_duong).sum()):,}")
# 20 tin bị loại ở bước 1 vì cho thuê (đếm thôi, chung cư)
say(f"   Bước 1 trong nhóm chung cư: loại cho thuê {int(((raw.property_type_name == 'Căn hộ chung cư') & ~m1).sum())} tin")

d = raw[m5].reset_index(drop=True)
d["phuong"] = d.ward_name.map(NFC); d["quan"] = d.district_name.map(NFC)
d["du_an"] = d.project_name.fillna("").map(NFC)
d["da_key"] = d.du_an.map(lambda x: norm_proj(x) if x else "")
d["street_key"] = d.street_name.fillna("").map(lambda s: norm_key(NFC(s)) if NFC(s) else "")
d["don_vi"] = np.where(d.da_key != "", "da:" + d.da_key, "dv:" + d.street_key + "|" + d.phuong)   # đơn vị = dự án; không có tên dự án thì (đường × phường)
title = d["name"].map(L.norm_title)
desc = d.description.map(lambda s: L.norm_text(s, keep_digits=True))
N = len(d)

# ---------- 2. luật A cũ: nhóm theo khóa nào, gộp nhầm ở đâu ----------
labA, k_desc, k_attr = L.dedup_labels(d, strict=True, numeric_guard=True)
only_desc = L.components(N, [k_desc]); only_attr = L.components(N, [k_attr])
gA = pd.Series(labA)
szA = gA.map(gA.value_counts())
say(f"\n2. Luật A (mô tả chuẩn hóa giống hệt ≥ 50 ký tự, hoặc cùng (đường, phường, giá, diện tích)): {N:,} → {gA.nunique():,} tin "
    f"(loại {1 - gA.nunique() / N:.1%})")
say(f"   chỉ khóa mô tả: còn {pd.Series(only_desc).nunique():,}; chỉ khóa thuộc tính: còn {pd.Series(only_attr).nunique():,}")
attr_blank = np.array([k is not None and k[0] == "" for k in k_attr])
say(f"   khóa thuộc tính với tên đường TRỐNG (tin chỉ có tên dự án): {int(attr_blank.sum()):,} tin; các tin này nối với nhau chỉ theo (phường, giá, diện tích)")
G2 = d.assign(g=labA)[szA.values >= 2]
def n_khac(col):
    x = G2.groupby("g")[col].agg(lambda v: v[v.astype(str) != ""].nunique() if v.dtype == object else v.dropna().nunique())
    return int((x >= 2).sum()), int(len(x))
for col, ten in [("da_key", "tên dự án"), ("bedroom_count", "số phòng ngủ"), ("street_key", "tên đường")]:
    a, b = n_khac(col)
    say(f"   nhóm luật A (≥ 2 tin) có ≥ 2 {ten} khác nhau: {a:,}/{b:,} ({a / b:.1%})")
G2t = G2.assign(t=title[szA.values >= 2].values).groupby("g").t.nunique()
say(f"   nhóm luật A có ≥ 2 tiêu đề khác nhau: {int((G2t >= 2).sum()):,}/{len(G2t):,}; cỡ nhóm lớn nhất {int(szA.max())} tin; nhóm ≥ 5 tin: {int((gA.value_counts() >= 5).sum())}")

# ---------- 3. hai luật ứng viên ----------
# B′ (ít gộp): nối hai tin khi (B1) cùng tiêu đề chuẩn hóa khác rỗng, cùng giá, cùng diện tích; hoặc (B2) cùng mô tả chuẩn hóa giữ chữ số (≥ 50 ký tự)
#     và diện tích lệch < 1 m² (khóa diện tích làm tròn xuống và làm tròn gần nhất). KHÔNG đòi cùng đơn vị, để bắt bản sao ghi hai tên dự án khác nhau.
# C  (gộp nhiều hơn): B′ cộng (C3) cùng đơn vị (dự án; không có tên dự án thì đường × phường), cùng giá, cùng diện tích
#     (tức luật A, nhưng thay "tên đường" bằng "đơn vị dự án", và bỏ việc nối các tin có tên đường trống chỉ theo (phường, giá, diện tích)).
KB1 = [(t, p, a) if t else None for t, p, a in zip(title, d.price_vnd, d.area)]
KB2a = [(x, int(np.floor(a))) if len(x) >= 50 else None for x, a in zip(desc, d.area)]
KB2b = [(x, int(np.floor(a + 0.5))) if len(x) >= 50 else None for x, a in zip(desc, d.area)]
KC3 = list(zip(d.don_vi, d.price_vnd, d.area))
labB = L.components(N, [KB1, KB2a, KB2b])
labC = L.components(N, [KB1, KB2a, KB2b, KC3])
for ten, lab in [("B′", labB), ("C", labC)]:
    g = pd.Series(lab); sz = g.map(g.value_counts()).values
    Gm = d.assign(g=lab)[sz >= 2]
    nda = Gm[Gm.da_key != ""].groupby("g").da_key.nunique()
    npn = Gm.groupby("g").bedroom_count.agg(lambda v: v.dropna().nunique())
    say(f"\n3. Luật {ten}: {N:,} → {g.nunique():,} tin (loại {1 - g.nunique() / N:.1%}); nhóm ≥ 2 tin {int((g.value_counts() >= 2).sum()):,}; "
        f"nhóm có ≥ 2 tên dự án khác nhau {int((nda >= 2).sum())}; nhóm có ≥ 2 số phòng ngủ khác nhau {int((npn >= 2).sum())}; "
        f"nhóm lớn nhất {int(g.value_counts().max())} tin; nhóm ≥ 5 tin {int((g.value_counts() >= 5).sum())}")
say(f"   riêng B1: còn {pd.Series(L.components(N, [KB1])).nunique():,}; riêng B2: còn {pd.Series(L.components(N, [KB2a, KB2b])).nunique():,}; "
    f"riêng C3: còn {pd.Series(L.components(N, [KC3])).nunique():,}")
bc = pd.DataFrame({"B": labB, "C": labC, "A": labA})
assert (bc.groupby("B").C.nunique() == 1).all()                    # B′ nằm gọn trong C
say(f"   nhóm C bị B′ tách thành ≥ 2 nhóm: {int((bc.groupby('C').B.nunique() >= 2).sum()):,}; nhóm B′ trải ≥ 2 nhóm A: {int((bc.groupby('B').A.nunique() >= 2).sum()):,}; "
    f"nhóm C trải ≥ 2 nhóm A: {int((bc.groupby('C').A.nunique() >= 2).sum()):,}")
gB = pd.Series(labB)

# ---------- 4. mẫu đọc tay (chỉ chuẩn bị; đọc sau khi duyệt spec) ----------
rng = np.random.default_rng(SEED)
tach = bc.groupby("C").B.nunique(); tach = tach.index[tach >= 2].to_numpy()
gb_multi = gB.value_counts(); gb_multi = gb_multi.index[gb_multi >= 2].to_numpy()
mau_1 = rng.choice(tach, size=min(30, len(tach)), replace=False)
mau_2 = rng.choice(gb_multi, size=min(30, len(gb_multi)), replace=False)
def in_nhom(fh, idx):
    for i in idx:
        r = d.iloc[i]
        print(f"  [{r.published_at:%Y-%m-%d}] raw_row {r.raw_row} | dự án: {r.du_an or '(trống)'} | {r.street_name} / {r.phuong} | giá {r.price_vnd / 1e9:.3f} tỷ | "
              f"{r.area:g} m² | PN {r.bedroom_count} | nhóm B′ {labB[i]}", file=fh)
        print(f"     tiêu đề: {' '.join(str(r['name']).split())[:160]}", file=fh)
        print(f"     mô tả  : {' '.join(str(r.description).split())[:300]}", file=fh)
with open(CACHE / "cc_doc_khu_trung.txt", "w", encoding="utf-8") as fh:
    print("Mẫu 1: 30 nhóm luật C bị luật B′ tách, tức chỉ nối qua (đơn vị, giá, diện tích) (seed 42). Nhãn cả nhóm: 'cùng căn' / 'khác căn' / 'không rõ'.\n", file=fh)
    for k, g in enumerate(mau_1, 1):
        idx = np.flatnonzero(labC == g)
        idx = idx[np.argsort(labB[idx], kind="stable")][:8]
        print(f"===== M1-{k}/30 ({int((labC == g).sum())} tin, {len(set(labB[labC == g]))} nhóm B′) =====", file=fh); in_nhom(fh, idx)
    print("\nMẫu 2: 30 nhóm luật B′ (≥ 2 tin, seed 42). Nhãn như trên.\n", file=fh)
    for k, g in enumerate(mau_2, 1):
        idx = np.flatnonzero(labB == g)[:8]
        print(f"===== M2-{k}/30 ({int((labB == g).sum())} tin) =====", file=fh); in_nhom(fh, idx)
    Gb = d.assign(g=labB)[gB.map(gB.value_counts()).values >= 2]
    nda = Gb[Gb.da_key != ""].groupby("g").da_key.nunique(); nhieu = nda.index[nda >= 2].to_numpy()
    mau_3 = np.random.default_rng(SEED + 1).choice(nhieu, size=min(20, len(nhieu)), replace=False)
    print("\nMẫu 3: 20 nhóm luật B′ có ≥ 2 tên dự án khác nhau (seed 43). Nhãn: 'cùng căn' / 'khác căn' / 'không rõ'; "
          "ghi thêm 'tên biến thể của cùng dự án' hay 'hai dự án khác nhau'.\n", file=fh)
    for k, g in enumerate(mau_3, 1):
        idx = np.flatnonzero(labB == g)[:8]
        print(f"===== M3-{k}/20 ({int((labB == g).sum())} tin) =====", file=fh); in_nhom(fh, idx)
say(f"\n4. Mẫu đọc tay ghi ở cache/w4/chung_cu/cc_doc_khu_trung.txt: {len(mau_1)} nhóm C bị B′ tách, {len(mau_2)} nhóm B′, "
    f"{len(mau_3)} nhóm B′ có ≥ 2 tên dự án (chưa gán nhãn; gán sau khi duyệt spec)")
dC = d.assign(g=labC).sort_values("published_at", kind="stable").drop_duplicates("g", keep="last")

# ---------- 5. dự án (đếm theo luật B′, luật ít gộp hơn) ----------
dB = d.assign(g=labB).sort_values("published_at", kind="stable").drop_duplicates("g", keep="last")
co = dB.da_key != ""
vc = dB.da_key[co].value_counts()
say(f"\n5. Sau luật B′: {len(dB):,} tin; có tên dự án {int(co.sum()):,} ({co.mean():.1%}); {len(vc)} tên dự án chuẩn hóa; "
    f"dự án ≥ 10 tin {int((vc >= 10).sum())} (chứa {vc[vc >= 10].sum() / vc.sum():.1%} tin có tên dự án); 10 dự án lớn nhất {vc.head(10).sum() / vc.sum():.1%}; "
    f"lớn nhất {vc.iloc[0] / len(dB):.1%} toàn bộ tin")
# tin không có tên dự án: tìm tên dự án đã biết (≥ 10 tin, khóa ≥ 6 ký tự) trong tiêu đề + mô tả
known = [k for k in vc.index[vc >= 10] if len(k) >= 6]
txt = (dB["name"].fillna("") + " " + dB.description.fillna("")).map(lambda s: " " + re.sub(r"[^a-z0-9]+", " ", bo_dau(s)) + " ")
tim = txt[~co].map(lambda s: [k for k in known if f" {k} " in s])
say(f"   tin không có tên dự án: {int((~co).sum()):,}; tìm được đúng 1 tên dự án đã biết trong văn bản: {int((tim.map(len) == 1).sum()):,}; ≥ 2 tên: {int((tim.map(len) >= 2).sum()):,}")
# tin có tên dự án: văn bản có nhắc ĐÚNG dự án của cột project_name không, hay nhắc một dự án khác (khóa so khớp bỏ "da nang/danang")
mk = lambda k: re.sub(r"\b(da nang|danang|dn)\b", " ", k).split()
MK = {k: " " + " ".join(mk(k)) + " " for k in vc.index[vc >= 10] if len(" ".join(mk(k))) >= 5}
def nhac(row_txt, own):
    hits = [k for k, m in MK.items() if m in row_txt]
    return ("có nhắc đúng dự án" if own in hits else "chỉ nhắc dự án khác" if hits else "không nhắc dự án ≥ 10 tin nào")
nh = pd.Series([nhac(t, k) for t, k in zip(txt[co], dB.da_key[co])])
say("   tin có tên dự án, văn bản so với cột project_name (khớp chuỗi, xấp xỉ): " + ", ".join(f"{k} {v / len(nh):.1%}" for k, v in nh.value_counts().items()))
khac = np.flatnonzero((nh == "chỉ nhắc dự án khác").values)
m4_ = np.random.default_rng(SEED + 2).choice(khac, size=min(30, len(khac)), replace=False)
# thêm 22/11/2026 (decision_log điểm 243): lưu tổng thể của mẫu 4 để rút mẫu 5 (src/w4/cc_mau5.py); không đổi gì ở trên
pd.DataFrame({"raw_row": dB[co].raw_row.values, "cot_du_an": dB[co].du_an.values, "loai": nh.values,
              "trong_mau4": np.isin(np.arange(int(co.sum())), m4_),
              "van_ban_nhac": [", ".join(kk for kk, m in MK.items() if m in t) for t in txt[co]]}).to_parquet(CACHE / "cc_tong_the_mau4.parquet")
dBc = dB[co].reset_index(drop=True); txc = txt[co].reset_index(drop=True)
with open(CACHE / "cc_doc_du_an.txt", "w", encoding="utf-8") as fh:
    print("Mẫu 4: 30 tin có cột project_name nhưng văn bản chỉ nhắc dự án khác (seed 44). Nhãn: 'cột sai' / 'cột đúng, văn bản nhắc dự án lân cận' / 'không rõ'.\n", file=fh)
    for k, i in enumerate(m4_, 1):
        r = dBc.iloc[i]
        print(f"===== M4-{k}/30 | raw_row {r.raw_row} | cột dự án: {r.du_an} | {r.street_name} / {r.phuong} | văn bản nhắc: "
              f"{', '.join(kk for kk, m in MK.items() if m in txc[i])} =====", file=fh)
        print(f"     tiêu đề: {' '.join(str(r['name']).split())[:160]}", file=fh)
        print(f"     mô tả  : {' '.join(str(r.description).split())[:300]}\n", file=fh)
say(f"   Mẫu 4 (30 tin 'chỉ nhắc dự án khác') ghi ở cache/w4/chung_cu/cc_doc_du_an.txt (chưa gán nhãn)")
nu = dB[~co].don_vi.value_counts()
say(f"   phần không có tên dự án, theo (đường × phường): {len(nu):,} đơn vị; đơn vị ≥ 10 tin {int((nu >= 10).sum())}")
pw = dB[co].groupby("da_key").phuong.nunique()
say(f"   dự án có tin ở ≥ 2 phường: {int((pw >= 2).sum())}/{len(pw)}; dự án có tin ở ≥ 2 quận: {int((dB[co].groupby('da_key').quan.nunique() >= 2).sum())}")
qv = dB.quan.value_counts()
say("   số tin theo quận: " + ", ".join(f"{k} {v:,}" for k, v in qv.items()))
say("   số dự án (≥ 1 tin) theo quận (quận phổ biến nhất của dự án): " + ", ".join(f"{k} {v}" for k, v in dB[co].groupby("da_key").quan.agg(lambda v: v.mode()[0]).value_counts().items()))
ym = dB.published_at.dt.strftime("%Y-%m").value_counts().sort_index()
say("   số tin theo tháng: " + ", ".join(f"{k} {v:,}" for k, v in ym.items()))

# CSV định vị tay: dự án ≥ 10 tin (sau luật B)
rows = []
keys10 = list(vc.index[vc >= 10])
for k in keys10:
    s = dB[dB.da_key == k]
    bt = Counter(s.du_an).most_common()
    rows.append(dict(ma_du_an=f"DA{len(rows) + 1:03d}", ten_chuan_hoa=k, ten_pho_bien=bt[0][0], bien_the=" | ".join(f"{t} ({n})" for t, n in bt),
                     so_tin=len(s), so_tin_luat_C=int(dC[dC.da_key == k].shape[0]), phuong_pho_bien=s.phuong.mode()[0], quan_pho_bien=s.quan.mode()[0],
                     duong_pho_bien=(s.street_name.dropna().map(NFC).mode()[0] if s.street_name.notna().any() else ""),
                     ten_gan_giong=", ".join(c for c in difflib.get_close_matches(k, [x for x in vc.index if x != k], n=3, cutoff=0.8)),
                     vi_do="", kinh_do="", nguon="", ghi_chu=""))
pd.DataFrame(rows).to_csv(CACHE / "cc_du_an_dinh_vi.csv", index=False, encoding="utf-8-sig")
say(f"   Đã ghi cache/w4/chung_cu/cc_du_an_dinh_vi.csv: {len(rows)} dự án ≥ 10 tin, chứa {sum(r['so_tin'] for r in rows):,} tin "
    f"({sum(r['so_tin'] for r in rows) / len(dB):.1%} toàn bộ tin sau luật B′); {sum(bool(r['ten_gan_giong']) for r in rows)} dự án có tên gần giống dự án khác (cột ten_gan_giong)")

# ---------- 6. độ phủ của đặc trưng regex dự kiến (đếm, không dùng giá) ----------
T = (dB["name"].fillna("") + " . " + dB.description.fillna("")).map(lambda s: NFC(s).lower())
RX = {"tầng của căn (số)": r"(?:tầng|lầu)\s*(?:số\s*)?\d{1,2}\b",
      "tầng của căn (chữ: cao/trung/thấp)": r"tầng\s*(?:cao|trung|thấp)",
      "view biển": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:trực\s*diện\s*)?biển",
      "view sông": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*sông",
      "view thành phố/pháo hoa/núi": r"(?:view|hướng|nhìn(?:\s*ra)?)\s*(?:thành\s*phố|pháo\s*hoa|núi|cầu)",
      "sổ hồng/sổ đỏ": r"sổ\s*(?:hồng|đỏ)", "sở hữu lâu dài": r"lâu\s*dài", "50 năm": r"50\s*năm", "HĐMB": r"hđmb|hợp\s*đồng\s*mua\s*bán",
      "nội thất đầy đủ": r"(?:full|đầy\s*đủ|trọn\s*bộ)\s*nội\s*thất|nội\s*thất\s*(?:đầy\s*đủ|cao\s*cấp)",
      "bàn giao thô / cơ bản": r"bàn\s*giao\s*thô|nội\s*thất\s*cơ\s*bản",
      "căn góc": r"căn\s*góc", "studio": r"studio", "duplex/penthouse": r"duplex|penthouse|thông\s*tầng",
      "condotel/officetel": r"condotel|officetel|căn\s*hộ\s*khách\s*sạn",
      "đang cho thuê / dòng tiền": r"đang\s*cho\s*thuê|dòng\s*tiền", "chiết khấu/trả góp (giá bán của chủ đầu tư)": r"chiết\s*khấu|trả\s*góp|thanh\s*toán\s*\d"}
say(f"\n6. Độ phủ đặc trưng regex dự kiến (trên {len(dB):,} tin sau luật B′):")
for k, p in RX.items():
    say(f"   {k:42s} {T.str.contains(p, regex=True).mean():6.1%}")
for c in ["bedroom_count", "bathroom_count", "house_direction", "balcony_direction", "floor_count"]:
    v = dB[c]
    so = pd.api.types.is_numeric_dtype(v)
    ok = (pd.to_numeric(v, errors="coerce").fillna(0) > 0) if so else ~L.blank(v.astype(object))
    say(f"   cột gốc {c:38s} {ok.mean():6.1%}")
LOG.close()

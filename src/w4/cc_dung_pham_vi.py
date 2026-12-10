# W4 chung cư: dựng phạm vi, gán dự án, khử trùng lặp (luật C), nhóm, TẬP KHÓA, fold (decision_log điểm 237, 242–252; docs/w4/SPEC_CHUNG_CU.md mục 1–4, 7).
# KHÔNG học mô hình. Đọc giá/diện tích chỉ để lọc phễu và khóa khử trùng lặp.
# Chạy MỘT lần: python src/w4/cc_dung_pham_vi.py
#   → data/processed/df_scope_cc.parquet, data/lockbox/chung_cu_lockbox_ids.csv (KHÔNG mở lại), results/w4/cc_folds.parquet,
#     data/labels/w4/cc_du_an_can_dinh_vi.csv, results/w4/log_cc_dung_pham_vi.txt
import re, sys, hashlib, unicodedata
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L
from street_norm import norm_key

SEED = L.SEED
LOCK = Path("data/lockbox/chung_cu_lockbox_ids.csv")
assert not LOCK.exists(), "tập khóa đã có: không dựng lại"
LOCK.parent.mkdir(parents=True, exist_ok=True)
LOG = open("results/w4/log_cc_dung_pham_vi.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
def norm_proj(x):                                                   # như src/w4/cc_chuan_bi.py
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
nt = lambda s: " " + re.sub(r"[^a-z0-9]+", " ", bo_dau(s)) + " "

# ---------- 1. phễu (spec mục 1) ----------
raw = pd.read_parquet("data/raw/danang_raw.parquet")
raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce")
raw["published_at"] = pd.to_datetime(raw["published_at"], format="ISO8601", errors="coerce")
raw["ppm"] = raw.price_vnd / raw.area / 1e6
raw["raw_row"] = raw.index
m1 = ~L.is_rent(raw["name"]); m2 = m1 & (raw.property_type_name == "Căn hộ chung cư"); m3 = m2 & (raw.price_vnd > 0) & (raw.area > 0)
co_duong, co_phuong, co_da = ~L.blank(raw.street_name), ~L.blank(raw.ward_name), ~L.blank(raw.project_name)
m4 = m3 & co_phuong & (co_duong | co_da); m5 = m4 & (raw.ppm >= 0.5) & (raw.ppm <= 1500)
pheu = [("0. Toàn bộ Đà Nẵng", len(raw)), ("1. Loại tin cho thuê", int(m1.sum())), ("2. Chỉ căn hộ chung cư", int(m2.sum())), ("3. Giá > 0, diện tích > 0", int(m3.sum())),
        ("4. Có phường và (đường hoặc tên dự án)", int(m4.sum())), ("5. Giá/m² trong [0,5; 1.500] triệu", int(m5.sum()))]
d = raw[m5].reset_index(drop=True)
d["phuong"] = d.ward_name.map(NFC); d["quan"] = d.district_name.map(NFC)
d["street_key"] = d.street_name.fillna("").map(lambda s: norm_key(NFC(s)) if NFC(s) else "")
N = len(d)

# ---------- 2. gán dự án, luật bản 2 (điểm 242, 250) ----------
K = list(pd.read_csv("cache/w4/chung_cu/cc_du_an_dinh_vi_ban1.csv").ten_chuan_hoa); assert len(K) == 60
GOP = {"fpt plaza 1": "fpt plaza 1 3 4", "fpt plaza 3": "fpt plaza 1 3 4", "fpt plaza 4": "fpt plaza 1 3 4"}
gop = lambda k: GOP.get(k, k)
KR = {k: gop(k) for k in K if (len(k.split()) >= 2 or len(k) >= 7) and k != "downtown"}
KR["mia plaza"] = "mia center point"
cot = d.project_name.fillna("").map(lambda x: gop(norm_proj(x)) if NFC(x) else "")
txt = (d["name"].fillna("").astype(str) + " " + d.description.fillna("").astype(str)).map(nt)
def gan(t, c):
    h = {v for k, v in KR.items() if f" {k} " in t}
    return (next(iter(h)), "văn bản") if len(h) == 1 else ((c, "cột") if c else ("", "không có"))
g = [gan(t, c) for t, c in zip(txt, cot)]
d["du_an_tin"] = [x[0] for x in g]; nguon = pd.Series([x[1] for x in g])
doi = (nguon == "văn bản") & (cot != "") & (d.du_an_tin != cot)
say("2. Gán dự án (luật bản 2): " + ", ".join(f"{k} {v:,}" for k, v in nguon.value_counts().items())
    + f"; trong đó đổi khác cột {int(doi.sum()):,} tin; gán cho tin có cột trống {int(((nguon == 'văn bản') & (cot == '')).sum()):,} tin")
d["don_vi_tin"] = np.where(d.du_an_tin != "", "da:" + d.du_an_tin, "dv:" + d.street_key + "|" + d.phuong)

# ---------- 3. khử trùng lặp, luật C (điểm 237) ----------
title = d["name"].map(L.norm_title)
desc = d.description.map(lambda s: L.norm_text(s, keep_digits=True))
KB1 = [(t, p, a) if t else None for t, p, a in zip(title, d.price_vnd, d.area)]
KB2a = [(x, int(np.floor(a))) if len(x) >= 50 else None for x, a in zip(desc, d.area)]
KB2b = [(x, int(np.floor(a + 0.5))) if len(x) >= 50 else None for x, a in zip(desc, d.area)]
KC3 = list(zip(d.don_vi_tin, d.price_vnd, d.area))
labC = L.components(N, [KB1, KB2a, KB2b, KC3])
labB = L.components(N, [KB1, KB2a, KB2b])                          # chỉ để đếm cột so_tin (B′) của file định vị
d["nhom_C"] = labC
mode_da = d[d.du_an_tin != ""].groupby("nhom_C").du_an_tin.agg(lambda v: Counter(v).most_common(1)[0][0])
kc = d.sort_values("published_at", kind="stable").drop_duplicates("nhom_C", keep="last").copy()
kc["n_ban_sao"] = kc.nhom_C.map(d.nhom_C.value_counts()).values
kc["du_an"] = kc.nhom_C.map(mode_da).fillna("").values
kc["don_vi"] = np.where(kc.du_an != "", "da:" + kc.du_an, "dv:" + kc.street_key + "|" + kc.phuong)
pheu.append(("8. Khử trùng lặp luật C (giữ tin mới nhất)", len(kc)))
# ---------- cờ quảng cáo (điểm 245) ----------
QC = r"mở\s*bán|booking|giỏ\s*hàng|ra\s*mắt|nhận\s*đặt\s*chỗ|giá\s*(?:chỉ\s*)?từ|quỹ\s*căn|suất\s*ngoại\s*giao"
kc["co_quang_cao"] = (kc["name"].fillna("") + " . " + kc.description.fillna("")).map(lambda s: NFC(s).lower()).str.contains(QC, regex=True).astype(int)
S = kc.sort_values("raw_row").reset_index(drop=True)
S["id"] = "c" + S.raw_row.astype(str)
S["y"] = np.log(S.ppm)
say("1. Phễu:"); [say(f"   {t:44s} {n:>8,}") for t, n in pheu]
say(f"   Cờ quảng cáo mở bán: {S.co_quang_cao.mean():.1%} số tin ({int(S.co_quang_cao.sum()):,}); không loại")
say(f"   Dự án: {S[S.du_an != ''].du_an.nunique()} dự án, {(S.du_an != '').mean():.1%} số tin; phần không có dự án: {S[S.du_an == ''].don_vi.nunique()} đơn vị (đường × phường), "
    f"{int((S.du_an == '').sum()):,} tin")

# ---------- 4. nhóm tài sản, nhóm dự án ----------
tS = S["name"].map(L.norm_title)
KT1 = [(t, p, a) if t else None for t, p, a in zip(tS, S.price_vnd, S.area)]
KT2 = [(t, a, u) if t else None for t, a, u in zip(tS, S.area, S.don_vi)]
S["nhom_tai_san"] = pd.factorize(L.components(len(S), [KT1, KT2]))[0]
S["nhom_du_an"] = pd.factorize(L.components(len(S), [list(S.don_vi), KT1, KT2]))[0]
nd = S.groupby("nhom_du_an").don_vi.nunique()
say(f"\n4. Nhóm tài sản {S.nhom_tai_san.nunique():,} (nhóm ≥ 2 tin {int((S.nhom_tai_san.value_counts() >= 2).sum())}); nhóm dự án {S.nhom_du_an.nunique():,} "
    f"(nối ≥ 2 đơn vị: {int((nd >= 2).sum())}; lớn nhất {S.nhom_du_an.value_counts().max():,} tin)")

# ---------- 5. tập khóa (spec mục 4; điểm 251) ----------
doc = set()
for f in ["cc_doc_khu_trung.txt", "cc_doc_du_an.txt", "cc_doc_mau5.txt"]:
    doc |= {int(x) for x in re.findall(r"raw_row (\d+)", open(f"cache/w4/chung_cu/{f}", encoding="utf-8").read())}
S["da_doc_tay"] = S.raw_row.isin(doc)
say(f"\n5. Tin đã đọc tay (mẫu 1–5): {len(doc)} raw_row; còn trong phạm vi sau khử trùng lặp: {int(S.da_doc_tay.sum())}")
gq = S.groupby("nhom_du_an").quan.agg(lambda v: Counter(v).most_common(1)[0][0])
gsize = S.nhom_du_an.value_counts()
rng = np.random.default_rng(SEED)
chon = []
for q in sorted(S.quan.unique()):
    nq = int((S.quan == q).sum()); target, cap = 0.15 * nq, 0.20 * nq
    gs = gq.index[gq == q].to_numpy(); gs = gs[rng.permutation(len(gs))]
    tot = 0
    for gg in gs:
        if tot >= target: break
        if tot + gsize[gg] <= cap:
            chon.append(gg); tot += gsize[gg]
trong = S.nhom_du_an.isin(chon).values
S["tap"] = np.where(trong & S.da_doc_tay.values, "bo", np.where(trong, "khoa", "cv"))
LB = S.loc[S.tap == "khoa", ["raw_row", "id", "nhom_du_an", "quan"]].rename_axis("scope_row").reset_index()
S.to_parquet("data/processed/df_scope_cc.parquet")
LB.to_csv(LOCK, index=False, encoding="utf-8-sig")
md5 = hashlib.md5(LOCK.read_bytes()).hexdigest()
md5_s = hashlib.md5(Path("data/processed/df_scope_cc.parquet").read_bytes()).hexdigest()
k, c, b = (S.tap == "khoa"), (S.tap == "cv"), (S.tap == "bo")
say(f"   Tập khóa: {int(k.sum()):,} tin ({k.mean():.1%}), {len(chon)} nhóm dự án, {S[k & (S.du_an != '')].du_an.nunique()} dự án có tên; "
    f"phần CV {int(c.sum()):,}; bỏ (đã đọc tay, thuộc nhóm khóa) {int(b.sum())}")
top = S[k & (S.du_an != "")].du_an.value_counts().head(3)
say("   3 dự án lớn nhất trong tập khóa: " + "; ".join(f"{a} {n:,} tin" for a, n in top.items()))
say(f"   md5 {LOCK}: {md5}; md5 data/processed/df_scope_cc.parquet: {md5_s}")
Q = pd.DataFrame({"n": S.quan.value_counts(), "khoa": S[k].quan.value_counts()}).fillna(0).astype(int); Q["ti_le"] = Q.khoa / Q.n
say("   Theo quận: " + "; ".join(f"{q} {r.khoa}/{r.n} ({r.ti_le:.1%})" for q, r in Q.iterrows()))
ym = S.published_at.dt.strftime("%Y-%m")
M = pd.DataFrame({"toàn bộ %": ym.value_counts(normalize=True), "tập khóa %": ym[k].value_counts(normalize=True)}).sort_index() * 100
say("   Theo tháng (%): " + "; ".join(f"{i} {r['toàn bộ %']:.1f}/{r['tập khóa %']:.1f}" for i, r in M.iterrows()))
say(f"   Cờ quảng cáo: tập khóa {S[k].co_quang_cao.mean():.1%}, phần CV {S[c].co_quang_cao.mean():.1%}")
# kiểm
assert not set(S[k].id) & set(S[c].id)
assert (S.groupby("nhom_du_an").tap.agg(lambda v: len(set(v) - {"bo"})) <= 1).all(), "nhóm dự án trải hai phía"
assert not (k & S.da_doc_tay).any()
assert (Q.ti_le <= 0.20 + 1e-12).all()

# ---------- 6. fold (phần CV) ----------
F = pd.DataFrame({"scope_row": S.index, "id": S.id, "raw_row": S.raw_row, "tap": S.tap})
Cv = S[c]
for s in range(42, 47):
    F[f"fold_du_an_s{s}"] = -1
    F.loc[Cv.index, f"fold_du_an_s{s}"] = L.greedy_folds(Cv.nhom_du_an.values, seed=s)
    assert pd.DataFrame({"g": Cv.nhom_du_an, "f": F.loc[Cv.index, f"fold_du_an_s{s}"]}).groupby("g").f.nunique().max() == 1
F.to_parquet("results/w4/cc_folds.parquet")
sz = F.loc[Cv.index, "fold_du_an_s42"].value_counts().sort_index()
say(f"\n6. Fold fold_du_an_s42: cỡ {sz.tolist()}; mỗi nhóm dự án nằm gọn trong 1 fold (5 lần chia)")

# ---------- 7. file dự án cần định vị (điểm 252): mọi dự án ≥ 10 tin, gồm cả tập khóa; không giá, không đánh dấu tập khóa ----------
dB = d.assign(gB=labB).sort_values("published_at", kind="stable")
modeB = d[d.du_an_tin != ""].assign(gB=labB[(d.du_an_tin != "").values]).groupby("gB").du_an_tin.agg(lambda v: Counter(v).most_common(1)[0][0])
kB = dB.drop_duplicates("gB", keep="last").copy(); kB["du_an"] = kB.gB.map(modeB).fillna("")
vB = kB[kB.du_an != ""].du_an.value_counts(); vC = S[S.du_an != ""].du_an.value_counts()
cu = pd.read_csv("cache/w4/chung_cu/cc_du_an_dinh_vi_ban1.csv", encoding="utf-8-sig")
ma_cu = dict(zip(cu.ten_chuan_hoa, cu.ma_du_an)); so_cu = dict(zip(cu.ten_chuan_hoa, cu.so_tin))
rows = []
for kk in vB.index[vB >= 10]:
    s_ = kB[kB.du_an == kk]
    bt = Counter(s_.project_name.fillna("(cột trống)").map(NFC)).most_common()
    if kk in ma_cu: ma, td = ma_cu[kk], ("" if abs(int(vB[kk]) - int(so_cu[kk])) == 0 else f"số tin đổi {int(so_cu[kk])} → {int(vB[kk])}")
    elif kk == "fpt plaza 1 3 4": ma, td = ma_cu["fpt plaza 1"], "gộp FPT Plaza 1 (" + ma_cu["fpt plaza 1"] + "), 3 (" + ma_cu["fpt plaza 3"] + "), 4 (" + ma_cu["fpt plaza 4"] + ")"
    else: ma, td = None, "mới"
    rows.append(dict(ma_du_an=ma, ten_chuan_hoa=kk, ten_pho_bien=bt[0][0], bien_the=" | ".join(f"{t} ({n})" for t, n in bt), so_tin=int(vB[kk]),
                     so_tin_luat_C=int(vC.get(kk, 0)), phuong_pho_bien=s_.phuong.mode()[0], quan_pho_bien=s_.quan.mode()[0],
                     duong_pho_bien=(s_.street_name.dropna().map(NFC).mode()[0] if s_.street_name.notna().any() else ""), ten_gan_giong="",
                     vi_do="", kinh_do="", nguon="", ghi_chu="", thay_doi=td))
moi_k = {r["ten_chuan_hoa"] for r in rows}
n_moi = max(int(x[2:]) for x in cu.ma_du_an)
for r in rows:
    if r["ma_du_an"] is None: n_moi += 1; r["ma_du_an"] = f"DA{n_moi:03d}"
for kk in cu.ten_chuan_hoa:                                         # dự án của bản đầu không còn dòng riêng
    if kk in moi_k or kk == "fpt plaza 1": continue                 # fpt plaza 1 giữ mã cho dự án gộp
    td = f"gộp vào {ma_cu['fpt plaza 1']} (fpt plaza 1 3 4)" if kk in GOP else f"biến mất (còn {int(vB.get(kk, 0))} tin sau gán lại)"
    r0 = cu[cu.ten_chuan_hoa == kk].iloc[0].to_dict(); r0.update(so_tin=int(vB.get(kk, 0)), so_tin_luat_C=int(vC.get(kk, 0)), thay_doi=td,
                                                             vi_do="", kinh_do="", nguon="", ghi_chu="")
    rows.append(r0)
import difflib
P = pd.DataFrame(rows)
con = [x for x in P.ten_chuan_hoa if not str(P.set_index("ten_chuan_hoa").loc[x, "thay_doi"]).startswith(("gộp vào", "biến mất"))]
P["ten_gan_giong"] = [", ".join(difflib.get_close_matches(x, [y for y in con if y != x], n=3, cutoff=0.8)) for x in P.ten_chuan_hoa]
P = P.sort_values("ma_du_an").reset_index(drop=True)
P.to_csv("data/labels/w4/cc_du_an_can_dinh_vi.csv", index=False, encoding="utf-8-sig")
con_dv = P[~P.thay_doi.str.startswith(("gộp vào", "biến mất"))]
say(f"\n7. data/labels/w4/cc_du_an_can_dinh_vi.csv: {len(con_dv)} dự án cần định vị (≥ 10 tin theo B′), chứa {con_dv.so_tin_luat_C.sum():,} tin theo luật C "
    f"({con_dv.so_tin_luat_C.sum() / len(S):.1%} số tin của df_scope_cc)")
say("   thay_doi: " + "; ".join(f"{r.ma_du_an} {r.ten_chuan_hoa}: {r.thay_doi}" for r in P.itertuples() if r.thay_doi and not r.thay_doi.startswith("số tin đổi")))
say(f"   số dự án chỉ đổi số tin: {int(P.thay_doi.str.startswith('số tin đổi').sum())}; không đổi: {int((P.thay_doi == '').sum())}")
LOG.close()

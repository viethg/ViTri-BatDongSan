# Kiểm chứng rà soát 11/11/2026, phần 3 (12/11/2026): A khử trùng lặp, B nhóm fold, C regex "m2", D tính hợp lý giá trị hợp nhất.
# CHỈ ĐỌC; chỉ ghi vào results/w2/audit/. Không sửa script, không chạy mô hình, không tạo fold mới.
# Chạy từ thư mục dự án: python src/w2/audit/audit_1111_c.py
# Đầu ra: results/w2/audit/log_audit_1111_c.txt, results/w2/audit/dedup_mau.txt, results/w2/audit/m2_phan_loai.csv, results/w2/audit/hop_ly_vi_du.txt
import json, re, sys, types, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.model_selection import GroupKFold
sys.path.insert(0, "src/lib")
from street_norm import norm_key

SEED = 42
OUT = Path("results/w2/audit")
LOG = open(OUT / "log_audit_1111_c.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
def hdr(t):
    say("\n" + "=" * 100); say(t); say("=" * 100)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
norm_title = lambda s: re.sub(r"\s+", " ", NFC(s).lower())          # cùng chuẩn hóa tiêu đề với audit_1111_b.py (name_n)

# ---------- dữ liệu chung ----------
nb = json.load(open("src/w1/R2_phieu_du_lieu.ipynb", encoding="utf-8"))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
exec(next(c for c in cells if "DEDUP_SRC = r'''" in c).split("DEDUP_SRC = r'''", 1)[1].split("'''", 1)[0])
nd = pd.read_parquet("data/processed/df_scope_nodedup.parquet").reset_index(drop=True)
nd["phuong"] = nd.ward_name.map(NFC)
nd["unit_cv"] = nd.street_name.map(lambda s: norm_key(NFC(s))) + "|" + nd.phuong
nd["name_n"] = nd["name"].fillna("").map(norm_title)
cols7 = ["name", "description", "price", "area", "published_at", "street_name", "ward_name"]
raw = pd.read_parquet("data/raw/danang_raw.parquet", columns=cols7).reset_index(names="raw_row")
raw["published_at"] = pd.to_datetime(raw.published_at, format="ISO8601", errors="coerce")
rid = nd[cols7].reset_index(names="row").merge(raw, on=cols7, how="left").groupby("row").raw_row.min()
nd["id"] = "r" + rid.reindex(nd.index).astype(int).astype(str)

# ---------- ba quy tắc ----------
lab_A, k_desc, k_attr_A = dedup_labels(nd, True, numeric_guard=True)
street = nd.street_name.fillna("").str.strip().str.lower(); ward = nd.ward_name.fillna("").str.strip().str.lower()
isnum = street.map(lambda s: RE_NUM_STREET.match(s) is not None).values
k_attr_B = [None if g else (a, b, t, p, ar) for g, a, b, t, p, ar in zip(isnum, street, ward, nd.property_type_name, nd.price_vnd, nd.area)]
k_desc_C = [None if dk is None else (dk, p, ar) for dk, p, ar in zip(k_desc, nd.price_vnd, nd.area)]
LAB = {"A": lab_A, "B": components(len(nd), [k_desc, k_attr_B]), "C": components(len(nd), [k_desc_C, k_attr_A])}
def kept_rows(lab):
    return set(pd.DataFrame({"g": lab, "t": nd.published_at}).sort_values("t", kind="stable").drop_duplicates("g", keep="last").index)
KEPT = {k: kept_rows(v) for k, v in LAB.items()}
sc = pd.read_parquet("df_scope.parquet")
assert len(KEPT["A"]) == len(sc)

# ============ A1 ============
hdr("A1. SỐ TIN THEO 3 QUY TẮC; THÊM BAO NHIÊU TIN, ĐƠN VỊ; MẪU 150 TIN")
lab_ids = set(pd.read_csv("data/labels/label_sample.csv").id)
uA = nd.loc[sorted(KEPT["A"]), "unit_cv"]
for k in "ABC":
    K = nd.loc[sorted(KEPT[k])]
    u = K.unit_cv.value_counts()
    sub = KEPT["A"] <= KEPT[k]
    say(f"Quy tắc {k}: còn {len(K):,} tin (thêm {len(K) - len(KEPT['A']):+,} so với A) | đơn vị {u.size:,} (thêm {u.size - uA.nunique():+,}) | "
        f"đơn vị ≥10 tin {int((u >= 10).sum()):,} | mọi tin A còn trong {k}: {sub} | 150 tin mẫu còn trong {k}: {len(lab_ids & set(K.id))}/150 | "
        f"nhà/đất {int((K.property_type_name != 'Đất').sum()):,}/{int((K.property_type_name == 'Đất').sum()):,}")
say("Cách đo: chạy lại dedup_labels (nguyên văn notebook R2) trên df_scope_nodedup; giữ tin mới nhất mỗi nhóm; đơn vị = norm_key(tên đường)|phường như eval_lib.")
say("Mẫu 150 tin: src/w2/step_a_e.py dòng 84–89 giữ nguyên label_sample.csv nếu file đã có, nên chạy lại không đổi mẫu.")

# ============ A2 ============
hdr("A2. GIÁ TRỊ KHÁC NHAU TRONG NHÓM (QUY TẮC A, CỘT GỐC CHƯA LÀM SẠCH, BỎ Ô TRỐNG)")
G = nd.assign(g=lab_A)
G = G[G.groupby("g").g.transform("size") >= 2]
fw = G[G.frontage_width > 0].groupby("g").frontage_width.agg(["min", "max", "nunique"])
fw = fw[fw["nunique"] > 1]; ratio = fw["max"] / fw["min"]
say(f"Mặt tiền: {len(fw):,} nhóm có ≥2 giá trị khác nhau. Tỉ số lớn nhất/nhỏ nhất: phân vị 25/50/75/90/99 = "
    + " / ".join(f"{ratio.quantile(q):.2f}" for q in (.25, .5, .75, .9, .99)) + f"; lớn nhất {ratio.max():.1f}")
say(f"  lệch > 20% (tỉ số > 1,2): {int((ratio > 1.2).sum()):,} nhóm; tỉ số ≥ 9 (nghi lỗi ×10): {int((ratio >= 9).sum()):,} nhóm")
fl = G[G.floor_count > 0].groupby("g").floor_count.agg(["min", "max", "nunique"]); fl = fl[fl["nunique"] > 1]
say(f"Số tầng: {len(fl):,} nhóm có ≥2 giá trị khác; lệch ≥ 2 tầng: {int(((fl['max'] - fl['min']) >= 2).sum()):,} nhóm; phân bố độ lệch: {(fl['max'] - fl['min']).value_counts().sort_index().head(8).to_dict()}")
pa = G.groupby("g").apply(lambda x: x[["price_vnd", "area"]].drop_duplicates().shape[0], include_groups=False)
br = pa[pa > 1].index
pr = G[G.g.isin(br)].groupby("g").price_vnd.agg(["min", "max"]); prr = pr["max"] / pr["min"]
ar = G[G.g.isin(br)].groupby("g").area.agg(["min", "max"]); arr = ar["max"] / ar["min"]
say(f"Giá trong {len(br):,} nhóm bắc cầu: lệch > 10%: {int((prr > 1.1).sum()):,} nhóm; giá giống hệt (chỉ khác diện tích): {int((prr == 1).sum()):,}; "
    f"diện tích lệch > 10%: {int((arr > 1.1).sum()):,}; phân vị 50/90 tỉ số giá {prr.quantile(.5):.3f}/{prr.quantile(.9):.3f}")
say("Cách đo: cột gốc frontage_width/floor_count của df_scope_nodedup, chỉ giá trị > 0; tỉ số trong từng nhóm theo quy tắc A có ≥2 tin.")

# ============ A3: in mẫu ============
hdr("A3. MẪU NHÓM ĐỂ ĐỌC → results/w2/audit/dedup_mau.txt")
S = G.groupby("g").agg(n=("id", "size"), n_loai=("property_type_name", "nunique"))
S["n_pa"] = pa
mixed = S[S.n_loai > 1].index.to_numpy()
pick = np.random.default_rng(SEED).choice(mixed, size=20, replace=False)       # cùng cách chọn với audit_1111.py
bridge = S[S.n_pa > 1].sort_values("n", ascending=False).head(10).index
kA = KEPT["A"]
with open(OUT / "dedup_mau.txt", "w", encoding="utf-8") as fh:
    for tag, gids in [("T", pick), ("B", bridge)]:
        for i, gid in enumerate(gids, 1):
            m = nd[lab_A == gid].sort_values("published_at", kind="stable")
            kept = m.index[-1]
            # chọn tối đa 6 tin: tin giữ + một tin cho mỗi tổ hợp (loại, giá, diện tích, đường) khác nhau
            rep = m.drop_duplicates(["property_type_name", "price_vnd", "area", "street_name"], keep="last").index.tolist()
            show = ([kept] + [x for x in rep if x != kept])[:6]
            nd_desc = pd.Series([k_desc[x] for x in m.index]).nunique()
            print(f"\n[{tag}{i:02d}] {len(m)} tin | loại {m.property_type_name.value_counts().to_dict()} | cặp (giá, diện tích) {S.loc[gid, 'n_pa']} | "
                  f"đường {m.street_name.nunique()} | phường {m.ward_name.nunique()} | mô tả chuẩn hóa khác nhau {nd_desc} | "
                  f"tổ hợp (loại, giá, diện tích, đường): {len(rep)} (in {len(show)})", file=fh)
            for x in show:
                r = nd.loc[x]
                print(f"  {'GIỮ' if x == kept else '   '} {r.id} | {r.property_type_name} | {r.street_name} / {r.ward_name} | {r.price_vnd / 1e9:g} tỷ | {r.area:g} m² | "
                      f"{str(r.published_at)[:10]} | {re.sub(r'\s+', ' ', str(r.description))[:100]}", file=fh)
say("Đã ghi; 20 nhóm trộn loại (T01–T20, seed 42, cùng cách chọn với nhom_tron_loai_20.txt) và 10 nhóm bắc cầu lớn nhất (B01–B10).")

# ============ B. Nhóm fold ============
hdr("B1. NHÓM CHIA FOLD = ĐƠN VỊ + LIÊN KẾT GẦN TRÙNG (i), (iii) + LIÊN KẾT BẮC CẦU BỊ TÁCH THEO QUY TẮC C")
def unit_groups(rows, links):
    """rows: chỉ số dòng nd của tập dữ liệu; links: list mảng nhãn (mỗi nhãn = một nhóm dòng phải chung nhóm fold)."""
    D = nd.loc[rows, ["unit_cv"]].copy()
    units = pd.Index(pd.unique(D.unit_cv)); uid = pd.Series(np.arange(len(units)), index=units)
    parent = np.arange(len(units))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for lab in links:
        for _, us in D.assign(l=lab).groupby("l").unit_cv:
            u = pd.unique(us)
            for x in u[1:]:
                a, b_ = find(uid[u[0]]), find(uid[x])
                if a != b_: parent[b_] = a
    return D.unit_cv.map(pd.Series([find(i) for i in range(len(units))], index=units)).values

def report(name, rows, grp):
    D = nd.loc[rows]
    sz = pd.Series(grp).value_counts()
    folds = np.zeros(len(rows), int)
    for k, (_, te) in enumerate(GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(rows)), groups=grp)):
        folds[te] = k
    fs = np.bincount(folds, minlength=5)
    say(f"{name}: {len(rows):,} tin | {D.unit_cv.nunique():,} đơn vị → {sz.size:,} nhóm | nhóm lớn nhất {int(sz.max()):,} tin | "
        f"nhóm ≥2 đơn vị: {int((pd.Series(D.unit_cv.values).groupby(grp).nunique() > 1).sum()):,} | cỡ 5 fold: {fs.tolist()} (lệch lớn/nhỏ {fs.max() / fs.min():.2f})")
    return grp

def near_labels(rows):
    D = nd.loc[rows]
    k1 = D.groupby(["name_n", "price_vnd", "area", "phuong"]).ngroup().values          # (i) cùng (tiêu đề, giá, diện tích, phường)
    k3 = D.groupby(["name_n", "area", "unit_cv"]).ngroup().values                       # (iii) cùng (tiêu đề, diện tích, đơn vị): không nối thêm đơn vị nào
    return k1, k3

rowsA, rowsC = sorted(KEPT["A"]), sorted(KEPT["C"])
report("A, chỉ đơn vị (hiện tại)", rowsA, nd.loc[rowsA, "unit_cv"].values)
k1, k3 = near_labels(rowsA)
report("A + (i) + (iii)", rowsA, unit_groups(rowsA, [k1, k3]))
report("C, chỉ đơn vị", rowsC, nd.loc[rowsC, "unit_cv"].values)
k1, k3 = near_labels(rowsC)
gC = unit_groups(rowsC, [k1, k3, lab_A[rowsC]])                                         # tin C cùng nhóm A → chung nhóm fold
report("C + (i) + (iii) + bắc cầu của A", rowsC, gC)
say("Ghi chú: (iii) nối các tin cùng đơn vị nên không làm gộp thêm đơn vị nào; vẫn đưa vào cho đúng yêu cầu.")

hdr("B2. PHƯỜNG CHƯA THẤY: TIN TRONG NHÓM GẦN TRÙNG KHÁC PHƯỜNG")
for name, rows in [("A", rowsA), ("C", rowsC)]:
    D = nd.loc[rows]
    g2 = D.groupby(["name_n", "price_vnd", "area"]).phuong.transform("nunique") > 1
    gA = pd.Series(lab_A[rows]); spanA = gA.map(pd.Series(D.phuong.values).groupby(gA.values).nunique()) > 1
    say(f"Tập {name} ({len(rows):,} tin): (ii) cùng (tiêu đề, giá, diện tích) khác phường: {int(g2.sum()):,} tin"
        + (f" | tin C nằm trong nhóm A trải ≥2 phường: {int(spanA.sum()):,}" if name == "C" else ""))
grpC = pd.Series(gC)
span = pd.Series(nd.loc[rowsC, "phuong"].values).groupby(grpC.values).nunique()
say(f"Nhóm fold B1 (C + liên kết) trải ≥2 phường: {int((span > 1).sum()):,} nhóm, {int(grpC.map(span).gt(1).sum()):,} tin")

hdr("B3. ĐỊNH NGHĨA GẦN TRÙNG (ii) VÀ VÌ SAO 34 ≠ 354")
sys_b = __import__("eval_lib")
b = sys_b.load_base()
D = pd.DataFrame({"t": sc["name"].fillna("").map(norm_title).values, "p": sc.price_vnd.values, "a": sc.area.values, "w": b.phuong.values, "u": b.unit_cv.values})
for lab, col in [("khác phường", "w"), ("khác đơn vị (khác đường HOẶC khác phường)", "u")]:
    g = D.groupby(["t", "p", "a"])[col]
    m = (g.transform("size") >= 2) & (g.transform("nunique") > 1)
    say(f"Khóa (tiêu đề chuẩn hóa, giá, diện tích), {lab}: {D[m].groupby(['t', 'p', 'a']).ngroups:,} nhóm / {int(m.sum()):,} tin")
say("Tiêu đề chuẩn hóa = NFC, chữ thường, gộp mọi khoảng trắng thành một, bỏ khoảng trắng đầu/cuối; giá = price_vnd; diện tích = area; phường = ward_name (NFC); đơn vị = unit_cv.")

# ============ C. Regex m2 ============
hdr('C. REGEX "m2": PHÂN LOẠI TOÀN BỘ CA (từ results/w2/audit/m2_tat_ca.csv)')
src = open("src/lib/regex_extract.py", encoding="utf-8").read()
cur = types.ModuleType("rx_cur"); exec(compile(src, "regex_extract_cur", "exec"), cur.__dict__)
R = pd.read_csv(OUT / "m2_tat_ca.csv")
tf = pd.read_parquet("data/interim/tab_features.parquet").sort_values("scope_row").reset_index(drop=True)
def num_before(r):
    t = cur.norm_text(sc["name"][r.scope_row], sc["description"][r.scope_row])
    if r.dac_trung == "mặt tiền":
        for rx_ in (cur._NGANG, cur._FRONT):
            m = rx_.search(t)
            if m and 1 <= cur._to_m(m.group(1), m.group(2)) <= 100: return m.group(1), m.group(2), t[m.end():m.end() + 1]
    else:
        for m in cur._ROAD.finditer(t):
            if cur._ROAD_BAD_GAP.search(m.group(1)) or cur._DIST_BEFORE.search(t[max(0, m.start() - 12):m.start()]): continue
            if 1 <= cur._to_m(m.group(2), m.group(3)) <= 60: return m.group(2), m.group(3), t[m.end():m.end() + 1]
    return None, None, None
nb_ = R.apply(num_before, axis=1, result_type="expand"); R["so"], R["phan_le_doc"], R["ky_tu_sau"] = nb_[0], nb_[1], nb_[2]
x = pd.to_numeric(R.so.astype(str).str.replace(",", "."), errors="coerce")
has_dec = R.so.astype(str).str.contains(r"[.,]")
is_m2 = R.phan_le_doc.astype(str).eq("2")
R["x"] = x
R["loai_m2"] = np.select([is_m2 & (x >= 10), is_m2 & has_dec & (x < 10), is_m2 & ~has_dec & (x < 10)], ["a", "b", "c"], "d")
say(f"Thứ tự xét: (a) số ≥ 10 + 'm2' (kể cả số có phần lẻ); (b) số < 10 có phần lẻ + 'm2'; (c) số nguyên 1 chữ số + 'm2'; (d) còn lại.")
say(f"Trong (a): số có phần lẻ {int((R.loai_m2.eq('a') & has_dec).sum())} ca (ví dụ 13,8m2, 51,6m2).")
tol = lambda u, v: (u - v).abs() <= 0.051
rows = []
for (feat, lo), g in R.groupby(["dac_trung", "loai_m2"]):
    hg = g[g.goc.notna()]
    rows.append(dict(dac_trung=feat, loai=lo, so_ca=len(g), vao_mo_hinh=int(g.vao_mo_hinh.sum()), co_cot_goc=len(hg),
                     goc_khop_x=int(tol(hg.goc, hg.x).sum()), goc_khop_x_cong_0_2=int(tol(hg.goc, hg.hien_tai).sum()),
                     ti_le_khop_x=round(tol(hg.goc, hg.x).mean(), 3) if len(hg) else np.nan,
                     ti_le_khop_x_cong_0_2=round(tol(hg.goc, hg.hien_tai).mean(), 3) if len(hg) else np.nan))
T = pd.DataFrame(rows)
say(T.to_string(index=False))
say("x = số đứng trước 'm2'; x + 0,2 = giá trị regex hiện tại; khớp = lệch ≤ 0,05 m.")
# áp quy tắc đề xuất: (a) bỏ, (b) lấy x, (c) để trống (mô hình vẫn dùng cột gốc nếu có); (d) giữ
R["moi"] = np.select([R.loai_m2.eq("a"), R.loai_m2.eq("b"), R.loai_m2.eq("c")], [np.nan, R.x, np.nan], R.hien_tai)
R["mo_hinh_moi"] = np.where(R.goc.notna(), R.goc, R.moi)
R["mo_hinh_cu"] = R.gia_tri_mo_hinh
chg = ~((R.mo_hinh_moi == R.mo_hinh_cu) | (pd.isna(R.mo_hinh_moi) & pd.isna(R.mo_hinh_cu)))
say("Nếu áp quy tắc (a) bỏ, (b) lấy x, (c) để trống trừ khi có cột gốc, (d) giữ: số giá trị mô hình đổi:")
say(R[chg].groupby(["dac_trung", "loai_m2"]).size().to_string())
say(f"Tổng đổi: {int(chg.sum())} (thành trống: {int((chg & pd.isna(R.mo_hinh_moi)).sum())}; thành x: {int((chg & pd.notna(R.mo_hinh_moi)).sum())})")
R.drop(columns=["moi"]).to_csv(OUT / "m2_phan_loai.csv", index=False, encoding="utf-8-sig")

# ============ D. Tính hợp lý ============
hdr("D. TÍNH HỢP LÝ TRÊN MỌI GIÁ TRỊ HỢP NHẤT (tab_features.parquet; chỉ đếm)")
txt = [cur.norm_text(a, c) for a, c in zip(sc["name"], sc["description"])]
nha = (sc.property_type_name != "Đất").values
kiet = np.array([re.search(r"\b(kiệt|hẻm|ngõ)\b", t) is not None for t in txt])
road, front, area = tf.road_width.values, tf.frontage_width.values, sc.area.values
depth = area / front
CHECKS = {
    "độ rộng đường ≥ 20 m và mô tả có kiệt/hẻm/ngõ": (road >= 20) & kiet,
    "chiều sâu = diện tích/mặt tiền < 3 m": depth < 3,
    "chiều sâu = diện tích/mặt tiền > 60 m": depth > 60,
    "mặt tiền > 30 m ở nhóm nhà (Nhà, Biệt thự/Nhà liền kề, Shophouse)": (front > 30) & nha,
}
m2ids = set(R.scope_row[R.vao_mo_hinh])
with open(OUT / "hop_ly_vi_du.txt", "w", encoding="utf-8") as fh:
    for name, mk in CHECKS.items():
        idx = np.flatnonzero(mk)
        src_col = "road_width_nguon" if "đường" in name else "frontage_width_nguon"
        say(f"{name}: {len(idx):,} tin | nguồn giá trị: {tf.loc[idx, src_col].value_counts().to_dict()} | trong đó thuộc ca 'm2' đã vào mô hình: {len(set(idx) & m2ids)}")
        print(f"\n=== {name}: {len(idx):,} tin; 5 ví dụ ngẫu nhiên (seed {SEED}) ===", file=fh)
        for i in np.random.default_rng(SEED).choice(idx, size=min(5, len(idx)), replace=False):
            kw = "kiệt|hẻm|ngõ|đường" if "đường" in name else "ngang|mặt tiền|mt|x"
            mm = re.search(kw, txt[i]); ctx = txt[i][max(0, mm.start() - 40): mm.start() + 60] if mm else txt[i][:100]
            print(f"  {tf.id[i]} | {sc.property_type_name[i]} | dt {area[i]:g} m² | mặt tiền {front[i]} ({tf.frontage_width_nguon[i]}) | "
                  f"đường {road[i]} ({tf.road_width_nguon[i]}) | sâu {depth[i]:.1f} m\n     …{ctx.replace(chr(10), ' ')}…", file=fh)
say("5 ví dụ mỗi loại: results/w2/audit/hop_ly_vi_du.txt")
LOG.close()

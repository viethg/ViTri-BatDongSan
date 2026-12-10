# Kiểm chứng báo cáo rà soát 11/11/2026, phần 2 (sau khi có file báo cáo): đối chiếu số mục 1, làm mục 2 (gần trùng), 3 (regex "m2"), 6 (tin thuê).
# CHỈ ĐỌC; chỉ ghi vào results/w2/audit/. Không sửa script, không chạy mô hình.
# Chạy từ thư mục dự án: python src/w2/audit/audit_1111_b.py
# Đầu ra: results/w2/audit/log_audit_1111_b.txt, results/w2/audit/m2_20_ca.txt, results/w2/audit/m2_vao_mo_hinh.csv, results/w2/audit/m2_tat_ca.csv
import json, re, sys, unicodedata, types
from pathlib import Path
import numpy as np, pandas as pd

SEED = 42
OUT = Path("results/w2/audit")
LOG = open(OUT / "log_audit_1111_b.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
def hdr(t):
    say("\n" + "=" * 100); say(t); say("=" * 100)

nb = json.load(open("src/w1/R2_phieu_du_lieu.ipynb", encoding="utf-8"))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
DEDUP_SRC = next(c for c in cells if "DEDUP_SRC = r'''" in c).split("DEDUP_SRC = r'''", 1)[1].split("'''", 1)[0]
exec(DEDUP_SRC)
nd = pd.read_parquet("data/processed/df_scope_nodedup.parquet").reset_index(drop=True)
sc = pd.read_parquet("df_scope.parquet")
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()

# ============ 1. Đối chiếu số của báo cáo, mục 1 ============
hdr("1'. ĐỐI CHIẾU SỐ CỦA BÁO CÁO (mục 1)")
lab_A, k_desc, k_attr_A = dedup_labels(nd, True, numeric_guard=True)
lab_0, _, k_attr_0 = dedup_labels(nd, True, numeric_guard=False)
def mixed(lab):
    s = pd.DataFrame({"g": lab, "t": nd.property_type_name}).groupby("g").t.agg(["size", "nunique"])
    return int((s["nunique"] > 1).sum()), int(s["size"][s["nunique"] > 1].sum())
say(f"Báo cáo: 1.298 nhóm trộn loại, 6.418 tin. Đo lại:")
say(f"  quy tắc hiện tại (có điều kiện đường kiểu số): {mixed(lab_A)[0]:,} nhóm, {mixed(lab_A)[1]:,} tin")
say(f"  không có điều kiện đường kiểu số            : {mixed(lab_0)[0]:,} nhóm, {mixed(lab_0)[1]:,} tin")
ka = pd.Series([str(k) for k in k_attr_0])
say(f"  chỉ khóa (đường, phường, giá, diện tích), không union-find: {mixed(pd.factorize(ka)[0])[0]:,} nhóm, {mixed(pd.factorize(ka)[0])[1]:,} tin")
say(f"Bước 6 bỏ {len(nd) - len(sc):,} / {len(nd):,} = {(len(nd) - len(sc)) / len(nd):.2%} (báo cáo: 48.383, 48,91%)")

st = nd.street_name.fillna("").str.strip().str.lower(); wd = nd.ward_name.fillna("").str.strip().str.lower()
for street, ward, price, area in [("nguyễn tất thành", "xuân hà", 15.5e9, 125.0), ("diên hồng", "hòa xuân", 7e9, 100.0)]:
    hit = (st == street) & (wd == ward) & (nd.price_vnd == price) & (nd.area == area)
    gids = pd.unique(lab_A[hit.values])
    say(f"\nVí dụ {street} / {ward}, {price / 1e9:g} tỷ, {area:g} m²: {int(hit.sum())} tin mang đúng khóa, thuộc {len(gids)} nhóm")
    for g in gids:
        mem = nd[lab_A == g]
        kept = mem.sort_values("published_at", kind="stable").iloc[-1]
        kept_has_key = (str(kept.street_name).strip().lower() == street and str(kept.ward_name).strip().lower() == ward
                        and kept.price_vnd == price and kept.area == area)
        say(f"  nhóm cỡ {len(mem)} | loại {mem.property_type_name.value_counts().to_dict()} | số cặp (giá, diện tích) {mem[['price_vnd', 'area']].drop_duplicates().shape[0]} | "
            f"tin giữ: {kept.property_type_name}, {kept.street_name} / {kept.ward_name}, {kept.price_vnd / 1e9:g} tỷ, {kept.area:g} m² | tin giữ mang đúng khóa: {kept_has_key}")
say("Kiểu dữ liệu cột:", nd[["frontage_width", "floor_count", "bedroom_count"]].dtypes.astype(str).to_dict())
G = pd.DataFrame({"g": lab_A}).join(nd[["frontage_width", "floor_count", "bedroom_count"]])
multi = G.groupby("g").g.transform("size") >= 2
for c, rep in [("frontage_width", "5.885"), ("floor_count", "5.720"), ("bedroom_count", "2.965")]:
    nun = G[multi].groupby("g")[c].nunique()
    nun_na = G[multi].groupby("g")[c].nunique(dropna=False)
    say(f"Nhóm ≥2 tin có >1 giá trị {c}: bỏ qua thiếu {int((nun > 1).sum()):,}; tính cả thiếu là một giá trị {int((nun_na > 1).sum()):,} (báo cáo {rep})")
say("Nhắc lại 1a (log_audit_1111.txt): tin giữ là nguyên một dòng; đặc trưng của tin giữ là của chính tin đó, không lấy từ tin khác trong nhóm.")

# ============ 2. Gần trùng ============
hdr("2. GẦN TRÙNG TRÊN df_scope VÀ FOLD")
sys.path.insert(0, "src/lib")
from eval_lib import load_base, load_folds
b = load_base(); f = load_folds()
assert (f.scope_row.values == b.scope_row.values).all() and len(b) == len(sc)
D = pd.DataFrame({"name_raw": sc["name"].fillna("").values, "name_n": sc["name"].fillna("").map(lambda s: re.sub(r"\s+", " ", NFC(s).lower())).values,
                  "price": sc.price_vnd.values, "area": sc.area.values, "ward": b.phuong.values, "street_raw": sc.street_name.values,
                  "street_key": b.street_key.values, "unit": b.unit_cv.values})
D = D.join(f[["fold_random", "fold_unit", "fold_ward", "fold_time"]].reset_index(drop=True))

def near(key, vary, cross, nm):
    g = D.groupby(key)
    nv = g[vary].transform("nunique"); sz = g[vary].transform("size")
    m = (sz >= 2) & (nv > 1)
    gid = g.ngroup()[m]
    out = dict(nhom=int(gid.nunique()), tin=int(m.sum()))
    for c in cross:
        cr = D[m].groupby(gid)[c].nunique() > 1
        out[c] = (int(cr.sum()), int(D[m][gid.map(cr).values].shape[0]))
    say(f"{nm}: {out['nhom']:,} nhóm / {out['tin']:,} tin | " + " | ".join(f"vượt {c}: {v[0]:,} nhóm / {v[1]:,} tin" for c, v in out.items() if c.startswith("fold")))
    return m, gid

for nmcol in ["name_raw", "name_n"]:
    say(f"\n-- tiêu đề = {nmcol} ({'nguyên văn' if nmcol == 'name_raw' else 'NFC, chữ thường, gộp khoảng trắng'})")
    for st_col in ["street_raw", "street_key"]:
        near([nmcol, "price", "area", "ward"], st_col, ["fold_unit"], f"(i) cùng (tiêu đề, giá, diện tích, phường), khác đường [{st_col}]")
    near([nmcol, "price", "area"], "ward", ["fold_ward"], "(ii) cùng (tiêu đề, giá, diện tích), khác phường")
    near([nmcol, "area", "unit"], "price", ["fold_time", "fold_random"], "(iii) cùng (tiêu đề, diện tích, đơn vị), khác giá")
say("Báo cáo: (i) 320 nhóm / 642 tin, 256 nhóm vượt fold_unit; (ii) 354 / 710; (iii) 1.141 / 2.321, 284 nhóm / 593 tin vượt fold_time, 938 nhóm vượt fold_random.")

# Gộp unit_cv bằng liên kết gần trùng (i) + (ii), dùng tiêu đề nguyên văn
say("\n-- Thử gộp unit_cv bằng liên kết gần trùng (i) và (ii) (tiêu đề chuẩn hóa name_n, như định nghĩa khớp số (i) của báo cáo) thành nhóm chia fold")
units = pd.Index(pd.unique(D.unit)); uid = pd.Series(np.arange(len(units)), index=units)
parent = np.arange(len(units))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
nlink = 0
for key in (["name_n", "price", "area", "ward"], ["name_n", "price", "area"]):
    for _, us in D.groupby(key).unit:
        u = pd.unique(us)
        if len(u) > 1 and len(us) >= 2:
            r0 = find(uid[u[0]])
            for x in u[1:]:
                rx_ = find(uid[x])
                if rx_ != r0: parent[rx_] = r0; nlink += 1
comp = pd.Series([find(i) for i in range(len(units))], index=units)
D["comp"] = D.unit.map(comp)
cu = comp.groupby(comp).size()
ct = D.groupby("comp").size()
cw = D.groupby("comp").ward.nunique()
say(f"Đơn vị trước: {len(units):,}; nhóm sau khi gộp: {comp.nunique():,}; số lần nối: {nlink:,}")
say(f"Đơn vị nằm trong nhóm có ≥2 đơn vị: {int(cu[cu >= 2].sum()):,} đơn vị, thuộc {int((cu >= 2).sum()):,} nhóm, chứa {int(ct[cu[cu >= 2].index].sum()):,} tin")
big = ct.idxmax()
say(f"Nhóm lớn nhất: {int(ct.max()):,} tin, {int(cu[big])} đơn vị, {int(cw[big])} phường; đơn vị lớn nhất trước khi gộp: {int(D.groupby('unit').size().max()):,} tin")
say("Top 5 nhóm theo số tin: " + ", ".join(f"{int(ct[c]):,} tin/{int(cu[c])} đv/{int(cw[c])} phường" for c in ct.sort_values(ascending=False).head(5).index))

# ============ 3. Regex "m2" ============
hdr('3. REGEX "m2" (src/lib/regex_extract.py dòng 11)')
src = open("src/lib/regex_extract.py", encoding="utf-8").read()
OLD = r"(?:(\d{{1,2}})(?![\d²m]))?"
assert src.count(OLD) == 1
NEW = r"(?:(?!2(?![\d²m]))(\d{{1,2}})(?![\d²m]))?"      # bản so sánh: không cho chữ số "2" đứng một mình sau "m" làm phần lẻ
say("Dòng 11 hiện tại: " + src.splitlines()[10])
say(f"Bản so sánh (chỉ dùng trong audit, không sửa file): thay {OLD} bằng {NEW}")
cur = types.ModuleType("rx_cur"); exec(compile(src, "regex_extract_cur", "exec"), cur.__dict__)
pat = types.ModuleType("rx_pat"); exec(compile(src.replace(OLD, NEW), "regex_extract_pat", "exec"), pat.__dict__)
say("Kiểm nhanh: 'ngang 5m2' →", cur.frontage("ngang 5m2"), "(hiện tại) /", pat.frontage("ngang 5m2"), "(so sánh); 'ngang 4,5m2' →", cur.frontage("ngang 4,5m2"),
    "/", pat.frontage("ngang 4,5m2"), "; 'ngang 7m5' →", cur.frontage("ngang 7m5"), "/", pat.frontage("ngang 7m5"))

def front_match(mod, t):
    for rx_ in (mod._NGANG, mod._FRONT):
        m = rx_.search(t)
        if m:
            v = mod._to_m(m.group(1), m.group(2))
            if 1 <= v <= 100: return m
    return None
def road_match(mod, t):
    for m in mod._ROAD.finditer(t):
        if mod._ROAD_BAD_GAP.search(m.group(1)) or mod._DIST_BEFORE.search(t[max(0, m.start() - 12):m.start()]): continue
        if 1 <= mod._to_m(m.group(2), m.group(3)) <= 60: return m
    return None

tf = pd.read_parquet("data/interim/tab_features.parquet").sort_values("scope_row").reset_index(drop=True)
T = [cur.norm_text(a, c) for a, c in zip(sc["name"], sc["description"])]
rows = []
for kind, fn, mfn, col, gcol, ncol in [("mặt tiền", "frontage", front_match, "re_frontage", "frontage_width_goc", "frontage_width_nguon"),
                                        ("độ rộng đường", "road_width", road_match, "re_road_width", "road_width_goc", "road_width_nguon")]:
    vc = np.array([getattr(cur, fn)(t) for t in T]); vp = np.array([getattr(pat, fn)(t) for t in T])
    same_tf = np.allclose(vc, tf[col].values, equal_nan=True)
    diff = ~((vc == vp) | (np.isnan(vc) & np.isnan(vp)))
    say(f"\n{kind}: regex hiện tại khớp {col} trong tab_features.parquet: {same_tf} | giá trị khác giữa hai bản: {int(diff.sum())} tin")
    for i in np.flatnonzero(diff):
        m = mfn(cur, T[i])
        ctx = T[i][max(0, m.start() - 30): m.end() + 30].replace("\n", " ") if m else ""
        rows.append(dict(scope_row=i, id=tf.id[i], loai=sc.property_type_name[i], dac_trung=kind, hien_tai=vc[i], ban_so_sanh=vp[i],
                         khop=m.group(0) if m else "", phan_le=(m.group(m.re.groups) if m else ""), ngu_canh=ctx,
                         goc=tf[gcol][i], nguon=tf[ncol][i]))
R = pd.DataFrame(rows)
R["gia_tri_mo_hinh"] = [tf.loc[r.scope_row, "frontage_width" if r.dac_trung == "mặt tiền" else "road_width"] for r in R.itertuples()]
R["vao_mo_hinh"] = R.goc.isna() & np.isclose(R.gia_tri_mo_hinh.astype(float), R.hien_tai.astype(float), equal_nan=False)
say("Giá trị nguồn (cột *_nguon) của các tin khác:", R.groupby(["dac_trung", "nguon"]).size().to_dict())
say(f"Báo cáo: 188 mặt tiền + 22 độ rộng đường sai; 49 vào mô hình. Đo lại: {int((R.dac_trung == 'mặt tiền').sum())} + {int((R.dac_trung == 'độ rộng đường').sum())}; "
    f"vào mô hình (cột gốc trống, giá trị mô hình = regex hiện tại): mặt tiền {int(R.vao_mo_hinh[R.dac_trung == 'mặt tiền'].sum())}, "
    f"độ rộng đường {int(R.vao_mo_hinh[R.dac_trung == 'độ rộng đường'].sum())}")
say("Phần lẻ đọc được sau 'm' ở các tin khác:", R.phan_le.value_counts().to_dict())
R.to_csv(OUT / "m2_tat_ca.csv", index=False, encoding="utf-8-sig")
R[R.vao_mo_hinh].to_csv(OUT / "m2_vao_mo_hinh.csv", index=False, encoding="utf-8-sig")

# quy tắc x10 có đụng các tin này không
d0 = pd.to_numeric(sc.frontage_width, errors="coerce"); r0 = pd.to_numeric(sc.road_width, errors="coerce")
x10f = d0.between(1, 100) & tf.frontage_width_goc.isna(); x10r = r0.between(1, 60) & tf.road_width_goc.isna()
say(f"Quy tắc x10 đã dùng regex thay cột gốc: mặt tiền {int(x10f.sum())} tin, độ rộng đường {int(x10r.sum())} tin; "
    f"trong đó thuộc nhóm 'm2': {int(R.scope_row.isin(np.flatnonzero(x10f)).sum() + R.scope_row.isin(np.flatnonzero(x10r)).sum())}")

pick = R[R.dac_trung == "mặt tiền"].sample(min(20, int((R.dac_trung == "mặt tiền").sum())), random_state=SEED)
with open(OUT / "m2_20_ca.txt", "w", encoding="utf-8") as fh:
    print(f"20 ca mặt tiền ngẫu nhiên (seed {SEED}) trong {int((R.dac_trung == 'mặt tiền').sum())} ca; ngữ cảnh = 30 ký tự trước và sau đoạn khớp.\n", file=fh)
    for k, r in enumerate(pick.itertuples(), 1):
        print(f"{k:2d}. {r.id} | {r.loai} | hiện tại {r.hien_tai} → so sánh {r.ban_so_sanh} | gốc {r.goc} | vào mô hình {r.vao_mo_hinh}\n    khớp: «{r.khop}»\n    …{r.ngu_canh}…\n", file=fh)
say("Đã in 20 ca: results/w2/audit/m2_20_ca.txt; toàn bộ: results/w2/audit/m2_tat_ca.csv; ca vào mô hình: results/w2/audit/m2_vao_mo_hinh.csv")

# ============ 6. Tin thuê ============
hdr("6'. TIN THUÊ: DỰNG LẠI BƯỚC 1–5 TỪ danang_raw")
raw = pd.read_parquet("data/raw/danang_raw.parquet")
raw["price_vnd"] = pd.to_numeric(raw["price"], errors="coerce")
rx = lambda s, p: s.fillna("").astype(object).map(lambda t: re.search(p, t) is not None)
n = raw.name.fillna("")
has_rent = rx(n, r"(?i)\b(?:cho\s*thuê|cần\s*thuê|thuê)\b"); has_sale = rx(n, r"(?i)\b(?:bán|sang\s*nhượng|chuyển\s*nhượng)\b")
is_rent = rx(n, r"(?i)^[\W_]*(?:cần\s+|nhận\s+)?(?:cho\s*thuê|thuê)\b") & ~has_sale
v1 = has_rent & ~has_sale
KEEP = ["Đất", "Nhà", "Biệt thự/Nhà liền kề", "Shophouse"]
blank = lambda s: s.isna() | (s.fillna("").str.strip() == "")
s1 = ~is_rent; s2 = s1 & raw.property_type_name.isin(KEEP); s3 = s2 & (raw.price_vnd > 0) & (raw.area > 0); s4 = s3 & ~(blank(raw.street_name) | blank(raw.ward_name))
ppm = raw.price_vnd / raw.area / 1e6
q = raw[s4].assign(ppm=ppm[s4]).groupby("property_type_name").ppm.quantile([0.01, 0.99]).unstack()
lo = raw.property_type_name.map(q[0.01]); hi = raw.property_type_name.map(q[0.99])
low, high = s4 & (ppm < lo), s4 & (ppm > hi); s5 = s4 & ~low & ~high
say(f"Dựng lại: bước 1 loại {int(is_rent.sum())}; còn sau bước 4: {int(s4.sum()):,}; sau bước 5: {int(s5.sum()):,} (results/w1/funnel.csv: 100.934 và 98.920)")
say(f"Tên có chữ thuê, không có chữ bán (quy tắc v1 của notebook): toàn bộ {int(v1.sum()):,} (báo cáo 1.072) | bị bước 1 loại {int((v1 & is_rent).sum())} | "
    f"còn sau bước 4: {int((v1 & s4).sum())} | bước 5 loại vì < p1: {int((v1 & low).sum())}, > p99: {int((v1 & high).sum())} | còn sau bước 5: {int((v1 & s5).sum())}")
for lab, mk in [("bị loại vì < p1", v1 & low), ("còn sau bước 5", v1 & s5)]:
    x = raw[mk]
    if len(x):
        say(f"  {lab}: giá (tỷ) trung vị {x.price_vnd.median() / 1e9:.3f}, nhỏ nhất {x.price_vnd.min() / 1e9:.3f}; giá < 1 tỷ: {int((x.price_vnd < 1e9).sum())}; giá ≤ 100 triệu: {int((x.price_vnd <= 1e8).sum())}")
in_scope = pd.Series(raw.index.isin(pd.read_csv("data/interim/scope_ids.csv").raw_row), index=raw.index)
say(f"Tin v1 có trong df_scope (nối qua data/interim/scope_ids.csv): {int((v1 & in_scope).sum())} (báo cáo nêu 377 tin 'thuê không bán', không rõ trên tập nào)")
say(f"Giá nhỏ nhất của tin v1 trong df_scope: {raw[v1 & in_scope].price_vnd.min() / 1e9:.3f} tỷ")
LOG.close()

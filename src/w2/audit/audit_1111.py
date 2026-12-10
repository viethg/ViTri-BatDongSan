# Kiểm chứng báo cáo rà soát 11/11/2026: mục 1 (khử trùng lặp), 4 (record), 5 (cụm bootstrap), 6 (tin thuê).
# CHỈ ĐỌC dữ liệu và script; chỉ ghi vào results/w2/audit/. Không chạy mô hình.
# Chạy từ thư mục dự án: python src/w2/audit/audit_1111.py
# Đầu ra: results/w2/audit/log_audit_1111.txt (tóm tắt), results/w2/audit/nhom_tron_loai_20.txt, results/w2/audit/nhom_bac_cau_10.txt, results/w2/audit/dedup_rules.csv
import json, re, unicodedata, inspect, sys
from pathlib import Path
import numpy as np, pandas as pd

SEED = 42
OUT = Path("results/w2/audit"); OUT.mkdir(exist_ok=True)
LOG = open(OUT / "log_audit_1111.txt", "w", encoding="utf-8")
def say(*a, f=LOG):
    s = " ".join(str(x) for x in a); print(s, file=f, flush=True)
    if f is LOG: print(s, flush=True)

# ============ 1. Khử trùng lặp ============
# Lấy NGUYÊN VĂN code đã chạy từ notebook R2 (ô chứa DEDUP_SRC), không chép tay.
nb = json.load(open("src/w1/R2_phieu_du_lieu.ipynb", encoding="utf-8"))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
src_cell = next(c for c in cells if "DEDUP_SRC = r'''" in c)
DEDUP_SRC = src_cell.split("DEDUP_SRC = r'''", 1)[1].split("'''", 1)[0]
exec(DEDUP_SRC)                                            # định nghĩa norm_text, components, RE_NUM_STREET, dedup_labels, dedup
save_cell = next(c for c in cells if "strict2 = dedup(" in c)
say("=" * 100); say("1a. CODE CHỌN TIN GIỮ LẠI (nguyên văn từ src/w1/R2_phieu_du_lieu.ipynb)"); say("=" * 100)
say(inspect.cleandoc("""
    -- hàm dedup (trong DEDUP_SRC):""")); say(DEDUP_SRC.split("def dedup(d", 1)[1].join(["def dedup(d", ""]).rstrip())
say("-- ô gọi (bản dùng cho df_scope):"); say("\n".join(l for l in save_cell.splitlines() if "strict2 = dedup(" in l))
say("-- ô lưu:"); say("\n".join(l for l in next(c for c in cells if "df_scope.to_parquet" in c).splitlines() if "df_scope =" in l or "to_parquet" in l))

nd = pd.read_parquet("data/processed/df_scope_nodedup.parquet")
sc = pd.read_parquet("df_scope.parquet")
df_in = nd.reset_index(drop=True)

# (A) tái tạo bản hiện tại và đối chiếu từng ô với df_scope.parquet
lab_A, k_desc, k_attr_A = dedup_labels(df_in, True, numeric_guard=True)
kept = dedup(df_in, strict=True, numeric_guard=True).sort_index()
same = kept.reset_index(drop=True).equals(sc.reset_index(drop=True))
say(f"\nTái tạo quy tắc hiện tại trên df_scope_nodedup ({len(df_in):,} tin): còn {len(kept):,}; df_scope.parquet có {len(sc):,} tin; "
    f"trùng khớp TỪNG Ô (DataFrame.equals): {same}")
say("→ Tin giữ lại là NGUYÊN MỘT DÒNG của df_scope_nodedup (drop_duplicates giữ dòng cuối sau khi sắp theo published_at); "
    "không có bước ghép cột từ nhiều dòng." if same else "→ KHÔNG khớp từng ô, cần xem lại.")
# kiểm thêm: mỗi dòng df_scope có ít nhất 1 dòng giống hệt trong nodedup
key = lambda d: pd.util.hash_pandas_object(d.reset_index(drop=True).astype(str), index=False)
say(f"Số dòng df_scope có dòng giống hệt (mọi cột) trong nodedup: {int(key(sc).isin(set(key(nd))).sum()):,}/{len(sc):,}")
# nhóm có ngày đăng trùng nhau ở tin mới nhất → thứ tự 'stable' quyết định tin giữ
g = pd.DataFrame({"g": lab_A, "t": df_in.published_at})
mx = g.groupby("g").t.transform("max")
tie = g[g.t == mx].groupby("g").size()
say(f"Nhóm có ≥2 tin cùng published_at lớn nhất (tin giữ do thứ tự dòng quyết định): {int((tie >= 2).sum()):,}; "
    f"tin published_at thiếu: {int(df_in.published_at.isna().sum())}")

# id = 'r' + dòng trong danang_raw (cùng cách nối với src/w2/step_a_e.py: khóa 7 cột, lấy dòng gốc nhỏ nhất)
cols7 = ["name", "description", "price", "area", "published_at", "street_name", "ward_name"]
raw = pd.read_parquet("data/raw/danang_raw.parquet", columns=cols7).reset_index(names="raw_row")
raw["published_at"] = pd.to_datetime(raw.published_at, format="ISO8601", errors="coerce")
m = df_in[cols7].reset_index(names="row").merge(raw, on=cols7, how="left")
rid = m.groupby("row").raw_row.min()
df_in["id"] = ("r" + rid.reindex(df_in.index).astype("Int64").astype(str)).where(rid.reindex(df_in.index).notna(), "?")
say(f"Nối nodedup → danang_raw: {int(rid.notna().sum()):,}/{len(df_in):,} tin có id")

# ---- 1b. Phân bố cỡ nhóm, nhóm trộn loại, nhóm bắc cầu (quy tắc A) ----
def group_stats(lab, d):
    G = pd.DataFrame({"g": lab, "loai": d.property_type_name.values, "pa": list(zip(d.price_vnd, d.area))})
    s = G.groupby("g").agg(n=("loai", "size"), n_loai=("loai", "nunique"), n_pa=("pa", "nunique"))
    return s
S = group_stats(lab_A, df_in)
multi = S[S.n >= 2]
say("\n" + "=" * 100); say("1b. QUY TẮC HIỆN TẠI (A): phân bố cỡ nhóm"); say("=" * 100)
bins = pd.cut(S.n, [0, 1, 2, 3, 5, 10, 20, 50, 100, 10**6], labels=["1", "2", "3", "4–5", "6–10", "11–20", "21–50", "51–100", ">100"])
tb = pd.DataFrame({"số nhóm": bins.value_counts(sort=False), "số tin": S.n.groupby(bins, observed=False).sum()})
say(tb.to_string())
say(f"Tổng: {len(S):,} nhóm (= số tin còn lại), {len(multi):,} nhóm có ≥2 tin chứa {int(multi.n.sum()):,} tin; nhóm lớn nhất {int(S.n.max()):,} tin")
say(f"Nhóm có >1 loại hình: {int((S.n_loai > 1).sum()):,} nhóm, {int(S.n[S.n_loai > 1].sum()):,} tin")
say(f"Nhóm bắc cầu (≥2 cặp (giá, diện tích) khác nhau): {int((S.n_pa > 1).sum()):,} nhóm, {int(S.n[S.n_pa > 1].sum()):,} tin")
say(f"  trong đó vừa bắc cầu vừa trộn loại: {int(((S.n_pa > 1) & (S.n_loai > 1)).sum()):,} nhóm")
say("Cỡ 10 nhóm bắc cầu lớn nhất: " + ", ".join(f"{int(n)} tin/{int(p)} cặp" for n, p in S[S.n_pa > 1].sort_values("n", ascending=False).head(10)[["n", "n_pa"]].values))

# ---- 1c. In nhóm cho người dùng đọc (không kết luận) ----
ds = pd.Series(k_desc); as_ = pd.Series(k_attr_A)
keep_idx = set(kept.index)
def dump(gids, title, fh):
    say(title, f=fh)
    for i, gid in enumerate(gids):
        mm = df_in[lab_A == gid].sort_values("published_at", kind="stable")
        idx = mm.index
        same_d = ds.loc[idx].notna().all() and ds.loc[idx].nunique() == 1
        same_a = as_.loc[idx].notna().all() and as_.loc[idx].astype(str).nunique() == 1
        say("=" * 120, f=fh)
        say(f"NHÓM {i + 1} | {len(idx)} tin | loại: {mm.property_type_name.value_counts().to_dict()} | số cặp (giá, diện tích): "
            f"{S.loc[gid, 'n_pa']} | cùng mô tả chuẩn hóa: {same_d} | cùng (đường, phường, giá, diện tích): {same_a}", f=fh)
        for ix, r in mm.iterrows():
            mark = "GIỮ" if ix in keep_idx else "bỏ "
            desc = re.sub(r"\s+", " ", str(r.description))[:150]
            say(f"  [{mark}] {r.id} | {r.property_type_name} | {r.street_name} / {r.ward_name} | {r.price_vnd / 1e9:.3f} tỷ | {r.area} m² | "
                f"{str(r.published_at)[:10]}\n         {desc}", f=fh)
rng = np.random.default_rng(SEED)
mixed = S[S.n_loai > 1].index.to_numpy()
pick = rng.choice(mixed, size=min(20, len(mixed)), replace=False)
bridge = S[S.n_pa > 1].sort_values("n", ascending=False).head(10).index
with open(OUT / "nhom_tron_loai_20.txt", "w", encoding="utf-8") as fh:
    dump(pick, f"20 nhóm có >1 loại hình, chọn ngẫu nhiên (seed {SEED}) trong {len(mixed):,} nhóm. [GIỮ] = tin còn trong df_scope.", fh)
with open(OUT / "nhom_bac_cau_10.txt", "w", encoding="utf-8") as fh:
    dump(bridge, "10 nhóm bắc cầu lớn nhất (≥2 cặp (giá, diện tích) khác nhau). [GIỮ] = tin còn trong df_scope.", fh)
say("\n1c. Đã in: results/w2/audit/nhom_tron_loai_20.txt, results/w2/audit/nhom_bac_cau_10.txt (mọi tin của mỗi nhóm)")

# ---- 1d. Ba quy tắc ----
street = df_in.street_name.fillna("").str.strip().str.lower()
ward = df_in.ward_name.fillna("").str.strip().str.lower()
isnum = street.map(lambda s: RE_NUM_STREET.match(s) is not None).values
guard = lambda keys: [None if g else k for g, k in zip(isnum, keys)]
k_attr_B = guard([(a, b, t, p, ar) for a, b, t, p, ar in zip(street, ward, df_in.property_type_name, df_in.price_vnd, df_in.area)])
k_desc_C = [None if dk is None else (dk, p, ar) for dk, p, ar in zip(k_desc, df_in.price_vnd, df_in.area)]
RULES = {
    "A hiện tại: mô tả chuẩn hóa ≥50 ký tự HOẶC (đường, phường, giá, diện tích); đường kiểu số chỉ gộp theo mô tả": [k_desc, k_attr_A],
    "B như A, khóa thuộc tính thêm loại hình": [k_desc, k_attr_B],
    "C không bắc cầu: (mô tả chuẩn hóa VÀ giá, diện tích) HOẶC (đường, phường, giá, diện tích); đường kiểu số như A": [k_desc_C, k_attr_A],
}
say("\n" + "=" * 100); say("1d. SỐ TIN CÒN LẠI THEO 3 QUY TẮC (trên df_scope_nodedup, " + f"{len(df_in):,} tin)"); say("=" * 100)
rows = []
for name, keys in RULES.items():
    lab = components(len(df_in), keys)
    s = group_stats(lab, df_in)
    rows.append(dict(quy_tac=name, con_lai=len(s), bi_bo=len(df_in) - len(s), nhom_ge2=int((s.n >= 2).sum()), nhom_lon_nhat=int(s.n.max()),
                     nhom_tron_loai=int((s.n_loai > 1).sum()), nhom_bac_cau=int((s.n_pa > 1).sum())))
    say(f"{name}\n   còn {len(s):,} | bỏ {len(df_in) - len(s):,} | nhóm ≥2 tin {rows[-1]['nhom_ge2']:,} | lớn nhất {rows[-1]['nhom_lon_nhat']:,} | "
        f"trộn loại {rows[-1]['nhom_tron_loai']:,} | bắc cầu {rows[-1]['nhom_bac_cau']:,}")
pd.DataFrame(rows).to_csv(OUT / "dedup_rules.csv", index=False, encoding="utf-8-sig")
say("Lưu ý: cả 3 quy tắc dùng cùng điều kiện đường kiểu số như A để so được với nhau.")

# ============ 4. record() và results.csv ============
say("\n" + "=" * 100); say("4. eval_lib.record() và results/w2/results.csv"); say("=" * 100)
src = open("src/lib/eval_lib.py", encoding="utf-8").read()
say(src[src.index("def record("):].rstrip())
r = pd.read_csv("results/w2/results.csv")
dup = r.duplicated(["mô_hình", "kịch_bản"], keep=False)
say(f"\nresults.csv: {len(r)} dòng, {r[['mô_hình', 'kịch_bản']].drop_duplicates().shape[0]} cặp (mô_hình, kịch_bản) khác nhau, "
    f"dòng thuộc cặp trùng: {int(dup.sum())}; có cột thời_điểm_chạy: {'thời_điểm_chạy' in r.columns}")
say(f"mtime results.csv: {pd.Timestamp(Path('results/w2/results.csv').stat().st_mtime, unit='s', tz='UTC').tz_convert('Asia/Ho_Chi_Minh'):%Y-%m-%d %H:%M}")

# ============ 5. Cụm bootstrap ============
say("\n" + "=" * 100); say("5. DÒNG CHỌN CỤM BOOTSTRAP Ở TỪNG SCRIPT (nguyên văn, kèm số dòng)"); say("=" * 100)
for f in ["step_baseline.py", "step_osm_eval.py", "step_sat_eval.py", "step_summary.py", "step_osm_robust.py", "step_floorarea_sensitivity.py"]:
    L = open(f"archive/w2_archive/{f}", encoding="utf-8").read().splitlines()
    say(f"-- archive/w2_archive/{f}")
    for i, l in enumerate(L, 1):
        if re.search(r"^\s*cl = |bootstrap_r2\(|^for s in |^    for s in |^S = |for s in \[|SCHEMES", l):
            say(f"   {i:4d}: {l.strip()}")

# ============ 6. Tin thuê ============
say("\n" + "=" * 100); say("6. TIN THUÊ"); say("=" * 100)
ppm = sc.price_vnd / sc.area / 1e6
say(f"df_scope: giá nhỏ nhất {sc.price_vnd.min() / 1e9:.3f} tỷ ({int((sc.price_vnd == sc.price_vnd.min()).sum())} tin); "
    f"giá < 1 tỷ: {int((sc.price_vnd < 1e9).sum())} tin; giá/m² nhỏ nhất {ppm.min():.2f} triệu/m²")
say("Theo loại hình, giá nhỏ nhất (tỷ) và giá/m² nhỏ nhất (triệu/m²):")
say(sc.assign(ty=sc.price_vnd / 1e9, ppm=ppm).groupby("property_type_name").agg(gia_min_ty=("ty", "min"), ppm_min=("ppm", "min"), n=("ty", "size")).round(3).to_string())
txt = [unicodedata.normalize("NFC", f"{a} . {b}").lower() for a, b in zip(sc["name"].fillna(""), sc["description"].fillna(""))]
month = np.array([("/tháng" in t or "/th" in t or "tr/tháng" in t) for t in txt])
say(f"Điều kiện 'giá theo tháng' của step_data_checks.py (chuỗi '/tháng', '/th', 'tr/tháng' trong tiêu đề + mô tả): {int(month.sum()):,} tin; "
    f"trong đó giá < 1 tỷ: {int((month & (sc.price_vnd < 1e9).values).sum())}")
say("Dòng code tương ứng (src/w2/step_data_checks.py):")
for i, l in enumerate(open("src/w2/step_data_checks.py", encoding="utf-8").read().splitlines(), 1):
    if "RENT_T =" in l or "SALE =" in l or "thue_" in l:
        say(f"   {i:4d}: {l.strip()}")
LOG.close()

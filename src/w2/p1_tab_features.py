# Giai đoạn 2 (PROTOCOL 3.1–3.3, mục B2–B3): đặc trưng dạng bảng cho df_scope_p1 → data/interim/tab_features_p1.parquet.
# Hợp nhất "nguồn đầu tiên qua kiểm tra hợp lệ": cột gốc (đã làm sạch khoảng hợp lệ và quy tắc ×10) → regex → trống.
#   Mặt tiền hợp lệ khi trong [1; 100] m VÀ chiều sâu = diện tích / mặt tiền ≥ 3 m. Các đặc trưng khác: khoảng hợp lệ như step_tab_features.py.
# Cờ chất lượng (KHÔNG là đầu vào mô hình): nghi_duong_rong (độ rộng đường hợp nhất ≥ 20 m và mô tả có kiệt/hẻm/ngõ),
#   nghi_can_ho (tiêu đề có "chung cư"), mat_tien_goc_sau_lt3 (cột gốc mặt tiền bị loại vì chiều sâu < 3 m).
# Quy lý do thay đổi so với data/interim/tab_features.parquet cũ: bật lần lượt quy tắc m2 → khoảng cách → chiều sâu < 3 m (regex_extract có công tắc).
# Chạy: python src/w2/p1_tab_features.py → data/interim/tab_features_p1.parquet, results/w2/p1_fillrate.csv, results/w2/p1_tab_doi.csv,
#        results/w2/log_p1_tab_features.txt, results/w2/audit/p1_nghi_can_ho_doc.txt (10 tin phần CV)
import re, sys, unicodedata
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import regex_extract as rex

SEED = 42
LOG = open("results/w2/log_p1_tab_features.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

d = pd.read_parquet("data/processed/df_scope_p1.parquet")
lock = set(pd.read_csv("W2/eval/lockbox_ids.csv").id)
nha = (d.property_type_name != "Đất").values
T = [rex.norm_text(a, b) for a, b in zip(d["name"], d["description"])]
say(f"df_scope_p1: {len(d):,} tin")

def front_road(m2, dist):
    rex.RULE_M2, rex.RULE_DIST = m2, dist
    return np.array([rex.frontage(t) for t in T]), np.array([rex.road_width(t) for t in T])
f0, r0 = front_road(False, False)          # regex bản trước (cả hai công tắc tắt)
f1, r1 = front_road(True, False)           # + quy tắc m2
rex.RULE_M2, rex.RULE_DIST = True, True
ex = pd.DataFrame([rex.extract(a, b) for a, b in zip(d["name"], d["description"])])   # bản mới đầy đủ
f2, r2 = ex.re_frontage.values, ex.re_road_width.values

# ---------- cột gốc: khoảng hợp lệ (như step_tab_features.py) ----------
RANGE = {"frontage_width": (1, 100), "road_width": (1, 60), "floor_count": (1, 15), "bedroom_count": (1, 30), "bathroom_count": (1, 30)}
raw = pd.DataFrame(index=d.index)
for c, (lo, hi) in RANGE.items():
    v = pd.to_numeric(d[c], errors="coerce")
    raw[c] = v.where(v.between(lo, hi))
area = d.area.values

def x10(raw_c, re_v, is_front):
    """Quy tắc mất dấu phẩy (step_tab_features.py dòng 29–35): gốc ≈ 10 × regex (±2%) VÀ có bằng chứng → bỏ gốc."""
    re_s = pd.Series(re_v, index=raw_c.index)
    le = (re_s % 1).abs() > 1e-9
    if is_front:
        le = le | (d.area / raw_c < 6)
    hit = raw_c.notna() & re_s.notna() & ((raw_c - 10 * re_s).abs() <= 0.02 * raw_c) & le
    return raw_c.where(~hit), hit

def merge(g, r, depth_rule):
    """Nguồn đầu tiên hợp lệ. depth_rule: mặt tiền phải cho chiều sâu ≥ 3 m."""
    g, r = np.asarray(g, float), np.asarray(r, float)
    ok_g, ok_r = ~np.isnan(g), ~np.isnan(r)
    if depth_rule:
        with np.errstate(divide="ignore", invalid="ignore"):
            ok_g &= (area / g) >= 3; ok_r &= (area / r) >= 3
    val = np.where(ok_g, g, np.where(ok_r, r, np.nan))
    src = np.select([ok_g, ok_r], ["goc", "regex"], "thieu")
    return val, src, (~np.isnan(g)) & ~ok_g

# chuỗi cấu hình để quy lý do (mặt tiền, độ rộng đường)
V = {}
for name, fr, rd, dep in [("v0", f0, r0, False), ("v1", f1, r1, False), ("v2", f2, r2, False), ("v3", f2, r2, True)]:
    gf, _ = x10(raw.frontage_width, fr, True); gr, _ = x10(raw.road_width, rd, False)
    V[name] = (merge(gf, fr, dep), merge(gr, rd, False))
gf, hit_f = x10(raw.frontage_width, f2, True); gr, hit_r = x10(raw.road_width, r2, False)
say(f"Quy tắc ×10 (regex mới): mặt tiền {int(hit_f.sum())} tin, độ rộng đường {int(hit_r.sum())} tin")
(fv, fs, f_bad), (rv, rs, _) = V["v3"]
say(f"Mặt tiền: cột gốc bị loại vì chiều sâu < 3 m: {int(f_bad.sum())} tin; trong đó chuyển sang regex hợp lệ: {int((f_bad & (fs == 'regex')).sum())}, thành trống: {int((f_bad & (fs == 'thieu')).sum())}")
_, _, re_bad = merge(np.full(len(d), np.nan), f2, True)
say(f"Mặt tiền: giá trị regex bị loại vì chiều sâu < 3 m: {int(re_bad.sum())} tin")

out = pd.DataFrame({"scope_row": d.index, "id": d.id.values})
MERGED = {"frontage_width": (gf, f2, fv, fs), "road_width": (gr, r2, rv, rs)}
for c, rc in [("floor_count", "re_floors"), ("bedroom_count", "re_bedrooms"), ("bathroom_count", "re_bathrooms")]:
    v, s, _ = merge(raw[c], ex[rc], False)
    MERGED[c] = (raw[c], ex[rc].values, v, s)
RE = {"frontage_width": "re_frontage", "road_width": "re_road_width", "floor_count": "re_floors", "bedroom_count": "re_bedrooms", "bathroom_count": "re_bathrooms"}
for c, (g, r, v, s) in MERGED.items():
    out[f"{c}_goc"] = np.asarray(g, float); out[RE[c]] = np.asarray(r, float); out[c] = v
    out[f"{c}_thieu"] = np.isnan(v).astype(int); out[f"{c}_nguon"] = s
out["mat_tien_goc_sau_lt3"] = f_bad.astype(int)
for k in rex.FLAGS:
    out[k] = ex[k].values
out["co_toa_can_ho"] = (np.array([rex.toa_can_ho(n) for n in d["name"]]) * nha).astype(int)   # chỉ tiêu đề, chỉ nhóm nhà
kiet =np.array([re.search(r"\b(kiệt|hẻm|ngõ)\b", t) is not None for t in T])
out["nghi_duong_rong"] = ((rv >= 20) & kiet).astype(int)
ttl = d["name"].fillna("").map(lambda s: unicodedata.normalize("NFC", s).lower())
out["nghi_can_ho"] = ttl.str.contains("chung cư", regex=False).astype(int).values
out.to_parquet("data/interim/tab_features_p1.parquet")
say(f"Đã lưu data/interim/tab_features_p1.parquet: {out.shape}")
say(f"co_toa_can_ho: nhà {out.co_toa_can_ho[nha].sum():,}/{nha.sum():,} ({out.co_toa_can_ho[nha].mean():.2%}); đất {out.co_toa_can_ho[~nha].sum():,}")
say(f"nghi_duong_rong: {int(out.nghi_duong_rong.sum())} tin; theo nguồn độ rộng đường: {pd.Series(rs[out.nghi_duong_rong == 1]).value_counts().to_dict()}")
say(f"nghi_can_ho: {int(out.nghi_can_ho.sum())} tin; theo loại hình: {d.property_type_name[out.nghi_can_ho == 1].value_counts().to_dict()}")

# ---------- tỉ lệ có giá trị ----------
rows = []
for c, (g, r, v, s) in MERGED.items():
    for nm, m in [("Nhà", nha), ("Đất", ~nha)]:
        rows.append(dict(dac_trung=c, nhom=nm, n=int(m.sum()), goc=round(np.mean(~np.isnan(np.asarray(g, float)[m])) * 100, 1),
                         regex=round(np.mean(~np.isnan(np.asarray(r, float)[m])) * 100, 1), hop_nhat=round(np.mean(~np.isnan(v[m])) * 100, 1),
                         nguon_goc=round(np.mean(s[m] == "goc") * 100, 1), nguon_regex=round(np.mean(s[m] == "regex") * 100, 1)))
FR = pd.DataFrame(rows); FR.to_csv("results/w2/p1_fillrate.csv", index=False, encoding="utf-8-sig")
say("\nTỉ lệ có giá trị (%):"); say(FR.to_string(index=False))

# ---------- thay đổi so với tab_features cũ trên tin chung ----------
old = pd.read_parquet("data/interim/tab_features.parquet").set_index("id")
com = d.id.isin(old.index).values
O = old.reindex(d.id[com])
say(f"\nTin chung với data/interim/tab_features.parquet: {int(com.sum()):,}")
neq = lambda a, b: ~((a == b) | (np.isnan(a) & np.isnan(b)))
rows, ex_rows = [], []
for k, c in [(0, "frontage_width"), (1, "road_width")]:
    old_v = O[c].values.astype(float)
    v0, v1, v2, v3 = (V[n][k][0][com] for n in ("v0", "v1", "v2", "v3"))
    ch = neq(old_v, v3)
    reason = np.select([neq(old_v, v0), neq(v0, v1), neq(v1, v2), neq(v2, v3)], ["khác", "m2", "khoảng cách", "chiều sâu < 3 m"], "?")
    cnt = pd.Series(reason[ch]).value_counts()
    rows.append(dict(dac_trung=c, tin_chung=int(com.sum()), doi=int(ch.sum()), **{f"ly_do_{x}": int(cnt.get(x, 0)) for x in ["m2", "khoảng cách", "chiều sâu < 3 m", "khác"]},
                     thanh_trong=int((ch & np.isnan(v3)).sum()), tu_trong=int((ch & np.isnan(old_v)).sum())))
    ids_c = d.id.values[com]
    for i in np.flatnonzero(ch):
        ex_rows.append(dict(id=ids_c[i], dac_trung=c, cu=old_v[i], moi=v3[i], ly_do=reason[i]))
for c in ["floor_count", "bedroom_count", "bathroom_count"]:
    ch = neq(O[c].values.astype(float), MERGED[c][2][com])
    rows.append(dict(dac_trung=c, tin_chung=int(com.sum()), doi=int(ch.sum())))
CH = pd.DataFrame(rows).fillna(0); CH.to_csv("results/w2/p1_tab_doi.csv", index=False, encoding="utf-8-sig")
say(CH.to_string(index=False))
DX = pd.DataFrame(ex_rows); DX.to_csv("results/w2/p1_tab_doi_tung_tin.csv", index=False, encoding="utf-8-sig")
say(f"Danh sách từng giá trị đổi: results/w2/p1_tab_doi_tung_tin.csv ({len(DX)} dòng)")

# ---------- 10 tin nghi_can_ho để đọc (chỉ phần CV) ----------
pool = np.flatnonzero((out.nghi_can_ho == 1).values & ~d.id.isin(lock).values)
with open("results/w2/audit/p1_nghi_can_ho_doc.txt", "w", encoding="utf-8") as fh:
    print(f"10 tin có cờ nghi_can_ho (tiêu đề có 'chung cư'), ngẫu nhiên seed {SEED} trong {len(pool)} tin của PHẦN CV (không lấy tập kiểm tra cuối).", file=fh)
    for k, i in enumerate(np.random.default_rng(SEED).choice(pool, size=min(10, len(pool)), replace=False), 1):
        r = d.loc[i]
        print(f"{k:2d}. {r.id} | {r.property_type_name} | {r.street_name} / {r.ward_name} | {r.price_vnd / 1e9:g} tỷ | {r.area:g} m²\n"
              f"    tiêu đề: {' '.join(str(r['name']).split())[:150]}\n    mô tả  : {' '.join(str(r.description).split())[:200]}", file=fh)
say(f"10 tin nghi_can_ho để đọc: results/w2/audit/p1_nghi_can_ho_doc.txt (trong {len(pool)} tin phần CV)")
LOG.close()

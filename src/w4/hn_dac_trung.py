# Hà Nội nhà đất: đặc trưng dạng bảng (docs/w4/SPEC_HA_NOI.md mục 4.2, bản 2 S4 (R-a): chép nguyên src/w4/hcm_dac_trung.py, chỉ đổi đường dẫn). Chép quy tắc bản cuối của src/w2/p1_tab_features.py
# (regex_extract với RULE_M2 = RULE_DIST = True; khoảng hợp lệ; quy tắc ×10; mặt tiền cần chiều sâu ≥ 3 m; cờ FLAGS, co_toa_can_ho).
# Không dùng y. Giới hạn: độ chính xác regex chưa đo trên Hà Nội. Chạy: python src/w4/hn_dac_trung.py → data/interim/hn_tab_features.parquet, results/w4/hn/log_hn_dac_trung.txt
import sys, unicodedata
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import regex_extract as rex

LOG = open("results/w4/hn/log_hn_dac_trung.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()

d = pd.read_parquet("data/processed/df_scope_hn.parquet")
F = pd.read_parquet("results/w4/hn/hn_folds.parquet"); assert (F.id.values == d.id.values).all()
cv = (F.tap == "cv").values
nha = (d.property_type_name != "Đất").values
rex.RULE_M2, rex.RULE_DIST = True, True
ex = pd.DataFrame([rex.extract(a, b) for a, b in zip(d["name"], d["description"])])
RANGE = {"frontage_width": (1, 100), "road_width": (1, 60), "floor_count": (1, 15), "bedroom_count": (1, 30), "bathroom_count": (1, 30)}
raw = pd.DataFrame(index=d.index)
for c, (lo, hi) in RANGE.items():
    v = pd.to_numeric(d[c], errors="coerce"); raw[c] = v.where(v.between(lo, hi))
area = d.area.values
def x10(raw_c, re_v, is_front):
    re_s = pd.Series(re_v, index=raw_c.index); le = (re_s % 1).abs() > 1e-9
    if is_front: le = le | (d.area / raw_c < 6)
    hit = raw_c.notna() & re_s.notna() & ((raw_c - 10 * re_s).abs() <= 0.02 * raw_c) & le
    return raw_c.where(~hit), hit
def merge(g, r, depth_rule):
    g, r = np.asarray(g, float), np.asarray(r, float); ok_g, ok_r = ~np.isnan(g), ~np.isnan(r)
    if depth_rule:
        with np.errstate(divide="ignore", invalid="ignore"):
            ok_g &= (area / g) >= 3; ok_r &= (area / r) >= 3
    return np.where(ok_g, g, np.where(ok_r, r, np.nan)), np.select([ok_g, ok_r], ["goc", "regex"], "thieu"), (~np.isnan(g)) & ~ok_g
gf, hit_f = x10(raw.frontage_width, ex.re_frontage.values, True); gr, hit_r = x10(raw.road_width, ex.re_road_width.values, False)
fv, fs, f_bad = merge(gf, ex.re_frontage.values, True); rv, rs, _ = merge(gr, ex.re_road_width.values, False)
out = pd.DataFrame({"id": d.id.values})
MERGED = {"frontage_width": (gf, ex.re_frontage.values, fv, fs), "road_width": (gr, ex.re_road_width.values, rv, rs)}
for c, rc in [("floor_count", "re_floors"), ("bedroom_count", "re_bedrooms"), ("bathroom_count", "re_bathrooms")]:
    v, s, _ = merge(raw[c], ex[rc], False); MERGED[c] = (raw[c], ex[rc].values, v, s)
RE = {"frontage_width": "re_frontage", "road_width": "re_road_width", "floor_count": "re_floors", "bedroom_count": "re_bedrooms", "bathroom_count": "re_bathrooms"}
for c, (g, r, v, s) in MERGED.items():
    out[f"{c}_goc"] = np.asarray(g, float); out[RE[c]] = np.asarray(r, float); out[c] = v; out[f"{c}_nguon"] = s
out["mat_tien_goc_sau_lt3"] = f_bad.astype(int)
for k in rex.FLAGS: out[k] = ex[k].values
out["co_toa_can_ho"] = (np.array([rex.toa_can_ho(n) for n in d["name"]]) * nha).astype(int)
out.to_parquet("data/interim/hn_tab_features.parquet")
say(f"df_scope_hn {len(d):,} tin (phần CV {int(cv.sum()):,}); quy tắc ×10: mặt tiền {int(hit_f.sum())}, độ rộng đường {int(hit_r.sum())}")
say("\nTỉ lệ có giá trị, phần CV (gốc / regex / hợp nhất), nhà | đất:")
for c, (g, r, v, s) in MERGED.items():
    g, r = np.asarray(g, float), np.asarray(r, float)
    say(f"  {c:15s} nhà {np.mean(~np.isnan(g[cv & nha])):.1%} / {np.mean(~np.isnan(r[cv & nha])):.1%} / {np.mean(~np.isnan(v[cv & nha])):.1%} | "
        f"đất {np.mean(~np.isnan(g[cv & ~nha])):.1%} / {np.mean(~np.isnan(r[cv & ~nha])):.1%} / {np.mean(~np.isnan(v[cv & ~nha])):.1%}")
say("\nĐộ phủ cờ, phần CV (nhà | đất):")
for k in list(rex.FLAGS) + ["co_toa_can_ho"]:
    say(f"  {k:15s} {out[k].values[cv & nha].mean():.1%} | {out[k].values[cv & ~nha].mean():.1%}")
LOG.close()

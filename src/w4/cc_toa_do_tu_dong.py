# W4 chung cư: tọa độ dự án TỰ ĐỘNG (decision_log điểm 265–271). Không học mô hình, không đọc giá hay sai số.
#   python src/w4/cc_toa_do_tu_dong.py ung_vien → results/w4/cc_bac1_ung_vien.csv (các cặp bậc 1 để LLM kiểm, điểm 268)
#   python src/w4/cc_toa_do_tu_dong.py tinh     → đọc data/labels/w4/cc_kiem_bac1.csv; data/interim/cc_toa_do.parquet (mỗi tin: tọa độ (a), (b), bậc),
#                                                 results/w4/cc_toa_do_du_an.csv, log_cc_toa_do.txt
import sys, re, json, glob, difflib, unicodedata
from collections import Counter
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
from pyproj import Transformer
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
from street_norm import norm_key
import cc_moc_tin as MT

CHE_DO = sys.argv[1]
NFC = MT.NFC; bo_dau = MT.bo_dau; norm_proj = MT.norm_proj
km = lambda a, b: float(np.hypot((a[0] - b[0]) * 111.0, (a[1] - b[1]) * 107.0))
UTM = Transformer.from_crs(4326, 32649, always_xy=True)

S = pd.read_parquet("data/processed/df_scope_cc.parquet")
W = gpd.read_file("data/interim/wards_danang_47.gpkg").to_crs(4326)
tam_phuong = {NFC(r.ten_moi_2025): (r.geometry.centroid.y, r.geometry.centroid.x) for r in W.itertuples()}
U = gpd.read_file("data/interim/units_geom_p1.gpkg").to_crs(4326); U["k"] = U["key"].astype(str) + "|" + U.ward.map(NFC); U = U.set_index("k")

# ---------- tâm gợi ý và biến thể tên của từng dự án ----------
DA = []
for da, g in S[S.du_an != ""].groupby("du_an"):
    ph = Counter(g.phuong).most_common(1)[0][0]
    duong = Counter([x for x in g.street_name.dropna().map(NFC) if x]).most_common(1)
    sk = (norm_key(duong[0][0]) + "|" + ph) if duong else ""
    if sk in U.index: c = U.loc[sk].geometry.centroid; tam = (c.y, c.x)
    else: tam = tam_phuong.get(ph, (16.054, 108.202))
    bien = {norm_proj(x) for x in g.project_name.dropna().map(NFC) if x and x != "nan"} | {da}
    DA.append(dict(ten=da, tam=[round(tam[0], 6), round(tam[1], 6)], con=True, bien=bien, n=len(g), phuong=ph))
print(f"Dự án có tên trong df_scope_cc: {len(DA)}")

# ---------- bậc 1: ứng viên OSM (luật của công cụ định vị, commit ade297a) ----------
CHUNG = {"tower", "towers", "residence", "residences", "plaza", "building", "complex", "city", "apartment", "apartments", "hotel", "center", "central", "garden",
         "home", "house", "park", "view", "river", "ocean", "sun", "golden", "star", "royal", "grand", "luxury", "suites", "landmark"}
def diem(a, b):
    ngan = a if len(a) <= len(b) else b
    if len(ngan) >= 7 and not set(ngan.split()) <= CHUNG and (a in b or b in a): return 1.0
    if set(a.split()) <= CHUNG or set(b.split()) <= CHUNG: return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()
osm = []
for f in glob.glob("data/external/osm/features/*.json"):
    lop = Path(f).stem
    for e in json.load(open(f, encoding="utf-8"))["elements"]:
        t = e.get("tags", {}); ten = t.get("name") or t.get("name:vi") or t.get("name:en")
        if not ten: continue
        if "lat" in e: la, lo = e["lat"], e["lon"]
        elif "bounds" in e: b = e["bounds"]; la, lo = (b["minlat"] + b["maxlat"]) / 2, (b["minlon"] + b["maxlon"]) / 2
        else: continue
        khoa = {norm_proj(t[k]) for k in ("name", "name:vi", "name:en", "alt_name", "old_name") if t.get(k)}
        loai = t.get("building") or t.get("landuse") or t.get("amenity") or t.get("tourism") or t.get("shop") or t.get("office") or lop
        osm.append(dict(ten=ten, khoa=[k for k in khoa if len(k) >= 3], la=la, lo=lo, loai=f"{lop}: {loai}"))
rows = []
for d in DA:
    bien = sorted(b for b in d["bien"] if len(b) >= 3 and diem(b, d["ten"]) >= 0.75)
    for o in osm:
        s = max((diem(b, k) for b in bien for k in o["khoa"]), default=0)
        kc = km((o["la"], o["lo"]), d["tam"])
        if s == 1.0 and kc <= 6.0:
            rows.append(dict(du_an=d["ten"], n_tin=d["n"], ten_osm=o["ten"], loai=o["loai"], la=round(o["la"], 6), lo=round(o["lo"], 6), km_tam=round(kc, 2)))
UV = pd.DataFrame(rows)
if CHE_DO == "ung_vien":
    UV.sort_values(["n_tin", "du_an", "km_tam"], ascending=[False, True, True]).to_csv("results/w4/cc_bac1_ung_vien.csv", index=False, encoding="utf-8-sig")
    print(f"{UV.du_an.nunique()} dự án có ứng viên bậc 1; {len(UV)} cặp → results/w4/cc_bac1_ung_vien.csv")
    print(UV.sort_values(["n_tin", "du_an", "km_tam"], ascending=[False, True, True]).to_string())
    sys.exit(0)

# ---------- tính ----------
assert CHE_DO == "tinh"
LOG = open("results/w4/log_cc_toa_do.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
KB = pd.read_csv("data/labels/w4/cc_kiem_bac1.csv", encoding="utf-8-sig")       # du_an, ten_osm, la, lo, giu (1/0), ly_do
KB = KB[KB.giu == 1]
bac1 = {}
for da, g in KB.groupby("du_an"):
    pts = g[["la", "lo"]].values; tam = next(d["tam"] for d in DA if d["ten"] == da)
    xa = max(km(p, q) for p in pts for q in pts) if len(pts) > 1 else 0.0
    p = pts.mean(0) if xa <= 1.0 else pts[np.argmin([km(q, tam) for q in pts])]
    bac1[da] = dict(la=float(p[0]), lo=float(p[1]), chi_tiet="OSM: " + "; ".join(g.ten_osm.astype(str)))
# bậc 2: giao lộ nhắc trong tin (mọi tin của dự án, kể cả tập khóa; điểm 266)
VB = MT.van_ban_tat_ca({d["ten"] for d in DA})
MOC = MT.moc_cho_du_an(DA, list(W.ten_moi_2025) + list(W.quan.unique()), VB=VB)
bac2, mo_ho = {}, []
for d in DA:
    if d["ten"] in bac1: continue
    gl = sorted([m for m in MOC[d["ten"]]["moc"] if m["loai"] == "giao lộ" and m["n"] >= 3], key=lambda m: (-m["n"], km((m["la"], m["lo"]), d["tam"])))
    if not gl: continue
    if len(gl) > 1 and gl[1]["n"] >= 0.5 * gl[0]["n"] and km((gl[0]["la"], gl[0]["lo"]), (gl[1]["la"], gl[1]["lo"])) > 1.0:
        mo_ho.append(d["ten"]); continue
    bac2[d["ten"]] = dict(la=gl[0]["la"], lo=gl[0]["lo"], chi_tiet=f"giao lộ {gl[0]['ten']} ({gl[0]['n']} tin)")

# ---------- nguồn (a) cho từng tin (như src/w2/p1_unit_xy.py) ----------
pts = gpd.read_file("data/interim/unit_points_p1.gpkg").to_crs(32649)
uxy = pd.DataFrame({"unit_id": pts.unit_id, "x": pts.geometry.x, "y": pts.geometry.y}).groupby("unit_id").mean()
meta = gpd.read_file("data/interim/units_geom_p1.gpkg").set_index("unit_id")[["ward", "n_tin"]]
t = uxy.join(meta); t["ward"] = t.ward.map(NFC)
wm = t.groupby("ward").apply(lambda g: pd.Series({"x": np.average(g.x, weights=g.n_tin), "y": np.average(g.y, weights=g.n_tin)}), include_groups=False)
uid = S.street_key.fillna("") + "|" + S.phuong
co_u = uid.isin(uxy.index) & (S.street_key.fillna("") != "")
xa = np.where(co_u, uxy.x.reindex(uid).values, wm.x.reindex(S.phuong).values)
ya = np.where(co_u, uxy.y.reindex(uid).values, wm.y.reindex(S.phuong).values)
assert np.isfinite(xa).all() and np.isfinite(ya).all(), "có tin không có tọa độ (a)"
# ---------- nguồn (b) ----------
bac = np.full(len(S), 3); xb, yb = xa.copy(), ya.copy(); ct = [""] * len(S)
for b_, D in [(1, bac1), (2, bac2)]:
    for da, v in D.items():
        m = (S.du_an == da).values; x, y = UTM.transform(v["lo"], v["la"])
        bac[m] = b_; xb[m] = x; yb[m] = y
        for i in np.flatnonzero(m): ct[i] = v["chi_tiet"]
T = pd.DataFrame({"id": S.id, "du_an": S.du_an, "tap": S.tap, "xa": xa, "ya": ya, "xb": xb, "yb": yb, "bac": bac, "xy_muc_phuong_a": (~co_u).astype(int).values})
T.to_parquet("data/interim/cc_toa_do.parquet")
P = pd.DataFrame([dict(du_an=d["ten"], n_tin=d["n"], bac=1 if d["ten"] in bac1 else 2 if d["ten"] in bac2 else 3,
                       la=(bac1.get(d["ten"]) or bac2.get(d["ten"]) or {}).get("la"), lo=(bac1.get(d["ten"]) or bac2.get(d["ten"]) or {}).get("lo"),
                       chi_tiet=(bac1.get(d["ten"]) or bac2.get(d["ten"]) or {}).get("chi_tiet", "mơ hồ: nhiều giao lộ xa nhau" if d["ten"] in mo_ho else ""))
                  for d in DA]).sort_values(["bac", "n_tin"], ascending=[True, False])
P.to_csv("results/w4/cc_toa_do_du_an.csv", index=False, encoding="utf-8-sig")
# ---------- báo (điểm 271) ----------
say(f"Tọa độ tự động (điểm 265–271). df_scope_cc {len(S):,} tin; {len(DA)} dự án có tên; tin không có dự án: {int((S.du_an == '').sum())}")
say(f"Nguồn (a): tin có đơn vị đường × phường {int(co_u.sum()):,}, mức phường {int((~co_u).sum()):,}")
for b_ in [1, 2, 3]:
    m = bac == b_; mcv = m & (S.tap == "cv").values
    say(f"  Bậc {b_}: {int((P.bac == b_).sum())} dự án | {int(m.sum()):,} tin ({m.mean():.1%}); phần CV {int(mcv.sum()):,} tin")
say(f"  Bậc 2 bị loại vì mơ hồ (xuống bậc 3): {len(mo_ho)} dự án: {', '.join(mo_ho) or 'không có'}")
for b_ in [1, 2]:
    m = bac == b_
    dist = np.hypot(xb[m] - xa[m], yb[m] - ya[m])
    say(f"  Khoảng cách (b) − (a), bậc {b_}: trung vị {np.median(dist):.0f} m, p90 {np.percentile(dist, 90):.0f} m, lớn nhất {dist.max():.0f} m "
        f"(tin mà (a) chỉ ở mức phường: {int((m & ~co_u.values).sum()):,})")
m = bac <= 2; dist = np.hypot(xb[m] - xa[m], yb[m] - ya[m])
say(f"  Khoảng cách (b) − (a), bậc 1 + 2: trung vị {np.median(dist):.0f} m, p90 {np.percentile(dist, 90):.0f} m")
say("\nDự án bậc 1 và 2 (lớn nhất trước):\n" + P[P.bac <= 2].head(40).to_string(index=False))
LOG.close()

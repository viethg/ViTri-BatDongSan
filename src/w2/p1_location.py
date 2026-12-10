# BẢN _p1 (12/11/2026, PROTOCOL giai đoạn 2, mục C1): sinh từ src/w2/step_location.py bằng thay chuỗi có kiểm tra; CHỈ đổi đầu vào/đầu ra,
# không đổi tham số hay quy tắc. Đầu vào data/processed/df_scope_p1.parquet (cột id). Đầu ra hậu tố _p1: data/interim/listing_location_p1.parquet,
# data/interim/units_match_p1.csv, data/interim/units_geom_p1.gpkg, data/interim/unit_points_p1.gpkg, data/interim/ward_mismatch_p1.csv, figures/fig_p1_anhai_check.png
# Tuần 2: gắn vị trí cho từng tin theo các quyết định trong decision_log.md (08/11/2026).
# Chạy từ thư mục dự án: python src/w2/step_location.py
# Đầu vào : data/processed/df_scope_p1.parquet, data/interim/wards_danang_47.gpkg, data/interim/wards_danang_56_old.gpkg,
#           data/external/osm/osm_named_highways_danang.json, data/external/osm/osm_ref_only_highways_danang.json
# Đầu ra  : data/interim/units_match.csv, data/interim/units_geom.gpkg (ghi đè bản của step_c_d.py), data/interim/unit_points.gpkg,
#           data/interim/ward_mismatch.csv, data/interim/listing_location.parquet, figures/fig_anhai_check.png
import sys, re, json, math, unicodedata
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.geometry import LineString, MultiLineString, Point
from shapely.ops import linemerge
sys.path.insert(0, "src/lib")
from street_norm import norm_key, match_names, strip_accents

UTM = 32649
BUF_IN, MIN_LEN = 30, 30       # "cắt phường": nằm trong phường nới 30 m, dài ≥ 30 m (như bước C)
GIAP = 300                     # quyết định 2: đường cách phường < 300 m -> giáp ranh, hình học trong phường nới 300 m
FAR = 1000                     # quyết định 3: > 1 km -> bảng chẩn đoán
STEP, MAXPT = 250, 20          # quyết định 6: điểm cách nhau 250 m, tối đa 20 điểm
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()

# ---------------- Đường OSM (có tên + chỉ có ref) ----------------
def load(path):
    js = json.load(open(path, encoding="utf-8"))
    assert js.get("remark") is None, js.get("remark")
    return [{"osm_id": e["id"], "name": NFC(e["tags"]["name"]) if "name" in e["tags"] else None,
             "ref": e["tags"].get("ref"), "highway": e["tags"].get("highway"), "oneway": e["tags"].get("oneway"),
             "geometry": LineString([(p["lon"], p["lat"]) for p in e["geometry"]])}
            for e in js["elements"] if e["type"] == "way" and len(e.get("geometry", [])) >= 2]
osm = gpd.GeoDataFrame(load("data/external/osm/osm_named_highways_danang.json") +
                       load("data/external/osm/osm_ref_only_highways_danang.json"), crs=4326).to_crs(UTM)
wards = gpd.read_file("data/interim/wards_danang_47.gpkg").to_crs(UTM)
old = gpd.read_file("data/interim/wards_danang_56_old.gpkg").to_crs(UTM)
osm = osm[osm.intersects(wards.union_all())].copy()
osm["key"] = osm.name.map(lambda x: norm_key(x) if isinstance(x, str) else None)

def ref_norm(r):
    s = strip_accents(str(r)).upper()
    s = re.sub(r"[\s.\-]", "", s)
    s = s.replace("QUOCLO", "QL").replace("TINHLO", "DT").replace("DUONGTINH", "DT")
    return {"QL1A": "QL1"}.get(s, s)       # Quốc lộ 1A = tên cũ/đầy đủ của QL.1 trong OSM
rows = []
for _, r in osm[osm.ref.notna()].iterrows():
    for part in str(r.ref).split(";"):
        rows.append({"refk": ref_norm(part), "oneway": r.oneway, "geometry": r.geometry})
osm_ref = gpd.GeoDataFrame(rows, crs=UTM)
by_key = osm[osm.key.notna()].dissolve(by="key").geometry
by_ref = osm_ref.dissolve(by="refk").geometry
print(f"OSM trong 47 phường: {len(osm):,} way; {len(by_key):,} khóa tên; mã ref: {sorted(by_ref.index)}")

RE_REF = re.compile(r"(quốc lộ|ql|đt|dt|tỉnh lộ|tl|đường tỉnh)?\s*\.?\s*(\d+[a-z]?)")
def data_ref(name):
    """Tên trong tin -> mã ref ('QL1', 'DT602') hoặc None. Số trần 3 chữ số chỉ nhận nếu OSM có ĐT cùng số."""
    m = RE_REF.fullmatch(NFC(name).lower())
    if not m: return None
    pre, num = m.group(1), m.group(2).upper()
    if pre in ("quốc lộ", "ql"): k = ref_norm("QL" + num)
    elif pre: k = "DT" + num
    elif len(num) == 3 and ("DT" + num) in by_ref.index: k = "DT" + num
    else: return None
    return k if k in by_ref.index else None

# ---------------- Đơn vị ----------------
d = pd.read_parquet("data/processed/df_scope_p1.parquet", columns=["street_name", "ward_name", "district_name", "property_type_name", "id"])
d["street_name"] = d.street_name.map(NFC); d["ward"] = d.ward_name.map(NFC)
d["key"] = d.street_name.map(norm_key)
units = (d.groupby(["key", "ward"])
           .agg(n_tin=("street_name", "size"), street_name=("street_name", lambda s: s.value_counts().index[0]))
           .reset_index())
units["unit_id"] = units.key + "|" + units.ward
m = match_names(sorted(units.street_name.unique()), sorted(osm.name.dropna().unique()))   # chỉ exact
units["osm_name"] = units.street_name.map(lambda q: m[q][0])
units["match"] = units.street_name.map(lambda q: m[q][1])
units["refk"] = np.where(units.match == "none", units.street_name.map(data_ref), None)
print(f"Đơn vị: {len(units):,} | exact {int((units.match=='exact').sum()):,} | không khớp tên {int((units.match=='none').sum()):,}"
      f" | trong đó khớp được ref {int(units.refk.notna().sum())}")

wb = wards.set_index("ten_moi_2025").geometry
def lines_only(g):
    if g is None or g.is_empty: return None
    if g.geom_type in ("LineString", "MultiLineString"): return g
    parts = [p for p in getattr(g, "geoms", []) if p.geom_type in ("LineString", "MultiLineString")]
    flat = []
    for p in parts: flat += list(getattr(p, "geoms", [p]))
    return MultiLineString(flat) if flat else None

def locate(r):
    if r.match == "exact": g, src = by_key[norm_key(r.osm_name)], "exact"
    elif isinstance(r.refk, str): g, src = by_ref[r.refk], "ref"
    else: return pd.Series({"ly_do": "khong_khop", "co_giap_ranh": 0, "dist_m": np.nan, "geom": None, "nguon": None})
    w = wb[r.ward]
    dist = g.distance(w)
    g30 = lines_only(g.intersection(w.buffer(BUF_IN)))
    if g30 is not None and g30.length >= MIN_LEN:
        return pd.Series({"ly_do": src, "co_giap_ranh": 0, "dist_m": dist, "geom": g30, "nguon": src})
    if dist < GIAP:
        g300 = lines_only(g.intersection(w.buffer(GIAP)))
        return pd.Series({"ly_do": "giap_ranh" if src == "exact" else "ref", "co_giap_ranh": 1,
                          "dist_m": dist, "geom": g300, "nguon": src})
    return pd.Series({"ly_do": "lech_xa", "co_giap_ranh": 0, "dist_m": dist, "geom": None, "nguon": src})
units = pd.concat([units, units.apply(locate, axis=1)], axis=1)
units["muc_vi_tri"] = np.where(units.ly_do.isin(["exact", "giap_ranh", "ref"]), "duong_phuong", "phuong")
units["chieu_dai_m"] = units.geom.map(lambda g: g.length if g is not None else 0.0)
print("Đơn vị giáp ranh có hình học rỗng:", int(((units.co_giap_ranh == 1) & (units.chieu_dai_m == 0)).sum()))

# ---- Quyết định 08/11/2026 (lần 2): gộp đường hai chiều; đường tên dạng số trùng nhiều nơi trong phường ----
from shapely.ops import unary_union
from street_norm import is_numeric_name
DUAL, DUAL_SHARE = 40, 0.8      # bỏ way một chiều nếu ≥ 80% chiều dài nằm trong 40 m quanh các way đã giữ
NUM_GAP = 500                   # đường tên dạng số: các cụm đoạn OSM trong phường cách nhau > 500 m -> mức phường
ONEWAY = {"yes", "1", "true", "-1"}
ways_by_key = {k: g for k, g in osm[osm.key.notna()].groupby("key")}
ways_by_ref = {k: g for k, g in osm_ref.groupby("refk")}
def rebuild(r):
    if r.muc_vi_tri != "duong_phuong":
        return pd.Series({"geom2": None, "n_way": 0, "n_way_bo": 0})
    W = ways_by_key[norm_key(r.osm_name)] if r.nguon == "exact" else ways_by_ref[r.refk]
    area = wb[r.ward].buffer(GIAP if r.co_giap_ranh else BUF_IN)
    segs = []
    for _, w in W.iterrows():
        g = lines_only(w.geometry.intersection(area))
        if g is not None and g.length > 0:
            segs.append((g, str(w.oneway).lower() in ONEWAY))
    segs.sort(key=lambda t: -t[0].length)
    kept, bo = [], 0
    for g, ow in segs:
        if ow and kept:
            near = unary_union([k for k in kept]).buffer(DUAL)
            if g.intersection(near).length >= DUAL_SHARE * g.length:
                bo += 1; continue
        kept.append(g)
    return pd.Series({"geom2": lines_only(unary_union(kept)), "n_way": len(segs), "n_way_bo": bo})
units = pd.concat([units, units.apply(rebuild, axis=1)], axis=1)
units["chieu_dai_tho_m"] = units.chieu_dai_m
units["chieu_dai_m"] = units.geom2.map(lambda g: g.length if hasattr(g, "length") else 0.0)
dp = units.muc_vi_tri == "duong_phuong"
print(f"Gộp hai chiều: bỏ {int(units.n_way_bo.sum()):,}/{int(units.n_way.sum()):,} đoạn way ở "
      f"{int((units.n_way_bo > 0).sum())} đơn vị; tổng chiều dài {units[dp].chieu_dai_tho_m.sum()/1e3:,.0f} km → "
      f"{units[dp].chieu_dai_m.sum()/1e3:,.0f} km")

def far_clusters(g):
    cl = unary_union(g.buffer(15)); polys = list(getattr(cl, "geoms", [cl]))
    if len(polys) < 2: return False, len(polys)
    return max(polys[i].distance(polys[j]) for i in range(len(polys)) for j in range(i + 1, len(polys))) > NUM_GAP, len(polys)
units["so_cum"] = 0
cand = dp & (units.nguon == "exact") & units.street_name.map(is_numeric_name)
res = units[cand].geom2.map(far_clusters)
units.loc[cand, "so_cum"] = res.map(lambda t: t[1])
move = res[res.map(lambda t: t[0])].index
print(f"Đường tên dạng số ở mức đường × phường: {int(cand.sum())} đơn vị/{int(units[cand].n_tin.sum())} tin; "
      f"chuyển về mức phường (cụm cách > {NUM_GAP} m): {len(move)} đơn vị/{int(units.loc[move].n_tin.sum())} tin")
print("  ví dụ:", units.loc[move].nlargest(8, "n_tin")[["street_name", "ward", "n_tin", "so_cum"]].values.tolist())
units.loc[move, ["ly_do", "muc_vi_tri", "co_giap_ranh"]] = ["so_trung_ten", "phuong", 0]
units.loc[move, "geom2"] = None
units["geom"] = units.geom2

print("\nTheo lý do (đơn vị / tin):")
for k, g in units.groupby("ly_do"):
    print(f"  {k:10s}: {len(g):5,} đơn vị | {g.n_tin.sum():6,} tin ({g.n_tin.sum()/len(d):.1%})")
lx = units[units.ly_do == "lech_xa"]
print(f"  lech_xa chia theo khoảng cách: 300 m–1 km {int((lx.dist_m <= FAR).sum())} đơn vị/{int(lx[lx.dist_m <= FAR].n_tin.sum())} tin; "
      f"> 1 km {int((lx.dist_m > FAR).sum())} đơn vị/{int(lx[lx.dist_m > FAR].n_tin.sum())} tin")
rf = units[units.refk.notna()]
print("Khớp theo ref:", rf[["street_name", "ward", "refk", "ly_do", "co_giap_ranh", "n_tin"]].values.tolist())

# ---------------- Bảng chẩn đoán phường lệch (quyết định 3) ----------------
def osm_wards(r):
    g = by_key[norm_key(r.osm_name)] if r.nguon == "exact" else by_ref[r.refk]
    hit = {w: g.intersection(geom).length for w, geom in wb.items() if g.intersects(geom)}
    hit = {w: L for w, L in hit.items() if L >= MIN_LEN}
    return pd.Series({"phuong_osm_chinh": max(hit, key=hit.get) if hit else None,
                      "phuong_osm_tat_ca": "; ".join(f"{w} ({L:.0f} m)" for w, L in sorted(hit.items(), key=lambda x: -x[1]))})
lx = lx.join(lx.apply(osm_wards, axis=1))
lx["nhom_kc"] = np.where(lx.dist_m > FAR, ">1 km", "300 m–1 km")
lx["phuong_osm_chinh"] = lx.phuong_osm_chinh.where(lx.phuong_osm_chinh.map(lambda x: isinstance(x, str)), "(không phường nào)")
touch = lambda a, b: (b in wb.index and wb[a].distance(wb[b]) < 1)
lx["giap_nhau"] = [touch(a, b) for a, b in zip(lx.ward, lx.phuong_osm_chinh)]
lx[["unit_id", "street_name", "ward", "osm_name", "refk", "n_tin", "dist_m", "nhom_kc", "phuong_osm_chinh",
    "giap_nhau", "phuong_osm_tat_ca"]].rename(columns={"ward": "phuong_trong_tin"}) \
  .sort_values("n_tin", ascending=False).to_csv("data/interim/ward_mismatch_p1.csv", index=False, encoding="utf-8-sig")

far = lx[lx.nhom_kc == ">1 km"]
pairs = (far.groupby(["ward", "phuong_osm_chinh"]).agg(don_vi=("n_tin", "size"), tin=("n_tin", "sum"),
                                                     giap_nhau=("giap_nhau", "first"))
            .sort_values("tin", ascending=False).reset_index())
print(f"\nĐơn vị lệch > 1 km: {len(far)} đơn vị, {far.n_tin.sum()} tin, {len(pairs)} cặp (phường trong tin → phường OSM chính)")
print("15 cặp nhiều tin nhất:")
print(pairs.head(15).rename(columns={"ward": "phường trong tin", "phuong_osm_chinh": "phường OSM chính"}).to_string(index=False))
tot = far.n_tin.sum()
print(f"Mức tập trung: 5 cặp đầu chiếm {pairs.tin.head(5).sum()/tot:.1%} số tin; 15 cặp đầu {pairs.tin.head(15).sum()/tot:.1%}; "
      f"cặp phường giáp nhau chiếm {far[far.giap_nhau].n_tin.sum()/tot:.1%} số tin")
rate = (far.groupby("ward").n_tin.sum() / d.groupby("ward").size()).dropna().sort_values(ascending=False)
print("Tỉ lệ tin lệch > 1 km trên tổng tin của phường (top 8):", {k: f"{v:.1%}" for k, v in rate.head(8).items()})
print("Đơn vị lệch > 1 km là đường tên dạng số:", int(far.street_name.str.fullmatch(r"(Số )?\d+[A-Za-z]?").sum()),
      "đơn vị /", int(far[far.street_name.str.fullmatch(r"(Số )?\d+[A-Za-z]?")].n_tin.sum()), "tin")

# ---------------- Kiểm tra riêng An Hải Bắc / An Hải Nam ----------------
oldw = old.set_index("ten_cu").geometry
print("\nCụm An Hải: đường OSM của các đơn vị nằm ở phường cũ nào (chiều dài trong phường cũ, tính theo tin)")
for wname in ["An Hải Bắc", "An Hải Nam"]:
    uu = units[(units.ward == wname) & units.match.eq("exact")]
    acc = {}
    for _, r in uu.iterrows():
        g = by_key[norm_key(r.osm_name)]
        Ls = {o: g.intersection(oldw[o]).length for o in ["An Hải Bắc", "An Hải Tây", "An Hải Đông"]}
        tot_L = sum(Ls.values())
        if tot_L < MIN_LEN: acc["ngoài 3 phường cũ"] = acc.get("ngoài 3 phường cũ", 0) + r.n_tin; continue
        main = max(Ls, key=Ls.get); acc[main] = acc.get(main, 0) + r.n_tin
    print(f"  Tin ghi '{wname}' (đơn vị khớp exact, {uu.n_tin.sum()} tin) → phường cũ chứa đường nhiều nhất: {acc}")
    print(f"    lý do: {units[units.ward == wname].groupby('ly_do').n_tin.sum().to_dict()}")

fig, ax = plt.subplots(figsize=(9, 10))
focus = ["An Hải Bắc", "An Hải Nam"]
nb = wards[wards.ten_moi_2025.isin(["Phước Mỹ", "Mân Thái", "Nại Hiên Đông", "Mỹ An", "Thọ Quang"])]
nb.plot(ax=ax, color="#eeeeee", edgecolor="#999999", linewidth=0.6)
wards[wards.ten_moi_2025 == "An Hải Bắc"].plot(ax=ax, color="#dbe7f3", edgecolor="#222222", linewidth=1.6)
wards[wards.ten_moi_2025 == "An Hải Nam"].plot(ax=ax, color="#f6e3cf", edgecolor="#222222", linewidth=1.6)
old[old.ten_cu.isin(["An Hải Tây", "An Hải Đông"])].boundary.plot(ax=ax, color="#555555", linewidth=1, linestyle="--")
colors = {"exact": "#2b6cb0", "giap_ranh": "#d69e2e", "lech_xa": "#c53030"}
ua = units[(units.ward == "An Hải Bắc") & units.match.eq("exact")]
for lyd, c in colors.items():
    for _, r in ua[ua.ly_do == lyd].iterrows():
        gpd.GeoSeries([by_key[norm_key(r.osm_name)]], crs=UTM).plot(ax=ax, color=c, linewidth=1.2 + min(r.n_tin, 60) / 25)
x0, y0, x1, y1 = wards[wards.ten_moi_2025.isin(focus)].total_bounds
ax.set_xlim(x0 - 600, x1 + 600); ax.set_ylim(y0 - 600, y1 + 600); ax.set_aspect("equal", adjustable="box")
import matplotlib.patheffects as pe
halo = [pe.withStroke(linewidth=3, foreground="white")]
notes = []
view = gpd.GeoSeries([wards[wards.ten_moi_2025.isin(focus)].union_all().buffer(200)], crs=UTM).iloc[0]
for i, (_, r) in enumerate(ua[ua.ly_do == "lech_xa"].nlargest(8, "n_tin").iterrows(), start=1):
    g = by_key[norm_key(r.osm_name)].intersection(view)
    if g.is_empty: continue
    p = g.interpolate(0.5, normalized=True)
    ax.annotate(str(i), (p.x, p.y), fontsize=9, fontweight="bold", color="#7b1d1d", ha="center", va="center",
                path_effects=halo)
    notes.append(f"{i}. {r.street_name} ({r.n_tin} tin)")
for name in focus:
    p = wb[name].representative_point()
    ax.annotate(name, (p.x, p.y + 350), fontsize=12, fontweight="bold", ha="center", color="#111111", path_effects=halo)
for o in ["An Hải Tây", "An Hải Đông"]:
    p = oldw[o].centroid
    ax.annotate(f"cũ: {o}", (p.x, p.y), fontsize=8.5, ha="center", color="#444444", style="italic", path_effects=halo)
fig.text(0.5, 0.05, "Số đỏ = 8 đường lệch nhiều tin nhất: " + "; ".join(notes), ha="center", fontsize=8.5,
         wrap=True, color="#333333")
ax.set_axis_off()
n_ = ua.groupby("ly_do").n_tin.sum()
handles = [Line2D([], [], color=colors["exact"], lw=2.5, label=f"Đường nằm trong An Hải Bắc ({n_.get('exact', 0)} tin)"),
           Line2D([], [], color=colors["giap_ranh"], lw=2.5, label=f"Đường cách An Hải Bắc < 300 m ({n_.get('giap_ranh', 0)} tin)"),
           Line2D([], [], color=colors["lech_xa"], lw=2.5, label=f"Đường cách An Hải Bắc ≥ 300 m ({n_.get('lech_xa', 0)} tin)"),
           Line2D([], [], color="#555555", lw=1, ls="--", label="Ranh giới phường cũ (trước 2025)")]
ax.legend(handles=handles, loc="lower left", fontsize=8.5, frameon=True, title="Tin ghi phường An Hải Bắc", title_fontsize=9)
ax.set_title("Kiểm tra cụm An Hải: vị trí trên OSM của các đường\ntrong tin ghi phường An Hải Bắc "
             "(nét dày hơn = nhiều tin hơn; số đỏ: xem chú thích dưới hình)", fontsize=11)
plt.savefig("figures/fig_p1_anhai_check.png", dpi=220, bbox_inches="tight"); plt.close()
print("Đã lưu figures/fig_p1_anhai_check.png")

# ---------------- Bảng vị trí từng tin (quyết định 5) ----------------
loc = d[["key", "ward"]].merge(units[["key", "ward", "unit_id", "muc_vi_tri", "co_giap_ranh", "ly_do"]],
                               on=["key", "ward"], how="left", validate="many_to_one")
loc.insert(0, "id", d["id"].values)
loc.insert(1, "scope_row", np.arange(len(d)))
loc.loc[loc.muc_vi_tri == "phuong", "unit_id"] = None
loc["co_giap_ranh"] = loc.co_giap_ranh.astype(int)
loc = loc[["id", "scope_row", "ward", "unit_id", "muc_vi_tri", "co_giap_ranh", "ly_do"]].rename(columns={"ward": "phuong"})
loc.to_parquet("data/interim/listing_location_p1.parquet", index=False)
print(f"\nĐã lưu data/interim/listing_location_p1.parquet: {len(loc):,} tin")
print("Theo mức vị trí:", {k: f"{v:,} ({v/len(loc):.1%})" for k, v in loc.muc_vi_tri.value_counts().items()})
print("Theo lý do:", {k: f"{v:,} ({v/len(loc):.1%})" for k, v in loc.ly_do.value_counts().items()})
print("Có cờ giáp ranh:", int(loc.co_giap_ranh.sum()))

units.drop(columns=["geom", "geom2"]).to_csv("data/interim/units_match_p1.csv", index=False, encoding="utf-8-sig")

# ---------------- Hình học đơn vị và điểm lấy mẫu (quyết định 6) ----------------
ug = units[units.muc_vi_tri == "duong_phuong"].copy()
def sample_points(g):
    mg = linemerge(g) if g.geom_type == "MultiLineString" else g      # nối các đoạn liền nhau
    parts = list(mg.geoms) if hasattr(mg, "geoms") else [mg]
    L = sum(p.length for p in parts)
    if L < STEP:
        pos = [L / 2]
    else:
        n = int(L // STEP) + 1
        if n > MAXPT:
            n = MAXPT; sp = L / n; pos = [(i + 0.5) * sp for i in range(n)]
        else:
            start = (L - (n - 1) * STEP) / 2; pos = [start + i * STEP for i in range(n)]
    out, cum, j = [], 0.0, 0
    for s in pos:
        while j < len(parts) - 1 and s > cum + parts[j].length:
            cum += parts[j].length; j += 1
        out.append(parts[j].interpolate(min(max(s - cum, 0), parts[j].length)))
    keep = []                                   # bỏ điểm cách một điểm đã giữ < 50 m (cùng đơn vị)
    for p in out:
        if all(p.distance(q) >= MIN_GAP for q in keep): keep.append(p)
    return keep
MIN_GAP = 50
pts = []
for _, r in ug.iterrows():
    for i, p in enumerate(sample_points(r.geom)):
        pts.append({"unit_id": r.unit_id, "thu_tu": i, "geometry": p})
pts = gpd.GeoDataFrame(pts, crs=UTM)
ug["so_diem"] = ug.unit_id.map(pts.groupby("unit_id").size())
gu = gpd.GeoDataFrame(ug[["unit_id", "street_name", "key", "ward", "osm_name", "refk", "ly_do", "co_giap_ranh",
                          "n_tin", "chieu_dai_m", "chieu_dai_tho_m", "n_way_bo", "so_diem"]], geometry=ug.geom.values, crs=UTM)
gu.to_crs(4326).to_file("data/interim/units_geom_p1.gpkg", driver="GPKG")
pts.to_crs(4326).to_file("data/interim/unit_points_p1.gpkg", driver="GPKG")
# kiểm tra: điểm nằm trên đường của đơn vị, khoảng cách giữa điểm liên tiếp
chk = pts.merge(gu[["unit_id", "geometry"]].rename(columns={"geometry": "line"}), on="unit_id")
off = chk.apply(lambda r: r.geometry.distance(r.line), axis=1)
print(f"\nĐã lưu data/interim/units_geom_p1.gpkg: {len(gu):,} đơn vị, {gu.n_tin.sum():,} tin "
      f"(exact {int((gu.ly_do=='exact').sum())}, giáp ranh {int((gu.ly_do=='giap_ranh').sum())}, ref {int((gu.ly_do=='ref').sum())})")
print(f"Đã lưu data/interim/unit_points_p1.gpkg: TỔNG {len(pts):,} điểm | điểm/đơn vị: trung vị {gu.so_diem.median():.0f}, "
      f"=1: {int((gu.so_diem==1).sum())}, =20: {int((gu.so_diem==20).sum())} | điểm lệch khỏi đường tối đa {off.max():.2f} m")
print(f"Chiều dài đơn vị (m): trung vị {gu.chieu_dai_m.median():.0f}, p90 {gu.chieu_dai_m.quantile(.9):.0f}, max {gu.chieu_dai_m.max():.0f}")

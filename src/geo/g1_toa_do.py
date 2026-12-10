# geo_g G1: gắn tọa độ cấp đơn vị (tên đường × phường) cho nhà đất TP. HCM / Hà Nội bộ HF — chép logic src/w2/p1_location.py (không sửa file cũ):
#   khớp tên (street_norm.norm_key, chỉ exact) hoặc mã ref; hình học đường cắt phường nới 30 m (dài ≥ 30 m), không có thì giáp ranh < 300 m (nới 300 m);
#   gộp đường hai chiều; đường tên dạng số có cụm cách > 500 m → mức phường; điểm cách 250 m (tối đa 20, cách nhau ≥ 50 m); tọa độ đơn vị = trung bình điểm
#   (như src/w2/p1_unit_xy.py); tin không có đơn vị khớp → tâm phường = trung bình tọa độ các đơn vị trong phường, trọng số số tin (như Đà Nẵng);
#   phường không có đơn vị khớp → điểm đại diện của đa giác phường.
# Ranh giới phường cũ (trước sáp nhập): Kontur 2023 admin_level 10 (gán quận theo điểm đại diện, như src/w5/c0b_chuan_bi.py) → thiếu thì quan hệ OSM
#   admin_level=8 trong pbf (boundary historic/administrative) → thiếu nữa thì node place cùng tên trong quận (vòng tròn, bán kính theo trung vị diện tích
#   phường đã có của quận) → không có: muc_toa_do = khong (tọa độ, OSM để trống).
# CHỈ phần CV (id từ file fold, tap == "cv"); số tin để làm trọng số cũng chỉ tính trên phần CV.
# Ra: data/interim/geo_g/{tp}_don_vi.parquet, {tp}_diem.parquet, {tp}_phuong.parquet, {tp}_tin_xy.parquet; results/geo/g1_phu_{tp}.csv (độ phủ theo quận).
# Chạy: python src/geo/g1_toa_do.py hcm|hn [--thu <quận>]   (--thu: một quận, ra hậu tố _thu, không ghi bảng độ phủ chính)
import sys, os, re, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely.geometry import MultiLineString, Point
from shapely.ops import linemerge, unary_union
from street_norm import norm_key, strip_accents, is_numeric_name
from g_lib import TP, KONTUR, CRS_M, ROOT_IN, NFC, sq, sw, ids_cv, ghi_pq, ghi_csv, Log

tp = sys.argv[1]; assert tp in TP
THU = sys.argv[sys.argv.index("--thu") + 1] if "--thu" in sys.argv else None
HAU = "_thu" if THU else ""
log = Log("results/geo/g_log.txt")
BUF_IN, MIN_LEN, GIAP, FAR = 30, 30, 300, 1000          # như p1_location.py
STEP, MAXPT, MIN_GAP = 250, 20, 50
DUAL, DUAL_SHARE, NUM_GAP = 40, 0.8, 500
ONEWAY = {"yes", "1", "true", "-1"}
t0 = time.time()
log(f"\n===== g1_toa_do {tp}{' THỬ quận ' + THU if THU else ''} {time.strftime('%Y-%m-%d %H:%M:%S')} =====")

# ---------------- tin phần CV → đơn vị ----------------
ids = ids_cv(tp)
d = pd.read_parquet(TP[tp]["scope"], columns=["id", "street_name", "quan", "phuong", "don_vi"], filters=[("id", "in", ids)])
assert len(d) == len(ids)
if THU:
    d = d[d.quan == THU].reset_index(drop=True)
d["street_name"] = d.street_name.map(NFC)
d["w"] = d.phuong.str.split("|").str[-1].map(NFC)
assert (d.phuong == d.quan + "|" + d.w).all(), "phuong không theo dạng quan|phường"
units = (d.groupby("don_vi").agg(n_tin=("id", "size"), street_name=("street_name", lambda s: s.value_counts().index[0]),
                                  quan=("quan", "first"), phuong=("phuong", "first"), w=("w", "first")).reset_index()
         .rename(columns={"don_vi": "unit_id"}))
assert d.groupby("don_vi").phuong.nunique().max() == 1
units["key"] = units.street_name.map(norm_key)
log(f"Phần CV{' (quận ' + THU + ')' if THU else ''}: {len(d):,} tin, {len(units):,} đơn vị, {d.phuong.nunique()} phường, {d.quan.nunique()} quận")

# ---------------- ranh giới phường ----------------
KB = gpd.read_file(KONTUR); rp = KB.geometry.representative_point()
poly_tp = KB[(KB.admin_level == 4) & (KB.name == TP[tp]["kontur"])].geometry.iloc[0]
ins = rp.within(poly_tp)
dq = KB[ins & (KB.admin_level == 7) & KB.name.notna()].copy(); dq["q"] = dq.name.map(sq)
dw = KB[ins & (KB.admin_level == 10) & KB.name.notna()].copy(); dw["w"] = dw.name.map(sw)
wp = dw.copy(); wp["geometry"] = rp[wp.index]
wp = gpd.sjoin(wp, dq[["q", "geometry"]], predicate="within", how="left")
dw["q"] = wp.groupby(level=0).q.first().reindex(dw.index).values
dq_m, dw_m = dq.to_crs(CRS_M), dw.to_crs(CRS_M)
QUAN = dict(zip(dq_m.q, dq_m.geometry))
poly_tp_m = gpd.GeoSeries([poly_tp], crs=4326).to_crs(CRS_M).iloc[0]
del KB, rp
PH = {}                                                   # phuong -> dict(geom, nguon, dan_so)
can = d[["quan", "w", "phuong"]].drop_duplicates()
kontur = {}
for q, w, g, pop in zip(dw_m.q, dw_m.w, dw_m.geometry, dw_m.population):
    if isinstance(q, str):
        if (q, w) in kontur and kontur[(q, w)][0].area >= g.area:
            continue
        kontur[(q, w)] = (g, pop)
rc = pd.read_parquet(f"{ROOT_IN}{tp}_ranh_cu.parquet")
if len(rc) == 0:                                          # TP. HCM: pbf không còn quan hệ admin_level=8 → dùng một dòng giả rỗng để giữ một luồng code
    rc = pd.DataFrame({"osm_id": [0], "name": ["__khong__"], "boundary": ["historic"], "population": [None],
                       "wkb": [shapely.to_wkb(shapely.Point(0, 0).buffer(1e-6))]})
rc = gpd.GeoDataFrame(rc.drop(columns="wkb"), geometry=shapely.from_wkb(rc.wkb.values), crs=4326).to_crs(CRS_M)
rc["w"] = rc.name.map(sw)
rcp = rc.copy(); rcp["geometry"] = rc.geometry.representative_point()
rcp = gpd.sjoin(rcp, dq_m[["q", "geometry"]], predicate="within", how="left")
rc["q"] = rcp.groupby(level=0).q.first().reindex(rc.index).values
rc["uu"] = (rc.boundary != "historic").astype(int)        # ưu tiên boundary=historic (ranh giới cũ)
rc["dt"] = rc.geometry.area
osm_cu = {}
for (q, w), g in rc[rc.q.notna()].sort_values(["uu", "dt"], ascending=[True, False]).groupby(["q", "w"]):
    r = g.iloc[0]; osm_cu[(q, w)] = (r.geometry, pd.to_numeric(r.population, errors="coerce"))
dd = pd.read_parquet(f"{ROOT_IN}{tp}_dia_danh.parquet")
dd = gpd.GeoDataFrame(dd, geometry=gpd.points_from_xy(dd.lon, dd.lat), crs=4326).to_crs(CRS_M)
dd["w"] = dd.name.map(sw)
dd = gpd.sjoin(dd, dq_m[["q", "geometry"]], predicate="within", how="inner")
HANG = {"suburb": 0, "quarter": 1, "town": 2, "village": 3, "neighbourhood": 4, "hamlet": 5, "locality": 6, "city_block": 7}
dd["hang"] = dd.place.map(HANG).fillna(9)
dia_danh = {k: g.sort_values("hang").geometry.iloc[0] for k, g in dd.groupby(["q", "w"])}
for q, w, ph in can.itertuples(index=False):
    if (q, w) in kontur:
        g, pop = kontur[(q, w)]; PH[ph] = dict(geom=g, nguon="kontur", dan_so=pop)
    elif (q, w) in osm_cu:
        g, pop = osm_cu[(q, w)]; PH[ph] = dict(geom=g, nguon="osm_cu", dan_so=pop)
for q, w, ph in can.itertuples(index=False):              # vòng tròn quanh node place: bán kính theo trung vị diện tích phường đã có trong quận
    if ph in PH:
        continue
    if (q, w) in dia_danh:
        dts = ([v["geom"].area for k, v in PH.items() if k.startswith(q + "|") and v["geom"] is not None]
               or [v["geom"].area for v in PH.values() if v["geom"] is not None])
        r = float(np.sqrt(np.median(dts) / np.pi))
        PH[ph] = dict(geom=dia_danh[(q, w)].buffer(r), nguon="dia_danh", dan_so=np.nan, tam=dia_danh[(q, w)])
    else:
        PH[ph] = dict(geom=None, nguon="khong", dan_so=np.nan)
npg = pd.Series({k: v["nguon"] for k, v in PH.items()})
ntin_ph = d.groupby("phuong").size()
log("Ranh giới phường theo nguồn (phường / tin): " + "; ".join(f"{k} {int((npg == k).sum())}/{int(ntin_ph.reindex(npg[npg == k].index).sum()):,}"
                                                       for k in ["kontur", "osm_cu", "dia_danh", "khong"]))
log("  phường không có ranh giới (nhiều tin nhất): " + str(ntin_ph.reindex(npg[npg == "khong"].index).sort_values(ascending=False).head(12).to_dict()))

# ---------------- đường OSM ----------------
o = pd.read_parquet(f"{ROOT_IN}{tp}_duong.parquet")
osm = gpd.GeoDataFrame(o.drop(columns="wkb"), geometry=shapely.from_wkb(o.wkb.values), crs=4326).to_crs(CRS_M); del o
osm = osm[osm.intersects(poly_tp_m.buffer(1000))].reset_index(drop=True)
osm["name"] = osm.name.map(lambda x: NFC(x) if isinstance(x, str) else None)
osm["key"] = osm.name.map(lambda x: norm_key(x) if isinstance(x, str) else None)

def ref_norm(r):                                           # như p1_location.py; thêm "TL…" → "DT…" (tỉnh lộ viết tắt, có ở TP. HCM/Hà Nội)
    s = strip_accents(str(r)).upper()
    s = re.sub(r"[\s.\-]", "", s)
    s = s.replace("QUOCLO", "QL").replace("TINHLO", "DT").replace("DUONGTINH", "DT")
    s = re.sub(r"^TL(?=\d)", "DT", s)
    return {"QL1A": "QL1"}.get(s, s)
rows = []
for r in osm[osm.ref.notna()].itertuples():
    for part in str(r.ref).split(";"):
        rows.append({"refk": ref_norm(part), "oneway": r.oneway, "geometry": r.geometry})
osm_ref = gpd.GeoDataFrame(rows, geometry="geometry", crs=CRS_M) if rows else gpd.GeoDataFrame({"refk": [], "oneway": []}, geometry=[], crs=CRS_M)
KEY_IDX = {k: np.asarray(v) for k, v in osm.groupby("key").indices.items() if k}   # vị trí trên cả bảng osm (groupby bỏ khóa None)
REF_IDX = {k: np.asarray(v) for k, v in osm_ref.groupby("refk").indices.items()}
GEO, GEO_R = osm.geometry.values, osm_ref.geometry.values
def hinh_key(k):
    return MultiLineString([gg for gg in GEO[KEY_IDX[k]] if gg.geom_type == "LineString"])
def hinh_ref(k):
    return MultiLineString([gg for gg in GEO_R[REF_IDX[k]] if gg.geom_type == "LineString"])
log(f"OSM: {len(osm):,} way có tên/ref trong thành phố; {len(KEY_IDX):,} khóa tên; {len(REF_IDX)} mã ref")

RE_REF = re.compile(r"(quốc lộ|ql|đt|dt|tỉnh lộ|tl|đường tỉnh)?\s*\.?\s*(\d+[a-z]?)")
def data_ref(name):
    m = RE_REF.fullmatch(NFC(name).lower())
    if not m: return None
    pre, num = m.group(1), m.group(2).upper()
    if pre in ("quốc lộ", "ql"): k = ref_norm("QL" + num)
    elif pre: k = "DT" + num
    elif len(num) == 3 and ("DT" + num) in REF_IDX: k = "DT" + num
    else: return None
    return k if k in REF_IDX else None

units["match"] = np.where(units.key.isin(KEY_IDX.keys()) & (units.key != ""), "exact", "none")
units["osm_name"] = np.where(units.match == "exact", units.key, None)
units["refk"] = [data_ref(s) if m == "none" else None for s, m in zip(units.street_name, units.match)]
log(f"Đơn vị: {len(units):,} | khớp tên {int((units.match == 'exact').sum()):,} | không khớp tên {int((units.match == 'none').sum()):,}, trong đó khớp ref {int(units.refk.notna().sum())}")

def lines_only(g):
    if g is None or g.is_empty: return None
    if g.geom_type in ("LineString", "MultiLineString"): return g
    flat = []
    for p in getattr(g, "geoms", []):
        if p.geom_type in ("LineString", "MultiLineString"): flat += list(getattr(p, "geoms", [p]))
    return MultiLineString(flat) if flat else None

CACHE_G = {}
def locate(r):
    if PH[r.phuong]["geom"] is None:
        return ("khong_ranh_phuong", 0, np.nan, None, None)
    if r.match == "exact": k, src = ("k", r.key), "exact"
    elif isinstance(r.refk, str): k, src = ("r", r.refk), "ref"
    else: return ("khong_khop", 0, np.nan, None, None)
    if k not in CACHE_G:
        CACHE_G[k] = hinh_key(k[1]) if k[0] == "k" else hinh_ref(k[1])
    g = CACHE_G[k]; w = PH[r.phuong]["geom"]
    dist = g.distance(w)
    if dist > GIAP:
        return ("lech_xa", 0, dist, None, src)
    g30 = lines_only(g.intersection(w.buffer(BUF_IN)))
    if g30 is not None and g30.length >= MIN_LEN:
        return (src, 0, dist, g30, src)
    g300 = lines_only(g.intersection(w.buffer(GIAP)))
    return ("giap_ranh" if src == "exact" else "ref", 1, dist, g300, src)
ts = time.time()
L = [locate(r) for r in units.itertuples()]
units["ly_do"], units["co_giap_ranh"], units["dist_m"], units["geom"], units["nguon"] = map(list, zip(*L))
units["muc_vi_tri"] = np.where(units.ly_do.isin(["exact", "giap_ranh", "ref"]), "duong_phuong", "phuong")
units["chieu_dai_tho_m"] = units.geom.map(lambda g: g.length if g is not None else 0.0)
log(f"  khớp hình học {time.time() - ts:.0f} s; giáp ranh có hình học rỗng: {int(((units.co_giap_ranh == 1) & (units.chieu_dai_tho_m == 0)).sum())}")

# ---- gộp đường hai chiều; đường tên dạng số trùng nhiều nơi (như p1_location.py) ----
def rebuild(r):
    if r.muc_vi_tri != "duong_phuong":
        return (None, 0, 0)
    if r.nguon == "exact": idx, GG, OW = KEY_IDX[r.key], GEO, osm.oneway.values
    else: idx, GG, OW = REF_IDX[r.refk], GEO_R, osm_ref.oneway.values
    area = PH[r.phuong]["geom"].buffer(GIAP if r.co_giap_ranh else BUF_IN)
    segs = []
    for i in idx:
        if not GG[i].intersects(area): continue
        g = lines_only(GG[i].intersection(area))
        if g is not None and g.length > 0:
            segs.append((g, str(OW[i]).lower() in ONEWAY))
    segs.sort(key=lambda t: -t[0].length)
    kept, bo = [], 0
    for g, ow in segs:
        if ow and kept:
            near = unary_union(kept).buffer(DUAL)
            if g.intersection(near).length >= DUAL_SHARE * g.length:
                bo += 1; continue
        kept.append(g)
    return (lines_only(unary_union(kept)) if kept else None, len(segs), bo)
ts = time.time()
R = [rebuild(r) for r in units.itertuples()]
units["geom2"], units["n_way"], units["n_way_bo"] = map(list, zip(*R))
units["chieu_dai_m"] = units.geom2.map(lambda g: g.length if g is not None else 0.0)
dp = units.muc_vi_tri == "duong_phuong"
# hình học rỗng sau khi dựng lại (hiếm) → mức phường
rong = dp & (units.chieu_dai_m <= 0)
units.loc[rong, ["ly_do", "muc_vi_tri"]] = ["hinh_rong", "phuong"]; dp = units.muc_vi_tri == "duong_phuong"
log(f"Gộp hai chiều ({time.time() - ts:.0f} s): bỏ {int(units.n_way_bo.sum()):,}/{int(units.n_way.sum()):,} đoạn ở {int((units.n_way_bo > 0).sum())} đơn vị; "
    f"chiều dài {units[dp].chieu_dai_tho_m.sum() / 1e3:,.0f} km → {units[dp].chieu_dai_m.sum() / 1e3:,.0f} km; hình rỗng → mức phường {int(rong.sum())}")

def far_clusters(g):
    cl = unary_union(g.buffer(15)); polys = list(getattr(cl, "geoms", [cl]))
    if len(polys) < 2: return False, len(polys)
    if len(polys) > 300: return True, len(polys)          # chặn thời gian (hiếm); > 300 cụm coi như trùng tên nhiều nơi
    return max(polys[i].distance(polys[j]) for i in range(len(polys)) for j in range(i + 1, len(polys))) > NUM_GAP, len(polys)
units["so_cum"] = 0
cand = dp & (units.nguon == "exact") & units.street_name.map(is_numeric_name)
res = units[cand].geom2.map(far_clusters)
if len(res):
    units.loc[cand, "so_cum"] = res.map(lambda t: t[1]).astype(int)
move = res[res.map(lambda t: t[0]).astype(bool)].index if len(res) else pd.Index([])
log(f"Đường tên dạng số ở mức đường × phường: {int(cand.sum())} đơn vị/{int(units[cand].n_tin.sum()):,} tin; chuyển về mức phường (cụm cách > {NUM_GAP} m): "
    f"{len(move)} đơn vị/{int(units.loc[move].n_tin.sum()):,} tin")
units.loc[move, ["ly_do", "muc_vi_tri", "co_giap_ranh"]] = ["so_trung_ten", "phuong", 0]
units.loc[move, "geom2"] = None
units.loc[units.muc_vi_tri != "duong_phuong", "geom2"] = None

# ---------------- điểm lấy mẫu (như p1_location.py quyết định 6) ----------------
def sample_points(g):
    mg = linemerge(g) if g.geom_type == "MultiLineString" else g
    parts = list(mg.geoms) if hasattr(mg, "geoms") else [mg]
    Lg = sum(p.length for p in parts)
    if Lg < STEP:
        pos = [Lg / 2]
    else:
        n = int(Lg // STEP) + 1
        if n > MAXPT:
            n = MAXPT; sp = Lg / n; pos = [(i + 0.5) * sp for i in range(n)]
        else:
            start = (Lg - (n - 1) * STEP) / 2; pos = [start + i * STEP for i in range(n)]
    out, cum, j = [], 0.0, 0
    for s in pos:
        while j < len(parts) - 1 and s > cum + parts[j].length:
            cum += parts[j].length; j += 1
        out.append(parts[j].interpolate(min(max(s - cum, 0), parts[j].length)))
    keep = []
    for p in out:
        if all(p.distance(q) >= MIN_GAP for q in keep): keep.append(p)
    return keep
pts = []
for r in units[units.muc_vi_tri == "duong_phuong"].itertuples():
    for i, p in enumerate(sample_points(r.geom2)):
        pts.append((r.unit_id, i, p.x, p.y))
pts = pd.DataFrame(pts, columns=["unit_id", "thu_tu", "x", "y"])
units["so_diem"] = units.unit_id.map(pts.groupby("unit_id").size()).fillna(0).astype(int)
xy = pts.groupby("unit_id")[["x", "y"]].mean()
log(f"Điểm lấy mẫu: {len(pts):,} điểm cho {pts.unit_id.nunique():,} đơn vị; điểm/đơn vị trung vị {units.so_diem[units.so_diem > 0].median():.0f}")

# ---------------- phường: tâm dự phòng ----------------
t = xy.join(units.set_index("unit_id")[["phuong", "n_tin"]])
wm = t.groupby("phuong").apply(lambda g: pd.Series({"x": np.average(g.x, weights=g.n_tin), "y": np.average(g.y, weights=g.n_tin)}), include_groups=False)
prow = []
for ph, v in PH.items():
    g = v["geom"]
    q, w = ph.split("|", 1)
    if ph in wm.index: cx, cy, tam = wm.x[ph], wm.y[ph], "tb_don_vi"
    elif g is not None:
        c = v.get("tam") or g.representative_point(); cx, cy, tam = c.x, c.y, "dai_dien_da_giac"
    else: cx, cy, tam = np.nan, np.nan, "khong"
    prow.append(dict(phuong=ph, quan=q, w=w, nguon_phuong=v["nguon"], dt_phuong_km2=g.area / 1e6 if g is not None and v["nguon"] != "dia_danh" else np.nan,
                     dan_so=v["dan_so"], cx=cx, cy=cy, cach_tam=tam, wkb=shapely.to_wkb(g) if g is not None else None))
P = pd.DataFrame(prow)
P["dan_so"] = pd.to_numeric(P.dan_so, errors="coerce")

# ---------------- mỗi tin ----------------
dv = d.don_vi.values
co = pd.Series(dv).isin(xy.index).values
Pi = P.set_index("phuong")
out = pd.DataFrame({"id": d.id.values, "unit_id": dv,
                    "x": np.where(co, pd.Series(dv).map(xy.x).values, d.phuong.map(Pi.cx).values),
                    "y_utm": np.where(co, pd.Series(dv).map(xy.y).values, d.phuong.map(Pi.cy).values)})
out["muc_toa_do"] = np.where(co, "duong", np.where(out.x.notna(), "tam_phuong", "khong"))
out["nguon_phuong"] = d.phuong.map(Pi.nguon_phuong).values
out["quan"] = d.quan.values

units_out = units.drop(columns=["geom", "geom2"]).assign(wkb=[shapely.to_wkb(g) if g is not None else None for g in units.geom2],
                                                         nguon_phuong=units.phuong.map(Pi.nguon_phuong))
ghi_pq(units_out, f"{ROOT_IN}{tp}_don_vi{HAU}.parquet")
ghi_pq(pts, f"{ROOT_IN}{tp}_diem{HAU}.parquet")
ghi_pq(P, f"{ROOT_IN}{tp}_phuong{HAU}.parquet")
ghi_pq(out, f"{ROOT_IN}{tp}_tin_xy{HAU}.parquet")

# ---------------- độ phủ ----------------
log("Theo lý do (đơn vị / tin): " + "; ".join(f"{k} {len(g):,}/{g.n_tin.sum():,} ({g.n_tin.sum() / len(d):.1%})" for k, g in units.groupby("ly_do")))
lx = units[units.ly_do == "lech_xa"]
log(f"  lech_xa: 300 m–1 km {int((lx.dist_m <= FAR).sum())} đơn vị/{int(lx[lx.dist_m <= FAR].n_tin.sum()):,} tin; > 1 km {int((lx.dist_m > FAR).sum())}/{int(lx[lx.dist_m > FAR].n_tin.sum()):,}")
vc = out.muc_toa_do.value_counts()
uv = units.assign(m=np.where(units.unit_id.isin(xy.index), "duong", np.where(units.phuong.map(Pi.cx).notna(), "tam_phuong", "khong"))).m.value_counts()
log(f"muc_toa_do — tin: " + "; ".join(f"{k} {vc.get(k, 0):,} ({vc.get(k, 0) / len(out):.1%})" for k in ["duong", "tam_phuong", "khong"]) +
    " | đơn vị: " + "; ".join(f"{k} {uv.get(k, 0):,} ({uv.get(k, 0) / len(units):.1%})" for k in ["duong", "tam_phuong", "khong"]))
um = units.assign(m=np.where(units.unit_id.isin(xy.index), "duong", np.where(units.phuong.map(Pi.cx).notna(), "tam_phuong", "khong")))
bang = []
for q in sorted(out.quan.unique()) + ["(cả thành phố)"]:
    o_ = out if q == "(cả thành phố)" else out[out.quan == q]
    u_ = um if q == "(cả thành phố)" else um[um.quan == q]
    r = dict(thanh_pho=TP[tp]["ten"], quan=q, so_tin=len(o_), so_don_vi=len(u_))
    for m in ["duong", "tam_phuong", "khong"]:
        r[f"pct_tin_{m}"] = round(100 * (o_.muc_toa_do == m).mean(), 2); r[f"pct_don_vi_{m}"] = round(100 * (u_.m == m).mean(), 2)
    for ng in ["kontur", "osm_cu", "dia_danh", "khong"]:
        r[f"pct_tin_ranh_{ng}"] = round(100 * (o_.nguon_phuong == ng).mean(), 2)
    bang.append(r)
bang = pd.DataFrame(bang)
if not THU:
    ghi_csv(bang, f"results/geo/g1_phu_{tp}.csv")
log(bang[["quan", "so_tin", "so_don_vi", "pct_tin_duong", "pct_tin_tam_phuong", "pct_tin_khong", "pct_don_vi_duong"]].to_string(index=False))
log(f"g1_toa_do {tp} xong ({time.time() - t0:.0f} s)")

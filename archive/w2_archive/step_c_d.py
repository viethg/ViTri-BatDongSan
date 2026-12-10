# LƯU Ý: bản units_geom.gpkg do script này tạo đã bị thay bởi W2/step_location.py (quyết định 08/11/2026, decision_log.md). Chạy lại script này sẽ GHI ĐÈ units_geom.gpkg.
# Tuần 2, (c) khớp đơn vị (đường × phường) với đường OSM, (d) hình học đơn vị.
# Chạy từ thư mục dự án: python W2/step_c_d.py
# Đầu vào : df_scope.parquet, W2/wards_danang_47.gpkg, data_ext/osm/osm_named_highways_danang.json
# Đầu ra  : data_ext/osm/osm_named_highways_danang.gpkg, W2/units_match.csv, W2/units_geom.gpkg
import sys, json, unicodedata
import pandas as pd, geopandas as gpd
from shapely.geometry import LineString
sys.path.insert(0, "W2")
from street_norm import norm_key, match_names, is_numeric_name

UTM = 32649
BUF = 30        # m: nới đa giác phường 30 m vì đường hay chạy đúng trên ranh giới phường
MIN_LEN = 30    # m: chiều dài tối thiểu nằm trong phường (đã nới) để tính là "cắt phường"
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()

# ---------- Đường OSM ----------
js = json.load(open("data_ext/osm/osm_named_highways_danang.json", encoding="utf-8"))
print("Overpass: thời điểm dữ liệu", js["osm3s"]["timestamp_osm_base"], "| ghi chú lỗi:", js.get("remark"))
rows = [{"osm_id": e["id"], "name": NFC(e["tags"]["name"]), "highway": e["tags"].get("highway"),
         "old_name": e["tags"].get("old_name"), "alt_name": e["tags"].get("alt_name"),
         "geometry": LineString([(p["lon"], p["lat"]) for p in e["geometry"]])}
        for e in js["elements"] if e["type"] == "way" and len(e.get("geometry", [])) >= 2]
osm = gpd.GeoDataFrame(rows, crs=4326).to_crs(UTM)
wards = gpd.read_file("W2/wards_danang_47.gpkg").to_crs(UTM)
city = wards.union_all()
osm_in = osm[osm.intersects(city)].copy()
osm_in["key"] = osm_in.name.map(norm_key)
print(f"Đường OSM có tên: {len(osm):,} way trong khung bao → {len(osm_in):,} way cắt 47 phường; "
      f"{osm_in.name.nunique():,} tên, {osm_in.key.nunique():,} khóa chuẩn hóa")
print("Loại highway (top 8):", osm_in.highway.value_counts().head(8).to_dict())
print("Way có old_name:", osm_in.old_name.notna().sum(), "| có alt_name:", osm_in.alt_name.notna().sum())
osm_in.to_crs(4326).to_file("data_ext/osm/osm_named_highways_danang.gpkg", driver="GPKG")

# ---------- Đơn vị từ df_scope ----------
d = pd.read_parquet("df_scope.parquet", columns=["street_name", "ward_name"])
d["street_name"] = d.street_name.map(NFC); d["ward"] = d.ward_name.map(NFC)
d["key"] = d.street_name.map(norm_key)
units = (d.groupby(["key", "ward"])
           .agg(n_tin=("street_name", "size"), street_name=("street_name", lambda s: s.value_counts().index[0]))
           .reset_index())
print(f"\nĐơn vị (khóa đường × phường): {len(units):,} | tin: {units.n_tin.sum():,}")

# ---------- (c1) khớp tên ----------
m = match_names(sorted(units.street_name.unique()), sorted(osm_in.name.unique()))
units["osm_name"] = units.street_name.map(lambda q: m[q][0])
units["match"] = units.street_name.map(lambda q: m[q][1])
units["osm_key"] = units.osm_name.map(lambda x: norm_key(x) if isinstance(x, str) else None)
# Khớp mờ đáng ngờ: phần chữ số của hai tên khác nhau (vd "Bàu Mạc 20" → "Bàu Mạc 2")
import re
digits = lambda s: re.findall(r"\d+", norm_key(s)) if isinstance(s, str) else []
units["fuzzy_lech_so"] = (units.match == "fuzzy") & (units.street_name.map(digits) != units.osm_name.map(digits))
for t in ["exact", "fuzzy", "none"]:
    u = units[units.match == t]
    print(f"Khớp tên {t:5s}: {len(u):,} đơn vị ({len(u)/len(units):.1%}), {u.n_tin.sum():,} tin ({u.n_tin.sum()/len(d):.1%})")
fz = units[units.match == "fuzzy"].groupby(["street_name", "osm_name"]).n_tin.sum().sort_values(ascending=False)
print(f"\nTất cả {len(fz)} cặp khớp mờ (fuzzy), tên trong tin → tên OSM (số tin):")
for (a, b), n in fz.items():
    print(f"  {a} → {b} ({n})" + ("   [lệch chữ số]" if digits(a) != digits(b) else ""))
u = units[units.fuzzy_lech_so]
print(f"Khớp mờ lệch chữ số: {len(u)} đơn vị, {u.n_tin.sum()} tin")

# ---------- (c2) đoạn OSM cùng khóa có cắt phường không ----------
wb = wards.set_index("ten_moi_2025").geometry
wb_buf = wb.buffer(BUF)
by_key = osm_in.dissolve(by="key").geometry          # một MultiLineString mỗi khóa tên OSM
def inside(row):
    if not isinstance(row.osm_key, str):
        return None
    return by_key[row.osm_key].intersection(wb_buf[row.ward])
units["geom"] = units.apply(inside, axis=1)
units["len_m"] = units.geom.map(lambda g: g.length if g is not None else 0.0)
# độ nhạy theo ngưỡng
for b, L in [(0, 1), (30, 30), (100, 30)]:
    wbb = wb.buffer(b) if b else wb
    ok = units[units.osm_key.map(lambda x: isinstance(x, str))].apply(lambda r: by_key[r.osm_key].intersection(wbb[r.ward]).length >= L, axis=1)
    print(f"Độ nhạy: nới {b:3d} m, dài ≥{L} m → đơn vị khớp tên và cắt phường: {int(ok.sum()):,}")

def cls(r):
    if r.match == "none": return "3_khong_khop_ten"
    return "1_khop_va_cat_phuong" if r.len_m >= MIN_LEN else "2_khop_ten_khong_cat_phuong"
units["loai"] = units.apply(cls, axis=1)
print(f"\nPhân loại (nới {BUF} m, dài ≥{MIN_LEN} m) trên {len(d):,} tin:")
for k, g in units.groupby("loai"):
    print(f"  {k}: {len(g):,} đơn vị ({len(g)/len(units):.1%}), {g.n_tin.sum():,} tin ({g.n_tin.sum()/len(d):.1%})")
print("  Trong loại 1, theo kiểu khớp:", units[units.loai.str.startswith('1')].groupby('match').n_tin.agg(['size', 'sum']).to_dict('index'))
u = units[units.loai.str.startswith("1") & (units.match == "exact")]
print(f"  Loại 1 nếu chỉ tính khớp exact: {len(u):,} đơn vị, {u.n_tin.sum():,} tin ({u.n_tin.sum()/len(d):.1%})")

# phường mà đường OSM cùng tên thật sự đi qua (để chẩn đoán loại 2)
def wards_of(key):
    g = by_key[key]
    hit = wb[wb.intersects(g)]
    return ", ".join(f"{w} ({g.intersection(geom).length:.0f} m)" for w, geom in hit.items()) or "(không phường nào)"
print("\n20 đơn vị nhiều tin nhất — khớp tên nhưng KHÔNG cắt phường:")
u2 = units[units.loai.str.startswith("2")].nlargest(20, "n_tin")
for _, r in u2.iterrows():
    print(f"  {r.street_name} @ {r.ward} — {r.n_tin} tin | OSM '{r.osm_name}' ({r.match}) đi qua: {wards_of(r.osm_key)}")
print("\n20 đơn vị nhiều tin nhất — KHÔNG khớp tên:")
u3 = units[units.loai.str.startswith("3")].nlargest(20, "n_tin")
for _, r in u3.iterrows():
    print(f"  {r.street_name} @ {r.ward} — {r.n_tin} tin | khóa '{r.key}' | số dạng: {is_numeric_name(r.street_name)}")
print("Loại 3: tên dạng số", int(units[units.loai.str.startswith('3')].street_name.map(is_numeric_name).sum()), "đơn vị")

units.drop(columns="geom").to_csv("W2/units_match.csv", index=False, encoding="utf-8-sig")

# ---------- (d) hình học đơn vị khớp và cắt phường ----------
g1 = units[units.loai.str.startswith("1")].copy()
g1 = gpd.GeoDataFrame(g1.drop(columns="geom").rename(columns={"len_m": "chieu_dai_m"}),
                      geometry=g1.geom.values, crs=UTM)
g1["unit_id"] = g1.key + "|" + g1.ward
g1 = g1[["unit_id", "street_name", "key", "ward", "osm_name", "match", "fuzzy_lech_so", "n_tin", "chieu_dai_m", "geometry"]]
g1.to_crs(4326).to_file("W2/units_geom.gpkg", driver="GPKG")
print(f"\nĐã lưu W2/units_geom.gpkg: {len(g1):,} đơn vị, {g1.n_tin.sum():,} tin | chiều dài (m): "
      f"trung vị {g1.chieu_dai_m.median():.0f}, p10 {g1.chieu_dai_m.quantile(.1):.0f}, p90 {g1.chieu_dai_m.quantile(.9):.0f}, max {g1.chieu_dai_m.max():.0f}")
print("Đơn vị dài nhất:", g1.nlargest(5, "chieu_dai_m")[["street_name", "ward", "chieu_dai_m"]].round(0).values.tolist())

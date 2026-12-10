# W4 chung cư: dựng công cụ định vị dự án (một file HTML chạy cục bộ, cùng kiểu src/w3/t4_cham_tay.html: mẫu + dữ liệu nhúng JSON, JS thuần, lưu trong trình duyệt).
# Đầu vào: data/labels/w4/cc_du_an_can_dinh_vi.csv (không có giá, sai số, dấu hiệu tập khóa); OSM đã có trên máy (data/external/osm/),
#   hình học đường theo đơn vị (data/interim/units_geom_p1.gpkg), ranh giới phường (data/interim/wards_danang_47.gpkg). Không dùng ảnh 0,6 m.
# Hai chế độ bản đồ: trực tuyến (ô tile.openstreetmap.org) và CỤC BỘ (vẽ từ data/external/osm có sẵn: đường có tên, khối công trình, mặt nước, khu đất, điểm có tên;
#   ranh giới phường từ wards_danang_47.gpkg, dựng từ Kontur). Tự chuyển sang cục bộ khi ô trực tuyến không tải được. Chế độ cục bộ không gọi mạng.
# Chạy: python src/w4/cc_dinh_vi_cong_cu.py → src/w4/cc_dinh_vi.html (mẫu: src/w4/cc_dinh_vi_mau.html)
import json, re, sys, glob, difflib, unicodedata
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd
sys.path.insert(0, "src/lib")
from street_norm import norm_key

NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
def norm_proj(x):                                                   # như src/w4/cc_chuan_bi.py
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()

P = pd.read_csv("data/labels/w4/cc_du_an_can_dinh_vi.csv", encoding="utf-8-sig", dtype=str).fillna("")
assert not {"gia", "price", "pred", "sai_so", "tap", "khoa"} & set(c.lower() for c in P.columns), "file đầu vào có cột cấm"
# ranh giới phường (giản lược ~20 m)
W = gpd.read_file("data/interim/wards_danang_47.gpkg").to_crs(4326)
W["geometry"] = W.geometry.simplify(0.0002)
def vong(g):
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    return [[[round(x, 5), round(y, 5)] for x, y in p.exterior.coords] for p in polys]
wards = {NFC(r.ten_moi_2025): dict(quan=NFC(r.quan), vong=vong(r.geometry), tam=[round(r.geometry.centroid.y, 5), round(r.geometry.centroid.x, 5)]) for r in W.itertuples()}
# đường theo đơn vị (đường × phường)
U = gpd.read_file("data/interim/units_geom_p1.gpkg").to_crs(4326)
U["k"] = U["key"].astype(str) + "|" + U.ward.map(NFC)
U = U.set_index("k")
def duong(g):
    g = g.simplify(0.00005)
    ls = [g] if g.geom_type == "LineString" else [x for x in getattr(g, "geoms", []) if x.geom_type == "LineString"]
    return [[[round(y, 5), round(x, 5)] for x, y in l.coords] for l in ls]
# ứng viên OSM có tên
osm = []
for f in glob.glob("data/external/osm/features/*.json"):
    lop = Path(f).stem
    for e in json.load(open(f, encoding="utf-8"))["elements"]:
        t = e.get("tags", {})
        ten = t.get("name") or t.get("name:vi") or t.get("name:en")
        if not ten: continue
        if "lat" in e: la, lo = e["lat"], e["lon"]
        elif "bounds" in e: b = e["bounds"]; la, lo = (b["minlat"] + b["maxlat"]) / 2, (b["minlon"] + b["maxlon"]) / 2
        else: continue
        khoa = {norm_proj(t[k]) for k in ("name", "name:vi", "name:en", "alt_name", "old_name") if t.get(k)}
        loai = t.get("building") or t.get("landuse") or t.get("amenity") or t.get("tourism") or t.get("shop") or lop
        osm.append(dict(ten=ten, khoa=[k for k in khoa if len(k) >= 3], la=round(la, 6), lo=round(lo, 6), loai=f"{lop}: {loai}"))
print(f"OSM có tên: {len(osm):,} phần tử")
CHUNG = {"tower", "towers", "residence", "residences", "plaza", "building", "complex", "city", "apartment", "apartments", "hotel", "center", "central", "garden",
         "home", "house", "park", "view", "river", "ocean", "sun", "golden", "star", "royal", "grand", "luxury", "suites", "landmark"}
def diem(a, b):
    ngan = a if len(a) <= len(b) else b
    # khớp chuỗi con chỉ khi phần ngắn đủ đặc trưng: ≥ 7 ký tự và không chỉ gồm từ chung chung (lỗi cũ: "tower" khớp "spana tower")
    if len(ngan) >= 7 and not set(ngan.split()) <= CHUNG and (a in b or b in a): return 1.0
    if set(a.split()) <= CHUNG or set(b.split()) <= CHUNG: return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()

du_an = []
for r in P.itertuples():
    con = not r.thay_doi.startswith(("gộp vào", "biến mất"))
    # chỉ dùng biến thể giống tên chuẩn hóa (cột project_name có tên gắn nhầm, ví dụ dự án khác cùng phường)
    bien = [norm_proj(re.sub(r"\s*\(\d+\)$", "", x)) for x in r.bien_the.split(" | ")] + [r.ten_chuan_hoa, norm_proj(r.ten_pho_bien)]
    bien = sorted({b for b in bien if len(b) >= 3 and b != "cot trong" and diem(b, r.ten_chuan_hoa) >= 0.75})
    sk = (norm_key(NFC(r.duong_pho_bien)) + "|" + NFC(r.phuong_pho_bien)) if r.duong_pho_bien else ""
    dg = duong(U.loc[sk].geometry) if sk in U.index else []
    ward = wards.get(NFC(r.phuong_pho_bien))
    if dg: tam = [float(np.mean([p[0] for l in dg for p in l])), float(np.mean([p[1] for l in dg for p in l]))]
    elif ward: tam = ward["tam"]
    else: tam = [16.054, 108.202]
    uv = []
    if con:
        for o in osm:
            s = max((diem(b, k) for b in bien for k in o["khoa"]), default=0)
            kc = float(np.hypot((o["la"] - tam[0]) * 111.0, (o["lo"] - tam[1]) * 107.0))
            if s >= 0.85 and (kc <= 3.0 or s == 1.0 and len(min(bien, key=len)) >= 7 and kc <= 6.0):   # bỏ ứng viên quá xa khu vực gợi ý
                uv.append(dict(ten=o["ten"], la=o["la"], lo=o["lo"], loai=o["loai"], diem=round(s, 2), km=round(kc, 2)))
        uv = sorted(uv, key=lambda x: (-x["diem"], x["km"]))[:8]
    du_an.append(dict(ma=r.ma_du_an, ten=r.ten_chuan_hoa, pho_bien=r.ten_pho_bien, bien_the=r.bien_the, so_tin=int(r.so_tin_luat_C or 0),
                      duong=r.duong_pho_bien, phuong=r.phuong_pho_bien, quan=r.quan_pho_bien, thay_doi=r.thay_doi, gan_giong=r.ten_gan_giong,
                      con=con, tam=[round(tam[0], 6), round(tam[1], 6)], co_duong=bool(dg), duong_hinh=dg, ung_vien=uv))
# ---------- mốc nhắc trong tin đăng (src/w4/cc_moc_tin.py; chỉ văn bản phần CV và tin bị loại trước khử trùng lặp, không đọc tin tập khóa) ----------
sys.path.insert(0, "src/w4")
import cc_moc_tin
MOC = cc_moc_tin.moc_cho_du_an(du_an, list(W.ten_moi_2025) + list(W.quan.unique()))
for d in du_an:
    m = MOC.get(d["ten"], dict(n_van_ban=0, moc=[], trich=[]))
    d["moc"], d["trich"], d["n_vb"] = m["moc"], m["trich"], m["n_van_ban"]
print(f"Mốc trong tin: {sum(bool(d['moc']) for d in du_an if d['con'])} dự án có ≥ 1 mốc; {sum(any(x['loai'] == 'giao lộ' for x in d['moc']) for d in du_an if d['con'])} có giao lộ")

# ---------- bản đồ cục bộ (không cần mạng): đường có tên, khối công trình, mặt nước, khu đất có tên, điểm có tên; chia ô 0,01° để trình duyệt chỉ giải mã ô đang xem ----------
import math
from collections import defaultdict
def enc(geom):                                                      # tọa độ ×1e5, mã hóa hiệu số (delta) cho gọn
    out, pa, po = [], 0, 0
    for p in geom:
        a, o = round(p["lat"] * 1e5), round(p["lon"] * 1e5); out += [a - pa, o - po]; pa, po = a, o
    return out
def dien_tich_m2(geom):
    la0 = math.radians(geom[0]["lat"]); xs = [p["lon"] * 111320 * math.cos(la0) for p in geom]; ys = [p["lat"] * 110540 for p in geom]
    return abs(sum(xs[i] * ys[i + 1] - xs[i + 1] * ys[i] for i in range(len(xs) - 1))) / 2
def so_hoa(v):
    m = re.match(r"\s*(\d+(?:[.,]\d+)?)", str(v)); return float(m.group(1).replace(",", ".")) if m else None
O = defaultdict(lambda: {"d": [], "k": []})
khoa_o = lambda la, lo: f"{math.floor(la / 0.01)}_{math.floor(lo / 0.01)}"
chi_muc = []                                                        # chỉ mục tìm kiếm: tên đường và tên công trình
duong_ten = defaultdict(list)
for f in ["data/external/osm/osm_named_highways_danang.json", "data/external/osm/osm_ref_only_highways_danang.json"]:
    for e in json.load(open(f, encoding="utf-8"))["elements"]:
        if "geometry" not in e: continue
        t = e.get("tags", {}); ten = t.get("name") or t.get("ref") or ""; b = e["bounds"]
        for i in range(math.floor(b["minlat"] / 0.01), math.floor(b["maxlat"] / 0.01) + 1):
            for j in range(math.floor(b["minlon"] / 0.01), math.floor(b["maxlon"] / 0.01) + 1):
                O[f"{i}_{j}"]["d"].append([ten, t.get("highway", ""), enc(e["geometry"])])
        if ten: duong_ten[ten].append(b)
for ten, bs in duong_ten.items():
    la0, lo0, la1, lo1 = min(b["minlat"] for b in bs), min(b["minlon"] for b in bs), max(b["maxlat"] for b in bs), max(b["maxlon"] for b in bs)
    chi_muc.append(dict(t=ten, l="đường", la=round((la0 + la1) / 2, 5), lo=round((lo0 + lo1) / 2, 5), b=[round(la0, 5), round(lo0, 5), round(la1, 5), round(lo1, 5)]))
n_cao = n_lon = 0
for e in json.load(open("data/external/osm/features/buildings.json", encoding="utf-8"))["elements"]:
    g = e.get("geometry"); t = e.get("tags", {})
    if not g or len(g) < 3: continue
    tang, cao, dt = so_hoa(t.get("building:levels", "")), so_hoa(t.get("height", "")), dien_tich_m2(g)
    co = 2 if ((tang or 0) >= 10 or (cao or 0) >= 30) else (1 if dt >= 1500 else 0)
    n_cao += co == 2; n_lon += co == 1
    b = e["bounds"]; la, lo = (b["minlat"] + b["maxlat"]) / 2, (b["minlon"] + b["maxlon"]) / 2
    ten = t.get("name") or t.get("name:vi") or ""
    O[khoa_o(la, lo)]["k"].append([co, ten, enc(g), int(tang or 0)])
    if ten: chi_muc.append(dict(t=ten, l="công trình", la=round(la, 5), lo=round(lo, 5), b=[round(b["minlat"], 5), round(b["minlon"], 5), round(b["maxlat"], 5), round(b["maxlon"], 5)]))
nuoc, khu, diem_ten = [], [], []
for e in json.load(open("data/external/osm/features/water.json", encoding="utf-8"))["elements"]:
    if e.get("geometry") and len(e["geometry"]) >= 3:
        b = e["bounds"]; nuoc.append([[round(b["minlat"], 4), round(b["minlon"], 4), round(b["maxlat"], 4), round(b["maxlon"], 4)], enc(e["geometry"])])
for e in json.load(open("data/external/osm/features/landuse.json", encoding="utf-8"))["elements"]:
    t = e.get("tags", {}); ten = t.get("name")
    if ten and e.get("geometry") and len(e["geometry"]) >= 3:
        b = e["bounds"]; khu.append([[round(b["minlat"], 4), round(b["minlon"], 4), round(b["maxlat"], 4), round(b["maxlon"], 4)], ten, enc(e["geometry"])])
        chi_muc.append(dict(t=ten, l="khu đất", la=round((b["minlat"] + b["maxlat"]) / 2, 5), lo=round((b["minlon"] + b["maxlon"]) / 2, 5),
                            b=[round(b["minlat"], 5), round(b["minlon"], 5), round(b["maxlat"], 5), round(b["maxlon"], 5)]))
for e in json.load(open("data/external/osm/features/pois.json", encoding="utf-8"))["elements"]:
    t = e.get("tags", {}); ten = t.get("name") or t.get("name:vi")
    if ten and "lat" in e:
        diem_ten.append([ten, round(e["lat"], 6), round(e["lon"], 6)])
        chi_muc.append(dict(t=ten, l="điểm", la=round(e["lat"], 5), lo=round(e["lon"], 5), b=None))
o_json = {k: json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in O.items()}
print(f"Bản đồ cục bộ: {len(o_json)} ô, {sum(map(len, o_json.values())) / 1e6:.1f} MB; khối cao tầng (≥ 10 tầng hoặc ≥ 30 m) {n_cao}, khối lớn (≥ 1.500 m²) {n_lon}; "
      f"mặt nước {len(nuoc)}, khu đất có tên {len(khu)}, điểm có tên {len(diem_ten)}; chỉ mục tìm kiếm {len(chi_muc):,} tên")
DATA = dict(cot=list(P.columns), dong=P.to_dict(orient="records"), du_an=du_an, phuong=wards,
            o=o_json, nuoc=nuoc, khu=khu, diem=diem_ten, chi_muc=chi_muc)
tpl = open("src/w4/cc_dinh_vi_mau.html", encoding="utf-8").read()
assert tpl.count("/*DATA*/null") == 1
out = tpl.replace("/*DATA*/null", json.dumps(DATA, ensure_ascii=False))
Path("src/w4/cc_dinh_vi.html").write_text(out, encoding="utf-8", newline="\n")
c = [d for d in du_an if d["con"]]
print(f"src/w4/cc_dinh_vi.html: {len(out) / 1e6:.2f} MB; {len(c)} dự án cần định vị; có đoạn đường gợi ý {sum(d['co_duong'] for d in c)}; "
      f"có ≥ 1 ứng viên OSM {sum(bool(d['ung_vien']) for d in c)}")

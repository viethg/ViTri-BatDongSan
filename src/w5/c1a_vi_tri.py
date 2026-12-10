# w5 Bước 1a (1): đặc trưng vị trí dự án (giao việc docs/giao_viec/20261204_w5_b1a.md; decision_log.md điểm 429).
# Không dùng giá. Mọi thứ chạy trong main().  Chạy: python src/w5/c1a_vi_tri.py
#   → results/w5/c1a_vi_tri_du_an.csv, results/w5/log_c1a_vi_tri.txt; cache/w5/osm_lop_vi_tri.parquet (lớp OSM, ngoài git)
import hashlib, json, re, sys, time, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely import wkb
from scipy.spatial.distance import pdist
from shapely.geometry import MultiPoint, Point
from pyproj import Transformer

TINH_DS = ["Hà Nội", "Hồ Chí Minh"]
KONTUR_TINH = {"Hà Nội": "Thành phố Hà Nội", "Hồ Chí Minh": "Thành phố Hồ Chí Minh"}
CRS_M = 32648
PBF = Path("data/external/osm_vin/vietnam-261128.osm.pbf")
KONTUR = Path("data/external/kontur/kontur_boundaries_VN_20230628.gpkg")
F_TD, MD5_TD = Path("results/w5/c0b_toa_do_du_an.csv"), "3772046aa4f2edcc93374dd6344e7dc3"
F_OSM, MD5_OSM = Path("cache/w5/osm_ten_hn_hcm.parquet"), "7c5ce7698cf163f032f2e601b9300fa5"
F_METRO = Path("data/external/osm_vin/metro.json")
F_LOP = Path("cache/w5/osm_lop_vi_tri.parquet")
F_OUT, F_LOG = Path("results/w5/c1a_vi_tri_du_an.csv"), Path("results/w5/log_c1a_vi_tri.txt")
TAM = {"Hà Nội": (21.0287, 105.8524), "Hồ Chí Minh": (10.7725, 106.6980)}
GA = {"Hà Nội": [["Cát Linh", "La Thành", "Thái Hà", "Láng", "Thượng Đình", "Vành Đai 3", "Phùng Khoang", "Văn Quán", "Hà Đông", "La Khê", "Văn Khê", "Yên Nghĩa"],
                 ["Nhổn", "Minh Khai", "Phú Diễn", "Cầu Diễn", "Lê Đức Thọ", "Đại học Quốc gia", "Chùa Hà", "Cầu Giấy"]],
      "Hồ Chí Minh": [["Bến Thành", "Nhà hát Thành phố", "Ba Son", "Công viên Văn Thánh", "Tân Cảng", "Thảo Điền", "An Phú", "Rạch Chiếc", "Phước Long",
                       "Bình Thái", "Thủ Đức", "Khu Công nghệ cao", "Đại học Quốc gia", "Bến xe Suối Tiên"]]}
LOG = None

def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

# ---------- chép nguyên src/w5/c0b_chuan_bi.py ----------
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
sq = lambda s: re.sub(r"^(Quận|Huyện|Thị xã|Thành phố)\s+", "", NFC(s))
POI = ("amenity", "shop", "tourism", "leisure")
def loai_the(t):
    o = []
    if "building" in t: o.append("building=" + t["building"])
    if t.get("landuse") == "residential": o.append("landuse=residential")
    if t.get("place") in ("neighbourhood", "quarter"): o.append("place=" + t["place"])
    for k in POI:
        if k in t: o.append(k + "=" + t[k])
    return ";".join(o)

# ---------- lớp đặc trưng ----------
def lop_cua(t, kieu):
    """kieu: 'diem' (node), 'vung' (area), 'duong' (way, dạng đường). Trả danh sách tên lớp."""
    o = []
    if kieu in ("diem", "vung"):
        if t.get("shop") == "mall": o.append("mall")
        if t.get("amenity") in ("school", "university"): o.append("truong")
        if t.get("amenity") == "hospital": o.append("benh_vien")
        if t.get("amenity") == "grave_yard" or t.get("landuse") == "cemetery": o.append("nghia_trang")
    if kieu == "vung":
        if t.get("natural") == "water" or "water" in t: o.append("mat_nuoc")
        if t.get("leisure") == "park": o.append("cong_vien")
        if t.get("landuse") == "landfill": o.append("bai_rac")
        if t.get("landuse") == "industrial": o.append("kcn")
    if kieu == "duong":
        if t.get("waterway") == "river": o.append("song")
        if t.get("railway") == "rail": o.append("duong_sat")
        if t.get("highway") == "motorway": o.append("cao_toc")
    return o

def trich_lop(bbs, khoa_ten):
    """Một lượt PBF: (a) diện tích các vùng có tên trong cache osm_ten (khóa (kieu, id)); (b) hình học các lớp đặc trưng."""
    import osmium
    fab = osmium.geom.WKBFactory()
    trong = lambda b: any(not (b[2] < x0 or b[0] > x1 or b[3] < y0 or b[1] > y1) for y0, x0, y1, x1 in bbs)   # b = (minx, miny, maxx, maxy)
    class H(osmium.SimpleHandler):
        def __init__(s):
            super().__init__(); s.L = []; s.A = {}; s.loi = Counter()
        def _them(s, lop, ten, g):
            if g is None or g.is_empty or not trong(g.bounds): return
            for l in lop: s.L.append((l, ten, g.wkb))
        def node(s, n):
            lop = lop_cua(n.tags, "diem")
            if lop and n.location.valid(): s._them(lop, n.tags.get("name", ""), Point(n.location.lon, n.location.lat))
        def way(s, w):
            lop = lop_cua(w.tags, "duong")
            if not lop: return
            try: g = wkb.loads(fab.create_linestring(w), hex=True)
            except Exception: s.loi["duong"] += 1; return
            s._them(lop, w.tags.get("name", ""), g)
        def area(s, a):
            t = a.tags
            k = ("way" if a.from_way() else "relation", a.orig_id())
            lop = lop_cua(t, "vung")
            can_dt = "name" in t and k in khoa_ten
            if not lop and not can_dt: return
            try: g = wkb.loads(fab.create_multipolygon(a), hex=True)
            except Exception: s.loi["vung"] += 1; return
            if can_dt: s.A[k] = g.wkb
            if lop: s._them(lop, t.get("name", ""), g)
    t0 = time.time(); h = H(); h.apply_file(str(PBF), locations=True, idx="flex_mem")
    say(f"  Đọc PBF xong ({time.time() - t0:.0f} s); lỗi dựng hình: {dict(h.loi)}")
    return h.L, h.A

def main():
    global LOG
    LOG = open(F_LOG, "w", encoding="utf-8")
    say(f"===== w5 Bước 1a (1): đặc trưng vị trí dự án ({time.strftime('%Y-%m-%d %H:%M')}); không dùng giá =====")
    for p, h in [(F_TD, MD5_TD), (F_OSM, MD5_OSM)]:
        m = md5(p); say(f"  đầu vào {p.as_posix()}: md5 {m} {'(khớp)' if m == h else '(LỆCH)'}"); assert m == h
    T = pd.read_csv(F_TD, encoding="utf-8-sig", keep_default_na=False, na_values=[""])
    T["mo_ho"] = T.mo_ho.astype(str).eq("True")
    to_m = Transformer.from_crs(4326, CRS_M, always_xy=True)
    tf = lambda g: shapely.transform(g, lambda xy: np.c_[to_m.transform(xy[:, 0], xy[:, 1])])

    # ---------- Kontur: quận (mét) + khung tỉnh (như c0b) ----------
    KB = gpd.read_file(KONTUR); rp = KB.geometry.representative_point()
    QUAN, BBS = {}, []
    for t in TINH_DS:
        poly = KB[(KB.admin_level == 4) & (KB.name == KONTUR_TINH[t])].geometry.iloc[0]
        a, b, c, d = poly.bounds; BBS.append((b - 0.01, a - 0.01, d + 0.01, c + 0.01))
        dq = KB[rp.within(poly) & (KB.admin_level == 7) & KB.name.notna()].copy(); dq["q"] = dq.name.map(sq)
        for q, g in zip(dq.q, dq.to_crs(CRS_M).geometry): QUAN[(t, q)] = g

    # ---------- tái tạo khớp tên OSM của c0b (chép logic), để biết đối tượng nào đã khớp ----------
    O = pd.read_parquet(F_OSM); O = O[O.ten_chuan != ""].reset_index(drop=True)
    O_m = gpd.GeoSeries(gpd.points_from_xy(O.lon, O.lat), crs=4326).to_crs(CRS_M)
    OX, OY = O_m.x.values, O_m.y.values
    TEN = {k: np.asarray(v) for k, v in O.groupby("ten_chuan").indices.items()}
    POST = defaultdict(set)
    for u in TEN:
        for w in set(u.split()): POST[w].add(u)
    def ung_vien(p):
        toks = p.split(); part = set()
        if len(toks) >= 2:
            sets = [POST.get(w) for w in toks]
            if all(sets):
                for u in set.intersection(*sorted(sets, key=len)):
                    if u != p and f" {p} " in f" {u} ": part.add(u)
        for i in range(len(toks)):
            for j in range(i + 2, len(toks) + 1):
                s = " ".join(toks[i:j])
                if s != p and s in TEN: part.add(s)
        return TEN.get(p, np.array([], dtype=int)), (np.concatenate([TEN[u] for u in sorted(part)]) if part else np.array([], dtype=int))
    KHOP = {}
    for t, a, q, ng in zip(T.tinh, T.du_an, T.quan_chinh, T.nguon_toa_do):
        poly = QUAN.get((t, q)); ex, pa = ung_vien(a); kq = None
        for muc, idx in [("osm_ten", ex), ("osm_mot_phan", pa)]:
            if len(idx) == 0: continue
            idx = np.unique(idx)
            if poly is None: continue
            ok = idx[shapely.distance(poly, O_m.values[idx]) <= 1000]
            if len(ok) == 0: continue
            xy = np.c_[OX[ok], OY[ok]]
            if len(ok) > 1:
                hull = MultiPoint([tuple(p) for p in np.unique(xy, axis=0)]).convex_hull
                cc = np.asarray(hull.exterior.coords if hull.geom_type == "Polygon" else hull.coords)
                spread = pdist(cc).max() if len(cc) > 1 else 0.0
            else: spread = 0.0
            kq = (muc, ok, spread <= 1000); break
        if kq and kq[2]: KHOP[(t, a)] = kq[1]
        if ng in ("osm_ten", "osm_mot_phan"):
            assert kq and kq[0] == ng and kq[2], f"tái tạo khớp lệch: {t} {a}"
            r = T[(T.tinh == t) & (T.du_an == a)].iloc[0]
            assert np.isclose(np.median(O.lat.values[kq[1]]), r.lat) and np.isclose(np.median(O.lon.values[kq[1]]), r.lon)
    say(f"  Tái tạo khớp OSM của c0b: {len(KHOP)} dự án; nguồn và tọa độ trùng c0b_toa_do_du_an.csv (assert đạt)")
    khoa_ten = {(k, i) for k, i in zip(O.osm_kieu, O.osm_id)}

    # ---------- lớp OSM ----------
    if F_LOP.exists():
        L = pd.read_parquet(F_LOP); say(f"  Dùng cache {F_LOP.as_posix()} (md5 {md5(F_LOP)})")
    else:
        say("  Trích lớp từ PBF (một lượt): vùng có tên đã khớp (lấy diện tích) + lớp đặc trưng")
        lop, A = trich_lop(BBS, khoa_ten)
        L = pd.DataFrame(lop, columns=["lop", "ten", "wkb"])
        Adf = pd.DataFrame([(k[0], k[1], g) for k, g in A.items()], columns=["lop", "ten", "wkb"]); Adf["lop"] = "_vung_ten:" + Adf.lop; Adf["ten"] = Adf.ten.astype(str)
        L = pd.concat([L, Adf], ignore_index=True)
        L.to_parquet(F_LOP, index=False); say(f"  Ghi {F_LOP.as_posix()} (md5 {md5(F_LOP)})")
    G = tf(shapely.from_wkb(L.wkb.values)); L["dt_m2"] = shapely.area(G)
    say("  Số đối tượng theo lớp (trước ngưỡng diện tích): " + "; ".join(f"{k} {v:,}" for k, v in L.lop.str.split(":").str[0].value_counts().items()))

    # diện tích vùng khớp (lớn nhất trong các đối tượng đã khớp; điểm / way hở = 0)
    VT = L[L.lop.str.startswith("_vung_ten:")]
    DT = {(k.split(":")[1], int(i)): a for k, i, a in zip(VT.lop, VT.ten, VT.dt_m2)}
    dt_khop = {}
    for (t, a), ok in KHOP.items():
        dt_khop[(t, a)] = max(DT.get((O.osm_kieu.values[i], int(O.osm_id.values[i])), 0.0) for i in ok) / 1e6
    thieu_dt = sum(1 for ok in KHOP.values() for i in ok if O.osm_kieu.values[i] != "node" and (O.osm_kieu.values[i], int(O.osm_id.values[i])) not in DT)
    say(f"  Đối tượng khớp là way/relation mà không dựng được vùng (diện tích tính 0): {thieu_dt}")

    # ---------- ga metro ----------
    M = json.load(open(F_METRO, encoding="utf-8"))["elements"]
    gm = []
    for e in M:
        t = e.get("tags", {}); la = e.get("lat", e.get("center", {}).get("lat")); lo = e.get("lon", e.get("center", {}).get("lon"))
        if la is None and "geometry" in e: la = np.mean([p["lat"] for p in e["geometry"]]); lo = np.mean([p["lon"] for p in e["geometry"]])
        if t.get("name") and la is not None: gm.append((NFC(t["name"]).lower(), float(la), float(lo)))
    hav = lambda a, b, c, d: 2 * 6371000 * np.arcsin(np.sqrt(np.sin(np.radians(c - a) / 2) ** 2 + np.cos(np.radians(a)) * np.cos(np.radians(c)) * np.sin(np.radians(d - b) / 2) ** 2))
    GA_TD, thieu_ga = {}, []
    for t, tuyen in GA.items():
        cand = {}
        for ds in tuyen:
            for n in ds:
                c = [(la, lo) for nm, la, lo in gm if nm == NFC(n).lower() and ((la > 15) == (t == "Hà Nội"))]
                if not c: thieu_ga.append((t, n))
                cand[n] = c
        for ds in tuyen:
            for i, n in enumerate(ds):
                c = cand[n]
                if len(c) <= 1:
                    if c: GA_TD[(t, n)] = c[0]
                    continue
                ke = [m for m in (ds[i - 1] if i > 0 else None, ds[i + 1] if i + 1 < len(ds) else None) if m and cand.get(m)]
                d = [min(hav(la, lo, la2, lo2) for m in ke for la2, lo2 in cand[m]) for la, lo in c]
                GA_TD[(t, n)] = c[int(np.argmin(d))]
                say(f"  Ga trùng tên {t} '{n}': {len(c)} điểm " + "; ".join(f"({la:.5f}, {lo:.5f}) cách ga kề gần nhất {x:.0f} m" for (la, lo), x in zip(c, d)) + f" → giữ ({GA_TD[(t, n)][0]:.5f}, {GA_TD[(t, n)][1]:.5f})")
    say(f"  Ga dùng: Hà Nội {sum(1 for k in GA_TD if k[0] == 'Hà Nội')}, TP. HCM {sum(1 for k in GA_TD if k[0] == 'Hồ Chí Minh')}; ga thiếu trong metro.json: {thieu_ga or 'không'}")

    # ---------- tính đặc trưng ----------
    T["kc_tt_km"] = [hav(la, lo, *TAM[t]) / 1000 for t, la, lo in zip(T.tinh, T.lat, T.lon)]
    T["dien_tich_vung_khop_km2"] = [dt_khop.get((t, a), np.nan) if n in ("osm_ten", "osm_mot_phan") else np.nan for t, a, n in zip(T.tinh, T.du_an, T.nguon_toa_do)]
    T["toa_do_chinh_xac"] = (T.nguon_toa_do.isin(["osm_ten", "osm_mot_phan"]) & (T.dien_tich_vung_khop_km2 <= 0.5)).astype(int)
    P = tf(shapely.points(T.lon.values, T.lat.values))
    def kc_lop(lops, dt_min=0.0):
        m = L.lop.isin(lops) & (L.dt_m2 >= dt_min) if dt_min else L.lop.isin(lops)
        g = G[m.values]
        if len(g) == 0: return np.full(len(T), np.inf)
        tree = shapely.STRtree(g); (ip, _), d = tree.query_nearest(P, return_distance=True, all_matches=False)
        o = np.full(len(T), np.inf); o[ip] = d
        return o
    gx = tf(shapely.points([v[1] for v in GA_TD.values()], [v[0] for v in GA_TD.values()]))
    ga_ten = list(GA_TD)
    tree = shapely.STRtree(gx); (ip, ig), d = tree.query_nearest(P, return_distance=True, all_matches=False)
    kd = np.full(len(T), np.inf); kd[ip] = d; gi = np.zeros(len(T), int); gi[ip] = ig
    T["kc_metro_m"] = kd; T["ga_gan_nhat"] = [ga_ten[j][1] for j in gi]
    T["metro_800m"] = (T.kc_metro_m <= 800).astype(int)
    T["kc_mat_nuoc_m"] = kc_lop(["mat_nuoc"], 50_000); T["kc_song_m"] = kc_lop(["song"]); T["kc_cong_vien_m"] = kc_lop(["cong_vien"], 50_000)
    T["kc_nuoc_cv_m"] = T[["kc_mat_nuoc_m", "kc_song_m", "kc_cong_vien_m"]].min(axis=1); T["nuoc_cv_500m"] = (T.kc_nuoc_cv_m <= 500).astype(int)
    T["kc_mall_m"] = kc_lop(["mall"]); T["kc_truong_m"] = kc_lop(["truong"]); T["kc_benh_vien_m"] = kc_lop(["benh_vien"])
    T["mall_1km"] = (T.kc_mall_m <= 1000).astype(int); T["truong_1km"] = (T.kc_truong_m <= 1000).astype(int)
    T["tien_ich_1km"] = (T.mall_1km | T.truong_1km).astype(int); T["benh_vien_1km"] = (T.kc_benh_vien_m <= 1000).astype(int)
    T["kc_nghia_trang_m"] = kc_lop(["nghia_trang"]); T["kc_bai_rac_m"] = kc_lop(["bai_rac"]); T["kc_kcn_m"] = kc_lop(["kcn"], 50_000)
    T["nghia_trang_500m"] = (T.kc_nghia_trang_m <= 500).astype(int); T["bai_rac_500m"] = (T.kc_bai_rac_m <= 500).astype(int); T["kcn_500m"] = (T.kc_kcn_m <= 500).astype(int)
    T["kho_chiu_500m"] = (T.nghia_trang_500m | T.bai_rac_500m | T.kcn_500m).astype(int)
    T["kc_duong_sat_m"] = kc_lop(["duong_sat"]); T["kc_cao_toc_m"] = kc_lop(["cao_toc"])
    T["duong_sat_500m"] = (T.kc_duong_sat_m <= 500).astype(int); T["cao_toc_500m"] = (T.kc_cao_toc_m <= 500).astype(int)
    say("  Ngưỡng diện tích ≥ 5 ha cho mặt nước, công viên, khu công nghiệp: " +
        "; ".join(f"{l} {int(((L.lop == l) & (L.dt_m2 >= 50_000)).sum()):,}/{int((L.lop == l).sum()):,}" for l in ["mat_nuoc", "cong_vien", "kcn"]))
    cot = ["du_an", "tinh", "so_tin", "quan_chinh", "phuong_chinh", "lat", "lon", "nguon_toa_do", "kc_tt_km", "dien_tich_vung_khop_km2", "toa_do_chinh_xac",
           "kc_metro_m", "ga_gan_nhat", "metro_800m", "kc_mat_nuoc_m", "kc_song_m", "kc_cong_vien_m", "kc_nuoc_cv_m", "nuoc_cv_500m",
           "kc_mall_m", "mall_1km", "kc_truong_m", "truong_1km", "tien_ich_1km", "kc_benh_vien_m", "benh_vien_1km",
           "kc_nghia_trang_m", "nghia_trang_500m", "kc_bai_rac_m", "bai_rac_500m", "kc_kcn_m", "kcn_500m", "kho_chiu_500m",
           "kc_duong_sat_m", "duong_sat_500m", "kc_cao_toc_m", "cao_toc_500m"]
    for c in [c for c in cot if c.startswith("kc_") and c.endswith("_m")]: T[c] = T[c].round(1)
    T["kc_tt_km"] = T.kc_tt_km.round(3); T["dien_tich_vung_khop_km2"] = T.dien_tich_vung_khop_km2.round(4)
    T[cot].to_csv(F_OUT, index=False, encoding="utf-8-sig")

    # ---------- báo phủ ----------
    say("\n--- Phủ đặc trưng (dự án / số tin toàn bộ, theo toa_do_chinh_xac) ---")
    for t in TINH_DS:
        x = T[T.tinh == t]
        say(f"  {t}: {len(x):,} dự án; toa_do_chinh_xac = 1: {int(x.toa_do_chinh_xac.sum()):,} dự án ({x.so_tin[x.toa_do_chinh_xac == 1].sum():,} tin); "
            f"khớp OSM nhưng vùng > 0,5 km²: {int((x.nguon_toa_do.isin(['osm_ten', 'osm_mot_phan']) & (x.dien_tich_vung_khop_km2 > 0.5)).sum())} dự án")
        say(f"    kc_tt_km: trung vị {x.kc_tt_km.median():.1f}, ≤ 15 km {int((x.kc_tt_km <= 15).sum())} dự án, > 15 km {int((x.kc_tt_km > 15).sum())}")
        for v in ["metro_800m", "nuoc_cv_500m", "tien_ich_1km", "mall_1km", "truong_1km", "benh_vien_1km", "kho_chiu_500m",
                  "nghia_trang_500m", "bai_rac_500m", "kcn_500m", "duong_sat_500m", "cao_toc_500m"]:
            parts = []
            for c in [1, 0]:
                y = x[(x.toa_do_chinh_xac == c) & (x[v] == 1)]
                parts.append(f"chính xác={c}: {len(y):,} dự án, {y.so_tin.sum():,} tin")
            say(f"    {v:17s} = 1 | " + " | ".join(parts))
    say(f"\n  Ghi {F_OUT.as_posix()} ({len(T):,} dòng), md5 {md5(F_OUT)}")
    LOG.close()

if __name__ == "__main__":
    main()

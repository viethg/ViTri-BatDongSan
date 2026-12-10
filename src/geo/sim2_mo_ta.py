# geo_sim Việc 2: đối chiếu "gần chợ / trường / kênh-mương / biển-sông" trong mô tả tin rao (đã che số) với OSM, bộ thứ nhất (Đà Nẵng).
# Chỉ mô tả (điểm 496). Chỉ tin tap == "cv" (không đụng tập kiểm tra cuối). Khoảng cách = nhỏ nhất từ các điểm lấy mẫu của đơn vị
# (data/interim/unit_points_p1.gpkg); tin không có điểm đơn vị (chỉ tới phường) bị loại. Không in dữ liệu từng tin.
# Tỉ lệ "tin nói gần mà OSM không có trong ngưỡng" = MỨC TRẦN của phần OSM bỏ sót (gộp OSM thiếu, tin nói quá, sai số vị trí cấp đơn vị).
# Mốc: xáo cờ "nói gần" giữa các tin cùng quận (500 lần); KTC bootstrap 1.000 lần theo đơn vị cho hiệu (thật − kỳ vọng khi xáo).
# Chạy: python src/geo/sim2_mo_ta.py → results/geo/sim2_bang.csv, sim2_mau_regex.csv (chỉ đếm), sim2_log.txt
import sys, re, json, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from eval_lib import load_p1, ROOT
from w6_gop_lib import lay_che
import r_lib

log = r_lib.Log("results/geo/sim2_log.txt")
t0 = time.time()
log(f"\n===== sim2 mô tả và OSM (Đà Nẵng) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
UTM = 32649
SEED = 42

# ---------------- tin ----------------
b = load_p1()
n0 = len(b)
b = b[b.tap == "cv"].reset_index(drop=True)
log(f"Tin: {n0:,} → {len(b):,} (bỏ {n0 - len(b):,} tin tập kiểm tra cuối)")
goc = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["id", "name", "description"])
goc = goc.set_index("id").loc[b.id.values]
che = lay_che()
s = lambda x: "" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x)
txt = [che(s(a) + " . " + s(m)).lower() for a, m in zip(goc.name.values, goc.description.values)]
log(f"Che số xong ({time.time() - t0:.0f} s)")

pts = gpd.read_file(ROOT / "data/interim/unit_points_p1.gpkg").to_crs(UTM)
co_dv = b.unit_id.isin(set(pts.unit_id)).values
log(f"Tin có điểm đơn vị: {co_dv.sum():,}; bị loại (chỉ định vị tới phường hoặc không có điểm): {(~co_dv).sum():,}")
b = b[co_dv].reset_index(drop=True); txt = [t for t, k in zip(txt, co_dv) if k]

# ---------------- regex ----------------
GAN = r"(?:gần|sát|cạnh|kề|giáp|đối diện|vài bước|bước chân)"
KW = {
    "cho": r"\bchợ\b",
    "truong": r"(?<!thị )(?<!môi )(?<!quảng )(?<!hiện )(?<!chiến )(?<!lập )\btrường\b(?!\s+(?:sa|chinh|sơn|thi|xuân|an)\b)",
    "kenh_muong": r"\b(?:kênh|mương|cống|rạch)\b(?!\s+hiến)",
    "bien": r"\bbiển\b(?!\s+(?:hiệu|số|quảng|báo|tên))",
    "song": r"\bsông\b",
}
RX = {k: re.compile(GAN + r"[^.!?;\n]{0,60}?" + v) for k, v in KW.items()}
C = pd.DataFrame({k: [bool(r.search(t)) for t in txt] for k, r in RX.items()})
C["bien_song"] = C.bien | C.song
log("Số tin nói gần (trên " + f"{len(C):,}): " + ", ".join(f"{k} {int(C[k].sum()):,} ({C[k].mean():.1%})" for k in C.columns))
# Từ khóa xuất hiện mà không có từ chỉ gần (để biết regex bắt được bao nhiêu phần)
KC = pd.DataFrame({k: [bool(re.search(v, t)) for t in txt] for k, v in KW.items()})
pd.DataFrame({"loai": list(KW), "co_tu_khoa": [int(KC[k].sum()) for k in KW], "noi_gan": [int(C[k].sum()) for k in KW]}).to_csv(
    "results/geo/sim2_mau_regex.csv", index=False, encoding="utf-8-sig")

# ---------------- OSM Đà Nẵng ----------------
FD = ROOT / "data/external/osm/features"
rows = []
for e in json.load(open(FD / "pois.json", encoding="utf-8"))["elements"]:
    c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
    if c:
        rows.append({"lat": c["lat"], "lon": c["lon"], **e.get("tags", {})})
poi = pd.DataFrame(rows)
pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
poi["x"], poi["y"] = pxy.x.values, pxy.y.values
col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
am, sh = col("amenity"), col("shop")
water = json.load(open(FD / "water.json", encoding="utf-8"))["elements"]


def lines(pred):
    out = [LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in water if pred(e.get("tags", {})) and len(e.get("geometry", [])) >= 2]
    return gpd.GeoSeries(out, crs=4326).to_crs(UTM).values


OSM = {
    "cho": ("diem", poi.loc[am.eq("marketplace"), ["x", "y"]].values),
    "cho_rong": ("diem", poi.loc[am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]), ["x", "y"]].values),
    "truong": ("diem", poi.loc[am.isin(["school", "kindergarten", "university", "college"]), ["x", "y"]].values),
    "kenh_muong": ("duong", lines(lambda t: t.get("waterway") in ("canal", "ditch", "drain", "stream"))),
    "bien": ("duong", lines(lambda t: t.get("natural") == "coastline")),
    "song": ("duong", lines(lambda t: t.get("waterway") == "river")),
}
log("Đối tượng OSM: " + ", ".join(f"{k} {len(v[1]):,}" for k, v in OSM.items()))
PXY = np.c_[pts.geometry.x, pts.geometry.y]
KCD = pd.DataFrame({"unit_id": pts.unit_id.values})
for k, (kieu, g) in OSM.items():
    if kieu == "diem":
        KCD[k] = cKDTree(g).query(PXY)[0]
    else:
        (ip, _), dd = shapely.STRtree(g).query_nearest(shapely.points(PXY), return_distance=True, all_matches=False)
        v = np.full(len(PXY), np.nan); v[ip] = dd; KCD[k] = v
KDV = KCD.groupby("unit_id").min()
KDV["bien_song"] = KDV[["bien", "song"]].min(1)
D = KDV.reindex(b.unit_id.values).reset_index(drop=True)
assert not D.isna().any().any()

# ---------------- chỉ số ----------------
quan = pd.factorize(b.quan.values)[0]; nq = quan.max() + 1
cl, uni = pd.factorize(b.unit_id.values); K = len(uni)
Wt = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(np.float64)[:, cl]   # 1000 × n
rng = np.random.default_rng(SEED)
CAP = [("cho", "cho", 500), ("cho", "cho_rong", 500), ("truong", "truong", 500), ("kenh_muong", "kenh_muong", 500),
       ("bien_song", "bien_song", 500), ("bien_song", "bien_song", 1000), ("bien", "bien", 500), ("bien", "bien", 1000),
       ("song", "song", 500), ("song", "song", 1000)]


def ky_vong_xao(Wm, c, far):
    """Kỳ vọng tỉ lệ 'xa' khi xáo cờ c giữa các tin cùng quận, với trọng số Wm (B × n): Σ_q n_claim_q · frac_far_q / n_claim."""
    out = []
    for Wr in Wm:
        nc = np.bincount(quan, Wr * c, nq); nall = np.bincount(quan, Wr, nq); nf = np.bincount(quan, Wr * far, nq)
        fr = np.divide(nf, nall, out=np.zeros(nq), where=nall > 0)
        out.append((nc * fr).sum() / nc.sum())
    return np.array(out)


out = []
for loai, osm, T in CAP:
    c = C[loai].values.astype(float); far = (D[osm].values > T).astype(float); gan_osm = (D[osm].values <= min(T, 200 if T == 500 else T)).astype(float)
    that = (c * far).sum() / c.sum()
    xao = ky_vong_xao([np.ones(len(c))], c, far)[0]
    # 500 lần xáo thật trong quận (khoảng 95%)
    perm = []
    for _ in range(500):
        cp = c.copy()
        for q in range(nq):
            i = np.where(quan == q)[0]; cp[i] = cp[i[rng.permutation(len(i))]]
        perm.append((cp * far).sum() / cp.sum())
    perm = np.array(perm)
    bt_that = (Wt @ (c * far)) / (Wt @ c)
    bt_xao = ky_vong_xao(Wt, c, far)
    h = bt_that - bt_xao
    # ngược lại: OSM có trong 200 m (ngưỡng 1 km: trong 1 km) mà tin không nhắc; mốc: tỉ lệ không nhắc trong cùng quận
    nguoc = ((1 - c) * gan_osm).sum() / gan_osm.sum() if gan_osm.sum() else np.nan
    nguoc_xao = ky_vong_xao([np.ones(len(c))], gan_osm, 1 - c)[0] if gan_osm.sum() else np.nan
    out.append(dict(loai=loai, osm=osm, nguong_m=T, n_tin=len(c), n_noi_gan=int(c.sum()), n_don_vi_noi_gan=int(pd.Series(cl[c > 0]).nunique()),
                    ti_le_khong_khop=that * 100, xao_quan=xao * 100, xao_quan_lo=np.percentile(perm, 2.5) * 100, xao_quan_hi=np.percentile(perm, 97.5) * 100,
                    xao_toan_bo=far.mean() * 100, hieu=(that - xao) * 100, hieu_lo=np.percentile(h, 2.5) * 100, hieu_hi=np.percentile(h, 97.5) * 100,
                    kc_trung_vi_noi_gan_m=np.median(D[osm].values[c > 0]), kc_trung_vi_khong_noi_m=np.median(D[osm].values[c == 0]),
                    nguong_nguoc_m=200 if T == 500 else T, n_osm_gan=int(gan_osm.sum()), ti_le_osm_gan_ma_khong_nhac=nguoc * 100, nguoc_xao_quan=nguoc_xao * 100))
R = pd.DataFrame(out)
R.to_csv("results/geo/sim2_bang.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
log(R.round(2).to_string(index=False))
log(f"sim2 xong ({time.time() - t0:.0f} s)")

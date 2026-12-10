# geo_sim2 B: trong các tin "nói gần chợ" (regex của geo_sim, src/geo/sim2_mo_ta.py), nơi OSM không có chợ trong 500 m có sai số lớn hơn không?
# Chỉ mô tả (decision_log điểm 499). Đà Nẵng, tin phần CV có điểm đơn vị. Sai số: OOF L3 ở S1 của geo_n (results/geo/a_oof/a0_L3__S1.parquet).
# So |sai số %| trung vị giữa nhóm "OSM không có trong ngưỡng" và "có", trong cùng quận; hiệu theo quận rồi trung bình có trọng số số tin
# (chỉ quận có ≥ 20 tin mỗi nhóm). Bootstrap 1.000 lần theo đơn vị (multinomial, seed 42). Tham khảo: trường (500 m), biển/sông (1 km).
# Chạy: python src/geo/sb2_cho.py → results/geo/sb_b_bang.csv, sb2_log.txt
import sys, re, json, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from eval_lib import load_p1, ROOT
from w6_gop_lib import lay_che
import r_lib

log = r_lib.Log("results/geo/sb2_log.txt")
t0 = time.time()
log(f"\n===== sb2 chợ thiếu và sai số (Đà Nẵng) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
UTM, SEED, NMIN = 32649, 42, 20

b = load_p1()
b = b[b.tap == "cv"].reset_index(drop=True)
goc = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["id", "name", "description"]).set_index("id").loc[b.id.values]
che = lay_che()
s = lambda x: "" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x)
txt = [che(s(a) + " . " + s(m)).lower() for a, m in zip(goc.name.values, goc.description.values)]
pts = gpd.read_file(ROOT / "data/interim/unit_points_p1.gpkg").to_crs(UTM)
co_dv = b.unit_id.isin(set(pts.unit_id)).values
oof = pd.read_parquet(ROOT / "results/geo/a_oof/a0_L3__S1.parquet").set_index("scope_row").loc[b.scope_row.values]
assert np.abs(oof.y.values - b.y.values).max() < 1e-9
ape_all = np.abs(np.exp(oof.pred.values - b.y.values) - 1) * 100
b = b[co_dv].reset_index(drop=True); txt = [t for t, k in zip(txt, co_dv) if k]; ape = ape_all[co_dv]
log(f"Tin phần CV có điểm đơn vị: {len(b):,} (như geo_sim Việc 2: 37.002); MdAPE L3 S1 trên tập này {np.median(ape):.2f}%")

# regex: chép nguyên từ sim2_mo_ta.py
GAN = r"(?:gần|sát|cạnh|kề|giáp|đối diện|vài bước|bước chân)"
KW = {"cho": r"\bchợ\b",
      "truong": r"(?<!thị )(?<!môi )(?<!quảng )(?<!hiện )(?<!chiến )(?<!lập )\btrường\b(?!\s+(?:sa|chinh|sơn|thi|xuân|an)\b)",
      "bien": r"\bbiển\b(?!\s+(?:hiệu|số|quảng|báo|tên))", "song": r"\bsông\b"}
RX = {k: re.compile(GAN + r"[^.!?;\n]{0,60}?" + v) for k, v in KW.items()}
C = pd.DataFrame({k: [bool(r.search(t)) for t in txt] for k, r in RX.items()})
C["bien_song"] = C.bien | C.song

FD = ROOT / "data/external/osm/features"
rows = []
for e in json.load(open(FD / "pois.json", encoding="utf-8"))["elements"]:
    c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
    if c:
        rows.append({"lat": c["lat"], "lon": c["lon"], **e.get("tags", {})})
poi = pd.DataFrame(rows)
pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
poi["x"], poi["y"] = pxy.x.values, pxy.y.values
am = poi["amenity"] if "amenity" in poi else pd.Series(np.nan, index=poi.index)
water = json.load(open(FD / "water.json", encoding="utf-8"))["elements"]
lines = lambda pred: gpd.GeoSeries([LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in water
                                    if pred(e.get("tags", {})) and len(e.get("geometry", [])) >= 2], crs=4326).to_crs(UTM).values
PXY = np.c_[pts.geometry.x, pts.geometry.y]
KCD = pd.DataFrame({"unit_id": pts.unit_id.values})
KCD["cho"] = cKDTree(poi.loc[am.eq("marketplace"), ["x", "y"]].values).query(PXY)[0]
KCD["truong"] = cKDTree(poi.loc[am.isin(["school", "kindergarten", "university", "college"]), ["x", "y"]].values).query(PXY)[0]
for k, g in [("bien", lines(lambda t: t.get("natural") == "coastline")), ("song", lines(lambda t: t.get("waterway") == "river"))]:
    (ip, _), dd = shapely.STRtree(g).query_nearest(shapely.points(PXY), return_distance=True, all_matches=False)
    v = np.full(len(PXY), np.nan); v[ip] = dd; KCD[k] = v
KDV = KCD.groupby("unit_id").min(); KDV["bien_song"] = KDV[["bien", "song"]].min(axis=1)
D = KDV.reindex(b.unit_id.values).reset_index(drop=True)
# đối chiếu số tin nói gần với geo_sim
ref = pd.read_csv("results/geo/sim2_bang.csv", encoding="utf-8-sig").drop_duplicates("loai").set_index("loai").n_noi_gan
for k in ["cho", "truong", "bien_song"]:
    assert int(C[k].sum()) == int(ref[k]), k
log("Số tin nói gần khớp geo_sim: " + ", ".join(f"{k} {int(C[k].sum()):,}" for k in ["cho", "truong", "bien_song"]))

quan = b.quan.values
cl, uni = pd.factorize(b.unit_id.values); K = len(uni)
Wt = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(np.float64)


def wmed(v, w):
    o = np.argsort(v); cw = np.cumsum(w[o])
    return v[o][np.searchsorted(cw, cw[-1] / 2)] if cw[-1] > 0 else np.nan


def hieu_quan(m, far, w):
    """Trung bình có trọng số (số tin) của [trung vị APE nhóm xa − nhóm gần] theo quận. m: tin nói gần; w: trọng số tin."""
    tong, ws, chi_tiet = 0.0, 0.0, []
    for q in QUAN_OK:
        a = m & (quan == q) & far; c = m & (quan == q) & ~far
        wa, wc = w[a].sum(), w[c].sum()
        if wa == 0 or wc == 0:
            continue
        d = wmed(ape[a], w[a]) - wmed(ape[c], w[c])
        tong += d * (wa + wc); ws += wa + wc; chi_tiet.append((q, d))
    return tong / ws, chi_tiet


out = []
for loai, osm, T in [("cho", "cho", 500), ("truong", "truong", 500), ("bien_song", "bien_song", 1000)]:
    m = C[loai].values; far = D[osm].values > T
    nq = pd.DataFrame({"q": quan[m], "far": far[m]}).groupby("q").far.agg(["sum", "count"])
    nq["gan"] = nq["count"] - nq["sum"]
    QUAN_OK = list(nq[(nq["sum"] >= NMIN) & (nq["gan"] >= NMIN)].index)
    one = np.ones(len(b))
    h, ct = hieu_quan(m, far, one)
    bs = np.array([hieu_quan(m, far, Wt[i][cl])[0] for i in range(len(Wt))])
    tho = np.median(ape[m & far]) - np.median(ape[m & ~far])
    mq = np.isin(quan, QUAN_OK)
    out.append(dict(loai=loai, nguong_m=T, n_noi_gan=int(m.sum()), n_khong_co=int((m & far).sum()), n_co=int((m & ~far).sum()),
                    so_quan_dung=len(QUAN_OK), n_trong_quan_dung=int((m & mq).sum()),
                    MdAPE_khong_co=np.median(ape[m & far]), MdAPE_co=np.median(ape[m & ~far]), hieu_tho=tho,
                    hieu_trong_quan=h, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5),
                    theo_quan="; ".join(f"{q}: {d:+.2f}" for q, d in ct)))
# Tham khảo (tab code tự thêm sau khi thấy số, không thuộc luật 499): bỏ quận Hòa Vang (huyện ngoại thành, hiệu theo quận rất lớn)
for loai, osm, T in [("cho", "cho", 500)]:
    m = C[loai].values & (quan != "Hòa Vang"); far = D[osm].values > T
    nq = pd.DataFrame({"q": quan[m], "far": far[m]}).groupby("q").far.agg(["sum", "count"]); nq["gan"] = nq["count"] - nq["sum"]
    QUAN_OK = list(nq[(nq["sum"] >= NMIN) & (nq["gan"] >= NMIN)].index)
    h, ct = hieu_quan(m, far, np.ones(len(b)))
    bs = np.array([hieu_quan(m, far, Wt[i][cl])[0] for i in range(len(Wt))])
    out.append(dict(loai="cho_bo_hoa_vang (tham khảo)", nguong_m=T, n_noi_gan=int(m.sum()), n_khong_co=int((m & far).sum()), n_co=int((m & ~far).sum()),
                    so_quan_dung=len(QUAN_OK), n_trong_quan_dung=int((m & np.isin(quan, QUAN_OK)).sum()),
                    MdAPE_khong_co=np.median(ape[m & far]), MdAPE_co=np.median(ape[m & ~far]), hieu_tho=np.median(ape[m & far]) - np.median(ape[m & ~far]),
                    hieu_trong_quan=h, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), theo_quan="; ".join(f"{q}: {d:+.2f}" for q, d in ct)))
R = pd.DataFrame(out)
R.to_csv("results/geo/sb_b_bang.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
log(R.drop(columns=["theo_quan"]).round(2).to_string(index=False))
for _, r in R.iterrows():
    log(f"  {r.loai} theo quận: {r.theo_quan}")
log(f"sb2 xong ({time.time() - t0:.0f} s)")

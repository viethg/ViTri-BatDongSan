# T6 (sổ việc tuần 3): đặc trưng OSM ở nhiều bán kính. Khai báo: decision_log.md điểm 123–131 (commit 7a9f93e).
# Chế độ:
#   buoc0 : tính đặc trưng OSM ở bán kính {250, 500, 1000, 2000} m bằng code CHÉP từ src/w2/p1_osm_features.py (định nghĩa nhóm, cách đếm,
#           gộp điểm → đơn vị, mức phường, tin chỉ biết phường). Kiểm 29 cột cũ khớp data/interim/osm_features_unit_p1.parquet và
#           data/interim/listing_osm_features_p1.parquet (≤ 1e-9). Lưu 39 cột mới mức tin: data/interim/osm_ban_kinh_p1.parquet. (điểm dừng 1)
#   chay  : (v6 + 39 cột) − v6, tham số v6_thu_24 không tinh chỉnh; nếu qua 7.2(a) thì chạy hai phép mô tả có điều kiện. (điểm dừng 2)
# Không tải dữ liệu mới. Chạy từ thư mục gốc: PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w3/t6_osm_ban_kinh.py <chế độ>
import sys, json, time, unicodedata
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Polygon
from eval_lib import git_commit, ROOT

MODE = sys.argv[1]
OUT = ROOT / "results/w3"
LOG = open(OUT / "log_t6_osm.txt", "a", encoding="utf-8")
FEAT_OUT = ROOT / "data/interim/osm_ban_kinh_p1.parquet"
UTM = 32649
FD = str(ROOT / "data/external/osm/features") + "/"
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
load = lambda n: json.load(open(FD + n + ".json", encoding="utf-8"))["elements"]
NHOM9 = ["giao_duc", "y_te", "cho_sieu_thi", "an_uong", "tai_chinh", "du_lich", "giai_tri", "ton_giao", "cua_hang"]
LU_NAMES = ["dan_cu", "thuong_mai", "cong_nghiep", "xanh"]
# 39 cột mới (điểm 124) và 29 cột cũ có bán kính dùng để kiểm (điểm 125, đính chính ở điểm 140)
MOI = ([f"n_{g}_{r}m" for g in NHOM9 for r in (250, 2000)] + [f"n_poi_{r}m" for r in (250, 1000, 2000)]
       + [f"dai_duong_{r}m_km" for r in (1000, 2000)]
       + [f"{c}_{r}m" for r in (1000, 2000) for c in ("n_cong_trinh", "ti_le_phu_cong_trinh")]
       + [f"ti_le_dat_{n}_{r}m" for n in LU_NAMES for r in (250, 1000, 2000)])
CU = ([f"n_{g}_{r}m" for g in NHOM9 for r in (500, 1000)] + ["n_poi_500m"] + [f"dai_duong_{r}m_km" for r in (250, 500)]
      + [f"{c}_{r}m" for r in (250, 500) for c in ("n_cong_trinh", "ti_le_phu_cong_trinh")] + [f"ti_le_dat_{n}_500m" for n in LU_NAMES])
assert len(MOI) == 39 and len(CU) == 29 and not set(MOI) & set(CU)
MOI_250 = [c for c in MOI if c.endswith("_250m")]
MOI_XA = [c for c in MOI if c not in MOI_250]
assert len(MOI_250) == 14 and len(MOI_XA) == 25


def say(s=""):
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


say(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} | T6 chế độ {MODE} | commit {git_commit()} =====")

if MODE == "buoc0":
    t00 = time.time()
    pts = gpd.read_file(ROOT / "data/interim/unit_points_p1.gpkg").to_crs(UTM).reset_index(drop=True)
    units = gpd.read_file(ROOT / "data/interim/units_geom_p1.gpkg").to_crs(UTM)
    XY = np.c_[pts.geometry.x, pts.geometry.y]
    P = shapely.points(XY)
    F = pd.DataFrame({"unit_id": pts.unit_id})
    say(f"Điểm: {len(pts):,} | đơn vị có hình học: {pts.unit_id.nunique():,}")

    # ---------- POI (chép từ src/w2/p1_osm_features.py dòng 57–84) ----------
    rows = []
    for e in load("pois"):
        c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
        if c:
            rows.append({"lat": c["lat"], "lon": c["lon"], **e.get("tags", {})})
    poi = pd.DataFrame(rows)
    pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
    poi["x"], poi["y"] = pxy.x.values, pxy.y.values
    col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
    am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
    GROUPS = {
        "giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
        "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
        "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
        "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
        "tai_chinh": am.isin(["bank", "atm"]),
        "du_lich": to.notna(),
        "giai_tri": le.notna(),
        "ton_giao": am.eq("place_of_worship"),
        "cua_hang": sh.notna(),
    }
    assert list(GROUPS) == NHOM9
    for name, mask in GROUPS.items():
        tree = cKDTree(poi.loc[mask, ["x", "y"]].values)
        for r in (250, 500, 1000, 2000):
            F[f"n_{name}_{r}m"] = tree.query_ball_point(XY, r, return_length=True)
    tree = cKDTree(poi[["x", "y"]].values)
    for r in (250, 500, 1000, 2000):
        F[f"n_poi_{r}m"] = tree.query_ball_point(XY, r, return_length=True)
    say(f"POI xong ({time.time() - t00:.0f} giây)")

    # ---------- chiều dài đường (dòng 107–123); bán kính lớn chia khối điểm để đỡ tốn bộ nhớ ----------
    road = [e for e in json.load(open(ROOT / "data/external/osm/osm_named_highways_danang.json", encoding="utf-8"))["elements"]
            if e["type"] == "way" and len(e.get("geometry", [])) >= 2]
    rr = gpd.GeoDataFrame({"name": [NFC(e["tags"]["name"]) for e in road], "highway": [e["tags"].get("highway") for e in road]},
                          geometry=[LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in road], crs=4326).to_crs(UTM)
    seg = rr.reset_index(drop=True)
    for r in (250, 500, 1000, 2000):
        tot = np.zeros(len(P))
        step = len(P) if r <= 500 else 300
        for s0 in range(0, len(P), step):
            buf = shapely.buffer(P[s0:s0 + step], r)
            i, j = seg.sindex.query(buf, predicate="intersects")
            L = shapely.length(shapely.intersection(seg.geometry.values[j], buf[i]))
            tot[s0:s0 + step] = np.bincount(i, L, len(buf))
        F[f"dai_duong_{r}m_km"] = tot / 1000
        say(f"Chiều dài đường {r} m xong ({time.time() - t00:.0f} giây)")

    # ---------- công trình (dòng 126–137) ----------
    bd = load("buildings")
    polys = [Polygon([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in bd if len(e.get("geometry", [])) >= 4]
    bg = gpd.GeoSeries(polys, crs=4326).to_crs(UTM)
    bg = bg[bg.is_valid & (bg.area > 5)]
    barea = bg.area.values
    btree = cKDTree(np.c_[bg.centroid.x, bg.centroid.y])
    for r in (250, 500, 1000, 2000):
        n_, a_ = np.zeros(len(P), int), np.zeros(len(P))
        for k, i in enumerate(btree.query_ball_point(XY, r) if r <= 500 else (btree.query_ball_point(xy, r) for xy in XY)):
            n_[k], a_[k] = len(i), barea[i].sum()
        F[f"n_cong_trinh_{r}m"] = n_
        F[f"ti_le_phu_cong_trinh_{r}m"] = a_ / (np.pi * r * r)
    say(f"Công trình xong ({time.time() - t00:.0f} giây)")

    # ---------- sử dụng đất (dòng 141–153) ----------
    lu = load("landuse")
    lg = gpd.GeoDataFrame({"lu": [e["tags"]["landuse"] for e in lu if len(e.get("geometry", [])) >= 4]},
                          geometry=[Polygon([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in lu if len(e.get("geometry", [])) >= 4], crs=4326).to_crs(UTM)
    lg = lg[lg.is_valid]
    LU = {"dan_cu": ["residential"], "thuong_mai": ["commercial", "retail"], "cong_nghiep": ["industrial"],
          "xanh": ["forest", "farmland", "grass", "meadow", "orchard", "farmyard", "recreation_ground", "village_green"]}
    assert list(LU) == LU_NAMES
    for r in (250, 500, 1000, 2000):
        buf = shapely.buffer(P, r)
        for name, vals in LU.items():
            sub = lg[lg.lu.isin(vals)].reset_index(drop=True)
            i, j = sub.sindex.query(buf, predicate="intersects")
            A = shapely.area(shapely.intersection(sub.geometry.values[j], buf[i]))
            F[f"ti_le_dat_{name}_{r}m"] = np.clip(np.bincount(i, A, len(P)) / (np.pi * r ** 2), 0, 1)
    say(f"Sử dụng đất xong ({time.time() - t00:.0f} giây)")

    # ---------- gộp điểm → đơn vị (dòng 156–158) ----------
    cols = CU + MOI
    U = F.groupby("unit_id")[cols].mean()
    # ---------- kiểm mức đơn vị với W2 ----------
    W2U = pd.read_parquet(ROOT / "data/interim/osm_features_unit_p1.parquet")
    assert set(U.index) == set(W2U.index), "tập đơn vị khác W2"
    d = np.abs(U.loc[W2U.index, CU].values.astype(float) - W2U[CU].values.astype(float))
    say(f"Bước 0, mức đơn vị: {len(CU)} cột cũ × {len(U):,} đơn vị; sai lệch tuyệt đối lớn nhất {np.nanmax(d):.3e}; "
        f"NaN lệch nhau {int((np.isnan(U.loc[W2U.index, CU].values.astype(float)) != np.isnan(W2U[CU].values.astype(float))).sum())}")
    worst = pd.Series(np.nanmax(d, axis=0), index=CU).sort_values(ascending=False).head(3)
    say(f"  3 cột lệch nhiều nhất: {worst.to_dict()}")
    assert np.nanmax(d) <= 1e-9, "DỪNG: tính lại cột cũ lệch W2 mức đơn vị"

    # ---------- mức phường và mức tin (dòng 197–218) ----------
    pts_ward = units.set_index("unit_id")[["ward", "n_tin"]]
    tmp = U.join(pts_ward)
    wmean = tmp.groupby("ward").apply(lambda x: pd.Series(np.average(x[cols].fillna(x[cols].mean()), axis=0, weights=x.n_tin), index=cols),
                                      include_groups=False)
    loc = pd.read_parquet(ROOT / "data/interim/listing_location_p1.parquet").sort_values("scope_row")
    has_unit = loc.unit_id.isin(U.index)
    Am = U.reindex(loc.unit_id.where(has_unit)).reset_index(drop=True)
    Bm = wmean.reindex(loc.phuong).reset_index(drop=True)[cols]
    out = Am.where(np.repeat(has_unit.values[:, None], Am.shape[1], axis=1), Bm)
    out.insert(0, "scope_row", loc.scope_row.values)
    out.insert(1, "id", loc.id.values)
    W2L = pd.read_parquet(ROOT / "data/interim/listing_osm_features_p1.parquet").sort_values("scope_row").reset_index(drop=True)
    assert (W2L.scope_row.values == out.scope_row.values).all() and (W2L.id.values == out.id.values).all()
    d = np.abs(out[CU].values.astype(float) - W2L[CU].values.astype(float))
    say(f"Bước 0, mức tin: {len(CU)} cột cũ × {len(out):,} tin; sai lệch tuyệt đối lớn nhất {np.nanmax(d):.3e}; "
        f"NaN lệch nhau {int((np.isnan(out[CU].values.astype(float)) != np.isnan(W2L[CU].values.astype(float))).sum())}")
    assert np.nanmax(d) <= 1e-9, "DỪNG: tính lại cột cũ lệch W2 mức tin"
    out[["scope_row", "id"] + MOI].to_parquet(FEAT_OUT)
    q = out[MOI].describe().T[["mean", "min", "max"]]
    say(f"Đã lưu {FEAT_OUT.relative_to(ROOT)}: {len(out):,} tin × {len(MOI)} cột mới; tỉ lệ thiếu lớn nhất {out[MOI].isna().mean().max():.4f}")
    say("Tóm tắt 39 cột mới (mức tin):\n" + q.round(4).to_string())
    say(f"Bước 0 đạt ({time.time() - t00:.0f} giây). Điểm dừng 1.")
    sys.exit()

if MODE == "chay":
    from eval_lib import load_p1, read_oof, bootstrap_p1, metrics
    from features import V6, V6_PARAMS, CAT_P1
    from p1_model_lib import Data
    COL = "fold_don_vi_s42"

    class DataOSM(Data):
        """Như p1_model_lib.Data, thêm 39 cột OSM mới từ data/interim/osm_ban_kinh_p1.parquet. Không sửa file W2."""
        def __init__(self):
            b = load_p1(with_osm=True, with_sat=False)
            t = pd.read_parquet(FEAT_OUT).sort_values("scope_row").reset_index(drop=True)
            assert (t.scope_row.values == b.scope_row.values).all() and (t.id.values == b.id.values).all()
            for c in MOI:
                b[c] = t[c].values
            for c in CAT_P1:
                b[c] = b[c].astype("category")
            self.b, self.y = b, b.y.values
            self.cv = (b.tap == "cv").values
            assert self.cv.sum() == 43187
            self._loc = {}

    D = DataOSM()
    t = read_oof(f"results/w2/oof_p1/v6__{COL}.parquet")
    p6 = np.full(len(D.b), np.nan); p6[t.scope_row.values] = t.pred.values
    m = D.cv
    assert (~np.isnan(p6) == m).all()
    y, b = D.y[m], D.b[m]

    def phep(tag, cols, ghi_chu):
        t0 = time.time()
        p = D.run_gbm(cols, COL, V6_PARAMS)
        r = D.save_run(tag, COL, p, ghi_chu)
        bs = bootstrap_p1(y, {"v6": p6[m], tag: p[m]}, b, "don_vi", base="v6").set_index("mô_hình").loc[tag]
        d = r["R2"] - metrics(y, p6[m])["R2"]
        say(f"{tag}: {len(cols)} cột, R² {r['R2']:.4f}, MdAPE {r['MdAPE_pct']:.2f}% ({time.time() - t0:.0f} giây) | "
            f"ΔR² so với v6 {d:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}]")
        return dict(bac=tag, so_cot=len(cols), R2=r["R2"], MdAPE_pct=r["MdAPE_pct"], dR2=d, lo=bs.dR2_lo, hi=bs.dR2_hi)

    r6 = metrics(y, p6[m])
    say(f"v6 (OOF đã lưu): R² {r6['R2']:.4f}, MdAPE {r6['MdAPE_pct']:.2f}%")
    rows = [phep("w3_t6_v6_39", V6 + MOI, "T6 (decision_log điểm 126): v6 + 39 cột OSM bán kính mới, tham số v6_thu_24")]
    r = rows[0]
    doc = "qua luật 7.2(a)" if r["lo"] > 0 else ("kém v6" if r["hi"] < 0 else "không phân biệt được với 0")
    rows[0]["doc_theo_luat"] = doc
    say(f"Đọc theo luật (điểm 126): {doc}")
    if r["lo"] > 0:
        say("Điểm 128: phép chính qua luật → chạy hai phép mô tả có điều kiện.")
        for tag, cols, gc in [("w3_t6_v6_250", V6 + MOI_250, "T6 mô tả (điểm 128 i): v6 + 14 cột mới ở 250 m"),
                              ("w3_t6_v6_1000_2000", V6 + MOI_XA, "T6 mô tả (điểm 128 ii): v6 + 25 cột mới ở 1.000 m và 2.000 m")]:
            x = phep(tag, cols, gc)
            x["doc_theo_luat"] = "mô tả"
            rows.append(x)
    else:
        say("Điểm 128: phép chính không qua luật → không chạy hai phép mô tả.")
    pd.DataFrame(rows).to_csv(OUT / "t6_osm.csv", index=False, encoding="utf-8-sig")
    say(f"Số phép thử T6 đã chạy: {len(rows)}. Điểm dừng 2.")

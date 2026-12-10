# geo_ov: thư viện chung. Giao việc docs/giao_viec/20261209_geo_ov.md; decision_log.md điểm 500. Phân tích sau, chỉ CV.
# Tính lại các cột tiện ích (POI) trong 53 cột OSM của Đà Nẵng từ điểm thô, ĐÚNG định nghĩa src/w2/p1_osm_features.py
# (chép logic, không sửa file cũ); các cột không dựa trên POI (đường, công trình, đất, nước, phường) giữ nguyên giá trị đã lưu.
import sys, os, json, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/geo")
from pathlib import Path
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

ROOT = Path(".").resolve()
UTM = 32649
REL = "2026-11-18.0"
OV_FILE = ROOT / f"data/external/overture/places_vn_{REL}.parquet"
TRUNG_GIAN = ROOT / "data/interim/geo_ov"          # bản đặc trưng từng biến thể (ngoài git)
KQ = ROOT / "results/geo"

NHOM9 = ["giao_duc", "y_te", "cho_sieu_thi", "an_uong", "tai_chinh", "du_lich", "giai_tri", "ton_giao", "cua_hang"]
COT_POI = [f"n_{g}_{r}m" for g in NHOM9 for r in (500, 1000)] + ["n_poi_500m", "kc_truong_m", "kc_benh_vien_m", "kc_cho_m"]
COT_POI_DAN = ["kc_truong_m_min", "kc_cho_m_min", "n_poi_500m_dolech"]        # dẫn xuất khi gộp điểm → đơn vị
COT_POI_TAT = COT_POI + COT_POI_DAN                                            # 25 cột thay đổi theo bộ POI

# 7 nhóm so sánh (D1) và thẻ OSM tương ứng; điểm Overture thêm vào mang thẻ OSM đại diện của loại nó được chuyển sang.
NHOM7 = {
    "cho": [("amenity", "marketplace")],
    "truong": [("amenity", v) for v in ["school", "university", "college", "kindergarten"]],
    "benh_vien_phong_kham": [("amenity", v) for v in ["hospital", "clinic", "doctors", "dentist"]],
    "sieu_thi_chtl": [("shop", v) for v in ["supermarket", "convenience", "mall", "department_store"]],
    "ngan_hang_atm": [("amenity", v) for v in ["bank", "atm"]],
    "an_uong": [("amenity", v) for v in ["restaurant", "cafe", "fast_food", "food_court", "bar", "pub"]],
    "cong_vien": [("leisure", "park")],
}
TEN_NHOM7 = {"cho": "Chợ", "truong": "Trường", "benh_vien_phong_kham": "Bệnh viện, phòng khám", "sieu_thi_chtl": "Siêu thị, cửa hàng tiện lợi",
             "ngan_hang_atm": "Ngân hàng, ATM", "an_uong": "Quán ăn, cà phê", "cong_vien": "Công viên"}


class Log:
    def __init__(self, path):
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
    def __call__(self, *a):
        s = " ".join(str(x) for x in a); print(s, flush=True)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(s + "\n")


def ghi_csv(df, path):
    tmp = str(path) + ".tmp"; df.to_csv(tmp, index=False, encoding="utf-8-sig"); os.replace(tmp, path)


def ghi_pq(df, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    tmp = str(path) + ".tmp"; df.to_parquet(tmp, index=False); os.replace(tmp, path)


def ram_trong():
    import psutil
    return psutil.virtual_memory().available / 2**30


def cho_ram(log, can=1.5, toi_da_phut=30):
    """Chờ RAM trống ≥ can (GB), kiểm mỗi 3 phút, tối đa toi_da_phut; quá thì dừng."""
    t0 = time.time()
    while ram_trong() < can:
        if time.time() - t0 > toi_da_phut * 60:
            log(f"RAM trống {ram_trong():.2f} GB < {can} GB sau {toi_da_phut} phút chờ → DỪNG"); sys.exit(3)
        log(f"RAM trống {ram_trong():.2f} GB < {can} GB, chờ 3 phút"); time.sleep(180)
    return ram_trong()


def utm(lon, lat):
    from pyproj import Transformer
    t = Transformer.from_crs(4326, UTM, always_xy=True)
    return t.transform(np.asarray(lon, float), np.asarray(lat, float))


# ---------------- POI OSM Đà Nẵng (như p1_osm_features.py) ----------------
def poi_osm_dn():
    import geopandas as gpd
    rows = []
    for e in json.load(open(ROOT / "data/external/osm/features/pois.json", encoding="utf-8"))["elements"]:
        c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
        if c:
            t = e.get("tags", {})
            rows.append({"lat": c["lat"], "lon": c["lon"], "osm_id": f"{e['type'][0]}{e['id']}",
                         **{k: t.get(k) for k in ["amenity", "shop", "tourism", "leisure", "name"]}})
    poi = pd.DataFrame(rows)
    pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)       # cùng phép chiếu với script gốc
    poi["x"], poi["y"] = pxy.x.values, pxy.y.values
    poi["nguon"] = "osm"
    return poi


def nhom7_cua(poi):
    """Nhóm 7 của từng điểm theo thẻ OSM (None nếu không thuộc 7 nhóm). Mỗi điểm nhận nhóm đầu tiên khớp."""
    out = pd.Series([None] * len(poi), index=poi.index, dtype=object)
    for g, tags in NHOM7.items():
        m = np.zeros(len(poi), bool)
        for k, v in tags:
            if k in poi:
                m |= (poi[k] == v).values
        out[m & out.isna().values] = g
    return out


def diem_don_vi_dn():
    import geopandas as gpd
    pts = gpd.read_file(ROOT / "data/interim/unit_points_p1.gpkg").to_crs(UTM)
    return pd.DataFrame({"unit_id": pts.unit_id.values, "x": pts.geometry.x.values, "y": pts.geometry.y.values})


def cot_poi_don_vi(poi, pts):
    """25 cột POI cấp đơn vị (trung bình các điểm 250 m; _min, _dolech như script gốc)."""
    XY = pts[["x", "y"]].values
    col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
    am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
    G = {
        "giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
        "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
        "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
        "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
        "tai_chinh": am.isin(["bank", "atm"]),
        "du_lich": to.notna(), "giai_tri": le.notna(), "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna(),
    }
    F = pd.DataFrame({"unit_id": pts.unit_id.values})
    for name, mask in G.items():
        tree = cKDTree(poi.loc[mask, ["x", "y"]].values)
        for r in (500, 1000):
            F[f"n_{name}_{r}m"] = [len(i) for i in tree.query_ball_point(XY, r)]
    F["n_poi_500m"] = [len(i) for i in cKDTree(poi[["x", "y"]].values).query_ball_point(XY, 500)]
    for name, mask in [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", G["cho_sieu_thi"])]:
        F[f"kc_{name}_m"] = cKDTree(poi.loc[mask, ["x", "y"]].values).query(XY)[0]
    g = F.groupby("unit_id")
    U = g[COT_POI].mean()
    for c in ["kc_truong_m", "kc_cho_m"]:
        U[c + "_min"] = g[c].min()
    U["n_poi_500m_dolech"] = g["n_poi_500m"].std().fillna(0)
    return U, {k: int(v.sum()) for k, v in G.items()}


def bang_tin_dn(Upoi):
    """Thay 25 cột POI vào bảng đơn vị đã lưu → bảng phường (trung bình có trọng số n_tin, như script gốc) → mỗi tin một dòng.
    Trả DataFrame scope_row + 53 cột OSM_P1 theo thứ tự scope_row."""
    import pyogrio
    from features import OSM_P1
    U = pd.read_parquet(ROOT / "data/interim/osm_features_unit_p1.parquet")
    assert set(Upoi.index) == set(U.index), "đơn vị lệch"
    U = U.copy(); U[COT_POI_TAT] = Upoi.loc[U.index, COT_POI_TAT].values
    ug = pyogrio.read_dataframe(ROOT / "data/interim/units_geom_p1.gpkg", read_geometry=False, columns=["unit_id", "ward", "n_tin"]).set_index("unit_id")
    tmp = U[COT_POI_TAT].join(ug[["ward", "n_tin"]])
    W = tmp.groupby("ward").apply(lambda x: pd.Series(np.average(x[COT_POI_TAT].fillna(x[COT_POI_TAT].mean()), axis=0, weights=x.n_tin),
                                                      index=COT_POI_TAT), include_groups=False)
    goc = pd.read_parquet(ROOT / "data/interim/listing_osm_features_p1.parquet").sort_values("scope_row").reset_index(drop=True)
    loc = pd.read_parquet(ROOT / "data/interim/listing_location_p1.parquet").sort_values("scope_row").reset_index(drop=True)
    assert (loc.scope_row.values == goc.scope_row.values).all()
    has = loc.unit_id.isin(U.index).values
    assert (goc.dac_trung_muc_phuong.values == (~has).astype(int)).all()
    A = U[COT_POI_TAT].reindex(loc.unit_id.where(has)).reset_index(drop=True)
    B = W.reindex(loc.phuong).reset_index(drop=True)[COT_POI_TAT]
    out = goc.copy()
    out[COT_POI_TAT] = A.where(np.repeat(has[:, None], len(COT_POI_TAT), axis=1), B).values
    return out[["scope_row", "id"] + OSM_P1]

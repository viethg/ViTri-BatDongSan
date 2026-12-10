# geo_sim2 (sb): tính lại các cột OSM Đà Nẵng lấy từ điểm tiện ích (pois.json) với bộ điểm đã nhiễu.
# Hàm chép nguyên từ src/w4/w4_7a_osm_dieu_che.py (định nghĩa cũ, moi=False; script đó đã kiểm khớp listing_osm_features_p1 lệch 0).
# Không dùng giá. Giao việc docs/giao_viec/20261209_geo_sim2.md; khai báo decision_log điểm 499 (điều phối ghi).
import json
import numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
from eval_lib import ROOT

UTM = 32649
FD = ROOT / "data/external/osm/features"
pts = gpd.read_file(ROOT / "data/interim/unit_points_p1.gpkg").to_crs(UTM)
units = gpd.read_file(ROOT / "data/interim/units_geom_p1.gpkg").to_crs(UTM)
XY = np.c_[pts.geometry.x, pts.geometry.y]


def nap_poi():
    rows = []
    for e in json.load(open(FD / "pois.json", encoding="utf-8"))["elements"]:
        c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
        if c:
            rows.append({"osm_type": e["type"], "osm_id": e["id"], "lat": c["lat"], "lon": c["lon"], **e.get("tags", {})})
    poi = pd.DataFrame(rows)
    pxy = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
    poi["x"], poi["y"] = pxy.x.values, pxy.y.values
    return poi


def nut_duong():
    """Đỉnh (không trùng) của các đường có tên ở Đà Nẵng, UTM 49N — nơi đặt điểm giả."""
    road = [e for e in json.load(open(ROOT / "data/external/osm/osm_named_highways_danang.json", encoding="utf-8"))["elements"]
            if e["type"] == "way" and len(e.get("geometry", [])) >= 2]
    ll = np.unique(np.array([(p["lon"], p["lat"]) for e in road for p in e["geometry"]]), axis=0)
    g = gpd.GeoSeries(gpd.points_from_xy(ll[:, 0], ll[:, 1]), crs=4326).to_crs(UTM)
    return np.c_[g.x, g.y]


def nhom(P):
    col = lambda c: P[c] if c in P else pd.Series(np.nan, index=P.index)
    am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
    G = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
         "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
         "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"])}
    G.update({"an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]), "tai_chinh": am.isin(["bank", "atm"]),
              "du_lich": to.notna(), "giai_tri": le.notna(), "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()})
    return G, am, col


def dac_trung_diem(P):
    """Cột POI ở mức điểm lấy mẫu (như p1_osm_features.py, định nghĩa cũ)."""
    G, am, col = nhom(P)
    F = pd.DataFrame({"unit_id": pts.unit_id.values})
    for name, mask in G.items():
        tree = cKDTree(P.loc[mask, ["x", "y"]].values)
        for r in (500, 1000):
            F[f"n_{name}_{r}m"] = tree.query_ball_point(XY, r, return_length=True)
    F["n_poi_500m"] = cKDTree(P[["x", "y"]].values).query_ball_point(XY, 500, return_length=True)
    for name, mask in [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", G["cho_sieu_thi"])]:
        F[f"kc_{name}_m"] = cKDTree(P.loc[mask, ["x", "y"]].values).query(XY)[0]
    beach = P[col("natural").eq("beach")]
    F["kc_bai_tam_m"] = cKDTree(beach[["x", "y"]].values).query(XY)[0]
    air = P[col("aeroway").eq("aerodrome")]
    air = air[air.get("iata").eq("DAD")] if "iata" in air and air.get("iata").eq("DAD").any() else air
    F["kc_san_bay_m"] = cKDTree(air[["x", "y"]].values).query(XY)[0]
    return F


def gop_don_vi(F):
    feat = [c for c in F.columns if c != "unit_id"]
    g = F.groupby("unit_id"); U = g[feat].mean()
    for c in ["kc_bai_tam_m", "kc_truong_m", "kc_cho_m"]:
        U[c + "_min"] = g[c].min()
    U["n_poi_500m_dolech"] = g["n_poi_500m"].std().fillna(0)
    return U


_LOC = None


def ve_tin(U):
    """đơn vị → phường (trung bình trọng số n_tin, điền NaN bằng trung bình cột trong phường) → tin (như p1_osm_features.py)."""
    global _LOC
    pw = units.set_index("unit_id")[["ward", "n_tin"]]
    tmp = U.join(pw)
    W = tmp.groupby("ward").apply(lambda x: pd.Series(np.average(x[U.columns].fillna(x[U.columns].mean()), axis=0, weights=x.n_tin), index=U.columns),
                                  include_groups=False)
    if _LOC is None:
        _LOC = pd.read_parquet(ROOT / "data/interim/listing_location_p1.parquet").sort_values("scope_row")
    loc = _LOC
    has = loc.unit_id.isin(U.index)
    A = U.reindex(loc.unit_id.where(has)).reset_index(drop=True)
    B = W.reindex(loc.phuong).reset_index(drop=True)[U.columns]
    out = A.where(np.repeat(has.values[:, None], A.shape[1], axis=1), B)
    out.insert(0, "scope_row", loc.scope_row.values); out.insert(1, "id", loc.id.values)
    return out


def cot_tin(P):
    """Mọi cột POI ở mức tin (51.511 dòng, thứ tự scope_row)."""
    return ve_tin(gop_don_vi(dac_trung_diem(P)))

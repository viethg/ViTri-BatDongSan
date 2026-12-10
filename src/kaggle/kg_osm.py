# Hàm tính 28 cột OSM tại điểm (chép nguyên phần tính của src/kaggle/kg5_osm_diem.py để dùng lại ở kg8; kg5 giữ nguyên).
# chuan_bi() đọc POI, nước (PBF trích ở kg4), đường có tên (Overpass NK2) một lần, trả hàm osm_tai(XY) → DataFrame 28 cột.
import json
import numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from kg_lib import roads, nearest, UTM, NFC


def chuan_bi():
    el = json.load(open("data/external/osm_kaggle/pbf_poi.json", encoding="utf-8"))["elements"]
    poi = pd.DataFrame([{"lat": e["lat"] if e["type"] == "node" else e["center"]["lat"], "lon": e["lon"] if e["type"] == "node" else e["center"]["lon"],
                         **e["tags"]} for e in el])
    p = gpd.GeoSeries(gpd.points_from_xy(poi.lon, poi.lat), crs=4326).to_crs(UTM)
    poi["x"], poi["y"] = p.x.values, p.y.values
    col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
    am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
    GROUPS = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
              "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
              "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
              "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
              "tai_chinh": am.isin(["bank", "atm"]), "du_lich": to.notna(), "giai_tri": le.notna(),
              "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()}
    nm = col("name").fillna("").map(NFC).str.lower()
    bt = poi[nm.str.fullmatch(r"chợ bến thành")]
    air = poi[col("aeroway").eq("aerodrome") & col("iata").eq("SGN")]
    assert len(bt) >= 1 and len(air) >= 1
    BT = bt[["x", "y"]].values.mean(0, keepdims=True); SB = air[["x", "y"]].values.mean(0, keepdims=True)
    wt = json.load(open("data/external/osm_kaggle/pbf_nuoc.json", encoding="utf-8"))["elements"]
    def lines(pred):
        g = [LineString([(q["lon"], q["lat"]) for q in e["geometry"]]) for e in wt if pred(e["tags"]) and len(e["geometry"]) >= 2]
        return gpd.GeoDataFrame(geometry=g, crs=4326).to_crs(UTM)
    river = lines(lambda t: t.get("waterway") in ("river", "canal")); lake = lines(lambda t: t.get("natural") == "water")
    R = roads(); seg = R[R.co_ten].reset_index(drop=True)
    TREES = {name: cKDTree(poi.loc[mask, ["x", "y"]].values) for name, mask in GROUPS.items()}
    ALL = cKDTree(poi[["x", "y"]].values)
    KC = {name: cKDTree(poi.loc[mask, ["x", "y"]].values) for name, mask in
          [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", GROUPS["cho_sieu_thi"])]}

    def osm_tai(XY):
        F = pd.DataFrame(index=range(len(XY)))
        for name, tree in TREES.items():
            for r in (500, 1000):
                F[f"n_{name}_{r}m"] = tree.query_ball_point(XY, r, return_length=True)
        F["n_poi_500m"] = ALL.query_ball_point(XY, 500, return_length=True)
        for name, tree in KC.items():
            F[f"kc_{name}_m"] = tree.query(XY)[0]
        F["kc_song_m"] = nearest(XY, river)[0]
        F["kc_mat_nuoc_m"] = nearest(XY, lake)[0]
        F["kc_trung_tam_m"] = np.hypot(XY[:, 0] - BT[0, 0], XY[:, 1] - BT[0, 1])
        F["kc_san_bay_m"] = np.hypot(XY[:, 0] - SB[0, 0], XY[:, 1] - SB[0, 1])
        P = shapely.points(XY)
        for r in (250, 500):
            buf = shapely.buffer(P, r)
            i, j = seg.sindex.query(buf, predicate="intersects")
            F[f"dai_duong_{r}m_km"] = np.bincount(i, shapely.length(shapely.intersection(seg.geometry.values[j], buf[i])), len(P)) / 1000
        return F

    def osm_bo(XY, listing_id):
        """Như kg5: tính trên điểm khác nhau rồi trải về từng tin; cột listing_id, x, y_utm + 28 cột."""
        u, inv = np.unique(XY, axis=0, return_inverse=True)
        F = osm_tai(u).iloc[inv.ravel()].reset_index(drop=True)
        F.insert(0, "y_utm", XY[:, 1]); F.insert(0, "x", XY[:, 0]); F.insert(0, "listing_id", listing_id)
        return F
    return osm_bo

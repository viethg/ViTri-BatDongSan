# Hàm dùng chung của phiên ba (Kaggle, TP. HCM): đọc OSM đã tải (data/external/osm_kaggle/), tọa độ phẳng UTM 48N.
import glob, json, unicodedata
import numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import LineString

UTM = 32648
OSM = "data/external/osm_kaggle/"
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
BO_HIGHWAY = {"proposed", "construction", "platform", "raceway", "abandoned"}
LON = {"trunk", "primary", "secondary", "tertiary"}
RANK = {"motorway": 6, "trunk": 6, "motorway_link": 6, "trunk_link": 6, "primary": 5, "primary_link": 5, "secondary": 4, "secondary_link": 4,
        "tertiary": 3, "tertiary_link": 3, "residential": 2, "unclassified": 2, "living_street": 1, "service": 1, "track": 1, "path": 1,
        "footway": 1, "pedestrian": 1, "steps": 1, "cycleway": 1, "road": 2}      # như src/w2/p1_osm_features.py


def elements(lop):
    seen, out = set(), []
    for f in sorted(glob.glob(f"{OSM}{lop}_*.json")):
        for e in json.load(open(f, encoding="utf-8"))["elements"]:
            k = (e["type"], e["id"])
            if k not in seen:
                seen.add(k); out.append(e)
    return out


def roads():
    """Mọi way highway (có tên, hoặc cấp lớn); cột ten (NFC hoặc None), highway, co_ten, lon, cap."""
    rs = [e for e in elements("duong") if e["type"] == "way" and len(e.get("geometry", [])) >= 2 and e["tags"].get("highway") not in BO_HIGHWAY]
    g = gpd.GeoDataFrame({"way_id": [e["id"] for e in rs],
                          "ten": [NFC(e["tags"]["name"]) if "name" in e["tags"] else None for e in rs],
                          "highway": [e["tags"]["highway"] for e in rs]},
                         geometry=[LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in rs], crs=4326).to_crs(UTM)
    g["co_ten"] = g.ten.notna()
    g["lon"] = g.highway.isin(LON)
    g["cap"] = g.highway.map(RANK).fillna(1)
    return g


def nearest(xy, g):
    """Khoảng cách (m) và chỉ số dòng của g gần nhất cho mảng điểm xy (n×2, UTM)."""
    import shapely
    P = shapely.points(xy)
    tree = shapely.STRtree(g.geometry.values)
    (ip, ig), d = tree.query_nearest(P, return_distance=True, all_matches=False)
    dist = np.full(len(P), np.nan); idx = np.full(len(P), -1)
    dist[ip] = d; idx[ip] = ig
    return dist, idx


def load_scope():
    d = pd.read_parquet("data/interim/kaggle/kg_scope.parquet")
    p = gpd.GeoSeries(gpd.points_from_xy(d.Longitude, d.Latitude), crs=4326).to_crs(UTM)
    d["X"], d["Y"] = p.x.values, p.y.values
    return d.reset_index(drop=True)

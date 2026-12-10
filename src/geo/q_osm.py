# geo_q: đọc OSM đã trích (q0a) thành GeoDataFrame UTM 48N; hàm gần nhất. Không dùng giá.
import glob
import numpy as np, pandas as pd, geopandas as gpd, shapely
from q_lib import GOC_DL, UTM, NFC, BO_HIGHWAY, LON, RANK, HEM

OSM = GOC_DL + "osm/"
_TF = None


def tf():
    global _TF
    if _TF is None:
        from pyproj import Transformer
        _TF = Transformer.from_crs(4326, UTM, always_xy=True)
    return _TF


def utm(lon, lat):
    x, y = tf().transform(np.asarray(lon, float), np.asarray(lat, float))
    return np.asarray(x), np.asarray(y)


def _lines(df):
    if len(df) == 0:
        return np.array([], dtype=object), np.array([]), np.array([]), np.array([], int)
    n = df.lat.map(len).values
    lon = np.concatenate(df.lon.values); lat = np.concatenate(df.lat.values)
    x, y = utm(lon, lat)
    idx = np.repeat(np.arange(len(df)), n)
    return shapely.linestrings(np.c_[x, y], indices=idx), x, y, n


def roads(box=None, full=False):
    """Way highway (bỏ loại không phải đường). box = (xmin, ymin, xmax, ymax) UTM để cắt. full=True giữ nút và tọa độ (đồ thị)."""
    d = pd.read_parquet(OSM + "duong.parquet")
    d = d[~d.highway.isin(BO_HIGHWAY)].reset_index(drop=True)
    geom, x, y, n = _lines(d)
    g = gpd.GeoDataFrame({"way_id": d.way_id.values, "highway": d.highway.values,
                          "ten": [NFC(v) if isinstance(v, str) and v.strip() else None for v in d.name.values]},
                         geometry=geom, crs=UTM)
    if full:
        st = np.r_[0, np.cumsum(n)[:-1]]
        g["nodes"] = d.nodes.values; g["_st"] = st; g["_n"] = n
    if box is not None:
        keep = g.intersects(shapely.box(*box)).values
        g = g[keep].reset_index(drop=True)
    g["co_ten"] = g.ten.notna()
    g["lon"] = g.highway.isin(LON)
    g["cap"] = g.highway.map(RANK).fillna(1)
    g["hem"] = g.ten.fillna("").str.contains(HEM, regex=True) & g.co_ten
    return (g, x, y) if full else g


def lines(kind):
    d = pd.read_parquet(OSM + f"line_{kind}.parquet")
    geom, _, _, _ = _lines(d)
    return gpd.GeoDataFrame({"kieu": d.kieu.values}, geometry=geom, crs=UTM)


def vung(kind):
    fs = sorted(glob.glob(OSM + f"vung_{kind}_*.parquet"))
    if not fs:
        return gpd.GeoDataFrame(geometry=[], crs=UTM)
    w = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    g = gpd.GeoSeries(shapely.from_wkb(w.wkb.values), crs=4326).to_crs(UTM)
    g = g.make_valid()
    return gpd.GeoDataFrame(geometry=g.values, crs=UTM)


def poi():
    p = pd.read_parquet(OSM + "poi.parquet")
    p["x"], p["y"] = utm(p.lon.values, p.lat.values)
    return p


def nearest(xy, geoms):
    """Khoảng cách (m) và chỉ số phần tử gần nhất của mảng hình học geoms (UTM) cho mảng điểm xy (n×2)."""
    geoms = geoms.values if hasattr(geoms, "values") else geoms
    dist = np.full(len(xy), np.nan); idx = np.full(len(xy), -1)
    if len(geoms) == 0:
        return dist, idx
    P = shapely.points(xy)
    tree = shapely.STRtree(geoms)
    (ip, ig), d = tree.query_nearest(P, return_distance=True, all_matches=False)
    dist[ip] = d; idx[ip] = ig
    return dist, idx

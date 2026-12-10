# geo_ov D2: dựng bộ POI biến thể cho Đà Nẵng từ OSM (pois.json) và Overture (bảng chuyển loại results/geo/ov_bang_loai.csv).
#   gop05 / gop08: điểm Overture độ tin ≥ 0,5 / ≥ 0,8, loại thuộc bảng, KHÔNG có điểm OSM cùng nhóm trong 50 m → thêm vào (mang thẻ OSM của bảng).
#   ov05: bỏ mọi điểm OSM thuộc 7 nhóm, thêm mọi điểm Overture ≥ 0,5 thuộc bảng (Overture thay hẳn OSM ở 7 nhóm).
# Vùng Overture: khung bao của chính các điểm OSM (cùng phạm vi tải OSM). Điểm Overture có nguồn OpenStreetMap: bỏ (ở VN bản này: 0 điểm).
# Không lọc theo operating_status (giao việc không nêu); số điểm có trạng thái đóng cửa được ghi vào log.
import sys
sys.path.insert(0, "src/geo")
from ov_lib import *


def overture_dn(poi_osm):
    import duckdb
    c = duckdb.connect(); c.sql("SET memory_limit='1.5GB'; SET threads=2;")
    x0, x1, y0, y1 = poi_osm.lon.min(), poi_osm.lon.max(), poi_osm.lat.min(), poi_osm.lat.max()
    o = c.sql(f"SELECT id, lon, lat, confidence, nguon, operating_status, loai_chinh FROM read_parquet('{OV_FILE.as_posix()}') "
              f"WHERE lon BETWEEN {x0} AND {x1} AND lat BETWEEN {y0} AND {y1}").df()
    BL = pd.read_csv(KQ / "ov_bang_loai.csv")
    o = o.merge(BL[["loai_overture", "nhom", "the_osm"]], left_on="loai_chinh", right_on="loai_overture", how="inner")
    o["tu_osm"] = [("OpenStreetMap" in list(n)) for n in o.nguon]
    x, y = utm(o.lon.values, o.lat.values)
    o["x"], o["y"] = x, y
    return o, (x0, x1, y0, y1)


def bo_gop(poi, bt, log):
    o, khung = overture_dn(poi)
    log(f"Overture trong khung OSM ({khung[0]:.3f}–{khung[1]:.3f}, {khung[2]:.3f}–{khung[3]:.3f}) thuộc 7 nhóm: {len(o):,}; nguồn OSM {int(o.tu_osm.sum())}; "
        f"trạng thái: {o.operating_status.fillna('trống').value_counts().to_dict()}")
    nguong = {"gop05": 0.5, "gop08": 0.8, "ov05": 0.5}[bt]
    o = o[(o.confidence >= nguong) & (~o.tu_osm)].reset_index(drop=True)
    poi = poi.copy(); poi["nhom7"] = nhom7_cua(poi).values
    if bt == "ov05":
        bo = poi.nhom7.notna()
        log(f"ov05: bỏ {int(bo.sum()):,} điểm OSM thuộc 7 nhóm; thêm {len(o):,} điểm Overture ≥ {nguong}")
        poi = poi[~bo]; them = o
    else:
        giu = np.ones(len(o), bool)
        for g in NHOM7:
            m = (o.nhom == g).values; po = poi[poi.nhom7 == g]
            if m.any() and len(po):
                d = cKDTree(po[["x", "y"]].values).query(o.loc[m, ["x", "y"]].values)[0]
                giu[np.flatnonzero(m)] = d > 50
        log(f"{bt}: Overture ≥ {nguong}: {len(o):,}; khớp OSM cùng nhóm trong 50 m: {int((~giu).sum()):,}; thêm {int(giu.sum()):,} | theo nhóm thêm: "
            f"{o[giu].nhom.value_counts().to_dict()}")
        them = o[giu]
    kv = them.the_osm.str.split("=", n=1, expand=True)
    add = pd.DataFrame({"lat": them.lat.values, "lon": them.lon.values, "osm_id": "ov:" + them.id.values, "amenity": None, "shop": None,
                        "tourism": None, "leisure": None, "name": None, "x": them.x.values, "y": them.y.values, "nguon": "overture"})
    for k in ["amenity", "shop", "leisure"]:
        mk = (kv[0] == k).values
        add.loc[mk, k] = kv[1].values[mk]
    return pd.concat([poi.drop(columns="nhom7"), add], ignore_index=True)

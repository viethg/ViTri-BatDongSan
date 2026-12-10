# geo_q: hàm tính 28 cột OSM tại điểm (như kg5/kg_osm) + 4 cột vi mô (như kg3 mục F) từ OSM trích PBF (q0a). Không dùng giá.
# chuan_bi(vung_can, log) → (osm_tai(XY, vung), vi_mo(XY), TAM)
import time
import numpy as np, pandas as pd, shapely
t0 = time.time()
from scipy.spatial import cKDTree
from q_lib import GOC_DL, TINH_LY, NFC
from q_osm import roads, lines, poi as nap_poi, nearest, utm


def chuan_bi(vung_can, ten_med, log=print, SUF=""):
    """vung_can: danh sách vùng; ten_med: dict vùng → (x, y) trung vị tọa độ tin (chọn nút tỉnh lỵ gần nhất khi trùng tên)."""
    poi = nap_poi()
    col = lambda c: poi[c] if c in poi else pd.Series(np.nan, index=poi.index)
    am, sh, to, le = col("amenity"), col("shop"), col("tourism"), col("leisure")
    GROUPS = {"giao_duc": am.isin(["school", "university", "college", "kindergarten"]),
              "y_te": am.isin(["hospital", "clinic", "doctors", "pharmacy", "dentist"]),
              "cho_sieu_thi": am.eq("marketplace") | sh.isin(["supermarket", "mall", "department_store", "convenience"]),
              "an_uong": am.isin(["restaurant", "cafe", "fast_food", "bar", "pub", "food_court"]),
              "tai_chinh": am.isin(["bank", "atm"]), "du_lich": to.notna(), "giai_tri": le.notna(),
              "ton_giao": am.eq("place_of_worship"), "cua_hang": sh.notna()}
    log("POI (PBF):", len(poi), {k: int(m.sum()) for k, m in GROUPS.items()})

    # ---------- trung tâm mỗi vùng ----------
    pl = pd.read_parquet(GOC_DL + "osm/place.parquet")
    pl["x"], pl["y"] = utm(pl.lon.values, pl.lat.values)
    pl["nm"] = pl.name.map(NFC).str.lower().str.replace(r"^(thành phố|thị xã|tp\.?)\s+", "", regex=True)
    TAM, rows = {}, []
    for v in sorted(vung_can):
        ten = TINH_LY[v]
        vx, vy = ten_med[v]
        if ten == "chợ bến thành":
            c = poi[col("name").fillna("").map(NFC).str.lower().eq("chợ bến thành")]
            nguon = "POI chợ Bến Thành"
        else:
            c = pl[pl.nm.eq(ten) & pl.place.isin(["city", "town"])]
            nguon = "place city/town"
            if len(c) == 0:
                c = pl[pl.nm.eq(ten)]; nguon = "place (mọi cấp)"
        if len(c):
            dd = np.hypot(c.x - vx, c.y - vy); c = c.loc[[dd.idxmin()]]   # nhiều nút trùng tên → lấy nút gần trung vị tin của vùng
            TAM[v] = (float(c.x.iloc[0]), float(c.y.iloc[0]))
        else:
            TAM[v] = (vx, vy); nguon = "KHÔNG TÌM THẤY → trung vị tọa độ tin của vùng"
        rows.append(dict(vung=v, tinh_ly=ten, nguon=nguon, kc_toi_trung_vi_tin_km=np.hypot(TAM[v][0] - vx, TAM[v][1] - vy) / 1000))
    T = pd.DataFrame(rows); T.to_csv(f"results/geo/q1_tam{SUF}.csv", index=False, encoding="utf-8-sig")
    log("Trung tâm vùng:\n" + T.round(1).to_string(index=False))
    air = poi[col("aeroway").eq("aerodrome") & col("iata").notna()]
    log(f"Sân bay có IATA trong khung: {len(air)}")
    AIR = cKDTree(air[["x", "y"]].values)

    wt = lines("nuoc")
    river = wt[wt.kieu.isin(["river", "canal"])].geometry.values
    lake = wt[wt.kieu.eq("water")].geometry.values
    log(f"Sông/kênh {len(river):,} way; mặt nước {len(lake):,} way")
    R = roads()
    seg = R[R.co_ten].reset_index(drop=True)
    ten_r = seg
    nh = seg[~seg.hem].reset_index(drop=True)
    lonr = R[R.lon].reset_index(drop=True)
    log(f"Đường: {len(R):,} way; có tên {len(seg):,} (hẻm {int(seg.hem.sum()):,}); đường lớn {len(lonr):,} ({time.time() - t0:.0f} s)")
    TREES = {name: cKDTree(poi.loc[mask, ["x", "y"]].values) for name, mask in GROUPS.items()}
    ALL = cKDTree(poi[["x", "y"]].values)
    KC = {name: cKDTree(poi.loc[mask, ["x", "y"]].values) for name, mask in
          [("truong", am.eq("school")), ("benh_vien", am.isin(["hospital", "clinic"])), ("cho", GROUPS["cho_sieu_thi"])]}
    SEGT = shapely.STRtree(seg.geometry.values)


    def osm_tai(XY, vung):
        F = pd.DataFrame(index=range(len(XY)))
        for name, tree in TREES.items():
            for r in (500, 1000):
                F[f"n_{name}_{r}m"] = tree.query_ball_point(XY, r, return_length=True)
        F["n_poi_500m"] = ALL.query_ball_point(XY, 500, return_length=True)
        for name, tree in KC.items():
            F[f"kc_{name}_m"] = tree.query(XY)[0]
        F["kc_song_m"] = nearest(XY, river)[0]
        F["kc_mat_nuoc_m"] = nearest(XY, lake)[0]
        tam = np.array([TAM[v] for v in vung])
        F["kc_trung_tam_m"] = np.hypot(XY[:, 0] - tam[:, 0], XY[:, 1] - tam[:, 1])
        F["kc_san_bay_m"] = AIR.query(XY)[0]
        P = shapely.points(XY)
        for r in (250, 500):
            buf = shapely.buffer(P, r)
            i, j = SEGT.query(buf, predicate="intersects")
            F[f"dai_duong_{r}m_km"] = np.bincount(i, shapely.length(shapely.intersection(seg.geometry.values[j], buf[i])), len(P)) / 1000
        return F


    def vi_mo(XY):
        F = pd.DataFrame(index=range(len(XY)))
        _, i_ten = nearest(XY, ten_r.geometry)
        F["gan_hem"] = ten_r.hem.values[i_ten].astype(int)
        F["kc_khong_hem_m"], i_nh = nearest(XY, nh.geometry)
        F["kc_duong_lon_m"], _ = nearest(XY, lonr.geometry)
        F["cap_khong_hem"] = nh.cap.values[i_nh]
        return F


    return osm_tai, vi_mo, TAM

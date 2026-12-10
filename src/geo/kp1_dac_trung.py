# geo_kp Bước 1: dựng khối phố (shapely.polygonize) từ đường OSM theo vùng, tính 8 đặc trưng khối phố cho 38.480 tin phát triển.
# Giao việc: docs/giao_viec/20261209_geo_kp.md; khai báo: decision_log.md điểm 513.
# Chỉ phần phát triển (r_lib.nap_dev loại tập kiểm tra cuối geo_q); không sửa script tab khác.
import os, sys, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import r_lib
import numpy as np, pandas as pd, shapely
import q_osm

OUT_DIR = "data/interim/geo_kp/"
RES = "results/geo/"
FIG = "figures/"
os.makedirs(OUT_DIR, exist_ok=True); os.makedirs(RES, exist_ok=True); os.makedirs(FIG, exist_ok=True)
log = r_lib.Log(RES + "kp_log.txt")

KEEP_CHINH = {
    "motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street",
    "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link",
}
KEEP_SERVICE = KEEP_CHINH | {"service"}
MAX_AREA_M2 = 1_000_000.0
PAD_M = 3000.0

COT_KP = [
    "kp_dien_tich_m2", "kp_chu_vi_m", "kp_do_dac", "kp_kc_mep_m",
    "kp_do_sau_td", "kp_so_cap_duong", "kp_tren_mep", "kp_ngoai_khoi",
]


def _base_cap(hw):
    return hw[:-5] if isinstance(hw, str) and hw.endswith("_link") else hw


def tinh_ban(b, g_all, keep_set, ten_ban, save_sample=False):
    t0 = time.time()
    g = g_all[g_all.highway.isin(keep_set)].copy()
    g["cap_lop"] = g.highway.map(_base_cap)
    r_tree = shapely.STRtree(g.geometry.values)
    r_geom = g.geometry.values
    r_cap = g.cap_lop.values

    df_out = pd.DataFrame(index=b.index)
    for c in COT_KP:
        df_out[c] = np.nan
    df_out["kp_ngoai_khoi"] = 1.0

    stat_rows = []
    sample_data = None
    for vung, sub in b.groupby("vung", sort=False):
        tv = time.time()
        idx_tin = sub.index.values
        xy = np.c_[sub.X.values, sub.Y.values]
        bx = shapely.box(xy[:, 0].min() - PAD_M, xy[:, 1].min() - PAD_M, xy[:, 0].max() + PAD_M, xy[:, 1].max() + PAD_M)
        ri = r_tree.query(bx, predicate="intersects")
        if len(ri) == 0:
            stat_rows.append(dict(ban=ten_ban, vung=vung, n_tin=len(sub), n_duong=0, n_khoi_tong=0, n_bo_lon=0, n_khoi_giu=0, n_tin_trong=0, giay=0.0))
            continue

        noded = shapely.node(shapely.union_all(r_geom[ri]))
        polys_all = shapely.get_parts(shapely.polygonize([noded]))
        areas = shapely.area(polys_all)
        keep_mask = (areas > 1.0) & (areas <= MAX_AREA_M2)
        n_tong = int(len(polys_all))
        n_bo = int((areas > MAX_AREA_M2).sum())
        polys = polys_all[keep_mask]
        areas_k = areas[keep_mask]
        perims_k = shapely.length(polys)

        if len(polys) == 0:
            stat_rows.append(dict(ban=ten_ban, vung=vung, n_tin=len(sub), n_duong=len(ri), n_khoi_tong=n_tong, n_bo_lon=n_bo, n_khoi_giu=0, n_tin_trong=0, giay=round(time.time() - tv, 2)))
            continue

        pts = shapely.points(xy)
        ptree = shapely.STRtree(polys)
        qi, qj = ptree.query(pts, predicate="intersects")

        # Nếu 1 điểm nằm trên mép chung của nhiều khối, chọn khối nhỏ hơn
        best_poly = np.full(len(sub), -1, dtype=int)
        if len(qi) > 0:
            ord_idx = np.lexsort((areas_k[qj], qi))
            qi_s, qj_s = qi[ord_idx], qj[ord_idx]
            first = np.r_[True, qi_s[1:] != qi_s[:-1]]
            best_poly[qi_s[first]] = qj_s[first]

        in_m = best_poly >= 0
        n_in = int(in_m.sum())
        if n_in > 0:
            sel_p = best_poly[in_m]
            used_u, inv_u = np.unique(sel_p, return_inverse=True)
            used_polys = polys[used_u]
            used_bounds = shapely.boundary(used_polys)

            # Đếm số cấp đường bao quanh từng khối đã dùng (trong 1.5 m quanh mép khối)
            sub_tree = shapely.STRtree(r_geom[ri])
            bi, bj = sub_tree.query(used_bounds, predicate="dwithin", distance=1.5)
            cap_sub = r_cap[ri]
            n_cap_u = np.zeros(len(used_u), dtype=float)
            if len(bi) > 0:
                df_b = pd.DataFrame({"p": bi, "c": cap_sub[bj]}).drop_duplicates()
                cnt_c = df_b.groupby("p")["c"].nunique()
                n_cap_u[cnt_c.index.values] = cnt_c.values

            # Tính khoảng cách từ điểm tới mép khối chứa nó
            sel_pts = pts[in_m]
            sel_bounds = used_bounds[inv_u]
            kc_mep = shapely.distance(sel_pts, sel_bounds)
            dt_sel = areas_k[sel_p]
            cv_sel = perims_k[sel_p]
            do_dac = 4.0 * np.pi * dt_sel / (cv_sel ** 2)
            do_sau = kc_mep / np.sqrt(dt_sel)
            so_cap = n_cap_u[inv_u]

            g_idx = idx_tin[in_m]
            df_out.loc[g_idx, "kp_dien_tich_m2"] = dt_sel
            df_out.loc[g_idx, "kp_chu_vi_m"] = cv_sel
            df_out.loc[g_idx, "kp_do_dac"] = do_dac
            df_out.loc[g_idx, "kp_kc_mep_m"] = kc_mep
            df_out.loc[g_idx, "kp_do_sau_td"] = do_sau
            df_out.loc[g_idx, "kp_so_cap_duong"] = so_cap
            df_out.loc[g_idx, "kp_tren_mep"] = (kc_mep <= 15.0).astype(float)
            df_out.loc[g_idx, "kp_ngoai_khoi"] = 0.0

        if save_sample and vung == "Thành phố Hồ Chí Minh" and sample_data is None:
            sample_data = (polys, xy, in_m, df_out.loc[idx_tin, "kp_tren_mep"].values, r_geom[ri])

        dt_sec = round(time.time() - tv, 2)
        stat_rows.append(dict(ban=ten_ban, vung=vung, n_tin=len(sub), n_duong=len(ri), n_khoi_tong=n_tong, n_bo_lon=n_bo, n_khoi_giu=len(polys), n_tin_trong=n_in, giay=dt_sec))
        log(f"  [{ten_ban}] {vung}: {len(sub):,} tin, {n_in:,} trong khối ({n_in/len(sub)*100:.1f}%), giữ {len(polys):,} / bỏ >1km² {n_bo:,} ({dt_sec:.1f} s)")

    out = pd.concat([b[["listing_id"]].reset_index(drop=True), df_out.reset_index(drop=True)], axis=1)
    f_pq = f"{OUT_DIR}kp_{ten_ban}.parquet"
    out.to_parquet(f_pq + ".tmp.parquet", index=False); os.replace(f_pq + ".tmp.parquet", f_pq)
    log(f"[{ten_ban}] xong trong {time.time() - t0:.1f} s; tỷ lệ tin nằm trong khối: {(out.kp_ngoai_khoi == 0).mean()*100:.1f}%")
    return out, pd.DataFrame(stat_rows), sample_data


def ve_ban_do(sample_data):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MplPoly
    from matplotlib.collections import PatchCollection
    polys, xy, in_m, tren_mep, roads = sample_data
    # Chọn tâm 1 cụm dày tin trong TP. HCM (trung vị X, Y)
    cx, cy = float(np.median(xy[in_m, 0])), float(np.median(xy[in_m, 1]))
    R = 800.0
    win = shapely.box(cx - R, cy - R, cx + R, cy + R)
    p_sel = [p for p in polys if p.intersects(win)]
    r_sel = [r for r in roads if r.intersects(win)]

    fig, ax = plt.subplots(figsize=(8.2, 8.2))
    patches = []
    for p in p_sel:
        if p.geom_type == "Polygon":
            patches.append(MplPoly(np.asarray(p.exterior.coords) - [cx, cy], closed=True))
    pc = PatchCollection(patches, facecolor="#eef4fa", edgecolor="#4a708b", linewidth=0.9, alpha=0.85)
    ax.add_collection(pc)
    for r in r_sel:
        if r.geom_type == "LineString":
            c = np.asarray(r.coords) - [cx, cy]
            ax.plot(c[:, 0], c[:, 1], color="#666666", lw=0.7, alpha=0.7)

    m_win = (np.abs(xy[:, 0] - cx) <= R) & (np.abs(xy[:, 1] - cy) <= R)
    m_mep = m_win & in_m & (tren_mep == 1.0)
    m_sau = m_win & in_m & (tren_mep == 0.0)
    m_ngoai = m_win & (~in_m)
    ax.scatter(xy[m_ngoai, 0] - cx, xy[m_ngoai, 1] - cy, s=22, c="#7f7f7f", marker="x", label=f"Ngoài khối ({int(m_ngoai.sum())})", zorder=4)
    ax.scatter(xy[m_sau, 0] - cx, xy[m_sau, 1] - cy, s=22, c="#d95f02", label=f"Bên trong khối > 15 m ({int(m_sau.sum())})", zorder=5)
    ax.scatter(xy[m_mep, 0] - cx, xy[m_mep, 1] - cy, s=22, c="#1b9e77", label=f"Trên mép khối ≤ 15 m ({int(m_mep.sum())})", zorder=6)
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_aspect("equal")
    ax.set_xlabel("Khoảng cách Đông–Tây quanh tâm mẫu (m)")
    ax.set_ylabel("Khoảng cách Bắc–Nam quanh tâm mẫu (m)")
    ax.set_title("Khối phố khép từ đường OSM và điểm tin mẫu (khung 1,6 × 1,6 km, TP. HCM cũ)")
    ax.legend(loc="upper right", frameon=True)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG + "fig_geo_kp_ban_do.png", dpi=200); plt.close(fig)
    log(f"Đã vẽ {FIG}fig_geo_kp_ban_do.png ({len(p_sel)} khối trong khung)")


if __name__ == "__main__":
    log(f"\n===== kp1_dac_trung {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
    b = r_lib.nap_dev()
    g_all = q_osm.roads()
    log(f"Tin phát triển: {len(b):,}; đường OSM đã nạp: {len(g_all):,}")
    _, st1, samp = tinh_ban(b, g_all, KEEP_CHINH, "chinh", save_sample=True)
    _, st2, _ = tinh_ban(b, g_all, KEEP_SERVICE, "service", save_sample=False)
    st = pd.concat([st1, st2], ignore_index=True)
    st.to_csv(RES + "kp_khoi_vung.csv", index=False, encoding="utf-8-sig")
    if samp is not None:
        ve_ban_do(samp)
    log("kp1 xong.")

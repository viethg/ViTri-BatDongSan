# geo_hb H2, THÊM SAU KHI THẤY SỐ (không thay kết luận theo luật điểm 512): tách "gần đường sắt sắp có" và "gần đường bộ sắp có" (≤ 500 m)
# trong một hồi quy; kiểm soát ln(kc tới đường sắt hiện có + 100) và ln(kc tới đường bộ lớn hiện có bất kỳ cấp + 100); hiệu ứng cố định phường.
# Ra: results/geo/hb_h2_tach.csv. Chạy: python src/geo/hb2b_tach.py
import sys
sys.path.insert(0, "src/geo")
from hb_lib import *
import hb2_ha_tang as H2

log = Log(RES + "hb_h2_log.txt")
log(f"\n===== hb2b tách đường sắt / đường bộ (thêm sau khi thấy số) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
rows = []
for tp in ["dn", "hcm"]:
    d = nap_dn() if tp == "dn" else nap_hcm()
    S, gS, Hh, gH = H2.nap_hinh(tp)
    XY = np.c_[d["x"], d["yy"]]; u, inv = np.unique(XY, axis=0, return_inverse=True); inv = inv.ravel(); P = shapely.points(u)

    def kc(g):
        t = shapely.STRtree(g); i, dd = t.query_nearest(P, return_distance=True, all_matches=False)
        v = np.full(len(P), np.nan); v[i[0]] = dd; return v[inv]
    ray = (S.cap == "duong_sat").values; ray_h = (Hh.cap == "duong_sat").values
    k_ray, k_bo = kc(gS[ray]), kc(gS[~ray]); h_ray, h_bo = kc(gH[ray_h]), kc(gH[~ray_h])
    D = np.c_[(k_ray <= 500).astype(float), (k_bo <= 500).astype(float)]
    K = np.c_[np.log(h_ray + 100), np.log(h_bo + 100), d["K"]]
    log(f"{TEN_TP[tp]}: gần đường sắt sắp có {int(D[:, 0].sum()):,} tin; gần đường bộ sắp có {int(D[:, 1].sum()):,} tin; cả hai {int((D.min(1) == 1).sum()):,}")
    for j, ten in enumerate(["gần đường sắt sắp có (≤ 500 m)", "gần đường bộ sắp có (≤ 500 m)"]):
        Dj = np.c_[D[:, j], D[:, 1 - j]]
        r = hoi_quy(d["y"], Dj, K, d["phuong"], d["cum"])
        rows.append(dict(tp=TEN_TP[tp], bien=ten, tien_trieu_moi_can=r["pct"] / 100 * d["gia_can_md_cv"], **r))
        log(f"  {ten}: {r['pct']:+.2f}% [{r['pct_lo']:+.2f}; {r['pct_hi']:+.2f}]; {r['n_tin_1']:,} tin / {r['n_don_vi_1']:,} đơn vị; phường có cả hai {r['n_nhom_fe_co_ca_hai']}")
ghi_csv(pd.DataFrame(rows), RES + "hb_h2_tach.csv")
log("đã ghi results/geo/hb_h2_tach.csv")

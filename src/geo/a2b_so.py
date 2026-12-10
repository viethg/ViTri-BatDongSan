# A2(b) geo_a: thêm vector vị trí (PCA 32 chiều khớp trong fold) vào L1 = L0 + mức giá khu vực; so với tọa độ, OSM, OSM + vector. 4 kịch bản.
# Dùng lại OOF a0_L1 (nền) và a0_L2 (= L1 + tọa độ) của A0 nếu đã có.
# Chạy: python src/geo/a2b_so.py → results/geo/a2_so.csv, a2_mo_hinh.csv, a2b_log.txt. GEO_THU=1: chạy thử.
import sys
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from a_lib import *

log = Log(KQ / "a2b_log.txt")
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | A2(b) | thử={THU} =====")
D = Du(sat=False)
VEC = {}
for ten in ["satclip", "geoclip"]:
    f = KQ / f"a2_vec_{ten}.parquet"
    if not f.exists():
        log(f"Không có {f.name} — bỏ {ten}"); continue
    e = pd.read_parquet(f); cols = [c for c in e.columns if c.startswith("e")]
    key = pd.MultiIndex.from_frame(D.b[["x", "y_utm"]]); idx = pd.MultiIndex.from_frame(e[["x", "y_utm"]]).get_indexer(key)
    E = np.full((len(D.b), len(cols)), np.nan, np.float32); ok = idx >= 0; E[ok] = e[cols].values[idx[ok]]
    if not THU:
        assert ok[D.cv].all(), f"{ten}: có tin phần CV không có vector"
    else:
        E[~ok] = 0.0
    VEC[ten] = E; log(f"{ten}: {len(cols)} chiều, phủ {ok[D.cv].mean():.1%} tin phần CV")
ON = L0 + OSM_P1
M_all, H_all = [], []
for kb in KB:
    t0 = time.time(); log(f"\n--- {KB[kb]['ten']} ---")
    P = {"L1": chay(D, kb, "a0_L1", L0, True, log=log, ghi_chu="A0 L1 (dùng chung A2)"),
         "L1_toa_do": chay(D, kb, "a0_L2", L0 + XY, True, log=log, ghi_chu="A0 L2 = L1 + tọa độ (dùng chung A2)"),
         "L1_osm": chay(D, kb, "a2_L1_osm", ON, True, log=log, ghi_chu="A2 L1 + OSM")}
    cap = [("L1_osm", "L1"), ("L1_toa_do", "L1")]
    for ten, E in VEC.items():
        P[f"L1_{ten}"] = chay(D, kb, f"a2_L1_{ten}", L0, True, them=[h_vec_pca(E, ten)], log=log, ghi_chu=f"A2 L1 + {ten} PCA32")
        P[f"L1_osm_{ten}"] = chay(D, kb, f"a2_L1_osm_{ten}", ON, True, them=[h_vec_pca(E, ten)], log=log, ghi_chu=f"A2 L1 + OSM + {ten} PCA32")
        cap += [(f"L1_{ten}", "L1"), (f"L1_osm_{ten}", "L1_osm"), (f"L1_{ten}", "L1_osm"), (f"L1_{ten}", "L1_toa_do")]
    mm = np.all([np.isfinite(v) for v in P.values()], axis=0)
    M, H = danh_gia(D.yc[mm], D.cum(kb)[mm], {k: v[mm] for k, v in P.items()}, cap)
    M.insert(0, "kich_ban", kb); H.insert(0, "kich_ban", kb)
    # tỉ lệ so với OSM (khi cả hai cùng thêm vào L1)
    d_osm = H.set_index("so_sanh").dR2.get("L1_osm − L1", np.nan)
    H["ti_le_so_voi_osm_dR2"] = np.where(H.c == "L1", H.dR2 / d_osm, np.nan)
    M_all.append(M); H_all.append(H)
    for x in M.itertuples():
        log(f"  {x.mo_hinh:18s} R² {x.R2:.4f} | MdAPE {x.MdAPE:.2f}% [{x.MdAPE_lo:.2f}; {x.MdAPE_hi:.2f}] | PPE10 {x.PPE10:.1f}%")
    for x in H.itertuples():
        log(f"  {x.so_sanh:30s} ΔR² {x.dR2:+.4f} [{x.dR2_lo:+.4f}; {x.dR2_hi:+.4f}] | ΔMdAPE {x.dMdAPE:+.2f} [{x.dMdAPE_lo:+.2f}; {x.dMdAPE_hi:+.2f}] điểm %")
    log(f"  ({time.time() - t0:.0f} giây)")
    ghi_csv(pd.concat(M_all), KQ / "a2_mo_hinh.csv"); ghi_csv(pd.concat(H_all), KQ / "a2_so.csv")
log("Xong A2(b).")

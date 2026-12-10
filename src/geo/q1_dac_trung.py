# geo_q Q1: 28 cột OSM tại điểm (như kg5/kg_osm) + 4 cột vi mô hẻm (như kg3 mục F) cho bốn bộ tọa độ E, U, EX.
# Nguồn OSM: PBF trích ở q0a (cả đường, khác kg5 dùng đường Overpass). Không dùng giá.
# Trung tâm: tỉnh lỵ của tỉnh cũ chứa tin (TP. HCM cũ: Chợ Bến Thành như kg5). Sân bay: sân bay có mã IATA gần nhất.
# Chạy: python src/geo/q1_dac_trung.py [--thu] → data/interim/geo_q/q1_osm_{E,U,EX}.parquet, q1_vimo_{E,EX}.parquet, q1_tam.csv
import sys, os, time
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd, shapely, psutil
from scipy.spatial import cKDTree
from q_lib import GOC_DL, TINH_LY, NFC, Log, ghi_pq, SEED
from q_osm_diem import chuan_bi
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
THU = "--thu" in sys.argv
log = Log("results/geo/q1_log.txt")
t0 = time.time()
log(f"\n===== q1 đặc trưng {'THỬ ' if THU else ''}{time.strftime('%Y-%m-%d %H:%M:%S')} =====")
d = pd.read_parquet(GOC_DL + "q_scope.parquet", columns=["listing_id", "X", "Y", "unit", "vung", "phuong_k"])
if THU:
    v0 = d.vung.value_counts().index[-1]
    d = d[d.vung == v0].reset_index(drop=True); log(f"chạy thử vùng {v0}: {len(d):,} tin")
SUF = "_thu" if THU else ""

med = {v: (g.X.median(), g.Y.median()) for v, g in d.groupby("vung")}
osm_tai, vi_mo, TAM = chuan_bi(sorted(d.vung.unique()), med, log, SUF)
XYS = {"E": d[["X", "Y"]].values, "U": d.groupby("unit")[["X", "Y"]].transform("mean").values}
rng = np.random.default_rng(SEED)
ex = d[["X", "Y"]].values.copy()
for u, idx in sorted(d.groupby("unit").indices.items()):
    ex[idx] = ex[idx[rng.permutation(len(idx))]]
XYS["EX"] = ex
log(f"Xáo trong đơn vị: {(np.abs(ex - XYS['E']).sum(1) > 0).mean():.1%} tin đổi tọa độ")
for k, XY in XYS.items():
    f = f"{GOC_DL}q1_osm_{k}{SUF}.parquet"
    if os.path.exists(f):
        log(f"{k}: đã có, bỏ qua"); continue
    key = pd.DataFrame({"x": XY[:, 0], "y": XY[:, 1], "v": d.vung.values})
    u = key.drop_duplicates().reset_index(drop=True)
    inv = key.merge(u.reset_index(), on=["x", "y", "v"], how="left")["index"].values
    F = osm_tai(u[["x", "y"]].values, u.v.values).iloc[inv].reset_index(drop=True)
    F.insert(0, "y_utm", XY[:, 1]); F.insert(0, "x", XY[:, 0]); F.insert(0, "listing_id", d.listing_id.values)
    ghi_pq(F, f)
    log(f"{k}: {len(u):,} điểm khác nhau → 28 cột OSM; trung vị kc_trung_tam {F.kc_trung_tam_m.median():.0f} m, n_poi_500m {F.n_poi_500m.median():.0f} "
        f"({time.time() - t0:.0f} s)")
    if k in ("E", "EX"):
        V = vi_mo(XY); V.insert(0, "listing_id", d.listing_id.values)
        ghi_pq(V, f"{GOC_DL}q1_vimo_{k}{SUF}.parquet")
        log(f"  vi mô {k}: trung vị kc_khong_hem {V.kc_khong_hem_m.median():.1f} m, tỉ lệ gan_hem {V.gan_hem.mean():.3f}")
log(f"q1 xong {time.time() - t0:.0f} s")

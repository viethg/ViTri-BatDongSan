# geo_r R3: độ ổn định E++ ở fold seed 44 (phần phát triển). Dùng lại OOF seed 44 của geo_q (data/interim/geo_q/q9_oof_s44.parquet:
# (B,U), (B,E+), (B,E++) trên đúng 38.480 tin phát triển), KTC bootstrap 1.000 lần theo đơn vị. Không học lại.
# Chạy: python src/geo/r3_on_dinh.py → results/geo/r3_on_dinh.csv
import sys, time
sys.path.insert(0, "src/geo")
import r_lib
import numpy as np, pandas as pd
import q_mo_hinh as M

log = r_lib.Log("results/geo/r_log.txt")
t0 = time.time()
log(f"\n===== R3 độ ổn định E++ (seed 44) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
b = r_lib.nap_dev()
P = pd.read_parquet("data/interim/geo_q/q9_oof_s44.parquet")
assert len(P) == len(b) and not P.listing_id.isin(r_lib.khoa_ids()).any()
P = P.merge(b[["listing_id", "vung", "hcm_cu"]], on="listing_id", how="left", validate="1:1")
assert P.vung.notna().all()
lon = b.vung.value_counts(); lon = list(lon[lon >= 2000].index)
log(f"Vùng ≥ 2.000 tin phát triển: {lon}")
pv = [("Gộp", np.ones(len(P), bool)), ("TP. HCM cũ", P.hcm_cu.values), ("Ngoài TP. HCM cũ", ~P.hcm_cu.values)] + \
     [(v, (P.vung == v).values) for v in b.vung.value_counts().index]
rows = []
for ten, m in pv:
    yy = P.y.values[m]; bt = M.Boot(P.unit.values[m], yy)
    for a, c in [("(B,E++)", "(B,E+)"), ("(B,E+)", "(B,U)"), ("(B,E++)", "(B,U)")]:
        h = M.hieu(yy, P[a].values[m], P[c].values[m], bt, f"{a} − {c}"); h.pop("_dd")
        rows.append(dict(pham_vi=ten, n=int(m.sum()), n_don_vi=int(P.unit[m].nunique()), vung_lon=ten in lon, **h,
                         MdAPE_a=M.chi_so(yy, P[a].values[m])["MdAPE"], MdAPE_c=M.chi_so(yy, P[c].values[m])["MdAPE"]))
R = pd.DataFrame(rows)
R.to_csv("results/geo/r3_on_dinh.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
c = ["pham_vi", "n", "phep", "MdAPE_c", "MdAPE_a", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "dR2_lo", "dR2_hi"]
k = R.pham_vi.isin(["Gộp", "TP. HCM cũ", "Ngoài TP. HCM cũ"]) | R.vung_lon
log("E++ − E+ (seed 44):\n" + R[k & (R.phep == "(B,E++) − (B,E+)")][c].round(3).to_string(index=False))
log("E+ − U (seed 44), mọi vùng:\n" + R[R.phep == "(B,E+) − (B,U)"][c].round(3).to_string(index=False))
v = R[R.vung_lon & (R.phep == "(B,E+) − (B,U)")]
w = R[R.vung_lon & (R.phep == "(B,E++) − (B,E+)")]
log(f"Vùng lớn: E+ − U âm {int((v.dMdAPE < 0).sum())}/{len(v)} (KTC < 0: {int((v.dMdAPE_hi < 0).sum())}); "
    f"E++ − E+ âm {int((w.dMdAPE < 0).sum())}/{len(w)} (KTC < 0: {int((w.dMdAPE_hi < 0).sum())}) ({time.time() - t0:.0f} s)")

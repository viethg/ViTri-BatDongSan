# geo_q Q1: (a) kiểm khớp geo_c trên đúng phần CV cũ TP. HCM (8.553 tin, đơn vị kg3, fold kg6, không biến tỉnh) với đặc trưng tính từ PBF;
# (b) mô hình gộp trên phần phát triển (38.480 tin): họ B, B+D × U, E_xáo, E, E+; fold seed 42; biến tỉnh; KTC bootstrap theo đơn vị.
# KHÔNG nạp tập kiểm tra cuối mới. Chạy: python src/geo/q1_mo_hinh.py → results/geo/q1_*.csv, data/interim/geo_q/q1_oof.parquet
import sys, os, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, psutil
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from q_lib import GOC_DL, Log, ghi_pq, SEED
import q_mo_hinh as M

log = Log("results/geo/q1_log.txt")
t0 = time.time()
log(f"\n===== q1 mô hình {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
pd.set_option("display.width", 250)

# ---------------- (a) kiểm khớp geo_c ----------------
f_k = "results/geo/q1_kiem_khop_geo_c.csv"
if not os.path.exists(f_k):
    import c_lib
    from q_osm_diem import chuan_bi
    b = c_lib.nap_cv()
    ks = pd.read_parquet("data/interim/kaggle/kg_scope.parquet", columns=["listing_id"])
    v = pd.read_parquet("data/interim/kaggle/kg3_vi_tri.parquet", columns=["listing_id", "unit", "X", "Y"])
    assert (v.listing_id.values == ks.listing_id.values).all()
    U = v.groupby("unit")[["X", "Y"]].transform("mean").values
    rng = np.random.default_rng(42); ex = v[["X", "Y"]].values.copy()
    for u, idx in sorted(v.groupby("unit").indices.items()):
        ex[idx] = ex[idx[rng.permutation(len(idx))]]
    pos = pd.Series(np.arange(len(v)), index=v.listing_id).loc[b.listing_id.values].values
    HCM = "Thành phố Hồ Chí Minh"
    osm_tai, vi_mo, _ = chuan_bi([HCM], {HCM: (b.X.median(), b.Y.median())}, log=lambda *a: None, SUF="_kiem")
    vv = np.array([HCM] * len(b))
    X0, y = c_lib.khung(b)
    FOLDS, TE = c_lib.chia(b, y)
    pts = {"U": U[pos], "E_xáo": ex[pos], "E": b[["X", "Y"]].values}
    rows = []
    ref = pd.read_csv("results/geo/c_bang_theo_R.csv", encoding="utf-8-sig")
    ref = ref[ref.R_m == 0].set_index("ho")
    for lev, xy in pts.items():
        F = osm_tai(xy, vv); F.insert(0, "y_utm", xy[:, 1]); F.insert(0, "x", xy[:, 0])   # thứ tự cột như kg6
        cols = list(F.columns)
        if lev == "E":
            V = vi_mo(xy)
        for lv2 in ([lev] if lev != "E" else ["E", "E+"]):
            X = X0.copy(); c = M.gan(X, F, "L", cols)
            if lv2 == "E+":
                c += M.gan(X, V, "L", M.VIMO)
            for fam in ["B", "B+D"]:
                p = M.oof(X, y, M.BASE[fam] + c, FOLDS, TE)
                cs = M.chi_so(y, p)
                cot_ref = {"U": "MdAPE_U", "E_xáo": "MdAPE_xao", "E": "MdAPE_E", "E+": "MdAPE_E+"}[lv2]
                rows.append(dict(ho=fam, muc=lv2, MdAPE=cs["MdAPE"], R2=cs["R2"], MdAPE_geo_c=ref.loc[fam, cot_ref]))
                log(f"  kiểm khớp ({fam},{lv2}): MdAPE {cs['MdAPE']:.2f} (geo_c {ref.loc[fam, cot_ref]:.2f}), R² {cs['R2']:.4f}")
    K = pd.DataFrame(rows); K["lech"] = K.MdAPE - K.MdAPE_geo_c
    for fam in ["B", "B+D"]:
        k = K[K.ho == fam].set_index("muc")
        K = pd.concat([K, pd.DataFrame([dict(ho=fam, muc="E+ − U", MdAPE=k.MdAPE["E+"] - k.MdAPE["U"],
                                             MdAPE_geo_c=k.MdAPE_geo_c["E+"] - k.MdAPE_geo_c["U"])])])
    K["lech"] = K.MdAPE - K.MdAPE_geo_c
    K.to_csv(f_k, index=False, encoding="utf-8-sig")
    log("Kiểm khớp geo_c (TP. HCM cũ, phần CV cũ 8.553 tin):\n" + K.round(3).to_string(index=False))
    log(f"  lệch tuyệt đối lớn nhất {K.lech.abs().max():.2f} điểm % → {'ĐẠT (≤ 0,3)' if K.lech.abs().max() <= 0.3 else 'KHÔNG ĐẠT (> 0,3)'} ({time.time() - t0:.0f} s)")

# ---------------- (b) mô hình gộp ----------------
b = M.nap()
X, y = M.khung(b)
log(f"Phần phát triển: {len(b):,} tin, {b.unit.nunique():,} đơn vị, {b.phuong_k.nunique():,} phường, {b.vung.nunique()} vùng")
O = {k: M.nap_dt(b, f"q1_osm_{k}.parquet") for k in ["U", "EX", "E"]}
V = M.nap_dt(b, "q1_vimo_E.parquet")
OSMC = [c for c in O["E"].columns if c != "listing_id"]
LEV = {"U": M.gan(X, O["U"], "U", OSMC), "E_xáo": M.gan(X, O["EX"], "EX", OSMC), "E": M.gan(X, O["E"], "E", OSMC)}
LEV["E+"] = LEV["E"] + M.gan(X, V, "E", M.VIMO)
f_o = GOC_DL + "q1_oof.parquet"
if os.path.exists(f_o):
    P = pd.read_parquet(f_o); log("OOF đã có, đọc lại")
else:
    FOLDS, TE = M.chia(b, y, SEED)
    P = pd.DataFrame({"listing_id": b.listing_id, "unit": b.unit, "vung": b.vung, "y": y})
    for fam in ["B", "B+D"]:
        for lev in ["U", "E_xáo", "E", "E+"]:
            P[f"({fam},{lev})"] = M.oof(X, y, M.BASE[fam] + ["vung"] + LEV[lev], FOLDS, TE)
            log(f"  ({fam},{lev}): {M.chi_so(y, P[f'({fam},{lev})'].values)} ({time.time() - t0:.0f} s)")
    ghi_pq(P, f_o)
MOD = [c for c in P.columns if c.startswith("(")]
SO = [("(B,E+)", "(B,U)"), ("(B,E+)", "(B,E_xáo)"), ("(B,E)", "(B,U)"), ("(B,E)", "(B,E_xáo)"),
      ("(B+D,E+)", "(B+D,U)"), ("(B+D,E+)", "(B+D,E_xáo)")]
rows, rows_m = [], []
pham_vi = [("Gộp", np.ones(len(P), bool)), ("TP. HCM cũ", b.hcm_cu.values), ("Ngoài TP. HCM cũ", ~b.hcm_cu.values)]
pham_vi += [(v, (b.vung == v).values) for v in b.vung.value_counts().index]
for ten, m in pham_vi:
    yy = P.y.values[m]
    bt = M.Boot(P.unit.values[m], yy)
    for k in MOD:
        rows_m.append(dict(pham_vi=ten, n=int(m.sum()), mo_hinh=k, **M.chi_so(yy, P[k].values[m])))
    for a, c in SO:
        h = M.hieu(yy, P[a].values[m], P[c].values[m], bt, f"{a} − {c}"); h.pop("_dd")
        rows.append(dict(pham_vi=ten, n=int(m.sum()), n_don_vi=int(P.unit[m].nunique()), **h))
H = pd.DataFrame(rows); Mt = pd.DataFrame(rows_m)
H.to_csv("results/geo/q1_hieu.csv", index=False, encoding="utf-8-sig"); Mt.to_csv("results/geo/q1_mo_hinh.csv", index=False, encoding="utf-8-sig")
log("Từng mô hình (gộp, TP. HCM cũ):\n" + Mt[Mt.pham_vi.isin(["Gộp", "TP. HCM cũ", "Ngoài TP. HCM cũ"])].round(4).to_string(index=False))
c = ["pham_vi", "n", "phep", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "dR2_lo", "dR2_hi", "dPPE10"]
log("E+ − U, E+ − E_xáo (họ B):\n" + H[H.phep.isin(["(B,E+) − (B,U)", "(B,E+) − (B,E_xáo)"])][c].round(3).to_string(index=False))
g = H[(H.phep == "(B,E+) − (B,U)") & ~H.pham_vi.isin(["Gộp", "TP. HCM cũ", "Ngoài TP. HCM cũ"])]
lon = g[g.n >= 2000]
log(f"Vùng có ≥ 2.000 tin phát triển: {len(lon)}; trong đó Δ MdAPE (B,E+) − (B,U) âm: {(lon.dMdAPE < 0).sum()} ({(lon.dMdAPE < 0).mean():.0%})")
log(f"q1 mô hình xong {time.time() - t0:.0f} s")

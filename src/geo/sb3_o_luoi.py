# geo_sim2 C: độ bền nhóm D (geo_t) — xác thực chéo chia theo ô 1, 2, 5 km × fold seed 42, 43, 44 (9 cấu hình), bộ thứ hai, phần phát triển.
# Như src/geo/sim3_o_2km.py (ô theo tâm đơn vị; GroupKFold 5 theo ô; mức giá phường trong fold, lồng theo ô, cùng seed). Ô 2 km seed 42 dùng lại
# OOF của sim3 (results/geo/sim3_oof/). Luật (điểm 499): "đứng vững" nếu ≥ 7/9 cấu hình có KTC không chứa 0 và trung vị Δ ≤ −0,3; ≤ 4/9 → "không vững".
# Mỗi (ô, seed, mô hình, fold) lưu một file → chạy lại thì bỏ qua. Ra: results/geo/sb_c_bang.csv, sb3_log.txt
import sys, os, time
sys.path.insert(0, "src/geo")
import r_lib
import numpy as np, pandas as pd, psutil
from sklearn.model_selection import GroupKFold
import t_lib as T
import q_mo_hinh as M

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
log = r_lib.Log("results/geo/sb3_log.txt")
OO = "results/geo/sb3_oof/"; os.makedirs(OO, exist_ok=True)
t0 = time.time()
log(f"\n===== sb3 nhóm D, lưới ô × seed {time.strftime('%Y-%m-%d %H:%M:%S')} =====")

b = r_lib.nap_dev()
X, y, COLS = T.khung_epp(b)
Y, _ = T.nap_t(b, X)
CD = Y["D"]; assert len(CD) == 18
tam = b.groupby("unit")[["X", "Y"]].transform("mean").values
ph = b.phuong_k.values
rows = []
for canh in (1000, 2000, 5000):
    o = pd.Series([f"{int(a)}_{int(c)}" for a, c in np.floor(tam / canh)]).values
    assert pd.DataFrame({"u": b.unit, "o": o}).groupby("u").o.nunique().max() == 1
    for seed in (42, 43, 44):
        ts = time.time()
        def te_o(tr, te):
            out_tr = np.empty(len(tr))
            for a, c in GroupKFold(5, shuffle=True, random_state=seed).split(tr, groups=o[tr]):
                out_tr[c] = M._enc_apply(M._enc_fit(ph[tr[a]], y[tr[a]]), ph[tr[c]])
            return out_tr, M._enc_apply(M._enc_fit(ph[tr], y[tr]), ph[te])
        FOLDS = list(GroupKFold(5, shuffle=True, random_state=seed).split(np.arange(len(b)), groups=o))
        P = {"nen": np.full(len(y), np.nan), "D": np.full(len(y), np.nan)}
        for k, (tr, te) in enumerate(FOLDS):
            etr = None
            for ten, cols in [("nen", COLS), ("D", COLS + CD)]:
                f = (f"results/geo/sim3_oof/{ten}_s42_f{k}.npy" if (canh == 2000 and seed == 42) else f"{OO}{canh // 1000}km_{ten}_s{seed}_f{k}.npy")
                if os.path.exists(f):
                    P[ten][te] = np.load(f); continue
                if etr is None:
                    etr, ete = te_o(tr, te)
                p = M.fit_pred(X.iloc[tr][cols].assign(te_phuong=etr), y[tr], X.iloc[te][cols].assign(te_phuong=ete))
                np.save(f + ".tmp.npy", p); os.replace(f + ".tmp.npy", f)
                P[ten][te] = p
        assert not np.isnan(P["nen"]).any() and not np.isnan(P["D"]).any()
        for bt_ten, grp in [("đơn vị", b.unit.values), ("ô", o)]:
            h = M.hieu(y, P["D"], P["nen"], M.Boot(grp, y), "E++ + D − E++"); h.pop("_dd")
            rows.append(dict(o_km=canh // 1000, seed=seed, so_o=len(set(o)), bootstrap_theo=bt_ten, MdAPE_nen=M.chi_so(y, P["nen"])["MdAPE"],
                             MdAPE_D=M.chi_so(y, P["D"])["MdAPE"], **h))
        r = rows[-2]
        log(f"ô {canh // 1000} km, seed {seed}: {len(set(o)):,} ô; nền {r['MdAPE_nen']:.3f}%, Δ {r['dMdAPE']:+.3f} [{r['dMdAPE_lo']:+.3f}; {r['dMdAPE_hi']:+.3f}] "
            f"({time.time() - ts:.0f} s)")
R = pd.DataFrame(rows)
R.to_csv("results/geo/sb_c_bang.csv", index=False, encoding="utf-8-sig")
c = R[R.bootstrap_theo == "đơn vị"]
n_dat = int((c.dMdAPE_hi < 0).sum()); md = float(c.dMdAPE.median())
kl = "ĐỨNG VỮNG" if (n_dat >= 7 and md <= -0.3) else ("KHÔNG VỮNG" if n_dat <= 4 else "ở giữa (5–6/9 hoặc trung vị > −0,3)")
pd.set_option("display.width", 250)
log(c[["o_km", "seed", "so_o", "MdAPE_nen", "MdAPE_D", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "dPPE10"]].round(3).to_string(index=False))
log(f"Luật 499: {n_dat}/9 cấu hình KTC (theo đơn vị) không chứa 0; trung vị Δ {md:+.3f} → {kl}")
log(f"sb3 xong ({time.time() - t0:.0f} s)")

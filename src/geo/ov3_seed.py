# geo_ov3, điểm 507: độ ổn định qua 5 lần chia fold (seed 42–46), CHỈ MÔ TẢ. Kết luận theo luật 504 (fold 42) không đổi.
# Cùng 4 bản, cùng khung (ov3_mo_hinh.py); bootstrap 1.000 lần theo đơn vị (q_mo_hinh.Boot, seed 42) cho từng lần chia.
# Ra: results/geo/ov3_bang_seed.csv; tóm tắt "x/5 seed âm, y/5 KTC không chứa 0" vào log results/geo/ov3_chay_log.txt
import sys, os
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import r_lib
import numpy as np, pandas as pd
import q_mo_hinh as M

RES = "results/geo/"; OO = RES + "ov3_oof/"
log = r_lib.Log(RES + "ov3_chay_log.txt")
log("\n===== ov3 độ ổn định 5 seed (điểm 507, chỉ mô tả) =====")
b = r_lib.nap_dev()
_, y = M.khung(b)
TEN = {"goc": "OSM", "gop05": "OSM ∪ Overture (≥ 0,5)", "gop08": "OSM ∪ Overture (≥ 0,8)", "bo_poi": "bỏ cột tiện ích"}
CAP = [("gop05", "goc"), ("gop08", "goc"), ("goc", "bo_poi"), ("gop05", "bo_poi"), ("gop08", "bo_poi")]
PV = [("Gộp", np.ones(len(b), bool)), ("TP. HCM cũ", b.hcm_cu.values), ("Ngoài TP. HCM cũ", ~b.hcm_cu.values)]
rows = []
for sd in [42, 43, 44, 45, 46]:
    sfx = "" if sd == 42 else f"_f{sd}"
    P = {k: np.load(f"{OO}{k}_Ep{sfx}.npy") for k in TEN}
    for pv, m in PV:
        bt = M.Boot(b.unit.values[m], y[m])
        for a, c in CAP:
            h = M.hieu(y[m], P[a][m], P[c][m], bt, f"{a} − {c}"); h.pop("_dd")
            rows.append(dict(seed_fold=sd, pham_vi=pv, n=int(m.sum()), moi=a, nen=c, ten_moi=TEN[a], ten_nen=TEN[c],
                             MdAPE_moi=M.chi_so(y[m], P[a][m])["MdAPE"], MdAPE_nen=M.chi_so(y[m], P[c][m])["MdAPE"], **h))
T = pd.DataFrame(rows)
T["am"] = T.dMdAPE < 0
T["ktc_khong_chua_0"] = (T.dMdAPE_hi < 0) | (T.dMdAPE_lo > 0)
T.to_csv(RES + "ov3_bang_seed.csv", index=False, encoding="utf-8-sig")
for (pv, a, c), g in T.groupby(["pham_vi", "moi", "nen"], sort=False):
    duong_kc = int(((g.dMdAPE_lo > 0)).sum())
    log(f"  {pv:17s} {TEN[a]} − {TEN[c]}: " + " | ".join(f"s{r.seed_fold} {r.dMdAPE:+.3f} [{r.dMdAPE_lo:+.3f}; {r.dMdAPE_hi:+.3f}]" for _, r in g.iterrows())
        + f" → {int(g.am.sum())}/5 seed âm, {int(g.ktc_khong_chua_0.sum())}/5 KTC không chứa 0 (trong đó dương {duong_kc}); TB {g.dMdAPE.mean():+.3f}")
log(f"đã ghi {RES}ov3_bang_seed.csv ({len(T)} dòng)")

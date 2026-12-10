# A0 (geo_a): thước đo chung — bậc thang L0 → L5 (v8) ở 4 kịch bản, R², MdAPE, PPE10 kèm KTC bootstrap theo nhóm của kịch bản.
# Chạy: python src/geo/a0_thuoc_do.py → results/geo/a0_thuoc_do.csv, a0_hieu.csv, a0_log.txt; OOF results/geo/a_oof/a0_*.
# GEO_THU=1: chạy thử mẫu nhỏ (results/geo/a_thu/).
import sys
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from a_lib import *

log = Log(KQ / "a0_log.txt")
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | A0 | thử={THU} | git {git_commit()} =====")
D = Du(); DC = D.them_dc()
BAC = {"L0": (L0, False), "L1": (L0, True), "L2": (L0 + XY, True), "L3": (L0 + XY + OSM_P1, True), "L4": (L0 + XY + OSM_P1 + SAT_P1, True)}
CAP = [("L1", "L0"), ("L2", "L1"), ("L3", "L2"), ("L4", "L3"), ("L5", "L3")]
TEN_BAC = {"L0": "đặc điểm BĐS", "L1": "+ mức giá khu vực", "L2": "+ tọa độ", "L3": "+ OSM", "L4": "+ ảnh (nhánh phụ)", "L5": "+ văn bản (= v8)"}
# OOF PARAMS_V4 đã có (đối chiếu, không trộn vào bậc thang)
DOI = {("S1", "L0"): "results/w2/oof_p1/w4_2a_L0__fold_don_vi_s42.parquet", ("S1", "L1"): "results/w2/oof_p1/w4_2a_K1__fold_don_vi_s42.parquet",
       ("S2", "L0"): "results/w2/oof_p1/w4_2a_L0__fold_phuong.parquet", ("S2", "L1"): "results/w2/oof_p1/w4_2a_K1__fold_phuong.parquet"}
for kb, pp in [("S3_10", "p010"), ("S3_02", "p002")]:
    for b_, k_ in [("L0", "L0"), ("L1", "K1")]:
        DOI[(kb, b_)] = f"results/w4/thua/oof/w6_thua_{k_}_{pp}__fold_don_vi_s42.parquet"

M_all, H_all = [], []
for kb in KB:
    t0 = time.time(); log(f"\n--- {KB[kb]['ten']} ---")
    P = {}
    for bac, (cols, loc) in BAC.items():
        P[bac] = chay(D, kb, f"a0_{bac}", cols, loc, log=log, ghi_chu=f"A0 {bac} {TEN_BAC[bac]}")
    if kb == "S1" and not THU:
        S = diem_ridge_s1_cu(D)
    else:
        S = diem_ridge(D, kb, {"day_du": None}, "a0", log=log)["day_du"]
    P["L5"] = chay(D, kb, "a0_L5", V6, True, them=[h_txt_pca, h_ridge(S), h_cot(DC)], log=log, ghi_chu="A0 L5 = v8")
    if kb == "S1" and not THU:
        cu = pd.read_parquet(ROOT / "results/w2/oof_p1/w6_7e__fold_don_vi_s42.parquet").set_index("scope_row").loc[D.bcv.scope_row]
        lech = np.abs(cu.pred.values - P["L5"]).max()
        log(f"Kiểm đường code: L5 ở S1 so với OOF v8 đã lưu (w6_7e): lệch lớn nhất {lech:.2e}; R² {metrics(D.yc, cu.pred.values)['R2']:.4f} so với {metrics(D.yc, P['L5'])['R2']:.4f}")
        ghi_json({"lech_lon_nhat_L5_vs_w6_7e": float(lech)}, KQ / "a0_kiem_v8.json")
    mm = np.all([np.isfinite(v) for v in P.values()], axis=0)
    M, H = danh_gia(D.yc[mm], D.cum(kb)[mm], {k: v[mm] for k, v in P.items()}, CAP)
    M.insert(0, "kich_ban", kb); H.insert(0, "kich_ban", kb)
    M["bac_ten"] = M.mo_hinh.map(TEN_BAC)
    # đối chiếu PARAMS_V4
    for bac in ["L0", "L1"]:
        q = DOI.get((kb, bac))
        if q and (ROOT / q).exists() and not THU:
            d = pd.read_parquet(ROOT / q).set_index("scope_row").loc[D.bcv.scope_row]
            r = metrics(D.yc, d.pred.values)
            M.loc[M.mo_hinh == bac, "R2_params_v4_da_co"] = r["R2"]; M.loc[M.mo_hinh == bac, "MdAPE_params_v4_da_co"] = r["MdAPE_pct"]
    M_all.append(M); H_all.append(H)
    for x in M.itertuples():
        log(f"  {x.mo_hinh} {TEN_BAC[x.mo_hinh]:20s} R² {x.R2:.4f} [{x.R2_lo:.4f}; {x.R2_hi:.4f}] | MdAPE {x.MdAPE:.2f}% [{x.MdAPE_lo:.2f}; {x.MdAPE_hi:.2f}] | PPE10 {x.PPE10:.1f}%")
    for x in H.itertuples():
        log(f"  {x.so_sanh}: ΔR² {x.dR2:+.4f} [{x.dR2_lo:+.4f}; {x.dR2_hi:+.4f}] | ΔMdAPE {x.dMdAPE:+.2f} [{x.dMdAPE_lo:+.2f}; {x.dMdAPE_hi:+.2f}] điểm % | ΔPPE10 {x.dPPE10:+.2f}")
    log(f"  ({time.time() - t0:.0f} giây)")
    ghi_csv(pd.concat(M_all), KQ / "a0_thuoc_do.csv"); ghi_csv(pd.concat(H_all), KQ / "a0_hieu.csv")

T = pd.concat(M_all)
log("\n=== MdAPE (%) theo kịch bản × bậc ===")
log(T.pivot(index="mo_hinh", columns="kich_ban", values="MdAPE")[list(KB)].to_string(float_format=lambda v: f"{v:.2f}"))
log("Xong A0.")

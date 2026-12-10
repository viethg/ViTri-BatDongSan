"""geo_f — dòng ngữ cảnh: K1 − L0 (mức giá khu vực còn tác dụng bao nhiêu) ở HCM, HN, S1 và S2; cùng bootstrap như f2_tong_hop.
Chạy: python src/geo/f2_ngu_canh.py → results/geo/f2_ngu_canh.csv"""
import sys, os
sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
import f2_tong_hop as T
rows = []
for tp in ["hcm", "hn"]:
    k = pd.read_parquet(T.OO + f"{tp}_khung.parquet")
    for kb in ["S1", "S2"]:
        r = T.mot_phep(k, T.doc(tp, "L0", kb), T.doc(tp, "K1", kb), kb, np.ones(len(k), bool))
        rows.append(dict(thanh_pho=tp, kich_ban=kb, so_sanh="K1 − L0", tap_tin="toan_bo", **r))
d = pd.DataFrame(rows); d.to_csv("results/geo/f2_ngu_canh.csv", index=False, encoding="utf-8-sig")
for r in d.itertuples():
    print(f"{r.thanh_pho} {r.kich_ban}: ΔR² {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] | ΔMdAPE {r.dMdAPE:+.2f} [{r.dMdAPE_lo:+.2f}; {r.dMdAPE_hi:+.2f}]")

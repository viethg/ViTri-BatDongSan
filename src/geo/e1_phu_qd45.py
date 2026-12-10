"""geo_e — đối chứng dòng phụ QĐ 45: trên đúng 11.588 tin có cả hai bảng (S1), so L0+QĐ59 và L0+QĐ45 (cùng bộ trọng số bootstrap).
Chạy từ thư mục gốc: python src/geo/e1_phu_qd45.py   Ra: results/geo/e1_phu_qd45.csv"""
import sys
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from eval_lib import load_p1, metrics, ROOT
from e1_tong_hop import bo_trong_so, r2_bs, mdape_bs
b = load_p1(); cv = (b.tap == "cv").values; bcv = b[cv].reset_index(drop=True)
e = pd.read_parquet(ROOT / "results/geo/e_dac_trung.parquet")
mk = (e.ln_gia_nn.notna() & e.ln_gia_nn45.notna()).values[cv]
P = {t: pd.read_parquet(ROOT / f"results/geo/e_oof/{t}__S1.parquet").pred.values for t in ["L0", "L0nn", "L0nn45"]}
y = bcv.y.values[mk]; cl, K, W = bo_trong_so(bcv.nhom_don_vi.values[mk])
rows = []
for m, n in [("L0nn", "L0"), ("L0nn45", "L0"), ("L0nn45", "L0nn")]:
    dr = r2_bs(y, P[m][mk], cl, K, W) - r2_bs(y, P[n][mk], cl, K, W); dm = mdape_bs(y, P[m][mk], cl, W) - mdape_bs(y, P[n][mk], cl, W)
    rows.append(dict(so_sanh=f"{m} − {n}", n_tin=int(mk.sum()), dR2=metrics(y, P[m][mk])["R2"] - metrics(y, P[n][mk])["R2"],
                     dR2_lo=np.percentile(dr, 2.5), dR2_hi=np.percentile(dr, 97.5),
                     dMdAPE=metrics(y, P[m][mk])["MdAPE_pct"] - metrics(y, P[n][mk])["MdAPE_pct"], lo=np.percentile(dm, 2.5), hi=np.percentile(dm, 97.5)))
T = pd.DataFrame(rows); T.to_csv(ROOT / "results/geo/e1_phu_qd45.csv", index=False, encoding="utf-8-sig"); print(T.round(4).to_string(index=False))

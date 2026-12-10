# W4 2b, phép đo bổ sung (decision_log điểm 225; không là cổng, không là phép thử): còn bao nhiêu thông tin giá/diện tích lọt qua bước che.
# 5.000 tin ngẫu nhiên của phần CV (seed 42). Ridge (RidgeCV, alpha 10^-2…10^3) học trên tin học của từng fold s42 (trong 5.000 tin), dự đoán tin kiểm tra.
# So R² dự đoán ln(diện tích), ln(giá) và y = ln(giá/m²) từ vector đã che với từ vector chưa che.
# Chạy (sau w4_2b_nhung.py che và chua_che): python src/w4/w4_2b_do_che.py → results/w4/w4_2b_do_che.csv, log_w4_2b_do_che.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from sklearn.linear_model import RidgeCV
from sklearn.metrics import r2_score
from eval_lib import load_p1, ROOT

LOG = open(ROOT / "results/w4/log_w4_2b_do_che.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet", columns=["scope_row"])
dong = np.load(ROOT / "cache/w4/2b_vec_chua_che_5000_dong.npy")
Ech = np.load(ROOT / "cache/w4/2b_vec_che.npy")[dong]
Ecc = np.load(ROOT / "cache/w4/2b_vec_chua_che_5000.npy")
assert Ech.shape == Ecc.shape == (5000, 768)
b = load_p1().set_index("scope_row").loc[vb.scope_row.values[dong]]
area = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["area"]).area.values[vb.scope_row.values[dong]]
Y = {"ln(diện tích)": np.log(area), "ln(giá)": b.y.values + np.log(area), "y = ln(giá/m²)": b.y.values}
fold = b.fold_don_vi_s42.values
assert (fold >= 0).all()
rows = []
for ten_y, yy in Y.items():
    for ten_x, X in [("đã che", Ech), ("chưa che", Ecc)]:
        p = np.full(len(yy), np.nan)
        for f in np.unique(fold):
            tr, te = fold != f, fold == f
            mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-8
            m = RidgeCV(alphas=np.logspace(-2, 3, 12)).fit((X[tr] - mu) / sd, yy[tr])
            p[te] = m.predict((X[te] - mu) / sd)
        rows.append(dict(muc_tieu=ten_y, vector=ten_x, R2=r2_score(yy, p)))
R = pd.DataFrame(rows).pivot(index="muc_tieu", columns="vector", values="R2")
R["chênh (chưa che − đã che)"] = R["chưa che"] - R["đã che"]
R.to_csv(ROOT / "results/w4/w4_2b_do_che.csv", encoding="utf-8-sig")
say("R² ngoài fold của ridge trên 5.000 tin (5 fold s42):\n" + R.round(4).to_string())
LOG.close()

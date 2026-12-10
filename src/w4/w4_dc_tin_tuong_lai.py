# W4 đính chính (decision_log điểm 211): kịch bản tin tương lai, bỏ khỏi phần kiểm tra các tin có bản sao cùng tài sản ở phần học. PHÉP ĐO.
# Không học lại mô hình: chỉ đọc dự đoán ngoài fold đã lưu results/w2/oof_p1/v*__fold_thoi_gian.parquet. Chỉ phần CV.
# Chạy: python src/w4/w4_dc_tin_tuong_lai.py → results/w4/w4_dc_tin_tuong_lai.csv, log_w4_dc.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, read_oof, bootstrap_p1, metrics, ROOT

COL = "fold_thoi_gian"
LOG = open(ROOT / "results/w4/log_w4_dc.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

b = load_p1()
cv = b[b.tap == "cv"].reset_index(drop=True)
hoc = cv[cv[COL] == 0]; T = cv[cv[COL] == 1].reset_index(drop=True)
lo_ri = T.nhom_tai_san.isin(set(hoc.nhom_tai_san))
say(f"Phần kiểm tra T: {len(T):,} tin (đăng từ 01/01/2026). Tin có bản sao cùng tài sản ở phần học: {int(lo_ri.sum()):,} "
    f"({lo_ri.mean():.2%}), thuộc {T.nhom_tai_san[lo_ri].nunique():,} nhóm tài sản. T_sạch: {int((~lo_ri).sum()):,} tin")

P = {}
for v in ["v0", "v1", "v2", "v3", "v4", "v5", "v6"]:
    d = read_oof(f"results/w2/oof_p1/{v}__{COL}.parquet").set_index("scope_row").loc[T.scope_row]
    assert np.allclose(d.y.values, T.y.values) and d.pred.notna().all(), v
    P[v] = d.pred.values
rows = []
for ten, m in [("T (cũ)", np.ones(len(T), bool)), ("T_sạch (bỏ tin có bản sao ở phần học)", ~lo_ri.values)]:
    y = T.y.values[m]; bb = T[m]
    pr = {k: p[m] for k, p in P.items()}
    for v in pr:
        r = metrics(y, pr[v]); ci = bootstrap_p1(y, {v: pr[v]}, bb, "thoi_gian").iloc[0]
        rows.append(dict(tap=ten, n=int(m.sum()), chi_so=f"R² {v}", gia_tri=r["R2"], lo=ci.R2_lo, hi=ci.R2_hi))
    for ten_d, a, c in [("ΔR² tọa độ (v3 − v2)", "v3", "v2"), ("ΔR² OSM (v4 − v3)", "v4", "v3")]:
        bs = bootstrap_p1(y, {c: pr[c], a: pr[a]}, bb, "thoi_gian", base=c).set_index("mô_hình").loc[a]
        rows.append(dict(tap=ten, n=int(m.sum()), chi_so=ten_d, gia_tri=metrics(y, pr[a])["R2"] - metrics(y, pr[c])["R2"], lo=bs.dR2_lo, hi=bs.dR2_hi))
R = pd.DataFrame(rows)
W = R.pivot_table(index="chi_so", columns="tap", values="gia_tri", sort=False)
W["hiệu (sạch − cũ)"] = W.iloc[:, 1] - W.iloc[:, 0]
R.to_csv(ROOT / "results/w4/w4_dc_tin_tuong_lai.csv", index=False, encoding="utf-8-sig")
for r in R.itertuples():
    say(f"  {r.tap:40s} n {r.n:>6,} | {r.chi_so:22s} | {r.gia_tri:+.4f} [{r.lo:+.4f}; {r.hi:+.4f}]")
say("\nHiệu (T_sạch − T):\n" + W.round(4).to_string())
LOG.close()

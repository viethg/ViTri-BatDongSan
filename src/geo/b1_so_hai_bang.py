"""geo_b B1 — so giá VT1 QĐ 45/2025 với QĐ 59/2024 trên các tên đường khớp ở cả hai (QĐ 59 một đoạn).
Chạy từ thư mục gốc: python src/geo/b1_so_hai_bang.py   Ra: results/geo/b1_so_qd45_qd59.csv"""
import pandas as pd, numpy as np
a = pd.read_csv("results/geo/b1_khop_ten.csv"); b = pd.read_csv("results/geo/b1_khop_ten_qd45.csv")
m = a.merge(b, on=["pl", "key"], suffixes=("_59", "_45"))
m = m[m.gia_vt1_59.notna() & m.gia_vt1_45.notna() & (m.nhieu_doan_59 == False)].copy()
m["r"] = m.gia_vt1_45 / m.gia_vt1_59
print("so duong:", len(m), "| so tin:", int(m.n_tin_59.sum()))
print("ti so QD45/QD59 phan vi:", m.r.quantile([.05, .25, .5, .75, .95]).round(3).to_dict())
print("Spearman:", round(m[["gia_vt1_59", "gia_vt1_45"]].corr(method="spearman").iloc[0, 1], 3),
      "| Pearson log:", round(np.corrcoef(np.log(m.gia_vt1_59), np.log(m.gia_vt1_45))[0, 1], 3),
      "| ti so <0,95:", int((m.r < 0.95).sum()), "| >2:", int((m.r > 2).sum()))
m.to_csv("results/geo/b1_so_qd45_qd59.csv", index=False, encoding="utf-8-sig")

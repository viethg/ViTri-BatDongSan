# Phiên ba, sau Phần 1 (mô tả, làm SAU khi thấy AUC; nhật ký NK4): tên đường gần nhất của tin có phải "Hẻm/Kiệt/Ngõ…" không, theo Position.
# Chạy: python src/kaggle/kg2b_ten_duong_gan.py
import sys
sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd
from kg_lib import roads, load_scope
d = load_scope()
k = pd.read_parquet("data/interim/kaggle/kg2_khoang_cach.parquet")
assert (k.listing_id.values == d.listing_id.values).all()
R = roads(); ten = R[R.co_ten].reset_index(drop=True)
d["ten_gan"] = ten.ten.values[k.idx_ten.values]
d["gan_la_hem"] = d.ten_gan.str.match(r"(?i)^(hẻm|kiệt|ngõ)\b")
d["kc_ten"] = k.kc_ten.values
s = d[d.Position.isin(["Đường chính", "Trong hẻm"])]
print("Tỉ lệ tin có đường có tên gần nhất là 'Hẻm/Kiệt/Ngõ…' (n):")
print(s.groupby(["Property Type", "Position"]).gan_la_hem.agg(["mean", "size"]).round(3).to_string())
print("\nTrung vị khoảng cách (m) tới đường có tên gần nhất, theo (Position, gần nhất là hẻm?):")
print(s.groupby(["Position", "gan_la_hem"]).kc_ten.agg(["median", "size"]).round(1).to_string())

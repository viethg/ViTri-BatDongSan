# A1(c) geo_a: trích bảng hiệu ứng vi mô của "Đo B 28/11" (hồi quy hiệu ứng cố định đơn vị; results/w4/do_abc/). Không chạy lại.
# Chạy: python src/geo/a1c_do_b.py → results/geo/a1c_do_b.csv
import sys
sys.path.insert(0, "src/geo")
import pandas as pd
from a_lib import *

H = pd.read_csv(ROOT / "results/w4/do_abc/b_hedonic.csv", encoding="utf-8-sig")
L = pd.read_csv(ROOT / "results/w4/do_abc/b_hedonic_luat.csv", encoding="utf-8-sig")
T = H[(H.ban == "chính") & H.mo_hinh.isin(["M1", "M2", "M3"])][["mo_hinh", "mau", "bien", "pct", "pct_lo", "pct_hi", "n", "n_don_vi_nhan_dang", "n_bien"]]
ghi_csv(T, KQ / "a1c_do_b.csv"); ghi_csv(L, KQ / "a1c_do_b_luat.csv")
print(f"A1(c): {len(T)} dòng hiệu ứng (M1–M3, bản chính), {len(L)} luật đọc → results/geo/a1c_do_b.csv")

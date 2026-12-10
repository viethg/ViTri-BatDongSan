# Tạo fold cố định (seed 42); mọi lần so sánh mô hình đều dùng lại file này.
# Chạy: python W2/step_folds.py  → W2/eval/folds.parquet
import sys
sys.path.insert(0, "W2")
import numpy as np, pandas as pd
from sklearn.model_selection import KFold, GroupKFold
from eval_lib import load_base, SEED

b = load_base()
idx = np.arange(len(b))
F = pd.DataFrame({"scope_row": b.scope_row, "id": b.id})
for name, sp in [("fold_random", KFold(5, shuffle=True, random_state=SEED).split(idx)),
                 ("fold_unit", GroupKFold(5, shuffle=True, random_state=SEED).split(idx, groups=b.unit_cv)),
                 # theo phường: KHÔNG shuffle, vì bản shuffle cho fold lệch cỡ (2.854 đến 13.542 tin); bản này chia cân theo số tin
                 ("fold_ward", GroupKFold(5).split(idx, groups=b.phuong))]:
    v = np.zeros(len(b), int)
    for k, (_, te) in enumerate(sp):
        v[te] = k
    F[name] = v
F["fold_time"] = (b.thang_idx >= 7).astype(int).values      # 7 = 01/2026
F.to_parquet("W2/eval/folds.parquet")

print("Số tin:", len(F), "| đơn vị:", b.unit_cv.nunique(), "| phường:", b.phuong.nunique())
for s in ["fold_random", "fold_unit", "fold_ward"]:
    print(s, "cỡ fold:", F[s].value_counts().sort_index().tolist())
assert pd.DataFrame({"u": b.unit_cv, "f": F.fold_unit}).groupby("u").f.nunique().max() == 1
assert pd.DataFrame({"u": b.phuong, "f": F.fold_ward}).groupby("u").f.nunique().max() == 1
for k in range(5):
    print(f"  fold phường {k}:", sorted(b.phuong[F.fold_ward == k].unique()))
print("fold_time: huấn luyện", int((F.fold_time == 0).sum()), "| kiểm tra", int((F.fold_time == 1).sum()))
print("Tháng đăng (0 = 06/2025):", b.thang_idx.min(), "→", b.thang_idx.max())

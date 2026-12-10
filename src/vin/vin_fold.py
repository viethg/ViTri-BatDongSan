# Vinhomes V3, phần sau tập khóa (tách khỏi src/vin/vin_pham_vi.py: script đó dừng ở dòng đếm tin gần trùng vì lỗi kiểu, SAU khi đã ghi tập khóa và df_scope_vin).
# Không dựng lại tập khóa: đọc df_scope_vin.parquet; kiểm md5 tập khóa khớp log; đếm tin gần trùng (đã sửa lỗi) và dựng fold.
# Chạy: python src/vin/vin_fold.py → results/vin/vin_folds.parquet; ghi tiếp results/vin/log_vin_pham_vi.txt
import hashlib, sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/lib")
import p1_lib as L
SEED = 42
LOG = open("results/vin/log_vin_pham_vi.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
md5 = lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()
LOCK = "data/lockbox/vin_lockbox_ids.csv"
assert md5(LOCK) == "2fe70b3639dabc8a67c4cca2f034dd51" and md5("data/processed/df_scope_vin.parquet") == "a9f9e266674d165e16f2fa80ab481751"
S = pd.read_parquet("data/processed/df_scope_vin.parquet")
assert set(S.id[S.tap == "khoa"]) == set(pd.read_csv(LOCK, usecols=["id"], encoding="utf-8-sig").id)
say("(tiếp, src/vin/vin_fold.py) md5 tập khóa và df_scope_vin khớp; tập id 'khoa' trùng file tập khóa")
k_, c_ = (S.tap == "khoa").values, (S.tap == "cv").values
title = S["name"].map(L.norm_title)
desc = S.description.map(lambda s: L.norm_text(s, keep_digits=True)); tn = title
gk = lambda keys, m: set(k for k, mm in zip(keys, m) if mm and k)
d_k, d_c = gk([d if len(d) >= 50 else "" for d in desc], k_), gk([d if len(d) >= 50 else "" for d in desc], c_)
t_k, t_c = gk(tn, k_), gk(tn, c_)
nd = int(sum((len(d) >= 50 and d in d_c) or (bool(t) and t in t_c) for d, t, kk in zip(desc, tn, k_) if kk))
say(f"  Tin tập khóa có bản gần trùng (mô tả chuẩn hóa ≥ 50 ký tự hoặc tiêu đề chuẩn hóa giống hệt) ở phần CV: {nd} / {int(k_.sum()):,}")

# ---------- 7. fold (phần CV) ----------
F = pd.DataFrame({"id": S.id, "tap": S.tap, "ro_pk": S.ro_pk})
cvr = (S.tap == "cv").values & (S.ro_pk.values == 1); cva = (S.tap == "cv").values
for s in range(42, 47):
    F[f"fold_pk_s{s}"] = -1; F.loc[cvr, f"fold_pk_s{s}"] = L.greedy_folds(S.nhom_pk.values[cvr], seed=s)
F["fold_dt"] = -1; F.loc[cva, "fold_dt"] = L.greedy_folds(S.nhom_dt.values[cva], seed=SEED)
F["fold_ts_s42"] = -1; F.loc[cva, "fold_ts_s42"] = L.greedy_folds(S.nhom_tai_san.values[cva], seed=SEED)
for col, grp, m in [("fold_pk_s42", "nhom_pk", cvr), ("fold_dt", "nhom_dt", cva), ("fold_ts_s42", "nhom_tai_san", cva)]:
    assert pd.DataFrame({"g": S[grp].values[m], "f": F[col].values[m]}).groupby("g").f.nunique().max() == 1
    sz = F.loc[m, col].value_counts().sort_index()
    say(f"  {col}: {int(m.sum()):,} tin, {len(set(S[grp].values[m]))} nhóm; cỡ fold {sz.tolist()}")
    if col in ("fold_pk_s42", "fold_dt"):
        lv = "phan_khu" if col == "fold_pk_s42" else "dai_do_thi"
        for f_ in sorted(sz.index): say(f"     fold {f_}: " + ", ".join(sorted(set(S[lv].values[m][F[col].values[m] == f_]))))
F.to_parquet("results/vin/vin_folds.parquet")
say(f"  md5 results/vin/vin_folds.parquet: {md5('results/vin/vin_folds.parquet')}")
LOG.close()

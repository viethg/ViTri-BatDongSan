# Giai đoạn 1: md5 của mọi file tầng 1 (hậu tố/tiền tố _p1, p1_, cùng lockbox_ids, protected_ids) → results/w2/manifest_p1.csv.
# PROTOCOL 4.3–4.4: dữ liệu lớn không vào git; md5 dùng để kiểm hai lần chạy dùng cùng df_scope_p1 / groups_p1 / folds_p1.
# Chạy: python src/w2/p1_manifest.py
import glob, hashlib, datetime
from pathlib import Path
import pandas as pd

pats = ["data/processed/*_p1.*", "data/interim/*_p1.*", "src/w2/p1_*.py", "src/lib/p1_*.py", "results/w2/*_p1.*", "results/w2/p1_*", "results/w2/log_p1_*", "W2/eval/lockbox_ids.csv", "results/w2/protected_ids.csv",
        "figures/fig_p1_*", "results/w2/audit/p1_*",
        # giai đoạn 2
        "results/w2/fig_p1_*", "data/interim/sat/*_p1.*", "cache/w2/*_p1.*", "src/lib/regex_extract.py", "src/lib/features.py", "src/lib/eval_lib.py",
        # giai đoạn 3
        "results/w2/oof_p1/*", "results/w2/registry.csv", "results/w2/p1_ladder_*",
        # giai đoạn 4
        "results/w2/bang_chung_tuan2.md"]
files = sorted({f.replace("\\", "/") for p in pats for f in glob.glob(p)} - {"results/w2/manifest_p1.csv"})
rows = []
for f in files:
    b = Path(f).read_bytes()
    rows.append(dict(path=f, bytes=len(b), md5=hashlib.md5(b).hexdigest(),
                     mtime=datetime.datetime.fromtimestamp(Path(f).stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")))
M = pd.DataFrame(rows)
M.to_csv("results/w2/manifest_p1.csv", index=False, encoding="utf-8-sig")
print(M.to_string(index=False))

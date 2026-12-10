# w5 Bước 1a (2): chạy regex đặc điểm (src/w5/regex_dac_diem.py) trên tiêu đề + mô tả của MỌI tin (không dùng giá).
# Chạy: python src/w5/c1a_regex.py → data/processed/w5/dac_diem_regex.parquet, results/w5/log_c1a_regex.txt
import hashlib, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "src/w5")
import regex_dac_diem as R

F_IN, MD5_IN = Path("data/processed/w5/df_cc_b0b.parquet"), "a938b43155983dedacefe74d69b996a4"
F_OUT, F_LOG = Path("data/processed/w5/dac_diem_regex.parquet"), Path("results/w5/log_c1a_regex.txt")

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def _lam(cap): return [R.doc_tat_ca(a, b) for a, b in cap]

def main():
    LOG = open(F_LOG, "w", encoding="utf-8")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
    m = md5(F_IN); say(f"===== w5 Bước 1a (2): regex đặc điểm ({time.strftime('%Y-%m-%d %H:%M')}) =====\n  đầu vào {F_IN.as_posix()} md5 {m}"); assert m == MD5_IN
    S = pd.read_parquet(F_IN, columns=["id", "tinh", "phan", "name", "description"])
    cap = list(zip(S["name"].values, S.description.values)); k = 2000
    t0 = time.time()
    with Pool(6) as p: out = p.map(_lam, [cap[i:i + k] for i in range(0, len(cap), k)])
    F = pd.DataFrame([o for part in out for o in part]); F.insert(0, "id", S.id.values)
    for c in ["tang_so", "chiet_khau_pct", "nam_ban_giao"]: F[c] = pd.to_numeric(F[c], errors="coerce")
    say(f"  {len(F):,} tin, {time.time() - t0:.0f} s")
    F.to_parquet(F_OUT, index=False)
    say("\n--- Tỉ lệ giá trị theo tỉnh (mọi tin; chưa đo độ đúng, chờ nhãn tay) ---")
    for c in R.COT + ["so_uu_diem"]:
        for t in ["Hà Nội", "Hồ Chí Minh"]:
            x = F[c][S.tinh.values == t]
            if c in ("tang_so", "chiet_khau_pct", "nam_ban_giao"):
                v = x.dropna()
                say(f"  {c:15s} {t:12s}: có giá trị {len(v):,} ({len(v) / len(x):.1%})" + (f"; trung vị {v.median():.0f}; p10–p90 {v.quantile(.1):.0f}–{v.quantile(.9):.0f}" if len(v) else ""))
            else:
                vc = x.value_counts(normalize=True)
                say(f"  {c:15s} {t:12s}: " + "; ".join(f"{k} {v:.1%}" for k, v in vc.items()))
    for t in ["Hà Nội", "Hồ Chí Minh"]:
        x = F.do_dai_mo_ta[S.tinh.values == t]; say(f"  do_dai_mo_ta   {t:12s}: trung vị {x.median():.0f} ký tự; p10–p90 {x.quantile(.1):.0f}–{x.quantile(.9):.0f}; rỗng {int((x == 0).sum())}")
    say(f"\n  Ghi {F_OUT.as_posix()} md5 {md5(F_OUT)}; regex_dac_diem.py md5 {md5(Path('src/w5/regex_dac_diem.py'))}")
    LOG.close()

if __name__ == "__main__":
    main()

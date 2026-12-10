# W4 2b, nhúng văn bản (decision_log điểm 221–222, 225). PHÉP ĐO; chưa chạy phép thử.
# Chỉ phần CV. Chỉ đọc mô hình có sẵn trong bộ nhớ đệm (HF_HUB_OFFLINE=1). Vector lưu ở cache/w4/ (không vào git).
# Chạy:
#   python src/w4/w4_2b_nhung.py che      → cache/w4/2b_vec_che.npy (43.187 × 768, theo thứ tự cache/w4/2b_van_ban_che.parquet), results/w4/log_w4_2b_nhung_che.txt
#   python src/w4/w4_2b_nhung.py chua_che → cache/w4/2b_vec_chua_che_5000.npy + chỉ số dòng (điểm 225), results/w4/log_w4_2b_nhung_chua_che.txt
# Lưu từng phần vào cache/w4/2b_nhung_<chế độ>/ để chạy tiếp được nếu bị ngắt.
import os, sys, time, unicodedata
os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["TRANSFORMERS_OFFLINE"] = "1"
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from pyvi import ViTokenizer
from sentence_transformers import SentenceTransformer
from eval_lib import SEED, ROOT

CHE_DO = sys.argv[1]
assert CHE_DO in ("che", "chua_che")
CACHE = ROOT / "cache/w4"; PART = CACHE / f"2b_nhung_{CHE_DO}"; PART.mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / f"results/w4/log_w4_2b_nhung_{CHE_DO}.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

d = pd.read_parquet(CACHE / "2b_van_ban_che.parquet")
if CHE_DO == "che":
    van_ban = d.van_ban.values
    dong = np.arange(len(d))
else:
    dong = np.sort(np.random.default_rng(SEED).choice(len(d), 5000, replace=False))
    S = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["name", "description"]).iloc[d.scope_row.values[dong]]
    van_ban = np.array([unicodedata.normalize("NFC", t) for t in (S["name"].fillna("").astype(str) + " . " + S.description.fillna("").astype(str)).values])
    np.save(CACHE / "2b_vec_chua_che_5000_dong.npy", dong)

t0 = time.time()
seg = [ViTokenizer.tokenize(t) for t in van_ban]
m = SentenceTransformer("dangvantuan/vietnamese-embedding", device="cpu")
m.max_seq_length = 256
n_tok = np.array([len(x) for x in m.tokenizer(seg, add_special_tokens=True)["input_ids"]])
say(f"[{time.strftime('%H:%M')}] {CHE_DO}: {len(seg):,} văn bản; tách từ {time.time() - t0:.0f} giây; token trung vị {np.median(n_tok):.0f}, p90 {np.percentile(n_tok, 90):.0f}; "
    f"bị cắt ở 256 token: {(n_tok > 256).mean():.1%}")
thu_tu = np.argsort(np.minimum(n_tok, 256), kind="stable")    # sắp theo độ dài để giảm phần đệm; trả về thứ tự gốc ở cuối
LO = 1000
E = np.zeros((len(seg), 768), dtype=np.float32)
t1 = time.time()
for k, a in enumerate(range(0, len(seg), LO)):
    f = PART / f"{k:03d}.npy"
    idx = thu_tu[a:a + LO]
    if f.exists():
        E[idx] = np.load(f); continue
    v = m.encode([seg[i] for i in idx], batch_size=32, show_progress_bar=False, convert_to_numpy=True).astype(np.float32)
    np.save(f, v); E[idx] = v
    xong = min(a + LO, len(seg))
    say(f"[{time.strftime('%H:%M')}] lô {k + 1}/{-(-len(seg) // LO)}: {xong:,}/{len(seg):,} ({time.time() - t1:.0f} giây đã chạy)")
assert np.isfinite(E).all() and (np.abs(E).sum(1) > 0).all()
np.save(CACHE / ("2b_vec_che.npy" if CHE_DO == "che" else "2b_vec_chua_che_5000.npy"), E)
say(f"[{time.strftime('%H:%M')}] Xong {E.shape}; tổng {(time.time() - t0) / 60:.0f} phút")
LOG.close()

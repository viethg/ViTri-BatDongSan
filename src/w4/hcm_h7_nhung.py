# TP. HCM h7, nhúng văn bản đã che (decision_log điểm 303). Chép nguyên cách nhúng của src/w4/w4_2b_nhung.py (chế độ "che"):
# vietnamese-embedding, tách từ pyvi, max_seq_length 256, CPU, lô 1.000 văn bản lưu từng phần để chạy tiếp được. Chỉ phần CV TP. HCM.
# Chỉ đọc mô hình có sẵn trong bộ nhớ đệm (HF_HUB_OFFLINE=1). Vector ở cache/w4/hcm/ (không vào git).
# Chạy: python src/w4/hcm_h7_nhung.py → cache/w4/hcm/h7_vec_che.npy (theo thứ tự cache/w4/hcm/h7_van_ban_che.parquet), results/w4/log_hcm_h7_nhung.txt
import os, sys, time
os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["TRANSFORMERS_OFFLINE"] = "1"
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from pyvi import ViTokenizer
from sentence_transformers import SentenceTransformer
from eval_lib import SEED, ROOT

CACHE = ROOT / "cache/w4/hcm"; PART = CACHE / "h7_nhung"; PART.mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / "results/w4/log_hcm_h7_nhung.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

van_ban = pd.read_parquet(CACHE / "h7_van_ban_che.parquet").van_ban.values
t0 = time.time()
seg = [ViTokenizer.tokenize(t) for t in van_ban]
m = SentenceTransformer("dangvantuan/vietnamese-embedding", device="cpu")
m.max_seq_length = 256
n_tok = np.array([len(x) for x in m.tokenizer(seg, add_special_tokens=True)["input_ids"]])
say(f"[{time.strftime('%H:%M')}] h7: {len(seg):,} văn bản; tách từ {time.time() - t0:.0f} giây; token trung vị {np.median(n_tok):.0f}, p90 {np.percentile(n_tok, 90):.0f}; "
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
np.save(CACHE / "h7_vec_che.npy", E)
say(f"[{time.strftime('%H:%M')}] Xong {E.shape}; tổng {(time.time() - t0) / 60:.0f} phút")
LOG.close()

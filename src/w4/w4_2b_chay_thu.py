# W4 2b, chạy thử 500 tin (decision_log điểm 215; PHÉP ĐO): tỉ lệ văn bản đã che bị cắt ở 256 token và tốc độ nhúng trên CPU, mô hình vietnamese-embedding.
# Chỉ đọc mô hình có sẵn trong bộ nhớ đệm (HF_HUB_OFFLINE=1). Chạy: python src/w4/w4_2b_chay_thu.py → results/w4/log_w4_2b_chay_thu.txt
import os, sys, time
os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["TRANSFORMERS_OFFLINE"] = "1"
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from pyvi import ViTokenizer
from sentence_transformers import SentenceTransformer
from eval_lib import SEED, ROOT

LOG = open(ROOT / "results/w4/log_w4_2b_chay_thu.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
d = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet")
i = np.random.default_rng(SEED).choice(len(d), 500, replace=False)
t0 = time.time(); seg = [ViTokenizer.tokenize(t) for t in d.van_ban.values[i]]; t_seg = time.time() - t0
m = SentenceTransformer("dangvantuan/vietnamese-embedding", device="cpu")
m.max_seq_length = 256                                          # PhoBERT: max_position_embeddings 258
n_tok = np.array([len(m.tokenizer(s, add_special_tokens=True)["input_ids"]) for s in seg])
cat = (n_tok > 256).mean()
t0 = time.time(); E = m.encode(seg, batch_size=32, show_progress_bar=False); t_emb = time.time() - t0
say(f"Chạy thử 500 tin (seed 42), văn bản đã che, tách từ pyvi: số token trung vị {np.median(n_tok):.0f}, p90 {np.percentile(n_tok, 90):.0f}, p99 {np.percentile(n_tok, 99):.0f}")
say(f"Tỉ lệ bị cắt ở 256 token: {cat:.1%} (ngưỡng đổi sang bge-m3: > 20%) → {'ĐỔI sang bge-m3' if cat > 0.20 else 'giữ vietnamese-embedding'}")
say(f"Vector {E.shape}; tách từ {t_seg:.1f} giây, nhúng {t_emb:.1f} giây ({500 / t_emb:.1f} tin/giây) → ước toàn phần CV 43.187 tin: {43187 / (500 / (t_emb + t_seg)) / 60:.0f} phút")
LOG.close()

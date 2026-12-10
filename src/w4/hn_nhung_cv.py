# Hà Nội: nhúng văn bản đã che PHẦN CV (decision_log điểm 398). Chuẩn bị cho 2 PT mô tả (hn_pca, hn_pca_7e); không đổi bậc cuối hn_7e.
# CHỈ phần CV: đọc cache/w4/hn/van_ban_che.parquet (do src/w4/hn_che.py tạo, chỉ phần CV); kiểm mọi id có tap == "cv". KHÔNG nhúng tập khóa Hà Nội.
# Cấu hình nhúng như TP. HCM (đoạn nhúng của src/w4/che_nhung_tap_khoa.py, tức src/w4/hcm_h7_nhung.py): dangvantuan/vietnamese-embedding, pyvi,
# 256 token, CPU, sắp theo số token, lô 1.000 lưu từng phần ở cache/w4/hn/nhung_cv/ (chạy lại thì bỏ qua lô đã có), HF_HUB_OFFLINE.
# Chạy: python src/w4/hn_nhung_cv.py → cache/w4/hn/vec_che.npy (cùng thứ tự với van_ban_che.parquet); log results/w4/hn/log_hn_nhung_cv.txt
import os, sys, time
os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["TRANSFORMERS_OFFLINE"] = "1"
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import ROOT

CACHE = ROOT / "cache/w4/hn"; PART = CACHE / "nhung_cv"; PART.mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / "results/w4/hn/log_hn_nhung_cv.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | nhúng văn bản đã che PHẦN CV Hà Nội (điểm 398) =====")
vb = pd.read_parquet(CACHE / "van_ban_che.parquet")
F = pd.read_parquet(ROOT / "results/w4/hn/hn_folds.parquet")
tap = F.set_index("id").tap.loc[vb.id.values].values
assert (tap == "cv").all(), "có tin không thuộc phần CV: dừng"
assert len(vb) == int((F.tap == "cv").sum()) and vb.id.is_unique
da = vb.van_ban.values
say(f"Phần CV Hà Nội: {len(da):,} văn bản (mọi id thuộc phần CV; không có tin tập khóa)")

# ---------- nhúng: NGUYÊN VĂN đoạn nhúng của che_nhung_tap_khoa.py (chỉ đổi PART/CACHE ở trên) ----------
from pyvi import ViTokenizer
from sentence_transformers import SentenceTransformer
t0 = time.time()
seg = [ViTokenizer.tokenize(t) for t in da]
m = SentenceTransformer("dangvantuan/vietnamese-embedding", device="cpu"); m.max_seq_length = 256
n_tok = np.array([len(x) for x in m.tokenizer(seg, add_special_tokens=True)["input_ids"]])
say(f"[{time.strftime('%H:%M')}] tách từ {time.time() - t0:.0f} giây; token trung vị {np.median(n_tok):.0f}; bị cắt ở 256 token: {(n_tok > 256).mean():.1%}")
thu_tu = np.argsort(np.minimum(n_tok, 256), kind="stable"); LO = 1000
E = np.zeros((len(seg), 768), dtype=np.float32); t1 = time.time()
for kk, s0 in enumerate(range(0, len(seg), LO)):
    f = PART / f"{kk:03d}.npy"; idx = thu_tu[s0:s0 + LO]
    if f.exists(): E[idx] = np.load(f); continue
    v = m.encode([seg[i] for i in idx], batch_size=32, show_progress_bar=False, convert_to_numpy=True).astype(np.float32)
    np.save(f, v); E[idx] = v
    say(f"[{time.strftime('%H:%M')}] lô {kk + 1}/{-(-len(seg) // LO)}: {min(s0 + LO, len(seg)):,}/{len(seg):,} ({time.time() - t1:.0f} giây)")
assert np.isfinite(E).all() and (np.abs(E).sum(1) > 0).all()
np.save(CACHE / "vec_che.npy", E)
say(f"[{time.strftime('%H:%M')}] Xong {E.shape}; tổng {(time.time() - t0) / 60:.0f} phút")
LOG.close()

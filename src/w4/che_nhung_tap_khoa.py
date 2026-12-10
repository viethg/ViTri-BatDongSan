# Tuần 6: che và nhúng văn bản TẬP KHÓA (decision_log điểm 334; docs/w4/DANH_SACH_CHAM_TUAN6.md mục 1, 5).
# Luật che lấy NGUYÊN VĂN từ src/w4/w4_2b_che.py (đọc mã nguồn, exec đoạn định nghĩa), không chép tay.
# Chỉ cổng tự động: (a) còn chữ số, (b) còn đơn vị (rõ, hoặc mơ hồ đứng ngay sau số), (c') còn chuỗi số viết bằng chữ có mươi/mười/trăm/rưỡi/lăm/linh/lẻ.
# KHÔNG in, không lưu ngoài cache bất kỳ văn bản nào. Cổng nào khác 0: chỉ ghi SỐ LƯỢNG, dừng (mã thoát 3), không nhúng.
# Nhúng: như src/w4/hcm_h7_nhung.py (vietnamese-embedding, pyvi, 256 token, CPU, lô 1.000 lưu từng phần, HF_HUB_OFFLINE).
# Chung cư (điểm 385): "cc" chỉ che và chạy cổng, KHÔNG nhúng (c3_7e không dùng vector); lưu cache/w4/cc_khoa/van_ban_che.parquet.
# Hà Nội (điểm 374): "hn" chỉ che và chạy cổng, KHÔNG nhúng (hn_7e không dùng vector); lưu cache/w4/hn_khoa/van_ban_che.parquet.
# Chạy: python src/w4/che_nhung_tap_khoa.py hcm|dn|hn|cc → cache/w4/<tp>/van_ban_che.parquet, vec_che.npy; results/w4/log_che_nhung_<tp>.txt
import os, sys, re, time, unicodedata
os.environ["HF_HUB_OFFLINE"] = "1"; os.environ["TRANSFORMERS_OFFLINE"] = "1"
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import ROOT, load_p1

TP = sys.argv[1]; assert TP in ("hcm", "dn", "hn", "cc")
CACHE = ROOT / "cache/w4" / ({"hn": "hn_khoa", "cc": "cc_khoa"}.get(TP, TP)); PART = CACHE / "nhung"; PART.mkdir(parents=True, exist_ok=True)
(ROOT / "results/w4").mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / f"results/w4/log_che_nhung_{TP}.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

# ---------- luật che: đoạn nguyên văn của w4_2b_che.py ----------
src = open(ROOT / "src/w4/w4_2b_che.py", encoding="utf-8").read()
i = src.index("def che(t):"); j = src.index("\n    return t\n", i) + len("\n    return t\n"); doan = src[src.index('SO = "<số>"'):j]   # đã kiểm: giống hcm_h7_che.che
g = {"re": re, "unicodedata": unicodedata}; exec(doan, g)
che, RE_DV_RO, RE_DV_MO, RE_CHUOI, CO_SO_THAT = g["che"], g["RE_DV_RO"], g["RE_DV_MO"], g["RE_CHUOI"], g["CO_SO_THAT"]
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | tập khóa {TP} | luật che lấy từ src/w4/w4_2b_che.py ({len(doan)} ký tự mã) =====")

# ---------- văn bản tập khóa (tên + " . " + mô tả, như phần CV) ----------
if TP == "dn":
    b = load_p1(); k = b[b.tap == "khoa"].reset_index(drop=True)
    S = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["name", "description"]).iloc[k.scope_row.values]
    khoa = pd.DataFrame({"scope_row": k.scope_row.values, "id": k.id.values})
elif TP == "cc":
    d = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet", columns=["id", "name", "description", "tap"])
    F = pd.read_parquet(ROOT / "results/w4/cc_folds.parquet"); assert (F.id.values == d.id.values).all() and (F.tap.values == d.tap.values).all()
    S = d[(d.tap == "khoa").values].reset_index(drop=True); khoa = pd.DataFrame({"id": S.id.values})
else:
    d = pd.read_parquet(ROOT / ("data/processed/df_scope_hn.parquet" if TP == "hn" else "data/processed/df_scope_hcm.parquet"), columns=["id", "name", "description"])
    F = pd.read_parquet(ROOT / ("results/w4/hn/hn_folds.parquet" if TP == "hn" else "results/w4/hcm_folds.parquet")); assert (F.id.values == d.id.values).all()
    S = d[(F.tap == "khoa").values].reset_index(drop=True); khoa = pd.DataFrame({"id": S.id.values})
goc = (S["name"].fillna("").astype(str) + " . " + S.description.fillna("").astype(str)).values
da = np.array([che(t) for t in goc]); del goc
a = int(sum(bool(re.search(r"\d", t)) for t in da))
b_ro = int(sum(bool(RE_DV_RO.search(t)) for t in da)); b_mo = int(sum(bool(RE_DV_MO.search(t)) for t in da))
c_that = int(sum(any(CO_SO_THAT.search(m.group(0)) for m in RE_CHUOI.finditer(t)) for t in da))
say(f"Tập khóa {TP}: {len(da):,} văn bản. Cổng tự động: (a) còn chữ số {a}; (b) còn đơn vị rõ {b_ro}, đơn vị mơ hồ sau số {b_mo}; (c') chuỗi số bằng chữ {c_that}")
if a or b_ro or b_mo or c_that:
    say("DỪNG: có cổng khác 0. Chỉ báo số lượng; không in văn bản, không nhúng.")
    LOG.close(); sys.exit(3)
khoa["van_ban"] = da
khoa.to_parquet(CACHE / "van_ban_che.parquet")
say("Cổng tự động đều bằng 0. Đã lưu văn bản đã che vào cache (không vào git)." + (" Không nhúng." if TP in ("hn", "cc") else " Bắt đầu nhúng."))
if TP in ("hn", "cc"):
    LOG.close(); sys.exit(0)

# ---------- nhúng (như hcm_h7_nhung.py) ----------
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

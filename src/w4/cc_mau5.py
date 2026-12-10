# W4 chung cư, mẫu kiểm 5 cho luật gán dự án bản 2 (decision_log điểm 242–243). PHÉP ĐO.
# Bước "rut": rút 30 tin mới (seed 45) cùng tổng thể với mẫu 4, bỏ 30 tin của mẫu 4 → cache/w4/chung_cu/cc_doc_mau5.txt (KHÔNG in lựa chọn của luật).
# Bước "cham": đọc nhãn tay data/labels/w4/cc_nhan_mau5.csv (ghi TRƯỚC khi chấm), chạy luật, chấm; xuất 10 tin (seed 42) để người dùng đọc chéo.
# Chạy: python src/w4/cc_mau5.py rut | cham → results/w4/log_cc_mau5.txt, cache/w4/chung_cu/cc_doc_cheo_mau5_10.txt
import re, sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd

CHE_DO = sys.argv[1]
CACHE = Path("cache/w4/chung_cu")
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()
def bo_dau(x):
    x = unicodedata.normalize("NFD", NFC(x).lower()); return "".join(c for c in x if unicodedata.category(c) != "Mn").replace("đ", "d")
def norm_proj(x):                                                   # như src/w4/cc_chuan_bi.py
    x = bo_dau(x)
    x = re.sub(r"\b(khu do thi|kdt|khu dan cu|kdc|khu can ho|can ho|chung cu|du an|toa nha|toa|block|the|khu|da nang|danang)\b", " ", x)
    return re.sub(r"[^a-z0-9]+", " ", x).strip()
nt = lambda s: " " + re.sub(r"[^a-z0-9]+", " ", bo_dau(s)) + " "

T = pd.read_parquet(CACHE / "cc_tong_the_mau4.parquet")
raw = pd.read_parquet("data/raw/danang_raw.parquet", columns=["name", "description", "street_name", "ward_name"])
pool = np.flatnonzero(((T.loai == "chỉ nhắc dự án khác") & ~T.trong_mau4).values)
chon = np.random.default_rng(45).choice(pool, 30, replace=False)
S = T.iloc[chon].reset_index(drop=True)

if CHE_DO == "rut":
    with open(CACHE / "cc_doc_mau5.txt", "w", encoding="utf-8") as fh:
        print("Mẫu 5: 30 tin mới (seed 45), cùng tổng thể với mẫu 4. Nhãn: dự án đúng của tin (khóa chuẩn hóa) hoặc 'không rõ'.\n", file=fh)
        for k, r in enumerate(S.itertuples(), 1):
            x = raw.loc[r.raw_row]
            print(f"===== M5-{k}/30 | raw_row {r.raw_row} | cột dự án: {r.cot_du_an} | {x.street_name} / {x.ward_name} | văn bản nhắc: {r.van_ban_nhac} =====", file=fh)
            print(f"     tiêu đề: {' '.join(str(x['name']).split())[:200]}", file=fh)
            print(f"     mô tả  : {' '.join(str(x.description).split())[:600]}\n", file=fh)
    print(f"tổng thể {len(pool):,} tin (đã bỏ 30 tin mẫu 4); đã ghi {CACHE / 'cc_doc_mau5.txt'}")
    sys.exit(0)

# ---------- chấm ----------
LOG = open("results/w4/log_cc_mau5.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
N = pd.read_csv("data/labels/w4/cc_nhan_mau5.csv", encoding="utf-8-sig")
assert list(N.raw_row) == list(S.raw_row), "nhãn không khớp mẫu"
# K = 60 dự án ≥ 10 tin của bản đầu (file đã xuất lần chạy trước; giữ bản đầu ở cc_du_an_dinh_vi_ban1.csv)
B1 = CACHE / "cc_du_an_dinh_vi_ban1.csv"
keys = list(pd.read_csv(B1).ten_chuan_hoa)
assert len(keys) == 60
KR = [k for k in keys if (len(k.split()) >= 2 or len(k) >= 7) and k != "downtown"]
def luat(t, col):
    h = [k for k in KR if f" {k} " in t]
    if len(h) == 1: return h[0]
    return norm_proj(col) if col else "(đường × phường)"
S["luat"] = [luat(nt(str(raw.loc[r]["name"]) + " " + str(raw.loc[r].description)), c) for r, c in zip(S.raw_row, S.cot_du_an)]
S["nhan"] = N.du_an_dung.fillna("").values
ro = S.nhan != ""
dung = (S.luat == S.nhan)[ro]
say(f"Mẫu 5 (decision_log điểm 243): 30 tin; nhãn rõ {int(ro.sum())}; luật bản 2 chọn đúng {int(dung.sum())}/{int(ro.sum())} = {dung.mean():.0%} "
    f"(ngưỡng 80%) → {'ĐẠT' if dung.mean() >= 0.8 else 'KHÔNG ĐẠT'}")
say(f"Giữ nguyên cột thì đúng {int((S.cot_du_an.map(norm_proj) == S.nhan)[ro].sum())}/{int(ro.sum())}")
for r in S[ro & (S.luat != S.nhan)].itertuples():
    say(f"   sai: raw_row {r.raw_row} | cột {norm_proj(r.cot_du_an)} | nhãn {r.nhan} | luật {r.luat}")
i10 = sorted(np.random.default_rng(42).choice(30, 10, replace=False))
src = open(CACHE / "cc_doc_mau5.txt", encoding="utf-8").read()
bl = re.findall(r"(===== M5-(\d+)/30 .*?)(?=\n===== M5|\Z)", src, re.S)
with open(CACHE / "cc_doc_cheo_mau5_10.txt", "w", encoding="utf-8") as fh:
    print("Đọc chéo mẫu 5: 10 tin ngẫu nhiên (seed 42) trong 30, kèm nhãn LLM và lựa chọn của luật. Ghi lại tin nào bạn thấy nhãn sai.\n", file=fh)
    for i in i10:
        r = S.iloc[i]
        print(f"NHÃN LLM: {r.nhan or '(không rõ)'} | LUẬT CHỌN: {r.luat} | {'khớp' if r.nhan == r.luat else ('—' if not r.nhan else 'LỆCH')}\n{bl[i][0].strip()}\n", file=fh)
say("Đã ghi cache/w4/chung_cu/cc_doc_cheo_mau5_10.txt")
LOG.close()

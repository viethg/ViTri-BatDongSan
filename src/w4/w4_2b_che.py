# W4 2b, bước che nhãn và cổng kiểm (decision_log điểm 215–216). PHÉP ĐO; chưa nhúng, chưa chạy phép thử.
# Chỉ phần CV. Văn bản đã che lưu ở cache/w4/ (không vào git).
# Chạy: python src/w4/w4_2b_che.py → cache/w4/2b_van_ban_che.parquet, cache/w4/2b_doc_50.txt, cache/w4/2b_cong_d_10_tin.txt, results/w4/log_w4_2b_che.txt
import sys, re, unicodedata
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import load_p1, SEED, ROOT

CACHE = ROOT / "cache/w4"; CACHE.mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / "results/w4/log_w4_2b_che.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

SO = "<số>"
SO_CHU = r"(?:không|một|mốt|hai|ba|bốn|tư|năm|lăm|sáu|bảy|bẩy|tám|chín|mười|mươi|trăm|linh|lẻ|rưỡi|nửa)"
DV_RO = r"(?:tỷ|tỉ|triệu|trieu|nghìn|ngàn|vnđ|vnd|m2|m²|mét\s+vuông|met\s+vuong)"          # đơn vị không mơ hồ: che mọi chỗ
DV_MO = r"(?:ty|tr|đồng|đ|ha|sào|công|mét)"                                              # mơ hồ ("công viên", "hợp đồng"): chỉ che khi đứng ngay sau số
# Mở rộng sau cổng (c), lần chạy 1 (ví dụ lộ thật: "Sáu mươi ba mét"): chuỗi ≥ 2 từ số liền nhau có chứa mươi/mười/trăm/rưỡi/lăm/linh/lẻ,
# hoặc đứng ngay trước "mét", được che cả chuỗi.
RE_CHUOI = re.compile(r"(?<![\wÀ-ỹ])" + SO_CHU + r"(?:\s+" + SO_CHU + r")+(?![\wÀ-ỹ])", re.I)
CO_SO_THAT = re.compile(r"(?<![\wÀ-ỹ])(?:mươi|mười|trăm|rưỡi|lăm|linh|lẻ)(?![\wÀ-ỹ])", re.I)
B, E = r"(?<![\wÀ-ỹ])", r"(?![\wÀ-ỹ²])"
RE_SO = re.compile(r"\S*\d\S*")
RE_DV_RO = re.compile(B + DV_RO + E, re.I)
RE_DV_MO = re.compile(r"(" + re.escape(SO) + r"|" + B + SO_CHU + E + r")(\s*)" + B + DV_MO + E, re.I)
RE_CHU_GAN_DV = re.compile(B + SO_CHU + E + r"(?=(?:\s+\S+){0,2}\s+<đv>)|(?<=<đv>)(?:\s+\S+){0,2}?\s+" + SO_CHU + E, re.I)


def che(t):
    t = unicodedata.normalize("NFC", t)
    t = RE_SO.sub(SO, t)                                          # bước 2: token có chữ số
    t = RE_CHUOI.sub(lambda m: SO if (CO_SO_THAT.search(m.group(0)) or re.match(r"\s+mét", t[m.end():m.end() + 5], re.I)) else m.group(0), t)
    t = RE_DV_MO.sub(lambda m: m.group(1) + m.group(2) + "<đv>", t)  # bước 3, đơn vị mơ hồ sau số
    t = RE_DV_RO.sub("<đv>", t)                                   # bước 3, đơn vị rõ
    for _ in range(3):                                            # bước 4: số viết bằng chữ trong khoảng 3 từ quanh đơn vị
        t2 = re.sub(B + SO_CHU + E + r"((?:\s+\S+){0,2}\s+<đv>)", SO + r"\1", t, flags=re.I)
        t2 = re.sub(r"(<đv>(?:\s+\S+){0,2}\s+)" + SO_CHU + E, r"\1" + SO, t2, flags=re.I)
        if t2 == t: break
        t = t2
    return t


b = load_p1()
cv = b[b.tap == "cv"].reset_index(drop=True)
S = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["name", "description"]).iloc[cv.scope_row.values]
goc = (S["name"].fillna("").astype(str) + " . " + S.description.fillna("").astype(str)).values
da = np.array([che(t) for t in goc])
pd.DataFrame({"scope_row": cv.scope_row.values, "id": cv.id.values, "van_ban": da}).to_parquet(CACHE / "2b_van_ban_che.parquet")
say(f"Phần CV: {len(da):,} văn bản; đã che, lưu cache/w4/2b_van_ban_che.parquet")
# ---------- cổng ----------
a = np.array([bool(re.search(r"\d", t)) for t in da])
b_ro = np.array([bool(RE_DV_RO.search(t)) for t in da])
b_mo = np.array([bool(RE_DV_MO.search(t)) for t in da])
c_ = np.array([bool(re.search(r"(?:giá|diện\s+tích|\bdt\b)(?:\s+\S+){0,3}?\s+" + SO_CHU + E, t, re.I)) for t in da])
c_that = np.array([any(CO_SO_THAT.search(m.group(0)) for m in RE_CHUOI.finditer(t)) for t in da])
say(f"(c') còn chuỗi từ số liền nhau có mươi/mười/trăm/rưỡi/lăm/linh/lẻ (dạng giá hoặc diện tích viết bằng chữ): {int(c_that.sum())}")
say(f"(a) văn bản còn chữ số: {int(a.sum())}")
say(f"(b) còn đơn vị rõ (tỷ, triệu, nghìn, m2, mét vuông, vnđ…): {int(b_ro.sum())}; còn đơn vị mơ hồ đứng ngay sau số: {int(b_mo.sum())}")
say(f"(c) số viết bằng chữ trong khoảng 3 từ sau 'giá'/'diện tích': {int(c_.sum())}")
if c_.sum():
    for t in da[c_][:15]:
        m = re.search(r"(?:giá|diện\s+tích|\bdt\b)(?:\s+\S+){0,3}?\s+" + SO_CHU + E, t, re.I)
        say("     … " + t[max(0, m.start() - 30): m.end() + 40].replace("\n", " ") + " …")
say(f"Số <số> trung bình mỗi văn bản: {np.mean([t.count(SO) for t in da]):.1f}; số <đv>: {np.mean([t.count('<đv>') for t in da]):.1f}")
# ---------- cổng (d): 50 tin để LLM đọc; 10 tin trong 50 để người dùng đọc lại ----------
rng = np.random.default_rng(SEED)
i50 = rng.choice(len(da), 50, replace=False)
with open(CACHE / "2b_doc_50.txt", "w", encoding="utf-8") as fh:
    for k, i in enumerate(i50, 1):
        print(f"===== {k}/50 | {cv.id[i]} =====\n{da[i]}\n", file=fh)
i10 = rng.choice(i50, 10, replace=False)
with open(CACHE / "2b_cong_d_10_tin.txt", "w", encoding="utf-8") as fh:
    print("Cổng (d), 2b: 10 tin ngẫu nhiên (seed 42) trong 50 tin LLM đã đọc. Văn bản SAU KHI CHE. Kiểm: còn lộ giá hay diện tích không?\n", file=fh)
    for k, i in enumerate(i10, 1):
        print(f"===== {k}/10 | {cv.id[i]} =====\n{da[i]}\n", file=fh)
say("Đã ghi cache/w4/2b_doc_50.txt (50 tin) và cache/w4/2b_cong_d_10_tin.txt (10 tin trong 50)")
LOG.close()

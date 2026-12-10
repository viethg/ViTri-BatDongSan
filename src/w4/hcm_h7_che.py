# TP. HCM h7, bước che nhãn và cổng tự động (docs/w4/SPEC_HCM.md bản 2 mục 6; decision_log điểm 302). Luật che CHÉP NGUYÊN từ src/w4/w4_2b_che.py.
# Chỉ phần CV TP. HCM. Văn bản đã che lưu ở cache/w4/hcm/ (không vào git). Cổng (d) bản 2: chỉ LLM đọc 50 tin (điểm 285).
# Chạy: python src/w4/hcm_h7_che.py → cache/w4/hcm/h7_van_ban_che.parquet, cache/w4/hcm/h7_doc_50.txt, results/w4/log_hcm_h7_che.txt
import sys, re, unicodedata
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import SEED, ROOT

CACHE = ROOT / "cache/w4/hcm"; CACHE.mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / "results/w4/log_hcm_h7_che.txt", "w", encoding="utf-8")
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



d = pd.read_parquet(ROOT / "data/processed/df_scope_hcm.parquet", columns=["id", "name", "description"])
F = pd.read_parquet(ROOT / "results/w4/hcm_folds.parquet"); assert (F.id.values == d.id.values).all()
cvm = (F.tap == "cv").values
S = d[cvm].reset_index(drop=True)
goc = (S["name"].fillna("").astype(str) + " . " + S.description.fillna("").astype(str)).values
da = np.array([che(t) for t in goc])
pd.DataFrame({"id": S.id.values, "van_ban": da}).to_parquet(CACHE / "h7_van_ban_che.parquet")
say(f"Phần CV TP. HCM: {len(da):,} văn bản; đã che, lưu cache/w4/hcm/h7_van_ban_che.parquet")
a = np.array([bool(re.search(r"\d", t)) for t in da])
b_ro = np.array([bool(RE_DV_RO.search(t)) for t in da])
b_mo = np.array([bool(RE_DV_MO.search(t)) for t in da])
c_ = np.array([bool(re.search(r"(?:giá|diện\s+tích|\bdt\b)(?:\s+\S+){0,3}?\s+" + SO_CHU + E, t, re.I)) for t in da])
c_that = np.array([any(CO_SO_THAT.search(m.group(0)) for m in RE_CHUOI.finditer(t)) for t in da])
say(f"(a) văn bản còn chữ số: {int(a.sum())}")
say(f"(b) còn đơn vị rõ: {int(b_ro.sum())}; còn đơn vị mơ hồ đứng ngay sau số: {int(b_mo.sum())}")
say(f"(c) số viết bằng chữ trong khoảng 3 từ sau 'giá'/'diện tích': {int(c_.sum())}")
say(f"(c') còn chuỗi từ số liền nhau có mươi/mười/trăm/rưỡi/lăm/linh/lẻ: {int(c_that.sum())}")
for nm, m_ in [("c", c_), ("c'", c_that)]:
    for t in da[m_][:15]:
        mm = re.search(r"(?:giá|diện\s+tích|\bdt\b)(?:\s+\S+){0,3}?\s+" + SO_CHU + E, t, re.I) if nm == "c" else next(x for x in RE_CHUOI.finditer(t) if CO_SO_THAT.search(x.group(0)))
        say(f"   ({nm}) … " + t[max(0, mm.start() - 40): mm.end() + 40].replace("\n", " ") + " …")
say(f"Số <số> trung bình mỗi văn bản: {np.mean([t.count(SO) for t in da]):.1f}; số <đv>: {np.mean([t.count('<đv>') for t in da]):.1f}")
i50 = np.random.default_rng(SEED).choice(len(da), 50, replace=False)
with open(CACHE / "h7_doc_50.txt", "w", encoding="utf-8") as fh:
    for k, i in enumerate(i50, 1):
        print(f"===== {k}/50 | {S.id[i]} =====\n{da[i]}\n", file=fh)
say("Đã ghi cache/w4/hcm/h7_doc_50.txt (50 tin cho cổng (d), LLM đọc)")
LOG.close()

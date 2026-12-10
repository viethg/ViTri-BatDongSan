# Chung cư Đà Nẵng: che văn bản phần CV (decision_log điểm 382). Luật che lấy NGUYÊN VĂN từ src/w4/w4_2b_che.py
# (đọc mã nguồn, exec đoạn định nghĩa, như src/w4/che_nhung_tap_khoa.py). Không nhúng. Chỉ phần CV (tập khóa KHÔNG đụng tới).
# Cổng tự động: (a) còn chữ số, (b) còn đơn vị rõ / đơn vị mơ hồ sau số, (c') chuỗi số bằng chữ có mươi/mười/trăm/rưỡi/lăm/linh/lẻ: phải bằng 0, khác 0 thì dừng.
# Đếm thêm (mô tả, như điểm 360): lóng tỏi/củ/k/vuông/lít ngay sau <số>; tin có lóng giá (tỏi/củ/k/lít).
# Chạy: python src/w4/cc_che.py → cache/w4/cc/van_ban_che.parquet (không vào git), results/w4/log_cc_che.txt
import sys, re, time, unicodedata
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import ROOT

LOG = open(ROOT / "results/w4/log_cc_che.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
src = open(ROOT / "src/w4/w4_2b_che.py", encoding="utf-8").read()
i = src.index("def che(t):"); j = src.index("\n    return t\n", i) + len("\n    return t\n"); doan = src[src.index('SO = "<số>"'):j]
g = {"re": re, "unicodedata": unicodedata}; exec(doan, g)
che, RE_DV_RO, RE_DV_MO, RE_CHUOI, CO_SO_THAT = g["che"], g["RE_DV_RO"], g["RE_DV_MO"], g["RE_CHUOI"], g["CO_SO_THAT"]
say(f"===== {time.strftime('%Y-%m-%d %H:%M')} | che văn bản phần CV chung cư | luật che từ src/w4/w4_2b_che.py ({len(doan)} ký tự mã) =====")

d = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet", columns=["id", "name", "description", "tap"])
F = pd.read_parquet(ROOT / "results/w4/cc_folds.parquet"); assert (F.id.values == d.id.values).all() and (F.tap.values == d.tap.values).all()
S = d[(F.tap == "cv").values].reset_index(drop=True)
goc = (S["name"].fillna("").astype(str) + " . " + S.description.fillna("").astype(str)).values
t0 = time.time(); da = np.array([che(t) for t in goc]); del goc
a = int(sum(bool(re.search(r"\d", t)) for t in da))
b_ro = int(sum(bool(RE_DV_RO.search(t)) for t in da)); b_mo = int(sum(bool(RE_DV_MO.search(t)) for t in da))
c_that = int(sum(any(CO_SO_THAT.search(m.group(0)) for m in RE_CHUOI.finditer(t)) for t in da))
say(f"Phần CV chung cư: {len(da):,} văn bản ({time.time() - t0:.0f} giây). Cổng: (a) còn chữ số {a}; (b) đơn vị rõ {b_ro}, đơn vị mơ hồ sau số {b_mo}; (c') chuỗi số bằng chữ {c_that}")
E = r"(?![\wÀ-ỹ²])"
for w in ["tỏi", "củ", "k", "vuông", "lít"]:
    say(f"  lóng ngay sau <số>: '{w}' {sum(bool(re.search(r'<số>\s*' + w + E, t, re.I)) for t in da):,} văn bản")
lg = sum(bool(re.search(r"<số>\s*(?:tỏi|củ|k|lít)" + E, t, re.I)) for t in da)
say(f"  tin có lóng giá (tỏi/củ/k/lít ngay sau <số>): {lg:,} ({lg / len(da):.2%}); c3_7e loại các cụm này khỏi từ vựng như h8s")
if a or b_ro or b_mo or c_that:
    say("DỪNG: có cổng khác 0. Chỉ báo số lượng; không lưu."); LOG.close(); sys.exit(3)
pd.DataFrame({"id": S.id.values, "van_ban": da}).to_parquet(ROOT / "cache/w4/cc/van_ban_che.parquet")
say("Cổng đều bằng 0. Đã lưu cache/w4/cc/van_ban_che.parquet (không vào git).")
LOG.close()

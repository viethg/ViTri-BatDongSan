# Vinhomes c5: che văn bản PHẦN CV (luật NGUYÊN VĂN src/w4/w4_2b_che.py, exec đoạn định nghĩa như src/w4/hn_che.py). Tập khóa KHÔNG đụng tới.
# Cổng (phải bằng 0, khác 0 thì dừng): còn chữ số; đơn vị rõ; đơn vị mơ hồ sau số; chuỗi số bằng chữ. Thêm (V10): bỏ từ lóng ngay sau <số>: tỏi, củ, lít, k, tr, triệu, tỷ, tỉ.
# Chạy: python src/vin/vin_che.py → cache/vin/van_ban_che.parquet (không vào git), results/vin/log_vin_che.txt
import re, sys, time, unicodedata
import numpy as np, pandas as pd
LOG = open("results/vin/log_vin_che.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
src = open("src/w4/w4_2b_che.py", encoding="utf-8").read()
i = src.index("def che(t):"); j = src.index("\n    return t\n", i) + len("\n    return t\n"); doan = src[src.index('SO = "<số>"'):j]
g = {"re": re, "unicodedata": unicodedata}; exec(doan, g)
che, RE_DV_RO, RE_DV_MO, RE_CHUOI, CO_SO_THAT = g["che"], g["RE_DV_RO"], g["RE_DV_MO"], g["RE_CHUOI"], g["CO_SO_THAT"]
S = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["id", "tap", "name", "description"])
S = S[S.tap == "cv"].reset_index(drop=True)
E = r"(?![\wÀ-ỹ²])"
LONG = re.compile(r"<số>\s*(?:tỏi|củ|lít|k|tr|triệu|tỷ|tỉ)" + E, re.I)
t0 = time.time()
goc = (S["name"].fillna("").astype(str) + " . " + S.description.fillna("").astype(str)).values
da = np.array([che(t) for t in goc]); del goc
n_long = int(sum(bool(LONG.search(t)) for t in da))
da = np.array([LONG.sub("<số>", t) for t in da])
a = int(sum(bool(re.search(r"\d", t)) for t in da)); b_ro = int(sum(bool(RE_DV_RO.search(t)) for t in da)); b_mo = int(sum(bool(RE_DV_MO.search(t)) for t in da))
c_that = int(sum(any(CO_SO_THAT.search(m.group(0)) for m in RE_CHUOI.finditer(t)) for t in da))
the = pd.Series([m for t in da for m in re.findall(r"<[^<>\s]{1,10}>", t)]).value_counts()
say(f"Phần CV Vinhomes: {len(da):,} văn bản ({time.time() - t0:.0f} s). Luật che src/w4/w4_2b_che.py ({len(doan)} ký tự mã).")
say(f"Cổng: còn chữ số {a}; đơn vị rõ {b_ro}; đơn vị mơ hồ sau số {b_mo}; chuỗi số bằng chữ {c_that}")
say(f"Tin có lóng giá ngay sau <số> (đã bỏ từ lóng): {n_long:,} ({n_long / len(da):.2%}); thẻ trong văn bản: {the.to_dict()}")
if a or b_ro or b_mo or c_that:
    say("DỪNG: có cổng khác 0; không lưu."); LOG.close(); sys.exit(3)
pd.DataFrame({"id": S.id.values, "van_ban": da}).to_parquet("cache/vin/van_ban_che.parquet")
say("Cổng đều bằng 0. Đã lưu cache/vin/van_ban_che.parquet"); LOG.close()

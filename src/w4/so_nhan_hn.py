# So nhãn người gán (gán mù bằng tools/gan_nhan_hn.html) với nhãn của phiên LLM cho 30 tin mẫu (c) Hà Nội.
# Đầu vào: data/labels/w6/hn_doc_mau_c_nguoi.csv (ma_tin, nhan, ghi_chu)
#          data/labels/w6/hn_doc_mau_c.csv (nhãn LLM; cột id, nhan, ghi_chu)
# In: bảng chéo, số tin "khác thành phố" theo nhãn người, danh sách tin hai bên lệch nhau.
# Chạy từ thư mục gốc: python src/w4/so_nhan_hn.py [đường dẫn CSV của người]
import sys
from pathlib import Path

import pandas as pd

NGUOI = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/labels/w6/hn_doc_mau_c_nguoi.csv")
LLM = Path("data/labels/w6/hn_doc_mau_c.csv")
NHAN = ["khớp", "không rõ", "khác phường cùng quận", "khác quận", "khác thành phố"]

ng = pd.read_csv(NGUOI, encoding="utf-8-sig", dtype=str, keep_default_na=False)
cl = pd.read_csv(LLM, encoding="utf-8-sig", dtype=str, keep_default_na=False)
ng.columns = [c.strip() for c in ng.columns]
assert {"ma_tin", "nhan"} <= set(ng.columns), ng.columns.tolist()
ng["nhan"] = ng["nhan"].str.strip()
cl = cl.rename(columns={"id": "ma_tin", "nhan": "nhan_llm", "ghi_chu": "ghi_chu_llm"})

# Kiểm đầu vào
assert ng["ma_tin"].is_unique, "mã tin trùng trong CSV của người"
thieu = sorted(set(cl["ma_tin"]) - set(ng["ma_tin"]))
la = sorted(set(ng["ma_tin"]) - set(cl["ma_tin"]))
chua_gan = ng.loc[ng["nhan"] == "", "ma_tin"].tolist()
sai_nhan = ng.loc[(ng["nhan"] != "") & ~ng["nhan"].isin(NHAN), ["ma_tin", "nhan"]]
print(f"CSV người: {NGUOI} ({len(ng)} dòng); nhãn LLM: {LLM} ({len(cl)} dòng)")
print(f"Thiếu trong CSV người: {len(thieu)} {thieu}; mã lạ: {len(la)} {la}; chưa gán: {len(chua_gan)} {chua_gan}")
if len(sai_nhan):
    print("Nhãn ngoài danh sách:\n" + sai_nhan.to_string(index=False))

d = cl[["stt", "ma_tin", "duong", "phuong", "quan", "nhan_llm", "ghi_chu_llm"]].merge(
    ng[["ma_tin", "nhan"] + (["ghi_chu"] if "ghi_chu" in ng.columns else [])].rename(
        columns={"nhan": "nhan_nguoi", "ghi_chu": "ghi_chu_nguoi"}),
    on="ma_tin", how="inner")
d = d[d["nhan_nguoi"] != ""]
n = len(d)
print(f"\nSố tin so được: {n}")

thu_tu = [x for x in NHAN if x in set(d["nhan_nguoi"]) | set(d["nhan_llm"])]
bang = pd.crosstab(pd.Categorical(d["nhan_nguoi"], thu_tu), pd.Categorical(d["nhan_llm"], thu_tu),
                   rownames=["người \\ LLM"], colnames=[""], margins=True, margins_name="tổng", dropna=False)
print("\nBảng chéo (hàng = nhãn người, cột = nhãn LLM):")
print(bang.to_string())

dong_y = int((d["nhan_nguoi"] == d["nhan_llm"]).sum())
print(f"\nĐồng ý: {dong_y}/{n} ({100 * dong_y / n:.1f}%)" if n else "\nĐồng ý: không có tin")

ktp = d[d["nhan_nguoi"] == "khác thành phố"]
print(f"\nSố tin 'khác thành phố' theo nhãn người: {len(ktp)}/{n}")
if len(ktp):
    print(ktp[["stt", "ma_tin", "quan", "phuong", "duong", "nhan_llm"]].to_string(index=False))

lech = d[d["nhan_nguoi"] != d["nhan_llm"]]
print(f"\nTin hai bên lệch nhau: {len(lech)}")
pd.set_option("display.max_colwidth", 80)
if len(lech):
    cot = ["stt", "ma_tin", "quan", "phuong", "duong", "nhan_nguoi", "nhan_llm", "ghi_chu_llm"]
    if "ghi_chu_nguoi" in lech.columns:
        cot.insert(6, "ghi_chu_nguoi")
    print(lech[cot].to_string(index=False))

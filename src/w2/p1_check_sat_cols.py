# Giai đoạn 3, bước 0b: liệt kê và phân nhóm các cột ảnh của bảng data/interim/sat/listing_sat_p1.parquet (71 cột dùng ở giai đoạn 2).
# Chỉ giữ biến thể đã khai báo (PROTOCOL 2.1): 32 thành phần PCA của SSL4EO-S12 cửa sổ 2,24 km (trung bình theo đơn vị, pcXX_tb) + 23 chỉ số.
# Chạy: python src/w2/p1_check_sat_cols.py → results/w2/log_p1_sat_cols.txt
import sys, re
sys.path.insert(0, "src/lib")
import pandas as pd
from features import SAT_P1, SAT_IDX, SAT_PCA, SAT_BO

t = pd.read_parquet("data/interim/sat/listing_sat_p1.parquet")
cols = [c for c in t.columns if c not in ("scope_row", "id", "dac_trung_muc_phuong")]
groups = {
    "Chỉ số phổ Sentinel-2 (NDVI, NDBI, MNDWI, độ sáng, tỉ lệ xây dựng, tỉ lệ nước; 150/500/1.500 m) + độ lệch NDVI": [c for c in cols if c.startswith("s2_")],
    "Địa hình (độ cao, độ dốc)": [c for c in cols if c.startswith("do_")],
    "PCA 32 chiều SSL4EO-S12 2,24 km, trung bình các điểm của đơn vị (pcXX_tb)": [c for c in cols if re.fullmatch(r"pc\d\d_tb", c)],
    "Độ lệch chuẩn 8 thành phần PCA đầu giữa các điểm của đơn vị (pcXX_dl)": [c for c in cols if re.fullmatch(r"pc\d\d_dl", c)],
    "Giá trị nhỏ nhất 8 thành phần PCA đầu giữa các điểm của đơn vị (pcXX_min)": [c for c in cols if re.fullmatch(r"pc\d\d_min", c)],
}
assert sum(len(v) for v in groups.values()) == len(cols) == 71
lines = [f"Bảng ảnh: {len(cols)} cột (không tính scope_row, id, dac_trung_muc_phuong)"]
for k, v in groups.items():
    lines.append(f"- {k}: {len(v)} cột\n    " + ", ".join(v))
assert set(SAT_IDX) == set(groups[list(groups)[0]] + groups[list(groups)[1]]) and len(SAT_IDX) == 23
assert SAT_PCA == groups[list(groups)[2]] and len(SAT_PCA) == 32
assert set(SAT_BO) == set(groups[list(groups)[3]] + groups[list(groups)[4]])
lines.append(f"\nGiữ trong v5 (SAT_P1): {len(SAT_P1)} cột = {len(SAT_IDX)} chỉ số + {len(SAT_PCA)} PCA")
lines.append(f"Bỏ khỏi v5 (SAT_BO, ngoài biến thể khai báo): {len(SAT_BO)} cột: " + ", ".join(SAT_BO))
txt = "\n".join(lines)
open("results/w2/log_p1_sat_cols.txt", "w", encoding="utf-8").write(txt + "\n")
print(txt)

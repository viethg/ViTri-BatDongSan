# w5 Bước 1b (1): chạy lại regex đặc điểm (bản sửa theo 15 quy ước) trên MỌI tin, dùng nguyên quy trình của c1a_regex.py
# nhưng ghi log riêng (giữ log 1a). Không dùng giá.
# Chạy: python src/w5/c1b_regex.py → data/processed/w5/dac_diem_regex.parquet (ghi đè), results/w5/log_c1b_regex.txt
import sys
from pathlib import Path
sys.path.insert(0, "src/w5")
import c1a_regex as A

if __name__ == "__main__":
    A.F_LOG = Path("results/w5/log_c1b_regex.txt")
    A.main()

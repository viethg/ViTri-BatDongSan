# Giai đoạn 3, bước 0a: đọc 10 tin nhà có co_toa_can_ho = 1, lấy ở PHẦN CV (không đụng tập kiểm tra cuối), seed 42.
# Luật đặt trước (người dùng, 12/11/2026): >= 7/10 đúng là tòa nhà cho thuê theo phòng thì giữ cờ trong v2; dưới 7/10 thì bỏ.
# Chạy: python src/w2/p1_check_toa.py  → results/w2/audit/p1_toa_can_ho_doc.txt (nhận định từng tin ghi tay sau khi đọc)
import sys, textwrap
sys.path.insert(0, "src/lib")
import pandas as pd
from eval_lib import load_p1, SEED

b = load_p1()
d = pd.read_parquet("data/processed/df_scope_p1.parquet")
pool = b[(b.tap == "cv") & (b.la_dat == 0) & (b.co_toa_can_ho == 1)]
print(f"Tin nhà có co_toa_can_ho = 1: toàn bộ {int(((b.la_dat == 0) & (b.co_toa_can_ho == 1)).sum())}, phần CV {len(pool)}")
s = pool.sample(10, random_state=SEED)
out = [f"Mẫu 10 tin nhà có co_toa_can_ho = 1, phần CV, seed {SEED} (pool {len(pool)} tin)\n"]
for i, (_, r) in enumerate(s.iterrows(), 1):
    row = d.loc[r.scope_row]
    out.append(f"=== {i}. {r.id} | {r.loai} | {row.street_name} | {r.phuong} | giá/m² {row.price_vnd / row.area / 1e6:.1f} tr | DT {row.area} m²\n"
               f"TIÊU ĐỀ: {row['name']}\nMÔ TẢ: " + textwrap.shorten(str(row.description), 900) + "\n")
txt = "\n".join(out)
open("results/w2/audit/p1_toa_can_ho_doc.txt", "w", encoding="utf-8").write(txt)
print(txt)

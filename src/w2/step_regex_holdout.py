# Kiểm tra regex trên 40 tin MỚI (results/w2/holdout_sample.csv, seed 2026), không dùng khi viết hay sửa regex.
# Nhãn do LLM đọc văn bản, gán TRƯỚC khi chạy regex trên các tin này; regex đã đóng băng. Chưa phải nhãn người.
# Chạy: python src/w2/step_regex_holdout.py → results/w2/holdout_check.csv
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from regex_extract import extract

_ = None
L = {  # id: (mặt tiền, đường, tầng, ngủ, vệ sinh, lô góc)
 "r47967": (4.5, 10.5, 3, 3, 3, 0), "r172719": (19, 60, 3, _, _, 0), "r80491": (5, 5.5, _, 4, 4, 0), "r81677": (_, _, 4, _, _, 0), "r145191": (_, 5.5, 3, 3, 3, 0),
 "r31343": (5, 7.5, 2, 2, 4, 0), "r56523": (6.67, _, 2, 2, 2, 1), "r26390": (5, 7.5, 3, 3, 3, 0), "r128040": (4.2, _, 3, 4, _, 0), "r153672": (4.5, 5.5, 3, 3, 3, 0),
 "r92499": (4.1, _, 2, 3, _, 0), "r112659": (6, 10.5, 7, _, _, 1), "r21347": (5, 10.5, 1, _, _, 0), "r145022": (_, 5.5, 3, 3, 3, 0), "r36340": (4.5, 5.5, 1, 2, 1, 0),
 "r66948": (_, 7.5, 3, 5, _, 0), "r27782": (4.25, _, 3, 4, _, 0), "r14032": (_, 5.5, 2, 3, 3, 1), "r165647": (_, _, 4.5, _, _, 0), "r39657": (4.5, 7.5, 3, _, _, 0),
 "r67422": (4.5, _, 3, 3, 3, 0), "r33934": (5, 7.5, 2, 3, 3, 0), "r12548": (5, 7.5, 2, 3, 3, 0), "r79726": (_, 3, 3, 4, _, 1), "r91570": (4, 5.5, 1.5, 4, _, 0),
 "r119174": (6.8, 3, _, _, _, 0), "r185276": (8.5, 7.5, _, _, _, 1), "r178819": (5, 10.5, _, _, _, 0), "r170059": (10, _, _, _, _, 0), "r141599": (5, 5.5, _, _, _, 0),
 "r46708": (20, _, _, _, _, 0), "r57423": (5, 7.5, _, _, _, 0), "r137402": (7.5, 7.5, _, _, _, 0), "r151554": (15, 7.5, _, _, _, 0), "r151952": (5, 7.5, _, _, _, 0),
 "r168759": (5, _, _, _, _, 0), "r132325": (_, _, _, _, _, 0), "r108360": (_, 3.5, _, _, _, 0), "r71679": (5, 7.5, _, _, _, 0), "r37347": (5, 5.5, _, _, _, 0),
}
d = pd.read_csv("results/w2/holdout_sample.csv")
assert set(d.id) == set(L) and len(d) == 40
lab = pd.DataFrame([L[i] for i in d.id], columns=["f", "r", "fl", "bd", "bt", "goc"]).astype(float)
ex = pd.DataFrame([extract(a, b) for a, b in zip(d["name"], d["description"])])
nha = (d.property_type_name != "Đất").values
rows = []
for c, rc, ten, tol, m in [("f", "re_frontage", "Mặt tiền", .25, np.ones(40, bool)), ("r", "re_road_width", "Độ rộng đường", .25, np.ones(40, bool)), ("fl", "re_floors", "Số tầng (nhà)", 0, nha),
                           ("bd", "re_bedrooms", "Phòng ngủ (nhà)", 0, nha), ("bt", "re_bathrooms", "Phòng vệ sinh (nhà)", 0, nha)]:
    y, p = lab[c].values[m], ex[rc].values[m]
    hl, hp = ~np.isnan(y), ~np.isnan(p)
    ok = np.abs(y - p) <= tol + 1e-9
    rows.append(dict(đặc_trưng=ten, n=int(m.sum()), nhãn_có=int(hl.sum()), regex_có=int(hp.sum()), cả_hai=int((hl & hp).sum()), khớp_khi_cả_hai=int((hl & hp & ok).sum()),
                     tìm_đúng=int((hl & hp & ok).sum()), regex_có_nhãn_trống=int((hp & ~hl).sum())))
    bad = np.flatnonzero((hl & ~(hp & ok)) | (hp & ~hl))
    ids = d.id.values[m]
    print(ten, "sai/bỏ sót:", [(ids[i], float(y[i]), float(p[i])) for i in bad])
r = pd.DataFrame(rows)
r["tỉ_lệ_tìm_đúng_%"] = (r.tìm_đúng / r.nhãn_có * 100).round(1)
r["tỉ_lệ_khớp_%"] = (r.khớp_khi_cả_hai / r.cả_hai * 100).round(1)
r.to_csv("results/w2/holdout_check.csv", index=False, encoding="utf-8-sig")
print(r.to_string(index=False))
a, b = lab.goc.values == 1, ex.co_lo_goc.values == 1
print(f"Lô góc: nhãn=1 {a.sum()}, regex=1 {b.sum()}, cả hai {int((a & b).sum())}")

# Giai đoạn 2 (C1): đối chiếu kết quả gắn vị trí _p1 với bản cũ trên các đơn vị chung. Chỉ đọc.
# Chạy: python src/w2/p1_check_location.py → results/w2/log_p1_check_location.txt, results/w2/p1_location_khac.csv (nếu có khác biệt)
import geopandas as gpd, pandas as pd, numpy as np

LOG = open("results/w2/log_p1_check_location.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

o = pd.read_csv("data/interim/units_match.csv"); n = pd.read_csv("data/interim/units_match_p1.csv")
cols = [c for c in o.columns if c in n.columns and c not in ("unit_id", "n_tin", "street_name")]
m = o.merge(n, on="unit_id", suffixes=("_cu", "_moi"))
say(f"Đơn vị: cũ {len(o):,}, mới {len(n):,}, chung {len(m):,}; chỉ cũ {len(set(o.unit_id) - set(n.unit_id)):,}; chỉ mới {len(set(n.unit_id) - set(o.unit_id)):,}")
say(f"Cột so sánh (không tính n_tin và tên đường đại diện, vốn phụ thuộc số tin): {cols}")
diff_rows = []
for c in cols:
    a, b = m[c + "_cu"], m[c + "_moi"]
    same = (a == b) | (a.isna() & b.isna()) | (pd.to_numeric(a, errors="coerce").sub(pd.to_numeric(b, errors="coerce")).abs() < 1e-6)
    say(f"  {c}: khác {int((~same).sum())}")
    for _, r in m[~same].iterrows():
        diff_rows.append(dict(unit_id=r.unit_id, cot=c, cu=r[c + "_cu"], moi=r[c + "_moi"], n_tin_cu=r.n_tin_cu, n_tin_moi=r.n_tin_moi))
go = gpd.read_file("data/interim/units_geom.gpkg").set_index("unit_id"); gn = gpd.read_file("data/interim/units_geom_p1.gpkg").set_index("unit_id")
com = go.index.intersection(gn.index)
geq = np.array([go.geometry[u].equals_exact(gn.geometry[u], 1e-9) for u in com])
say(f"Hình học: đơn vị có hình học cũ {len(go):,}, mới {len(gn):,}, chung {len(com):,}; hình học khác {int((~geq).sum())}")
for u in com[~geq]:
    diff_rows.append(dict(unit_id=u, cot="geometry", cu="", moi="", n_tin_cu=go.n_tin[u], n_tin_moi=gn.n_tin[u]))
po = gpd.read_file("data/interim/unit_points.gpkg"); pn = gpd.read_file("data/interim/unit_points_p1.gpkg")
key = lambda g: g.assign(k=[f"{p.x:.9f},{p.y:.9f}" for p in g.geometry]).groupby("unit_id").k.apply(lambda s: tuple(sorted(s)))
ko, kn = key(po), key(pn)
cp = ko.index.intersection(kn.index)
peq = np.array([ko[u] == kn[u] for u in cp])
say(f"Điểm lấy mẫu: cũ {len(po):,} điểm / {len(ko):,} đơn vị, mới {len(pn):,} / {len(kn):,}; đơn vị chung {len(cp):,}; tập điểm khác {int((~peq).sum())}")
for u in cp[~peq]:
    diff_rows.append(dict(unit_id=u, cot="unit_points", cu=len(ko[u]), moi=len(kn[u]), n_tin_cu=None, n_tin_moi=None))
lo = pd.read_parquet("data/interim/listing_location.parquet"); ln = pd.read_parquet("data/interim/listing_location_p1.parquet")
mm = lo.merge(ln, on="id", suffixes=("_cu", "_moi"))
for c in ["unit_id", "muc_vi_tri", "ly_do"]:
    say(f"Tin chung {len(mm):,}: {c} khác {int(((mm[c + '_cu'] != mm[c + '_moi']) & ~(mm[c + '_cu'].isna() & mm[c + '_moi'].isna())).sum())}")
D = pd.DataFrame(diff_rows)
if len(D):
    D.to_csv("results/w2/p1_location_khac.csv", index=False, encoding="utf-8-sig")
    say(f"Có {len(D)} khác biệt, liệt kê ở results/w2/p1_location_khac.csv:"); say(D.to_string(index=False))
else:
    say("Không có khác biệt nào trên các đơn vị chung.")
new_u = sorted(set(gn.index) - set(go.index))
say(f"Đơn vị có hình học chỉ ở bản mới: {len(new_u)}: {new_u}")
say(f"Điểm mới cần tính đặc trưng OSM/ảnh: {int(pn.unit_id.isin(new_u).sum())} điểm thuộc đơn vị mới; cộng điểm của đơn vị có tập điểm khác: {int(pn.unit_id.isin(cp[~peq]).sum())}")
LOG.close()

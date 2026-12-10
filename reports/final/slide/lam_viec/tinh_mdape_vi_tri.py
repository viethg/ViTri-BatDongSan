"""Tính thêm MdAPE cho slide "Vị trí là yếu tố ảnh hưởng lớn nhất" (phân tích làm sau, 03/12; không học lại mô hình LightGBM nào).
Chỉ phần xác thực chéo nhà đất Đà Nẵng (43.187 tin = các id trong file OOF; không đọc tập kiểm tra cuối).
(a) Hồi quy tuyến tính ln(giá/m²) ~ ln diện tích + loại hình, thêm lần lượt quận / phường / đơn vị.
    Mỗi tin được đoán bằng: phần do diện tích, loại hình + trung bình phần dư của các tin KHÁC cùng nhóm (bỏ chính nó, leave-one-out).
    Nhóm chỉ có 1 tin thì lùi về cấp trên. In kèm R² hiệu chỉnh trong mẫu để đối chiếu số của T2 mục 3.3.2.
(b) LightGBM: đọc dự đoán out-of-fold đã lưu của L0 (không vị trí) và v5 (L0 + mọi thông tin vị trí), kịch bản GroupKFold theo đơn vị.
MdAPE = trung vị |giá dự đoán − giá rao| / giá rao, trên giá gốc.
Chạy từ thư mục gốc: python3 reports/final/slide/lam_viec/tinh_mdape_vi_tri.py -> reports/final/slide/lam_viec/mdape_vi_tri.csv
Đọc parquet bằng bộ đọc thuần Python (lam_viec/pq/pq_thuan_python.py) vì máy chạy không có pyarrow.
"""
import sys, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY / "pq")); import pq_thuan_python as pq
GOC = DAY.parents[3]
def doc(f, cols, n):
    r = pq.read(str(GOC / f), list(range(n)), cols); return pd.DataFrame([r[i] for i in range(n)])
def oof(ten):
    return doc(f"results/w2/oof_p1/{ten}__fold_don_vi_s42.parquet", ["id", "y", "pred"], 43187)
L0, V5 = oof("w4_2a_L0"), oof("v5")
d = doc("data/processed/df_scope_p1.parquet", ["id", "property_type_name", "district_name", "price_vnd", "area"], 51511)
g = doc("results/w2/groups_p1.parquet", ["id", "unit_cv", "phuong"], 51511)
assert (d.id.values == g.id.values).all()
d["unit_cv"], d["phuong"] = g.unit_cv.values, g.phuong.values
d = d[d.id.isin(set(L0.id))].reset_index(drop=True); assert len(d) == 43187
d["quan"] = d.district_name.map(lambda s: unicodedata.normalize("NFC", s))
y = np.log(d.price_vnd / d.area / 1e6).values
X = np.column_stack([np.log(d.area.values)] + [(d.property_type_name == t).astype(float).values for t in sorted(d.property_type_name.unique())[1:]])
def mdape(y, p): return float(np.median(np.abs(np.exp(p - y) - 1)) * 100)
def r2(y, p): return float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())
rows = []
X1 = np.column_stack([np.ones(len(y)), X]); b0 = np.linalg.lstsq(X1, y, rcond=None)[0]; p_prev = X1 @ b0
rows.append(dict(muc="Diện tích, loại hình", R2_loo=r2(y, p_prev), MdAPE=mdape(y, p_prev),
                 R2_hc_trong_mau=1 - (1 - r2(y, p_prev)) * (len(y) - 1) / (len(y) - X1.shape[1])))
for muc, col in [("+ quận", "quan"), ("+ phường", "phuong"), ("+ đơn vị", "unit_cv")]:
    gr = pd.factorize(d[col])[0]; G = gr.max() + 1; n_g = np.bincount(gr)
    def tb(a): return (np.bincount(gr, a) / n_g)[gr]
    Xd = X - np.column_stack([tb(X[:, k]) for k in range(X.shape[1])]); yd = y - tb(y)
    b = np.linalg.lstsq(Xd, yd, rcond=None)[0]; r = y - X @ b
    S = np.bincount(gr, r)[gr]; n = n_g[gr]
    p_loo = np.where(n > 1, X @ b + (S - r) / np.maximum(n - 1, 1), p_prev)
    p_in = X @ b + S / n
    sse = ((y - p_in) ** 2).sum(); sst = ((y - y.mean()) ** 2).sum()
    r2hc = 1 - (sse / (len(y) - X.shape[1] - G)) / (sst / (len(y) - 1))
    rows.append(dict(muc=muc, R2_loo=r2(y, p_loo), MdAPE=mdape(y, p_loo), R2_hc_trong_mau=r2hc, so_nhom=int(G), so_nhom_1_tin=int((n_g == 1).sum())))
    p_prev = p_loo
for ten, D in [("LightGBM không dùng thông tin vị trí (L0)", L0), ("LightGBM thêm mọi thông tin vị trí (v5)", V5)]:
    rows.append(dict(muc=ten, R2_loo=r2(D.y.values, D.pred.values), MdAPE=mdape(D.y.values, D.pred.values)))
R = pd.DataFrame(rows); R.to_csv(DAY / "mdape_vi_tri.csv", index=False, encoding="utf-8-sig")
print(R.to_string()); print("giá/m² trung vị:", np.median(np.exp(y)))

# Kiểm mô tả (decision_log điểm 399): vì sao R² tập khóa Đà Nẵng nhà đất cao hơn phần CV khoảng 0,03. CHỈ ĐỌC FILE, không học mô hình.
# 1. Tỉ lệ tin tập khóa có đơn vị (đường × phường) / phường xuất hiện trong phần CV: Đà Nẵng, TP. HCM, Hà Nội.
# 2. Phương sai y (ln giá/m²) phần CV và tập khóa; MSE, MAE thang ln của v8 (CV: OOF s42; tập khóa: cache/w4/tap_khoa/nd_du_doan.parquet).
# 3. R² v8 từng fold CV s42. 4. Gần trùng CV–tập khóa (log chấm) và R² v8 khi bỏ các tin đó (results/w4/mo/cham_nd.csv).
# Chạy: python src/w4/kiem_khoa_cao_hon_cv.py → results/w4/tap_khoa/kiem_khoa_cao_hon_cv.csv, log_kiem_khoa_cao_hon_cv.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from eval_lib import ROOT, load_p1, read_oof

OUT = ROOT / "results/w4/tap_khoa"; LOG = open(OUT / "log_kiem_khoa_cao_hon_cv.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
rows = []
def tile(ten, don_vi, phuong, tap):
    cv, kh = tap == "cv", tap == "khoa"
    u_cv, p_cv = set(don_vi[cv]), set(phuong[cv])
    tu = np.isin(don_vi[kh], list(u_cv)).mean(); tp = np.isin(phuong[kh], list(p_cv)).mean()
    say(f"{ten}: tập khóa {kh.sum():,} tin; đơn vị có trong CV {100 * tu:.2f}% tin ({len(set(don_vi[kh]) & u_cv):,}/{len(set(don_vi[kh])):,} đơn vị); "
        f"phường có trong CV {100 * tp:.2f}% tin ({len(set(phuong[kh]) & p_cv)}/{len(set(phuong[kh]))} phường)")
    rows.extend([dict(khu_vuc=ten, chi_so="% tin tập khóa có đơn vị trong CV", gia_tri=100 * tu), dict(khu_vuc=ten, chi_so="% tin tập khóa có phường trong CV", gia_tri=100 * tp)])

# ---- 1. Đà Nẵng ----
b = load_p1(); tap = b.tap.values.astype(str)
assert b.unit_cv.notna().all(), "unit_cv thiếu"
tile("Đà Nẵng nhà đất", b.unit_cv.astype(str).values, b.phuong.astype(str).values, tap)
# nhóm đơn vị (đơn vị tách của tập khóa)
g_cv = set(b.nhom_don_vi[tap == "cv"].astype(str)); say(f"  Đà Nẵng: nhóm đơn vị của tập khóa có trong CV: {np.isin(b.nhom_don_vi[tap == 'khoa'].astype(str), list(g_cv)).mean():.2%} tin")
for ten, fp, ff in [("TP. HCM", "data/processed/df_scope_hcm.parquet", "results/w4/hcm_folds.parquet"), ("Hà Nội", "data/processed/df_scope_hn.parquet", "results/w4/hn/hn_folds.parquet")]:
    d = pd.read_parquet(ROOT / fp, columns=["id", "don_vi", "phuong", "quan"]); F = pd.read_parquet(ROOT / ff); assert (F.id.values == d.id.values).all()
    tile(ten, d.don_vi.astype(str).values, (d.quan.astype(str) + "|" + d.phuong.astype(str)).values, F.tap.values.astype(str))

# ---- 2. phương sai y, sai số thang ln ----
y = b.y.values; cv, kh = tap == "cv", tap == "khoa"
o = read_oof("results/w2/oof_p1/w6_7e__fold_don_vi_s42.parquet").set_index("scope_row").loc[b.scope_row.values[cv]]
ycv, pcv = y[cv], o.pred.values; assert np.allclose(o.y.values, ycv)
D = pd.read_parquet(ROOT / "cache/w4/tap_khoa/nd_du_doan.parquet").set_index("id").loc[b.id.values[kh]]
ykh, pkh = y[kh], D.du_doan_v8.values
r2 = lambda yy, p: 1 - ((yy - p) ** 2).mean() / yy.var()
for ten, yy, p in [("phần CV (OOF s42)", ycv, pcv), ("tập khóa", ykh, pkh)]:
    say(f"  {ten}: n {len(yy):,} | phương sai y {yy.var():.4f} | MSE ln {((yy - p) ** 2).mean():.4f} | MAE ln {np.abs(yy - p).mean():.4f} | R² {r2(yy, p):.4f}")
    rows.extend([dict(khu_vuc="Đà Nẵng nhà đất", chi_so=f"{k} – {ten}", gia_tri=v) for k, v in
                 [("phương sai y", yy.var()), ("MSE thang ln v8", ((yy - p) ** 2).mean()), ("MAE thang ln v8", np.abs(yy - p).mean()), ("R² v8", r2(yy, p))]])
# R² nếu giữ MSE tập khóa nhưng phương sai y như CV, và ngược lại (tách hai nguồn chênh lệch)
mse_k, mse_c, v_k, v_c = ((ykh - pkh) ** 2).mean(), ((ycv - pcv) ** 2).mean(), ykh.var(), ycv.var()
say(f"  tách chênh R²: chỉ đổi phương sai (MSE CV, phương sai tập khóa) R² {1 - mse_c / v_k:.4f}; chỉ đổi MSE (MSE tập khóa, phương sai CV) R² {1 - mse_k / v_c:.4f}")
rows.extend([dict(khu_vuc="Đà Nẵng nhà đất", chi_so="R² nếu MSE như CV, phương sai như tập khóa", gia_tri=1 - mse_c / v_k),
             dict(khu_vuc="Đà Nẵng nhà đất", chi_so="R² nếu MSE như tập khóa, phương sai như CV", gia_tri=1 - mse_k / v_c)])
# ---- 3. R² v8 từng fold CV ----
fo = b.fold_don_vi_s42.values[cv]
for f in range(5):
    m = fo == f; rows.append(dict(khu_vuc="Đà Nẵng nhà đất", chi_so=f"R² v8 fold {f}", gia_tri=r2(ycv[m], pcv[m])))
    say(f"  fold {f}: n {m.sum():,} | phương sai y {ycv[m].var():.4f} | MSE {((ycv[m] - pcv[m]) ** 2).mean():.4f} | R² {r2(ycv[m], pcv[m]):.4f}")
rf = [r["gia_tri"] for r in rows if r["chi_so"].startswith("R² v8 fold")]
say(f"  R² v8 theo fold: thấp nhất {min(rf):.4f}, cao nhất {max(rf):.4f}, khoảng {max(rf) - min(rf):.4f}")
# ---- 4. gần trùng ----
K = pd.read_csv(ROOT / "results/w4/mo/cham_nd.csv", encoding="utf-8-sig"); K["nhom"] = K.nhom.fillna("")
a = K[(K.mo_hinh == "v8") & (K.nhom == "")].iloc[0]; bb = K[(K.mo_hinh == "v8") & (K.nhom == "bỏ tin gần trùng phần học")].iloc[0]
say(f"  gần trùng: {int(a.n - bb.n)} tin tập khóa có bản gần trùng ở CV; R² v8 đủ {a.R2:.4f}, bỏ gần trùng {bb.R2:.4f}")
rows.extend([dict(khu_vuc="Đà Nẵng nhà đất", chi_so="số tin gần trùng CV–tập khóa", gia_tri=a.n - bb.n), dict(khu_vuc="Đà Nẵng nhà đất", chi_so="R² v8 bỏ gần trùng", gia_tri=bb.R2)])
pd.DataFrame(rows).to_csv(OUT / "kiem_khoa_cao_hon_cv.csv", index=False, encoding="utf-8-sig")
LOG.close()

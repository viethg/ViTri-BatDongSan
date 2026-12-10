# vin2_d bước 0: dựng lại fold (i) sửa của vin2_a (gộp nhóm tài sản ∪ nhóm cùng căn bản chặt, regex A1 không đổi) và lưu ra file.
#   python src/vin2/d_tap_do.py → results/vin2/d_fold_ts_sua.parquet (id, fold, gop), results/vin2/log_d.txt
# Kiểm: chạy c3 (PARAMS_V4, n_jobs 8 như vin2_a) trên fold dựng lại phải cho đúng dự đoán results/vin2/oof_a/c3__i_sua.parquet.
import numpy as np, pandas as pd
import d_chung as D
import p1_lib as L
import boc_toa_tang as B
say = D.Log("log_d.txt")
say(f"\n===== d_tap_do.py =====")
G = D.nap(say.f); S, cv, y = G["S"], G["cv"], G["y"]
icv = np.flatnonzero(cv); C = S.iloc[icv].reset_index(drop=True); yc = y[icv]; ngay = G["ngay"][icv]
R = pd.DataFrame([B.boc(n, d, g) for n, d, g in zip(C["name"], C.description, C.dai_do_thi)])
co_ma = R.ma_can.notna() & ~R.ma_can.fillna("").str.startswith("?")
R["ma_can_day_du"] = np.where(co_ma, R.ma_can, None)
pk = C.phan_khu.values; area = C.area.values; ts = C.nhom_tai_san.values
# ---- nguyên văn nhom_cung_can(True, True) của src/vin2/a_do_nen.py ----
n = len(C); par = np.arange(n)
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
def u(i, j):
    a_, b_ = f(i), f(j)
    if a_ != b_: par[b_] = a_
ok = R.toa.notna().values & R.tang.notna().values
key = pd.Series(list(zip(pk, R.toa, R.tang)))
for _, idx in key[ok].groupby(key[ok]).groups.items():
    idx = np.asarray(idx)
    if len(idx) < 2: continue
    idx = idx[np.argsort(area[idx], kind="stable")]
    for p_, i in enumerate(idx):
        for j in idx[p_ + 1:]:
            if area[j] - area[i] > 1: break
            if abs(ngay[i] - ngay[j]) <= 60: u(i, j)
okm = R.ma_can_day_du.notna().values; km = pd.Series(list(zip(pk, R.ma_can_day_du)))
for _, idx in km[okm].groupby(km[okm]).groups.items():
    idx = np.asarray(idx)
    for p_, i in enumerate(idx):
        for j in idx[p_ + 1:]:
            if abs(ngay[i] - ngay[j]) <= 60: u(i, j)
lab = np.array([f(i) for i in range(n)]); sz = pd.Series(lab).map(pd.Series(lab).value_counts()).values
gop = L.components(n, [list(ts), [g if s >= 2 else None for g, s in zip(lab, sz)]])
fold = L.greedy_folds(gop, k=5, seed=D.SEED)
say(f"nhóm cùng căn ≥ 2 tin: {int((sz >= 2).sum())} tin; nhóm gộp {pd.Series(gop).nunique():,}; cỡ fold " + ", ".join(str(v) for v in pd.Series(fold).value_counts().sort_index()))
S["fold_ts_sua"] = -1; S.loc[S.index[icv], "fold_ts_sua"] = fold
G["KB"]["ts_sua"] = dict(m=cv, fold="fold_ts_sua", nhom=np.where(cv, 0, -1), cum=S.phan_khu.values, them=None)
p = G["chay"]("ts_sua", G["COLS"], G["PARAMS_V4"], False)
A = pd.read_parquet("results/vin2/oof_a/c3__i_sua.parquet")
assert (A.id.values == S.id.values[cv]).all()
dmax = np.abs(A.pred.values - p[cv]).max()
say(f"kiểm tái tạo c3 (i) sửa so với oof_a: chênh lớn nhất {dmax:.2e}")
assert dmax < 1e-9
pd.DataFrame({"id": C.id.values, "fold": fold, "gop": pd.factorize(gop)[0]}).to_parquet(D.FOLD_FILE)
say(f"đã ghi {D.FOLD_FILE}")

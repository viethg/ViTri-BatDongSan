# 7c, phép quyết định (decision_log điểm 314): ghép LightGBM (V6_PARAMS) + XGBoost (song sinh v6_thu_24) + Ridge (alpha 1), cùng cột của bậc nền.
# Trọng số chọn trong fold học: 5 fold trong GroupKFold theo nhom_don_vi (seed 42); mức giá khu vực và PCA văn bản tính lại lồng nhau;
# lưới w ≥ 0, Σw = 1, bước 0,05 (231 bộ), nhỏ nhất MSE ngoài fold trong; hòa → bộ có trọng số LightGBM lớn nhất. Học lại trên toàn tin học, ghép bằng w.
# Nền: v7 (7a, 7b không giữ: điểm 320, 321). Quy tắc (a) và (c): KTC trên 0 và ΔR² ≥ 0,005.
# Kiểm: LightGBM thành phần ở fold ngoài phải khớp OOF v7 đã lưu (lệch ≤ 1e-9).
# Chạy: python src/w4/w4_7c_ghep.py → results/w4/w4_7c.csv, w4_7c_trong_so.csv, log_w4_7c.txt; OOF + registry.
import sys, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb, xgboost as xgb
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import Ridge
from eval_lib import bootstrap_p1, metrics, iter_folds_p1, location_features_p1, SEED, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L

LOG = open(ROOT / "results/w4/log_w4_7c.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

# XGBoost: chép nguyên CO_DINH và xgb_params của src/w3/t3_xgboost.py (điểm 132); cấu hình song sinh v6_thu_24 từ results/w3/t3_cauhinh.csv
CO_DINH = dict(tree_method="hist", max_bin=255, gamma=0, reg_alpha=0, max_cat_to_onehot=4, grow_policy="lossguide", max_depth=0,
               enable_categorical=True, random_state=SEED, n_jobs=8, verbosity=0)
def xgb_params(r):
    return dict(n_estimators=int(r.n_estimators), learning_rate=float(r.learning_rate), max_leaves=int(r.num_leaves),
                min_child_weight=float(r.min_child_samples), subsample=float(r.subsample), colsample_bytree=float(r.colsample_bytree),
                reg_lambda=float(r.reg_lambda), **CO_DINH)
C = pd.read_csv(ROOT / "results/w3/t3_cauhinh.csv", encoding="utf-8-sig")
r24 = C[C.song_sinh == "v6_thu_24"].iloc[0]
XGBP = xgb_params(r24)
assert r24.co_toa_can_ho == "co", "v6_thu_24 dùng co_toa_can_ho (V6 đủ cột)"


class RidgeX:
    """Ridge alpha 1: cột số điền trung vị tin học + cờ thiếu, chuẩn hóa theo tin học; cột phân loại one-hot (theo danh mục của category)."""
    def fit(self, X, y):
        self.cat = [c for c in X.columns if isinstance(X[c].dtype, pd.CategoricalDtype)]
        self.num = [c for c in X.columns if c not in self.cat]
        self.med = X[self.num].median(); self.thieu = [c for c in self.num if X[c].isna().any()]
        Z = self._z(X, fit=True); self.m = Ridge(alpha=1.0).fit(Z, y); return self
    def _z(self, X, fit=False):
        N = X[self.num].fillna(self.med)
        if fit: self.mu, self.sd = N.mean(), N.std().replace(0, 1)
        N = (N - self.mu) / self.sd
        F = X[self.thieu].isna().astype(float).add_suffix("_thieu")
        O = pd.get_dummies(X[self.cat], dtype=float)
        return np.hstack([N.values, F.values, O.values])
    def predict(self, X): return self.m.predict(self._z(X))


TEN = ["LightGBM", "XGBoost", "Ridge"]
def ba_mo_hinh(Xtr, ytr, Xte):
    return np.c_[lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, ytr).predict(Xte),
                 xgb.XGBRegressor(**XGBP).fit(Xtr, ytr).predict(Xte),
                 RidgeX().fit(Xtr, ytr).predict(Xte)]
LUOI = np.array([(a / 20, c / 20, (20 - a - c) / 20) for a in range(21) for c in range(21 - a)])     # 231 bộ
assert len(LUOI) == 231
def chon_w(P, yy):
    mse = ((P @ LUOI.T - yy[:, None]) ** 2).mean(0)
    best = np.flatnonzero(np.isclose(mse, mse.min(), rtol=0, atol=1e-12))
    return LUOI[best[np.argmax(LUOI[best, 0])]], float(mse.min())

D, V = L.nap(); b = D.b; cv = D.cv; y = D.y[cv]; bcv = b[cv].reset_index(drop=True)
luu = L.oof_luu(D, "w4_2b_D_txt")
P_out = np.full((len(b), 3), np.nan); p_gh = np.full(len(b), np.nan); rows = []; t0 = time.time()
for f, tr, te in iter_folds_p1(b, L.COL):
    # trọng số từ 5 fold trong của tin học
    Pin = np.full((len(tr), 3), np.nan)
    for k, (a, c) in enumerate(GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=b.nhom_don_vi.values[tr])):
        ta, tc = tr[a], tr[c]
        La, Lc = location_features_p1(b.iloc[ta], b.iloc[tc], D.y[ta], "don_vi")
        Xa, Xc = L.khung(D, V, b, V6, ta, tc, La, Lc)
        Pin[c] = ba_mo_hinh(Xa, D.y[ta], Xc)
        say(f"  fold {f}, fold trong {k}: xong ({time.time() - t0:.0f} giây)")
    w, mse = chon_w(Pin, D.y[tr])
    # học lại trên toàn tin học
    Ltr, Lte = D.loc_feats(L.COL, f, tr, te)
    Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
    P_out[te] = ba_mo_hinh(Xtr, D.y[tr], Xte); p_gh[te] = P_out[te] @ w
    mse_mot = ((Pin - D.y[tr][:, None]) ** 2).mean(0)
    rows.append(dict(fold=f, w_lgb=w[0], w_xgb=w[1], w_ridge=w[2], mse_ghep_trong=mse, **{f"mse_trong_{t}": m for t, m in zip(TEN, mse_mot)}))
    say(f"fold {f}: w = LightGBM {w[0]:.2f}, XGBoost {w[1]:.2f}, Ridge {w[2]:.2f}; MSE trong: ghép {mse:.5f}, " +
        ", ".join(f"{t} {m:.5f}" for t, m in zip(TEN, mse_mot)) + f" ({time.time() - t0:.0f} giây)")
pd.DataFrame(rows).to_csv(ROOT / "results/w4/w4_7c_trong_so.csv", index=False, encoding="utf-8-sig")
lech = np.abs(P_out[cv, 0] - luu).max()
say(f"Kiểm: LightGBM thành phần so với OOF v7 đã lưu: lệch lớn nhất {lech:.2e}")
assert lech <= 1e-9, "LightGBM thành phần không khớp v7; dừng"
D.save_run("w4_7c_ghep", L.COL, p_gh, "7c (điểm 314): v7 ghép LightGBM + XGBoost + Ridge, trọng số trong fold học")
D.save_run("w4_7c_xgb_mot_minh", L.COL, P_out[:, 1], "7c, mô tả: XGBoost song sinh v6_thu_24 trên cột v7, một mình")
D.save_run("w4_7c_ridge_mot_minh", L.COL, P_out[:, 2], "7c, mô tả: Ridge alpha 1 trên cột v7, một mình")
bs = bootstrap_p1(y, {"v7": luu, "7c": p_gh[cv]}, bcv, "don_vi", base="v7").set_index("mô_hình").loc["7c"]
m7, mc = metrics(y, luu), metrics(y, p_gh[cv]); dr = mc["R2"] - m7["R2"]
kl = (("GIỮ → v8" if dr >= 0.005 else "KTC trên 0 nhưng ΔR² < 0,005 → không giữ") if bs.dR2_lo > 0
      else ("làm kém → không giữ" if bs.dR2_hi < 0 else "không phân biệt được với 0 → không giữ"))
mo = {t: metrics(y, P_out[cv, i]) for i, t in enumerate(TEN)}
pd.DataFrame([dict(phep="7c: ghép − v7", loai="QĐ", R2_nen=m7["R2"], R2=mc["R2"], dR2=dr, lo=bs.dR2_lo, hi=bs.dR2_hi, MdAPE_nen=m7["MdAPE_pct"],
                   MdAPE=mc["MdAPE_pct"], ket_luan=kl, **{f"R2_{t}_mot_minh": mo[t]["R2"] for t in TEN})]).to_csv(ROOT / "results/w4/w4_7c.csv", index=False, encoding="utf-8-sig")
say("Từng thành phần một mình (mô tả): " + "; ".join(f"{t} R² {mo[t]['R2']:.4f}, MdAPE {mo[t]['MdAPE_pct']:.2f}%" for t in TEN))
say(f"7c: R² {m7['R2']:.4f} → {mc['R2']:.4f}; ΔR² {dr:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}]; MdAPE {m7['MdAPE_pct']:.2f}% → {mc['MdAPE_pct']:.2f}% → {kl}")
LOG.close()

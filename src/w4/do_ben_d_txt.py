# Phép đo độ bền (decision_log điểm 336, #2 của rà soát độc lập; không tính phép thử, không đổi quyết định đã ghi):
# D-txt (= v7: cột V6 + mức giá khu vực + 32 PCA văn bản đã che, PCA trong fold, V6_PARAMS) − v6 trên fold_don_vi_s43…s46.
# v6: OOF đã lưu của từng lần chia. Bootstrap theo cặp 1.000 lần theo nhóm đơn vị (bootstrap_p1), seed 42.
# Chạy: python src/w4/do_ben_d_txt.py → results/w4/do_ben_d_txt.csv, log_do_ben_d_txt.txt (không ghi registry, không lưu OOF mới)
import sys, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from eval_lib import bootstrap_p1, metrics, iter_folds_p1, read_oof, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L

LOG = open(ROOT / "results/w4/log_do_ben_d_txt.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
D, V = L.nap(); b = D.b; cv = D.cv; y = D.y[cv]; bcv = b[cv].reset_index(drop=True)
rows = []
for s in [42, 43, 44, 45, 46]:
    col = f"fold_don_vi_s{s}"; t0 = time.time()
    p6 = read_oof(f"results/w2/oof_p1/v6__{col}.parquet").set_index("scope_row").loc[bcv.scope_row]
    assert np.allclose(p6.y.values, y)
    if s == 42:
        pt = L.oof_luu(D, "w4_2b_D_txt")                                  # s42: OOF đã lưu của D-txt (đã kiểm tái lập ở điểm 320)
    else:
        p = np.full(len(b), np.nan)
        for f, tr, te in iter_folds_p1(b, col):
            Ltr, Lte = D.loc_feats(col, f, tr, te)
            Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
            p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, D.y[tr]).predict(Xte)
        pt = p[cv]
    bs = bootstrap_p1(y, {"v6": p6.pred.values, "D_txt": pt}, bcv, "don_vi", base="v6").set_index("mô_hình").loc["D_txt"]
    m6, mt = metrics(y, p6.pred.values), metrics(y, pt)
    rows.append(dict(lan_chia=col, R2_v6=m6["R2"], R2_D_txt=mt["R2"], dR2=mt["R2"] - m6["R2"], lo=bs.dR2_lo, hi=bs.dR2_hi, MdAPE_v6=m6["MdAPE_pct"], MdAPE_D_txt=mt["MdAPE_pct"]))
    r = rows[-1]
    say(f"{col}: v6 {r['R2_v6']:.4f} → D-txt {r['R2_D_txt']:.4f}; ΔR² {r['dR2']:+.4f} [{r['lo']:+.4f}; {r['hi']:+.4f}]; MdAPE {r['MdAPE_v6']:.2f}% → {r['MdAPE_D_txt']:.2f}% ({time.time() - t0:.0f} giây)")
T = pd.DataFrame(rows); T.to_csv(ROOT / "results/w4/do_ben_d_txt.csv", index=False, encoding="utf-8-sig")
k = T[T.lan_chia != "fold_don_vi_s42"]
say(f"\nTrung bình s43–s46: ΔR² {k.dR2.mean():+.4f} (nhỏ nhất {k.dR2.min():+.4f}, lớn nhất {k.dR2.max():+.4f}); số lần KTC > 0: {(k.lo > 0).sum()}/4; số lần ΔR² ≥ 0,005: {(k.dR2 >= 0.005).sum()}/4")
say(f"Trung bình cả 5 lần chia (s42–s46): ΔR² {T.dR2.mean():+.4f}")
LOG.close()

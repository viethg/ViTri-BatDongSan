# W4 2b, phép thử (decision_log điểm 217–218, 223–224): D-txt (phép quyết định) và A-txt (phép phân tích); phân rã G* (phép đo).
# Chỉ phần CV, fold_don_vi_s42. PCA 32 thành phần khớp trong từng fold, chỉ trên tin học. Vector: cache/w4/2b_vec_che.npy (không vào git).
# Chạy (sau src/w4/w4_2b_nhung.py che): python src/w4/w4_2b_phep_thu.py → results/w4/w4_2b.csv, w4_2b_phan_ra.csv, log_w4_2b.txt;
#   dự đoán ngoài fold results/w2/oof_p1/w4_2b_D_txt__fold_don_vi_s42.parquet, w4_2b_A_txt__…; dòng mới trong registry.
import sys, time
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.decomposition import PCA
from eval_lib import read_oof, iter_folds_p1, bootstrap_p1, metrics, md5_inputs, SEED, ROOT
from features import V2, V6, V6_PARAMS
import p1_model_lib as M

COL, K = "fold_don_vi_s42", 32
LOG = open(ROOT / "results/w4/log_w4_2b.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

D = M.Data()
b, y_all = D.b, D.y
# vector theo thứ tự cache/w4/2b_van_ban_che.parquet → dòng của D.b (theo scope_row)
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet", columns=["scope_row"])
E = np.load(ROOT / "cache/w4/2b_vec_che.npy")
assert E.shape == (len(vb), 768) and len(vb) == 43187
pos = pd.Series(np.arange(len(b)), index=b.scope_row.values).loc[vb.scope_row.values].values
V = np.full((len(b), 768), np.nan, dtype=np.float32); V[pos] = E
assert np.isfinite(V[D.cv]).all() and np.isnan(V[~D.cv]).all()           # chỉ phần CV có vector
TXT = [f"txt_{i:02d}" for i in range(K)]

pca_info = []
def run(cols, params, ten):
    p = np.full(len(b), np.nan)
    for f, tr, te in iter_folds_p1(b, COL):
        pca = PCA(K, random_state=SEED).fit(V[tr])                       # chỉ tin học của fold
        Ttr = pd.DataFrame(pca.transform(V[tr]), columns=TXT, index=b.index[tr])
        Tte = pd.DataFrame(pca.transform(V[te]), columns=TXT, index=b.index[te])
        Ltr, Lte = D.loc_feats(COL, f, tr, te)
        Xtr = b.iloc[tr][cols].join(Ltr).join(Ttr); Xte = b.iloc[te][cols].join(Lte).join(Tte)
        p[te] = lgb.LGBMRegressor(**params).fit(Xtr, y_all[tr]).predict(Xte)
        pca_info.append(dict(mo_hinh=ten, fold=f, phuong_sai_giu=float(pca.explained_variance_ratio_.sum())))
    return p

# md5 7 file đầu vào so với dòng v6 và v2 (s42) trong registry
reg = pd.read_csv(ROOT / "results/w2/registry.csv", encoding="utf-8-sig")
hien = md5_inputs()
cot = {"md5_df_scope_p1": "df_scope_p1", "md5_groups_p1": "groups_p1", "md5_folds_p1": "folds_p1", "md5_tab_features_p1": "tab_features_p1",
       "md5_osm_p1": "osm_p1", "md5_sat_p1": "sat_p1", "md5_unit_xy_p1": "unit_xy_p1"}
cv = D.cv; bcv = b[cv].reset_index(drop=True); y = y_all[cv]
nen = {}
for tag, cols, prm in [("v6", V6, V6_PARAMS), ("v2", V2, M.PARAMS_V4)]:
    dong = reg[(reg.bac == tag) & (reg.lan_chia == COL)].iloc[-1]
    if all(dong[c] == hien[k] for c, k in cot.items()):
        d = read_oof(f"results/w2/oof_p1/{tag}__{COL}.parquet").set_index("scope_row").loc[bcv.scope_row]
        assert np.allclose(d.y.values, y) and d.pred.notna().all()
        nen[tag] = d.pred.values
        say(f"{tag}: md5 7 file khớp registry → dùng lại dự đoán ngoài fold đã lưu; R² {metrics(y, nen[tag])['R2']:.4f}")
    else:
        p = D.run_gbm(cols, COL, prm); D.save_run(f"w4_2b_{tag}_chay_lai", COL, p, "W4 2b: md5 không khớp, chạy lại"); nen[tag] = p[cv]
        say(f"{tag}: md5 KHÔNG khớp → chạy lại; R² {metrics(y, nen[tag])['R2']:.4f}")

rows, moi = [], {}
for ma, cols, prm, base, loai in [("D_txt", V6, V6_PARAMS, "v6", "QĐ"), ("A_txt", V2, M.PARAMS_V4, "v2", "PT")]:
    t0 = time.time()
    p = run(cols, prm, ma)
    r = D.save_run(f"w4_2b_{ma}", COL, p, f"W4 2b (điểm 217–218, 223): {base} + {K} cột PCA văn bản đã che, vietnamese-embedding")
    moi[ma] = p[cv]
    bs = bootstrap_p1(y, {base: nen[base], ma: moi[ma]}, bcv, "don_vi", base=base).set_index("mô_hình").loc[ma]
    dR2 = metrics(y, moi[ma])["R2"] - metrics(y, nen[base])["R2"]
    mae = lambda v: np.abs(np.exp(v) - np.exp(y)).mean()
    rows.append(dict(ma=ma, loai=loai, nen=base, R2_nen=metrics(y, nen[base])["R2"], R2=r["R2"], dR2=dR2, lo=bs.dR2_lo, hi=bs.dR2_hi,
                     MdAPE_nen=metrics(y, nen[base])["MdAPE_pct"], MdAPE=r["MdAPE_pct"], dMAE_trieu=mae(moi[ma]) - mae(nen[base]),
                     phuong_sai_PCA_tb=np.mean([x["phuong_sai_giu"] for x in pca_info if x["mo_hinh"] == ma])))
    say(f"{ma}: R² {r['R2']:.4f} ({time.time() - t0:.0f} giây)")
T = pd.DataFrame(rows)
d0 = T.set_index("ma").loc["D_txt"]
T["ket_luan"] = ""
T.loc[T.ma == "D_txt", "ket_luan"] = ("GIỮ: là v7, dùng cho tập kiểm tra cuối ở tuần 6, không tinh chỉnh lại tham số" if (d0.lo > 0 and d0.dR2 >= 0.005)
                                      else "KHÔNG giữ: v6 vẫn là mô hình cuối")
a0 = T.set_index("ma").loc["A_txt"]
T.loc[T.ma == "A_txt", "ket_luan"] = "có đóng góp" if a0.lo > 0 else ("làm kém" if a0.hi < 0 else "không phân biệt được với 0")
T.to_csv(ROOT / "results/w4/w4_2b.csv", index=False, encoding="utf-8-sig")
P = pd.DataFrame(pca_info)
say(f"\nPCA {K} thành phần, phương sai giữ lại theo fold: " + "; ".join(f"{r.mo_hinh} f{r.fold} {r.phuong_sai_giu:.1%}" for r in P.itertuples()))
say("\n=== Phép thử ===")
for r in T.itertuples():
    say(f"  {r.ma} ({r.loai}) = {r.nen} + {K} PCA văn bản: R² {r.R2_nen:.4f} → {r.R2:.4f} | ΔR² {r.dR2:+.4f} [{r.lo:+.4f}; {r.hi:+.4f}] | "
        f"MdAPE {r.MdAPE_nen:.2f}% → {r.MdAPE:.2f}% | ΔMAE {r.dMAE_trieu:+.2f} triệu/m² | {r.ket_luan}")

# ---------- phân rã G* (điểm 224; như src/w3/t11b_phan_ra.py) ----------
g_code, g_uni = pd.factorize(bcv.nhom_don_vi); NG = len(g_uni)
rng = np.random.default_rng(SEED)
W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(1000)]).astype(float)
Vy = y.var()
pr = []
for ten, pred in [("v6", nen["v6"]), ("D_txt", moi["D_txt"])]:
    r = y - pred
    dd = pd.DataFrame({"u": bcv.unit_cv.values, "g": g_code, "r": r})
    s = dd.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), q=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.q.values, s.g.values
    def tinh(c):
        N, J = (c * n_j).sum(), c.sum()
        G = (c * t_j ** 2 / n_j).sum(); Tt = (c * (q_j - t_j ** 2 / n_j)).sum(); S = (c * q_j).sum()
        s2 = Tt / (N - J); Gs = G - J * s2
        return dict(Gs_NV=Gs / (N * Vy), trong_NV=(Tt + J * s2) / (N * Vy), Gs_S=Gs / S, S_NV=S / (N * Vy))
    o = tinh(np.ones(len(s)))
    assert np.isclose(o["Gs_NV"] + o["trong_NV"], ((r ** 2).sum()) / ((y - y.mean()) ** 2).sum(), rtol=1e-10)
    bs = pd.DataFrame([tinh(w[g_j]) for w in W])
    pr.append(dict(mo_hinh=ten, mot_tru_R2=o["S_NV"], Gs_NV=o["Gs_NV"], Gs_NV_lo=np.percentile(bs.Gs_NV, 2.5), Gs_NV_hi=np.percentile(bs.Gs_NV, 97.5),
                   trong_NV=o["trong_NV"], Gs_S_pct=o["Gs_S"] * 100, Gs_S_lo=np.percentile(bs.Gs_S, 2.5) * 100, Gs_S_hi=np.percentile(bs.Gs_S, 97.5) * 100))
PR = pd.DataFrame(pr); PR.to_csv(ROOT / "results/w4/w4_2b_phan_ra.csv", index=False, encoding="utf-8-sig")
say("\n=== Phân rã sai số giữa/trong đơn vị (G*, như T11b) ===")
for x in PR.itertuples():
    say(f"  {x.mo_hinh}: 1 − R² {x.mot_tru_R2:.4f} = giữa đơn vị G*/(NV) {x.Gs_NV:.4f} [{x.Gs_NV_lo:.4f}; {x.Gs_NV_hi:.4f}] + trong đơn vị {x.trong_NV:.4f}; "
        f"phần giữa {x.Gs_S_pct:.1f}% [{x.Gs_S_lo:.1f}; {x.Gs_S_hi:.1f}] của Σr²")
LOG.close()

# geo_n bổ sung (decision_log.md điểm 466 (2)): tình huống "đường đã có giao dịch" = chia ngẫu nhiên 5 fold, seed 42.
# Phép đo bổ sung (điều phối đã ghi ước đoán, luật đọc ở điểm 466). Chỉ phần CV. Ghi results/geo/n_oof/, results/geo/n5_*.csv, nối phần f vào n_bang_slide.csv.
#   Đà Nẵng: L1, L3 đúng như A0 (a_lib: cột L0 (+XY+OSM_P1), V6_PARAMS, mức giá khu vực lồng trong fold), lần chia fold_ngau_nhien của folds_p1
#     (5 fold, greedy theo nhóm tài sản, seed 42: tin trùng của cùng một BĐS không nằm hai bên); fold trong của mức giá khu vực theo nhóm tài sản
#     (location_features_p1, scheme "ngau_nhien", như thang v0–v8 tuần 2).
#   TP. HCM, Hà Nội (HF): K1, K5 như geo_g (PARAMS_V4), lần chia dựng như Đà Nẵng: greedy_folds(nhóm tài sản, 5, seed 42) trên phần CV.
# Kiểm đường code: Đà Nẵng chạy lại a0_L1 ở S1 (fold_don_vi_s42) so với OOF đã lưu; HF chạy lại K1 fold 0 của S1 so với g_oof.
# Chạy: python src/geo/n5_ngau_nhien.py dn|hcm|hn
import sys, os, time, gc
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, psutil
from n_lib import Log, ghi_csv, KQ, ROOT

tp = sys.argv[1]; assert tp in ("dn", "hcm", "hn")
NJ = 3
OO = KQ / "n_oof"; OO.mkdir(exist_ok=True)
log = Log(KQ / "n_log.txt")
log(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | n5_ngau_nhien {tp} | pid {os.getpid()} =====")


def cho_ram():
    while psutil.virtual_memory().available / 1e9 < 1.5:
        log(f"  RAM trống {psutil.virtual_memory().available / 1e9:.1f} GB < 1,5 GB → chờ 60 giây"); time.sleep(60)


def ghi_oof(path, df):
    tmp = str(path) + ".tmp"; df.to_parquet(tmp, index=False); os.replace(tmp, path)


import lightgbm as lgb
if tp == "dn":
    import a_lib as A
    from eval_lib import iter_folds_p1, location_features_p1, metrics
    PARAMS = dict(A.V6_PARAMS, n_jobs=NJ)
    D = A.Du(); b = D.b
    BAC = {"L1": A.L0, "L3": A.L0 + A.XY + A.OSM_P1}

    def chay_dn(cols, fold_col, scheme, chi_fold=None):
        p = np.full(len(b), np.nan)
        for f, tr, te in iter_folds_p1(b, fold_col):
            if chi_fold is not None and f != chi_fold:
                continue
            cho_ram()
            Ltr, Lte = location_features_p1(b.iloc[tr], b.iloc[te], D.y[tr], scheme)
            Xtr, Xte = b.iloc[tr][cols].join(Ltr), b.iloc[te][cols].join(Lte)
            p[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, D.y[tr]).predict(Xte)
        return p[D.cv]

    # kiểm đường code: a0_L1 ở S1
    t0 = time.time()
    p = chay_dn(BAC["L1"], "fold_don_vi_s42", "don_vi")
    cu = pd.read_parquet(KQ / "a_oof/a0_L1__S1.parquet")
    assert (cu.scope_row.values == D.bcv.scope_row.values).all()
    log(f"  Kiểm đường code: L1 ở S1 (n_jobs {NJ}) so với a0_L1__S1 (n_jobs 6): lệch dự đoán lớn nhất {np.abs(p - cu.pred.values).max():.2e}; "
        f"MdAPE {metrics(D.yc, p)['MdAPE_pct']:.4f} so với {metrics(D.yc, cu.pred.values)['MdAPE_pct']:.4f} ({time.time() - t0:.0f} giây)")
    for bac, cols in BAC.items():
        f = OO / f"n5_dn_{bac}__ngau_nhien.parquet"
        if f.exists():
            log(f"  {f.name}: đã có, bỏ qua"); continue
        t0 = time.time(); p = chay_dn(cols, "fold_ngau_nhien", "ngau_nhien")
        assert np.isfinite(p).all()
        ghi_oof(f, pd.DataFrame({"scope_row": D.bcv.scope_row.values, "id": D.bcv.id.values, "y": D.yc, "pred": p}))
        log(f"  dn {bac} ngẫu nhiên: MdAPE {metrics(D.yc, p)['MdAPE_pct']:.2f}% R² {metrics(D.yc, p)['R2']:.4f} ({len(cols)} cột + mức giá khu vực; {time.time() - t0:.0f} giây)")
else:
    from sklearn.model_selection import GroupKFold
    from eval_lib import LocationEncoder, SEED, metrics
    from p1_lib import greedy_folds
    import d_lib as Dl
    from g_lib import TP, ROOT_IN
    PARAMS = {**Dl.PARAMS, "n_jobs": NJ}
    b, y, _, MH0 = Dl.nap_hf(tp, "fold_don_vi_s42")
    Fd = pd.read_parquet(TP[tp]["folds"], columns=["id", "fold_don_vi_s42"]).set_index("id").loc[b.id.values]
    gfile = {"hcm": "results/w4/hcm_groups.parquet", "hn": "results/w4/hn/hn_groups.parquet"}[tp]
    G = pd.read_parquet(gfile, columns=["id", "nhom_tai_san"], filters=[("id", "in", b.id.tolist())]).set_index("id").loc[b.id.values]
    b["nhom_tai_san"] = G.nhom_tai_san.values
    XY = pd.read_parquet(f"{ROOT_IN}{tp}_tin_xy.parquet").set_index("id").loc[b.id.values]
    OS = pd.read_parquet(f"{ROOT_IN}{tp}_tin_osm.parquet").set_index("id").loc[b.id.values]
    C_XY = ["x", "y_utm"]; C_OSM = list(OS.columns)
    for c in C_XY: b[c] = XY[c].values
    for c in C_OSM: b[c] = OS[c].values.astype(float)
    L0 = MH0["L0"][0]; H2 = MH0["K5"][0]
    MH = {"K1": L0, "K5": H2 + C_XY + C_OSM}
    fold_nn = greedy_folds(b.nhom_tai_san.values, k=5, seed=SEED)
    log(f"  {tp}: {len(b):,} tin; {b.nhom_tai_san.nunique():,} nhóm tài sản; cỡ fold ngẫu nhiên {np.bincount(fold_nn).tolist()}; "
        f"nhóm tài sản nằm ở > 1 fold: {(pd.Series(fold_nn).groupby(b.nhom_tai_san.values).nunique() > 1).sum()}")
    ghi_oof(OO / f"n5_{tp}_khung_ngau_nhien.parquet", pd.DataFrame({"id": b.id.values, "y": y, "fold_ngau_nhien": fold_nn}))

    def loc(trk, te, grp):
        sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(trk)), groups=grp[trk])
        parts = [LocationEncoder().fit(b.iloc[trk[a]], y[trk[a]]).transform(b.iloc[trk[c]]) for a, c in sp]
        return pd.concat(parts).loc[b.index[trk]], LocationEncoder().fit(b.iloc[trk], y[trk]).transform(b.iloc[te])

    def chay_hf(cols, fold, grp, chi_fold=None):
        p = np.full(len(b), np.nan)
        for f in range(5):
            if chi_fold is not None and f != chi_fold:
                continue
            cho_ram()
            tr, te = np.where(fold != f)[0], np.where(fold == f)[0]
            Ltr, Lte = loc(tr, te, grp)
            Xtr, Xte = b.iloc[tr][cols].join(Ltr), b.iloc[te][cols].join(Lte)
            p[te] = lgb.LGBMRegressor(**PARAMS).fit(Xtr, y[tr]).predict(Xte)
            gc.collect()
        return p

    # kiểm đường code: K1 fold 0 của S1 so với g_oof
    t0 = time.time()
    fd = Fd.fold_don_vi_s42.values
    p = chay_hf(MH["K1"], fd, b.nhom_don_vi.values, chi_fold=0)
    cu = pd.read_parquet(f"results/geo/g_oof/{tp}_S1_K1_p100.parquet").set_index("id").loc[b.id.values]
    m = fd == 0
    log(f"  Kiểm đường code: K1 S1 fold 0 (n_jobs {NJ}) so với g_oof (n_jobs 2): lệch dự đoán lớn nhất {np.abs(p[m] - cu.pred.values[m]).max():.2e} ({time.time() - t0:.0f} giây)")
    for bac, cols in MH.items():
        f = OO / f"n5_{tp}_{bac}__ngau_nhien.parquet"
        if f.exists():
            log(f"  {f.name}: đã có, bỏ qua"); continue
        t0 = time.time(); p = chay_hf(cols, fold_nn, b.nhom_tai_san.values)
        assert np.isfinite(p).all()
        ghi_oof(f, pd.DataFrame({"id": b.id.values, "y": y, "pred": p}))
        r = metrics(y, p)
        log(f"  {tp} {bac} ngẫu nhiên: MdAPE {r['MdAPE_pct']:.2f}% R² {r['R2']:.4f} ({len(cols)} cột + mức giá khu vực; {time.time() - t0:.0f} giây)")
log(f"Xong n5 {tp}.")

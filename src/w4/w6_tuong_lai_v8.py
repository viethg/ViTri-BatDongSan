# A1 (decision_log điểm 389; 1 PT, mô tả): v6, v7, v8 ở kịch bản TIN TƯƠNG LAI của Đà Nẵng nhà đất. Chỉ phần CV.
# Cách chia fold_thoi_gian: học tin đăng đến 12/2025, kiểm tra tin từ 01/2026 (T). Bản đính chính (điểm 211): T_sạch = T bỏ tin có bản sao
# cùng nhóm tài sản ở phần học. Mức giá khu vực location_features_p1(…, "thoi_gian") (fold trong theo nhóm tài sản). V6_PARAMS, n_jobs=4.
# v7 = v6 + PCA 32 vector văn bản đã che (cache/w4/2b_vec_che.npy, khớp trên tin học); v8 = v7 + điểm Ridge (cấu hình 7e, lồng 5 fold trong theo
# nhóm đơn vị, w6_tfidf_nhanh trên văn bản đã che cache/w4/2b_van_ban_che.parquet) + 15 cột điều chế (như phần nhà đất của cham_tap_khoa.py).
# Chạy: python src/w4/w6_tuong_lai_v8.py → results/w4/tuong_lai/*.csv, log_tuong_lai.txt; dự đoán tin kiểm tra results/w4/tuong_lai/oof/
import sys, time, unicodedata
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w2"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.decomposition import PCA
from eval_lib import SEED, ROOT, load_p1, read_oof, location_features_p1, bootstrap_p1, git_commit
from features import V6, V6_PARAMS, CAT_P1
import w6_7e_lib as E7
import w6_tfidf_nhanh as TN

OUT = ROOT / "results/w4/tuong_lai"; (OUT / "oof").mkdir(parents=True, exist_ok=True)
LOG = open(OUT / "log_tuong_lai.txt", "a", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
say(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} | A1 tin tương lai v6/v7/v8 | điểm 389 | commit {git_commit()} =====")
PRM = dict(V6_PARAMS, n_jobs=4)

b = load_p1(with_osm=True, with_sat=False)
for c in CAT_P1: b[c] = b[c].astype("category")                          # như p1_model_lib.Data
y = b.y.values; cvm = (b.tap == "cv").values; fold = b.fold_thoi_gian.values
tr = np.flatnonzero(cvm & (fold == 0)); te = np.flatnonzero(cvm & (fold == 1))
lo_ri = b.nhom_tai_san.values[te].astype(str); lo_ri = np.isin(lo_ri, b.nhom_tai_san.values[tr].astype(str))
say(f"Tin học {len(tr):,}; tin kiểm tra T {len(te):,}; có bản sao cùng tài sản ở phần học {lo_ri.sum():,}; T_sạch {(~lo_ri).sum():,}")
# vector và văn bản đã che (như phần nhà đất của cham_tap_khoa.py)
V = np.full((len(b), 768), np.nan, dtype=np.float32); pos_sr = pd.Series(np.arange(len(b)), index=b.scope_row.values)
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet", columns=["scope_row", "id", "van_ban"]); ii = pos_sr.loc[vb.scope_row.values].values
V[ii] = np.load(ROOT / "cache/w4/2b_vec_che.npy"); assert (b.id.values[ii] == vb.id.values).all()
TXT8 = np.array([None] * len(b), dtype=object); TXT8[ii] = [unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values]; del vb
co_vb = np.array([t is not None for t in TXT8]); assert co_vb[cvm].all() and np.isfinite(V[cvm]).all()
E7.kiem_trung(); DC8 = E7.dieu_che(b.iloc[np.flatnonzero(co_vb)], TXT8[co_vb])
for c in E7.DC_COLS:
    b[c] = np.nan; b.loc[b.index[co_vb], c] = DC8[c].values
cv_idx = np.flatnonzero(cvm); t0 = time.time(); KHO = TN.dem(TXT8[cv_idx]); kk = lambda idx: np.searchsorted(cv_idx, idx)
say(f"Kho đếm phần CV: {KHO['C'].shape[0]:,} văn bản × {KHO['C'].shape[1]:,} cụm ({time.time() - t0:.0f} giây)")

t0 = time.time()
Ltr, Lte = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], "thoi_gian")
X6tr, X6te = b.iloc[tr][V6].join(Ltr), b.iloc[te][V6].join(Lte)
P = {"v6": lgb.LGBMRegressor(**PRM).fit(X6tr, y[tr]).predict(X6te)}
o = read_oof("results/w2/oof_p1/v6__fold_thoi_gian.parquet").set_index("scope_row").loc[b.scope_row.values[te]]
r2 = lambda yy, p: 1 - ((yy - p) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
l6 = np.abs(o.pred.values - P["v6"]).max(); dr = abs(r2(y[te], o.pred.values) - r2(y[te], P["v6"]))
say(f"Kiểm v6 (4 luồng) so với OOF v6__fold_thoi_gian (8 luồng): lệch dự đoán lớn nhất {l6:.2e}; lệch R² {dr:.2e} ({time.time() - t0:.0f} giây)")
assert dr <= 1e-4, "v6 lệch R² > 1e-4: dừng"
pca = PCA(32, random_state=SEED).fit(V[tr]); T_ = [f"txt_{i:02d}" for i in range(32)]
Ttr = pd.DataFrame(pca.transform(V[tr]), columns=T_, index=b.index[tr]); Tte = pd.DataFrame(pca.transform(V[te]), columns=T_, index=b.index[te])
P["v7"] = lgb.LGBMRegressor(**PRM).fit(X6tr.join(Ttr), y[tr]).predict(X6te.join(Tte))
s_tr, s_te = TN.diem_mot(KHO, y[cv_idx], b.nhom_don_vi.values[cv_idx], kk(tr), kk(te))
P["v8"] = lgb.LGBMRegressor(**PRM).fit(X6tr.join(Ttr).assign(txt_ridge=s_tr).join(b.iloc[tr][E7.DC_COLS]), y[tr]).predict(
    X6te.join(Tte).assign(txt_ridge=s_te).join(b.iloc[te][E7.DC_COLS]))
say(f"Học xong v6, v7, v8 ({time.time() - t0:.0f} giây)")
pd.DataFrame({"scope_row": b.scope_row.values[te], "y": y[te], **{k: v for k, v in P.items()}}).to_parquet(OUT / "oof/v6_v7_v8__fold_thoi_gian.parquet")

# ---- chỉ số ----
bt = b.iloc[te].reset_index(drop=True); yt = y[te]
thang = pd.read_parquet(ROOT / "data/processed/df_scope_p1.parquet", columns=["published_at"]).published_at.values[bt.scope_row.values]
thang = pd.to_datetime(thang).strftime("%m/%Y")
def wmedian(v, w):
    o = np.argsort(v); v = v[o]; w = w[:, o]; c = np.cumsum(w, axis=1); return v[np.argmax(c >= c[:, -1:] / 2, axis=1)]
rows, rows_t = [], []
for tap, m in [("T_sạch (đính chính, bỏ 272 tin)", ~lo_ri), ("T (đủ)", np.ones(len(te), bool))]:
    yy, bb = yt[m], bt[m]; pr = {k: v[m] for k, v in P.items()}
    ci = bootstrap_p1(yy, pr, bb, "thoi_gian").set_index("mô_hình")
    for k, p in pr.items():
        ape = np.abs(np.exp(p - yy) - 1) * 100
        rows.append(dict(tap=tap, n=int(m.sum()), mo_hinh=k, R2=r2(yy, p), R2_lo=ci.loc[k, "R2_lo"], R2_hi=ci.loc[k, "R2_hi"], MdAPE=np.median(ape),
                         PPE10=(ape < 10).mean() * 100, PPE20=(ape < 20).mean() * 100))
    for a, c in [("v8", "v7"), ("v8", "v6"), ("v7", "v6")]:
        bs = bootstrap_p1(yy, {c: pr[c], a: pr[a]}, bb, "thoi_gian", base=c).set_index("mô_hình").loc[a]
        rows.append(dict(tap=tap, n=int(m.sum()), mo_hinh=f"{a} − {c}", R2=r2(yy, pr[a]) - r2(yy, pr[c]), R2_lo=bs.dR2_lo, R2_hi=bs.dR2_hi,
                         MdAPE=np.median(np.abs(np.exp(pr[a] - yy) - 1)) * 100 - np.median(np.abs(np.exp(pr[c] - yy) - 1)) * 100))
    # MdPE theo tháng kiểm tra (bootstrap theo nhóm đơn vị, seed 42)
    cl = pd.factorize(bb.nhom_don_vi.values)[0]; K = cl.max() + 1
    W = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
    for th in sorted(set(thang[m]), key=lambda s: (s[3:], s[:2])):
        mt = thang[m] == th
        for k, p in pr.items():
            pe = (np.exp(p - yy) - 1) * 100; w = W[:, cl[mt]]
            bsm = np.concatenate([wmedian(pe[mt], w[s:s + 100]) for s in range(0, 1000, 100)])
            rows_t.append(dict(tap=tap, thang=th, n=int(mt.sum()), mo_hinh=k, MdPE=np.median(pe[mt]), MdPE_lo=np.percentile(bsm, 2.5), MdPE_hi=np.percentile(bsm, 97.5)))
R = pd.DataFrame(rows); RT = pd.DataFrame(rows_t)
R.to_csv(OUT / "tuong_lai_v8.csv", index=False, encoding="utf-8-sig"); RT.to_csv(OUT / "tuong_lai_v8_thang.csv", index=False, encoding="utf-8-sig")
for r in R.itertuples():
    if "−" in r.mo_hinh:
        say(f"  {r.tap:32s} {r.mo_hinh:8s} ΔR² {r.R2:+.4f} [{r.R2_lo:+.4f}; {r.R2_hi:+.4f}] | ΔMdAPE {r.MdAPE:+.2f}")
    else:
        say(f"  {r.tap:32s} {r.mo_hinh:8s} n {r.n:,} | R² {r.R2:.4f} [{r.R2_lo:.4f}; {r.R2_hi:.4f}] | MdAPE {r.MdAPE:.2f}% | PPE10 {r.PPE10:.1f}% | PPE20 {r.PPE20:.1f}%")
for r in RT.itertuples():
    say(f"  MdPE {r.tap:32s} {r.thang} n {r.n:6,} {r.mo_hinh}: {r.MdPE:+.2f}% [{r.MdPE_lo:+.2f}; {r.MdPE_hi:+.2f}]")
say(f"Kết thúc {time.strftime('%H:%M')}")
LOG.close()

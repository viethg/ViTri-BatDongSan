# Vinhomes V13: chấm tập khóa MỘT LẦN (c1, c4, bậc cuối c3; kịch bản chính) + G* + khoảng dự đoán. Dự đoán từng tin chỉ trong bộ nhớ.
# Chạy: python src/vin/vin_cham_tap_khoa.py → results/vin/vin_tap_khoa.csv, vin_tap_khoa_khoang.csv, log_vin_tap_khoa.txt
import sys
sys.argv = ["vin_mo_hinh.py", "cham"]
exec(open("src/vin/vin_mo_hinh.py", encoding="utf-8").read().split("KBS = [")[0])
sys.path.insert(0, "src/w2")
import g2_b1_lib as G
from w6_phan_ra import phan_ra
LG = open("results/vin/log_vin_tap_khoa.txt", "w", encoding="utf-8")
def noi(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LG, flush=True)
assert md5("data/lockbox/vin_lockbox_ids.csv") == "2fe70b3639dabc8a67c4cca2f034dd51"
kh = (S.tap == "khoa").values
assert set(S.id[kh]) == set(pd.read_csv("data/lockbox/vin_lockbox_ids.csv", usecols=["id"], encoding="utf-8-sig").id) and (S.ro_pk.values[kh] == 1).all()
tr, te = np.flatnonzero(cv & ro), np.flatnonzero(kh)
noi(f"Tập khóa Vinhomes: {len(te):,} tin, {S.nhom_pk[kh].nunique()} nhóm phân khu; học trên {len(tr):,} tin phần CV rõ phân khu. md5 khớp; tập id khớp.")
tt = trang_thai(); assert tt["bac_cuoi"] == "c3" and not tt["c4_giu"]

# mức giá khu vực cho c1 (như te_feats; tập khớp = toàn phần học)
g = S.nhom_pk.values[tr]; parts, cp = [], []
for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=g):
    parts.append(LocationEncoder().fit(LOCDF.iloc[tr[a]], y[tr[a]]).transform(LOCDF.iloc[tr[c]])); cp.append(dem(tr[a], tr[c]))
ren = dict(zip(["te_quan", "te_phuong", "te_unit", "n_unit_train"], TE[:4]))
A = np.c_[pd.concat(parts).loc[LOCDF.index[tr]].rename(columns=ren)[TE[:4]].values, pd.concat(cp).loc[LOCDF.index[tr]].values]
B = np.c_[LocationEncoder().fit(LOCDF.iloc[tr], y[tr]).transform(LOCDF.iloc[te]).rename(columns=ren)[TE[:4]].values, dem(tr, te).values]
for M_ in (A, B):
    for i_te, i_n in [(0, 5), (1, 4), (2, 3)]:
        M_[M_[:, i_n] == 0, i_te] = np.nan
noi(f"  c1: tin tập khóa có te_dt trống {np.isnan(B[:, 1]).mean():.1%}, te_pk trống {np.isnan(B[:, 2]).mean():.1%}")

def fit_pred(cols, params, te_on):
    Xtr, Xte = X.iloc[tr][cols].reset_index(drop=True), X.iloc[te][cols].reset_index(drop=True)
    if te_on:
        Xtr[TE] = A; Xte[TE] = B
    return lgb.LGBMRegressor(**params).fit(Xtr, y[tr]).predict(Xte)
C3 = list(C0) + OSM
P = {"c1": fit_pred(C0, PARAMS_V4, True), "c3": fit_pred(C3, PARAMS_V4, False), "c4": fit_pred(C3, tt["c4_params"], False)}
yk = y[te]; gk, W = G.ma_tran_bs(S.nhom_pk.values[te])
def r2w(p, w):
    ww = w[gk]; my = (ww * yk).sum() / ww.sum()
    return 1 - (ww * (yk - p) ** 2).sum() / (ww * (yk - my) ** 2).sum()
rows, BS = {}, {}
for k, p in P.items():
    e = np.exp(p - yk) - 1; a = np.abs(e)
    BS[k] = np.array([r2w(p, w) for w in W]); md = G.bs_trung_vi(a, gk, W) * 100; p10 = G.bs_tb((a < 0.10).astype(float), gk, W) * 100
    r = dict(bac=k, n=len(yk), R2=1 - ((yk - p) ** 2).sum() / ((yk - yk.mean()) ** 2).sum(), R2_lo=np.percentile(BS[k], 2.5), R2_hi=np.percentile(BS[k], 97.5),
             RMSE_log=np.sqrt(((yk - p) ** 2).mean()), MAE=np.abs(np.exp(p) - np.exp(yk)).mean(), MdAE=np.median(np.abs(np.exp(p) - np.exp(yk))),
             MdAPE=np.median(a) * 100, MdAPE_lo=np.percentile(md, 2.5), MdAPE_hi=np.percentile(md, 97.5), MdPE=np.median(e) * 100,
             PPE10=(a < 0.10).mean() * 100, PPE10_lo=np.percentile(p10, 2.5), PPE10_hi=np.percentile(p10, 97.5), PPE20=(a < 0.20).mean() * 100)
    rows[k] = r
    noi(f"  {k}: MdAPE {r['MdAPE']:.2f}% [{r['MdAPE_lo']:.2f}; {r['MdAPE_hi']:.2f}] | MdPE {r['MdPE']:+.2f}% | PPE10 {r['PPE10']:.1f}% [{r['PPE10_lo']:.1f}; {r['PPE10_hi']:.1f}] | "
        f"PPE20 {r['PPE20']:.1f}% | MAE {r['MAE']:.2f}, MdAE {r['MdAE']:.2f} tr/m² | R² {r['R2']:.4f} [{r['R2_lo']:.4f}; {r['R2_hi']:.4f}] | RMSE log {r['RMSE_log']:.4f}")
for a_, b_ in [("c3", "c1"), ("c4", "c3")]:
    d = BS[a_] - BS[b_]
    noi(f"  {a_} − {b_} (mô tả): ΔR² {rows[a_]['R2'] - rows[b_]['R2']:+.4f} [{np.percentile(d, 2.5):+.4f}; {np.percentile(d, 97.5):+.4f}]")
for t in sorted(set(S.tinh.values[te])):
    m = S.tinh.values[te] == t
    if m.sum() < 30:
        noi(f"  {t}: n {int(m.sum())} (< 30, chỉ báo n)"); continue
    p = P["c3"][m]; yy = yk[m]; a = np.abs(np.exp(p - yy) - 1)
    noi(f"  {t} (c3): n {int(m.sum()):,} | MdAPE {np.median(a) * 100:.2f}% | PPE10 {(a < .1).mean() * 100:.1f}% | R² {1 - ((yy - p) ** 2).sum() / ((yy - yy.mean()) ** 2).sum():.4f}")
pd.DataFrame(list(rows.values())).to_csv("results/vin/vin_tap_khoa.csv", index=False, encoding="utf-8-sig")

# G* (đơn vị = phân khu) của c3 trên tập khóa
bk = pd.DataFrame({"unit_cv": S.phan_khu.values[te], "nhom_don_vi": S.nhom_pk.values[te]})
Mg, _ = phan_ra(bk, yk, {"c3": P["c3"]}); r = Mg.iloc[0]
noi(f"  G* c3 (tập khóa): giữa {r.giua:.4f} [{r.giua_lo:.4f}; {r.giua_hi:.4f}] + trong {r.trong:.4f}; phần giữa / tổng bình phương sai số {r.phan_giua_pct:.1f}%")

# khoảng dự đoán của c3 (phần dư ngoài fold kịch bản chính)
o = pd.read_parquet("results/vin/oof/c3__chinh.parquet"); rr = o.y.values - o.pred.values
Si = S.set_index("id"); fo = Si.fold_pk_s42.reindex(o.id).values
gcv, Wcv = G.ma_tran_bs(Si.nhom_pk.reindex(o.id).values)
krow = []
for muc in (90, 80):
    al = 1 - muc / 100; qd, qt = G.phan_vi(rr, al)
    Lb, Ub = np.empty(len(rr)), np.empty(len(rr))
    for f in np.unique(fo):
        mm = fo == f; a1, b1 = G.phan_vi(rr[~mm], al); Lb[mm] = o.pred.values[mm] + a1; Ub[mm] = o.pred.values[mm] + b1
    for cach, yy, L, U, gg, WW in [("CV cùng mẫu", o.y.values, o.pred.values + qd, o.pred.values + qt, gcv, Wcv),
                                   ("CV chéo fold", o.y.values, Lb, Ub, gcv, Wcv), ("tập khóa", yk, P["c3"] + qd, P["c3"] + qt, gk, W)]:
        c = G.chi_so(yy, L, U, al); phu = G.bs_tb(((L <= yy) & (yy <= U)).astype(float), gg, WW)
        # độ rộng = (e^{q_trên} − e^{q_dưới}) × 100, % giá đoán (g2_b1_lib.do_rong_pct); chéo fold: trung vị theo hằng số từng fold
        k_ = dict(muc=muc, cach=cach, n=len(yy), phu=c["phu"], phu_lo=np.percentile(phu, 2.5), phu_hi=np.percentile(phu, 97.5), hut_duoi=c["hut_duoi"],
                  hut_tren=c["hut_tren"], do_rong_tv_pct=float(np.median(G.do_rong_pct(qd, qt, 1.0))) if cach != "CV chéo fold" else float(np.median(np.exp(Ub - o.pred.values) * 100 - np.exp(Lb - o.pred.values) * 100)),
                  winkler=c["winkler"], q=f"{qd:+.4f}/{qt:+.4f}")
        krow.append(k_)
        noi(f"  Khoảng {muc}% {cach:13s}: n {len(yy):,} | độ phủ {100 * k_['phu']:.1f}% [{100 * k_['phu_lo']:.1f}; {100 * k_['phu_hi']:.1f}] | hụt dưới {100 * k_['hut_duoi']:.1f}%, "
            f"hụt trên {100 * k_['hut_tren']:.1f}% | độ rộng {k_['do_rong_tv_pct']:.1f}% giá đoán | Winkler {k_['winkler']:.4f} | q {k_['q']}")
pd.DataFrame(krow).to_csv("results/vin/vin_tap_khoa_khoang.csv", index=False, encoding="utf-8-sig")
del P
LG.close()

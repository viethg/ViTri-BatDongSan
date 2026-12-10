# 7e (docs/w4/SPEC_7E.md bản 2; decision_log điểm 346): 1 QĐ (7e − v7) + 2 PT (7e-txt − v7, 7e-dc − v7). Phần CV nhà đất, fold_don_vi_s42.
# 7e = v7 (V6 + mức giá khu vực + 32 PCA văn bản) + điểm Ridge trên TF-IDF văn bản đã che (lồng nhau theo nhóm đơn vị) + 15 cột điều chế; V6_PARAMS.
# Chạy: python src/w4/w6_7e_phep_thu.py → results/w4/7e.csv, 7e_phan_ra.csv, 7e_cum_tu.csv, 7e_alpha.csv, log_7e.txt; OOF results/w2/oof_p1/w6_7e*.
import sys, time, re, unicodedata, collections, datetime
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from eval_lib import iter_folds_p1, bootstrap_p1, metrics, SEED, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L
import w6_7e_lib as E

# Hạn giờ (tùy chọn, điểm 352): python src/w4/w6_7e_phep_thu.py --han HH:MM. Không truyền thì không có hạn. Lần chạy 25/11 dùng hạn 21:00.
HAN = None
if "--han" in sys.argv:
    hh, mm = map(int, sys.argv[sys.argv.index("--han") + 1].split(":"))
    HAN = datetime.datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0).timestamp()
LOG = open(ROOT / "results/w4/log_7e.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
t_all = time.time()
COL = L.COL
say(f"===== {time.strftime('%Y-%m-%d %H:%M')} | 7e (điểm 346) =====")

D, V = L.nap(); b = D.b; cv = D.cv; y = D.y
vb = pd.read_parquet(ROOT / "cache/w4/2b_van_ban_che.parquet").set_index("scope_row").loc[b.scope_row.values[cv]]
assert (vb.id.values == b.id.values[cv]).all()
txt = np.array([None] * len(b), dtype=object)
txt[cv] = [unicodedata.normalize("NFC", t).lower() for t in vb.van_ban.values]
the = collections.Counter(t for s in txt[cv] for t in re.findall(r"<[^<>\s]{1,30}>", s))
say(f"Thẻ dạng <...> trong văn bản đã che: {dict(the)}")
assert set(the) == {"<số>", "<đv>"}, "có thẻ ngoài <số>, <đv> — dừng (sửa 2)"
TOK = r"(?u)<số>|<đv>|\b\w+\b"

E.kiem_trung()
DC = E.dieu_che(b[cv], txt[cv])
for c in E.DC_COLS:
    b[c] = np.nan; b.loc[b.index[cv], c] = DC[c].values
say(f"15 cột điều chế (regex trùng phép đo phần dư); tỉ lệ có giá trị: " + ", ".join(f"{c[3:]} {DC[c].notna().mean():.0%}" for c in E.DC_COLS[:2]))

ALPHAS = [1.0, 3.0, 10.0]; A = 3.0
def tfidf():
    return TfidfVectorizer(lowercase=True, token_pattern=TOK, ngram_range=(1, 3), min_df=20, max_df=0.5, max_features=50000,
                           sublinear_tf=True, norm="l2", dtype=np.float32)
def khop_cham(a_idx, c_idx):
    vec = tfidf(); Xa = vec.fit_transform(txt[a_idx]); Xc = vec.transform(txt[c_idx])
    return {al: Ridge(alpha=al).fit(Xa, y[a_idx]).predict(Xc) for al in ALPHAS}

# ---------- điểm Ridge: tin học từ fold trong lồng nhau; tin kiểm tra từ toàn bộ tin học ----------
folds = list(iter_folds_p1(b, COL)); S_TR, S_TE = {}, {}
oof_ridge = {al: np.full(len(b), np.nan) for al in ALPHAS}
for i, (f, tr, te) in enumerate(folds):
    t0 = time.time()
    s_tr = {al: np.full(len(tr), np.nan) for al in ALPHAS}
    for a_i, c_i in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=b.nhom_don_vi.values[tr]):
        r = khop_cham(tr[a_i], tr[c_i])
        for al in ALPHAS: s_tr[al][c_i] = r[al]
    s_te = khop_cham(tr, te)
    assert all(np.isfinite(s_tr[al]).all() for al in ALPHAS)
    S_TR[f], S_TE[f] = s_tr, s_te
    for al in ALPHAS: oof_ridge[al][te] = s_te[al]
    dt = time.time() - t0
    say(f"fold {f}: điểm Ridge xong ({dt:.0f} giây)")
    if i == 0:
        du = time.time() + dt * 4 + 4 * 200 + dt / 5 + 120     # 4 fold còn lại + 4 lượt LightGBM (~200 giây) + cụm từ + bootstrap
        say(f"Ước xong lúc {datetime.datetime.fromtimestamp(du):%H:%M}")
        if HAN is not None and du > HAN:
            say("DỪNG: ước vượt 21:00 (hạn của người dùng). Chưa chạy LightGBM."); LOG.close(); sys.exit(4)
for al in ALPHAS:
    say(f"R² ngoài fold của riêng điểm Ridge, alpha {al:g}: {metrics(y[cv], oof_ridge[al][cv])['R2']:.4f}")
pd.DataFrame([dict(alpha=al, R2_diem_ridge=metrics(y[cv], oof_ridge[al][cv])["R2"]) for al in ALPHAS]).to_csv(
    ROOT / "results/w4/7e_alpha.csv", index=False, encoding="utf-8-sig")

# ---------- LightGBM ----------
def chay(txt_on, dc_on):
    p = np.full(len(b), np.nan)
    for f, tr, te in folds:
        Ltr, Lte = D.loc_feats(COL, f, tr, te)
        Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
        if txt_on:
            Xtr = Xtr.assign(txt_ridge=S_TR[f][A]); Xte = Xte.assign(txt_ridge=S_TE[f][A])
        if dc_on:
            Xtr = Xtr.join(b.iloc[tr][E.DC_COLS]); Xte = Xte.join(b.iloc[te][E.DC_COLS])
        p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, y[tr]).predict(Xte)
    return p

yc = y[cv]; bcv = b[cv].reset_index(drop=True)
t0 = time.time(); p7 = chay(False, False)
luu = L.oof_luu(D, "w4_2b_D_txt"); lech = np.abs(p7[cv] - luu).max()
say(f"Kiểm mốc v7: lệch lớn nhất so với OOF đã lưu {lech:.2e} ({time.time() - t0:.0f} giây)")
assert lech <= 1e-9, "v7 không khớp — dừng (sửa 1)"
P = {"v7": luu}
for ten, (tx, dc) in {"7e": (True, True), "7e-txt": (True, False), "7e-dc": (False, True)}.items():
    t0 = time.time(); p = chay(tx, dc)
    D.save_run("w6_" + ten.replace("-", "_"), COL, p, f"W6 7e (điểm 346): {ten}, V6_PARAMS, alpha {A:g}")
    P[ten] = p[cv]; say(f"{ten}: R² {metrics(yc, P[ten])['R2']:.4f} ({time.time() - t0:.0f} giây)")

# ---------- phép so: bootstrap theo cặp, cùng bộ trọng số với bootstrap_p1 ----------
bs = bootstrap_p1(yc, P, bcv, "don_vi", base="v7").set_index("mô_hình")
cl = pd.factorize(bcv.nhom_don_vi.values)[0]; KC = cl.max() + 1
W = np.random.default_rng(SEED).multinomial(KC, np.ones(KC) / KC, size=1000).astype(float)
def cs(p, w):
    ape = np.abs(np.exp(p - yc) - 1) * 100; o = np.argsort(ape); cw = np.cumsum(w[o])
    return dict(MdAPE=ape[o][np.searchsorted(cw, cw[-1] / 2)], MAE=np.average(np.abs(np.exp(p) - np.exp(yc)), weights=w),
                PPE10=np.average(ape < 10, weights=w) * 100, PPE20=np.average(ape < 20, weights=w) * 100)
one = np.ones(len(yc)); diem = {k: cs(v, one) for k, v in P.items()}
BS = {k: [] for k in P}
for wk in W:
    w = wk[cl]
    for k, v in P.items(): BS[k].append(cs(v, w))
BS = {k: pd.DataFrame(v) for k, v in BS.items()}
rows = []
for ten in ["7e", "7e-txt", "7e-dc"]:
    d = metrics(yc, P[ten])["R2"] - metrics(yc, P["v7"])["R2"]
    r = dict(mo_hinh=ten, loai="QĐ" if ten == "7e" else "PT", R2_v7=metrics(yc, P["v7"])["R2"], R2=metrics(yc, P[ten])["R2"],
             dR2=d, dR2_lo=bs.loc[ten, "dR2_lo"], dR2_hi=bs.loc[ten, "dR2_hi"])
    for m in ["MdAPE", "MAE", "PPE10", "PPE20"]:
        dd = BS[ten][m] - BS["v7"][m]
        r |= {f"{m}_v7": diem["v7"][m], m: diem[ten][m], f"d{m}": diem[ten][m] - diem["v7"][m],
              f"d{m}_lo": np.percentile(dd, 2.5), f"d{m}_hi": np.percentile(dd, 97.5)}
    if ten == "7e":
        if d > 0.02: kl = "DỪNG: ΔR² > 0,02, kiểm rò rỉ trước khi áp quy tắc"
        else: kl = "GIỮ → v8 (ỨNG VIÊN)" if (r["dR2_lo"] > 0 and d >= 0.005) else "KHÔNG GIỮ"
        r["vuot_0_01"] = d > 0.01
    else:
        kl = "có đóng góp" if r["dR2_lo"] > 0 else ("làm kém" if r["dR2_hi"] < 0 else "không phân biệt được với 0")
    r["ket_luan"] = kl; rows.append(r)
T = pd.DataFrame(rows); T.to_csv(ROOT / "results/w4/7e.csv", index=False, encoding="utf-8-sig")
say("\n=== Phép so với v7 (KTC 95%, bootstrap theo cặp 1.000 lần theo nhóm đơn vị) ===")
for r in rows:
    say(f"{r['mo_hinh']:7s} ({r['loai']}) R² {r['R2_v7']:.4f} → {r['R2']:.4f} | ΔR² {r['dR2']:+.4f} [{r['dR2_lo']:+.4f}; {r['dR2_hi']:+.4f}] | "
        f"ΔMdAPE {r['dMdAPE']:+.2f} [{r['dMdAPE_lo']:+.2f}; {r['dMdAPE_hi']:+.2f}] | ΔMAE {r['dMAE']:+.2f} [{r['dMAE_lo']:+.2f}; {r['dMAE_hi']:+.2f}] | "
        f"ΔPPE10 {r['dPPE10']:+.2f} [{r['dPPE10_lo']:+.2f}; {r['dPPE10_hi']:+.2f}] | ΔPPE20 {r['dPPE20']:+.2f} [{r['dPPE20_lo']:+.2f}; {r['dPPE20_hi']:+.2f}] → {r['ket_luan']}")
d7, dt_, dd_ = (T.set_index("mo_hinh").dR2[k] for k in ["7e", "7e-txt", "7e-dc"])
say(f"Phần trùng (mô tả): (7e-txt + 7e-dc) − 7e = {dt_ + dd_ - d7:+.4f}; 7e vượt 0,01: {'có' if d7 > 0.01 else 'không'}")

# ---------- phân rã G* (như w4_2b_phep_thu.py) ----------
g_code, g_uni = pd.factorize(bcv.nhom_don_vi); NG = len(g_uni)
rng = np.random.default_rng(SEED)
Wg = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(1000)]).astype(float)
Vy = yc.var(); pr = []
for ten in ["v7", "7e"]:
    r = yc - P[ten]
    dd = pd.DataFrame({"u": bcv.unit_cv.values, "g": g_code, "r": r})
    s = dd.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), q=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.q.values, s.g.values
    def tinh(c):
        N, J = (c * n_j).sum(), c.sum()
        G = (c * t_j ** 2 / n_j).sum(); Tt = (c * (q_j - t_j ** 2 / n_j)).sum(); S = (c * q_j).sum()
        s2 = Tt / (N - J); Gs = G - J * s2
        return dict(Gs_NV=Gs / (N * Vy), trong_NV=(Tt + J * s2) / (N * Vy), Gs_S=Gs / S, S_NV=S / (N * Vy))
    o = tinh(np.ones(len(s)))
    assert np.isclose(o["Gs_NV"] + o["trong_NV"], ((r ** 2).sum()) / ((yc - yc.mean()) ** 2).sum(), rtol=1e-10)
    q = pd.DataFrame([tinh(w[g_j]) for w in Wg])
    pr.append(dict(mo_hinh=ten, mot_tru_R2=o["S_NV"], Gs_NV=o["Gs_NV"], Gs_NV_lo=np.percentile(q.Gs_NV, 2.5), Gs_NV_hi=np.percentile(q.Gs_NV, 97.5),
                   trong_NV=o["trong_NV"], Gs_S_pct=o["Gs_S"] * 100, Gs_S_lo=np.percentile(q.Gs_S, 2.5) * 100, Gs_S_hi=np.percentile(q.Gs_S, 97.5) * 100))
PR = pd.DataFrame(pr); PR.to_csv(ROOT / "results/w4/7e_phan_ra.csv", index=False, encoding="utf-8-sig")
# điểm 352: KTC cho hiệu phần giữa / phần trong (7e − v7), cùng bộ rút mẫu T11b; assert G + T = Σr², mỗi unit_cv một nhóm
from w6_phan_ra import phan_ra
_, HPR = phan_ra(bcv, yc, {"v7": P["v7"], "7e": P["7e"]}, base="v7")
HPR.to_csv(ROOT / "results/w4/7e_phan_ra_hieu.csv", index=False, encoding="utf-8-sig")
for x in HPR.itertuples():
    say(f"  {x.so_sanh}: Δgiữa {x.d_giua:+.4f} [{x.d_giua_lo:+.4f}; {x.d_giua_hi:+.4f}] | Δtrong {x.d_trong:+.4f} [{x.d_trong_lo:+.4f}; {x.d_trong_hi:+.4f}]")
say("\n=== Phân rã sai số giữa/trong đơn vị (G*) ===")
for x in PR.itertuples():
    say(f"  {x.mo_hinh}: 1 − R² {x.mot_tru_R2:.4f} = giữa {x.Gs_NV:.4f} [{x.Gs_NV_lo:.4f}; {x.Gs_NV_hi:.4f}] + trong {x.trong_NV:.4f}; phần giữa {x.Gs_S_pct:.1f}% [{x.Gs_S_lo:.1f}; {x.Gs_S_hi:.1f}]")

# ---------- sản phẩm phụ: 30 cụm từ dương/âm lớn nhất, khớp trên toàn phần CV ----------
vec = tfidf(); X = vec.fit_transform(txt[cv]); rd = Ridge(alpha=A).fit(X, yc)
ten_ct = vec.get_feature_names_out(); so_tin = np.asarray((X > 0).sum(0)).ravel(); o = np.argsort(rd.coef_)
CT = pd.concat([pd.DataFrame({"chieu": "dương", "cum_tu": ten_ct[o[::-1][:30]], "he_so": rd.coef_[o[::-1][:30]], "so_tin": so_tin[o[::-1][:30]]}),
                pd.DataFrame({"chieu": "âm", "cum_tu": ten_ct[o[:30]], "he_so": rd.coef_[o[:30]], "so_tin": so_tin[o[:30]]})])
CT.to_csv(ROOT / "results/w4/7e_cum_tu.csv", index=False, encoding="utf-8-sig")
say(f"\nTừ vựng toàn phần CV: {len(ten_ct):,} cụm. 30 cụm dương / 30 âm: results/w4/7e_cum_tu.csv")
say(f"Cụm từ có chữ số (phải là 0): {sum(bool(re.search(r'[0-9]', c)) for c in CT.cum_tu)}")
say(f"\nXong ({(time.time() - t_all) / 60:.1f} phút).")
LOG.close()

# 7d, phép quyết định (decision_log điểm 328; docs/w4/SPEC_7D_VI_TRI.md mục 1): v7 + giá láng giềng theo khoảng cách. Quy tắc (a).
# Trong từng fold ngoài, chỉ từ tin học: bảng đơn vị (unit_cv, tin xy_muc_phuong == 0); với mỗi tin: k = 10 đơn vị gần nhất (UTM, đường thẳng),
# loại mọi đơn vị cùng nhom_don_vi với tin. Cột: gia_lang_gieng_k10 (tổng ln giá / tổng số tin của 10 đơn vị), kc_lang_gieng_k10_m (khoảng cách trung bình).
# Báo kèm (mô tả): phân rã G* và hiệu 7d − v7 có KTC theo cặp (như w4_2b_phan_ra_hieu.py); chỉ số AC13 kèm hiệu theo cặp (như do_sai_so_thang_goc.py).
# Chạy: python src/w4/w4_7d_lang_gieng.py → results/w4/w4_7d.csv, w4_7d_phan_ra.csv, w4_7d_sai_so.csv, log_w4_7d.txt; OOF + registry.
import sys, time
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb
from scipy.spatial import cKDTree
from eval_lib import bootstrap_p1, metrics, iter_folds_p1, cluster_p1, SEED, ROOT
from features import V6, V6_PARAMS
import w4_7_lib as L

K_LG = 10
LG = ["gia_lang_gieng_k10", "kc_lang_gieng_k10_m"]
LOG = open(ROOT / "results/w4/log_w4_7d.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

D, V = L.nap(); b = D.b; cv = D.cv; yall = D.y; y = yall[cv]; bcv = b[cv].reset_index(drop=True)
luu = L.oof_luu(D, "w4_2b_D_txt")
XY = b[["x", "y_utm"]].values.astype(float); NHOM = b.nhom_don_vi.values
assert np.isfinite(XY[cv]).all()

def lang_gieng(tr, dich, in_vd=False):
    """Đặc trưng cho các tin `dich`, từ tin học `tr`."""
    t = b.iloc[tr]; t = t[t.xy_muc_phuong.values == 0]
    U = pd.DataFrame({"u": t.unit_cv.values, "x": t.x.values, "yy": t.y_utm.values, "s": yall[tr][b.xy_muc_phuong.values[tr] == 0], "g": t.nhom_don_vi.values}) \
          .groupby("u").agg(x=("x", "mean"), yy=("yy", "mean"), s=("s", "sum"), n=("s", "size"), g=("g", "first"), g_so=("g", "nunique"))
    assert (U.g_so == 1).all(), "một đơn vị thuộc nhiều nhóm đơn vị"
    ux, us, un, ug = U[["x", "yy"]].values, U.s.values, U.n.values.astype(float), U.g.values
    tree = cKDTree(ux); out = np.full((len(dich), 2), np.nan)
    kq = min(len(U), 120)
    d_, j_ = tree.query(XY[dich], kq)
    for r, i in enumerate(dich):
        ok = ug[j_[r]] != NHOM[i]; jj, dd = j_[r][ok][:K_LG], d_[r][ok][:K_LG]
        if len(jj) < K_LG:                                                   # nhóm quá lớn quanh tin: hỏi toàn bảng
            d2, j2 = tree.query(XY[i], len(U)); ok = ug[j2] != NHOM[i]; jj, dd = j2[ok][:K_LG], d2[ok][:K_LG]
        out[r] = [us[jj].sum() / un[jj].sum(), dd.mean()]
        if in_vd is not False and r in in_vd:
            say(f"  ví dụ {b.id.values[i]} (nhóm {NHOM[i]}, mức phường {b.xy_muc_phuong.values[i]}): 10 đơn vị láng giềng " +
                ", ".join(f"{U.index[j]} ({d:.0f} m, {int(un[j])} tin)" for j, d in zip(jj, dd)) + f" → giá láng giềng {np.exp(out[r, 0]):.1f} triệu/m²")
    return out

p = np.full(len(b), np.nan); t0 = time.time(); vd_ok = False
for f, tr, te in iter_folds_p1(b, L.COL):
    Ltr, Lte = D.loc_feats(L.COL, f, tr, te)
    Xtr, Xte = L.khung(D, V, b, V6, tr, te, Ltr, Lte)
    Ftr = lang_gieng(tr, tr); Fte = lang_gieng(tr, te, in_vd=({0, 1, 2} if f == 0 else False))
    assert np.isfinite(Ftr).all() and np.isfinite(Fte).all()
    for k, c in enumerate(LG):
        Xtr[c] = Ftr[:, k]; Xte[c] = Fte[:, k]
    p[te] = lgb.LGBMRegressor(**V6_PARAMS).fit(Xtr, yall[tr]).predict(Xte)
    say(f"fold {f}: {len(tr):,} tin học; đặc trưng tin kiểm tra: giá láng giềng trung vị {np.exp(np.median(Fte[:, 0])):.1f} triệu/m², "
        f"khoảng cách trung vị {np.median(Fte[:, 1]):.0f} m ({time.time() - t0:.0f} giây)")
D.save_run("w4_7d_lang_gieng", L.COL, p, "7d (điểm 328): v7 + giá láng giềng k = 10 đơn vị gần nhất (loại cùng nhóm đơn vị), tính trong fold học")
p7d = p[cv]
bs = bootstrap_p1(y, {"v7": luu, "7d": p7d}, bcv, "don_vi", base="v7").set_index("mô_hình").loc["7d"]
m7, md = metrics(y, luu), metrics(y, p7d); dr = md["R2"] - m7["R2"]
kl = "GIỮ → v8" if bs.dR2_lo > 0 else ("làm kém → không giữ" if bs.dR2_hi < 0 else "không phân biệt được với 0 → không giữ")
pd.DataFrame([dict(phep="7d: v7 + giá láng giềng − v7", loai="QĐ", R2_nen=m7["R2"], R2=md["R2"], dR2=dr, lo=bs.dR2_lo, hi=bs.dR2_hi,
                   MdAPE_nen=m7["MdAPE_pct"], MdAPE=md["MdAPE_pct"], ket_luan=kl)]).to_csv(ROOT / "results/w4/w4_7d.csv", index=False, encoding="utf-8-sig")
say(f"\n7d: R² {m7['R2']:.4f} → {md['R2']:.4f}; ΔR² {dr:+.4f} [{bs.dR2_lo:+.4f}; {bs.dR2_hi:+.4f}]; MdAPE {m7['MdAPE_pct']:.2f}% → {md['MdAPE_pct']:.2f}% → {kl}")

# ---------- phân rã G* (như w4_2b_phan_ra_hieu.py) ----------
g_code, g_uni = pd.factorize(bcv.nhom_don_vi); NG = len(g_uni); Vy = y.var()
rng = np.random.default_rng(SEED); W = np.stack([np.bincount(rng.integers(0, NG, NG), minlength=NG) for _ in range(1000)]).astype(float)
def phan_ra(pred):
    r = y - pred
    s = pd.DataFrame({"u": bcv.unit_cv.values, "g": g_code, "r": r}).groupby("u").agg(n=("r", "size"), t=("r", "sum"), q=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    n, t, q, gj = s.n.values.astype(float), s.t.values, s.q.values, s.g.values
    def tinh(c):
        N, J = (c * n).sum(), c.sum(); G = (c * t ** 2 / n).sum(); T = (c * (q - t ** 2 / n)).sum(); S = (c * q).sum(); s2 = T / (N - J); Gs = G - J * s2
        return np.array([Gs / (N * Vy), (T + J * s2) / (N * Vy), Gs / S, S / (N * Vy)])
    return tinh(np.ones(len(s))), np.array([tinh(w[gj]) for w in W])
TEN = ["giữa đơn vị G*/(NV)", "trong đơn vị (T + J s²)/(NV)", "tỉ lệ phần giữa G*/Σr²", "1 − R²"]
o7, b7 = phan_ra(luu); od, bd = phan_ra(p7d); q_ = lambda a: np.percentile(a, [2.5, 97.5])
PR = pd.DataFrame([dict(chi_so=t, v7=o7[i], v7_lo=q_(b7[:, i])[0], v7_hi=q_(b7[:, i])[1], d7=od[i], d7_lo=q_(bd[:, i])[0], d7_hi=q_(bd[:, i])[1],
                        hieu=od[i] - o7[i], hieu_lo=q_(bd[:, i] - b7[:, i])[0], hieu_hi=q_(bd[:, i] - b7[:, i])[1]) for i, t in enumerate(TEN)])
PR.to_csv(ROOT / "results/w4/w4_7d_phan_ra.csv", index=False, encoding="utf-8-sig")
say("\n=== Phân rã giữa/trong đơn vị (G*, như T11b) ===")
for r in PR.itertuples():
    say(f"  {r.chi_so:30s} v7 {r.v7:.4f} | 7d {r.d7:.4f} [{r.d7_lo:.4f}; {r.d7_hi:.4f}] | 7d − v7 {r.hieu:+.4f} [{r.hieu_lo:+.4f}; {r.hieu_hi:+.4f}]")

# ---------- chỉ số AC13 (như do_sai_so_thang_goc.py) ----------
def wmedian(v, w):
    o = np.argsort(v); v = v[o]; w = w[:, o]; c = np.cumsum(w, axis=1); half = c[:, -1:] / 2
    return v[np.argmax(c >= half, axis=1)]
def chi_so(P, Ph):
    e = Ph - P; r = Ph / P - 1
    return dict(MAE=np.abs(e).mean(), MdAE=np.median(np.abs(e)), RMSE=np.sqrt((e ** 2).mean()), MdAPE=100 * np.median(np.abs(r)), MdPE=100 * np.median(r),
                duoi10=100 * (np.abs(r) < 0.10).mean(), duoi20=100 * (np.abs(r) < 0.20).mean())
def chi_so_bs(P, Ph, Wt, cl):
    e = Ph - P; r = Ph / P - 1; ae, ar = np.abs(e), np.abs(r); out = {k: [] for k in ["MAE", "MdAE", "RMSE", "MdAPE", "MdPE", "duoi10", "duoi20"]}
    for s in range(0, 1000, 100):
        w = Wt[s:s + 100][:, cl]; sw = w.sum(1)
        out["MAE"].append(w @ ae / sw); out["RMSE"].append(np.sqrt(w @ e ** 2 / sw))
        out["duoi10"].append(100 * (w @ (ar < 0.10)) / sw); out["duoi20"].append(100 * (w @ (ar < 0.20)) / sw)
        out["MdAE"].append(wmedian(ae, w)); out["MdAPE"].append(100 * wmedian(ar, w)); out["MdPE"].append(100 * wmedian(r, w))
    return {k: np.concatenate(v) for k, v in out.items()}
cl = pd.factorize(cluster_p1(bcv, "don_vi"))[0]; Kc = cl.max() + 1
Wm = np.random.default_rng(SEED).multinomial(Kc, np.ones(Kc) / Kc, size=1000).astype(float)
P = np.exp(y); c7, cd = chi_so(P, np.exp(luu)), chi_so(P, np.exp(p7d)); b7_, bd_ = chi_so_bs(P, np.exp(luu), Wm, cl), chi_so_bs(P, np.exp(p7d), Wm, cl)
SS = pd.DataFrame([dict(chi_so=m, v7=c7[m], d7=cd[m], hieu=cd[m] - c7[m], lo=np.percentile(bd_[m] - b7_[m], 2.5), hi=np.percentile(bd_[m] - b7_[m], 97.5)) for m in c7])
SS.to_csv(ROOT / "results/w4/w4_7d_sai_so.csv", index=False, encoding="utf-8-sig")
say("\n=== Chỉ số sai số (thang gốc, triệu/m²; phần trăm) ===")
for r in SS.itertuples(): say(f"  {r.chi_so:7s} v7 {r.v7:8.3f} | 7d {r.d7:8.3f} | 7d − v7 {r.hieu:+.3f} [{r.lo:+.3f}; {r.hi:+.3f}]")
LOG.close()

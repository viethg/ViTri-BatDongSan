# TP. HCM nhà đất: thang h0 → h2p (docs/w4/SPEC_HCM.md bản 2 mục 5; khai báo trong decision_log trước khi chạy). Chỉ PHẦN CV.
# Chạy: python src/w4/hcm_mo_hinh.py [cờ bỏ, cách nhau dấu phẩy] → results/w4/hcm_thang.csv, hcm_phan_ra.csv, log_hcm_mo_hinh.txt; OOF ở results/w4/oof_hcm/
import sys, unicodedata
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold
from p1_model_lib import PARAMS_V4
from features import V1, V2, V6_PARAMS, CAT_P1
from eval_lib import LocationEncoder, bootstrap_r2, metrics, SEED, ROOT

BO = [c for c in (sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else [])]
OOF = ROOT / "results/w4/oof_hcm"; OOF.mkdir(parents=True, exist_ok=True)
LOG = open(ROOT / "results/w4/log_hcm_mo_hinh.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
NFC = lambda s: unicodedata.normalize("NFC", str(s)).strip()

d = pd.read_parquet(ROOT / "data/processed/df_scope_hcm.parquet")
F = pd.read_parquet(ROOT / "results/w4/hcm_folds.parquet"); G = pd.read_parquet(ROOT / "results/w4/hcm_groups.parquet")
T = pd.read_parquet(ROOT / "data/interim/hcm_tab_features.parquet")
assert (F.id.values == d.id.values).all() and (G.id.values == d.id.values).all() and (T.id.values == d.id.values).all()
cv = (F.tap == "cv").values
d, F, G, T = (x[cv].reset_index(drop=True) for x in (d, F, G, T))
b = pd.DataFrame({"id": d.id, "y": d.y, "ln_area": np.log(d.area), "loai": d.property_type_name, "la_dat": (d.property_type_name == "Đất").astype(int),
                  "quan": d.quan, "phuong": d.phuong, "unit_cv": d.don_vi, "nhom_don_vi": G.nhom_don_vi,
                  "thang_idx": (d.published_at.dt.year - 2025) * 12 + d.published_at.dt.month - 6,
                  "huong": d.house_direction.astype(object).where(d.house_direction.notna(), "thieu").map(NFC)})
for c in T.columns:
    if c != "id": b[c] = T[c].values
fg = b.frontage_width_goc.where(b.mat_tien_goc_sau_lt3 == 0)
for suf, f, r in [("", b.frontage_width, b.road_width), ("_g", fg, b.road_width_goc)]:
    b["mt_tren_can_dt" + suf] = f / np.exp(b.ln_area / 2); b["ln_road" + suf] = np.log(r)
for c in CAT_P1: b[c] = b[c].astype("category")
y = b.y.values
H1 = list(V1); H2 = [c for c in V2 if c not in BO]
say(f"Phần CV TP. HCM: {len(b):,} tin; {b.nhom_don_vi.nunique():,} nhóm đơn vị; {b.phuong.nunique()} phường; phương sai y {y.var():.4f}")
say(f"h1: {len(H1)} cột + mức giá khu vực; h2: {len(H2)} cột + mức giá khu vực (bỏ: {BO or 'không'})")

def loc(tr, te, nhom):
    sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(tr)), groups=b[nhom].values[tr])
    parts = [LocationEncoder().fit(b.iloc[tr[a]], y[tr[a]]).transform(b.iloc[tr[c]]) for a, c in sp]
    return pd.concat(parts).loc[b.index[tr]], LocationEncoder().fit(b.iloc[tr], y[tr]).transform(b.iloc[te])
LC = {}
def chay(cols, col, params, nhom):
    p = np.full(len(b), np.nan); fold = F[col].values
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        if (col, f) not in LC: LC[(col, f)] = loc(tr, te, nhom)
        Ltr, Lte = LC[(col, f)]
        p[te] = lgb.LGBMRegressor(**params).fit(b.iloc[tr][cols].join(Ltr), y[tr]).predict(b.iloc[te][cols].join(Lte))
    assert np.isfinite(p).all(); return p
def chay_tt(col):
    p = np.full(len(b), np.nan); fold = F[col].values
    dm = pd.get_dummies(b.loai.astype(str), drop_first=True).astype(float)
    X = pd.concat([b[["ln_area"]], dm, dm.mul(b.ln_area, axis=0).add_suffix("_x_dt")], axis=1).values
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f); p[te] = LinearRegression().fit(X[tr], y[tr]).predict(X[te])
    return p

P = {}
for col, nhom, bac in [("fold_don_vi_s42", "nhom_don_vi", ["h0", "h1", "h2", "h2p"]), ("fold_phuong", "phuong", ["h1", "h2"])]:
    for k in bac:
        p = chay_tt(col) if k == "h0" else chay(H1 if k == "h1" else H2, col, V6_PARAMS if k == "h2p" else PARAMS_V4, nhom)
        P[(k, col)] = p
        pd.DataFrame({"id": b.id, "y": y, "pred": p}).to_parquet(OOF / f"{k}__{col}.parquet")
        say(f"  {k} {col}: R² {metrics(y, p)['R2']:.4f}")

rows = []
for col, cl, ss in [("fold_don_vi_s42", b.nhom_don_vi.values, [("h1", "h0", "mô tả"), ("h2", "h1", "QĐ"), ("h2p", "h2", "QĐ")]),
                    ("fold_phuong", b.phuong.values, [("h2", "h1", "PT")])]:
    ks = sorted({k for k, c in P if c == col}, key=lambda s: ["h0", "h1", "h2", "h2p"].index(s))
    for k in ks:
        m = metrics(y, P[(k, col)]); bs = bootstrap_r2(y, {k: P[(k, col)]}, cl).iloc[0]
        rows.append(dict(kich_ban=col, bac=k, R2=m["R2"], R2_lo=bs.R2_lo, R2_hi=bs.R2_hi, MdAPE_pct=m["MdAPE_pct"], RMSE_log=np.sqrt(((y - P[(k, col)]) ** 2).mean())))
    for a, c, loai in ss:
        bs = bootstrap_r2(y, {a: P[(a, col)], c: P[(c, col)]}, cl, base=c).set_index("mô_hình").loc[a]
        dr = metrics(y, P[(a, col)])["R2"] - metrics(y, P[(c, col)])["R2"]
        kl = "" if loai == "mô tả" else ("GIỮ" if bs.dR2_lo > 0 else ("làm kém" if bs.dR2_hi < 0 else "không phân biệt được với 0 → không giữ"))
        if loai == "PT" and kl: kl = kl.replace("GIỮ", "có đóng góp").replace(" → không giữ", "")
        for r in rows:
            if r["kich_ban"] == col and r["bac"] == a: r.update(so_voi=c, loai=loai, dR2=dr, dR2_lo=bs.dR2_lo, dR2_hi=bs.dR2_hi, ket_luan=kl)
R = pd.DataFrame(rows); R.to_csv(ROOT / "results/w4/hcm_thang.csv", index=False, encoding="utf-8-sig")
say("\n=== Thang TP. HCM ===")
for r in R.itertuples():
    s = f"  {r.kich_ban} {r.bac}: R² {r.R2:.4f} [{r.R2_lo:.4f}; {r.R2_hi:.4f}] | MdAPE {r.MdAPE_pct:.2f}% | RMSE log {r.RMSE_log:.4f}"
    if isinstance(r.so_voi, str): s += f" | {r.loai}: {r.bac} − {r.so_voi} = {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] {('→ ' + r.ket_luan) if r.ket_luan else ''}"
    say(s)
for k in ["h1", "h2"]:
    a, c = R.set_index(["kich_ban", "bac"]).R2[("fold_don_vi_s42", k)], R.set_index(["kich_ban", "bac"]).R2[("fold_phuong", k)]
    say(f"Mức mất ({k}): R² chính {a:.4f} → phường chưa thấy {c:.4f}, mất {a - c:.4f}")
reg = pd.read_csv(ROOT / "results/w2/registry.csv", encoding="utf-8-sig")
for v in ["v0", "v1", "v2", "v6"]:
    s = " | ".join(f"{lc} {reg[(reg.bac == v) & (reg.lan_chia == lc)].R2.iloc[-1]:.4f}" for lc in ["fold_don_vi_s42", "fold_phuong"])
    say(f"Đà Nẵng {v}: {s}")
kq = {r.bac: r.ket_luan for r in R[R.kich_ban == "fold_don_vi_s42"].itertuples() if isinstance(r.so_voi, str)}
cuoi = "h1"
for a in ["h2", "h2p"]:
    if kq[a] != "GIỮ": break
    cuoi = a
say(f"Bậc cuối TP. HCM theo chuỗi h1 → h2 → h2p: {cuoi}")

# ---------- phân rã G* (T11b) cho h2p (và bậc cuối nếu khác) ----------
V = y.var(); prow = []
g_code = pd.factorize(b.nhom_don_vi)[0]; K = g_code.max() + 1
rng = np.random.default_rng(SEED)
W = np.stack([np.bincount(rng.integers(0, K, K), minlength=K) for _ in range(1000)]).astype(float)   # như t11b_phan_ra.py
for k in sorted({"h2p", cuoi}, key=lambda s: ["h1", "h2", "h2p"].index(s)):
    r = y - P[(k, "fold_don_vi_s42")]
    dd = pd.DataFrame({"u": b.unit_cv.values, "g": g_code, "r": r})
    assert (dd.groupby("u").g.nunique() == 1).all()
    s = dd.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), tong_bp=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.tong_bp.values, s.g.values
    def tinh(c):
        N, J = (c * n_j).sum(), c.sum()
        Gg = (c * t_j ** 2 / n_j).sum(); Tt = (c * (q_j - t_j ** 2 / n_j)).sum(); Sx = (c * q_j).sum()
        s2 = Tt / (N - J); Gs = Gg - J * s2
        return dict(Gs_NV=Gs / (N * V), trong_NV=(Tt + J * s2) / (N * V), Gs_S=Gs / Sx)
    o = tinh(np.ones(len(s))); mot_tru = (r ** 2).sum() / ((y - y.mean()) ** 2).sum()
    assert np.isclose(o["Gs_NV"] + o["trong_NV"], mot_tru, rtol=1e-10)
    bs = pd.DataFrame([tinh(w[g_j]) for w in W])
    lo1, hi1 = np.percentile(bs.Gs_NV, [2.5, 97.5]); lo2, hi2 = np.percentile(bs.Gs_S, [2.5, 97.5])
    prow.append(dict(bac=k, J=len(s), mot_tru_R2=mot_tru, Gs_NV=o["Gs_NV"], Gs_NV_lo=lo1, Gs_NV_hi=hi1, trong_NV=o["trong_NV"],
                     Gs_S_pct=100 * o["Gs_S"], Gs_S_lo=100 * lo2, Gs_S_hi=100 * hi2))
    say(f"Phân rã {k}: {len(s):,} đơn vị; 1 − R² {mot_tru:.4f} = giữa {o['Gs_NV']:.4f} [{lo1:.4f}; {hi1:.4f}] + trong {o['trong_NV']:.4f}; "
        f"phần giữa {100 * o['Gs_S']:.1f}% [{100 * lo2:.1f}; {100 * hi2:.1f}], phần trong {100 - 100 * o['Gs_S']:.1f}%")
pd.DataFrame(prow).to_csv(ROOT / "results/w4/hcm_phan_ra.csv", index=False, encoding="utf-8-sig")
LOG.close()

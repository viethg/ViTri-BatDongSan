# W4 chung cư: thang c3–c6 trên nền c0 và d1–d3 (decision_log điểm 273–280). Chỉ PHẦN CV của df_scope_cc; fold_du_an_s42.
# Đầu vào: data/interim/cc_vi_tri_a.parquet, cc_vi_tri_b.parquet (src/w4/cc_dac_trung_vi_tri.py), cc_lech_vi_tri.parquet.
# Chạy: python src/w4/cc_mo_hinh_vi_tri.py → results/w4/cc_c3_c6.csv, cc_d1_d3.csv, cc_phan_ra.csv, log_cc_c3_d3.txt; dự đoán ngoài fold results/w4/oof_cc/
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
from p1_model_lib import PARAMS_V4
from features import OSM_P1, SAT_P1, V6_PARAMS
from eval_lib import SEED, ROOT

COL = "fold_du_an_s42"
OOF = ROOT / "results/w4/oof_cc"
LOG = open(ROOT / "results/w4/log_cc_c3_d3.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

S = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet")
F = pd.read_parquet(ROOT / "results/w4/cc_folds.parquet"); assert (F.id.values == S.id.values).all()
VA = pd.read_parquet(ROOT / "data/interim/cc_vi_tri_a.parquet"); VB = pd.read_parquet(ROOT / "data/interim/cc_vi_tri_b.parquet")
LV = pd.read_parquet(ROOT / "data/interim/cc_lech_vi_tri.parquet")
assert (VA.id.values == S.id.values).all() and (VB.id.values == S.id.values).all() and (LV.id.values == S.id.values).all()
cv = (S.tap == "cv").values
B = S[cv].reset_index(drop=True); fold = F.loc[cv, COL].values
VA, VB, LV = VA[cv].reset_index(drop=True), VB[cv].reset_index(drop=True), LV[cv].reset_index(drop=True)
assert len(B) == 7848 and (fold >= 0).all()
y = B.y.values
X0 = pd.DataFrame({"ln_dien_tich": np.log(B.area.values),
                   "so_phong_ngu": pd.to_numeric(B.bedroom_count, errors="coerce").values,
                   "so_phong_tam": pd.to_numeric(B.bathroom_count, errors="coerce").values,
                   "huong_nha": B.house_direction.fillna("(trống)").astype("category").values,
                   "huong_ban_cong": B.balcony_direction.fillna("(trống)").astype("category").values,
                   "thang_idx": ((B.published_at.dt.year - 2025) * 12 + B.published_at.dt.month - 6).values})
XY = ["x", "y_utm"]
def cot(V, bac):
    X = X0.copy()
    if bac >= 3: X[XY] = V[XY].values
    if bac >= 4: X[OSM_P1] = V[OSM_P1].values
    if bac == 5: X[SAT_P1] = V[SAT_P1].values
    return X

def chay(X, params):
    p = np.full(len(B), np.nan)
    for f in sorted(np.unique(fold)):
        tr, te = np.flatnonzero(fold != f), np.flatnonzero(fold == f)
        p[te] = lgb.LGBMRegressor(**params).fit(X.iloc[tr], y[tr]).predict(X.iloc[te])
    assert np.isfinite(p).all()
    return p

c0 = pd.read_parquet(OOF / f"c0__{COL}.parquet")
assert (c0.id.values == B.id.values).all()
p0 = chay(X0, PARAMS_V4)
say(f"Kiểm c0 chạy lại khớp dự đoán đã lưu: sai lệch lớn nhất {np.abs(p0 - c0.pred.values).max():.2e}")
assert np.allclose(p0, c0.pred.values, atol=1e-9)
P = {"c0": p0}
for nguon, V in [("b", VB), ("a", VA)]:
    for b_ in (3, 4, 5):
        P[f"c{b_}{nguon}"] = chay(cot(V, b_), PARAMS_V4)
P["c6b"] = chay(cot(VB, 4), V6_PARAMS)
for k, p in P.items():
    if k != "c0": pd.DataFrame({"id": B.id, "y": y, "pred": p}).to_parquet(OOF / f"{k}__{COL}.parquet")

r2 = lambda yy, pp, w: 1 - (w * (yy - pp) ** 2).sum() / (w * (yy - np.average(yy, weights=w)) ** 2).sum()
mdape = lambda yy, pp: 100 * np.median(np.abs(np.exp(pp - yy) - 1))
# bootstrap toàn phần CV: đúng bộ trọng số của cc_mo_hinh.py
cl = pd.factorize(B.nhom_du_an)[0]; K = cl.max() + 1
Wb = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, cl]
one = np.ones(len(y))
bs = {k: np.array([r2(y, p, w) for w in Wb]) for k, p in P.items()}

say(f"Phần CV {len(B):,} tin, {K} nhóm dự án; phương sai y {y.var():.4f}")
say("\n=== Thang c0 → c6 (nguồn (b)), fold_du_an_s42, bootstrap theo nhóm dự án ===")
rows = []
for k in ["c0", "c3b", "c4b", "c5b", "c6b", "c3a", "c4a", "c5a"]:
    rows.append(dict(bac=k, R2=r2(y, P[k], one), R2_lo=np.percentile(bs[k], 2.5), R2_hi=np.percentile(bs[k], 97.5), MdAPE_pct=mdape(y, P[k]),
                     RMSE_log=np.sqrt(((y - P[k]) ** 2).mean())))
T = pd.DataFrame(rows).set_index("bac")
SO = [("c3b", "c0", 0.005, "QĐ: tọa độ"), ("c4b", "c3b", 0.005, "QĐ: OSM"), ("c5b", "c4b", 0.005, "PT: ảnh Sentinel-2"), ("c6b", "c4b", 0.0, "QĐ: tham số v6")]
kq = {}
for a, c, ng, ten in SO:
    d = bs[a] - bs[c]; lo, hi_ = np.percentile(d, [2.5, 97.5]); dr = T.R2[a] - T.R2[c]
    kl = ("GIỮ" if dr >= ng else "KTC trên 0 nhưng ΔR² < 0,005 → không giữ") if lo > 0 else ("làm kém" if hi_ < 0 else "không phân biệt được với 0 → không giữ")
    kq[a] = kl
    T.loc[a, ["so_voi", "dR2", "dR2_lo", "dR2_hi", "phep", "ket_luan"]] = [c, dr, lo, hi_, ten, kl]
for k, r in T.iterrows():
    s = f"  {k}: R² {r.R2:.4f} [{r.R2_lo:.4f}; {r.R2_hi:.4f}] | MdAPE {r.MdAPE_pct:.2f}% | RMSE log {r.RMSE_log:.4f}"
    if isinstance(r.get("so_voi"), str): s += f" | {r.phep}: {k} − {r.so_voi} = {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] → {r.ket_luan}"
    say(s)
T.reset_index().to_csv(ROOT / "results/w4/cc_c3_c6.csv", index=False, encoding="utf-8-sig")
# bậc cuối: chuỗi c0 → c3 → c4 → c6, dừng ở bước đầu tiên không giữ
cuoi = "c0"
for a in ["c3b", "c4b", "c6b"]:
    if kq[a] != "GIỮ": break
    cuoi = a
say(f"Bậc cuối theo chuỗi c0 → c3 → c4 → c6 (điểm 276): {cuoi}")

# ---------- d1–d3 trên E, E1 (bậc 1), E bỏ dự án ghi nhầm ----------
gn = pd.read_csv(ROOT / "results/w4/cc_du_an_ghi_nham.csv", encoding="utf-8-sig")
nham = set(gn.du_an[gn.co_ghi_nham == 1])
bac = LV.bac.values
TAP = {"E (bậc 1 + 2)": bac <= 2, "E1 (chỉ bậc 1, độ nhạy)": bac == 1,
       "E bỏ dự án ghi nhầm (phép đo)": (bac <= 2) & ~B.du_an.isin(nham).values,
       "E, (a) cấp đường (mô tả)": (bac <= 2) & (LV.a_cap_duong.values == 1), "E, (a) mức phường (mô tả)": (bac <= 2) & (LV.a_cap_duong.values == 0)}
say(f"\nDự án ghi nhầm (điểm 278): {sorted(nham)}")
say("\n=== d1–d3: (b) tọa độ dự án − (a) cấp đường/phường, bootstrap theo cặp, theo nhóm dự án, chỉ trên tập so ===")
drow = []
for ten, m in TAP.items():
    idx = np.flatnonzero(m); clE = pd.factorize(B.nhom_du_an.values[idx])[0]; KE = clE.max() + 1
    WE = np.random.default_rng(SEED).multinomial(KE, np.ones(KE) / KE, size=1000).astype(float)[:, clE]
    yE, oE = y[idx], np.ones(len(idx))
    say(f"  {ten}: {len(idx):,} tin, {len(set(B.du_an.values[idx]) - {''})} dự án, {KE} nhóm dự án")
    for d_, b_, a_, loai in [("d1", "c3b", "c3a", "QĐ"), ("d2", "c4b", "c4a", "QĐ"), ("d3", "c5b", "c5a", "PT")]:
        pb, pa = P[b_][idx], P[a_][idx]
        dd = np.array([r2(yE, pb, w) - r2(yE, pa, w) for w in WE]); lo, hi_ = np.percentile(dd, [2.5, 97.5])
        dr = r2(yE, pb, oE) - r2(yE, pa, oE)
        kl = ("vị trí dự án chính xác hơn giúp dự đoán" if dr >= 0.005 else "có giúp nhưng dưới ngưỡng đáng công") if lo > 0 else \
             ("làm kém" if hi_ < 0 else "không phân biệt được với vị trí cấp đường/phường")
        drow.append(dict(tap_so=ten, phep=d_, loai=loai, n=len(idx), R2_b=r2(yE, pb, oE), R2_a=r2(yE, pa, oE), dR2=dr, dR2_lo=lo, dR2_hi=hi_,
                         MdAPE_b=mdape(yE, pb), MdAPE_a=mdape(yE, pa), ket_luan=kl if ten.startswith("E (") else "(không là phép thử) " + kl))
        say(f"    {d_} ({loai}): R² (b) {drow[-1]['R2_b']:.4f}, (a) {drow[-1]['R2_a']:.4f}; ΔR² {dr:+.4f} [{lo:+.4f}; {hi_:+.4f}]; "
            f"MdAPE (b) {drow[-1]['MdAPE_b']:.2f}% vs (a) {drow[-1]['MdAPE_a']:.2f}% → {drow[-1]['ket_luan']}")
# toàn phần CV (mô tả)
say("  Toàn phần CV (mô tả):")
for d_, b_, a_ in [("d1", "c3b", "c3a"), ("d2", "c4b", "c4a"), ("d3", "c5b", "c5a")]:
    dd = bs[b_] - bs[a_]; lo, hi_ = np.percentile(dd, [2.5, 97.5])
    drow.append(dict(tap_so="toàn phần CV (mô tả)", phep=d_, loai="mô tả", n=len(y), R2_b=T.R2[b_], R2_a=T.R2[a_], dR2=T.R2[b_] - T.R2[a_], dR2_lo=lo, dR2_hi=hi_,
                     MdAPE_b=T.MdAPE_pct[b_], MdAPE_a=T.MdAPE_pct[a_], ket_luan=""))
    say(f"    {d_}: ΔR² {T.R2[b_] - T.R2[a_]:+.4f} [{lo:+.4f}; {hi_:+.4f}]; ΔMdAPE {T.MdAPE_pct[b_] - T.MdAPE_pct[a_]:+.2f} điểm %")
pd.DataFrame(drow).to_csv(ROOT / "results/w4/cc_d1_d3.csv", index=False, encoding="utf-8-sig")

# ---------- phân rã sai số giữa/trong đơn vị (G*, như T11b), đơn vị = don_vi ----------
say("\n=== Phân rã sai số giữa/trong đơn vị (đơn vị = dự án hoặc đường × phường), bootstrap theo nhóm dự án ===")
V = y.var(); prow = []
g_code = cl
for k in sorted({"c0", cuoi}, key=lambda s: ["c0", "c3b", "c4b", "c6b"].index(s)):
    r = y - P[k]
    d = pd.DataFrame({"u": B.don_vi.values, "g": g_code, "r": r})
    assert (d.groupby("u").g.nunique() == 1).all()
    s = d.groupby("u").agg(n=("r", "size"), tong=("r", "sum"), tong_bp=("r", lambda v: float((v ** 2).sum())), g=("g", "first"))
    n_j, t_j, q_j, g_j = s.n.values.astype(float), s.tong.values, s.tong_bp.values, s.g.values
    def tinh(c):
        N, J = (c * n_j).sum(), c.sum()
        G = (c * t_j ** 2 / n_j).sum(); Tt = (c * (q_j - t_j ** 2 / n_j)).sum(); Sx = (c * q_j).sum()
        s2 = Tt / (N - J); Gs = G - J * s2
        return dict(Gs_NV=Gs / (N * V), trong_NV=(Tt + J * s2) / (N * V), Gs_S=Gs / Sx)
    o = tinh(np.ones(len(s)))
    mot_tru_r2 = (r ** 2).sum() / ((y - y.mean()) ** 2).sum()
    assert np.isclose(o["Gs_NV"] + o["trong_NV"], mot_tru_r2, rtol=1e-10)
    Wg = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
    bsd = pd.DataFrame([tinh(w[g_j]) for w in Wg])
    lo1, hi1 = np.percentile(bsd.Gs_NV, [2.5, 97.5]); lo2, hi2 = np.percentile(bsd.Gs_S, [2.5, 97.5])
    prow.append(dict(bac=k, J=len(s), mot_tru_R2=mot_tru_r2, Gs_NV=o["Gs_NV"], Gs_NV_lo=lo1, Gs_NV_hi=hi1, trong_NV=o["trong_NV"],
                     Gs_S_pct=100 * o["Gs_S"], Gs_S_lo=100 * lo2, Gs_S_hi=100 * hi2))
    say(f"  {k}: {len(s)} đơn vị; 1 − R² {mot_tru_r2:.4f} = giữa G*/(NV) {o['Gs_NV']:.4f} [{lo1:.4f}; {hi1:.4f}] + trong {o['trong_NV']:.4f}; "
        f"phần giữa / tổng bình phương sai số {100 * o['Gs_S']:.1f}% [{100 * lo2:.1f}; {100 * hi2:.1f}]")
pd.DataFrame(prow).to_csv(ROOT / "results/w4/cc_phan_ra.csv", index=False, encoding="utf-8-sig")
LOG.close()

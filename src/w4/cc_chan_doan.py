# W4 chung cư: phép đo chẩn đoán c0 (decision_log điểm 307; KHÔNG là phép thử, không đổi bậc cuối). Chỉ PHẦN CV của df_scope_cc.
# Chạy: python src/w4/cc_chan_doan.py → results/w4/cc_chan_doan_*.csv, log_cc_chan_doan.txt,
#       figures/fig_w4_cc_chan_doan_gia_du_an.png, cache/w4/chung_cu/cc_chan_doan_doc20.txt
import sys
sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, lightgbm as lgb
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import LinearRegression
from p1_model_lib import PARAMS_V4
from eval_lib import SEED, ROOT, load_p1, read_oof

COL = "fold_du_an_s42"; OOF = ROOT / "results/w4/oof_cc"; OUT = ROOT / "results/w4"
LOG = open(OUT / "log_cc_chan_doan.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)

# ---------- dữ liệu (như cc_mo_hinh_vi_tri.py) ----------
S = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet")
F = pd.read_parquet(ROOT / "results/w4/cc_folds.parquet"); assert (F.id.values == S.id.values).all()
VB = pd.read_parquet(ROOT / "data/interim/cc_vi_tri_b.parquet"); assert (VB.id.values == S.id.values).all()
cv = (S.tap == "cv").values
B = S[cv].reset_index(drop=True); fold = F.loc[cv, COL].values; VB = VB[cv].reset_index(drop=True)
assert len(B) == 7848
y = B.y.values
X0 = pd.DataFrame({"ln_dien_tich": np.log(B.area.values),
                   "so_phong_ngu": pd.to_numeric(B.bedroom_count, errors="coerce").values,
                   "so_phong_tam": pd.to_numeric(B.bathroom_count, errors="coerce").values,
                   "huong_nha": B.house_direction.fillna("(trống)").astype("category").values,
                   "huong_ban_cong": B.balcony_direction.fillna("(trống)").astype("category").values,
                   "thang_idx": ((B.published_at.dt.year - 2025) * 12 + B.published_at.dt.month - 6).values})
X3 = X0.copy(); X3[["x", "y_utm"]] = VB[["x", "y_utm"]].values
P_SAVED = {k: pd.read_parquet(OOF / f"{k}__{COL}.parquet") for k in ["c0", "c3b"]}
for k, d in P_SAVED.items(): assert (d.id.values == B.id.values).all() and np.allclose(d.y.values, y)

r2 = lambda yy, pp, w: 1 - (w * (yy - pp) ** 2).sum() / (w * (yy - np.average(yy, weights=w)) ** 2).sum()
mdape = lambda yy, pp: 100 * np.median(np.abs(np.exp(pp - yy) - 1))
def wboot(groups):
    cl = pd.factorize(groups)[0]; K = cl.max() + 1
    return np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, cl]
W_ALL = wboot(B.nhom_du_an.values)      # đúng bộ trọng số của cc_mo_hinh.py

def bang(yy, P, W, base=None, ten=""):
    """R², KTC, MdAPE, RMSE log của từng dự đoán; hiệu theo cặp so với base."""
    one = np.ones(len(yy)); bs = {k: np.array([r2(yy, p, w) for w in W]) for k, p in P.items()}; rows = []
    for k, p in P.items():
        r = dict(nhom=ten, mo_hinh=k, n=len(yy), R2=r2(yy, p, one), R2_lo=np.percentile(bs[k], 2.5), R2_hi=np.percentile(bs[k], 97.5),
                 MdAPE_pct=mdape(yy, p), RMSE_log=np.sqrt(((yy - p) ** 2).mean()))
        if base and k != base:
            d = bs[k] - bs[base]; r.update(so_voi=base, dR2=r["R2"] - r2(yy, P[base], one), dR2_lo=np.percentile(d, 2.5), dR2_hi=np.percentile(d, 97.5))
        rows.append(r)
    return pd.DataFrame(rows)
def in_bang(T):
    for r in T.itertuples():
        s = f"  {r.mo_hinh:<22} R² {r.R2:+.4f} [{r.R2_lo:+.4f}; {r.R2_hi:+.4f}] | MdAPE {r.MdAPE_pct:5.2f}% | RMSE log {r.RMSE_log:.4f}"
        if isinstance(getattr(r, "so_voi", None), str): s += f" | − {r.so_voi}: {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}]"
        say(s)

def chay(X, fold_, make, idx=None):
    """dự đoán ngoài fold; idx = tập con tin dùng (học và kiểm tra) nếu có."""
    idx = np.arange(len(B)) if idx is None else idx
    p = np.full(len(B), np.nan)
    for f in sorted(np.unique(fold_[idx])):
        tr, te = idx[fold_[idx] != f], idx[fold_[idx] == f]
        p[te] = make().fit(X.iloc[tr], y[tr]).predict(X.iloc[te])
    return p
def moc(fold_, idx=None):
    idx = np.arange(len(B)) if idx is None else idx
    p = np.full(len(B), np.nan)
    for f in sorted(np.unique(fold_[idx])):
        tr, te = idx[fold_[idx] != f], idx[fold_[idx] == f]; p[te] = y[tr].mean()
    return p
LGB4 = lambda: lgb.LGBMRegressor(**PARAMS_V4)

# ---------- D0 ----------
say("=== D0. Kiểm đường ống ===")
y_lai = np.log(B.price_vnd.values / B.area.values / 1e6)
say(f"  y so với ln(price_vnd/area/1e6): lệch lớn nhất {np.abs(y_lai - y).max():.2e}")
gm = np.exp(y)
say(f"  giá/m² (triệu): p1 {np.percentile(gm, 1):.1f}, trung vị {np.median(gm):.1f}, p99 {np.percentile(gm, 99):.1f}, nhỏ nhất {gm.min():.1f}, lớn nhất {gm.max():.1f}")
say(f"  diện tích (m²): p1 {np.percentile(B.area, 1):.1f}, trung vị {B.area.median():.1f}, p99 {np.percentile(B.area, 99):.1f}")
nf = pd.DataFrame({"g": B.nhom_du_an.values, "f": fold}).groupby("g").f.nunique()
say(f"  nhóm dự án nằm ở > 1 fold: {(nf > 1).sum()} / {len(nf)}")
pm = moc(fold); T0 = bang(y, {"mốc trung bình": pm, "c0": P_SAVED["c0"].pred.values, "c3": P_SAVED["c3b"].pred.values}, W_ALL, base="mốc trung bình", ten="D0 fold dự án")
say("  Fold dự án s42 (dự đoán đã lưu; mốc tính lại):"); in_bang(T0)
p0_lai = chay(X0, fold, LGB4)
say(f"  c0 chạy lại khớp dự đoán đã lưu: lệch lớn nhất {np.abs(p0_lai - P_SAVED['c0'].pred.values).max():.2e}")

# ---------- D1 ----------
say("\n=== D1. Chia ngẫu nhiên theo nhóm tài sản (GroupKFold 5, seed 42) ===")
f_ng = np.full(len(B), -1)
for k, (_, te) in enumerate(GroupKFold(5, shuffle=True, random_state=SEED).split(B, groups=B.nhom_tai_san.values)): f_ng[te] = k
P1 = {"mốc trung bình": moc(f_ng), "c0": chay(X0, f_ng, LGB4), "c3": chay(X3, f_ng, LGB4)}
T1 = bang(y, P1, W_ALL, base="mốc trung bình", ten="D1 ngẫu nhiên theo nhóm tài sản")
T1b = bang(y, {"c0": P1["c0"], "c3": P1["c3"]}, W_ALL, base="c0", ten="D1 c3 − c0")
in_bang(T1); in_bang(T1b.iloc[1:])
nd = pd.DataFrame({"g": B.nhom_du_an.values, "f": f_ng}).groupby("g").f.nunique()
say(f"  Kiểm: nhóm dự án nằm ở > 1 fold trong cách chia này: {(nd > 1).sum()} / {len(nd)} (dự án đã thấy khi học)")

# ---------- D2 ----------
say("\n=== D2. R² trong dự án (nhóm ≥ 2 tin; trừ trung bình nhóm ở y và dự đoán) ===")
def r2_trong(yy, pp, g, W):
    d = pd.DataFrame({"g": g, "y": yy, "p": pp}); n = d.groupby("g").y.transform("size").values; m = n >= 2
    d = d[m]; yt = d.y - d.groupby("g").y.transform("mean"); pt = d.p - d.groupby("g").p.transform("mean")
    yt, pt = yt.values, pt.values; Wm = W[:, m]
    val = 1 - ((yt - pt) ** 2).sum() / (yt ** 2).sum()
    bs = 1 - (Wm * (yt - pt) ** 2).sum(1) / (Wm * yt ** 2).sum(1)
    share = (yt ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
    return val, np.percentile(bs, 2.5), np.percentile(bs, 97.5), int(m.sum()), share
rows2 = []
for ten, p in [("c0, fold dự án", P_SAVED["c0"].pred.values), ("c3, fold dự án", P_SAVED["c3b"].pred.values), ("c0, D1 ngẫu nhiên", P1["c0"]), ("c3, D1 ngẫu nhiên", P1["c3"])]:
    v, lo, hi, n, sh = r2_trong(y, p, B.nhom_du_an.values, W_ALL)
    rows2.append(dict(phan_khuc="chung cư", mo_hinh=ten, n=n, R2_trong=v, lo=lo, hi=hi, ti_le_pv_trong_nhom=sh)); say(f"  {ten:<20} R²_trong {v:+.4f} [{lo:+.4f}; {hi:+.4f}] (n {n:,}; phương sai y trong dự án = {sh:.1%} tổng)")
b = load_p1(); Bn = b[b.tap == "cv"].reset_index(drop=True); Wn = wboot(Bn.nhom_don_vi.values)
for tag, ten in [("v1", "v1 nhà đất"), ("v6", "v6 nhà đất"), ("w4_2b_D_txt", "v7 nhà đất")]:
    o = read_oof(f"results/w2/oof_p1/{tag}__fold_don_vi_s42.parquet").set_index("scope_row").loc[Bn.scope_row]
    assert np.allclose(o.y.values, Bn.y.values)
    v, lo, hi, n, sh = r2_trong(Bn.y.values, o.pred.values, Bn.unit_cv.values, Wn)
    rows2.append(dict(phan_khuc="nhà đất", mo_hinh=ten + ", fold đơn vị s42", n=n, R2_trong=v, lo=lo, hi=hi, ti_le_pv_trong_nhom=sh)); say(f"  {ten:<20} R²_trong đơn vị {v:+.4f} [{lo:+.4f}; {hi:+.4f}] (n {n:,}; phương sai y trong đơn vị = {sh:.1%} tổng)")
pd.DataFrame(rows2).to_csv(OUT / "cc_chan_doan_d2.csv", index=False, encoding="utf-8-sig")

# ---------- D3 ----------
say("\n=== D3. Mô hình đơn giản, cột c0, fold dự án s42 ===")
class OLS:
    """hồi quy tuyến tính; đặc trưng dựng trong fold: trung vị của tin học cho số phòng (kèm cờ thiếu), one-hot hướng."""
    def __init__(self, cols): self.cols = cols
    def _X(self, X):
        Z = pd.DataFrame(index=X.index)
        for c in self.cols:
            if c in ("huong_nha", "huong_ban_cong"):
                for v in self.lv[c][1:]: Z[f"{c}={v}"] = (X[c].astype(str) == v).astype(float)
            elif c in ("so_phong_ngu", "so_phong_tam"):
                Z[c] = X[c].fillna(self.med[c]); Z[c + "_thieu"] = X[c].isna().astype(float)
            else: Z[c] = X[c].astype(float)
        return Z.values
    def fit(self, X, yy):
        self.med = {c: X[c].median() for c in ("so_phong_ngu", "so_phong_tam")}
        self.lv = {c: sorted(X[c].astype(str).unique()) for c in ("huong_nha", "huong_ban_cong")}
        self.m = LinearRegression().fit(self._X(X), yy); return self
    def predict(self, X): return self.m.predict(self._X(X))
NONG = dict(n_estimators=200, learning_rate=0.05, num_leaves=4, max_depth=2, min_child_samples=500, subsample=0.8, subsample_freq=1,
            colsample_bytree=0.8, random_state=SEED, n_jobs=8, verbose=-1)
P3 = {"mốc trung bình": pm, "tuyến tính, chỉ ln diện tích": chay(X0, fold, lambda: OLS(["ln_dien_tich"])),
      "tuyến tính, đủ cột c0": chay(X0, fold, lambda: OLS(list(X0.columns))),
      "LightGBM nông": chay(X0, fold, lambda: lgb.LGBMRegressor(**NONG)), "c0 (PARAMS_V4)": P_SAVED["c0"].pred.values}
T3 = bang(y, P3, W_ALL, base="mốc trung bình", ten="D3 fold dự án"); in_bang(T3)

# ---------- D4 ----------
say("\n=== D4a. Dự án có tên, ≥ 30 tin phần CV ===")
e0 = y - P_SAVED["c0"].pred.values; sse = (e0 ** 2).sum()
D = pd.DataFrame({"du_an": B.du_an.values, "nhom": B.nhom_du_an.values, "y": y, "gm": gm, "area": B.area.values,
                  "pn": pd.to_numeric(B.bedroom_count, errors="coerce").values, "qc": B.co_quang_cao.values, "e0": e0})
ten_du_an = D.groupby("nhom").du_an.agg(lambda s: s.mode().iloc[0])
G = D.groupby("nhom").agg(n=("y", "size"), qc=("qc", "mean"), gm_tv=("gm", "median"), gm_p10=("gm", lambda s: s.quantile(.1)), gm_p90=("gm", lambda s: s.quantile(.9)),
                          dt_tv=("area", "median"), pn_tv=("pn", "median"), e0_tb=("e0", "mean"), sse=("e0", lambda s: (s ** 2).sum()))
G["du_an"] = ten_du_an; G["pct_sse"] = 100 * G.sse / sse; G["pct_tin"] = 100 * G.n / len(D)
G = G.sort_values("sse", ascending=False)
G.reset_index().to_csv(OUT / "cc_chan_doan_d4_du_an.csv", index=False, encoding="utf-8-sig")
G30 = G[(G.n >= 30) & (G.du_an.str.len() > 0)].sort_values("gm_tv")
say(f"  {len(G30)} dự án ≥ 30 tin; trung vị giá/m² giữa các dự án từ {G30.gm_tv.min():.1f} đến {G30.gm_tv.max():.1f} triệu")
for r in G.head(8).itertuples():
    say(f"  {r.du_an:<28} n {r.n:4d} | quảng cáo {r.qc:4.0%} | giá/m² tv {r.gm_tv:6.1f} [{r.gm_p10:5.1f}; {r.gm_p90:6.1f}] | dt tv {r.dt_tv:5.1f} | PN {r.pn_tv} | sai số tb c0 {r.e0_tb:+.3f} | {r.pct_sse:4.1f}% SSE, {r.pct_tin:4.1f}% tin")
# hình hộp
fig, ax = plt.subplots(figsize=(8, max(4, 0.28 * len(G30))))
data = [D.gm[D.nhom == g].values for g in G30.index]
ax.boxplot(data, vert=False, widths=0.6, showfliers=False, medianprops=dict(color="#1f4e79", lw=2), boxprops=dict(color="#555"), whiskerprops=dict(color="#555"), capprops=dict(color="#555"))
ax.set_yticks(range(1, len(G30) + 1)); ax.set_yticklabels([f"{t.title()} ({n})" for t, n in zip(G30.du_an, G30.n)], fontsize=7)
ax.axvline(np.median(gm), color="#c0504d", ls="--", lw=1, label=f"trung vị toàn bộ chung cư ({np.median(gm):.0f} triệu/m²)")
ax.set_xscale("log"); TK = [15, 20, 30, 50, 70, 100, 150, 200, 300]
ax.set_xticks(TK); ax.set_xticklabels([str(t) for t in TK]); ax.minorticks_off(); ax.set_xlabel("Giá/m² (triệu đồng/m², thang log)"); ax.set_title("Giá/m² chung cư theo dự án (phần CV, dự án ≥ 30 tin; hộp = p25–p75, râu = 1,5 IQR)", fontsize=9)
ax.legend(fontsize=7, loc="lower right"); ax.grid(axis="x", alpha=.3); fig.tight_layout()
fig.savefig(ROOT / "figures/fig_w4_cc_chan_doan_gia_du_an.png", dpi=220); plt.close(fig)

say("\n=== D4b. 20 tin của 5 dự án có tổng bình phương sai số c0 lớn nhất (ghi cache, LLM đọc) ===")
top5 = G[G.du_an.str.len() > 0].head(5)
rng = np.random.default_rng(SEED)
with open(ROOT / "cache/w4/chung_cu/cc_chan_doan_doc20.txt", "w", encoding="utf-8") as fh:
    k = 0
    for g, r in top5.iterrows():
        idx = np.flatnonzero(B.nhom_du_an.values == g); pick = rng.choice(idx, 4, replace=False)
        for i in pick:
            k += 1
            print(f"===== {k}/20 | {B.id[i]} | dự án: {r.du_an} | giá {B.price_vnd[i] / 1e9:.3f} tỷ | diện tích {B.area[i]} m² | giá/m² {gm[i]:.1f} triệu | "
                  f"PN {B.bedroom_count[i]} | quảng cáo {B.co_quang_cao[i]} | c0 đoán {np.exp(P_SAVED['c0'].pred.values[i]):.1f} triệu/m² =====\n"
                  f"{B['name'][i]}\n{str(B.description[i])[:1500]}\n", file=fh)
say("  5 dự án: " + "; ".join(top5.du_an))

say("\n=== D4c. Độ nhạy: bỏ tin co_quang_cao = 1 ===")
keep = np.flatnonzero(B.co_quang_cao.values == 0); yk = y[keep]; Wk = wboot(B.nhom_du_an.values[keep])
P4 = {"mốc trung bình": moc(fold, keep), "c0": chay(X0, fold, LGB4, keep), "c3": chay(X3, fold, LGB4, keep)}
T4 = bang(yk, {k: p[keep] for k, p in P4.items()}, Wk, base="mốc trung bình", ten="D4c học lại không quảng cáo")
say(f"  Học lại trên {len(keep):,} tin không quảng cáo:"); in_bang(T4)
T4b = bang(yk, {"mốc trung bình": pm[keep], "c0": P_SAVED["c0"].pred.values[keep], "c3": P_SAVED["c3b"].pred.values[keep]}, Wk, base="mốc trung bình", ten="D4c dự đoán đã lưu, chấm trên tin không quảng cáo")
say("  Dự đoán đã lưu (học trên mọi tin), chỉ chấm trên tin không quảng cáo:"); in_bang(T4b)

# ---------- D6 ----------
say("\n=== D6. Đặt cạnh hai phân khúc ===")
c36 = pd.read_csv(OUT / "cc_c3_c6.csv", encoding="utf-8-sig"); c02 = pd.read_csv(OUT / "cc_c0_c2.csv", encoding="utf-8-sig")
rows6 = [dict(phan_khuc="chung cư", bac="mốc trung bình", R2=T0.R2[0], MdAPE_pct=T0.MdAPE_pct[0], RMSE_log=T0.RMSE_log[0])]
rows6 += [dict(phan_khuc="chung cư", bac=r.bac, R2=r.R2, MdAPE_pct=r.MdAPE_pct, RMSE_log=r.RMSE_log) for r in pd.concat([c02, c36[c36.bac != "c0"]]).itertuples()]
yn = Bn.y.values; fn = Bn["fold_don_vi_s42"].values; pmn = np.zeros(len(yn))
for f in np.unique(fn): pmn[fn == f] = yn[fn != f].mean()
rows6.append(dict(phan_khuc="nhà đất", bac="mốc trung bình", R2=r2(yn, pmn, np.ones(len(yn))), MdAPE_pct=mdape(yn, pmn), RMSE_log=np.sqrt(((yn - pmn) ** 2).mean())))
for tag, ten in [("v0", "v0"), ("v1", "v1"), ("v2", "v2"), ("v3", "v3"), ("v4", "v4"), ("v5", "v5"), ("v6", "v6"), ("w4_2b_D_txt", "v7")]:
    o = read_oof(f"results/w2/oof_p1/{tag}__fold_don_vi_s42.parquet").set_index("scope_row").loc[Bn.scope_row]
    rows6.append(dict(phan_khuc="nhà đất", bac=ten, R2=r2(yn, o.pred.values, np.ones(len(yn))), MdAPE_pct=mdape(yn, o.pred.values), RMSE_log=np.sqrt(((yn - o.pred.values) ** 2).mean())))
T6 = pd.DataFrame(rows6); T6.to_csv(OUT / "cc_chan_doan_d6.csv", index=False, encoding="utf-8-sig")
say(f"  Phương sai y: chung cư {y.var():.4f} (độ lệch chuẩn {y.std():.3f}); nhà đất {yn.var():.4f} (độ lệch chuẩn {yn.std():.3f})")
for r in T6.itertuples(): say(f"  {r.phan_khuc:<9} {r.bac:<16} R² {r.R2:+.4f} | MdAPE {r.MdAPE_pct:5.2f}% | RMSE log {r.RMSE_log:.4f}")

pd.concat([T0, T1, T1b.iloc[1:], T3, T4, T4b]).to_csv(OUT / "cc_chan_doan_bang.csv", index=False, encoding="utf-8-sig")
LOG.close()

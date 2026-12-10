# Phiên ba (NK6 mục G): 10 mô hình trên PHẦN CV (tập khóa không đọc giá), K1–K6, tách G* (phan_ra), hồi quy hiệu ứng cố định cho Position.
# Chạy: python src/kaggle/kg6_mo_hinh.py → results/kaggle/kg6_*.csv, data/interim/kaggle/kg6_oof.parquet, figures/fig_kg_k_dr2.png, fig_kg_k2_phan_ra.png
import sys, time
sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, lightgbm as lgb, psutil
from sklearn.model_selection import GroupKFold
from kg_lib import load_scope
from eval_lib import _shrink
from p1_model_lib import PARAMS_V4
from w6_phan_ra import phan_ra
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
SEED = 42; t0 = time.time()
print("PARAMS_V4:", PARAMS_V4)

# ---------- dữ liệu (chỉ phần CV) ----------
d = load_scope()
v = pd.read_parquet("data/interim/kaggle/kg3_vi_tri.parquet")
assert (v.listing_id.values == d.listing_id.values).all()
for c in ["unit", "tap", "gan_hem", "kc_khong_hem_m", "kc_duong_lon_m", "cap_khong_hem"]:
    d[c] = v[c].values
khoa = pd.read_csv("results/kaggle/kg_tap_khoa.csv")
assert set(khoa.listing_id) == set(d.listing_id[d.tap == "khoa"])
cv = (d.tap == "cv").values
b = d[cv].reset_index(drop=True)
OSM = {}
for k in ["P", "U", "E", "EX"]:
    o = pd.read_parquet(f"data/interim/kaggle/kg5_osm_{k}.parquet")
    assert (o.listing_id.values == d.listing_id.values).all()
    OSM[k] = o[cv].reset_index(drop=True).drop(columns="listing_id")
OSMC = list(OSM["E"].columns)                       # x, y_utm + 28 cột OSM
y = np.log(b.Price / b.Area).values               # ln(giá/m², triệu đồng)
X = pd.DataFrame({"ln_area": np.log(b.Area), "la_dat": (b["Property Type"] == "Đất").astype(int), "Width": b.Width, "Length": b.Length,
                  "Bedrooms": b.Bedrooms, "Floors": b.Floors, "Direction": b.Direction.fillna("thiếu").astype("category"),
                  "Position": b.Position.fillna("thiếu").astype("category"), "Alley Width": b["Alley Width"],
                  "Road Type": b["Road Type"].fillna("thiếu").astype("category")})
VIMO = ["gan_hem", "kc_khong_hem_m", "kc_duong_lon_m", "cap_khong_hem"]
for c in VIMO:
    X[c] = b[c].values
for k in OSM:
    for c in OSMC:
        X[f"{k}__{c}"] = OSM[k][c].values
BASE = {"B": ["ln_area", "la_dat", "Width", "Length", "Bedrooms", "Floors", "Direction"]}
BASE["B+D"] = BASE["B"] + ["Position", "Alley Width", "Road Type"]
LEV = {"P": [f"P__{c}" for c in OSMC], "U": [f"U__{c}" for c in OSMC], "E": [f"E__{c}" for c in OSMC],
       "E+": [f"E__{c}" for c in OSMC] + VIMO, "E_xáo": [f"EX__{c}" for c in OSMC]}
unit = b.unit.values
print(f"Phần CV: {len(b):,} tin, {b.unit.nunique():,} đơn vị, {b.phuong.nunique()} phường; {len(OSMC) - 2} cột OSM + x, y")


# ---------- mức giá phường trong fold ----------
def enc_fit(ph, yy):
    mu = yy.mean(); return mu, _shrink(yy - mu, ph)
def enc_apply(m, ph):
    mu, mp = m; return mu + pd.Series(ph).map(mp).fillna(0).values
def te_phuong(tr, te):
    ph = b.phuong.values
    out_tr = np.empty(len(tr))
    for a, c in GroupKFold(5, shuffle=True, random_state=SEED).split(tr, groups=unit[tr]):
        out_tr[c] = enc_apply(enc_fit(ph[tr[a]], y[tr[a]]), ph[tr[c]])
    return out_tr, enc_apply(enc_fit(ph[tr], y[tr]), ph[te])


FOLDS = list(GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(b)), groups=unit))
TE = [te_phuong(tr, te) for tr, te in FOLDS]
pred = {}
for fam in ["B", "B+D"]:
    for lev in ["P", "U", "E", "E+", "E_xáo"]:
        cols = BASE[fam] + LEV[lev]
        p = np.full(len(b), np.nan)
        for (tr, te), (etr, ete) in zip(FOLDS, TE):
            Xtr = X.iloc[tr][cols].assign(te_phuong=etr); Xte = X.iloc[te][cols].assign(te_phuong=ete)
            p[te] = lgb.LGBMRegressor(**PARAMS_V4).fit(Xtr, y[tr]).predict(Xte)
        pred[f"({fam},{lev})"] = p
        print(f"{fam:>3} {lev:<6} xong ({time.time() - t0:.0f} s)", flush=True)
assert all(~np.isnan(p).any() for p in pred.values())
pd.DataFrame({"listing_id": b.listing_id, "unit": unit, "y": y, **pred}).to_parquet("data/interim/kaggle/kg6_oof.parquet")


# ---------- chỉ số + bootstrap theo đơn vị ----------
def chi_so(yy, p):
    ape = np.abs(np.exp(p - yy) - 1)
    return dict(R2=1 - ((yy - p) ** 2).sum() / ((yy - yy.mean()) ** 2).sum(), MdAPE=np.median(ape) * 100,
                PPE10=(ape <= .10).mean() * 100, PPE20=(ape <= .20).mean() * 100)
cl, uni = pd.factorize(unit); K = len(uni)
Wt = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)
Wr = Wt[:, cl]                                       # 1000 × n: trọng số từng tin
def boot(p):
    ape = np.abs(np.exp(p - y) - 1); r2 = (y - p) ** 2
    N = Wr.sum(1); my = (Wr @ y) / N
    sst = Wr @ (y ** 2) - N * my ** 2
    o = np.argsort(ape); cs = np.cumsum(Wr[:, o], 1)
    med = ape[o][(cs >= cs[:, -1:] / 2).argmax(1)]
    return dict(R2=1 - (Wr @ r2) / sst, MdAPE=med * 100, PPE10=(Wr @ (ape <= .1)) / N * 100, PPE20=(Wr @ (ape <= .2)) / N * 100)
BT = {k: boot(p) for k, p in pred.items()}
M = pd.DataFrame([{"mo_hinh": k, **chi_so(y, p), "R2_lo": np.percentile(BT[k]["R2"], 2.5), "R2_hi": np.percentile(BT[k]["R2"], 97.5)} for k, p in pred.items()])
M.to_csv("results/kaggle/kg6_mo_hinh.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
def hieu(a, c, ten):
    row = {"phep": ten, "so_sanh": f"{a} − {c}"}
    for m in ["R2", "MdAPE", "PPE10", "PPE20"]:
        dd = BT[a][m] - BT[c][m]
        row |= {f"d{m}": chi_so(y, pred[a])[m] - chi_so(y, pred[c])[m], f"d{m}_lo": np.percentile(dd, 2.5), f"d{m}_hi": np.percentile(dd, 97.5)}
    return row

# ---------- K6 trước (luật NK6: ngoài ±0,005 → dừng, chưa đọc K2–K5) ----------
K6 = pd.DataFrame([hieu("(B,E_xáo)", "(B,U)", "K6"), hieu("(B+D,E_xáo)", "(B+D,U)", "K6")])
print("\nK6 (phép giả):"); print(K6[["so_sanh", "dR2", "dR2_lo", "dR2_hi"]].round(4).to_string(index=False))
K6.to_csv("results/kaggle/kg6_k6.csv", index=False, encoding="utf-8-sig")
if (K6.dR2.abs() > 0.005).any():
    print("\nK6 KHÔNG ĐẠT (|ΔR²| > 0,005): nghi đường ống có lỗi. DỪNG theo luật NK6; không in K1–K5, R² từng mô hình.")
    sys.exit(0)
print("K6 đạt (|ΔR²| ≤ 0,005 ở cả hai họ).")
print("\nTừng mô hình (phần CV, đơn vị chưa thấy):"); print(M.round(4).to_string(index=False))
H = pd.DataFrame([hieu("(B,U)", "(B,P)", "K1"), hieu("(B,E)", "(B,U)", "K2"), hieu("(B,E)", "(B,E_xáo)", "K2 phụ"),
                  hieu("(B,E+)", "(B,E)", "K3"), hieu("(B,E+)", "(B+D,U)", "K4 phụ"), hieu("(B+D,U)", "(B,U)", "K4 mẫu số"),
                  hieu("(B,E+)", "(B,U)", "K4 tử số"), hieu("(B+D,E+)", "(B+D,U)", "K5"), *K6.to_dict("records")])
num = BT["(B,E+)"]["R2"] - BT["(B,U)"]["R2"]; den = BT["(B+D,U)"]["R2"] - BT["(B,U)"]["R2"]
r_pt = (chi_so(y, pred["(B,E+)"])["R2"] - chi_so(y, pred["(B,U)"])["R2"]) / (chi_so(y, pred["(B+D,U)"])["R2"] - chi_so(y, pred["(B,U)"])["R2"])
print("\nPhép so (Δ = mô hình trước − mô hình sau; MdAPE: âm là tốt):")
print(H.round(4).to_string(index=False))
print(f"K4 tỉ lệ (B,E+) − (B,U) trên (B+D,U) − (B,U): {r_pt:.1%} [KTC bootstrap {np.percentile(num / den, 2.5):.1%}; {np.percentile(num / den, 97.5):.1%}]")
H.to_csv("results/kaggle/kg6_phep_so.csv", index=False, encoding="utf-8-sig")

# ---------- tách G* giữa/trong đơn vị ----------
bcv = pd.DataFrame({"unit_cv": unit, "nhom_don_vi": unit})
PR, PH = phan_ra(bcv, y, {k: pred[k] for k in ["(B,U)", "(B,E)", "(B,E_xáo)", "(B,E+)"]}, base="(B,U)")
print("\nTách G* (phần phương sai ln giá/m²):"); print(PR.round(4).to_string(index=False)); print(PH.round(4).to_string(index=False))
PR2, PH2 = phan_ra(bcv, y, {k: pred[k] for k in ["(B+D,U)", "(B+D,E+)"]}, base="(B+D,U)")
print(PH2.round(4).to_string(index=False))
pd.concat([PH, PH2]).to_csv("results/kaggle/kg6_phan_ra.csv", index=False, encoding="utf-8-sig")
r = PH[PH.so_sanh.str.startswith("(B,E) ")].iloc[0]
tong = r.d_giua + r.d_trong
print(f"K2: phần giảm trong đơn vị = {r.d_trong / tong:.0%} tổng phần giảm (nếu tổng âm)" if tong < 0 else f"K2: tổng phần giảm G* = {tong:+.4f} (không giảm)")

# ---------- luật đọc K2 ----------
k2 = H[H.phep == "K2"].iloc[0]; k2p = H[H.phep == "K2 phụ"].iloc[0]
if k2.dR2_lo > 0 and k2p.dR2_lo > 0:
    print("\nLUẬT K2: KTC của (B,E) − (B,U) và (B,E) − (B,E_xáo) đều > 0 → tọa độ mang thông tin dưới cấp đơn vị.")
elif k2.dR2_lo <= 0 <= k2.dR2_hi:
    print("\nLUẬT K2: KTC của (B,E) − (B,U) chứa 0 → KHÔNG KẾT LUẬN ĐƯỢC.")
else:
    print(f"\nLUẬT K2: trường hợp khác (K2 [{k2.dR2_lo:.4f}; {k2.dR2_hi:.4f}], K2 phụ [{k2p.dR2_lo:.4f}; {k2p.dR2_hi:.4f}]) → báo nguyên trạng.")

# ---------- hồi quy hiệu ứng cố định đơn vị cho Position (mô tả) ----------
import statsmodels.api as sm
print("\nHồi quy hiệu ứng cố định đơn vị: ln(giá/m²) ~ Trong hẻm + ln(diện tích); SE cụm đơn vị (phần CV)")
fe = []
for loai in ["Đất", "Nhà riêng"]:
    m = (b["Property Type"] == loai).values & b.Position.isin(["Đường chính", "Trong hẻm"]).values
    t = pd.DataFrame({"y": y[m], "hem": (b.Position[m] == "Trong hẻm").astype(float).values, "lna": np.log(b.Area[m]).values, "u": unit[m]})
    hai = t.groupby("u").hem.agg(lambda s: s.nunique() == 2)
    dm = t[["y", "hem", "lna"]] - t.groupby("u")[["y", "hem", "lna"]].transform("mean")
    res = sm.OLS(dm.y, dm[["hem", "lna"]]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(t.u)[0]})
    bb, se = res.params.hem, res.bse.hem
    row = dict(loai=loai, n_tin=int(m.sum()), n_don_vi_nhan_dang=int(hai.sum()), n_tin_trong_dv_nhan_dang=int(t.u.isin(hai.index[hai]).sum()),
               chenh_pct=(np.exp(bb) - 1) * 100, lo=(np.exp(bb - 1.96 * se) - 1) * 100, hi=(np.exp(bb + 1.96 * se) - 1) * 100)
    fe.append(row); print(f"  {loai}: Trong hẻm so với Đường chính {row['chenh_pct']:+.1f}% [{row['lo']:+.1f}; {row['hi']:+.1f}], "
                          f"{row['n_don_vi_nhan_dang']} đơn vị nhận dạng ({row['n_tin_trong_dv_nhan_dang']} tin), n = {row['n_tin']:,}")
pd.DataFrame(fe).to_csv("results/kaggle/kg6_hieu_ung_co_dinh.csv", index=False, encoding="utf-8-sig")

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 14})
show = H[H.phep.isin(["K1", "K2", "K2 phụ", "K3", "K4 phụ", "K5", "K6"])].reset_index(drop=True)
lab = [f"{r.phep}\n{r.so_sanh}".replace(" − ", "\n− ") for r in show.itertuples()]
fig, ax = plt.subplots(figsize=(15, 6.5))
xs = np.arange(len(show))
ax.bar(xs, show.dR2, color=["#9aa5b1" if p == "K6" else "#2b6cb0" for p in show.phep], width=.6)
ax.errorbar(xs, show.dR2, yerr=[show.dR2 - show.dR2_lo, show.dR2_hi - show.dR2], fmt="none", ecolor="k", capsize=6, lw=1.5)
ax.axhline(0, color="k", lw=.8); ax.axhspan(-.005, .005, color="#f6e05e", alpha=.25, label="±0,005 (ngưỡng phép giả K6)")
ax.set_xticks(xs, lab, fontsize=10.5); ax.set_ylabel("Chênh lệch R² (KTC 95%)")
ax.set_title("TP. HCM, đơn vị chưa thấy: R² tăng thêm khi đổi cấp vị trí")
ax.legend(loc="upper right"); ax.grid(axis="y", alpha=.3)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:+.3f}".replace(".", ",")))
fig.tight_layout(); fig.savefig("figures/fig_kg_k_dr2.png", dpi=200)
P2 = PH[PH.so_sanh.str.match(r"^\(B,(E|E_xáo|E\+)\) ")].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(11, 6))
xs = np.arange(len(P2)); w = .36
for j, (c, nm, colr) in enumerate([("d_giua", "Giữa các đơn vị", "#2b6cb0"), ("d_trong", "Trong đơn vị", "#dd6b20")]):
    ax.bar(xs + (j - .5) * w, P2[c], w, label=nm, color=colr)
    ax.errorbar(xs + (j - .5) * w, P2[c], yerr=[P2[c] - P2[c + "_lo"], P2[c + "_hi"] - P2[c]], fmt="none", ecolor="k", capsize=5)
ax.axhline(0, color="k", lw=.8)
ax.set_xticks(xs, [s.replace("(B,U)", "(B,U)\n") for s in P2.so_sanh])
ax.set_ylabel("Thay đổi phần sai số\n(tỉ lệ phương sai ln giá/m²; âm là tốt)")
ax.set_title("K2: phần sai số giảm nằm giữa hay trong đơn vị (so với (B,U))")
ax.legend(); ax.grid(axis="y", alpha=.3)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:+.4f}".replace(".", ",")))
fig.tight_layout(); fig.savefig("figures/fig_kg_k2_phan_ra.png", dpi=200)
print(f"\nĐã lưu hình. Tổng thời gian {time.time() - t0:.0f} s")

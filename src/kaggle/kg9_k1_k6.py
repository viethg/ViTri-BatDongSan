# Phiên ba (NK8): mở kg6_mo_hinh.csv và OOF đã lưu (NK6, seed 42); K1–K6 theo luật NK8 (K2 chính = E so với E_xáo, hai họ),
# K2 trên tập con đơn vị ≥ 2 tin, tách G*, hồi quy hiệu ứng cố định cho Position, hình. Không chạy lại mô hình.
# Chạy: python src/kaggle/kg9_k1_k6.py → results/kaggle/kg9_*.csv, figures/fig_kg_k_dr2.png, figures/fig_kg_k2_phan_ra.png
import sys
sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, statsmodels.api as sm
from kg_lib import load_scope
from w6_phan_ra import phan_ra
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
pd.set_option("display.width", 250)

M0 = pd.read_csv("results/kaggle/kg6_mo_hinh.csv")
print("kg6_mo_hinh.csv (R² từng mô hình, phần CV, đơn vị chưa thấy, seed 42):"); print(M0.round(4).to_string(index=False))
O = pd.read_parquet("data/interim/kaggle/kg6_oof.parquet")
d = load_scope(); v = pd.read_parquet("data/interim/kaggle/kg3_vi_tri.parquet")
assert (v.listing_id.values == d.listing_id.values).all()
d["unit"], d["tap"] = v.unit.values, v.tap.values
b = d[d.tap == "cv"].reset_index(drop=True)
assert (b.listing_id.values == O.listing_id.values).all() and np.allclose(O.y, np.log(b.Price / b.Area))
y = O.y.values; unit = O.unit.values
MODELS = [c for c in O.columns if c.startswith("(")]
n_u = pd.Series(unit).map(pd.Series(unit).value_counts()).values
print(f"\nPhần CV {len(O):,} tin, {pd.Series(unit).nunique():,} đơn vị; tập con đơn vị ≥ 2 tin: {(n_u >= 2).sum():,} tin, {pd.Series(unit[n_u >= 2]).nunique():,} đơn vị")


def chi_so(yy, p):
    ape = np.abs(np.exp(p - yy) - 1)
    return dict(R2=1 - ((yy - p) ** 2).sum() / ((yy - yy.mean()) ** 2).sum(), MdAPE=np.median(ape) * 100,
                PPE10=(ape <= .10).mean() * 100, PPE20=(ape <= .20).mean() * 100)


def bo(mask):
    yy = y[mask]; cl, uni = pd.factorize(unit[mask]); K = len(uni)
    Wr = np.random.default_rng(42).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, cl]
    N = Wr.sum(1); sst = Wr @ yy ** 2 - (Wr @ yy) ** 2 / N
    def boot(p):
        ape = np.abs(np.exp(p - yy) - 1); o = np.argsort(ape); cs = np.cumsum(Wr[:, o], 1)
        return dict(R2=1 - Wr @ ((yy - p) ** 2) / sst, MdAPE=ape[o][(cs >= cs[:, -1:] / 2).argmax(1)] * 100,
                    PPE10=Wr @ (ape <= .1) / N * 100, PPE20=Wr @ (ape <= .2) / N * 100)
    BT = {k: boot(O[k].values[mask]) for k in MODELS}
    def hieu(a, c, ten):
        r = {"phep": ten, "so_sanh": f"{a} − {c}"}
        for m in ["R2", "MdAPE", "PPE10", "PPE20"]:
            dd = BT[a][m] - BT[c][m]
            r |= {f"d{m}": chi_so(yy, O[a].values[mask])[m] - chi_so(yy, O[c].values[mask])[m], f"d{m}_lo": np.percentile(dd, 2.5), f"d{m}_hi": np.percentile(dd, 97.5)}
        return r
    return BT, hieu


ALL = np.ones(len(O), bool)
BT, hieu = bo(ALL)
M = pd.DataFrame([{"mo_hinh": k, **chi_so(y, O[k].values), "R2_lo": np.percentile(BT[k]["R2"], 2.5), "R2_hi": np.percentile(BT[k]["R2"], 97.5)} for k in MODELS])
assert np.allclose(M.R2.values, M0.set_index("mo_hinh").loc[M.mo_hinh, "R2"].values), "OOF không khớp kg6_mo_hinh.csv"
print("\nTừng mô hình (R², MdAPE %, PPE10 %, PPE20 %):"); print(M.round(4).to_string(index=False))
M.to_csv("results/kaggle/kg9_mo_hinh.csv", index=False, encoding="utf-8-sig")
H = pd.DataFrame([hieu("(B,U)", "(B,P)", "K1 (đọc thận trọng)"),
                  hieu("(B,E)", "(B,E_xáo)", "K2 chính, họ B"), hieu("(B+D,E)", "(B+D,E_xáo)", "K2 chính, họ B+D"),
                  hieu("(B,E)", "(B,U)", "K2 phụ"),
                  hieu("(B,E+)", "(B,E)", "K3"), hieu("(B,E+)", "(B+D,U)", "K4 phụ"), hieu("(B,E+)", "(B,U)", "K4 tử số"),
                  hieu("(B+D,U)", "(B,U)", "K4 mẫu số"),
                  hieu("(B+D,E+)", "(B+D,U)", "K5 (đọc thận trọng)"), hieu("(B+D,E+)", "(B+D,E_xáo)", "K5 phụ"),
                  hieu("(B,E_xáo)", "(B,U)", "K6 họ B"), hieu("(B+D,E_xáo)", "(B+D,U)", "K6 họ B+D")])
num = BT["(B,E+)"]["R2"] - BT["(B,U)"]["R2"]; den = BT["(B+D,U)"]["R2"] - BT["(B,U)"]["R2"]
r2 = lambda k: chi_so(y, O[k].values)["R2"]
rp = (r2("(B,E+)") - r2("(B,U)")) / (r2("(B+D,U)") - r2("(B,U)"))
print("\nPhép so (Δ = trước − sau; MdAPE âm là tốt, PPE dương là tốt):")
print(H.round(4).to_string(index=False))
print(f"K4 tỉ lệ [(B,E+) − (B,U)] / [(B+D,U) − (B,U)] = {rp:.1%} [KTC {np.percentile(num / den, 2.5):.1%}; {np.percentile(num / den, 97.5):.1%}]")

# K2 trên tập con đơn vị ≥ 2 tin
m2 = n_u >= 2
_, hieu2 = bo(m2)
H2 = pd.DataFrame([hieu2("(B,E)", "(B,E_xáo)", "K2 chính, họ B, đơn vị ≥ 2 tin"), hieu2("(B+D,E)", "(B+D,E_xáo)", "K2 chính, họ B+D, đơn vị ≥ 2 tin"),
                   hieu2("(B,E)", "(B,U)", "K2 phụ, đơn vị ≥ 2 tin")])
print("\nK2 trên tập con đơn vị ≥ 2 tin:"); print(H2.round(4).to_string(index=False))
pd.concat([H, H2]).to_csv("results/kaggle/kg9_phep_so.csv", index=False, encoding="utf-8-sig")

# luật đọc K2 (NK8)
for ten in ["K2 chính, họ B", "K2 chính, họ B+D"]:
    r = H[H.phep == ten].iloc[0]
    kq = "tọa độ mang thông tin dưới cấp đơn vị" if r.dR2_lo > 0 else ("KHÔNG KẾT LUẬN ĐƯỢC" if r.dR2_lo <= 0 <= r.dR2_hi else "KTC < 0 (E kém hơn E_xáo)")
    print(f"LUẬT K2 (NK8), {ten}: ΔR² {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] → {kq}")

# tách G*
bcv = pd.DataFrame({"unit_cv": unit, "nhom_don_vi": unit})
_, PB = phan_ra(bcv, y, {k: O[k].values for k in ["(B,E_xáo)", "(B,E)", "(B,E+)"]}, base="(B,E_xáo)")
_, PU = phan_ra(bcv, y, {k: O[k].values for k in ["(B,U)", "(B,E)", "(B,E_xáo)"]}, base="(B,U)")
_, PD = phan_ra(bcv, y, {k: O[k].values for k in ["(B+D,E_xáo)", "(B+D,E)"]}, base="(B+D,E_xáo)")
PR = pd.concat([PB, PU, PD]).reset_index(drop=True)
print("\nTách G* (thay đổi phần sai số, tỉ lệ phương sai ln giá/m²; âm là giảm):"); print(PR.round(4).to_string(index=False))
for r in PR.itertuples():
    t = r.d_giua + r.d_trong
    if t < 0:
        print(f"  {r.so_sanh}: tổng {t:+.4f}; phần trong đơn vị {r.d_trong / t:.0%} tổng phần giảm")
PR.to_csv("results/kaggle/kg9_phan_ra.csv", index=False, encoding="utf-8-sig")

# hồi quy hiệu ứng cố định đơn vị cho Position (phần CV)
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
    fe.append(row)
    print(f"  {loai}: Trong hẻm so với Đường chính {row['chenh_pct']:+.1f}% [{row['lo']:+.1f}; {row['hi']:+.1f}], "
          f"{row['n_don_vi_nhan_dang']} đơn vị nhận dạng ({row['n_tin_trong_dv_nhan_dang']} tin), n = {row['n_tin']:,}")
pd.DataFrame(fe).to_csv("results/kaggle/kg9_hieu_ung_co_dinh.csv", index=False, encoding="utf-8-sig")

# ---------- hình ----------
plt.rcParams.update({"font.size": 14})
fmt = lambda k: matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:+.{k}f}".replace(".", ","))
show = H[H.phep.isin(["K1 (đọc thận trọng)", "K2 chính, họ B", "K2 chính, họ B+D", "K2 phụ", "K3", "K4 phụ", "K5 (đọc thận trọng)", "K5 phụ", "K6 họ B", "K6 họ B+D"])].reset_index(drop=True)
nhan = {"K1 (đọc thận trọng)": "K1*", "K5 (đọc thận trọng)": "K5*"}
lab = [f"{nhan.get(r.phep, r.phep).replace(', họ ', '\nhọ ')}\n{r.so_sanh.replace(' − ', ' −\n')}" for r in show.itertuples()]
fig, ax = plt.subplots(figsize=(18, 7.5)); xs = np.arange(len(show))
mau = ["#2b6cb0" if p.startswith("K2 chính") else "#9aa5b1" if p.startswith("K6") else "#718096" for p in show.phep]
ax.bar(xs, show.dR2, color=mau, width=.6)
ax.errorbar(xs, show.dR2, yerr=[show.dR2 - show.dR2_lo, show.dR2_hi - show.dR2], fmt="none", ecolor="k", capsize=6, lw=1.5)
ax.axhline(0, color="k", lw=.8); ax.axhspan(-.005, .005, color="#f6e05e", alpha=.25, label="±0,005 (ngưỡng phép giả K6)")
ax.set_xticks(xs, lab, fontsize=10); ax.set_ylabel("Chênh lệch R² (KTC 95%)"); ax.yaxis.set_major_formatter(fmt(3))
ax.set_title("TP. HCM, đơn vị chưa thấy: R² tăng thêm theo từng phép so (xanh đậm: K2 chính; * so với U, đọc thận trọng)")
ax.legend(loc="upper left"); ax.grid(axis="y", alpha=.3)
fig.tight_layout(); fig.savefig("figures/fig_kg_k_dr2.png", dpi=200)
P2 = PR[PR.so_sanh.isin(["(B,E) − (B,E_xáo)", "(B+D,E) − (B+D,E_xáo)", "(B,E) − (B,U)", "(B,E_xáo) − (B,U)"])].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(13, 6.5)); xs = np.arange(len(P2)); w = .36
for j, (c, nm, colr) in enumerate([("d_giua", "Giữa các đơn vị", "#2b6cb0"), ("d_trong", "Trong đơn vị", "#dd6b20")]):
    ax.bar(xs + (j - .5) * w, P2[c], w, label=nm, color=colr)
    ax.errorbar(xs + (j - .5) * w, P2[c], yerr=[P2[c] - P2[c + "_lo"], P2[c + "_hi"] - P2[c]], fmt="none", ecolor="k", capsize=5)
ax.axhline(0, color="k", lw=.8); ax.set_xticks(xs, [s.replace(" − ", "\n− ") for s in P2.so_sanh])
ax.set_ylabel("Thay đổi phần sai số\n(tỉ lệ phương sai ln giá/m²; âm là giảm)"); ax.yaxis.set_major_formatter(fmt(4))
ax.set_title("K2: phần sai số giảm nằm giữa hay trong đơn vị"); ax.legend(); ax.grid(axis="y", alpha=.3)
fig.tight_layout(); fig.savefig("figures/fig_kg_k2_phan_ra.png", dpi=200)
print("Đã lưu figures/fig_kg_k_dr2.png, figures/fig_kg_k2_phan_ra.png")

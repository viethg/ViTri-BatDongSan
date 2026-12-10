# geo_q tổng hợp: results/geo/q_bang.csv (Q1 theo phạm vi/vùng), hình fig_geo_q_tinh.png, fig_geo_q_pipeline.png.
# Cột CV trên hình pipeline: U, E+, E++ cùng fold seed 44 (mô tả; seed 42 đã dùng để sàng, seed 43 để chọn).
# Không đọc lại tập kiểm tra cuối (chỉ đọc kết quả Q3 đã ghi).
import sys, os, json, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.model_selection import GroupKFold
from q_lib import Log, GOC_DL
import q_mo_hinh as M
from q_f import NguCanh, f_dac_trung

log = Log("results/geo/q9_log.txt")
t0 = time.time()
log(f"\n===== q9 tổng hợp {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
plt.rcParams.update({"font.size": 15})
fmt = lambda v, k=1: f"{v:.{k}f}".replace(".", ",")
ngan = lambda s: s.replace("Thành phố ", "").replace("Tỉnh ", "").replace("Hồ Chí Minh", "TP. HCM cũ")

# ---------- bảng Q1 ----------
H = pd.read_csv("results/geo/q1_hieu.csv", encoding="utf-8-sig")
Mt = pd.read_csv("results/geo/q1_mo_hinh.csv", encoding="utf-8-sig")
c = ["pham_vi", "n", "n_don_vi", "phep", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "dR2_lo", "dR2_hi", "dPPE10", "dPPE10_lo", "dPPE10_hi"]
B = H[H.phep.isin(["(B,E+) − (B,U)", "(B,E+) − (B,E_xáo)", "(B+D,E+) − (B+D,U)", "(B+D,E+) − (B+D,E_xáo)"])][c]
mm = Mt.pivot_table(index="pham_vi", columns="mo_hinh", values="MdAPE")
B = B.merge(mm[["(B,U)", "(B,E+)", "(B+D,U)", "(B+D,E+)"]].add_prefix("MdAPE_").reset_index(), on="pham_vi", how="left")
B.to_csv("results/geo/q_bang.csv", index=False, encoding="utf-8-sig")
log(f"q_bang.csv: {len(B)} dòng")

# ---------- hình theo tỉnh ----------
g = H[H.phep == "(B,E+) − (B,U)"].copy()
dau = ["Gộp", "TP. HCM cũ", "Ngoài TP. HCM cũ"]
v = g[~g.pham_vi.isin(dau) & (g.n >= 300) & (g.pham_vi != "Thành phố Hồ Chí Minh")].sort_values("dMdAPE")
nho = g[~g.pham_vi.isin(dau) & (g.n < 300)]
G = pd.concat([g.set_index("pham_vi").loc[dau].reset_index(), v])
fig, ax = plt.subplots(figsize=(12, 0.62 * len(G) + 2))
ys = np.arange(len(G))[::-1]
mau = ["#1f4e79" if p in dau else "#2b8cbe" for p in G.pham_vi]
ax.errorbar(G.dMdAPE, ys, xerr=[G.dMdAPE - G.dMdAPE_lo, G.dMdAPE_hi - G.dMdAPE], fmt="none", ecolor="#555", capsize=4, lw=1.4)
ax.scatter(G.dMdAPE, ys, c=mau, s=90, zorder=3)
ax.axvline(0, color="k", lw=1)
ax.set_yticks(ys, [f"{ngan(p)} ({int(n):,} tin)".replace(",", ".") for p, n in zip(G.pham_vi, G.n)])
ax.set_xlabel("Thay đổi MdAPE (điểm %, KTC 95%) — âm là sai số giảm")
ax.set_title("Thêm tọa độ căn + OSM tại căn + vi mô hẻm so với chỉ vị trí cấp đơn vị\n(kiểm định chéo, đơn vị chưa thấy, họ cơ bản)", fontsize=15)
ax.grid(axis="x", alpha=.3)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: fmt(x, 0)))
if len(nho):
    fig.text(0.01, 0.005, f"Không vẽ {len(nho)} vùng < 300 tin: " + ", ".join(ngan(p) for p in nho.pham_vi), fontsize=11)
fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig("figures/fig_geo_q_tinh.png", dpi=200); plt.close(fig)
log("Đã vẽ figures/fig_geo_q_tinh.png")

# ---------- CV seed 44: U, E+, E++ (mô tả) ----------
EPP = json.load(open("results/geo/q_epp.json", encoding="utf-8"))
f44 = GOC_DL + "q9_oof_s44.parquet"
if os.path.exists(f44):
    P44 = pd.read_parquet(f44)
else:
    b = M.nap(); X, y = M.khung(b)
    O = {k: M.nap_dt(b, f"q1_osm_{k}.parquet") for k in ["U", "E"]}; V = M.nap_dt(b, "q1_vimo_E.parquet")
    OSMC = [c for c in O["E"].columns if c != "listing_id"]
    LEV = {"U": ["vung"] + M.gan(X, O["U"], "U", OSMC)}
    LEV["E+"] = ["vung"] + M.gan(X, O["E"], "E", OSMC) + M.gan(X, V, "E", M.VIMO)
    st_c = [c for c in EPP["cot"] if not c.startswith("F")]
    fc = sorted({c.split("__")[0] for c in EPP["cot"] if c.startswith("F")})
    for nh in sorted({c[0] for c in st_c}):
        F = M.nap_dt(b, f"q2_{nh}.parquet")
        for cc in [c for c in st_c if c[0] == nh]:
            X[cc] = pd.Categorical(F[cc].astype(str)) if not pd.api.types.is_numeric_dtype(F[cc]) else F[cc].values
    LEV["E++"] = LEV["E+"] + st_c
    FOLDS, TE = M.chia(b, y, 44)
    UC = pd.factorize(b.unit)[0]; CTX = NguCanh(b[["X", "Y"]].values, UC, (b["Property Type"] == "Đất").values)
    def them(k, tr, te):
        resB = None
        if "F5" in fc:
            resB = np.full(len(tr), np.nan); etr = TE[k][0]; base = M.BASE["B"] + LEV["E+"]
            for a, c_ in GroupKFold(5, shuffle=True, random_state=44).split(tr, groups=UC[tr]):
                resB[c_] = y[tr[c_]] - M.fit_pred(X.iloc[tr[a]][base].assign(te_phuong=etr[a]), y[tr[a]],
                                                   X.iloc[tr[c_]][base].assign(te_phuong=etr[c_]))
        return f_dac_trung(CTX, tr, tr, y[tr], set(fc), resB), f_dac_trung(CTX, te, tr, y[tr], set(fc), resB)
    P44 = pd.DataFrame({"listing_id": b.listing_id, "unit": b.unit, "y": y})
    for lev in ["U", "E+", "E++"]:
        P44[f"(B,{lev})"] = M.oof(X, y, M.BASE["B"] + LEV[lev], FOLDS, TE, them if (lev == "E++" and fc) else None)
    P44.to_parquet(f44)
cv = {k: M.chi_so(P44.y.values, P44[f"(B,{k})"].values) for k in ["U", "E+", "E++"]}
log("CV seed 44 (mô tả): " + ", ".join(f"{k} MdAPE {v['MdAPE']:.2f}" for k, v in cv.items()))

# ---------- hình pipeline ----------
kt = None
if os.path.exists("results/geo/q3_mo_hinh.csv"):
    R = pd.read_csv("results/geo/q3_mo_hinh.csv", encoding="utf-8-sig")
    R = R[R.pham_vi == "Gộp"].set_index("mo_hinh")
    kt = {k: R.loc[f"(B,{k})"] for k in ["U", "E+", "E++"]}
fig, axes = plt.subplots(1, 2, figsize=(14, 6.5), sharey=True)
TEN = {"U": "Chỉ vị trí\ncấp đơn vị (U)", "E+": "Tọa độ căn + OSM\n+ vi mô hẻm (E+)", "E++": "E+ + nhóm khai phá\nđạt luật (E++)"}
MAU = {"U": "#9aa5b1", "E+": "#2b8cbe", "E++": "#1f4e79"}
for ax, (ten, dd) in zip(axes, [("Kiểm định chéo (phần phát triển,\nfold seed 44)", cv), ("Tập kiểm tra cuối mới\n(chấm một lần)", kt)]):
    if dd is None:
        ax.text(.5, .5, "chưa chấm", ha="center", transform=ax.transAxes); ax.set_title(ten); continue
    ks = ["U", "E+", "E++"] if EPP["nhom_dat"] else ["U", "E+"]
    xs = np.arange(len(ks))
    vals = [dd[k]["MdAPE"] for k in ks]
    ax.bar(xs, vals, color=[MAU[k] for k in ks], width=.6)
    for x_, v_ in zip(xs, vals):
        ax.text(x_, v_ + .3, fmt(v_) + "%", ha="center", fontsize=15, fontweight="bold")
    ax.set_xticks(xs, [TEN[k] for k in ks], fontsize=13); ax.set_title(ten, fontsize=15); ax.grid(axis="y", alpha=.3)
axes[0].set_ylabel("MdAPE (%) — thấp là tốt")
fig.suptitle("Pipeline vị trí cấp căn, 18 vùng (họ cơ bản)" + ("" if EPP["nhom_dat"] else "; không nhóm khai phá nào đạt luật → E++ = E+"),
             fontsize=16)
fig.tight_layout(); fig.savefig("figures/fig_geo_q_pipeline.png", dpi=200); plt.close(fig)
log(f"Đã vẽ figures/fig_geo_q_pipeline.png ({time.time() - t0:.0f} s)")

# geo_c tổng hợp: bảng theo R (trung bình 3 lần rút, min–max), Δ so với (·,E_xáo) và (·,U), phần mức tăng còn lại,
# KTC bootstrap 1.000 lần theo đơn vị (R = 0, 25, 50, 100), C2 tách MdAPE theo Position, hình fig_geo_c1_nhieu_toa_do.png.
# Chạy: python src/geo/c2_tong_hop.py (sau c0_chay.py; dùng phần đã có, thiếu (R, seed) nào thì ghi rõ).
import sys, os, re, glob
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
from c_lib import nap_cv, chi_so, SEED

OO = "results/geo/c_oof/"
g = pd.read_parquet(OO + "goc.parquet")
y, unit = g.y.values, g.unit.values
P = {}                                              # (R, seed) → DataFrame dự đoán
for f in sorted(glob.glob(OO + "R*_s*.parquet")):
    R, s = map(int, re.findall(r"R(\d+)_s(\d+)", f)[0])
    o = pd.read_parquet(f); assert (o.listing_id.values == g.listing_id.values).all(); P[(R, s)] = o
RS = sorted({R for R, _ in P}); assert 0 in RS, "thiếu R = 0"
print(f"Có {len(P)} lần (R, seed): " + ", ".join(f"R{R}:{sum(1 for r, _ in P if r == R)}" for R in RS))

# ---------- bootstrap theo đơn vị (như kg6) ----------
cl, uni = pd.factorize(unit); K = len(uni)
Wr = np.random.default_rng(SEED).multinomial(K, np.ones(K) / K, size=1000).astype(float)[:, cl]
N = Wr.sum(1); my = (Wr @ y) / N; sst = Wr @ (y ** 2) - N * my ** 2
def boot(p):
    ape = np.abs(np.exp(p - y) - 1)
    o = np.argsort(ape); cs = np.cumsum(Wr[:, o], 1)
    return dict(R2=1 - (Wr @ ((y - p) ** 2)) / sst, MdAPE=ape[o][(cs >= cs[:, -1:] / 2).argmax(1)] * 100)
CI_R = [0, 25, 50, 100]
pct = lambda a: (np.percentile(a, 2.5), np.percentile(a, 97.5))

rows = []
for fam in ["B", "B+D"]:
    mx, mu = chi_so(y, g[f"({fam},E_xáo)"].values), chi_so(y, g[f"({fam},U)"].values)
    bx, bu = boot(g[f"({fam},E_xáo)"].values), boot(g[f"({fam},U)"].values)
    m0 = {lev: chi_so(y, P[(0, 42)][f"({fam},{lev})"].values) for lev in ["E", "E+"]}
    b0 = boot(P[(0, 42)][f"({fam},E+)"].values)
    for R in RS:
        ss = sorted(s for r, s in P if r == R)
        M = {lev: pd.DataFrame([chi_so(y, P[(R, s)][f"({fam},{lev})"].values) for s in ss]) for lev in ["E", "E+"]}
        row = dict(ho=fam, R_m=R, n_lan=len(ss), R2_xao=mx["R2"], R2_U=mu["R2"], MdAPE_xao=mx["MdAPE"], MdAPE_U=mu["MdAPE"])
        for lev in ["E", "E+"]:
            for m in ["R2", "MdAPE"]:
                v = M[lev][m]; row |= {f"{m}_{lev}": v.mean(), f"{m}_{lev}_min": v.min(), f"{m}_{lev}_max": v.max()}
        for lev in ["E", "E+"]:
            row |= {f"dR2_{lev}_vs_xao": row[f"R2_{lev}"] - mx["R2"], f"dR2_{lev}_vs_U": row[f"R2_{lev}"] - mu["R2"],
                    f"dMdAPE_{lev}_vs_xao": row[f"MdAPE_{lev}"] - mx["MdAPE"], f"dMdAPE_{lev}_vs_U": row[f"MdAPE_{lev}"] - mu["MdAPE"]}
        den = m0["E+"]["R2"] - mx["R2"]; den_m = m0["E+"]["MdAPE"] - mx["MdAPE"]
        cl_ = (M["E+"]["R2"] - mx["R2"]) / den * 100
        row |= {"con_lai_R2_pct": cl_.mean(), "con_lai_R2_min": cl_.min(), "con_lai_R2_max": cl_.max(),
                "con_lai_MdAPE_pct": ((M["E+"]["MdAPE"] - mx["MdAPE"]) / den_m * 100).mean(),
                "con_lai_E_R2_pct": ((M["E"]["R2"].mean() - mx["R2"]) / (m0["E"]["R2"] - mx["R2"]) * 100),
                "dR2_vimo_EplusR_tru_ER": row["R2_E+"] - row["R2_E"],
                "con_lai_vimo_pct": (row["R2_E+"] - row["R2_E"]) / (m0["E+"]["R2"] - m0["E"]["R2"]) * 100}
        if R in CI_R:
            BB = [boot(P[(R, s)][f"({fam},E+)"].values) for s in ss]
            r2b = np.mean([b["R2"] for b in BB], 0); mdb = np.mean([b["MdAPE"] for b in BB], 0)
            row |= dict(zip(["dR2_Ep_xao_lo", "dR2_Ep_xao_hi"], pct(r2b - bx["R2"])))
            row |= dict(zip(["dMdAPE_Ep_xao_lo", "dMdAPE_Ep_xao_hi"], pct(mdb - bx["MdAPE"])))
            row |= dict(zip(["dR2_Ep_U_lo", "dR2_Ep_U_hi"], pct(r2b - bu["R2"])))
            if R > 0:
                row |= dict(zip(["con_lai_R2_lo", "con_lai_R2_hi"], pct((r2b - bx["R2"]) / (b0["R2"] - bx["R2"]) * 100)))
                row |= dict(zip(["dR2_Ep_R_tru_0_lo", "dR2_Ep_R_tru_0_hi"], pct(r2b - b0["R2"])))
        rows.append(row)
T = pd.DataFrame(rows)
os.makedirs("results/geo", exist_ok=True)
T.to_csv("results/geo/c_bang_theo_R.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print("\nMốc: " + "; ".join(f"{f}: R² E_xáo {T[T.ho == f].R2_xao.iloc[0]:.4f}, U {T[T.ho == f].R2_U.iloc[0]:.4f}, "
                             f"MdAPE E_xáo {T[T.ho == f].MdAPE_xao.iloc[0]:.2f}, U {T[T.ho == f].MdAPE_U.iloc[0]:.2f}" for f in ["B", "B+D"]))
print("\nBảng theo R (trung bình các lần rút):")
print(T[["ho", "R_m", "n_lan", "R2_E", "R2_E+", "R2_E+_min", "R2_E+_max", "MdAPE_E", "MdAPE_E+", "dR2_E+_vs_xao", "dR2_E+_vs_U",
         "dMdAPE_E+_vs_xao", "con_lai_R2_pct", "con_lai_R2_min", "con_lai_R2_max", "con_lai_MdAPE_pct", "con_lai_E_R2_pct", "dR2_vimo_EplusR_tru_ER", "con_lai_vimo_pct"]].round(4).to_string(index=False))
ci = [c for c in T.columns if c.endswith("_lo") or c.endswith("_hi")]
print("\nKTC 95% bootstrap theo đơn vị (R = 0, 25, 50, 100):")
print(T[T.R_m.isin(CI_R)][["ho", "R_m"] + ci].round(4).to_string(index=False))

# ---------- C2: MdAPE theo Position ----------
b = nap_cv(); assert (b.listing_id.values == g.listing_id.values).all()
pos = b.Position.fillna("không khai").values
ape = lambda p: np.abs(np.exp(p - y) - 1) * 100
c2 = []
for fam in ["B", "B+D"]:
    for nh in ["Đường chính", "Trong hẻm", "không khai"]:
        m = pos == nh
        row = dict(ho=fam, Position=nh, n_tin=int(m.sum()), MdAPE_xao=np.median(ape(g[f"({fam},E_xáo)"].values)[m]),
                   MdAPE_U=np.median(ape(g[f"({fam},U)"].values)[m]))
        for R in RS:
            v = [np.median(ape(P[(R, s)][f"({fam},E+)"].values)[m]) for s in sorted(s for r, s in P if r == R)]
            row[f"E+_R{R}"] = np.mean(v)
        c2.append(row)
C2 = pd.DataFrame(c2)
C2.to_csv("results/geo/c_c2_theo_position.csv", index=False, encoding="utf-8-sig")
print("\nC2: MdAPE (%) của (·,E+_R) theo Position (trung bình các lần rút; chỉ báo số):")
print(C2.round(2).to_string(index=False))

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 13})
fig, ax = plt.subplots(figsize=(10, 6))
UOC = {10: (85, 100), 25: (60, 90), 50: (30, 70), 100: (5, 40), 200: (0, 15), 500: (0, 15)}     # decision_log điểm 445
for i, (R, (lo, hi)) in enumerate(UOC.items()):
    ax.fill_between([R / 1.12, R * 1.12], lo, hi, color="#cbd2d9", alpha=.6, lw=0, label="Ước đoán ghi trước" if i == 0 else None)
MAU = {"B": "#2b6cb0", "B+D": "#dd6b20"}; TEN = {"B": "Họ B (không cột tự khai)", "B+D": "Họ B+D (có 3 cột vị trí tự khai)"}
for j, fam in enumerate(["B", "B+D"]):
    t = T[(T.ho == fam) & (T.R_m > 0)]
    xs = t.R_m.values * (1 + (j - .5) * .06)
    ax.errorbar(xs, t.con_lai_R2_pct, yerr=[t.con_lai_R2_pct - t.con_lai_R2_min, t.con_lai_R2_max - t.con_lai_R2_pct],
                color=MAU[fam], lw=2, marker="o", ms=8, capsize=4, label=TEN[fam] + "; vạch: min–max 3 lần rút")
ax.axhline(100, color="#52606d", ls="--", lw=1); ax.axhline(0, color="#52606d", ls="--", lw=1)
ax.text(10 / 1.25, 101.5, "100% = tọa độ gốc (R = 0)", fontsize=11, color="#52606d", va="bottom")
ax.text(10 / 1.25, 1.5, "0% = mức của tọa độ xáo trong đơn vị", fontsize=11, color="#52606d", va="bottom")
ax.set_xscale("log"); ax.set_xticks(list(UOC),[str(r) for r in UOC]); ax.minorticks_off()
ax.set_xlim(10 / 1.3, 500 * 1.3)
ax.set_xlabel("Bán kính làm nhiễu tọa độ R (mét, thang log)")
ax.set_ylabel("Phần mức tăng R² còn lại (%)")
ax.set_title("TP. HCM (Kaggle, phần CV): tọa độ sai bao nhiêu mét\nthì mức tăng của tọa độ từng tin + đặc trưng vi mô mất")
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.set_ylim(-5, 110)
ax.grid(axis="y", alpha=.3); ax.legend(loc="center left", fontsize=10.5, framealpha=.95)
fig.tight_layout(); fig.savefig("figures/fig_geo_c1_nhieu_toa_do.png", dpi=200)
print("\nĐã lưu figures/fig_geo_c1_nhieu_toa_do.png, results/geo/c_bang_theo_R.csv, results/geo/c_c2_theo_position.csv")

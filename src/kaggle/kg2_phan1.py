# Phiên ba, Phần 1 (nhật ký NK3): tọa độ có phải của từng căn không. Khoảng cách tới đường có tên / đường lớn theo Position; AUC; Spearman.
# Chạy: python src/kaggle/kg2_phan1.py  → results/kaggle/kg2_phan1.csv, results/kaggle/kg2_khoang_cach.parquet, figures/fig_kg_p1_khoang_cach.png
import sys
sys.path.insert(0, "src/kaggle")
import numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from kg_lib import roads, nearest, load_scope

SEED = 42
d = load_scope()
R = roads()
ten = R[R.co_ten].reset_index(drop=True)
lon = R[R.lon].reset_index(drop=True)
ten_nh = ten[~ten.ten.str.match(r"(?i)^(hẻm|kiệt|ngõ)\b")].reset_index(drop=True)
print(f"Way đường: {len(R):,}; có tên {len(ten):,} ({ten.ten.nunique():,} tên); đường lớn {len(lon):,}; có tên trừ 'Hẻm/Kiệt/Ngõ…' {len(ten_nh):,}")
print("Cấp đường có tên:", ten.highway.value_counts().head(12).to_dict())
XY = d[["X", "Y"]].values
d["kc_ten"], d["idx_ten"] = nearest(XY, ten)
d["kc_lon"], _ = nearest(XY, lon)
d["kc_ten_nh"], _ = nearest(XY, ten_nh)
d["hw_gan"] = ten.highway.values[d.idx_ten]
d[["listing_id", "kc_ten", "idx_ten", "kc_lon", "kc_ten_nh", "hw_gan"]].to_parquet("data/interim/kaggle/kg2_khoang_cach.parquet")

s = d[d.Position.isin(["Đường chính", "Trong hẻm"])].reset_index(drop=True)
print(f"Tin có Position: {len(s):,}", s.Position.value_counts().to_dict())


def auc(score, pos):
    r = rankdata(score); n1 = pos.sum(); n0 = len(pos) - n1
    return (r[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def boot(score, pos, cl=None, B=1000):
    rng = np.random.default_rng(SEED); out = []
    if cl is None:
        for _ in range(B):
            i = rng.integers(0, len(score), len(score)); out.append(auc(score[i], pos[i]))
    else:
        codes, uni = pd.factorize(cl); groups = [np.flatnonzero(codes == k) for k in range(len(uni))]
        for _ in range(B):
            i = np.concatenate([groups[k] for k in rng.integers(0, len(uni), len(uni))]); out.append(auc(score[i], pos[i]))
    return np.percentile(out, [2.5, 97.5])


rows = []
for loai, m in [("Gộp", np.ones(len(s), bool)), ("Đất", (s["Property Type"] == "Đất").values), ("Nhà riêng", (s["Property Type"] == "Nhà riêng").values)]:
    t = s[m]; pos = (t.Position == "Trong hẻm").values
    for bien, ten_bien in [("kc_ten", "đường có tên"), ("kc_lon", "đường lớn"), ("kc_ten_nh", "đường có tên trừ Hẻm/Kiệt/Ngõ")]:
        v = t[bien].values
        a = auc(v, pos); lo, hi = boot(v, pos); clo, chi = boot(v, pos, t.phuong.values)
        row = dict(loai=loai, khoang_cach_toi=ten_bien, n_duong_chinh=int((~pos).sum()), n_trong_hem=int(pos.sum()), AUC=a, AUC_lo=lo, AUC_hi=hi,
                   AUC_lo_cum_phuong=clo, AUC_hi_cum_phuong=chi)
        for g, nm in [(~pos, "dc"), (pos, "th")]:
            q = np.percentile(v[g], [25, 50, 75]); row |= {f"{nm}_p25": q[0], f"{nm}_tv": q[1], f"{nm}_p75": q[2], f"{nm}_duoi2m": (v[g] < 2).mean()}
        rows.append(row)
T = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(T.round(3).to_string(index=False))
T.to_csv("results/kaggle/kg2_phan1.csv", index=False, encoding="utf-8-sig")

h = s[(s.Position == "Trong hẻm") & (s["Alley Width"] > 0)]
for loai, t in [("Gộp", h), ("Đất", h[h["Property Type"] == "Đất"]), ("Nhà riêng", h[h["Property Type"] == "Nhà riêng"])]:
    rho, p = spearmanr(t.kc_ten, t["Alley Width"])
    print(f"Spearman(kc tới đường có tên, Alley Width), Trong hẻm, {loai}: rho = {rho:.3f} (p = {p:.2g}, n = {len(t):,})")
print("Đường gần nhất theo Position (tỉ lệ highway):")
print(pd.crosstab(s.hw_gan, s.Position, normalize="columns").round(3).sort_values("Đường chính", ascending=False).head(8).to_string())
print(f"Mọi tin trong phạm vi (n = {len(d):,}): trung vị kc tới đường có tên {d.kc_ten.median():.1f} m; < 2 m: {(d.kc_ten < 2).mean():.1%}; > 300 m: {(d.kc_ten > 300).mean():.1%}")

g = T[(T.loai == "Gộp") & (T.khoang_cach_toi == "đường có tên")].iloc[0]
A = g.AUC
quyet = "AUC ≥ 0,70: đi tiếp Phần 2" if A >= 0.70 else ("0,60 ≤ AUC < 0,70: dừng, hỏi người dùng" if A >= 0.60 else "AUC < 0,60: dừng hẳn, viết báo cáo ngắn")
print(f"\nQUYẾT ĐỊNH (luật mục 4, AUC gộp = {A:.3f} [{g.AUC_lo:.3f}; {g.AUC_hi:.3f}]): {quyet}")

# ---------- hình ----------
plt.rcParams.update({"font.size": 14})
fig, ax = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
for a, loai in zip(ax, ["Đất", "Nhà riêng"]):
    t = s[s["Property Type"] == loai]
    data = [t.loc[t.Position == p, "kc_ten"].clip(lower=0.5).values for p in ["Đường chính", "Trong hẻm"]]
    a.boxplot(data, widths=0.5, showfliers=False, medianprops=dict(color="#c0392b", lw=2))
    a.set_xticks([1, 2], [f"Đường chính\n(n = {len(data[0]):,})".replace(",", "."), f"Trong hẻm\n(n = {len(data[1]):,})".replace(",", ".")])
    a.set_yscale("log"); a.set_title(loai)
    r = T[(T.loai == loai) & (T.khoang_cach_toi == "đường có tên")].iloc[0]
    a.text(0.5, 0.95, f"AUC = {r.AUC:.2f}".replace(".", ","), transform=a.transAxes, ha="center", va="top")
    a.grid(axis="y", alpha=.3)
ax[0].set_ylabel("Khoảng cách tới đường có tên gần nhất (m, thang log)")
fig.suptitle("Khoảng cách từ tọa độ tin rao tới đường có tên (OSM), theo vị trí người đăng khai")
fig.tight_layout(); fig.savefig("figures/fig_kg_p1_khoang_cach.png", dpi=200)
print("Đã lưu figures/fig_kg_p1_khoang_cach.png")

# Hình tương quan cho báo cáo (10/11/2026). Chỉ đọc dữ liệu hiện có, không chạy lại pipeline.
# Biến: cột GỐC đã làm sạch (khoảng hợp lý) và đã sửa lỗi mất dấu phẩy thập phân (5 tin mặt tiền, 1 tin độ rộng đường,
# xem results_summary.md mục R) — cùng loại dữ liệu với hình Spearman cũ (fig5/fig6), chỉ khác phần đã sửa.
# Đầu ra: figures/fig5b_corr_house.png, figures/fig6b_corr_land.png, figures/fig_corr_gap_examples.png; in hệ số góc và tương quan.
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from scipy.stats import pearsonr, spearmanr

SEED = 42
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
INK, MUTED, GRID = "#1f2937", "#6b7280", "#e5e7eb"
vn = lambda x, k=2: f"{x:.{k}f}".replace(".", ",")
fmt = lambda x: f"{int(x):,}".replace(",", ".")

d = pd.read_parquet("df_scope.parquet", columns=["property_type_name", "area", "price_vnd"])
t = pd.read_parquet("data/interim/tab_features.parquet").sort_values("scope_row").reset_index(drop=True)
# bản tab_features TRƯỚC khi sửa mất dấu phẩy (chép nguyên từ archive/backup_truoc_sua_ngay/, cùng md5), chỉ để biết tin nào đã được sửa
old = pd.read_parquet("archive/w2_archive/tab_features_truoc_sua_dau_phay.parquet").sort_values("scope_row").reset_index(drop=True)
assert (t.id == old.id).all() and len(t) == len(d)
V = pd.DataFrame({"nhom": np.where(d.property_type_name == "Đất", "Đất", "Nhà")})
for c in ["frontage_width", "road_width"]:
    fixed = old[f"{c}_goc"].notna() & t[f"{c}_goc"].isna()          # tin đã sửa mất dấu phẩy → dùng giá trị đã sửa
    V[c] = t[f"{c}_goc"].where(~fixed, t[c])
    print(f"{c}: dùng giá trị đã sửa ở {int(fixed.sum())} tin")
for c in ["floor_count", "bedroom_count", "bathroom_count"]:
    V[c] = t[f"{c}_goc"]
V["ln_area"] = np.log(d.area); V["ln_front"] = np.log(V.frontage_width); V["ln_road"] = np.log(V.road_width)
V["ln_ppm"] = np.log(d.price_vnd / d.area / 1e6)
V["front_sqrt"] = V.frontage_width / np.sqrt(d.area)

LAB = {"ln_area": "ln(diện tích)", "ln_front": "ln(mặt tiền)", "ln_road": "ln(độ rộng đường)", "floor_count": "Số tầng",
       "bedroom_count": "Số phòng ngủ", "bathroom_count": "Số phòng tắm", "ln_ppm": "ln(giá/m²)"}
FE = {"Nhà": ["ln_area", "ln_front", "ln_road", "floor_count", "bedroom_count", "bathroom_count", "ln_ppm"],
      "Đất": ["ln_area", "ln_front", "ln_road", "ln_ppm"]}


def corr_matrix(g, cols):
    k = len(cols); P = np.full((k, k), np.nan); S = P.copy(); N = np.zeros((k, k), int)
    for i in range(k):
        for j in range(k):
            if i == j:
                continue
            x = g[[cols[i], cols[j]]].dropna()
            N[i, j] = len(x)
            P[i, j] = pearsonr(x.iloc[:, 0], x.iloc[:, 1])[0]
            S[i, j] = spearmanr(x.iloc[:, 0], x.iloc[:, 1])[0]
    return P, S, N


def draw(nhom, fname):
    g = V[V.nhom == nhom]; cols = FE[nhom]; k = len(cols)
    P, S, N = corr_matrix(g, cols)
    M = np.where(np.triu(np.ones((k, k), bool), 1), S, P)            # trên đường chéo: Spearman; dưới: Pearson
    size = 9.4 if k > 5 else 6.8
    fig, ax = plt.subplots(figsize=(size + 1.3, size))
    cmap = plt.get_cmap("RdBu").copy(); cmap.set_bad("#f3f4f6")       # xanh = dương, đỏ = âm, trắng = 0
    im = ax.imshow(np.ma.masked_invalid(M), cmap=cmap, vmin=-1, vmax=1)
    for i in range(k):
        for j in range(k):
            if i == j:
                ax.text(j, i, LAB[cols[i]].replace(" (", "\n("), ha="center", va="center", fontsize=8.5, color=MUTED)
                continue
            v = M[i, j]
            ax.text(j, i, f"{vn(v)}\n(n={fmt(N[i, j])})", ha="center", va="center", fontsize=9.5 if k > 5 else 11,
                    color="white" if abs(v) > 0.6 else INK)
    ax.set_xticks(range(k)); ax.set_yticks(range(k))
    ax.set_xticklabels([LAB[c] for c in cols], rotation=35, ha="right", fontsize=10, color=INK)
    ax.set_yticklabels([LAB[c] for c in cols], fontsize=10, color=INK)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, k, 1), minor=True); ax.set_yticks(np.arange(-.5, k, 1), minor=True)
    ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02); cb.set_label("Hệ số tương quan", color=MUTED); cb.ax.tick_params(colors=MUTED)
    ax.set_title(f"Tương quan giữa các đặc trưng — {nhom} ({fmt(len(g))} tin)\nTrên đường chéo: Spearman; dưới đường chéo: Pearson",
                 loc="left", fontsize=12.5, color=INK, fontweight="bold", pad=10)
    fig.tight_layout(); fig.savefig(f"figures/{fname}", dpi=220, bbox_inches="tight"); plt.close(fig)
    out = [(LAB[cols[i]], LAB[cols[j]], N[i, j], P[i, j], S[i, j]) for i in range(k) for j in range(i + 1, k)]
    print(f"\n{nhom}: đã lưu figures/{fname}")
    for a, b, n, p, s in out:
        print(f"  {a} – {b}: n={n:,} | Pearson {p:.3f} | Spearman {s:.3f} | chênh {s - p:+.3f}")


draw("Nhà", "fig5b_corr_house.png")
draw("Đất", "fig6b_corr_land.png")

# ---------- hai ví dụ chênh lệch (nhà), dạng mật độ ----------
g = V[V.nhom == "Nhà"]
fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.2))
for ax, (a, b, tag, gs) in zip(axs, [("bedroom_count", "bathroom_count", "(a)", 30), ("ln_area", "ln_road", "(b)", 45)]):
    x = g[[a, b]].dropna()
    p, s = pearsonr(x[a], x[b])[0], spearmanr(x[a], x[b])[0]
    hb = ax.hexbin(x[a], x[b], gridsize=gs, cmap="Blues", norm=LogNorm(), mincnt=1, linewidths=0.2, edgecolors="white")
    ax.set_xlabel(LAB[a], color=MUTED); ax.set_ylabel(LAB[b], color=MUTED); ax.tick_params(colors=MUTED)
    ax.set_title(f"{tag} Nhà: {LAB[a]} – {LAB[b]}", loc="left", fontsize=11.5, color=INK, fontweight="bold")
    ax.text(0.03, 0.97, f"Pearson = {vn(p)}\nSpearman = {vn(s)}\nn = {fmt(len(x))}", transform=ax.transAxes, va="top", fontsize=10.5,
            color=INK, bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=GRID))
    cb = fig.colorbar(hb, ax=ax, fraction=0.045, pad=0.02); cb.set_label("Số tin (thang log)", color=MUTED); cb.ax.tick_params(colors=MUTED)
    print(f"\nHình ví dụ {tag}: {LAB[a]} – {LAB[b]}: n={len(x):,}, Pearson {p:.3f}, Spearman {s:.3f}")
fig.suptitle("Hai ví dụ Pearson và Spearman chênh nhau (màu đậm = nhiều tin)", x=0.01, ha="left", fontsize=12.5, color=INK, fontweight="bold")
fig.tight_layout(); fig.savefig("figures/fig_corr_gap_examples.png", dpi=220); plt.close(fig)
print("Đã lưu figures/fig_corr_gap_examples.png")

# ---------- hệ số góc ln(mặt tiền) theo ln(diện tích), và 4 tương quan ----------
print("\nHồi quy OLS ln(mặt tiền) = a + b·ln(diện tích) (KTC 95% theo sai số chuẩn OLS thông thường):")
for nhom in ["Nhà", "Đất"]:
    x = V[(V.nhom == nhom)].dropna(subset=["ln_front"])
    X = np.column_stack([np.ones(len(x)), x.ln_area]); yv = x.ln_front.values
    beta, *_ = np.linalg.lstsq(X, yv, rcond=None)
    res = yv - X @ beta; s2 = res @ res / (len(x) - 2)
    se = np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
    print(f"  {nhom}: n={len(x):,} | hệ số góc {beta[1]:.3f} [{beta[1] - 1.96 * se:.3f}; {beta[1] + 1.96 * se:.3f}] | hệ số chặn {beta[0]:.3f}")
print("\nTương quan với ln(diện tích) (cùng tập tin có mặt tiền):")
for nhom in ["Nhà", "Đất"]:
    x = V[(V.nhom == nhom)].dropna(subset=["ln_front"])
    for lab, c in [("ln(mặt tiền)", "ln_front"), ("mặt tiền/√diện tích (không log)", "front_sqrt")]:
        print(f"  {nhom}: ln(diện tích) – {lab}: n={len(x):,} | Pearson {pearsonr(x.ln_area, x[c])[0]:.2f} | Spearman {spearmanr(x.ln_area, x[c])[0]:.2f}")

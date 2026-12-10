import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
def md(s): C.append(nbf.v4.new_markdown_cell(s.strip("\n")))
def code(s): C.append(nbf.v4.new_code_cell(s.strip("\n")))

md("""
# R5 và R4 — Tương quan đặc trưng; độ phủ đặc trưng LLM

Không gọi API LLM, không tải dữ liệu mới. R5 chỉ đọc `df_scope.parquet`. R4 đọc thêm `data/interim/checkpoint_extracted_features.csv`;
để đo mức trùng cần dựng lại chỉ số dòng toàn quốc nên có đọc cột tỉnh của các shard đã có sẵn trong máy (xem ghi chú ở R4).
Seed = 42. Nhãn hình bằng tiếng Việt, không dùng tên biến nội bộ.
""")
code("""
import numpy as np, pandas as pd, json, glob
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEED = 42; np.random.seed(SEED)
pd.set_option("display.width", 220, "display.max_columns", 30)
ROOT = Path.cwd(); FIG = ROOT / "figures"; FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
INK, MUTED, GRID = "#1f2937", "#6b7280", "#e5e7eb"
fmt = lambda x: f"{x:,.0f}".replace(",", ".")
dec = lambda x, k=2: f"{x:.{k}f}".replace(".", ",")

d = pd.read_parquet(ROOT / "df_scope.parquet")
d["ln_area"] = np.log(d.area)
d["ln_front"] = np.log(d.frontage_width)
d["ln_road"] = np.log(d.road_width)
d["ln_ppm"] = np.log(d.price_vnd / d.area / 1e6)
d["front_over_sqrt"] = d.frontage_width / np.sqrt(d.area)
is_house = d.property_type_name != "Đất"
grp = {"Nhà": d[is_house], "Đất": d[~is_house]}
print("df_scope:", fmt(len(d)), "| Nhà:", fmt(len(grp["Nhà"])), "| Đất:", fmt(len(grp["Đất"])))
for k, g in grp.items():
    print(k, "- tỷ lệ có giá trị:", {c: round(float(g[c].notna().mean()) * 100, 2) for c in ["frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count"]})
""")

md("## R5 — Tương quan Spearman (bỏ cặp thiếu giá trị theo từng cặp)")
code("""
LAB = {"ln_area": "ln(Diện tích)", "ln_front": "ln(Mặt tiền)", "ln_road": "ln(Độ rộng đường)",
       "floor_count": "Số tầng", "bedroom_count": "Số phòng ngủ", "bathroom_count": "Số phòng tắm", "ln_ppm": "ln(Giá/m²)"}
FEATS = {"Nhà": ["ln_area", "ln_front", "ln_road", "floor_count", "bedroom_count", "bathroom_count", "ln_ppm"],
         "Đất": ["ln_area", "ln_front", "ln_road", "ln_ppm"]}

def spearman_pairwise(g, cols):
    R = g[cols].corr(method="spearman")                      # pandas: loại cặp thiếu theo từng cặp
    nn = g[cols].notna().astype(int); N = nn.T @ nn          # số cặp quan sát
    return R, N

def heat(g, cols, fname, title):
    R, N = spearman_pairwise(g, cols); k = len(cols)
    M = R.to_numpy().copy(); mask = np.triu(np.ones((k, k), bool), 1)
    Mm = np.ma.array(M, mask=mask)
    size = 8.6 if k > 5 else 6.4
    fig, ax = plt.subplots(figsize=(size + 1.2, size))
    cmap = plt.get_cmap("RdBu").copy(); cmap.set_bad("white")      # xanh = dương, đỏ = âm, giữa = trắng
    im = ax.imshow(Mm, cmap=cmap, vmin=-1, vmax=1)
    for i in range(k):
        for j in range(k):
            if j > i: continue
            v = M[i, j]
            ax.text(j, i, f"{dec(v)}\\n(n={fmt(N.iloc[i, j])})", ha="center", va="center", fontsize=9.5 if k > 5 else 11,
                    color="white" if abs(v) > 0.6 else INK)
    ax.set_xticks(range(k)); ax.set_yticks(range(k))
    ax.set_xticklabels([LAB[c] for c in cols], rotation=35, ha="right", fontsize=10, color=INK)
    ax.set_yticklabels([LAB[c] for c in cols], fontsize=10, color=INK)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks(np.arange(-.5, k, 1), minor=True); ax.set_yticks(np.arange(-.5, k, 1), minor=True)
    ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02); cb.set_label("Hệ số tương quan Spearman", color=MUTED); cb.ax.tick_params(colors=MUTED)
    ax.set_title(title, loc="left", fontsize=12.5, color=INK, fontweight="bold", pad=10)
    fig.tight_layout(); fig.savefig(FIG / fname, dpi=220, bbox_inches="tight"); plt.close(fig)
    return R, N

Rh, Nh = heat(grp["Nhà"], FEATS["Nhà"], "fig5_spearman_house.png", f"Tương quan giữa các đặc trưng — Nhà ({fmt(len(grp['Nhà']))} tin)")
Rl, Nl = heat(grp["Đất"], FEATS["Đất"], "fig6_spearman_land.png", f"Tương quan giữa các đặc trưng — Đất ({fmt(len(grp['Đất']))} tin)")
print("Đã lưu fig5_spearman_house.png, fig6_spearman_land.png")
for nm, R, N in [("Nhà", Rh, Nh), ("Đất", Rl, Nl)]:
    print(f"\\n{nm}: Spearman với ln(giá/m²) (n):")
    print(pd.DataFrame({"rho": R["ln_ppm"].round(3), "n": N["ln_ppm"]}).drop("ln_ppm").rename(index=LAB).to_string())
    print(f"{nm}: tương quan giữa các đặc trưng (không kể giá), cặp mạnh nhất:")
    cols = [c for c in R.columns if c != "ln_ppm"]
    pairs = [(LAB[a], LAB[b], R.loc[a, b], N.loc[a, b]) for i, a in enumerate(cols) for b in cols[i+1:]]
    for a, b, v, n in sorted(pairs, key=lambda t: -abs(t[2]))[:5]:
        print(f"   {a} – {b}: rho = {v:.3f} (n = {n})")
""")

md("## VIF (hệ số phóng đại phương sai): bộ A (ln mặt tiền) so với bộ B (mặt tiền/√diện tích)")
code("""
def vif(X):
    X = np.asarray(X, float); out = []
    for j in range(X.shape[1]):
        y = X[:, j]; Z = np.column_stack([np.ones(len(X)), np.delete(X, j, axis=1)])
        beta, *_ = np.linalg.lstsq(Z, y, rcond=None); res = y - Z @ beta
        r2 = 1 - (res @ res) / ((y - y.mean()) @ (y - y.mean())); out.append(1 / (1 - r2))
    return out

rows = []; vif_res = {}
for nm, g in grp.items():
    h = g.dropna(subset=["ln_area", "ln_front", "ln_road", "front_over_sqrt"])
    A = vif(h[["ln_area", "ln_front", "ln_road"]]); B = vif(h[["ln_area", "front_over_sqrt", "ln_road"]])
    rho_a = h[["frontage_width", "area"]].corr(method="spearman").iloc[0, 1]
    rho_b = h[["front_over_sqrt", "area"]].corr(method="spearman").iloc[0, 1]
    pear_a = np.corrcoef(h.ln_front, h.ln_area)[0, 1]; pear_b = np.corrcoef(h.front_over_sqrt, h.ln_area)[0, 1]
    vif_res[nm] = dict(n=len(h), A=A, B=B, rho_front_area=rho_a, rho_fos_area=rho_b, pearson_lnfront_lnarea=pear_a, pearson_fos_lnarea=pear_b)
    print(f"\\n{nm}: số tin có đủ ba giá trị = {fmt(len(h))} (trên {fmt(len(g))})")
    print(f"  Bộ A [ln diện tích, ln mặt tiền, ln độ rộng đường]    VIF = {[round(x, 2) for x in A]}")
    print(f"  Bộ B [ln diện tích, mặt tiền/√diện tích, ln độ rộng đường] VIF = {[round(x, 2) for x in B]}")
    print(f"  Spearman(mặt tiền, diện tích) = {rho_a:.3f} | Spearman(mặt tiền/√diện tích, diện tích) = {rho_b:.3f}")
    print(f"  Pearson(ln mặt tiền, ln diện tích) = {pear_a:.3f} | Pearson(mặt tiền/√diện tích, ln diện tích) = {pear_b:.3f}")
(ROOT / "results/w1/r5_results.json").write_text(json.dumps(vif_res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
""")

md("""
## R4 — Đo mức trùng giữa checkpoint và `df_scope` (bước đo trước khi làm R4)
`sample_index` trong checkpoint là chỉ số dòng của bộ dữ liệu TOÀN QUỐC (3.577 – 3.497.102), còn `df_scope` không giữ chỉ số gốc.
Cách join: (1) đọc riêng cột tỉnh của 10 shard đã có sẵn trong máy theo thứ tự tên file để dựng chỉ số toàn quốc của 185.973 tin Đà Nẵng;
(2) tin Đà Nẵng thứ i trong `data/raw/danang_raw.parquet` chính là tin có chỉ số toàn quốc thứ i (thứ tự giữ nguyên khi lọc); (3) tin thuộc `df_scope` nếu trùng khóa
(tên, mô tả, giá, diện tích) với một dòng của `df_scope`. Kiểm tra chéo: diện tích LLM bóc ra so với diện tích gốc của tin tương ứng.
""")
code("""
import pyarrow.parquet as pq
ck = pd.read_csv(ROOT / "data/interim/checkpoint_extracted_features.csv")
shards = sorted(glob.glob(str(Path.home() / ".cache/huggingface/hub/datasets--tinixai--vietnam-real-estates/snapshots/*/shard_*.parquet")))
nat_idx, off = [], 0
for f in shards:
    prov = pq.read_table(f, columns=["province_name"]).column(0).to_numpy(zero_copy_only=False)
    nat_idx.append(off + np.flatnonzero(prov == "Đà Nẵng")); off += len(prov)
nat_idx = np.concatenate(nat_idx)
print("Tổng số dòng toàn quốc:", fmt(off), "| số dòng Đà Nẵng:", fmt(len(nat_idx)))

raw = pd.read_parquet(ROOT / "data/raw/danang_raw.parquet")
assert len(raw) == len(nat_idx)
raw["nat_idx"] = nat_idx
key = lambda x: x["name"].fillna("") + "|" + x["description"].fillna("") + "|" + x["price"].fillna("").astype(str) + "|" + x["area"].astype(str)
raw["k"] = key(raw); d["k"] = key(d)
in_scope_keys = set(d.k)
raw["in_scope"] = raw.k.isin(in_scope_keys)

m = ck.merge(raw[["nat_idx", "in_scope", "property_type_name", "area", "k"]], left_on="sample_index", right_on="nat_idx", how="left")
n_ck = len(ck); n_dn = int(m.nat_idx.notna().sum()); n_sc = int(m.in_scope.fillna(False).sum())
print(f"Số tin trong checkpoint: {n_ck:,}")
print(f"  trong đó thuộc Đà Nẵng: {n_dn}")
print(f"  trong đó cũng nằm trong tập sau lọc: {n_sc}")
sc = m[m.in_scope.fillna(False).astype(bool)]
sc_house = int((sc.property_type_name != "Đất").sum()); sc_land = int((sc.property_type_name == "Đất").sum())
print(f"  tách theo loại hình: Nhà {sc_house} | Đất {sc_land}")
dn = m[m.nat_idx.notna()]
ok = (dn.extracted_area.notna() & (dn.extracted_area - dn.area).abs().le(0.5)).sum()
print(f"Kiểm tra chéo cách join: trong {n_dn} tin Đà Nẵng, diện tích LLM khớp diện tích gốc (lệch <= 0,5 m²) ở {int(ok)} tin ({ok/ max(dn.extracted_area.notna().sum(),1):.0%} của số tin LLM có diện tích)")
OVERLAP = n_sc
print("\\nNGƯỠNG: trùng", OVERLAP, "→", "< 300: DỪNG R4 (không vẽ hình)" if OVERLAP < 300 else ">= 300: làm R4 đầy đủ")
""")
code("""
if OVERLAP < 300:
    cost = 1000 * 0.19 / 1000
    print(f"Chi phí gọi LLM thêm cho ~1.000 tin trong phạm vi (0,19 USD/1.000 tin): khoảng {cost:.2f} USD")
    print(f"Chi phí nếu muốn đủ ~300 tin trùng với phạm vi từ mẫu hiện có: không khả thi, vì chỉ có {OVERLAP} tin.")
else:
    print("Chạy R4 đầy đủ ở các cell sau.")
""")
code("""
if OVERLAP >= 300:
    # ghép cột gốc đúng tên vào checkpoint (tin thuộc df_scope)
    base = d.drop_duplicates("k").set_index("k")
    s = sc.merge(base[["name", "frontage_width", "road_width", "floor_count", "bedroom_count", "bathroom_count"]], left_on="k", right_index=True, how="left")
    s["nhom"] = np.where(s.property_type_name == "Đất", "Đất", "Nhà")
    PAIRS = [("frontage_width", "extracted_frontage", "Mặt tiền", 0.25), ("road_width", "extracted_road_width", "Độ rộng đường", 0.25),
             ("floor_count", "extracted_floors", "Số tầng", 0), ("bedroom_count", "extracted_bedrooms", "Số phòng ngủ", 0),
             ("bathroom_count", "extracted_bathrooms", "Số phòng tắm", 0)]
    cov, agree = [], []
    for nhom, g in s.groupby("nhom"):
        for oc, lc, lab, tol in PAIRS:
            o, l = g[oc].notna(), g[lc].notna()
            cov.append(dict(nhom=nhom, thông_tin=lab, n=len(g), chỉ_gốc=(o & ~l).mean(), chỉ_LLM=(l & ~o).mean(), có_gốc=o.mean(), có_LLM=l.mean(), hợp_nhất=(o | l).mean()))
            both = g[o & l]
            if len(both):
                diff = (both[oc] - both[lc]).abs()
                agree.append(dict(nhom=nhom, thông_tin=lab, n_cả_hai=len(both), khớp=(diff <= tol).mean()))
    cov = pd.DataFrame(cov); agree = pd.DataFrame(agree)
    print(cov.round(3).to_string(index=False)); print(agree.round(3).to_string(index=False))
    ex = []
    for nhom, g in s.groupby("nhom"):
        for oc, lc, lab, tol in PAIRS:
            b = g[g[oc].notna() & g[lc].notna()]
            for _, r in b[(b[oc] - b[lc]).abs() > tol].iterrows():
                ex.append(dict(nhom=nhom, thông_tin=lab, gốc=r[oc], LLM=r[lc], lệch_tương_đối=abs(r[oc] - r[lc]) / max(abs(r[oc]), abs(r[lc])), tên=str(r["name"])[:75]))
    ex = pd.DataFrame(ex).sort_values("lệch_tương_đối", ascending=False)
    print(f"Số cặp lệch quá ngưỡng: {len(ex)} | 10 ví dụ lệch lớn nhất (theo độ lệch tương đối):")
    print(ex.head(10).round(2).to_string(index=False))
    print("Tỷ lệ is_corner =1:", s.extracted_is_corner.mean().round(3), "| is_level4 = 1:", s.extracted_is_level4.mean().round(3), "| n =", len(s))
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    for ax, nhom in zip(axs, ["Nhà", "Đất"]):
        c = cov[cov.nhom == nhom]; x = np.arange(len(c)); w = 0.26
        ax.bar(x - w, c.có_gốc * 100, w, label="Có ở cột gốc", color="#9ca3af")
        ax.bar(x, c.có_LLM * 100, w, label="Có khi bóc từ mô tả (LLM)", color="#f59e0b")
        ax.bar(x + w, c.hợp_nhất * 100, w, label="Hợp nhất (gốc trước, LLM bổ sung)", color="#2171b5")
        ax.set_xticks(x); ax.set_xticklabels(c.thông_tin, rotation=20, ha="right"); ax.set_title(f"{nhom} (n = {int(c.n.iloc[0])})", loc="left", fontweight="bold")
        ax.set_ylabel("Tỷ lệ tin có giá trị (%)"); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
    for ax in axs: ax.set_ylim(0, 100)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Độ phủ đặc trưng theo nguồn: cột gốc, LLM và hợp nhất", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.06, 1, 0.95)); fig.savefig(FIG / "fig_llm_coverage.png", dpi=220, bbox_inches="tight"); plt.close(fig)
""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "src/w1/R4_R5_dac_trung.ipynb")
print("ok", len(C))

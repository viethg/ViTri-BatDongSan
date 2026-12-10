# Giai đoạn 2 (mục E): hình và bảng phần dữ liệu trên TOÀN BỘ df_scope_p1 (không mô hình, không vẽ riêng tập kiểm tra cuối).
# Bảng đối chiếu tuần 1: mọi số "cũ" được TÍNH LẠI bằng cùng một code trên df_scope cũ (archive/w2_archive/df_scope.parquet) và đối chiếu với
# số đã lưu (results/w1/r1_r3_results.json, results/w1/r5_results.json, results/w1/funnel.csv) để chắc code tái hiện đúng số tuần 1.
# Chạy: python src/w2/p1_figures.py → figures/fig_p1_*.png, results/w2/fig_p1_*.csv, results/w2/p1_doi_chieu_tuan1.csv, results/w2/log_p1_figures.txt
import json, sys
import numpy as np, pandas as pd, geopandas as gpd
from scipy import sparse, stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D

LOG = open("results/w2/log_p1_figures.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
INK, MUTED, GRID, BAR = "#1f1f1e", "#6b6a64", "#e6e5e0", "#b9b8b1"
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
RAMP = ["#104281", "#2a78d6", "#86b6ef", "#d8d7d0"]                 # quận, phường, đơn vị, còn lại (xanh đậm → nhạt, xám)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": INK, "text.color": INK, "axes.titlecolor": INK})
def vn(x, k=0):
    """Số kiểu Việt Nam: dấu chấm phân nghìn, dấu phẩy thập phân."""
    s = f"{x:,.{k}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")
pct = lambda x, k=1: vn(x * 100, k) + "%"
DPI = 220
NEW = pd.read_parquet("data/processed/df_scope_p1.parquet")
OLD = pd.read_parquet("archive/w2_archive/df_scope.parquet")
CMP = []                                                             # bảng đối chiếu: (nhóm, chỉ số, cũ, mới, ghi chú)
def cmp(group, name, old, new, note=""):
    CMP.append(dict(nhom=group, chi_so=name, tuan1_df_scope_cu=old, moi_df_scope_p1=new, ghi_chu=note))

# =============== 1. Phễu ===============
F = pd.read_csv("results/w2/funnel_p1.csv"); FO = pd.read_csv("results/w1/funnel.csv")
fig, ax = plt.subplots(figsize=(11, 5.4))
ys = np.arange(len(F))[::-1]
ax.barh(ys, F.sau, color=C1, height=0.62)
for y_, r in zip(ys, F.itertuples()):
    txt = vn(r.sau) if r.buoc == 0 else f"{vn(r.sau)}  (−{vn(r.bi_loai)}; mất {vn(r.pct_loai, 2)}% so với bước trước)"
    ax.text(r.sau + 2500, y_, txt, va="center", fontsize=9.5)
lab = ["0. Toàn bộ Đà Nẵng", "1. Loại tin cho thuê", "2. Bỏ căn hộ chung cư", "3. Giá và diện tích > 0", "4. Đủ tên đường và phường",
       "5. Giá/m² trong [0,5; 1.500] triệu", "6. Bỏ tin ghi diện tích sàn", "7. Khử trùng lặp"]
ax.set_yticks(ys); ax.set_yticklabels(lab, fontsize=10); ax.set_xlim(0, F.sau.max() * 1.62)
ax.xaxis.set_major_formatter(lambda x, _: vn(x)); ax.set_xlabel("Số tin còn lại")
ax.set_title("Phễu dữ liệu: từ 185.973 tin Đà Nẵng còn 51.511 tin", loc="left", fontsize=12)
ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig("figures/fig_p1_funnel.png", dpi=DPI); plt.close(fig)
F.to_csv("results/w2/fig_p1_funnel.csv", index=False, encoding="utf-8-sig")
for i, r in FO.iterrows():
    cmp("Phễu", f"Sau bước cũ {r.iloc[0]}", int(r.iloc[1]), None, "")
for r in F.itertuples():
    cmp("Phễu", f"Sau bước mới {r.buoc}. {r.quy_tac}", None, int(r.sau), "")

# =============== 2. Phân bố giá/m² ===============
ppm = NEW.price_vnd / NEW.area / 1e6
sk_raw, sk_log = stats.skew(ppm), stats.skew(np.log(ppm))
ppm_o = OLD.price_vnd / OLD.area / 1e6
cmp("Phân bố giá/m²", "Độ lệch (skewness) thang gốc", round(stats.skew(ppm_o), 3), round(sk_raw, 3))
cmp("Phân bố giá/m²", "Độ lệch (skewness) thang log", round(stats.skew(np.log(ppm_o)), 3), round(sk_log, 3))
cmp("Phân bố giá/m²", "Trung vị giá/m² (triệu)", round(ppm_o.median(), 2), round(ppm.median(), 2))
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
cap = ppm.quantile(0.995)
axs[0].hist(ppm.clip(upper=cap), bins=80, color=C1, edgecolor="white", linewidth=0.3)
axs[0].set_xlabel("Giá/m² (triệu đồng/m²)"); axs[0].set_title(f"Thang gốc (độ lệch {vn(sk_raw, 2)}); dồn {pct(np.mean(ppm > cap), 1)} tin > {vn(cap)} vào cột cuối", loc="left", fontsize=10)
axs[1].hist(np.log(ppm), bins=80, color=C1, edgecolor="white", linewidth=0.3)
axs[1].set_xlabel("ln(giá/m², triệu đồng/m²)"); axs[1].set_title(f"Thang log (độ lệch {vn(sk_log, 2)})", loc="left", fontsize=10)
for a in axs:
    a.set_ylabel("Số tin"); a.grid(axis="y", color=GRID); a.set_axisbelow(True)
    a.yaxis.set_major_formatter(lambda x, _: vn(x))
axs[0].xaxis.set_major_formatter(lambda x, _: vn(x))
axs[1].xaxis.set_major_formatter(lambda x, _: vn(x, 1))
fig.suptitle(f"Giá/m² của {vn(len(NEW))} tin df_scope_p1 (trung vị {vn(ppm.median(), 1)} triệu/m²)", x=0.01, ha="left", fontsize=12)
fig.tight_layout(); fig.savefig("figures/fig_p1_price_dist.png", dpi=DPI); plt.close(fig)
pd.DataFrame({"thang": ["gốc", "log"], "do_lech": [sk_raw, sk_log], "trung_vi_trieu_m2": [ppm.median(), np.nan], "p1": [ppm.quantile(.01), np.nan],
              "p99": [ppm.quantile(.99), np.nan]}).to_csv("results/w2/fig_p1_price_dist.csv", index=False, encoding="utf-8-sig")
say(f"Giá/m²: độ lệch thang gốc {sk_raw:.3f}, thang log {sk_log:.3f}; trung vị {ppm.median():.2f}")

# =============== 3. Theo tháng ===============
m = NEW.published_at.dt.to_period("M").value_counts().sort_index()
fig, ax = plt.subplots(figsize=(10, 4.2))
xl = [p.strftime("%m/%Y") for p in m.index]
ax.bar(xl, m.values, color=C1, width=0.7)
for x_, v in zip(xl, m.values):
    ax.text(x_, v + m.max() * 0.01, vn(v), ha="center", fontsize=8.5)
ax.set_ylabel("Số tin"); ax.yaxis.set_major_formatter(lambda x, _: vn(x)); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.set_title("Số tin theo tháng đăng (df_scope_p1)", loc="left", fontsize=12)
fig.tight_layout(); fig.savefig("figures/fig_p1_monthly.png", dpi=DPI); plt.close(fig)
pd.DataFrame({"thang": xl, "so_tin": m.values}).to_csv("results/w2/fig_p1_monthly.csv", index=False, encoding="utf-8-sig")
mo = OLD.published_at.dt.to_period("M").value_counts().sort_index()
for p in m.index:
    cmp("Theo tháng", f"Số tin {p.strftime('%m/%Y')}", int(mo.get(p, 0)), int(m[p]))

# =============== 4. Tỉ lệ có giá trị ===============
FR = pd.read_csv("results/w2/p1_fillrate.csv")
TEN = {"frontage_width": "Mặt tiền", "road_width": "Độ rộng đường", "floor_count": "Số tầng", "bedroom_count": "Phòng ngủ", "bathroom_count": "Phòng tắm"}
fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.8), sharey=True)
for ax, g in zip(axs, ["Nhà", "Đất"]):
    t = FR[FR.nhom == g].set_index("dac_trung").loc[list(TEN)]
    x = np.arange(len(t)); w = 0.26
    for k, (col, c, lb) in enumerate([("goc", C1, "Cột gốc"), ("regex", C2, "Regex từ mô tả"), ("hop_nhat", C3, "Hợp nhất")]):
        bars = ax.bar(x + (k - 1) * w, t[col], w, color=c, label=lb)
        for b_, v in zip(bars, t[col]):
            ax.text(b_.get_x() + w / 2, v + 1, vn(v, 0), ha="center", fontsize=7.5)
    ax.set_xticks(x); ax.set_xticklabels([TEN[i] for i in t.index], fontsize=9.5)
    ax.set_title(f"{g} (n = {vn(t.n.iloc[0])})", loc="left", fontsize=11); ax.set_ylim(0, 105)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
axs[0].set_ylabel("Tỉ lệ tin có giá trị (%)")
axs[0].legend(frameon=False, fontsize=9, loc="upper right")
fig.suptitle("Tỉ lệ có giá trị của đặc trưng: cột gốc (đã làm sạch), regex, hợp nhất theo PROTOCOL 3.1", x=0.01, ha="left", fontsize=12)
fig.tight_layout(); fig.savefig("figures/fig_p1_fillrate.png", dpi=DPI); plt.close(fig)
FR.to_csv("results/w2/fig_p1_fillrate.csv", index=False, encoding="utf-8-sig")
TO = pd.read_parquet("data/interim/tab_features.parquet").sort_values("scope_row")
nha_o = (OLD.property_type_name != "Đất").values
for c in TEN:
    for g, mk in [("Nhà", nha_o), ("Đất", ~nha_o)]:
        new_r = FR[(FR.nhom == g) & (FR.dac_trung == c)].iloc[0]
        cmp("Tỉ lệ có giá trị (%)", f"{TEN[c]}, {g}, cột gốc đã làm sạch", round(TO[f"{c}_goc"].values[mk].astype(float).__ne__(TO[f"{c}_goc"].values[mk].astype(float)).__invert__().mean() * 100, 1), new_r.goc)
        cmp("Tỉ lệ có giá trị (%)", f"{TEN[c]}, {g}, hợp nhất", round(np.mean(~np.isnan(TO[c].values[mk].astype(float))) * 100, 1), new_r.hop_nhat)
    for g, dd in [("Nhà", OLD[nha_o]), ("Đất", OLD[~nha_o])]:
        pass
for g, ddo, ddn in [("Nhà", OLD[nha_o], NEW[NEW.property_type_name != "Đất"]), ("Đất", OLD[~nha_o], NEW[NEW.property_type_name == "Đất"])]:
    for c in TEN:
        cmp("Tỉ lệ có giá trị (%) cột gốc chưa làm sạch (cách R5 tuần 1)", f"{TEN[c]}, {g}", round(ddo[c].notna().mean() * 100, 2), round(ddn[c].notna().mean() * 100, 2))

# =============== 5. Phân rã phương sai (chép src/w1/build_nb2.py, R3) ===============
def prep(d):
    d = d.reset_index(drop=True)
    y = np.log(d.price_vnd.to_numpy() / d.area.to_numpy() / 1e6)
    lnA = np.log(d.area.to_numpy()); lnA = lnA - lnA.mean()
    ward_key = d.district_name + "|" + d.ward_name
    return dict(y=y, lnA=lnA, t=pd.factorize(d.property_type_name)[0], dist=pd.factorize(d.district_name)[0], ward=pd.factorize(ward_key)[0],
                street=pd.factorize(d.street_name.str.strip().str.lower())[0], unit=pd.factorize(ward_key + "|" + d.street_name.str.strip().str.lower())[0], n=len(d))
def dum(codes):
    return sparse.csr_matrix((np.ones(len(codes)), (np.arange(len(codes)), codes)), shape=(len(codes), codes.max() + 1))
def fit(P, blocks):
    n = P["n"]
    base = sparse.hstack([sparse.csr_matrix(np.ones((n, 1))), dum(P["t"])[:, 1:], sparse.csr_matrix(P["lnA"][:, None])] + blocks).tocsr()
    G = (base.T @ base).toarray(); bb = base.T @ P["y"]
    w, V = np.linalg.eigh(G); keep = w > w.max() * 1e-9
    beta = V[:, keep] @ ((V[:, keep].T @ bb) / w[keep]); res = P["y"] - base @ beta
    return dict(rss=float(res @ res), rank=int(keep.sum()))
def run(d):
    P = prep(d); n = P["n"]; y = P["y"]; tss = float(((y - y.mean()) ** 2).sum())
    sz = np.bincount(P["unit"])
    M = {"Chỉ biến kiểm soát": fit(P, []), "+ Quận": fit(P, [dum(P["dist"])]), "+ Phường": fit(P, [dum(P["ward"])]),
         "+ Đường": fit(P, [dum(P["ward"]), dum(P["street"])]), "+ Đường×phường": fit(P, [dum(P["unit"])])}
    tab = pd.DataFrame([dict(mo_hinh=k, so_tham_so=m["rank"], R2=1 - m["rss"] / tss, R2_dieu_chinh=1 - (m["rss"] / tss) * (n - 1) / (n - m["rank"])) for k, m in M.items()])
    r = {k: v["rss"] for k, v in M.items()}; rk = {k: v["rank"] for k, v in M.items()}
    ss = {"Quận": r["Chỉ biến kiểm soát"] - r["+ Quận"], "Phường": r["+ Quận"] - r["+ Phường"], "Đơn vị (đường × phường)": r["+ Phường"] - r["+ Đường×phường"]}
    df_ = {"Quận": rk["+ Quận"] - rk["Chỉ biến kiểm soát"], "Phường": rk["+ Phường"] - rk["+ Quận"], "Đơn vị (đường × phường)": rk["+ Đường×phường"] - rk["+ Phường"]}
    base_ss = r["Chỉ biến kiểm soát"]; mse = r["+ Đường×phường"] / (n - rk["+ Đường×phường"])
    cor = {k: (ss[k] - df_[k] * mse) / base_ss for k in ss}; cor["Phần còn lại"] = 1 - sum(cor.values())
    raw = {k: ss[k] / base_ss for k in ss}; raw["Phần còn lại"] = r["+ Đường×phường"] / base_ss
    info = dict(n=n, n_unit=int(P["unit"].max() + 1), units_ge10=int((sz >= 10).sum()), median_per_unit=float(np.median(sz)), kiem_soat=1 - base_ss / tss)
    return tab, cor, raw, info
to, co, ro, io = run(OLD); tn, cn, rn, inn = run(NEW)
saved = json.load(open("results/w1/r1_r3_results.json", encoding="utf-8"))["sau"]
ok_saved = np.allclose(to.R2_dieu_chinh.values, [r["R2_điều_chỉnh"] for r in saved["table"]], atol=1e-9) and \
           np.allclose([co[k] for k in ["Quận", "Phường", "Đơn vị (đường × phường)", "Phần còn lại"]], [saved["cor"][k] for k in ["Quận", "Phường", "Đường×phường", "Phần còn lại"]], atol=1e-9)
say(f"Phân rã phương sai: code chép tái hiện đúng results/w1/r1_r3_results.json ('sau', df_scope cũ): {ok_saved}")
PARTS = ["Quận", "Phường", "Đơn vị (đường × phường)", "Phần còn lại"]
fig, (ax, axt) = plt.subplots(1, 2, figsize=(12.5, 4.8), gridspec_kw=dict(width_ratios=[1.25, 1]))
for i, (nm, c, info) in enumerate([("df_scope cũ (tuần 1)", co, io), ("df_scope_p1", cn, inn)]):
    left = 0
    for p_, col in zip(PARTS, RAMP):
        v = c[p_]; ax.barh(i, v * 100, left=left * 100, color=col, height=0.55, edgecolor="white", linewidth=2)
        ax.text((left + v / 2) * 100, i, f"{vn(v * 100, 1)}%", ha="center", va="center", fontsize=9, color="white" if col in RAMP[:2] else INK)
        left += v
ax.set_yticks([0, 1]); ax.set_yticklabels([f"df_scope cũ\n(n = {vn(io['n'])})", f"df_scope_p1\n(n = {vn(inn['n'])})"])
ax.set_xlabel("Phần phương sai của ln(giá/m²) sau khi kiểm soát diện tích, loại hình (%)"); ax.set_xlim(0, 100)
ax.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in RAMP], PARTS, ncol=4, frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, 1.16))
axt.axis("off")
T = tn.assign(cu=to.R2_dieu_chinh.values)
cell = [[r.mo_hinh, vn(r.cu, 4), vn(r.R2_dieu_chinh, 4)] for r in T.itertuples()]
tb = axt.table(cellText=cell, colLabels=["Thêm lần lượt", "R² đ.c. cũ", "R² đ.c. p1"], loc="center", cellLoc="right", colLoc="right")
tb.auto_set_font_size(False); tb.set_fontsize(9); tb.scale(1, 1.5)
for (r_, c_), cl in tb.get_celld().items():
    cl.set_edgecolor(GRID); cl.set_text_props(color=INK)
axt.set_title("R² điều chỉnh khi thêm từng cấp", loc="left", fontsize=10)
fig.suptitle("Phân rã phương sai lồng quận → phường → đơn vị (đã trừ phần do ngẫu nhiên)", x=0.01, ha="left", fontsize=12)
fig.tight_layout(); fig.savefig("figures/fig_p1_variance.png", dpi=DPI); plt.close(fig)
V = pd.DataFrame({"cap": PARTS, "cu_da_hieu_chinh": [co[p] for p in PARTS], "moi_da_hieu_chinh": [cn[p] for p in PARTS],
                  "cu_tho": [ro[p] for p in PARTS], "moi_tho": [rn[p] for p in PARTS]})
V.to_csv("results/w2/fig_p1_variance.csv", index=False, encoding="utf-8-sig")
T.rename(columns={"cu": "R2_dieu_chinh_cu"}).to_csv("results/w2/fig_p1_variance_r2.csv", index=False, encoding="utf-8-sig")
for r_o, r_n in zip(to.itertuples(), tn.itertuples()):
    cmp("R² điều chỉnh (R3)", r_o.mo_hinh, round(r_o.R2_dieu_chinh, 4), round(r_n.R2_dieu_chinh, 4))
for p in PARTS:
    cmp("Phân rã phương sai, đã hiệu chỉnh (%)", p, round(co[p] * 100, 2), round(cn[p] * 100, 2))
for k, lab_ in [("n_unit", "Số đơn vị (cách R3: tên đường viết thường × phường)"), ("units_ge10", "Đơn vị ≥ 10 tin (cách R3)"), ("median_per_unit", "Trung vị tin/đơn vị")]:
    cmp("Đơn vị", lab_, io[k], inn[k])
cmp("Đơn vị", "Biến kiểm soát giải thích (% phương sai y)", round(io["kiem_soat"] * 100, 2), round(inn["kiem_soat"] * 100, 2))
say(V.round(4).to_string(index=False)); say(T.round(4).to_string(index=False))

# =============== 6. Tương quan (cột gốc đã làm sạch, như fig_corr_report.py) ===============
TN = pd.read_parquet("data/interim/tab_features_p1.parquet").sort_values("scope_row").reset_index(drop=True)
def corr_frame(d, t, fix_depth):
    V_ = pd.DataFrame({"nhom": np.where(d.property_type_name.values == "Đất", "Đất", "Nhà")})
    fw = t.frontage_width_goc.astype(float).values
    if fix_depth:
        fw = np.where(t.mat_tien_goc_sau_lt3.values == 1, np.nan, fw)
    V_["ln_area"] = np.log(d.area.values); V_["ln_front"] = np.log(fw); V_["ln_road"] = np.log(t.road_width_goc.astype(float).values)
    for c in ["floor_count", "bedroom_count", "bathroom_count"]:
        V_[c] = t[f"{c}_goc"].astype(float).values
    V_["ln_ppm"] = np.log(d.price_vnd.values / d.area.values / 1e6)
    V_["fos"] = fw / np.sqrt(d.area.values); V_["ln_fos"] = np.log(V_.fos)
    return V_
VN_ = corr_frame(NEW.reset_index(drop=True), TN, True)
VO_ = corr_frame(OLD.reset_index(drop=True), TO.reset_index(drop=True), False)
LAB = {"ln_area": "ln(diện tích)", "ln_front": "ln(mặt tiền)", "ln_road": "ln(độ rộng đường)", "floor_count": "Số tầng", "bedroom_count": "Số phòng ngủ",
       "bathroom_count": "Số phòng tắm", "ln_ppm": "ln(giá/m²)"}
FE = {"Nhà": ["ln_area", "ln_front", "ln_road", "floor_count", "bedroom_count", "bathroom_count", "ln_ppm"], "Đất": ["ln_area", "ln_front", "ln_road", "ln_ppm"]}
def pair(g, a, b_):
    h = g[[a, b_]].dropna()
    return (len(h), stats.pearsonr(h[a], h[b_])[0], stats.spearmanr(h[a], h[b_])[0]) if len(h) > 2 else (len(h), np.nan, np.nan)
rows = []
for gname, fname in [("Nhà", "fig_p1_corr_house"), ("Đất", "fig_p1_corr_land")]:
    g = VN_[VN_.nhom == gname]; cols = FE[gname]; k = len(cols)
    Pm, Sm, Nm = np.full((k, k), np.nan), np.full((k, k), np.nan), np.zeros((k, k), int)
    for i in range(k):
        for j in range(k):
            if i != j:
                Nm[i, j], Pm[i, j], Sm[i, j] = pair(g, cols[i], cols[j])
                if i < j: rows.append(dict(nhom=gname, bien_1=cols[i], bien_2=cols[j], n=Nm[i, j], pearson=Pm[i, j], spearman=Sm[i, j]))
    M_ = np.where(np.triu(np.ones((k, k)), 1) == 1, Sm, Pm)
    fig, ax = plt.subplots(figsize=(1.25 * k + 2.2, 1.05 * k + 1.6))
    im = ax.imshow(M_, cmap="RdBu_r", vmin=-1, vmax=1)
    for i in range(k):
        for j in range(k):
            if i == j:
                ax.text(j, i, "—", ha="center", va="center", color=MUTED)
            else:
                ax.text(j, i, f"{vn(M_[i, j], 2)}\nn = {vn(Nm[i, j])}", ha="center", va="center", fontsize=7.5,
                        color="white" if abs(M_[i, j]) > 0.6 else INK)
    ax.set_xticks(range(k)); ax.set_yticks(range(k))
    ax.set_xticklabels([LAB[c] for c in cols], rotation=35, ha="right", fontsize=9); ax.set_yticklabels([LAB[c] for c in cols], fontsize=9)
    ax.set_title(f"{gname}: Spearman (trên đường chéo), Pearson (dưới đường chéo)\ncột gốc đã làm sạch; n = số tin đủ hai giá trị", loc="left", fontsize=10)
    fig.colorbar(im, ax=ax, fraction=0.04, label="Hệ số tương quan")
    fig.tight_layout(); fig.savefig(f"figures/{fname}.png", dpi=DPI); plt.close(fig)
CR = pd.DataFrame(rows); CR.to_csv("results/w2/fig_p1_corr.csv", index=False, encoding="utf-8-sig")
# hai ví dụ hệ số lệch nhau + hệ số góc
h = VN_[VN_.nhom == "Nhà"]
fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
for ax, (a, b_, gs) in zip(axs, [("bedroom_count", "bathroom_count", 30), ("ln_area", "ln_road", 45)]):
    q = h[[a, b_]].dropna(); n_, pr, sr = pair(h, a, b_)
    hb = ax.hexbin(q[a], q[b_], gridsize=gs, cmap="Blues", bins="log", mincnt=1)
    ax.set_xlabel(LAB[a]); ax.set_ylabel(LAB[b_])
    ax.set_title(f"Nhà: Pearson {vn(pr, 2)}, Spearman {vn(sr, 2)} (n = {vn(n_)})", loc="left", fontsize=10)
    fig.colorbar(hb, ax=ax, label="Số tin (thang log)")
fig.suptitle("Hai cặp có Pearson và Spearman lệch nhau (cột gốc đã làm sạch)", x=0.01, ha="left", fontsize=12)
fig.tight_layout(); fig.savefig("figures/fig_p1_corr_gap.png", dpi=DPI); plt.close(fig)
SL = []
for gname in ["Nhà", "Đất"]:
    for nm_, VV in [("cũ", VO_), ("p1", VN_)]:
        q = VV[(VV.nhom == gname)][["ln_area", "ln_front"]].dropna()
        r = stats.linregress(q.ln_area, q.ln_front)
        SL.append(dict(nhom=gname, tap=nm_, n=len(q), he_so_goc=r.slope, ktc_thap=r.slope - 1.96 * r.stderr, ktc_cao=r.slope + 1.96 * r.stderr))
SL = pd.DataFrame(SL); SL.to_csv("results/w2/fig_p1_corr_slope.csv", index=False, encoding="utf-8-sig")
say(SL.round(4).to_string(index=False))
for gname in ["Nhà", "Đất"]:
    o_, n_ = SL[(SL.nhom == gname) & (SL.tap == "cũ")].iloc[0], SL[(SL.nhom == gname) & (SL.tap == "p1")].iloc[0]
    cmp("Tương quan (cột gốc đã làm sạch, mục S)", f"{gname}: hệ số góc ln(mặt tiền) theo ln(diện tích)", round(o_.he_so_goc, 3), round(n_.he_so_goc, 3), f"n {o_.n} → {n_.n}")
    for a, b_ in [("ln_area", "ln_front"), ("ln_area", "ln_fos"), ("bedroom_count", "bathroom_count"), ("ln_area", "ln_road"), ("floor_count", "ln_ppm")]:
        if gname == "Đất" and a in ("bedroom_count", "floor_count"):
            continue
        no, po, so = pair(VO_[VO_.nhom == gname], a, b_); nn, pn, sn = pair(VN_[VN_.nhom == gname], a, b_)
        cmp("Tương quan (cột gốc đã làm sạch, mục S)", f"{gname}: Pearson {a}–{b_}", round(po, 3), round(pn, 3), f"n {no} → {nn}")
        cmp("Tương quan (cột gốc đã làm sạch, mục S)", f"{gname}: Spearman {a}–{b_}", round(so, 3), round(sn, 3), f"n {no} → {nn}")

# VIF theo cách R5 tuần 1 (cột gốc CHƯA làm sạch của df_scope)
def vif(X):
    X = np.asarray(X, float); out = []
    for j in range(X.shape[1]):
        y_ = X[:, j]; Z = np.column_stack([np.ones(len(X)), np.delete(X, j, axis=1)])
        beta, *_ = np.linalg.lstsq(Z, y_, rcond=None); res = y_ - Z @ beta
        out.append(1 / (res @ res / ((y_ - y_.mean()) @ (y_ - y_.mean()))))
    return out
def r5(d):
    d = d.assign(ln_area=np.log(d.area), ln_front=np.log(d.frontage_width), ln_road=np.log(d.road_width), fos=d.frontage_width / np.sqrt(d.area))
    out = {}
    for g, mk in [("Nhà", d.property_type_name != "Đất"), ("Đất", d.property_type_name == "Đất")]:
        hh = d[mk].replace([np.inf, -np.inf], np.nan).dropna(subset=["ln_area", "ln_front", "ln_road", "fos"])
        out[g] = dict(n=len(hh), A=vif(hh[["ln_area", "ln_front", "ln_road"]]), B=vif(hh[["ln_area", "fos", "ln_road"]]))
    return out
R5o, R5n = r5(OLD), r5(NEW)
saved5 = json.load(open("results/w1/r5_results.json", encoding="utf-8"))
ok5 = all(R5o[g]["n"] == saved5[g]["n"] and np.allclose(R5o[g]["A"], saved5[g]["A"]) and np.allclose(R5o[g]["B"], saved5[g]["B"]) for g in ["Nhà", "Đất"])
say(f"VIF: code chép tái hiện đúng results/w1/r5_results.json (df_scope cũ): {ok5}")
for g in ["Nhà", "Đất"]:
    cmp("VIF (cách R5 tuần 1, cột gốc chưa làm sạch)", f"{g}: n", R5o[g]["n"], R5n[g]["n"])
    for s_, nm_ in [("A", ["ln diện tích", "ln mặt tiền", "ln độ rộng đường"]), ("B", ["ln diện tích", "mặt tiền/√diện tích", "ln độ rộng đường"])]:
        for i, v in enumerate(nm_):
            cmp("VIF (cách R5 tuần 1, cột gốc chưa làm sạch)", f"{g}: bộ {s_}, {v}", round(R5o[g][s_][i], 3), round(R5n[g][s_][i], 3))

# =============== 7. Bản đồ đơn vị ===============
wards = gpd.read_file("data/interim/wards_danang_47.gpkg").to_crs(32649)
ug = gpd.read_file("data/interim/units_geom_p1.gpkg").to_crs(32649)
loc = pd.read_parquet("data/interim/listing_location_p1.parquet")
lv = loc.muc_vi_tri.value_counts(normalize=True); ld = loc.ly_do.value_counts()
fig, ax = plt.subplots(figsize=(10, 10))
wards.plot(ax=ax, color="#f1f0ec", edgecolor="#a9a8a0", linewidth=0.5)
COLS = {"exact": (C1, "Khớp tên trong phường"), "giap_ranh": (C2, "Giáp ranh (< 300 m ngoài phường)"), "ref": (C3, "Khớp theo số hiệu đường (ref)")}
for k, (c, lb) in COLS.items():
    s = ug[ug.ly_do == k]
    if len(s): s.plot(ax=ax, color=c, linewidth=1.1)
ax.legend([Line2D([], [], color=COLS[k][0], lw=2.5) for k in COLS],
          [f"{COLS[k][1]}: {vn(int((ug.ly_do == k).sum()))} đơn vị, {vn(int(ld.get(k, 0)))} tin" for k in COLS], loc="lower left", frameon=True, fontsize=9)
note = (f"Tin ở mức đường × phường: {vn(int((loc.muc_vi_tri == 'duong_phuong').sum()))} ({pct(lv.get('duong_phuong', 0))})\n"
        f"Tin chỉ ở mức phường: {vn(int((loc.muc_vi_tri == 'phuong').sum()))} ({pct(lv.get('phuong', 0))}): "
        f"lệch xa {vn(int(ld.get('lech_xa', 0)))}, không khớp {vn(int(ld.get('khong_khop', 0)))}, đường số trùng tên {vn(int(ld.get('so_trung_ten', 0)))}")
ax.text(0.01, 0.99, note, transform=ax.transAxes, va="top", fontsize=9, bbox=dict(facecolor="white", edgecolor=GRID))
ax.set_axis_off(); ax.set_title(f"{vn(len(ug))} đơn vị đường × phường có hình học trên nền 47 phường (df_scope_p1)", loc="left", fontsize=12)
fig.tight_layout(); fig.savefig("figures/fig_p1_units_map.png", dpi=DPI); plt.close(fig)
pd.DataFrame({"ly_do": ld.index, "so_tin": ld.values, "so_don_vi_co_hinh_hoc": [int((ug.ly_do == k).sum()) for k in ld.index]}).to_csv(
    "results/w2/fig_p1_units_map.csv", index=False, encoding="utf-8-sig")
lo_ = pd.read_parquet("data/interim/listing_location.parquet")
for k in ["duong_phuong", "phuong"]:
    cmp("Gắn vị trí", f"Tỉ lệ tin mức {k}", round((lo_.muc_vi_tri == k).mean() * 100, 2), round((loc.muc_vi_tri == k).mean() * 100, 2))
cmp("Gắn vị trí", "Đơn vị có hình học", int(gpd.read_file("data/interim/units_geom.gpkg").shape[0]), len(ug))
cmp("Gắn vị trí", "Điểm lấy mẫu", int(gpd.read_file("data/interim/unit_points.gpkg").shape[0]), int(gpd.read_file("data/interim/unit_points_p1.gpkg").shape[0]))
cmp("Số tin", "Tổng", len(OLD), len(NEW)); cmp("Số tin", "Nhà", int(nha_o.sum()), int((NEW.property_type_name != "Đất").sum()))
cmp("Số tin", "Đất", int((~nha_o).sum()), int((NEW.property_type_name == "Đất").sum()))

C = pd.DataFrame(CMP)
C.to_csv("results/w2/p1_doi_chieu_tuan1.csv", index=False, encoding="utf-8-sig")
say(f"\nBảng đối chiếu tuần 1: {len(C)} dòng → results/w2/p1_doi_chieu_tuan1.csv")
say(C.to_string(index=False))
LOG.close()

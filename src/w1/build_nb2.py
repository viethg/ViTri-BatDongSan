import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
def md(s): C.append(nbf.v4.new_markdown_cell(s.strip("\n")))
def code(s): C.append(nbf.v4.new_code_cell(s.strip("\n")))

md("""
# R1 và R3 — Tỷ lệ có giá trị và phân rã phương sai (Đà Nẵng)

Chỉ đọc `df_scope.parquet` (sau khử trùng lặp) và `data/processed/df_scope_nodedup.parquet` (trước khử trùng lặp); không tải lại dữ liệu.
Phạm vi và định nghĩa xem `src/w1/R2_phieu_du_lieu.ipynb`. Seed = 42. Nhãn hình: tiếng Việt, không dùng tên biến nội bộ.
""")

code("""
import numpy as np, pandas as pd, json
from pathlib import Path
from scipy import sparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

SEED = 42
np.random.seed(SEED)
pd.set_option("display.width", 220, "display.max_columns", 30)
ROOT = Path.cwd(); FIG = ROOT / "figures"; FIG.mkdir(exist_ok=True)

df_scope = pd.read_parquet(ROOT / "df_scope.parquet")
df_nodedup = pd.read_parquet(ROOT / "data/processed/df_scope_nodedup.parquet")
print("df_scope:", f"{len(df_scope):,}", "| df_scope_nodedup:", f"{len(df_nodedup):,}")

plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
INK, MUTED, GRID = "#1f2937", "#6b7280", "#e5e7eb"
fmt = lambda x: f"{x:,.0f}".replace(",", ".")
""")

md("## Sửa nhãn 3 hình cũ: dùng `results/w1/funnel.csv` và `df_scope.parquet` (bỏ tên biến nội bộ khỏi hình)")
md("""
Ba hình R2 được vẽ lại ngay trong `src/w1/R2_phieu_du_lieu.ipynb` (đã sửa nhãn và chạy lại, giữ nguyên tên file); notebook này không vẽ lại chúng.
""")

md("## R1 — Tỷ lệ có giá trị của các cột gốc")
code("""
# Có cột nào phân biệt bán/thuê không? Liệt kê cột có <= 15 giá trị khác nhau và cột có tên gợi ý.
low_card = {c: int(df_scope[c].nunique()) for c in df_scope.columns if df_scope[c].nunique() <= 15}
print("Cột có <= 15 giá trị khác nhau:", low_card)
hint_cols = [c for c in df_scope.columns if any(k in c.lower() for k in ["sale", "rent", "thue", "ban", "type", "transaction"])]
print("Cột có tên gợi ý loại giao dịch:", hint_cols)
print("→ Không có cột nào phân biệt bán/thuê (chỉ có property_type_name là loại hình bất động sản).")
print("\\nproperty_type_name trong df_scope:"); print(df_scope.property_type_name.value_counts().to_string())
print("\\nproperty_type_name trong df_scope_nodedup:"); print(df_nodedup.property_type_name.value_counts().to_string())
""")
code("""
COLS = [("area", "Diện tích (m²)"), ("frontage_width", "Mặt tiền (m)"), ("road_width", "Độ rộng đường (m)"),
        ("floor_count", "Số tầng"), ("bedroom_count", "Số phòng ngủ"), ("bathroom_count", "Số phòng tắm"),
        ("house_depth", "Chiều sâu nhà (m)"), ("house_direction", "Hướng nhà"), ("project_name", "Tên dự án"),
        ("ward_name", "Tên phường"), ("street_name", "Tên đường")]
def has_val(s):
    if s.dtype == object or str(s.dtype).startswith("str"):
        return s.notna() & (s.fillna("").str.strip() != "")
    return s.notna()          # (đã kiểm tra: không có giá trị 0 hay âm trong các cột số)

is_house = df_scope.property_type_name != "Đất"
groups = {"Nhà": is_house, "Đất": ~is_house}
n_grp = {k: int(v.sum()) for k, v in groups.items()}
fill = pd.DataFrame({k: [has_val(df_scope.loc[m, c]).mean() for c, _ in COLS] for k, m in groups.items()},
                    index=[lab for _, lab in COLS])
print("Nhóm Nhà = Nhà + Biệt thự/Nhà liền kề + Shophouse:", n_grp)
print((fill * 100).round(1).to_string())
""")
code("""
fig, ax = plt.subplots(figsize=(7.6, 6.4))
M = fill.to_numpy() * 100
im = ax.imshow(M, cmap="Blues", vmin=0, vmax=100, aspect="auto")
ax.set_xticks([0, 1])
ax.set_xticklabels([f"Nhà\\n(n = {fmt(n_grp['Nhà'])})", f"Đất\\n(n = {fmt(n_grp['Đất'])})"], fontsize=11, color=INK)
ax.xaxis.tick_top(); ax.tick_params(top=False, left=False)
ax.set_yticks(range(len(COLS))); ax.set_yticklabels(fill.index, fontsize=10.5, color=INK)
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        ax.text(j, i, f"{M[i, j]:.1f}%", ha="center", va="center", fontsize=10.5,
                color="white" if M[i, j] > 55 else INK)
for s in ax.spines.values(): s.set_visible(False)
ax.set_xticks(np.arange(-.5, 2, 1), minor=True); ax.set_yticks(np.arange(-.5, len(COLS), 1), minor=True)
ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)
ax.set_title(f"Tỷ lệ tin có giá trị theo từng thông tin ({fmt(len(df_scope))} tin sau lọc)", loc="left", fontsize=12.5,
             color=INK, fontweight="bold", pad=44)
fig.text(0.01, 0.012, "Diện tích, tên phường và tên đường đạt 100% vì đã được dùng làm điều kiện lọc.", fontsize=8.5, color=MUTED)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(FIG / "fig2_fillrate.png", dpi=220); plt.close(fig)
print("Đã lưu fig2_fillrate.png")
""")

md("""
## R3 — Phân rã phương sai
y = ln(giá/m², triệu đồng). Biến kiểm soát: ln(diện tích) (đã trừ trung bình) và loại hình (4 loại).
Không dùng `statsmodels`: tự tính hồi quy tối thiểu bình phương bằng numpy (giải phương trình chuẩn, giả nghịch đảo) và ANOVA lồng
theo tổng bình phương tuần tự (quận → phường → đường×phường). Phường lồng trong quận (đã kiểm tra: không phường nào nằm ở hai quận),
đường×phường lồng trong phường; vì vậy R² khi thêm "phường" bằng R² khi thêm "quận + phường".
""")
code("""
def prep(d):
    d = d.reset_index(drop=True)
    y = np.log(d.price_vnd.to_numpy() / d.area.to_numpy() / 1e6)
    lnA = np.log(d.area.to_numpy()); lnA = lnA - lnA.mean()
    t = pd.factorize(d.property_type_name)[0]
    dist = pd.factorize(d.district_name)[0]
    ward_key = d.district_name + "|" + d.ward_name
    ward = pd.factorize(ward_key)[0]
    street = pd.factorize(d.street_name.str.strip().str.lower())[0]
    unit = pd.factorize(ward_key + "|" + d.street_name.str.strip().str.lower())[0]
    return dict(y=y, lnA=lnA, t=t, dist=dist, ward=ward, street=street, unit=unit, n=len(d))

def dum(codes):
    k = codes.max() + 1
    return sparse.csr_matrix((np.ones(len(codes)), (np.arange(len(codes)), codes)), shape=(len(codes), k))

def fit(P, blocks):
    n = P["n"]
    base = sparse.hstack([sparse.csr_matrix(np.ones((n, 1))), dum(P["t"])[:, 1:], sparse.csr_matrix(P["lnA"][:, None])] + blocks).tocsr()
    G = (base.T @ base).toarray(); b = base.T @ P["y"]
    w, V = np.linalg.eigh(G)
    keep = w > w.max() * 1e-9
    beta = V[:, keep] @ ((V[:, keep].T @ b) / w[keep])
    res = P["y"] - base @ beta
    return dict(rss=float(res @ res), rank=int(keep.sum()))

def run(d, name):
    P = prep(d); n = P["n"]; y = P["y"]
    tss = float(((y - y.mean()) ** 2).sum())
    nU = int(P["unit"].max() + 1)
    sz = np.bincount(P["unit"])
    info = dict(n=n, n_district=int(P["dist"].max()+1), n_ward=int(P["ward"].max()+1), n_street=int(P["street"].max()+1),
                n_unit=nU, mean_per_unit=float(n / nU), median_per_unit=float(np.median(sz)), units_ge10=int((sz >= 10).sum()),
                units_eq1=int((sz == 1).sum()))
    M = {
        "Chỉ biến kiểm soát": fit(P, []),
        "+ Quận": fit(P, [dum(P["dist"])]),
        "+ Phường": fit(P, [dum(P["ward"])]),
        "+ Đường": fit(P, [dum(P["ward"]), dum(P["street"])]),
        "+ Đường×phường": fit(P, [dum(P["unit"])]),
    }
    rows = []
    for k, m in M.items():
        r2 = 1 - m["rss"] / tss
        adj = 1 - (1 - r2) * (n - 1) / (n - m["rank"])
        rows.append(dict(mô_hình=k, số_tham_số=m["rank"], R2=r2, R2_điều_chỉnh=adj))
    tab = pd.DataFrame(rows)
    exp_rank = nU + len(np.unique(P["t"]))          # span(đơn vị) gồm hằng số; thêm (loại-1) và ln(diện tích)
    info["rank_check"] = (M["+ Đường×phường"]["rank"], exp_rank)
    # ANOVA lồng, tuần tự, trên phần dư sau khi kiểm soát
    r = {k: v["rss"] for k, v in M.items()}; rk = {k: v["rank"] for k, v in M.items()}
    ss = {"Quận": r["Chỉ biến kiểm soát"] - r["+ Quận"], "Phường": r["+ Quận"] - r["+ Phường"],
          "Đường×phường": r["+ Phường"] - r["+ Đường×phường"]}
    df_ = {"Quận": rk["+ Quận"] - rk["Chỉ biến kiểm soát"], "Phường": rk["+ Phường"] - rk["+ Quận"],
           "Đường×phường": rk["+ Đường×phường"] - rk["+ Phường"]}
    base_ss = r["Chỉ biến kiểm soát"]                      # phương sai còn lại của y sau khi kiểm soát
    mse = r["+ Đường×phường"] / (n - rk["+ Đường×phường"])
    raw = {k: ss[k] / base_ss for k in ss}; raw["Phần còn lại"] = r["+ Đường×phường"] / base_ss
    cor = {k: (ss[k] - df_[k] * mse) / base_ss for k in ss}; cor["Phần còn lại"] = 1 - sum(cor.values())
    info["controls_share_of_total"] = 1 - base_ss / tss
    info["df"] = df_
    return dict(name=name, info=info, table=tab, raw=raw, cor=cor)

RES = {}
for nm, d in [("trước", df_nodedup), ("sau", df_scope)]:
    RES[nm] = run(d, nm)
    I = RES[nm]["info"]
    print(f"\\n=== Khử trùng lặp: {nm} | n = {I['n']:,} ===")
    print({k: I[k] for k in ["n_district", "n_ward", "n_street", "n_unit"]}, "| tin/đơn vị: TB =", round(I["mean_per_unit"], 1),
          "trung vị =", I["median_per_unit"], "| đơn vị >= 10 tin:", I["units_ge10"], "| đơn vị chỉ 1 tin:", I["units_eq1"])
    print("Kiểm tra hạng (thực, kỳ vọng):", I["rank_check"], "| biến kiểm soát giải thích", f"{I['controls_share_of_total']:.1%}", "phương sai của y")
    print(RES[nm]["table"].round(4).to_string(index=False))
""")
code("""
for nm in ["trước", "sau"]:
    R = RES[nm]
    print(f"\\n=== Phân rã phương sai (phần phương sai còn lại sau khi kiểm soát) | khử trùng lặp: {nm} ===")
    out = pd.DataFrame({"thô (tổng bình phương tuần tự)": R["raw"], "đã trừ phần ngẫu nhiên": R["cor"]}) * 100
    print(out.round(1).to_string())
""")
code("""
# Hình: cột xếp chồng, hai lần chạy cạnh nhau (dùng phần đã trừ phần ngẫu nhiên)
parts = ["Quận", "Phường", "Đường×phường", "Phần còn lại"]
colors = {"Quận": "#c6dbef", "Phường": "#6baed6", "Đường×phường": "#2171b5", "Phần còn lại": "#c7c9cc"}
txtc = {"Quận": INK, "Phường": INK, "Đường×phường": "white", "Phần còn lại": INK}
labels = [f"Trước khử trùng lặp\\n(n = {fmt(RES['trước']['info']['n'])})", f"Sau khử trùng lặp\\n(n = {fmt(RES['sau']['info']['n'])})"]
fig, ax = plt.subplots(figsize=(8.4, 6.2))
x = np.arange(2); bottoms = np.zeros(2)
for p in parts:
    vals = np.array([RES["trước"]["cor"][p], RES["sau"]["cor"][p]]) * 100
    ax.bar(x, vals, bottom=bottoms, color=colors[p], width=0.5, edgecolor="white", linewidth=2, label=p)
    for xi, v, b in zip(x, vals, bottoms):
        ax.text(xi, b + v / 2, f"{v:.1f}%", ha="center", va="center", fontsize=11.5, color=txtc[p], fontweight="bold")
    bottoms += vals
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=11, color=INK)
ax.set_ylim(0, 100); ax.set_ylabel("Phần phương sai của ln(giá/m²) (%)", color=MUTED)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%")); ax.tick_params(colors=MUTED)
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
h, l = ax.get_legend_handles_labels()
ax.legend(h[::-1], l[::-1], loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=10.5)
ax.set_title("Giá/m² khác nhau chủ yếu do đâu?", loc="left", fontsize=13, color=INK, fontweight="bold", pad=12)
c1, c2 = RES["trước"]["info"]["controls_share_of_total"], RES["sau"]["info"]["controls_share_of_total"]
fig.text(0.01, 0.012, f"Tính trên phần phương sai còn lại sau khi loại ảnh hưởng của diện tích và loại hình (chúng giải thích {c1:.0%} và {c2:.0%} tổng phương sai).\\n"
         "Đã trừ phần chênh lệch ngẫu nhiên do có nhiều nhóm nhỏ.", fontsize=8.3, color=MUTED)
fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(FIG / "fig4_variance.png", dpi=220); plt.close(fig)
print("Đã lưu fig4_variance.png")

# lưu số liệu để ghi báo cáo
dump = {nm: dict(info={k: (v if not isinstance(v, tuple) else list(v)) for k, v in RES[nm]["info"].items()},
                 table=RES[nm]["table"].to_dict("records"), raw=RES[nm]["raw"], cor=RES[nm]["cor"]) for nm in RES}
(ROOT / "results/w1/r1_r3_results.json").write_text(json.dumps(dump, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
print("Đã lưu results/w1/r1_r3_results.json")
""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "src/w1/R1_R3_phuong_sai.ipynb")
print("ok", len(C))

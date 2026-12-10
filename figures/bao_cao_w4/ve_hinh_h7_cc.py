# H7: vẽ lại figures/fig_w4_cc_chan_doan_gia_du_an.png (src/w4/cc_chan_doan.py, mục D4a) với tên dự án thay bằng mã DA01, DA02…
# theo trung vị giá/m² giảm dần; bỏ số tin sau tên. Chỉ đọc dữ liệu, không học mô hình. KHÔNG in, KHÔNG lưu tên dự án hay bảng mã ↔ tên.
# Chạy từ thư mục gốc: python figures/bao_cao_w4/ve_hinh_h7_cc.py → figures/bao_cao_w4/H7_cc_gia_theo_du_an.png
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(".").resolve()
co_times = any(f.name == "Times New Roman" for f in font_manager.fontManager.ttflist)
plt.rcParams["font.family"] = "Times New Roman" if co_times else "DejaVu Serif"

# ---------- dữ liệu: đúng như cc_chan_doan.py (phần CV của df_scope_cc, gm = exp(y)) ----------
S = pd.read_parquet(ROOT / "data/processed/df_scope_cc.parquet", columns=["tap", "y", "du_an", "nhom_du_an"])
B = S[S.tap == "cv"].reset_index(drop=True); assert len(B) == 7848
gm = np.exp(B.y.values)
D = pd.DataFrame({"du_an": B.du_an.values, "nhom": B.nhom_du_an.values, "gm": gm})
ten = D.groupby("nhom").du_an.agg(lambda s: s.mode().iloc[0])
G = D.groupby("nhom").agg(n=("gm", "size"), gm_tv=("gm", "median"))
G["co_ten"] = ten.str.len() > 0
G30 = G[(G.n >= 30) & G.co_ten]

# kiểm: khớp bảng đã lưu của cc_chan_doan.py (n và trung vị theo nhóm)
L = pd.read_csv(ROOT / "results/w4/cc_chan_doan_d4_du_an.csv").set_index("nhom")
L30 = L[(L.n >= 30) & (L.du_an.fillna("").str.len() > 0)]
assert set(L30.index) == set(G30.index)
assert (L30.loc[G30.index, "n"].values == G30.n.values).all()
assert np.allclose(L30.loc[G30.index, "gm_tv"].values, G30.gm_tv.values)
print(f"Khớp cc_chan_doan_d4_du_an.csv: {len(G30)} dự án ≥ 30 tin")

# ---------- mã DA theo trung vị giảm dần; hình giữ thứ tự của bản gốc (tăng dần từ dưới lên, mã DA01 ở trên cùng) ----------
G30 = G30.sort_values("gm_tv", ascending=False, kind="mergesort")
G30["ma"] = [f"DA{i:02d}" for i in range(1, len(G30) + 1)]
G30 = G30.iloc[::-1]          # tăng dần, như bản gốc

fig, ax = plt.subplots(figsize=(8, max(4, 0.28 * len(G30))))
data = [D.gm[D.nhom == g].values for g in G30.index]
ax.boxplot(data, vert=False, widths=0.6, showfliers=False, medianprops=dict(color="#1f4e79", lw=2), boxprops=dict(color="#555"),
           whiskerprops=dict(color="#555"), capprops=dict(color="#555"))
ax.set_yticks(range(1, len(G30) + 1)); ax.set_yticklabels(G30.ma.tolist(), fontsize=8)
ax.axvline(np.median(gm), color="#c0504d", ls="--", lw=1, label=f"trung vị toàn bộ chung cư ({np.median(gm):.0f} triệu/m²)")
ax.set_xscale("log"); TK = [15, 20, 30, 50, 70, 100, 150, 200, 300]
ax.set_xticks(TK); ax.set_xticklabels([str(t) for t in TK]); ax.minorticks_off()
ax.set_xlabel("Giá/m² (triệu đồng/m², thang log)"); ax.set_ylabel("Mã dự án (DA01 = trung vị giá cao nhất)")
ax.set_title("Giá/m² chung cư theo dự án (phần CV, dự án ≥ 30 tin; hộp = p25–p75, râu = 1,5 IQR)", fontsize=10)
ax.legend(fontsize=8, loc="lower right"); ax.grid(axis="x", alpha=.3); fig.tight_layout()
OUT = ROOT / "figures/bao_cao_w4/H7_cc_gia_theo_du_an.png"
fig.savefig(OUT, dpi=200); plt.close(fig)
tv = G30.gm_tv.values
print(f"Đã lưu {OUT}; trung vị giá/m² theo dự án từ {tv.min():.1f} đến {tv.max():.1f} triệu/m²; trung vị chung {np.median(gm):.1f}")

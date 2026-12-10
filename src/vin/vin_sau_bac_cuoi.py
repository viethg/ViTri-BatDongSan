# Vinhomes: phân tích sau bậc cuối c3 trên PHẦN CV (kịch bản chính) + hai hình báo cáo. Phép mô tả. Chỉ dùng mã tên (ĐT/PK) trên hình.
# Chạy: python src/vin/vin_sau_bac_cuoi.py → results/vin/log_vin_sau_bac_cuoi.txt, vin_sai_so_nhom.csv, figures/fig_vin_thang.png, figures/fig_vin_phuong_sai.png
import sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, "src/w4"); sys.path.insert(0, "src/w2")
from w6_phan_ra import phan_ra
import g2_b1_lib as G
LOG = open("results/vin/log_vin_sau_bac_cuoi.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)
S = pd.read_parquet("data/processed/df_scope_vin.parquet", columns=["id", "tinh", "phan_khu", "dai_do_thi", "nhom_pk", "quang_cao", "y"]).set_index("id")
o = pd.read_parquet("results/vin/oof/c3__chinh.parquet").set_index("id"); B = S.loc[o.index]
y, p = o.y.values, o.pred.values; a = np.abs(np.exp(p - y) - 1); e = np.exp(p - y) - 1
Mg, _ = phan_ra(pd.DataFrame({"unit_cv": B.phan_khu.values, "nhom_don_vi": B.nhom_pk.values}), y, {"c3": p}); r = Mg.iloc[0]
say(f"c3, phần CV kịch bản chính ({len(y):,} tin): G* giữa phân khu {r.giua:.4f} [{r.giua_lo:.4f}; {r.giua_hi:.4f}] + trong {r.trong:.4f}; phần giữa {r.phan_giua_pct:.1f}%")
rows = []
def nhom(ten, m):
    if m.sum() < 30:
        rows.append(dict(nhom=ten, n=int(m.sum()))); say(f"  {ten}: n {int(m.sum())} (< 30, chỉ báo n)"); return
    rows.append(dict(nhom=ten, n=int(m.sum()), MdAPE=np.median(a[m]) * 100, MdPE=np.median(e[m]) * 100, PPE10=(a[m] < .1).mean() * 100))
    say(f"  {ten}: n {int(m.sum()):,} | MdAPE {rows[-1]['MdAPE']:.2f}% | MdPE {rows[-1]['MdPE']:+.2f}% | PPE10 {rows[-1]['PPE10']:.1f}%")
for t in ["Hà Nội", "Hồ Chí Minh", "Hưng Yên"]: nhom(f"tỉnh {t}", (B.tinh == t).values)
nhom("tin quảng cáo mở bán", B.quang_cao.values == 1); nhom("tin thường", B.quang_cao.values == 0)
q = np.quantile(p, np.linspace(0, 1, 11)); d = np.clip(np.searchsorted(q, p, side="right") - 1, 0, 9)
for k in range(10): nhom(f"thập phân vị giá đoán {k + 1} ({np.exp(q[k]):.0f}–{np.exp(q[k + 1]):.0f} tr/m²)", d == k)
pd.DataFrame(rows).to_csv("results/vin/vin_sai_so_nhom.csv", index=False, encoding="utf-8-sig")

# ---------- hình 1: thang c0–c5, kịch bản chính (CV) + tập khóa của c3 ----------
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
T = pd.read_csv("results/vin/vin_thang.csv", encoding="utf-8-sig")
T = T[(T.kich_ban == "chinh")].drop_duplicates("bac", keep="last").set_index("bac")
TEN = {"c0": "c0  đặc trưng căn hộ", "c1": "c1  + mức giá khu vực", "c2": "c2  + tọa độ", "c3": "c3  + OSM (bậc cuối)", "c4": "c4  + tinh chỉnh tham số", "c5": "c5  + văn bản"}
GIU = {"c0": True, "c1": False, "c2": False, "c3": True, "c4": False, "c5": False}
BLUE, GRAY, INK, INK2, SURF = "#2a78d6", "#b9b8b2", "#0b0b0b", "#52514e", "#fcfcfb"
fig, ax = plt.subplots(figsize=(7.5, 3.8), dpi=200); fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
bacs = list(TEN)[::-1]; yy = np.arange(len(bacs))
for i, b in enumerate(bacs):
    r_ = T.loc[b]; c = BLUE if GIU[b] else GRAY
    ax.barh(i, r_.MdAPE, height=0.55, color=c, edgecolor=SURF, linewidth=2)
    ax.plot([r_.MdAPE_lo, r_.MdAPE_hi], [i, i], color=INK2, lw=1.2); ax.text(r_.MdAPE_hi + 0.4, i, f"{r_.MdAPE:.1f}%", va="center", color=INK, fontsize=9)
K = pd.read_csv("results/vin/vin_tap_khoa.csv", encoding="utf-8-sig").set_index("bac")
i3 = bacs.index("c3"); ax.plot(K.loc["c3", "MdAPE"], i3, marker="D", ms=8, color="#eb6834", mec=SURF, mew=2, zorder=5, ls="none")
ax.set_yticks(yy, [TEN[b] for b in bacs], color=INK); ax.set_xlabel("Sai số % trung vị của giá/m² (MdAPE, %), KTC 95%", color=INK2)
ax.set_xlim(0, max(T.MdAPE_hi) + 4); ax.grid(axis="x", color="#e6e5e0", lw=0.8); ax.set_axisbelow(True)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
from matplotlib.patches import Patch; from matplotlib.lines import Line2D
ax.legend(handles=[Patch(color=BLUE, label="bậc được giữ (CV)"), Patch(color=GRAY, label="bậc không giữ (CV)"),
                   Line2D([], [], marker="D", ls="none", color="#eb6834", ms=7, label="bậc cuối trên tập kiểm tra cuối")], frameon=False, fontsize=8, loc="lower right")
ax.set_title("Căn hộ chủ đầu tư V: thang mô hình, kịch bản phân khu chưa thấy", color=INK, fontsize=11, loc="left")
fig.tight_layout(); fig.savefig("figures/fig_vin_thang.png", dpi=200, facecolor=SURF); plt.close(fig)

# ---------- hình 2: tách phương sai ----------
V = pd.read_csv("results/vin/vin_phan_ra_pv.csv", encoding="utf-8-sig").set_index("tap")
TAP = [("(A) mọi tin phần CV", "Mọi tin"), ("(B) tin rõ phân khu", "Tin rõ phân khu"), ("(A) Hà Nội", "Hà Nội"), ("(A) Hồ Chí Minh", "TP. HCM")]
C3 = [("dt", "giữa đại đô thị", BLUE), ("pk", "giữa phân khu trong đại đô thị", "#eb6834"), ("trong", "trong phân khu", "#1baf7a")]
fig, ax = plt.subplots(figsize=(7.5, 3.0), dpi=200); fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
for i, (k, ten) in enumerate(TAP[::-1]):
    left = 0
    for c, lab, col in C3:
        v = max(V.loc[k, c], 0); ax.barh(i, v, left=left, height=0.55, color=col, edgecolor=SURF, linewidth=2, label=lab if i == 0 else None)
        if v >= 6: ax.text(left + v / 2, i, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=8.5)
        left += v
ax.set_yticks(range(len(TAP)), [t for _, t in TAP[::-1]], color=INK); ax.set_xlim(0, 100); ax.set_xlabel("Phần phương sai của ln(giá/m²), % (đã trừ phần ảo do nhóm ít tin)", color=INK2)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.28))
ax.set_title("Giá/m² căn hộ chủ đầu tư V khác nhau chủ yếu giữa các đại đô thị", color=INK, fontsize=11, loc="left")
fig.tight_layout(); fig.savefig("figures/fig_vin_phuong_sai.png", dpi=200, facecolor=SURF); plt.close(fig)
say("Đã lưu figures/fig_vin_thang.png, figures/fig_vin_phuong_sai.png")
LOG.close()

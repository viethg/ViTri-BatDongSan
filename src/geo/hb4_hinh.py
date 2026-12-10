# geo_hb: hình. (1) fig_geo_hb_h1_ban_do.png: hành lang thật và giả trên nền điểm tin (màu theo phần dư giá sau đặc điểm BĐS và quận), mỗi thành phố một ô.
# (2) fig_geo_hb_h1_he_so.png: mức chênh % kèm KTC (thật, giả 45°, giả 90°; nửa bề rộng 300/500/800 m).
# (3) fig_geo_hb_h2.png: mức chênh % gần đường sắp có (300/500/1.000 m) và phân phối 200 hệ số giả (500 m).
import sys, pickle
sys.path.insert(0, "src/geo")
from hb_lib import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
VN = FuncFormatter(lambda v, _: f"{v:g}".replace("-", "−").replace(".", ","))
HINH = pickle.load(open(GOC + "h1_hinh.pkl", "rb"))
MAU = {0: "#2a78d6", 45: "#eb6834", 90: "#1baf7a"}
TEN_X = {0: "Hành lang thật", 45: "Giả (xoay 45°)", 90: "Giả (xoay 90°)"}


def xoay(R, tam, goc):
    t = np.deg2rad(goc); M_ = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    return [dict(r, A=tam + M_ @ (r["A"] - tam), B=tam + M_ @ (r["B"] - tam)) for r in R]


def khung_hl(R, w=500):
    out = []
    for r in R:
        for E, O in [(r["A"], r["B"]), (r["B"], r["A"])]:
            u = (E - O) / np.linalg.norm(E - O); n = np.array([-u[1], u[0]])
            out.append(np.array([E + n * w, E + n * w + u * 6000, E - n * w + u * 6000, E - n * w, E + n * w]))
    return out


# ---------- (1) bản đồ ----------
fig, axs = plt.subplots(1, 2, figsize=(11.5, 5.6))
for ax, tp in zip(axs, ["dn", "hcm"]):
    d = nap_dn() if tp == "dn" else nap_hcm()
    hp = ~pd.isna(d["quan"])
    fe = pd.factorize(d["quan"][hp])[0]; G = fe.max() + 1
    from hb_lib import _within
    Z, yd = _within(d["K"][hp], d["y"][hp], fe, np.ones(hp.sum()), G)
    b_ = np.linalg.lstsq(Z, yd, rcond=None)[0]; du = yd - Z @ b_
    tam = HINH[tp]["tam"]; x = (d["x"][hp] - tam[0]) / 1000; yy = (d["yy"][hp] - tam[1]) / 1000
    m = (np.abs(x) < 9) & (np.abs(yy) < 9)
    o = np.argsort(np.abs(du[m]))
    sc = ax.scatter(x[m][o], yy[m][o], c=np.clip(du[m][o], -0.6, 0.6), cmap="RdBu_r", vmin=-0.6, vmax=0.6, s=4, linewidths=0, alpha=0.8)
    for goc in [0, 45, 90]:
        R = HINH[tp]["R"] if goc == 0 else xoay(HINH[tp]["R"], tam, goc)
        for k, P in enumerate(khung_hl(R)):
            ax.plot((P[:, 0] - tam[0]) / 1000, (P[:, 1] - tam[1]) / 1000, color=MAU[goc], lw=1.8 if goc == 0 else 1.2,
                    ls="-" if goc == 0 else "--", label=TEN_X[goc] if k == 0 else None)
        if goc == 0:
            for r in R:
                ax.plot([(r["A"][0] - tam[0]) / 1000, (r["B"][0] - tam[0]) / 1000], [(r["A"][1] - tam[1]) / 1000, (r["B"][1] - tam[1]) / 1000], color="k", lw=2.5)
    px, py = shapely.get_coordinates(shapely.get_exterior_ring(HINH[tp]["poly"] if HINH[tp]["poly"].geom_type == "Polygon" else max(HINH[tp]["poly"].geoms, key=lambda g: g.area))).T
    ax.plot((px - tam[0]) / 1000, (py - tam[1]) / 1000, color="#555", lw=0.8, label="Ranh sân bay")
    ax.set_aspect("equal"); ax.set_xlim(-9, 9); ax.set_ylim(-9, 9)
    ax.set_title(f"{TEN_TP[tp]} ({'sân bay Đà Nẵng' if tp == 'dn' else 'sân bay Tân Sơn Nhất'})", loc="left", fontsize=10)
    ax.set_xlabel("Đông – Tây so với tâm sân bay (km)"); ax.set_ylabel("Bắc – Nam so với tâm sân bay (km)")
    ax.xaxis.set_major_formatter(VN); ax.yaxis.set_major_formatter(VN)
axs[0].legend(frameon=False, fontsize=7.5, loc="lower left")
cb = fig.colorbar(sc, ax=axs, shrink=0.75, pad=0.02); cb.set_label("Phần dư ln(giá/m²) sau đặc điểm BĐS và quận\n(đỏ = đắt hơn dự kiến, xanh = rẻ hơn)")
cb.ax.yaxis.set_major_formatter(VN)
fig.text(0.01, 0.01, "Điểm: tin phần phát triển (Đà Nẵng: tọa độ đơn vị; TP. HCM cũ: tọa độ từng tin). Hành lang: 0–6 km từ đầu đường băng, nửa bề rộng 500 m. Phân tích sau.",
         fontsize=7, color="#555")
fig.savefig("figures/fig_geo_hb_h1_ban_do.png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---------- (2) hệ số H1 ----------
Hs = pd.read_csv(RES + "hb_h1_he_so.csv")
fig, ax = plt.subplots(figsize=(8.5, 4.2))
for i, tp in enumerate([TEN_TP["dn"], TEN_TP["hcm"]]):
    for j, goc in enumerate([0, 45, 90]):
        for k, w in enumerate([300, 500, 800]):
            r = Hs[(Hs.tp == tp) & (Hs.xoay == goc) & (Hs.nua_rong_m == w)]
            if not len(r) or pd.isna(r.pct.iloc[0]):
                continue
            r = r.iloc[0]; xx = i * 4 + j + (k - 1) * 0.22
            ax.errorbar([xx], [r.pct], yerr=[[r.pct - r.pct_lo], [r.pct_hi - r.pct]], fmt="o" if w == 500 else "o", mfc=MAU[goc] if w == 500 else "white",
                        color=MAU[goc], ms=7 if w == 500 else 5, elinewidth=2 if w == 500 else 1, capsize=2)
ax.axhline(0, color="#666", lw=1)
ax.set_xticks([0, 1, 2, 4, 5, 6]); ax.set_xticklabels(["Thật", "Giả 45°", "Giả 90°"] * 2)
for i, tp in enumerate([TEN_TP["dn"], TEN_TP["hcm"]]):
    ax.text(i * 4 + 1, ax.get_ylim()[1], tp, ha="center", va="bottom", fontsize=10)
ax.set_ylabel("Chênh giá/m² trong hành lang so với\nnhóm so sánh cùng vành, cùng quận (%)")
ax.yaxis.set_major_formatter(VN); ax.grid(axis="y", color="#ddd", lw=0.6); ax.set_axisbelow(True)
ax.text(0.99, 0.02, "Điểm đặc: nửa bề rộng 500 m (chính); điểm rỗng: 300 m (trái), 800 m (phải). KTC 95%: bootstrap 1.000 lần theo đơn vị.",
        transform=ax.transAxes, ha="right", fontsize=7, color="#555")
fig.tight_layout(); fig.savefig("figures/fig_geo_hb_h1_he_so.png", dpi=220); plt.close(fig)

# ---------- (3) H2 ----------
H2s = pd.read_csv(RES + "hb_h2_he_so.csv")
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
for i, (tp, ma) in enumerate([(TEN_TP["dn"], "dn"), (TEN_TP["hcm"], "hcm")]):
    for k, ng in enumerate([300, 500, 1000]):
        r = H2s[(H2s.tp == tp) & (H2s.nguong_m == ng)]
        if not len(r) or pd.isna(r.pct.iloc[0]):
            continue
        r = r.iloc[0]; xx = i + (k - 1) * 0.22
        axs[0].errorbar([xx], [r.pct], yerr=[[r.pct - r.pct_lo], [r.pct_hi - r.pct]], fmt="o", color="#2a78d6", mfc="#2a78d6" if ng == 500 else "white",
                        ms=7 if ng == 500 else 5, elinewidth=2 if ng == 500 else 1, capsize=2)
    G = pd.read_parquet(GOC + f"h2/{ma}_gia.parquet")
    r5 = H2s[(H2s.tp == tp) & (H2s.nguong_m == 500)].iloc[0]
    pg = (np.exp(G.beta.values) - 1) * 100
    axs[1].hist(pg, bins=30, alpha=0.55, color="#2a78d6" if ma == "dn" else "#eb6834", label=f"{tp}: 200 lần dịch", edgecolor="white", linewidth=0.5)
    axs[1].axvline(r5.pct, color="#2a78d6" if ma == "dn" else "#eb6834", lw=2.2, label=f"{tp}: vị trí thật (" + f"{r5.pct:+.1f}".replace(".", ",").replace("-", "−") + "%)")
axs[0].axhline(0, color="#666", lw=1); axs[0].set_xticks([0, 1]); axs[0].set_xticklabels([TEN_TP["dn"], TEN_TP["hcm"]])
axs[0].set_ylabel("Chênh giá/m² khi gần đường sắp có so với xa,\ntrong cùng phường (%)"); axs[0].yaxis.set_major_formatter(VN)
axs[0].set_title("Hệ số kèm KTC 95% (đặc: ≤ 500 m; rỗng: 300 m trái, 1.000 m phải)", loc="left", fontsize=9)
axs[0].grid(axis="y", color="#ddd", lw=0.6); axs[0].set_axisbelow(True)
axs[1].set_xlabel("Chênh giá/m² khi gần (≤ 500 m) (%)"); axs[1].set_ylabel("Số lần dịch"); axs[1].xaxis.set_major_formatter(VN)
axs[1].set_title("Phép giả: dịch toàn bộ đường sắp có 2–5 km", loc="left", fontsize=9); axs[1].legend(frameon=False, fontsize=7.5)
fig.tight_layout(); fig.savefig("figures/fig_geo_hb_h2.png", dpi=220); plt.close(fig)
print("đã ghi figures/fig_geo_hb_h1_ban_do.png, fig_geo_hb_h1_he_so.png, fig_geo_hb_h2.png")

# geo_sim2 A: tổng hợp SIMEX Đà Nẵng từ OOF đã lưu (sb1_simex.py). Bootstrap 1.000 lần theo cụm như src/geo/n_lib.boot
# (multinomial seed 42 trên nhóm đơn vị (S1) / phường (S2), cùng ma trận trọng số cho mọi mô hình → so theo cặp).
# Δ(nhiễu) = MdAPE(mô hình có OSM đã nhiễu, trung bình 3 lần) − MdAPE(nền); % còn giữ = Δ(nhiễu)/Δ(0); so cặp Δ(nhiễu) − Δ(0);
# độ dốc theo mỗi 10% xóa / 100 m dời / 10% điểm giả; lệch − ngẫu nhiên cùng p. Ngoại suy về p = −50% chỉ minh họa.
# Ra: results/geo/sb_a_bang.csv, sb_a_cap.csv, figures/fig_geo_sb_simex.png
import sys, os
sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/geo")
import numpy as np, pandas as pd
from eval_lib import load_p1, ROOT
import n_lib

log = n_lib.Log(ROOT / "results/geo/sb1_log_tong_hop.txt")
log("\n===== sb1 tổng hợp =====")
b = load_p1(); b = b[b.tap == "cv"].reset_index(drop=True); y = b.y.values
OO = ROOT / "results/geo/sb1_oof"
MOC = {"i": dict(ten="(i) OSM đứng riêng, đơn vị chưa có tin (S1)", mh="K3_S1", nen="results/geo/e_oof/L0__S1.parquet", cum="nhom_don_vi", geo_n=-14.72),
       "ii": dict(ten="(ii) OSM đứng riêng, phường chưa có tin (S2)", mh="K3_S2", nen="results/geo/e_oof/L0__S2.parquet", cum="phuong", geo_n=-14.23),
       "iii": dict(ten="(iii) OSM thêm sau tọa độ, phường chưa có tin (S2)", mh="L3_S2", nen="results/geo/a_oof/a0_L2__S2.parquet", cum="phuong", geo_n=-3.42)}
KIEU = {"xoa": ("xóa ngẫu nhiên", [0.1, 0.2, 0.4, 0.6], 0.1), "lech": ("xóa lệch (nơi OSM thưa xóa nhiều hơn)", [0.1, 0.2, 0.4, 0.6], 0.1),
        "doi": ("dời điểm", [50, 100, 200], 100), "gia": ("thêm điểm giả", [0.1, 0.2, 0.4], 0.1)}
SEEDS = (42, 43, 44)


def W_cum(cum, B=1000, seed=42):
    cl = pd.factorize(cum)[0]; Kc = cl.max() + 1
    return cl, np.random.default_rng(seed).multinomial(Kc, np.ones(Kc) / Kc, size=B).astype(float)


def bmd(p, cl, W):
    """MdAPE (%) điểm và 1.000 lần bootstrap (trung vị có trọng số, như n_lib.boot.wmed)."""
    ape = np.abs(np.exp(p - y) - 1) * 100
    o = np.argsort(ape); vo = ape[o]; clo = cl[o]; md = np.empty(len(W))
    for i in range(len(W)):
        cw = np.cumsum(W[i][clo]); md[i] = vo[np.searchsorted(cw, cw[-1] / 2)]
    return np.median(ape), md


def ktc(v):
    return np.percentile(v, 2.5), np.percentile(v, 97.5), min(1.0, 2 * min((v >= 0).mean(), (v <= 0).mean()))


rows, cap = [], []
for mk, m in MOC.items():
    cl, W = W_cum(b[m["cum"]].values)
    g = pd.read_parquet(ROOT / m["nen"]); assert (g.scope_row.values == b.scope_row.values).all()
    n0, bn = bmd(g.pred.values, cl, W)
    p0, b0 = bmd(np.load(OO / f"{m['mh']}__p0.npy"), cl, W)
    d0, bd0 = p0 - n0, b0 - bn
    lo, hi, _ = ktc(bd0)
    log(f"{m['ten']}: Δ(0) {d0:.2f} [{lo:.2f}; {hi:.2f}] (geo_n {m['geo_n']}; lệch {d0 - m['geo_n']:+.3f})")
    rows.append(dict(moc=mk, ten_moc=m["ten"], kieu="goc", muc=0, n_lan=1, MdAPE_nen=n0, MdAPE=p0, delta=d0, delta_lo=lo, delta_hi=hi,
                     con_giu_pct=100.0, con_giu_lo=100.0, con_giu_hi=100.0, hieu_so_goc=0.0, hieu_lo=0.0, hieu_hi=0.0, p_hieu=1.0))
    BD = {}
    for k, (tk, muc_ds, don_vi_doc) in KIEU.items():
        xs, ds, dbs = [0.0], [d0], [bd0]
        for muc in muc_ds:
            fs = [OO / f"{m['mh']}__{k}_{muc:g}_s{sd}.npy" for sd in SEEDS]
            fs = [f for f in fs if f.exists()]
            if not fs:
                continue
            r = [bmd(np.load(f), cl, W) for f in fs]
            pt = np.mean([a for a, _ in r]); bb = np.mean([v for _, v in r], 0)
            d, bd = pt - n0, bb - bn
            lo, hi, _ = ktc(bd); h = bd - bd0; hlo, hhi, hp = ktc(h); cg = bd / bd0 * 100
            rows.append(dict(moc=mk, ten_moc=m["ten"], kieu=k, muc=muc, n_lan=len(fs), MdAPE_nen=n0, MdAPE=pt, delta=d, delta_lo=lo, delta_hi=hi,
                             con_giu_pct=d / d0 * 100, con_giu_lo=np.percentile(cg, 2.5), con_giu_hi=np.percentile(cg, 97.5),
                             hieu_so_goc=d - d0, hieu_lo=hlo, hieu_hi=hhi, p_hieu=hp))
            xs.append(muc); ds.append(d); dbs.append(bd); BD[(k, muc)] = (d, bd)
        if len(xs) >= 3:
            xa = np.array(xs); A = np.c_[np.ones(len(xa)), xa]
            coef = np.linalg.lstsq(A, np.c_[ds, np.array(dbs)], rcond=None)[0]
            sl = coef[1] * don_vi_doc; lo, hi, pp = ktc(sl[1:])
            dv = {"xoa": "mỗi 10% xóa", "lech": "mỗi 10% xóa", "doi": "mỗi 100 m dời", "gia": "mỗi 10% điểm giả"}[k]
            cap.append(dict(moc=mk, so_sanh=f"độ dốc Δ {dv}, {tk}", gia_tri=sl[0], lo=lo, hi=hi, p=pp, n_muc=len(xs)))
            if k in ("xoa", "lech"):
                ex = coef[0] + coef[1] * (-0.5); lo, hi, pp = ktc(ex[1:])
                cap.append(dict(moc=mk, so_sanh=f"ngoại suy tuyến tính Δ tại p = −50% (minh họa), {tk}", gia_tri=ex[0], lo=lo, hi=hi, p=pp, n_muc=len(xs)))
    for muc in KIEU["xoa"][1]:
        if ("lech", muc) in BD and ("xoa", muc) in BD:
            v = BD[("lech", muc)][1] - BD[("xoa", muc)][1]; lo, hi, pp = ktc(v)
            cap.append(dict(moc=mk, so_sanh=f"lệch − ngẫu nhiên, p = {int(muc * 100)}%", gia_tri=BD[("lech", muc)][0] - BD[("xoa", muc)][0], lo=lo, hi=hi, p=pp, n_muc=1))
R = pd.DataFrame(rows); C = pd.DataFrame(cap)
n_lib.ghi_csv(R, ROOT / "results/geo/sb_a_bang.csv"); n_lib.ghi_csv(C, ROOT / "results/geo/sb_a_cap.csv")
pd.set_option("display.width", 260)
log(R[["moc", "kieu", "muc", "n_lan", "MdAPE", "delta", "delta_lo", "delta_hi", "con_giu_pct", "con_giu_lo", "con_giu_hi", "hieu_so_goc", "hieu_lo", "hieu_hi"]]
    .round(2).to_string(index=False))
log(C.round(3).to_string(index=False))

# ---------- hình: 3 ô, trục ngang bậc nhiễu, trục dọc % mức giảm còn giữ ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 13})
MAU = {"xoa": "#1f4e79", "lech": "#e6550d", "doi": "#31a354", "gia": "#756bb1"}
TEN = {"xoa": "Xóa ngẫu nhiên", "lech": "Xóa nhiều hơn ở nơi OSM thưa", "doi": "Dời điểm", "gia": "Thêm điểm giả"}
BAC = {"xoa": [0.1, 0.2, 0.4, 0.6], "lech": [0.1, 0.2, 0.4, 0.6], "doi": [50, 100, 200], "gia": [0.1, 0.2, 0.4]}
fig, axes = plt.subplots(1, 3, figsize=(19, 6.6), sharey=True)
for ax, (mk, m) in zip(axes, MOC.items()):
    for k in KIEU:
        g = R[(R.moc == mk) & (R.kieu == k)].sort_values("muc")
        if g.empty:
            continue
        x = [0] + [BAC[k].index(v) + 1 for v in g.muc]
        yv = [100] + list(g.con_giu_pct); lo = [100] + list(g.con_giu_lo); hi = [100] + list(g.con_giu_hi)
        ax.plot(x, yv, "-o", color=MAU[k], lw=2.2, ms=7, label=TEN[k])
        ax.fill_between(x, lo, hi, color=MAU[k], alpha=.10)
    ax.axhline(100, color="#888", lw=1, ls=":"); ax.axhline(0, color="k", lw=.8)
    ax.set_xticks(range(5))
    ax.set_xticklabels(["gốc", "xóa 10%\ndời 50 m\nthêm 10%", "xóa 20%\ndời 100 m\nthêm 20%", "xóa 40%\ndời 200 m\nthêm 40%", "xóa 60%"], fontsize=11)
    g0 = R[(R.moc == mk) & (R.kieu == "goc")].iloc[0]
    ax.set_title(f"{m['ten']}\n(100% = giảm {abs(g0.delta):.1f} điểm %)".replace(".", ","), fontsize=13)
    ax.grid(alpha=.3)
axes[0].set_ylabel("Phần mức giảm MdAPE nhờ tiện ích OSM\ncòn giữ được (%)")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=4, fontsize=13, frameon=False)
fig.suptitle("Làm tiện ích OSM tệ đi thì mức giảm sai số còn lại bao nhiêu (Đà Nẵng, kiểm định chéo)", fontsize=15)
fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(ROOT / "figures/fig_geo_sb_simex.png", dpi=200); plt.close(fig)
log("sb1 tổng hợp xong")

# geo_d tổng hợp. D1: bảng độ thưa bốn bộ (Đà Nẵng đọc từ results/w4/thua/ + OOF w2, không chạy lại; TP. HCM Kaggle; TP. HCM, Hà Nội HF),
# K5 − K1 kèm KTC bootstrap 1.000 lần theo nhóm đơn vị (seed 42). D2: ở 100%, tách K5 − K1 theo n = số tin học cùng phường; k của bộ mã hóa;
# đường k/(n+k) chuẩn hóa về nhóm n nhỏ nhất (chỉ so dạng). Hình fig_geo_d1_thua_ba_tp.png, fig_geo_d2_k_n.png.
# Chạy: python src/geo/d2_tong_hop.py (sau d0_chay.py)
import sys, os
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import d_lib as D
from eval_lib import read_oof
NFC = D.NFC

OO = "results/geo/d_oof/"
SUF = sys.argv[1] if len(sys.argv) > 1 else ""        # "" = fold seed 42 (chính); "_s43", "_s44" = đuôi (không có Đà Nẵng)
TEN = {"dn": "Đà Nẵng", "kg": "TP. HCM (Kaggle, có tọa độ)", "hcm": "TP. HCM (HF, không tọa độ)", "hn": "Hà Nội (HF, không tọa độ)"}
pct3 = lambda p: f"{int(round(p * 100)):03d}"


# ---------- nạp ----------
def nap_dn():
    g = pd.read_parquet("results/w2/groups_p1.parquet", columns=["scope_row", "id", "unit_cv", "phuong", "nhom_don_vi"])
    f = pd.read_parquet("results/w2/folds_p1.parquet", columns=["scope_row", "id", "tap", "fold_don_vi_s42"])
    assert (g.scope_row.values == f.scope_row.values).all()
    cv = (f.tap == "cv").values
    k = g[cv].reset_index(drop=True); k["fold"] = f.fold_don_vi_s42.values[cv]
    q = pd.read_parquet("data/processed/df_scope_p1.parquet", columns=["id", "district_name"], filters=[("id", "in", k.id.tolist())])
    k["quan"] = q.set_index("id").loc[k.id.values].district_name.map(NFC).values
    P = {}
    for m in ["L0", "K1", "K2", "K3", "K4", "K5"]:
        for p in D.MUC:
            if p == 1.0:
                fn = f"results/w2/oof_p1/{'v5' if m == 'K5' else 'w4_2a_' + m}__fold_don_vi_s42.parquet"
            else:
                fn = f"results/w4/thua/oof/w6_thua_{m}_p{pct3(p)}__fold_don_vi_s42.parquet"
            o = (read_oof(fn) if not P else pd.read_parquet(fn)).set_index("scope_row").loc[k.scope_row.values]   # md5 đầu vào kiểm một lần
            if "y" not in k:
                k["y"] = o.y.values
            assert np.allclose(o.y.values, k.y.values)
            P[(m, p)] = o.pred.values
    k = k.rename(columns={"nhom_don_vi": "nhom"})
    mu = pd.read_csv("results/w4/thua/muc.csv", encoding="utf-8-sig"); mu = mu[mu.seed == 42]
    return k, P, {r.muc: r._asdict() for r in mu.itertuples()}


def nap(tp):
    k = pd.read_parquet(OO + f"{tp}_khung{SUF}.parquet"); P = {}; MU = {}
    for p in D.MUC:
        f = f"results/geo/d_muc/{tp}_p{pct3(p)}{SUF}.csv"
        if os.path.exists(f):
            MU[p] = pd.read_csv(f, encoding="utf-8-sig").iloc[0].to_dict()
        for m in ["L0", "K1", "K2", "K3", "K5"]:
            fn = OO + f"{tp}_{m}_p{pct3(p)}{SUF}.parquet"
            if os.path.exists(fn):
                o = pd.read_parquet(fn); assert (o.id.values == k.id.values).all() and np.allclose(o.y.values, k.y.values)
                P[(m, p)] = o.pred.values
    return k, P, MU


BO = {}
for tp in (["dn"] if not SUF else []) + ["kg", "hcm", "hn"]:
    try:
        BO[tp] = nap_dn() if tp == "dn" else nap(tp)
        print(f"{TEN[tp]}: {len(BO[tp][0]):,} tin, {BO[tp][0].nhom.nunique():,} nhóm đơn vị, {len(BO[tp][1])} OOF")
    except Exception as e:
        print(f"KHÔNG nạp được {tp}: {e}")

# ---------- D1 ----------
rows = []
for tp, (k, P, MU) in BO.items():
    y = k.y.values; cl, W = D.trong_so(k.nhom.values)
    for p in D.MUC:
        if ("K1", p) not in P or ("K5", p) not in P:
            print(f"  thiếu {tp} mức {p:.0%}"); continue
        r = dict(thanh_pho=TEN[tp], ma=tp, muc_pct=p * 100)
        mu = MU.get(p, {})
        r |= {c: mu.get(c) for c in ["so_nhom", "tin_hoc_min", "tin_hoc_max", "tin_kt_phuong_khong_con_tin_hoc"]}
        for m in ["L0", "K1", "K2", "K3", "K4", "K5"]:
            if (m, p) in P:
                cs = D.chi_so(y, P[(m, p)]); r[f"R2_{m}"] = cs["R2"]; r[f"MdAPE_{m}"] = cs["MdAPE"]
        b5, b1 = D.r2_boot(y, P[("K5", p)], cl, W), D.r2_boot(y, P[("K1", p)], cl, W)
        a5, a1 = (np.abs(np.exp(P[(m, p)] - y) - 1) * 100 for m in ["K5", "K1"])
        m5, m1 = D.tv_boot(a5, cl, W), D.tv_boot(a1, cl, W)
        r |= dict(dR2_K5_K1=r["R2_K5"] - r["R2_K1"], dR2_lo=np.percentile(b5 - b1, 2.5), dR2_hi=np.percentile(b5 - b1, 97.5),
                  dMdAPE_K5_K1=r["MdAPE_K5"] - r["MdAPE_K1"], dMdAPE_lo=np.percentile(m5 - m1, 2.5), dMdAPE_hi=np.percentile(m5 - m1, 97.5))
        for m in ["K1", "K2", "K3", "K5"]:
            if f"R2_{m}" in r:
                r[f"dR2_{m}_L0"] = r[f"R2_{m}"] - r["R2_L0"]
        rows.append(r)
T1 = pd.DataFrame(rows)
T1.to_csv(f"results/geo/d1_thua_ba_tp{SUF}.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
print("\nD1: K5 − K1 theo mức (KTC 95% bootstrap theo nhóm đơn vị):")
print(T1[["ma", "muc_pct", "so_nhom", "tin_hoc_min", "tin_hoc_max", "R2_L0", "R2_K1", "R2_K5", "MdAPE_K1", "MdAPE_K5",
          "dR2_K5_K1", "dR2_lo", "dR2_hi", "dMdAPE_K5_K1", "dMdAPE_lo", "dMdAPE_hi"]].round(4).to_string(index=False))
print("\nD1: từng dạng so với L0 (ΔR², điểm):")
print(T1[["ma", "muc_pct"] + [c for c in ["dR2_K1_L0", "dR2_K2_L0", "dR2_K3_L0", "dR2_K5_L0"] if c in T1]].round(4).to_string(index=False))
if "dn" in BO:
    dc = pd.read_csv("results/w4/thua/duong_cong_thua.csv", encoding="utf-8-sig")
    for p in D.MUC:
        rr = dc[dc.phep == f"K5 − K1 @ {p:.0%}"]
        t = T1[(T1.ma == "dn") & (T1.muc_pct == p * 100)]
        if len(rr) and len(t):
            print(f"  Kiểm Đà Nẵng {p:.0%}: duong_cong_thua.csv ΔR² {rr.dR2.iloc[0]:+.4f} [{rr.lo.iloc[0]:+.4f}; {rr.hi.iloc[0]:+.4f}] | "
                  f"tính lại {t.dR2_K5_K1.iloc[0]:+.4f} [{t.dR2_lo.iloc[0]:+.4f}; {t.dR2_hi.iloc[0]:+.4f}]")

# ---------- D2 ----------
rows2, KK = [], {}
for tp, (k, P, MU) in BO.items():
    if ("K1", 1.0) not in P or ("K5", 1.0) not in P:
        continue
    y = k.y.values; cl, W = D.trong_so(k.nhom.values); fold = k.fold.values; ph = k.phuong.values
    c_all = pd.Series(ph).map(pd.Series(ph).value_counts()).values
    c_f = pd.Series(list(zip(ph, fold))).map(pd.Series(list(zip(ph, fold))).value_counts()).values
    n = c_all - c_f                                           # số tin phần học cùng phường (ngoài fold) của tin kiểm tra
    ks = []
    for f in sorted(np.unique(fold)):
        tr = fold != f
        ks.append(D.k_cua(y[tr] - y[tr].mean(), ph[tr]) if tp == "kg" else D.k_phuong_loc(k.quan.values[tr], ph[tr], y[tr]))
    kk = float(np.mean(ks)); KK[tp] = (kk, min(ks), max(ks))
    nhom = np.full(len(n), "", dtype=object)
    z = n == 0
    if z.any():
        nhom[z] = "n = 0"
    q = pd.qcut(n[~z], 5, duplicates="drop")
    nhom[~z] = [f"{iv.left:.0f}–{iv.right:.0f}" for iv in q]
    thu_tu = (["n = 0"] if z.any() else []) + [f"{iv.left:.0f}–{iv.right:.0f}" for iv in q.categories]
    se1, se5 = (y - P[("K1", 1.0)]) ** 2, (y - P[("K5", 1.0)]) ** 2
    se0 = (y - P[("L0", 1.0)]) ** 2 if ("L0", 1.0) in P else None
    a1, a5 = (np.abs(np.exp(P[(m, 1.0)] - y) - 1) * 100 for m in ["K1", "K5"])
    for g in thu_tu:
        m = nhom == g
        d = D.tb_boot(se5 - se1, cl, W, m); dm = D.tv_boot(a5, cl, W, m) - D.tv_boot(a1, cl, W, m)
        r = dict(thanh_pho=TEN[tp], ma=tp, nhom_n=g, so_tin=int(m.sum()), so_nhom_dv=int(len(np.unique(cl[m]))), n_trung_vi=float(np.median(n[m])),
                 n_min=int(n[m].min()), n_max=int(n[m].max()), k_phuong=kk,
                 dMSE_K5_K1=float((se5 - se1)[m].mean()), dMSE_lo=np.percentile(d, 2.5), dMSE_hi=np.percentile(d, 97.5),
                 dMdAPE_K5_K1=float(np.median(a5[m]) - np.median(a1[m])), dMdAPE_lo=np.percentile(dm, 2.5), dMdAPE_hi=np.percentile(dm, 97.5),
                 MSE_K1=float(se1[m].mean()), MdAPE_K1=float(np.median(a1[m])))
        if se0 is not None:
            r["dMSE_K1_L0_phu"] = float((se1 - se0)[m].mean())
        rows2.append(r)
T2 = pd.DataFrame(rows2)
for tp in T2.ma.unique():
    s = T2.ma == tp; t = T2[s]
    w = KK[tp][0]
    sh = w / (t.n_trung_vi + w)
    T2.loc[s, "duong_k_n"] = t.dMSE_K5_K1.iloc[0] * sh / sh.iloc[0]
T2.to_csv(f"results/geo/d2_k_n{SUF}.csv", index=False, encoding="utf-8-sig")
print("\nk cấp phường của bộ mã hóa (trung bình 5 fold [min; max]): " + "; ".join(f"{TEN[t]} {a:.1f} [{b:.1f}; {c:.1f}]" for t, (a, b, c) in KK.items()))
print("\nD2 (mức 100%): K5 − K1 theo n = số tin học cùng phường:")
print(T2[["ma", "nhom_n", "so_tin", "so_nhom_dv", "n_trung_vi", "MSE_K1", "dMSE_K5_K1", "dMSE_lo", "dMSE_hi", "duong_k_n", "MdAPE_K1",
          "dMdAPE_K5_K1", "dMdAPE_lo", "dMdAPE_hi"] + (["dMSE_K1_L0_phu"] if "dMSE_K1_L0_phu" in T2 else [])].round(4).to_string(index=False))
for tp in T2.ma.unique():
    t = T2[T2.ma == tp]; v = t.dMSE_K5_K1.values
    print(f"  {TEN[tp]}: Δ nhóm n nhỏ nhất / nhóm n lớn nhất = {v[0] / v[-1]:.2f}; |Δ| giảm đơn điệu theo n: "
          f"{'có' if all(np.diff(np.abs(v)) < 0) else 'không'}")

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
plt.rcParams.update({"font.size": 12})
MAU = {"dn": "#2b6cb0", "kg": "#dd6b20", "hcm": "#2f855a", "hn": "#805ad5"}
DAU = {"dn": "o", "kg": "s", "hcm": "^", "hn": "D"}; NET = {"dn": "-", "kg": "-", "hcm": "--", "hn": ":"}
vn = lambda f: FuncFormatter(lambda v, _: f.format(v).replace(".", ","))
fig, axs = plt.subplots(1, 2, figsize=(14, 5.6))
for tp in T1.ma.unique():
    t = T1[T1.ma == tp].sort_values("muc_pct")
    for ax, c, lo, hi in [(axs[0], "dR2_K5_K1", "dR2_lo", "dR2_hi"), (axs[1], "dMdAPE_K5_K1", "dMdAPE_lo", "dMdAPE_hi")]:
        ax.plot(t.muc_pct, t[c], NET[tp], marker=DAU[tp], color=MAU[tp], lw=2, ms=8, label=TEN[tp])
        ax.fill_between(t.muc_pct, t[lo], t[hi], color=MAU[tp], alpha=.12, lw=0)
for ax, yl, f in [(axs[0], "ΔR² của K5 − K1 (dương là tốt)", "{:+.2f}"), (axs[1], "ΔMdAPE của K5 − K1 (điểm %, âm là tốt)", "{:+.0f}")]:
    ax.set_xscale("log"); ax.set_xticks([2, 10, 25, 100], ["2%", "10%", "25%", "100%"]); ax.minorticks_off()
    ax.axhline(0, color="#52606d", lw=.8); ax.grid(alpha=.3); ax.set_ylabel(yl); ax.yaxis.set_major_formatter(vn(f))
    ax.set_xlabel("Phần nhóm đơn vị còn dữ liệu giá để học (thang log)")
axs[0].set_title("Thêm dạng vị trí ngoài mức giá khu vực: R²"); axs[1].set_title("Thêm dạng vị trí ngoài mức giá khu vực: MdAPE")
axs[0].legend(fontsize=10, loc="upper right")
fig.suptitle("Đường cong độ thưa ở ba thành phố (phần CV, đơn vị chưa thấy; dải: KTC 95%). HF: chỉ thêm cờ gần biển", fontsize=12)
fig.tight_layout(); fig.savefig(f"figures/fig_geo_d1_thua_ba_tp{SUF}.png", dpi=200); plt.close(fig)

tps = list(T2.ma.unique())
fig, axs = plt.subplots(1, len(tps), figsize=(4.6 * len(tps), 4.8), squeeze=False); axs = axs[0]
for ax, tp in zip(axs, tps):
    t = T2[T2.ma == tp]; x = t.n_trung_vi.values
    ax.errorbar(x, t.dMSE_K5_K1, yerr=[t.dMSE_K5_K1 - t.dMSE_lo, t.dMSE_hi - t.dMSE_K5_K1], fmt=DAU[tp], color=MAU[tp], ms=8, capsize=4,
                label="Δ đo được (KTC 95%)")
    xx = np.linspace(x.min(), x.max(), 200); kk = KK[tp][0]
    ax.plot(xx, t.dMSE_K5_K1.iloc[0] * (kk / (xx + kk)) / (kk / (x[0] + kk)), "--", color="#52606d", lw=1.5,
            label=f"dạng k/(n+k), k = {kk:.0f}".replace(".", ","))
    ax.set_xscale("symlog", linthresh=1); ax.axhline(0, color="#9aa5b1", lw=.8); ax.grid(alpha=.3)
    ax.set_title(TEN[tp], fontsize=11); ax.set_xlabel("Số tin học cùng phường (trung vị nhóm)")
    ax.yaxis.set_major_formatter(vn("{:+.4f}"))
    q = t[t.nhom_n != "n = 0"]; z = t[t.nhom_n == "n = 0"]
    if len(z) and abs(z.dMSE_K5_K1.iloc[0]) > 3 * q.dMSE_K5_K1.abs().max():      # nhóm n = 0 quá nhỏ, kéo giãn thang → ghi chữ
        lo, hi = q.dMSE_lo.min(), max(q.dMSE_hi.max(), 0)
        ax.set_ylim(lo - .25 * (hi - lo), hi + .1 * (hi - lo))
        r = z.iloc[0]
        ax.set_ylim(lo - .1 * (hi - lo), hi + .45 * (hi - lo))
        ax.text(.12, .97, (f"n = 0 ({int(r.so_tin)} tin, ngoài thang):\nΔ {r.dMSE_K5_K1:+.3f} [{r.dMSE_lo:+.3f}; {r.dMSE_hi:+.3f}]").replace(".", ","),
                transform=ax.transAxes, fontsize=9, color="#52606d", va="top")
axs[0].set_ylabel("Δ sai số bình phương ln(giá/m²), K5 − K1\n(âm là tốt)")
for ax in axs:
    ax.legend(fontsize=9, loc="lower right")
fig.suptitle("Mức 100%: lợi ích của dạng vị trí ngoài mức giá khu vực theo số tin học cùng phường", fontsize=12)
fig.tight_layout(); fig.savefig(f"figures/fig_geo_d2_k_n{SUF}.png", dpi=200); plt.close(fig)
print("\nĐã lưu results/geo/d1_thua_ba_tp.csv, results/geo/d2_k_n.csv, figures/fig_geo_d1_thua_ba_tp.png, figures/fig_geo_d2_k_n.png")

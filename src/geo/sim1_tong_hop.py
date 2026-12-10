# geo_sim Việc 1: tổng hợp SIMEX từ OOF đã lưu (sim1_simex.py). Bootstrap 1.000 lần theo đơn vị (M.Boot, seed 42), cùng trọng số cho mọi mô hình.
# Số chính (điểm 496): Δ_OSM(p) = MdAPE(B, E+ xóa p) − MdAPE(B, E+ bỏ hết cột tiện ích); trung bình 3 lần xóa.
# So cặp: Δ_OSM(40%) − Δ_OSM(0); (lệch − ngẫu nhiên) cùng p; độ dốc theo mỗi 10% xóa (bình phương tối thiểu trên p = 0; 0,1; 0,2; 0,4).
# Số phụ: E+ − U ở từng p (cả hai cùng OSM đã xóa); mức giảm so với U gốc và % còn giữ như trang 8. Ngoại suy về p = −0,5 chỉ minh họa.
# Ra: results/geo/sim1_bang.csv, sim1_cap.csv, sim1_phu.csv, figures/fig_geo_sim1_simex.png
import sys, os, glob
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import r_lib
import numpy as np, pandas as pd
import q_mo_hinh as M

RES = "results/geo/"; OO = RES + "sim1_oof/"
log = r_lib.Log(RES + "sim1_log.txt")
log("\n===== sim1 tổng hợp =====")
b = r_lib.nap_dev()
_, y = M.khung(b)
P_ALL = [0.0, 0.1, 0.2, 0.4]
KIEU = {"ngau_nhien": "ngẫu nhiên", "lech": "lệch (thưa xóa nhiều hơn)"}
nap = lambda ten: np.load(OO + ten + ".npy")


def bo_so(m, sfx="", seeds=(42, 43, 44)):
    """Trả dict: (kiểu, p) → (điểm MdAPE, mảng bootstrap MdAPE, điểm R², bootstrap R²) cho E+ và U; trung bình các lần xóa."""
    yy = y[m]; bt = M.Boot(b.unit.values[m], yy)
    def met(arrs):
        pt = np.mean([[M.chi_so(yy, a[m])["MdAPE"], M.chi_so(yy, a[m])["R2"]] for a in arrs], 0)
        bs = np.mean([bt.met(a[m]) for a in arrs], 0)
        return dict(md=pt[0], r2=pt[1], bmd=bs[:, 1], br2=bs[:, 0])
    S = {}
    for lv in ["Ep", "U"]:
        S[("bo_poi", lv)] = met([nap(f"bo_poi_{lv}{sfx}")])
        S[("p0", lv)] = met([nap(f"p0_{lv}{sfx}")])
        for k in KIEU:
            for p in P_ALL[1:]:
                fs = [f"{k}_p{int(p * 100):02d}_s{sd}_{lv}{sfx}" for sd in seeds]
                fs = [f for f in fs if os.path.exists(OO + f + ".npy")]
                if fs:
                    S[(k, p, lv)] = met([nap(f) for f in fs]) | {"n_lan": len(fs)}
    return S


def get(S, k, p, lv="Ep"):
    return S[("p0", lv)] if p == 0 else S[(k, p, lv)]


def ktc(v):
    return np.percentile(v, 2.5), np.percentile(v, 97.5), min(1.0, 2 * min((v >= 0).mean(), (v <= 0).mean()))


def doc(pv, S, rows, cap, seed_fold="42", p_ds=P_ALL):
    goc = S[("bo_poi", "Ep")]
    for k in KIEU:
        D, DB = [], []
        for p in p_ds:
            g = get(S, k, p)
            d, db = g["md"] - goc["md"], g["bmd"] - goc["bmd"]
            dr, drb = g["r2"] - goc["r2"], g["br2"] - goc["br2"]
            lo, hi, pp = ktc(db); rlo, rhi, _ = ktc(drb)
            rows.append(dict(pham_vi=pv, fold_seed=seed_fold, kieu=k, p=p, n_lan_xoa=g.get("n_lan", 1), MdAPE_Ep=g["md"], MdAPE_bo_poi=goc["md"],
                             d_OSM=d, d_OSM_lo=lo, d_OSM_hi=hi, p_d_OSM=pp, dR2_OSM=dr, dR2_OSM_lo=rlo, dR2_OSM_hi=rhi))
            D.append(d); DB.append(db)
        D, DB = np.array(D), np.array(DB)
        pa = np.array(p_ds)
        # cặp Δ(40%) − Δ(0)
        i4 = p_ds.index(0.4)
        v = DB[i4] - DB[0]; lo, hi, pp = ktc(v)
        cap.append(dict(pham_vi=pv, fold_seed=seed_fold, so_sanh=f"Δ_OSM(40%) − Δ_OSM(0), {k}", gia_tri=D[i4] - D[0], lo=lo, hi=hi, p=pp))
        if len(p_ds) >= 3:
            A = np.c_[np.ones(len(pa)), pa]
            coef = np.linalg.lstsq(A, np.c_[D, DB], rcond=None)[0]       # 2 × (1 + B)
            sl = coef[1] * 0.1
            lo, hi, pp = ktc(sl[1:])
            cap.append(dict(pham_vi=pv, fold_seed=seed_fold, so_sanh=f"độ dốc Δ_OSM mỗi 10% xóa, {k}", gia_tri=sl[0], lo=lo, hi=hi, p=pp))
            for bac in (1, 2):
                A2 = np.c_[[pa ** j for j in range(bac + 1)]].T
                c2 = np.linalg.lstsq(A2, np.c_[D, DB], rcond=None)[0]
                ex = np.array([(-0.5) ** j for j in range(bac + 1)]) @ c2
                lo, hi, pp = ktc(ex[1:])
                cap.append(dict(pham_vi=pv, fold_seed=seed_fold, so_sanh=f"ngoại suy Δ_OSM tại p = −50% (bậc {bac}; minh họa), {k}",
                                gia_tri=ex[0], lo=lo, hi=hi, p=pp))
    # lệch − ngẫu nhiên cùng p
    for p in p_ds[1:]:
        a, c = get(S, "lech", p), get(S, "ngau_nhien", p)
        lo, hi, pp = ktc(a["bmd"] - c["bmd"])
        cap.append(dict(pham_vi=pv, fold_seed=seed_fold, so_sanh=f"lệch − ngẫu nhiên, p = {int(p * 100)}%", gia_tri=a["md"] - c["md"], lo=lo, hi=hi, p=pp))


def phu(pv, S, out, seed_fold="42", p_ds=P_ALL):
    U0 = S[("p0", "U")]
    E0 = S[("p0", "Ep")]
    for k in KIEU:
        for p in p_ds:
            E, U = get(S, k, p, "Ep"), get(S, k, p, "U")
            lo, hi, _ = ktc(E["bmd"] - U["bmd"])
            g0 = U0["bmd"] - E0["bmd"]; gp = U0["bmd"] - E["bmd"]
            cl = gp / g0 * 100
            out.append(dict(pham_vi=pv, fold_seed=seed_fold, kieu=k, p=p, MdAPE_U_p=U["md"], MdAPE_Ep_p=E["md"], Ep_tru_U_cung_p=E["md"] - U["md"],
                            Ep_tru_U_lo=lo, Ep_tru_U_hi=hi, giam_so_U_goc=U0["md"] - E["md"],
                            con_giu_pct=(U0["md"] - E["md"]) / (U0["md"] - E0["md"]) * 100,
                            con_giu_lo=np.percentile(cl, 2.5), con_giu_hi=np.percentile(cl, 97.5),
                            U_p_tru_U_bo_poi=U["md"] - S[("bo_poi", "U")]["md"]))


rows, cap, ph = [], [], []
pham_vi = [("Gộp", np.ones(len(b), bool)), ("TP. HCM cũ", b.hcm_cu.values), ("Ngoài TP. HCM cũ", ~b.hcm_cu.values)]
for pv, m in pham_vi:
    S = bo_so(m)
    doc(pv, S, rows, cap); phu(pv, S, ph)
    if pv == "Gộp" and os.path.exists(OO + "lech_p40_s43_U_f43.npy"):
        S43 = bo_so(m, "_f43", seeds=(43,))
        doc(pv, S43, rows, cap, "43", [0.0, 0.4]); phu(pv, S43, ph, "43", [0.0, 0.4])
T = pd.DataFrame(rows); C = pd.DataFrame(cap); Ph = pd.DataFrame(ph)
T.to_csv(RES + "sim1_bang.csv", index=False, encoding="utf-8-sig")
C.to_csv(RES + "sim1_cap.csv", index=False, encoding="utf-8-sig")
Ph.to_csv(RES + "sim1_phu.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
log("Δ_OSM theo p (gộp):\n" + T[T.pham_vi == "Gộp"][["fold_seed", "kieu", "p", "n_lan_xoa", "MdAPE_Ep", "d_OSM", "d_OSM_lo", "d_OSM_hi", "dR2_OSM"]].round(3).to_string(index=False))
log("So cặp:\n" + C.round(3).to_string(index=False))
log("Số phụ E+ − U (gộp):\n" + Ph[Ph.pham_vi == "Gộp"].drop(columns=["pham_vi"]).round(3).to_string(index=False))

# ---------- hình ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 14})
fig, axes = plt.subplots(1, 2, figsize=(15, 6.2))
ax = axes[0]
mau = {"ngau_nhien": "#1f4e79", "lech": "#e6550d"}
for k, nh in KIEU.items():
    g = T[(T.pham_vi == "Gộp") & (T.fold_seed == "42") & (T.kieu == k)].sort_values("p")
    x = g.p * 100
    ax.plot(x, -g.d_OSM, "-o", color=mau[k], lw=2.2, ms=8, label=f"Xóa {nh}")
    ax.fill_between(x, -g.d_OSM_hi, -g.d_OSM_lo, color=mau[k], alpha=.15)
ax.axhline(0, color="k", lw=.8)
ax.set_xticks([0, 10, 20, 40]); ax.set_xlabel("Phần điểm tiện ích OSM bị xóa (%)")
ax.set_ylabel("Mức giảm MdAPE nhờ tiện ích OSM (điểm %)")
ax.set_title("Phần đóng góp của tiện ích OSM\n(so với mô hình bỏ hết cột tiện ích)", fontsize=14); ax.grid(alpha=.3)
ax = axes[1]
for k, nh in KIEU.items():
    g = Ph[(Ph.pham_vi == "Gộp") & (Ph.fold_seed == "42") & (Ph.kieu == k)].sort_values("p")
    x = g.p * 100
    ax.plot(x, g.con_giu_pct, "-o", color=mau[k], lw=2.2, ms=8, label=f"Xóa {nh}")
    ax.fill_between(x, g.con_giu_lo, g.con_giu_hi, color=mau[k], alpha=.15)
ax.axhline(100, color="#888", lw=1, ls=":")
ax.set_xticks([0, 10, 20, 40]); ax.set_xlabel("Phần điểm tiện ích OSM bị xóa (%)")
ax.set_ylabel("Phần mức giảm MdAPE so với chỉ vị trí\ncấp đơn vị còn giữ được (%)")
ax.set_title("Như trang 8: tọa độ căn + OSM + vi mô hẻm\n(100% = giảm 4,18 điểm %)", fontsize=14); ax.grid(alpha=.3)
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, fontsize=13, frameon=False)
fig.suptitle("Xóa bớt điểm tiện ích OSM: mức giảm sai số thay đổi thế nào (bộ thứ hai, kiểm định chéo)", fontsize=15)
fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig("figures/fig_geo_sim1_simex.png", dpi=200); plt.close(fig)
log("sim1 tổng hợp xong")

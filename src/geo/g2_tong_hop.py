# geo_g G2 tổng hợp: R², MdAPE, ΔR², ΔMdAPE [KTC 95% bootstrap 1.000 lần theo nhóm của kịch bản, seed 42: S1/S3 nhóm đơn vị, S2 phường],
# cả tập và riêng tin muc_toa_do = duong; phép chính: (K5 − K1)@2% − (K5 − K1)@100% (cùng trọng số bootstrap, ghép cặp theo tin) và K3 − K1 ở S2;
# đuôi fold seed 43, 44 nếu có OOF. Hình 4 bộ (Đà Nẵng, TP. HCM Kaggle đọc từ results/geo/d1_thua_ba_tp.csv).
# Ra: results/geo/g2_bang.csv, results/geo/g2_phep_chinh.csv, figures/fig_geo_g_thua_bon_bo.png. Bỏ qua ô thiếu OOF (ghi NaN).
# Chạy: python src/geo/g2_tong_hop.py
import sys, os
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import d_lib as D
from g_lib import TP, ghi_csv, Log

THU = os.environ.get("G_THU") == "1"                     # chạy thử: đọc/ghi trong results/geo/g_thu/
R_ = "results/geo/g_thu/" if THU else "results/geo/"
log = Log(R_ + "g_log.txt")
OO = R_ + "g_oof/"
BAC = ["L0", "K1", "K2", "K3", "K5"]
CAP = [("K1", "L0"), ("K2", "L0"), ("K3", "L0"), ("K5", "L0"), ("K5", "K1"), ("K3", "K1")]
MUC = [1.0, 0.25, 0.10, 0.02]
ten = lambda tp, kb, m, p, fs: f"{OO}{tp}_{kb}_{m}_p{int(round(p * 100)):03d}" + ("" if fs == 42 else f"_s{fs}") + ".parquet"
bang, chinh = [], []
ape = lambda y, p: np.abs(np.exp(p - y) - 1) * 100

for tp in TP:
    fk = OO + f"{tp}_khung.parquet"
    if not os.path.exists(fk):
        log(f"g2_tong_hop: thiếu {fk} → bỏ {tp}"); continue
    K = pd.read_parquet(fk); y = K.y.values
    dg = K.muc_toa_do.eq("duong").values
    BS = {"S1": D.trong_so(K.nhom.values), "S2": D.trong_so(K.phuong.values)}
    def doc(kb, m, p, fs=42):
        f = ten(tp, kb, m, p, fs)
        if not os.path.exists(f): return None
        o = pd.read_parquet(f); assert (o.id.values == K.id.values).all(); return o.pred.values
    RB, TB = {}, {}                                         # bootstrap R², trung vị APE theo (kb, p, fs, bậc, tập)
    def boot(kb, p, fs, m, tap):
        k = (kb, p, fs, m, tap)
        if k not in RB:
            pr = doc(kb, m, p, fs)
            if pr is None: RB[k] = TB[k] = None
            else:
                cl, W = BS[kb]; msk = dg if tap == "duong" else np.ones(len(y), bool)
                RB[k] = D.r2_boot(y[msk], pr[msk], cl[msk], W); TB[k] = D.tv_boot(ape(y, pr), cl, W, msk)
        return RB[k], TB[k]
    for kb, mucs in [("S1", MUC), ("S2", [1.0])]:
        fold = K["fold_phuong" if kb == "S2" else "fold_don_vi_s42"].values
        for p in mucs:
            keep = D.giu(K.nhom.values, p)[0] if p < 1 else np.ones(len(K), bool)
            mt = D.mo_ta_muc(K, fold, keep)
            for tap in ["tat_ca", "duong"]:
                msk = dg if tap == "duong" else np.ones(len(y), bool)
                r = dict(thanh_pho=TP[tp]["ten"], ma=tp, kich_ban=("S3" if (kb == "S1" and p < 1) else kb), muc_pct=p * 100, tap=tap, so_tin=int(msk.sum()),
                         tin_hoc_min=mt["tin_hoc_min"], tin_hoc_max=mt["tin_hoc_max"], tin_kt_phuong_khong_con_tin_hoc=mt["tin_kt_phuong_khong_con_tin_hoc"])
                for m in BAC:
                    pr = doc(kb, m, p)
                    r[f"R2_{m}"] = np.nan if pr is None else D.chi_so(y[msk], pr[msk])["R2"]
                    r[f"MdAPE_{m}"] = np.nan if pr is None else np.median(ape(y[msk], pr[msk]))
                for a, c in CAP:
                    (ra, ta), (rc, tc) = boot(kb, p, 42, a, tap), boot(kb, p, 42, c, tap)
                    r[f"dR2_{a}_{c}"] = r[f"R2_{a}"] - r[f"R2_{c}"]; r[f"dMdAPE_{a}_{c}"] = r[f"MdAPE_{a}"] - r[f"MdAPE_{c}"]
                    if ra is not None and rc is not None:
                        r[f"dR2_{a}_{c}_lo"], r[f"dR2_{a}_{c}_hi"] = np.percentile(ra - rc, [2.5, 97.5])
                        r[f"dMdAPE_{a}_{c}_lo"], r[f"dMdAPE_{a}_{c}_hi"] = np.percentile(ta - tc, [2.5, 97.5])
                bang.append(r)
                log(f"  {tp} {r['kich_ban']} {p:.0%} {tap}: R² L0/K1/K2/K3/K5 " + " / ".join(f"{r[f'R2_{m}']:.3f}" for m in BAC) +
                    f"; K5−K1 {r['dR2_K5_K1']:+.4f} [{r.get('dR2_K5_K1_lo', np.nan):+.4f}; {r.get('dR2_K5_K1_hi', np.nan):+.4f}], "
                    f"MdAPE {r['dMdAPE_K5_K1']:+.2f} điểm %")
    # ---------- phép chính ----------
    for fs in (42, 43, 44):
        for tap in ["tat_ca", "duong"]:
            v = [boot("S1", p, fs, m, tap) for p in (1.0, 0.02) for m in ("K5", "K1")]
            if any(x[0] is None for x in v): continue
            (r5a, t5a), (r1a, t1a), (r5b, t5b), (r1b, t1b) = v
            msk = dg if tap == "duong" else np.ones(len(y), bool)
            pt = {}
            for p in (1.0, 0.02):
                for m in ("K5", "K1"):
                    pr = doc("S1", m, p, fs); pt[(p, m)] = (D.chi_so(y[msk], pr[msk])["R2"], np.median(ape(y[msk], pr[msk])))
            d100, d2 = pt[(1.0, "K5")][0] - pt[(1.0, "K1")][0], pt[(0.02, "K5")][0] - pt[(0.02, "K1")][0]
            m100, m2 = pt[(1.0, "K5")][1] - pt[(1.0, "K1")][1], pt[(0.02, "K5")][1] - pt[(0.02, "K1")][1]
            h = (r5b - r1b) - (r5a - r1a); hm = (t5b - t1b) - (t5a - t1a)
            row = dict(thanh_pho=TP[tp]["ten"], ma=tp, phep="(K5−K1)@2% − (K5−K1)@100%", fold_seed=fs, tap=tap,
                       dR2_100=d100, dR2_100_lo=np.percentile(r5a - r1a, 2.5), dR2_100_hi=np.percentile(r5a - r1a, 97.5),
                       dR2_2=d2, dR2_2_lo=np.percentile(r5b - r1b, 2.5), dR2_2_hi=np.percentile(r5b - r1b, 97.5),
                       hieu_dR2=d2 - d100, hieu_dR2_lo=np.percentile(h, 2.5), hieu_dR2_hi=np.percentile(h, 97.5),
                       dMdAPE_100=m100, dMdAPE_2=m2, hieu_dMdAPE=m2 - m100, hieu_dMdAPE_lo=np.percentile(hm, 2.5), hieu_dMdAPE_hi=np.percentile(hm, 97.5))
            chinh.append(row)
            log(f"  PHÉP CHÍNH {tp} seed {fs} {tap}: K5−K1 100% {d100:+.4f}, 2% {d2:+.4f}; hiệu {d2 - d100:+.4f} [{row['hieu_dR2_lo']:+.4f}; {row['hieu_dR2_hi']:+.4f}]; "
                f"hiệu ΔMdAPE {m2 - m100:+.2f} điểm % [{row['hieu_dMdAPE_lo']:+.2f}; {row['hieu_dMdAPE_hi']:+.2f}]")
    for tap in ["tat_ca", "duong"]:
        s = [x for x in bang if x["ma"] == tp and x["kich_ban"] == "S2" and x["tap"] == tap]
        if s and "dR2_K3_K1_lo" in s[0]:
            x = s[0]
            chinh.append(dict(thanh_pho=TP[tp]["ten"], ma=tp, phep="K3 − K1 ở S2 (fold_phuong)", fold_seed=42, tap=tap, dR2_100=x["dR2_K3_K1"],
                              dR2_100_lo=x["dR2_K3_K1_lo"], dR2_100_hi=x["dR2_K3_K1_hi"], dMdAPE_100=x["dMdAPE_K3_K1"]))
            log(f"  PHÉP CHÍNH {tp} S2 {tap}: K3 − K1 {x['dR2_K3_K1']:+.4f} [{x['dR2_K3_K1_lo']:+.4f}; {x['dR2_K3_K1_hi']:+.4f}]")
    del RB, TB

ghi_csv(pd.DataFrame(bang), R_ + "g2_bang.csv")
ghi_csv(pd.DataFrame(chinh), R_ + "g2_phep_chinh.csv")
log(f"Đã ghi {R_}g2_bang.csv ({len(bang)} dòng), {R_}g2_phep_chinh.csv ({len(chinh)} dòng)")

# ---------- hình: ΔR² K5 − K1 theo mức thưa, 4 bộ ----------
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
d1 = pd.read_csv("results/geo/d1_thua_ba_tp.csv", encoding="utf-8-sig")
B = pd.DataFrame(bang)
B = B[(B.tap == "tat_ca") & B.kich_ban.isin(["S1", "S3"])] if len(B) else B
BO = [("Đà Nẵng (tọa độ đơn vị)", d1[d1.ma == "dn"].set_index("muc_pct"), "dR2_K5_K1", "dR2_lo", "dR2_hi", "#2a78d6", "o"),
      ("TP. HCM, bộ Kaggle (tọa độ từng tin)", d1[d1.ma == "kg"].set_index("muc_pct"), "dR2_K5_K1", "dR2_lo", "dR2_hi", "#eb6834", "s")]
for tp, mau, mk in [("hcm", "#1baf7a", "^"), ("hn", "#eda100", "D")]:
    s = B[B.ma == tp].set_index("muc_pct") if len(B) else pd.DataFrame()
    if len(s):
        BO.append((f"{TP[tp]['ten']}, bộ HF (tọa độ đơn vị mới gắn)", s, "dR2_K5_K1", "dR2_K5_K1_lo", "dR2_K5_K1_hi", mau, mk))
fig, ax = plt.subplots(figsize=(8.6, 5.2), dpi=220)
xs = np.arange(4); lech = np.linspace(-0.09, 0.09, len(BO))
for (nhan, s, c, lo, hi, mau, mk), dx in zip(BO, lech):
    v = np.array([s[c].get(p * 100, np.nan) for p in MUC]); l_ = np.array([s[lo].get(p * 100, np.nan) for p in MUC]); h_ = np.array([s[hi].get(p * 100, np.nan) for p in MUC])
    ax.errorbar(xs + dx, v, yerr=[v - l_, h_ - v], color=mau, marker=mk, ms=7, lw=2, capsize=3, elinewidth=1.2, label=nhan)
ax.axhline(0, color="#888780", lw=0.8)
ax.set_xticks(xs, ["100%", "25%", "10%", "2%"])
ax.set_xlabel("Tỉ lệ nhóm đơn vị còn giữ trong tập huấn luyện (càng nhỏ càng thiếu lịch sử giá)")
ax.set_ylabel("Mức tăng R² khi thêm tọa độ + OSM\nvào mức giá khu vực (K5 − K1)")
ax.set_title("Giá trị của đặc trưng không gian khi dữ liệu giá thưa dần — 4 bộ dữ liệu", fontsize=11)
ax.grid(axis="y", color="#e5e4df", lw=0.6); ax.spines[["top", "right"]].set_visible(False)
ax.legend(fontsize=8, frameon=False, loc="upper left")
fig.text(0.01, 0.005, "Vạch: KTC 95% bootstrap 1.000 lần theo nhóm đơn vị. Kịch bản đơn vị chưa thấy, fold seed 42; phần CV.", fontsize=7, color="#5f5e5a")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(R_ + "fig_thu.png" if THU else "figures/fig_geo_g_thua_bon_bo.png"); plt.close(fig)
log("Đã vẽ hình " + ("thử" if THU else "figures/fig_geo_g_thua_bon_bo.png"))

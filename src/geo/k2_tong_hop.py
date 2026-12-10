# geo_k bước 2: tổng hợp các ô của k1_tinh → bảng, hiệu theo cặp (KTC bootstrap, p, Holm cho 3 phép chính), đường cong n,
#   phân tầng, tham số, hình, tóm tắt tự sinh. Không tính lại mô hình hay hiệu chỉnh.
# Hiệu theo cặp: trên cùng tin chấm của cùng lần rút; điểm = trung bình 20 lần rút; KTC 95%: mỗi lần lặp bootstrap b (cùng trọng số
#   cho mọi lần rút) lấy trung bình 20 lần rút của hiệu → bách phân vị 2,5/97,5; p = 2·min(P(≥0), P(≤0)); min–max = giữa 20 lần rút.
# Phép chính: H1 − H0, T1, rút ngẫu nhiên, n = 200, 3 thành phố đích; Holm trên 3 p. "Đạt" = Δ MdAPE < 0 và p Holm < 0,05.
# Ra: results/geo/k_bang.csv, k_hieu.csv, k_duong_cong_n.csv, k_phan_tang.csv, k_tham_so.csv, k9_tom_tat.md, figures/fig_geo_k_duong_cong.png
# Chạy: python src/geo/k2_tong_hop.py [--thu]
import sys, os, time, json
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import k_lib as K

THU = "--thu" in sys.argv
RA = K.OUT + ("k_thu/" if THU else ""); OD = RA + "k_o/"
log = K.Log(RA + "k_log.txt")
log(f"\n===== k2_tong_hop{' THỬ' if THU else ''} {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
TEN_BAC = {"T0": "Đặc điểm BĐS", "T1": "+ bản đồ OSM", "T2": "+ giá nhà nước", "T3": "+ OSM + giá nhà nước"}
TEN_RUT = {"nn": "ngẫu nhiên", "pt": "phân tầng theo quận"}
TEN_CACH = {"H0": "H0 một mức chung", "H1": "H1 co rút theo quận", "H2": "H2 làm trơn theo khoảng cách"}
O_LIST = [(b, "nn", 200) for b in K.BAC] + [("T1", "nn", N) for N in K.N_LIST if N != 200] + [("T1", "pt", 200)]
TPS = [tp for tp in K.HUONG if os.path.exists(OD + f"{tp}_T1_nn_n200.npz")]
huong = lambda d: f"{K.TEN[K.HUONG[d][0]]} + {K.TEN[K.HUONG[d][1]]} → {K.TEN[d]}"


def hieu(met_a, met_b, boot_a, boot_b):
    """met: (LAP, 3); boot: (LAP, 3, B). Trả về dict cho R2, MdAPE, PPE10."""
    d = met_a - met_b; bd = (boot_a.astype(np.float64) - boot_b).mean(0)      # (3, B)
    out = {}
    for j, c in enumerate(K.CS):
        lo, hi = np.percentile(bd[j], [2.5, 97.5])
        out[c] = dict(d=d[:, j].mean(), lo=lo, hi=hi, p=K.p_boot(bd[j]), mn=d[:, j].min(), mx=d[:, j].max(), boot=bd[j])
    return out


bang, hieu_rows, dc_rows, pt_rows, ts_rows, boot_chinh = [], [], [], [], [], {}
for tp in TPS:
    Q = pd.read_parquet(K.OUT + f"i_dl_{tp}.parquet", columns=["quan"]).quan.nunique()
    for bac, rut, N in O_LIST:
        f = OD + f"{tp}_{bac}_{rut}_n{N}.npz"
        if not os.path.exists(f):
            log(f"  thiếu {f}"); continue
        z = np.load(f, allow_pickle=False)
        met = {m: z[f"met_{m}"] for m in K.CACH}; boot = {m: z[f"boot_{m}"] for m in K.CACH}
        LAP = met["H0"].shape[0]
        chung = dict(dich=tp, huong=huong(tp), bac=bac, ten_bac=TEN_BAC[bac], rut=TEN_RUT[rut], n_hc=N)
        for m in K.CACH:
            bm = boot[m][:, 1, :].astype(np.float64).mean(0)
            bang.append(dict(**chung, cach=TEN_CACH[m], so_lan_rut=LAP, n_tin_cham_tb=z["n_cham"].mean(),
                             R2=met[m][:, 0].mean(), MdAPE=met[m][:, 1].mean(), MdAPE_lo=np.percentile(bm, 2.5), MdAPE_hi=np.percentile(bm, 97.5),
                             MdAPE_min=met[m][:, 1].min(), MdAPE_max=met[m][:, 1].max(), PPE10=met[m][:, 2].mean()))
        for m in ("H1", "H2"):
            h = hieu(met[m], met["H0"], boot[m], boot["H0"])
            chinh = (m == "H1" and bac == "T1" and rut == "nn" and N == 200)
            if chinh:
                boot_chinh[tp] = h["MdAPE"]["boot"]
            hieu_rows.append(dict(**chung, so_sanh=f"{m} − H0", phep="chính" if chinh else "phụ", so_lan_rut=LAP,
                                  dMdAPE=h["MdAPE"]["d"], dMdAPE_lo=h["MdAPE"]["lo"], dMdAPE_hi=h["MdAPE"]["hi"], p_MdAPE=h["MdAPE"]["p"],
                                  dMdAPE_min_lan_rut=h["MdAPE"]["mn"], dMdAPE_max_lan_rut=h["MdAPE"]["mx"],
                                  dR2=h["R2"]["d"], dR2_lo=h["R2"]["lo"], dR2_hi=h["R2"]["hi"],
                                  dPPE10=h["PPE10"]["d"], dPPE10_lo=h["PPE10"]["lo"], dPPE10_hi=h["PPE10"]["hi"]))
        if rut == "nn" and bac == "T1":
            for m in K.CACH:
                r = dict(dich=tp, thanh_pho=K.TEN[tp], n_hc=N, cach=TEN_CACH[m], MdAPE=met[m][:, 1].mean(), MdAPE_min=met[m][:, 1].min(),
                         MdAPE_max=met[m][:, 1].max(), R2=met[m][:, 0].mean(), PPE10=met[m][:, 2].mean())
                if m != "H0":
                    h = hieu(met[m], met["H0"], boot[m], boot["H0"])["MdAPE"]
                    r.update(dMdAPE_vs_H0=h["d"], dMdAPE_lo=h["lo"], dMdAPE_hi=h["hi"], p_MdAPE=h["p"])
                dc_rows.append(r)
        if rut == "pt":
            h = hieu(z["ss_pt"], z["ss_nn"], z["bss_pt"], z["bss_nn"])
            pt_rows.append(dict(dich=tp, thanh_pho=K.TEN[tp], bac=bac, n_hc=N, so_sanh="H1 phân tầng − H1 ngẫu nhiên (chấm trên phần giao)",
                                so_lan_rut=LAP, n_tin_giao_tb=z["n_giao"].mean(),
                                MdAPE_phan_tang=z["ss_pt"][:, 1].mean(), MdAPE_ngau_nhien=z["ss_nn"][:, 1].mean(),
                                dMdAPE=h["MdAPE"]["d"], dMdAPE_lo=h["MdAPE"]["lo"], dMdAPE_hi=h["MdAPE"]["hi"], p_MdAPE=h["MdAPE"]["p"],
                                dMdAPE_min_lan_rut=h["MdAPE"]["mn"], dMdAPE_max_lan_rut=h["MdAPE"]["mx"],
                                dR2=h["R2"]["d"], dR2_lo=h["R2"]["lo"], dR2_hi=h["R2"]["hi"], dPPE10=h["PPE10"]["d"],
                                phan_bo_quan=str(z["phan_bo"])))
        hv = z["ts_h"]
        ts_rows.append(dict(**chung, so_quan=Q, k_tv=np.median(z["ts_k"]), k_min=z["ts_k"].min(), k_max=z["ts_k"].max(),
                            so_lan_k_kep_200=int((z["ts_k"] >= K.K_MAX).sum()), so_lan_k_kep_1=int((z["ts_k"] <= K.K_MIN).sum()),
                            h_tv=np.median(hv), h_min=hv.min(), h_max=hv.max(),
                            h_phan_bo="; ".join(f"{g:g} km: {int((hv == g).sum())}" for g in K.LUOI_H),
                            quan_co_tin_hc_tv=np.median(z["ts_Q_hc"]), quan_co_tin_hc_min=z["ts_Q_hc"].min(), quan_co_tin_hc_max=z["ts_Q_hc"].max(),
                            ti_le_tin_dich_quan_trong_tv=np.median(z["ts_ti_le_dich_quan_trong"]),
                            ti_le_tin_dich_khong_toa_do=z["ti_le_dich_khong_toa_do"].mean(),
                            tin_hc_co_toa_do_tv=np.median(z["ts_n_hc_co_toa_do"]), a_tv=np.median(z["ts_a"]), a_min=z["ts_a"].min(), a_max=z["ts_a"].max()))

H = pd.DataFrame(hieu_rows)
H["p_Holm"] = np.nan; H["dMdAPE_lo_muc_Holm"] = np.nan; H["dMdAPE_hi_muc_Holm"] = np.nan
mc = H.phep == "chính"
if mc.any():
    H.loc[mc, "p_Holm"] = K.holm(H.loc[mc, "p_MdAPE"].values)
    # KTC ở mức Holm từng bước: phép xếp hạng i (p tăng dần) dùng α/(m − i + 1)
    sub = H[mc].sort_values("p_MdAPE"); m_ = len(sub)
    for i, (ix, r) in enumerate(sub.iterrows()):
        al = 0.05 / (m_ - i)
        lo, hi = np.percentile(boot_chinh[r.dich], [100 * al / 2, 100 * (1 - al / 2)])
        H.loc[ix, ["dMdAPE_lo_muc_Holm", "dMdAPE_hi_muc_Holm"]] = lo, hi
H["doc_MdAPE"] = np.where(H.dMdAPE_hi < 0, "giảm sai số", np.where(H.dMdAPE_lo > 0, "tăng sai số", "không phân biệt được với 0"))
H.loc[mc, "dat_sau_Holm"] = (H.loc[mc, "dMdAPE"] < 0) & (H.loc[mc, "p_Holm"] < 0.05)

K.ghi_csv(pd.DataFrame(bang), RA + "k_bang.csv"); K.ghi_csv(H, RA + "k_hieu.csv")
K.ghi_csv(pd.DataFrame(dc_rows), RA + "k_duong_cong_n.csv"); K.ghi_csv(pd.DataFrame(pt_rows), RA + "k_phan_tang.csv")
K.ghi_csv(pd.DataFrame(ts_rows), RA + "k_tham_so.csv")
log(f"Ghi {RA}k_bang.csv ({len(bang)}), k_hieu.csv ({len(H)}), k_duong_cong_n.csv ({len(dc_rows)}), k_phan_tang.csv ({len(pt_rows)}), k_tham_so.csv ({len(ts_rows)})")

# ---------- hình: MdAPE theo số tin hiệu chỉnh ----------
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
DC = pd.DataFrame(dc_rows)
TC = pd.read_csv(K.OUT + "i_tham_chieu.csv")
MAU = {"H0": "#2a78d6", "H1": "#eb6834", "H2": "#1baf7a"}; DAU = {"H0": "o", "H1": "s", "H2": "^"}
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
vn = lambda v, k=1: f"{v:.{k}f}".replace(".", ",")
fig, axs = plt.subplots(1, len(TPS), figsize=(5.0 * len(TPS), 4.8), squeeze=False)
ymax = max(DC.MdAPE.max(), 1) * 1.08
ymin = min(DC.MdAPE.min(), TC.MdAPE.min()) * 0.85
for ax, tp in zip(axs[0], TPS):
    d = DC[DC.dich == tp]
    for m in K.CACH:
        t = d[d.cach == TEN_CACH[m]].sort_values("n_hc")
        ax.plot(t.n_hc, t.MdAPE, color=MAU[m], lw=2, marker=DAU[m], ms=7, mec="white", mew=1.2, zorder=3)
    t1 = TC[TC.dich == tp]
    for ten, ls, nhan in [("L0 + OSM (K3)", ":", "trong thành phố, đặc điểm + OSM"), (None, "--", "trong thành phố, đủ đặc trưng")]:
        r = t1[t1.mo_hinh == ten] if ten else t1[t1.mo_hinh.str.startswith("đầy đủ")]
        if len(r):
            v = r.MdAPE.iloc[0]; ax.axhline(v, color=INK2, lw=1.1, ls=ls, zorder=1)
            ax.text(1150, v, f"{nhan}: {vn(v)}", ha="right", va="bottom" if ls == ":" else "top", fontsize=7, color=INK2,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.8, alpha=0.9), zorder=4)
    ax.set_xscale("log"); ax.set_xticks(K.N_LIST); ax.set_xticklabels([f"{x:,}".replace(",", ".") for x in K.N_LIST])
    ax.minorticks_off(); ax.set_xlim(40, 1250); ax.set_ylim(ymin, ymax)
    ax.set_title(f"Đích: {K.TEN[tp]}\n(học ở {K.TEN[K.HUONG[tp][0]]} + {K.TEN[K.HUONG[tp][1]]})", fontsize=10)
    ax.set_xlabel("Số tin có giá ở thành phố đích dùng để hiệu chỉnh (thang log)", fontsize=8.5)
    ax.set_ylabel("MdAPE (%), thấp hơn là tốt hơn", fontsize=9)
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=8)
hd = [Line2D([], [], color=MAU[m], lw=2, marker=DAU[m], ms=7, mec="white") for m in K.CACH]
lb = ["H0: cộng một mức chung (trung vị phần dư)", "H1: thêm mức theo quận, co rút", "H2: thêm mức theo khoảng cách, co rút"]
fig.legend(hd, lb, loc="lower center", ncol=3, fontsize=8.5, frameon=False)
fig.suptitle("Định giá ở thành phố mới (mô hình đặc điểm + OSM học ở hai thành phố khác): sai số theo số tin hiệu chỉnh, trung bình 20 lần rút",
             fontsize=10.5)
fig.tight_layout(rect=(0, 0.06, 1, 0.94))
fg = RA + "fig_geo_k_duong_cong_thu.png" if THU else "figures/fig_geo_k_duong_cong.png"
fig.savefig(fg + ".tmp.png", dpi=200); os.replace(fg + ".tmp.png", fg)
log(f"Ghi hình {fg}")

# ---------- tóm tắt tự sinh ----------
L = [f"# geo_k — tóm tắt tự sinh ({time.strftime('%Y-%m-%d %H:%M')}){' — THỬ' if THU else ''}", "",
     "Phân tích sau, chỉ phần CV. Số do `src/geo/k2_tong_hop.py` sinh; đọc kèm `docs/giao_viec/geo_k_ket_qua.md`.", "", "## Kiểm tương đương với geo_i (H0 = cách (b))"]
for tp in K.HUONG:
    fk = RA + f"k_kiem_{tp}.csv"
    if os.path.exists(fk):
        kt = pd.read_csv(fk); dk = kt[kt.loai == "MdAPE (điều kiện)"]
        L.append(f"- {K.TEN[tp]}: {int(dk.khop.sum())}/{len(dk)} số MdAPE khớp, lệch lớn nhất {dk.lech.abs().max():.1e} điểm %; "
                 f"số tham khảo (R², PPE10, KTC theo cách i3) khớp {int(kt[kt.loai != 'MdAPE (điều kiện)'].khop.sum())}/{int((kt.loai != 'MdAPE (điều kiện)').sum())}")
L += ["", "## Phép chính: H1 − H0, T1, n = 200, rút ngẫu nhiên", "",
      "| Đích | Δ MdAPE (điểm %) | KTC 95% | min–max giữa lần rút | p | p Holm | Đạt |", "|---|---|---|---|---|---|---|"]
for _, r in H[mc].iterrows():
    L.append(f"| {K.TEN[r.dich]} | {vn(r.dMdAPE, 2)} | [{vn(r.dMdAPE_lo, 2)}; {vn(r.dMdAPE_hi, 2)}] | {vn(r.dMdAPE_min_lan_rut, 2)} đến {vn(r.dMdAPE_max_lan_rut, 2)} | "
             f"{vn(r.p_MdAPE, 3)} | {vn(r.p_Holm, 3)} | {'có' if r.dat_sau_Holm else 'không'} |")
nd = int(H.loc[mc, "dat_sau_Holm"].sum()) if mc.any() else 0
L += ["", f"Đạt {nd}/{int(mc.sum())} hướng → luật điểm 457: "
      + ("**đạt** (≥ 2/3 hướng)" if nd >= 2 else "**không đạt** (< 2/3 hướng)"), "",
      "## Phụ (chỉ báo cáo): Δ MdAPE so với H0", "", "| Đích | So sánh | Bậc | Rút | n | Δ MdAPE | KTC 95% |", "|---|---|---|---|---|---|---|"]
for _, r in H[~mc].iterrows():
    L.append(f"| {K.TEN[r.dich]} | {r.so_sanh} | {r.bac} | {r.rut} | {r.n_hc} | {vn(r.dMdAPE, 2)} | [{vn(r.dMdAPE_lo, 2)}; {vn(r.dMdAPE_hi, 2)}] |")
PT = pd.DataFrame(pt_rows)
if len(PT):
    L += ["", "## Phân tầng theo quận − ngẫu nhiên (H1, T1, n = 200, chấm trên phần giao)", "", "| Đích | Δ MdAPE | KTC 95% | p |", "|---|---|---|---|"]
    for _, r in PT.iterrows():
        L.append(f"| {r.thanh_pho} | {vn(r.dMdAPE, 2)} | [{vn(r.dMdAPE_lo, 2)}; {vn(r.dMdAPE_hi, 2)}] | {vn(r.p_MdAPE, 3)} |")
so_phu = int((~mc).sum()) + len(PT)
L += ["", f"Số phép: {int(mc.sum())} chính + {so_phu} phụ (H1/H2 − H0 ở mọi ô còn lại, phân tầng − ngẫu nhiên)."]
open(RA + "k9_tom_tat.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
log(f"Ghi {RA}k9_tom_tat.md; đạt {nd}/{int(mc.sum())}; số phép {int(mc.sum())} chính + {so_phu} phụ")
log("k2_tong_hop xong")

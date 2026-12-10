# geo_i bước 3: chỉ số, hiệu theo cặp, KTC bootstrap, tham chiếu trong thành phố, bảng + hình.
#   (a) thô: dự đoán của mô hình học ở hai thành phố nguồn, không biết gì về thành phố đích; chấm trên toàn phần CV đích.
#   (b) hiệu chỉnh một số (phép chính): 20 lần rút 200 tin ngẫu nhiên của thành phố đích (default_rng(42)); mỗi lần cộng trung vị phần dư
#       (y − dự đoán) trên 200 tin vào mọi dự đoán, chấm trên phần còn lại; chỉ số = trung bình 20 lần. Cùng 200 tin cho mọi bậc (so theo cặp).
#   KTC hiệu: bootstrap 1.000 lần theo nhóm đơn vị của thành phố đích (seed 42). Ở (b): lần lặp i dùng lần rút r = i // 50
#       (mỗi lần rút 50 lần lặp) → KTC gồm cả biến động do 200 tin.
#   Tham chiếu: OOF đã có ở S2 (phường chưa thấy, học trong chính thành phố đích): Đà Nẵng geo_e (L0, K3, L0 + giá NN) + A0 L3;
#       TP. HCM, Hà Nội geo_g (L0, K3, K5) + geo_f (L0 + giá NN). Chấm trên toàn phần CV (không chạy lại).
# Ra: results/geo/i_bang.csv (chỉ số tuyệt đối), results/geo/i_hieu.csv (hiệu + KTC), results/geo/i_tham_chieu.csv, figures/fig_geo_i_thanh_pho_moi.png
# Chạy: python src/geo/i3_tong_hop.py [--thu]
import sys, os, time, json
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import d_lib as D
from i_lib import OUT, HUONG, BAC, TEN, N_HC, LAP, chi_so, ghi_csv, Log

THU = "--thu" in sys.argv
OO = OUT + ("i_thu/" if THU else "i_oof/")
RA = OUT + ("i_thu/" if THU else "")
log = Log(OUT + ("i_thu/i_log_thu.txt" if THU else "i_log.txt"))
log(f"\n===== i3_tong_hop{' THỬ' if THU else ''} {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
TEN_BAC = {"T0": "Đặc điểm BĐS", "T1": "+ bản đồ OSM", "T2": "+ giá nhà nước", "T3": "+ OSM + giá nhà nước"}
CAP = [("T1", "T0"), ("T3", "T1"), ("T2", "T0")]
B = 1000; LO = B // LAP


def ape(y, p):
    return np.abs(np.exp(p - y) - 1)


def tham_chieu(tp, ids):
    """OOF S2 trong thành phố đích (đã có) → {tên: (y, pred)} xếp theo ids."""
    out = {}
    if tp == "dn":
        m = pd.read_parquet("results/geo/e_dac_trung.parquet", columns=["scope_row", "id"]).set_index("scope_row").id
        src = {"L0": "results/geo/e_oof/L0__S2.parquet", "L0 + OSM (K3)": "results/geo/e_oof/K3__S2.parquet",
               "L0 + giá NN": "results/geo/e_oof/L0nn__S2.parquet",
               "đầy đủ: + mức giá khu vực + tọa độ + OSM (A0 L3)": "results/geo/a_oof/a0_L3__S2.parquet"}
        for k, f in src.items():
            o = pd.read_parquet(f); o["id"] = o.scope_row.map(m).astype(str); out[k] = o.set_index("id").loc[ids]
    else:
        src = {"L0": f"results/geo/g_oof/{tp}_S2_L0_p100.parquet", "L0 + OSM (K3)": f"results/geo/g_oof/{tp}_S2_K3_p100.parquet",
               "L0 + giá NN": f"results/geo/f_oof/{tp}_L0nn__S2.parquet",
               "đầy đủ: + mức giá khu vực + tọa độ + OSM (K5)": f"results/geo/g_oof/{tp}_S2_K5_p100.parquet"}
        for k, f in src.items():
            o = pd.read_parquet(f); o["id"] = o.id.astype(str); out[k] = o.set_index("id").loc[ids]
    return out


rows, hieu, tc_rows = [], [], []
for dich, nguon in HUONG.items():
    fs = {b: OO + f"{dich}_{b}.parquet" for b in BAC}
    if not all(os.path.exists(f) for f in fs.values()):
        log(f"{dich}: thiếu OOF {[b for b, f in fs.items() if not os.path.exists(f)]} → bỏ qua hướng này"); continue
    O = {b: pd.read_parquet(f) for b, f in fs.items()}
    y = O["T0"].y.values; ids = O["T0"].id.astype(str).values; n = len(y)
    for b in BAC: assert (O[b].id.astype(str).values == ids).all()
    P = {b: O[b].pred.values for b in BAC}
    cl, W = D.trong_so(O["T0"].nhom.values, B, 42)
    huong_ten = f"{TEN[nguon[0]]} + {TEN[nguon[1]]} → {TEN[dich]}"
    # 20 lần rút 200 tin (chung cho mọi bậc)
    rng = np.random.default_rng(42)
    RUT = [rng.choice(n, N_HC, replace=False) for _ in range(LAP)]
    MASK = []
    for r in RUT:
        mk = np.ones(n, bool); mk[r] = False; MASK.append(mk)
    OFF = {b: np.array([np.median(y[r] - P[b][r]) for r in RUT]) for b in BAC}
    # ---- chỉ số tuyệt đối ----
    for b in BAC:
        a = chi_so(y, P[b])
        cs_b = [chi_so(y[mk], P[b][mk] + o) for mk, o in zip(MASK, OFF[b])]
        bb = {k: np.mean([c[k] for c in cs_b]) for k in ("R2", "MdAPE", "PPE10")}
        rows.append(dict(dich=dich, huong=huong_ten, bac=b, ten_bac=TEN_BAC[b], n_tin_dich=n, n_nhom_dich=int(cl.max() + 1),
                         R2_tho=a["R2"], MdAPE_tho=a["MdAPE"], PPE10_tho=a["PPE10"], lech_muc_tho=float(np.median(y - P[b])),
                         R2_hc=bb["R2"], MdAPE_hc=bb["MdAPE"], PPE10_hc=bb["PPE10"],
                         MdAPE_hc_min=min(c["MdAPE"] for c in cs_b), MdAPE_hc_max=max(c["MdAPE"] for c in cs_b),
                         off_tb=float(OFF[b].mean()), off_sd=float(OFF[b].std())))
        log(f"  {dich} {b}: thô R² {a['R2']:.4f}, MdAPE {a['MdAPE']:.2f}%, PPE10 {a['PPE10']:.1f}% | hiệu chỉnh R² {bb['R2']:.4f}, "
            f"MdAPE {bb['MdAPE']:.2f}% [{rows[-1]['MdAPE_hc_min']:.2f}; {rows[-1]['MdAPE_hc_max']:.2f}], PPE10 {bb['PPE10']:.1f}%; "
            f"độ lệch mức {rows[-1]['lech_muc_tho']:+.3f}, số hiệu chỉnh {OFF[b].mean():+.3f} ± {OFF[b].std():.3f}")
    # ---- hiệu theo cặp ----
    for moi, nen in CAP:
        for cach in ("tho", "hc"):
            if cach == "tho":
                dR2 = chi_so(y, P[moi])["R2"] - chi_so(y, P[nen])["R2"]
                dMd = chi_so(y, P[moi])["MdAPE"] - chi_so(y, P[nen])["MdAPE"]
                bR2 = D.r2_boot(y, P[moi], cl, W) - D.r2_boot(y, P[nen], cl, W)
                bMd = (D.tv_boot(ape(y, P[moi]), cl, W) - D.tv_boot(ape(y, P[nen]), cl, W)) * 100
            else:
                dR2 = np.mean([chi_so(y[mk], P[moi][mk] + om)["R2"] - chi_so(y[mk], P[nen][mk] + on)["R2"]
                               for mk, om, on in zip(MASK, OFF[moi], OFF[nen])])
                dMd = np.mean([chi_so(y[mk], P[moi][mk] + om)["MdAPE"] - chi_so(y[mk], P[nen][mk] + on)["MdAPE"]
                               for mk, om, on in zip(MASK, OFF[moi], OFF[nen])])
                bR2, bMd = [], []
                for r, (mk, om, on) in enumerate(zip(MASK, OFF[moi], OFF[nen])):
                    Wr = W[r * LO:(r + 1) * LO]
                    pm, pn = P[moi] + om, P[nen] + on
                    bR2.append(D.r2_boot(y[mk], pm[mk], cl[mk], Wr) - D.r2_boot(y[mk], pn[mk], cl[mk], Wr))
                    bMd.append((D.tv_boot(ape(y, pm), cl, Wr, mk) - D.tv_boot(ape(y, pn), cl, Wr, mk)) * 100)
                bR2, bMd = np.concatenate(bR2), np.concatenate(bMd)
            lo_r, hi_r = np.percentile(bR2, [2.5, 97.5]); lo_m, hi_m = np.percentile(bMd, [2.5, 97.5])
            p_m = min(1.0, 2 * min((bMd >= 0).mean(), (bMd <= 0).mean()))
            dat_m = hi_m < 0; dat_r = lo_r > 0
            hieu.append(dict(dich=dich, huong=huong_ten, so_sanh=f"{moi} − {nen}", cach="thô (a)" if cach == "tho" else "hiệu chỉnh 200 tin (b)",
                             phep_chinh=cach == "hc", dR2=dR2, dR2_lo=lo_r, dR2_hi=hi_r, dMdAPE=dMd, dMdAPE_lo=lo_m, dMdAPE_hi=hi_m, p_MdAPE=p_m,
                             doc_MdAPE="giảm sai số" if dat_m else ("tăng sai số" if lo_m > 0 else "không phân biệt được với 0"),
                             doc_R2="tăng" if dat_r else ("giảm" if hi_r < 0 else "không phân biệt được với 0")))
            log(f"  {dich} {moi} − {nen} ({cach}): ΔR² {dR2:+.4f} [{lo_r:+.4f}; {hi_r:+.4f}], Δ MdAPE {dMd:+.2f} điểm % [{lo_m:+.2f}; {hi_m:+.2f}]")
    # ---- tham chiếu trong thành phố (S2) ----
    try:
        for k, o in tham_chieu(dich, ids).items():
            assert np.allclose(o.y.values, y, atol=1e-6), f"y lệch ở tham chiếu {k}"
            c = chi_so(y, o.pred.values)
            tc_rows.append(dict(dich=dich, thanh_pho=TEN[dich], mo_hinh=k, kich_ban="S2 phường chưa thấy, học trong thành phố", n_tin=n, **c))
            log(f"  tham chiếu {dich} S2 {k}: R² {c['R2']:.4f}, MdAPE {c['MdAPE']:.2f}%, PPE10 {c['PPE10']:.1f}%")
    except Exception as ex:
        log(f"  tham chiếu {dich}: LỖI {ex!r}")

if rows:
    ghi_csv(pd.DataFrame(rows), RA + "i_bang.csv"); ghi_csv(pd.DataFrame(hieu), RA + "i_hieu.csv")
    if tc_rows: ghi_csv(pd.DataFrame(tc_rows), RA + "i_tham_chieu.csv")
    log(f"Ghi {RA}i_bang.csv ({len(rows)} dòng), i_hieu.csv ({len(hieu)} dòng), i_tham_chieu.csv ({len(tc_rows)} dòng)")

# ---------- hình ----------
if rows:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T, TC = pd.DataFrame(rows), pd.DataFrame(tc_rows)
    dichs = [d for d in HUONG if d in set(T.dich)]
    fig, axs = plt.subplots(1, len(dichs), figsize=(5.2 * len(dichs), 5.0), sharey=False, squeeze=False)
    C_HC, C_THO, INK, INK2 = "#2a78d6", "#86b6ef", "#0b0b0b", "#52514e"
    for ax, d in zip(axs[0], dichs):
        t = T[T.dich == d].set_index("bac").loc[BAC]; x = np.arange(len(BAC)); w = 0.38
        ax.bar(x - w / 2 - 0.01, t.MdAPE_tho, w, color=C_THO, label="(a) thô: không biết gì về thành phố đích")
        ax.bar(x + w / 2 + 0.01, t.MdAPE_hc, w, color=C_HC, label="(b) hiệu chỉnh mức giá bằng 200 tin")
        vn = lambda v: f"{v:.1f}".replace(".", ",")
        for xi, v in zip(x, t.MdAPE_hc): ax.text(xi + w / 2 + 0.01, v + 0.6, vn(v), ha="center", va="bottom", fontsize=8, color=INK)
        for xi, v in zip(x, t.MdAPE_tho): ax.text(xi - w / 2 - 0.01, v + 0.6, vn(v), ha="center", va="bottom", fontsize=8, color=INK2)
        tc = TC[TC.dich == d] if len(TC) else TC
        v_du, v_k3 = None, None
        for _, r in tc.iterrows():
            if r.mo_hinh.startswith("đầy đủ"):
                ax.axhline(r.MdAPE, color=INK2, lw=1.2, ls="--"); v_du = r.MdAPE
            elif r.mo_hinh == "L0 + OSM (K3)":
                ax.axhline(r.MdAPE, color=INK2, lw=1.2, ls=":"); v_k3 = r.MdAPE
        if v_du is not None and v_k3 is not None:          # hai đường sát nhau → một nhãn gộp ở góc trái, phía dưới đường
            ax.text(-0.45, min(v_du, v_k3) - 1.0, f"trong thành phố: đủ {vn(v_du)}; đặc điểm + OSM {vn(v_k3)}",
                    ha="left", va="top", fontsize=7.5, color=INK2, zorder=5,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.5, alpha=0.9))
        ax.set_xticks(x); ax.set_xticklabels([TEN_BAC[b].replace(" + ", "\n+ ") for b in BAC], fontsize=8)
        ax.set_title(f"Đích: {TEN[d]}\n(học ở {TEN[HUONG[d][0]]} + {TEN[HUONG[d][1]]})", fontsize=10)
        ax.set_ylabel("MdAPE (%), thấp hơn là tốt hơn", fontsize=9)
        ax.set_ylim(0, max(T.MdAPE_tho.max(), T.MdAPE_hc.max()) * 1.12)
        ax.grid(axis="y", color="#e6e5e1", lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    h, l = axs[0][0].get_legend_handles_labels()
    from matplotlib.lines import Line2D
    h += [Line2D([], [], color=INK2, ls="--"), Line2D([], [], color=INK2, ls=":")]
    l += ["tham chiếu: học trong thành phố đích, phường chưa thấy, đủ đặc trưng", "tham chiếu: học trong thành phố đích, phường chưa thấy, đặc điểm + OSM"]
    fig.legend(h, l, loc="lower center", ncol=2, fontsize=8, frameon=False)
    fig.suptitle("Định giá ở thành phố chưa có tin nào: sai số theo bậc đặc trưng (nhà đất, phần CV)", fontsize=11)
    fig.tight_layout(rect=(0, 0.09, 1, 0.95))
    fg = "figures/" + ("fig_geo_i_thanh_pho_moi_thu.png" if THU else "fig_geo_i_thanh_pho_moi.png")
    if THU: fg = RA + "fig_geo_i_thanh_pho_moi_thu.png"
    fig.savefig(fg + ".tmp.png", dpi=200); os.replace(fg + ".tmp.png", fg)
    log(f"Ghi hình {fg}")
log("i3_tong_hop xong")

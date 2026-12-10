# geo_t T2: đánh giá đặc trưng hình thái trên PHẦN PHÁT TRIỂN (38.480 tin; tập kiểm tra geo_q bị loại bằng cột id, qua r_lib).
# (a) CV GroupKFold 5 theo đơn vị, fold seed 42 và 43: E++ + [nhóm] − E++, 8 ý (A, B, C, D, E, F, G, cả gói). Holm trên 8 ý ở seed 42.
# (b) Bỏ-một-tỉnh trên 18 vùng cho cả 8 ý (cả gói là chính); vùng bị bỏ không có mức giá khu vực.
# Luật giữ (điểm 477/478, ghi trước): Δ MdAPE < 0 và ΔR² > 0, KTC (mức Holm) của cả hai không chứa 0 ở seed 42; cùng dấu ở seed 43;
# ≥ 60% vùng có Δ MdAPE < 0 ở (b). Thêm (chỉ mô tả): riêng nhóm Nhà (không Đất), riêng tin "khớp".
# Ghi file sau mỗi (ý, seed, fold) và (ý, vùng); chạy lại thì bỏ qua phần đã có.
# Ra: results/geo/t_bang.csv, t_bo_mot_tinh.csv, t_mo_ta.csv, t_dat.json, figures/fig_geo_t_nhom.png.
import sys, os, json, time
sys.path.insert(0, "src/geo")
import r_lib                                     # cài bộ lọc loại tập kiểm tra cuối mới khi đọc q_scope
import numpy as np, pandas as pd, psutil
import t_lib as T
import q_mo_hinh as M
from khoa_nang import buoc_nang

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
log = T.Log(T.RES + "t_log.txt")
OOF = T.GOC_T + "t2_oof/"; os.makedirs(OOF, exist_ok=True)
t0 = time.time()
log(f"\n===== T2 đánh giá {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")


if __name__ == "__main__":
    b = r_lib.nap_dev()
    X, y, COLS = T.khung_epp(b)
    Y, D = T.nap_t(b, X)
    Y_DS = T.NHOM + ["GOI"]
    log(f"{len(b):,} tin phát triển, {b.unit.nunique():,} đơn vị, {b.vung_ma.nunique()} vùng; E++ {len(COLS)} cột; "
        f"cột hình thái: " + ", ".join(f"{g} {len(Y[g])}" for g in Y_DS))
    unit = b.unit.values; n = len(b)

    def du_doan(ten, cols, tr, te, etr, ete):
        f = f"{OOF}{ten}.npy"
        if os.path.exists(f):
            return np.load(f)
        p = M.fit_pred(X.iloc[tr][cols].assign(te_phuong=etr), y[tr], X.iloc[te][cols].assign(te_phuong=ete))
        np.save(f + ".tmp.npy", p); os.replace(f + ".tmp.npy", f)
        return p

    # ---------- (a) CV ----------
    P = {}
    for seed in (42, 43):
        FOLDS, TE = M.chia(b, y, seed)
        for y_ in ["nen"] + Y_DS:
            cols = COLS + ([] if y_ == "nen" else Y[y_])
            p = np.full(n, np.nan)
            can = [k for k in range(5) if not os.path.exists(f"{OOF}{y_}_s{seed}_f{k}.npy")]
            if can:
                with buoc_nang(f"geo_t:T2_{y_}_s{seed}", ram_gb=1.5):
                    for k in range(5):
                        (tr, te), (etr, ete) = FOLDS[k], TE[k]
                        p[te] = du_doan(f"{y_}_s{seed}_f{k}", cols, tr, te, etr, ete)
            else:
                for k in range(5):
                    p[FOLDS[k][1]] = np.load(f"{OOF}{y_}_s{seed}_f{k}.npy")
            assert not np.isnan(p).any()
            P[(y_, seed)] = p
        log(f"  seed {seed}: xong ({time.time() - t0:.0f} s); MdAPE nền {M.chi_so(y, P[('nen', seed)])['MdAPE']:.3f}%")

    bt = M.Boot(unit, y)
    rows, DD = [], {}
    for seed in (42, 43):
        for y_ in Y_DS:
            h = M.hieu(y, P[(y_, seed)], P[("nen", seed)], bt, f"E++ + {y_} − E++")
            DD[(y_, seed)] = h.pop("_dd")
            rows.append(dict(y=y_, seed=seed, n_cot=len(Y[y_]), **h, MdAPE_nen=M.chi_so(y, P[("nen", seed)])["MdAPE"],
                             MdAPE_y=M.chi_so(y, P[(y_, seed)])["MdAPE"]))
    A = pd.DataFrame(rows)
    # Holm trên 8 ý ở seed 42: p của ý = max(p_MdAPE, p_R2) (cả hai KTC phải không chứa 0, như geo_q)
    a42 = A[A.seed == 42].copy(); a42["p_y"] = a42[["p_MdAPE", "p_R2"]].max(1)
    o = a42.sort_values("p_y").index; dung = False; m_holm = len(Y_DS)
    for i, ix in enumerate(o):
        al = 0.05 / (m_holm - i); a42.loc[ix, "muc_holm"] = al
        dd = DD[(a42.loc[ix, "y"], 42)]
        a42.loc[ix, "dMdAPE_lo_holm"] = np.percentile(dd[:, 1], 100 * al / 2); a42.loc[ix, "dMdAPE_hi_holm"] = np.percentile(dd[:, 1], 100 * (1 - al / 2))
        a42.loc[ix, "dR2_lo_holm"] = np.percentile(dd[:, 0], 100 * al / 2); a42.loc[ix, "dR2_hi_holm"] = np.percentile(dd[:, 0], 100 * (1 - al / 2))
        ok = (not dung) and a42.loc[ix, "dMdAPE_hi_holm"] < 0 and a42.loc[ix, "dR2_lo_holm"] > 0
        a42.loc[ix, "qua_holm_s42"] = ok
        dung = dung or not ok
    A = A.merge(a42[["y", "p_y", "muc_holm", "dMdAPE_lo_holm", "dMdAPE_hi_holm", "dR2_lo_holm", "dR2_hi_holm", "qua_holm_s42"]], on="y", how="left")
    for ix in A.index:
        if A.seed[ix] == 43:
            A.loc[ix, ["muc_holm", "dMdAPE_lo_holm", "dMdAPE_hi_holm", "dR2_lo_holm", "dR2_hi_holm", "p_y"]] = np.nan
    log(f"(a) xong ({time.time() - t0:.0f} s)")

    # ---------- (b) bỏ-một-tỉnh ----------
    ph = b.phuong_k.values; rows_b = []
    vs = b.vung_ma.value_counts().index.tolist()
    for v in vs:
        te = np.where(b.vung_ma.values == v)[0]; tr = np.where(b.vung_ma.values != v)[0]
        etr, ete = M.te_phuong(ph, unit, y, tr, te, 42)
        assert np.allclose(ete, ete[0])
        can = [y_ for y_ in ["nen"] + Y_DS if not os.path.exists(f"{OOF}{y_}_loro_{v}.npy")]
        Pv = {}
        if can:
            with buoc_nang(f"geo_t:T2_loro_{v}", ram_gb=1.5):
                for y_ in ["nen"] + Y_DS:
                    Pv[y_] = du_doan(f"{y_}_loro_{v}", COLS + ([] if y_ == "nen" else Y[y_]), tr, te, etr, ete)
        else:
            Pv = {y_: np.load(f"{OOF}{y_}_loro_{v}.npy") for y_ in ["nen"] + Y_DS}
        c0 = M.chi_so(y[te], Pv["nen"])
        for y_ in Y_DS:
            c1 = M.chi_so(y[te], Pv[y_])
            rows_b.append(dict(vung=b.vung[te[0]], vung_ma=v, n=len(te), y=y_, MdAPE_nen=c0["MdAPE"], MdAPE_y=c1["MdAPE"],
                               dMdAPE=c1["MdAPE"] - c0["MdAPE"], dR2=c1["R2"] - c0["R2"]))
        log(f"  bỏ {v} ({len(te):,} tin): Δ MdAPE gói {rows_b[-1]['dMdAPE']:+.2f} điểm % ({time.time() - t0:.0f} s)")
    Bv = pd.DataFrame(rows_b)
    Bv.to_csv(T.RES + "t_bo_mot_tinh.csv", index=False, encoding="utf-8-sig")
    tl = Bv.assign(tot=Bv.dMdAPE < 0).groupby("y").agg(n_vung_cai_thien=("tot", "sum"), n_vung=("tot", "size"))
    A = A.merge(tl, left_on="y", right_index=True, how="left")
    A["ti_le_vung_cai_thien"] = A.n_vung_cai_thien / A.n_vung

    # ---------- luật giữ ----------
    kl = {}
    for y_ in Y_DS:
        r42 = A[(A.y == y_) & (A.seed == 42)].iloc[0]; r43 = A[(A.y == y_) & (A.seed == 43)].iloc[0]
        c1 = bool(r42.qua_holm_s42); c2 = bool(r43.dMdAPE < 0 and r43.dR2 > 0); c3 = bool(r42.ti_le_vung_cai_thien >= 0.6)
        kl[y_] = ("đạt" if c1 and c2 and c3 else "không đạt") + f" (Holm s42 {'có' if c1 else 'không'}; s43 cùng dấu {'có' if c2 else 'không'}; " \
                 f"vùng cải thiện {int(r42.n_vung_cai_thien)}/{int(r42.n_vung)})"
    A["ket_luan"] = A.y.map(kl)
    gia_tv = float(b.Price.median())
    A["tien_trieu_moi_can"] = A.dMdAPE / 100 * gia_tv
    A.to_csv(T.RES + "t_bang.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 250)
    c = ["y", "seed", "n_cot", "MdAPE_nen", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dMdAPE_lo_holm", "dMdAPE_hi_holm", "dR2", "dR2_lo", "dR2_hi",
         "dPPE10", "n_vung_cai_thien"]
    log("(a)+(b):\n" + A[c].round(4).to_string(index=False))
    log("Kết luận:\n" + "\n".join(f"  {k}: {v}" for k, v in kl.items()))
    dat = [g for g in T.NHOM if kl[g].startswith("đạt")]
    goi_dat = kl["GOI"].startswith("đạt")
    T.ghi_json({"nhom_dat": dat, "goi_dat": goi_dat, "cot": [c_ for g in dat for c_ in Y[g]], "m_holm": m_holm, "gia_trung_vi_trieu": gia_tv,
                "luc": time.strftime("%Y-%m-%d %H:%M:%S")}, T.RES + "t_dat.json")

    # ---------- mô tả: nhóm Nhà, tin khớp (seed 42) ----------
    rows_m = []
    khop = D.TA__khop.values > 0
    for ten, msk in [("Gộp", np.ones(n, bool)), ("Nhà (không Đất)", X.la_dat.values == 0), ("Đất", X.la_dat.values == 1),
                     ("Tin khớp khối", khop), ("Tin không khớp", ~khop), ("Nhà và khớp", (X.la_dat.values == 0) & khop)]:
        bs = M.Boot(unit[msk], y[msk])
        for y_ in Y_DS:
            h = M.hieu(y[msk], P[(y_, 42)][msk], P[("nen", 42)][msk], bs, f"E++ + {y_} − E++"); h.pop("_dd")
            rows_m.append(dict(pham_vi=ten, n=int(msk.sum()), y=y_, **h))
    Mt = pd.DataFrame(rows_m); Mt.to_csv(T.RES + "t_mo_ta.csv", index=False, encoding="utf-8-sig")
    log("Mô tả (seed 42, cả gói):\n" + Mt[Mt.y == "GOI"][["pham_vi", "n", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2"]].round(3).to_string(index=False))

    # ---------- hình ----------
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    TEN = {"A": "A. Khối tại căn", "B": "B. Quan hệ với đường", "C": "C. Chung tường", "D": "D. Hạt đô thị", "E": "E. Khối lớn lân cận",
           "F": "F. Khoảng trống", "G": "G. Khối / diện tích đất", "GOI": "Cả gói A–G"}
    a = A[A.seed == 42].set_index("y").loc[Y_DS[::-1]]
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    yy = np.arange(len(a))
    mau = ["#2a7f62" if kl[i].startswith("đạt") else "#8c8c8c" for i in a.index]
    ax.errorbar(a.dMdAPE, yy, xerr=[a.dMdAPE - a.dMdAPE_lo, a.dMdAPE_hi - a.dMdAPE], fmt="none", ecolor="#bbbbbb", elinewidth=6, alpha=.6)
    ax.errorbar(a.dMdAPE, yy, xerr=[a.dMdAPE - a.dMdAPE_lo_holm, a.dMdAPE_hi_holm - a.dMdAPE], fmt="none", ecolor="#555555", capsize=3)
    ax.scatter(a.dMdAPE, yy, c=mau, zorder=3, s=40)
    ax.axvline(0, color="k", lw=.8)
    ax.set_yticks(yy); ax.set_yticklabels([f"{TEN[i]}  ({int(a.n_vung_cai_thien[i])}/{int(a.n_vung[i])} vùng tốt hơn)" for i in a.index])
    ax.set_xlabel("Thay đổi sai số trung vị so với mô hình vị trí hiện có (điểm %)\n(âm = tốt hơn; vạch xám nhạt: KTC 95%, vạch đậm: KTC sau hiệu chỉnh Holm)")
    ax.set_title("Hình thái công trình tại căn (Open Buildings): thêm vào mô hình có giúp không?")
    fig.tight_layout(); fig.savefig("figures/fig_geo_t_nhom.png", dpi=200); plt.close(fig)
    log(f"T2 xong ({time.time() - t0:.0f} s)")

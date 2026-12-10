# H2 (geo_h): làm lại A1(b) với 2.000 cụm chọn LỒNG trong từng fold ngoài (h2a_chon_cum.py). Cùng các bản của A1(b):
# đủ, chỉ 2.000, chỉ g, bỏ g (7 nhóm); xếp chồng vào v7; so với v7: ΔR², ΔMdAPE, ΔPPE10 (bootstrap theo nhóm của kịch bản), phân rã trong/giữa đơn vị,
# tỉ trọng so với bản "đủ"; bảng cũ/mới cạnh nhau. Bộ kiểm rò rỉ (như a1b) cho bản S2 có ΔR² > 0,02.
# Mọi mô hình chạy lại với n_jobs 2 (kể cả v7, "đủ"; đối chiếu với OOF cũ n_jobs 6 để đo lệch do số luồng).
# Chạy: python src/geo/h2_nhom.py [S1|S2] → results/geo/h2_<kb>_hieu.csv, h2_<kb>_mo_hinh.csv, h2_<kb>_cu_moi.csv, h2_log.txt
import sys, re
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd
from h_lib import *
from w6_phan_ra import phan_ra

log = Log(KQ / "h2_log.txt")
KBS = [a for a in sys.argv[1:] if a in ("S1", "S2")] or ["S1", "S2"]
NHOM = ["vi_mo", "dia_danh", "cau_truc", "phap_ly", "tinh_trang", "tiep_thi", "khac"]
CF = pd.read_csv(KQ / "h2_cum_tu_fold.csv", encoding="utf-8-sig")
NHAN = pd.read_csv(KQ / "h2_nhan.csv", encoding="utf-8-sig").drop_duplicates("cum_tu").set_index("cum_tu").nhom
CF["nhom"] = CF.cum_tu.map(NHAN); assert CF.nhom.notna().all()
TEN_BT = ["day_du", "chi_2000"] + [f"{a}_{g}" for g in NHOM for a in ("chi", "bo")]
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | H2 {KBS} | thử={THU} | git {git_commit()} | {len(TEN_BT)} biến thể =====")
D = Du(sat=False)
GIA = re.compile(r"tỷ|tỉ|triệu|\btr\b|giá|đồng|usd|vnđ|thương lượng|bớt|lộc")


def bt_cua(kb):
    """bt_fold(f) → {tên biến thể: None | ("chi", set) | ("bo", set)} với tập cụm của fold f."""
    def h(f):
        x = CF[(CF.kich_ban == kb) & (CF.fold == f)]; assert len(x) > 0, (kb, f)
        bt = {"day_du": None, "chi_2000": ("chi", set(x.cum_tu))}
        for g in NHOM:
            s = set(x.cum_tu[x.nhom == g])
            bt[f"chi_{g}"] = ("chi", s); bt[f"bo_{g}"] = ("bo", s)      # nhóm rỗng ở một fold: "chi" → điểm hằng (trung bình), "bo" = đủ
        return bt
    return h


def gan_trung(V, area, tr, te, nguong=0.97, lech_dt=0.01):      # chép nguyên văn src/geo/a1b_nhom.py (từ src/w4/do_7e_hoc_thuoc.py)
    Vn = V / np.linalg.norm(V, axis=1, keepdims=True)
    o = np.argsort(area[tr], kind="stable"); at, Vt = area[tr][o], Vn[tr][o]
    ate = area[te]; uniq, inv = np.unique(ate, return_inverse=True); thu_tu = np.argsort(inv, kind="stable"); ranh = np.searchsorted(inv[thu_tu], np.arange(len(uniq) + 1))
    co = np.zeros(len(te), bool)
    for k, a in enumerate(uniq):
        j0, j1 = np.searchsorted(at, a * (1 - lech_dt), "left"), np.searchsorted(at, a * (1 + lech_dt), "right")
        if j1 <= j0: continue
        idx = thu_tu[ranh[k]:ranh[k + 1]]
        for s in range(0, len(idx), 2000):
            ii = idx[s:s + 2000]; co[ii] = ((Vn[te[ii]] @ Vt[j0:j1].T) >= nguong).any(1)
    return co


for kb in KBS:
    t0 = time.time(); log(f"\n--- {KB[kb]['ten']} (chọn cụm lồng) ---")
    S = diem_ridge_long(D, kb, bt_cua(kb), "h2", log=log)
    # kiểm đường code: điểm "đủ" phải trùng điểm a1 đã lưu (không phụ thuộc chọn cụm)
    if not THU:
        lech = 0.0
        for f in S["day_du"]:
            d = pd.read_parquet(OUT / "a_diem" / f"{kb}__a1__f{f}.parquet")
            lech = max(lech, np.abs(d[d.vai_tro == "hoc"].day_du.values - S["day_du"][f][0]).max(), np.abs(d[d.vai_tro == "kiem_tra"].day_du.values - S["day_du"][f][1]).max())
        log(f"Kiểm: điểm Ridge 'đủ' so với a_diem/{kb}__a1 (geo_a): lệch lớn nhất {lech:.2e}")
    P = {"v7": chay(D, kb, "h2_v7", V6, True, them=[h_txt_pca], log=log, ghi_chu="H2 v7 (n_jobs 2)")}
    for v in TEN_BT:
        P[v] = chay(D, kb, f"h2_{v}", V6, True, them=[h_txt_pca, h_ridge(S[v])], log=log, ghi_chu=f"H2 v7 + Ridge {v} (cụm chọn lồng)")
    if not THU:
        for ten_ in ["v7", "day_du"]:
            c = pd.read_parquet(OUT / "a_oof" / f"a1_{ten_}__{kb}.parquet")
            assert (c.scope_row.values == D.bcv.scope_row.values).all()
            log(f"Kiểm: {ten_} n_jobs 2 so với a_oof/a1_{ten_} (n_jobs 6): lệch dự đoán lớn nhất {np.abs(c.pred.values - P[ten_]).max():.2e}; "
                f"R² {metrics(D.yc, P[ten_])['R2']:.4f} so với {metrics(D.yc, c.pred.values)['R2']:.4f}")
    mm = np.all([np.isfinite(x) for x in P.values()], axis=0)
    yc, bcv = D.yc[mm], D.bcv[mm].reset_index(drop=True)
    M, H = danh_gia(yc, D.cum(kb)[mm], {k: x[mm] for k, x in P.items()}, [(v, "v7") for v in TEN_BT])
    _, PR = phan_ra(bcv, yc, {k: x[mm] for k, x in P.items()}, base="v7")
    PR["bien_the"] = PR.so_sanh.str.split(" − ").str[0]
    H["bien_the"] = H.a
    H = H.merge(PR[["bien_the", "d_giua", "d_giua_lo", "d_giua_hi", "d_trong", "d_trong_lo", "d_trong_hi"]], on="bien_the", how="left")
    d_du = H.set_index("bien_the").dR2["day_du"]; dm_du = H.set_index("bien_the").dMdAPE["day_du"]
    H["ti_trong_dR2"] = H.dR2 / d_du; H["ti_trong_dMdAPE"] = H.dMdAPE / dm_du
    H["mat_khi_bo_dR2"] = np.where(H.bien_the.str.startswith("bo_"), d_du - H.dR2, np.nan)
    H["tang_giua"] = -H.d_giua; H["tang_trong"] = -H.d_trong
    H["phan_trong_pct"] = H.tang_trong / (H.tang_giua + H.tang_trong) * 100
    H.insert(0, "kich_ban", kb); M.insert(0, "kich_ban", kb)
    ghi_csv(H, KQ / f"h2_{kb}_hieu.csv"); ghi_csv(M, KQ / f"h2_{kb}_mo_hinh.csv")
    for x in H.itertuples():
        log(f"  {x.bien_the:16s} ΔR² {x.dR2:+.4f} [{x.dR2_lo:+.4f}; {x.dR2_hi:+.4f}] | ΔMdAPE {x.dMdAPE:+.2f} [{x.dMdAPE_lo:+.2f}; {x.dMdAPE_hi:+.2f}] | "
            f"tỉ trọng R² {x.ti_trong_dR2:.0%} | tăng giữa {x.tang_giua:+.4f} trong {x.tang_trong:+.4f} ({x.phan_trong_pct:.0f}% trong)")
    # bảng cũ / mới cạnh nhau
    cu_f = OUT / f"a1b_{kb}_hieu.csv"
    if cu_f.exists():
        cu = pd.read_csv(cu_f, encoding="utf-8-sig")
        cot = ["dR2", "dR2_lo", "dR2_hi", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "ti_trong_dR2", "phan_trong_pct"]
        CM = cu[["bien_the"] + cot].merge(H[["bien_the"] + cot], on="bien_the", suffixes=("_cu", "_moi"), how="right")
        CM["dR2_moi_tru_cu"] = CM.dR2_moi - CM.dR2_cu; CM["dMdAPE_moi_tru_cu"] = CM.dMdAPE_moi - CM.dMdAPE_cu
        CM.insert(0, "kich_ban", kb); ghi_csv(CM, KQ / f"h2_{kb}_cu_moi.csv")
        log("  Cũ (chọn trên toàn CV) → mới (chọn lồng): " + "; ".join(f"{r.bien_the} {r.dR2_cu:+.4f}→{r.dR2_moi:+.4f}" for r in CM.itertuples()))

    # ---------- bộ kiểm rò rỉ cho bản S2 có ΔR² > 0,02 ("đủ" không đổi so với geo_a: dùng lại kết quả cũ, không chạy lại phép giả) ----------
    if kb != "S2" and not THU:
        log(f"  ({(time.time() - t0) / 60:.1f} phút)"); continue
    co = [v for v in H.bien_the if H.set_index("bien_the").dR2[v] > (0.02 if not THU else -1)]
    if THU: co = co[:2]
    log(f"  Bản có ΔR² > 0,02 (kiểm rò rỉ): {co if co else 'không có'}")
    if co:
        try:
            q = []
            for v in co:
                for f in sorted(CF[CF.kich_ban == kb].fold.unique()):
                    x = CF[(CF.kich_ban == kb) & (CF.fold == f)]
                    if v == "day_du" or v == "chi_2000": tap = x
                    elif v.startswith("chi_"): tap = x[x.nhom == v[4:]]
                    else: tap = x[x.nhom != v[3:]]
                    for r in tap.itertuples():
                        if GIA.search(r.cum_tu) or re.search(r"[0-9]", r.cum_tu):
                            q.append(dict(kich_ban=kb, bien_the=v, fold=int(f), cum_tu=r.cum_tu, nhom=r.nhom, he_so=float(r.he_so)))
            Q = pd.DataFrame(q, columns=["kich_ban", "bien_the", "fold", "cum_tu", "nhom", "he_so"])
            Qg = Q.groupby(["kich_ban", "bien_the", "cum_tu", "nhom"]).agg(so_fold=("fold", "size"), he_so_tb=("he_so", "mean")).reset_index() if len(Q) else Q
            ghi_csv(Qg, KQ / f"h2_{kb}_kiem_quet.csv")
            log(f"  (1) quét từ vựng (trong cụm đã chọn của từng fold): {Qg.cum_tu.nunique() if len(Qg) else 0} cụm có từ chỉ giá/tiền hoặc chữ số → h2_{kb}_kiem_quet.csv")
        except Exception as e:
            log(f"  (1) quét từ vựng LỖI: {e}")
        try:
            V = D.V(); area = np.exp(D.b.ln_area.values); DUP = np.zeros(len(D.b), bool)
            for f, tr, te in D.folds(kb):
                DUP[te] = gan_trung(V, area, tr, te)
            dup = DUP[D.cv][mm]; g = []
            for v in co:
                for ten_, m_ in [("co_gan_trung", dup), ("khong_gan_trung", ~dup)]:
                    g.append(dict(kich_ban=kb, bien_the=v, nhom_tin=ten_, so_tin=int(m_.sum()),
                                  dR2=metrics(yc[m_], P[v][mm][m_])["R2"] - metrics(yc[m_], P["v7"][mm][m_])["R2"] if m_.sum() > 2 else np.nan))
            ghi_csv(pd.DataFrame(g), KQ / f"h2_{kb}_kiem_gan_trung.csv")
            log(f"  (2) gần trùng: {dup.mean():.1%} tin kiểm tra có tin học gần trùng; " + "; ".join(f"{r['bien_the']} {r['nhom_tin']} {r['dR2']:+.4f}" for r in g))
        except Exception as e:
            log(f"  (2) gần trùng LỖI: {e}")
        try:
            co_x = [v for v in co if v != "day_du"] if not THU else co
            if co_x:
                bt = bt_cua(kb)
                Sx = diem_ridge_long(D, kb, lambda f: {v: bt(f)[v] for v in co_x}, "h2_xao", log=log, xao=True)
                gr = []
                for v in co_x:
                    px = chay(D, kb, f"h2_xao_{v}", V6, True, them=[h_txt_pca, h_ridge(Sx[v])], log=log, ghi_chu=f"H2 phép giả xáo văn bản {v}")
                    _, Hx = danh_gia(yc, D.cum(kb)[mm], {"v7": P["v7"][mm], "xao": px[mm]}, [("xao", "v7")])
                    r = Hx.iloc[0]; gr.append(dict(kich_ban=kb, bien_the=v, dR2_xao=r.dR2, lo=r.dR2_lo, hi=r.dR2_hi, dMdAPE_xao=r.dMdAPE))
                    log(f"  (3) phép giả {v}: ΔR² {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] (đạt nếu KTC chứa 0 hoặc âm)")
                    ghi_csv(pd.DataFrame(gr), KQ / f"h2_{kb}_kiem_gia.csv")
            if "day_du" in co and not THU:
                log("  (3) phép giả bản 'đủ': không đổi so với geo_a (a1b_S2_kiem_gia.csv), không chạy lại")
        except Exception as e:
            log(f"  (3) phép giả LỖI: {e}")
    log(f"  ({(time.time() - t0) / 60:.1f} phút)")
log("Xong H2.")

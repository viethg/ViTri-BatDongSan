# A1(b) geo_a: điểm Ridge TF-IDF chỉ trên / bỏ cụm từ của từng nhóm (nhãn LLM của A1(a)), xếp chồng vào v7, ở S1 và S2.
# So với v7: ΔR², ΔMdAPE, ΔPPE10 (bootstrap theo nhóm của kịch bản), phân rã trong/giữa đơn vị (w6_phan_ra), tỉ trọng so với bản "đủ".
# Bộ kiểm rò rỉ cho bản có ΔR² > 0,02: quét từ vựng, mức tăng ở tin có / không có tin gần trùng, phép giả xáo văn bản.
# Chạy: python src/geo/a1b_nhom.py [S1|S2] → results/geo/a1b_<kb>_*.csv, a1b_log.txt. GEO_THU=1: chạy thử.
import sys, re
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd
from a_lib import *
from w6_phan_ra import phan_ra

log = Log(KQ / "a1b_log.txt")
KBS = [a for a in sys.argv[1:] if a in KB] or ["S1", "S2"]
NHOM = ["vi_mo", "dia_danh", "cau_truc", "phap_ly", "tinh_trang", "tiep_thi", "khac"]
NH = pd.read_csv(KQ / "a1_nhom_cum_tu.csv", encoding="utf-8-sig")
BT = {"day_du": None, "chi_2000": ("chi", set(NH.cum_tu))}
for g in NHOM:
    s = set(NH.cum_tu[NH.nhom == g])
    if s:
        BT[f"chi_{g}"] = ("chi", s); BT[f"bo_{g}"] = ("bo", s)
log(f"===== {time.strftime('%Y-%m-%d %H:%M')} | A1(b) {KBS} | thử={THU} | {len(BT)} biến thể; số cụm mỗi nhóm: {dict(NH.nhom.value_counts())} =====")
D = Du(sat=False)
GIA = re.compile(r"tỷ|tỉ|triệu|\btr\b|giá|đồng|usd|vnđ|thương lượng|bớt|lộc")


def gan_trung(V, area, tr, te, nguong=0.97, lech_dt=0.01):      # chép nguyên văn src/w4/do_7e_hoc_thuoc.py (từ cham_tap_khoa.py)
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
    t0 = time.time(); log(f"\n--- {KB[kb]['ten']} ---")
    S = diem_ridge(D, kb, BT, "a1", log=log)
    if kb == "S1" and not THU:
        cu = diem_ridge_s1_cu(D)
        lech = max(max(np.abs(S["day_du"][f][0] - cu[f][0]).max(), np.abs(S["day_du"][f][1] - cu[f][1]).max()) for f in cu)
        log(f"Kiểm: điểm Ridge 'đủ' ở S1 so với điểm 7e đã lưu: lệch lớn nhất {lech:.2e}")
    P = {"v7": chay(D, kb, "a1_v7", V6, True, them=[h_txt_pca], log=log, ghi_chu="A1 v7")}
    if kb == "S1" and not THU:
        cu = pd.read_parquet(ROOT / "results/w2/oof_p1/w4_2b_D_txt__fold_don_vi_s42.parquet").set_index("scope_row").loc[D.bcv.scope_row]
        log(f"Kiểm: v7 ở S1 so với OOF đã lưu (w4_2b_D_txt): lệch lớn nhất {np.abs(cu.pred.values - P['v7']).max():.2e}")
    for v in BT:
        P[v] = chay(D, kb, f"a1_{v}", V6, True, them=[h_txt_pca, h_ridge(S[v])], log=log, ghi_chu=f"A1 v7 + Ridge {v}")
    mm = np.all([np.isfinite(x) for x in P.values()], axis=0)
    yc, bcv = D.yc[mm], D.bcv[mm].reset_index(drop=True)
    M, H = danh_gia(yc, D.cum(kb)[mm], {k: x[mm] for k, x in P.items()}, [(v, "v7") for v in BT])
    _, PR = phan_ra(bcv, yc, {k: x[mm] for k, x in P.items()}, base="v7")
    PR["bien_the"] = PR.so_sanh.str.split(" − ").str[0]
    H["bien_the"] = H.a
    H = H.merge(PR[["bien_the", "d_giua", "d_giua_lo", "d_giua_hi", "d_trong", "d_trong_lo", "d_trong_hi"]], on="bien_the", how="left")
    d_du = H.set_index("bien_the").dR2["day_du"]; dm_du = H.set_index("bien_the").dMdAPE["day_du"]
    H["ti_trong_dR2"] = H.dR2 / d_du; H["ti_trong_dMdAPE"] = H.dMdAPE / dm_du
    H["mat_khi_bo_dR2"] = np.where(H.bien_the.str.startswith("bo_"), d_du - H.dR2, np.nan)
    # tăng giữa / trong đơn vị = −Δ (phần sai số giảm); phần trong = tăng trong / (tăng giữa + tăng trong)
    H["tang_giua"] = -H.d_giua; H["tang_trong"] = -H.d_trong
    H["phan_trong_pct"] = H.tang_trong / (H.tang_giua + H.tang_trong) * 100
    H.insert(0, "kich_ban", kb); M.insert(0, "kich_ban", kb)
    ghi_csv(H, KQ / f"a1b_{kb}_hieu.csv"); ghi_csv(M, KQ / f"a1b_{kb}_mo_hinh.csv")
    for x in H.itertuples():
        log(f"  {x.bien_the:16s} ΔR² {x.dR2:+.4f} [{x.dR2_lo:+.4f}; {x.dR2_hi:+.4f}] | ΔMdAPE {x.dMdAPE:+.2f} [{x.dMdAPE_lo:+.2f}; {x.dMdAPE_hi:+.2f}] | "
            f"tỉ trọng R² {x.ti_trong_dR2:.0%} | tăng giữa {x.tang_giua:+.4f} trong {x.tang_trong:+.4f} ({x.phan_trong_pct:.0f}% trong)")

    # ---------- bộ kiểm rò rỉ cho bản ΔR² > 0,02 ----------
    co = [v for v in H.bien_the if H.set_index("bien_the").dR2[v] > (0.02 if not THU else -1)]
    if THU: co = co[:2]                                   # chạy thử: ép chạy nhánh kiểm rò rỉ
    log(f"  Bản có ΔR² > 0,02 (kiểm rò rỉ): {co if co else 'không có'}")
    if co:
        # (1) quét từ vựng: cụm đã gán thuộc bản đó có từ chỉ giá / tiền
        q = []
        for v in co:
            bt = BT[v]; tap = set(NH.cum_tu) if bt is None else (bt[1] if bt[0] == "chi" else set(NH.cum_tu) - bt[1])
            for c in sorted(tap):
                if GIA.search(c) or re.search(r"[0-9]", c):
                    q.append(dict(kich_ban=kb, bien_the=v, cum_tu=c, he_so=float(NH.he_so[NH.cum_tu == c].iloc[0])))
        ghi_csv(pd.DataFrame(q, columns=["kich_ban", "bien_the", "cum_tu", "he_so"]), KQ / f"a1b_{kb}_kiem_quet.csv")
        log(f"  (1) quét từ vựng (trong 2.000 cụm đã gán): {len(q)} cụm có từ chỉ giá/tiền hoặc chữ số → a1b_{kb}_kiem_quet.csv")
        # (2) gần trùng: ΔR² trên tin kiểm tra có / không có tin học gần trùng
        V = D.V(); area = np.exp(D.b.ln_area.values); DUP = np.zeros(len(D.b), bool)
        for f, tr, te in D.folds(kb):
            DUP[te] = gan_trung(V, area, tr, te)
        dup = DUP[D.cv][mm]; g = []
        for v in co:
            for ten_, m_ in [("co_gan_trung", dup), ("khong_gan_trung", ~dup)]:
                g.append(dict(kich_ban=kb, bien_the=v, nhom_tin=ten_, so_tin=int(m_.sum()),
                              dR2=metrics(yc[m_], P[v][mm][m_])["R2"] - metrics(yc[m_], P["v7"][mm][m_])["R2"]))
        ghi_csv(pd.DataFrame(g), KQ / f"a1b_{kb}_kiem_gan_trung.csv")
        log(f"  (2) gần trùng: {dup.mean():.1%} tin kiểm tra có tin học gần trùng; " +
            "; ".join(f"{r['bien_the']} {r['nhom_tin']} {r['dR2']:+.4f}" for r in g))
        # (3) phép giả: xáo văn bản giữa các tin trong phần học, dựng lại điểm Ridge, xếp chồng lại
        Sx = diem_ridge(D, kb, {v: BT[v] for v in co}, "a1_xao", log=log, xao=True)
        gr = []
        for v in co:
            px = chay(D, kb, f"a1_xao_{v}", V6, True, them=[h_txt_pca, h_ridge(Sx[v])], log=log, ghi_chu=f"A1 phép giả xáo văn bản {v}")
            _, Hx = danh_gia(yc, D.cum(kb)[mm], {"v7": P["v7"][mm], "xao": px[mm]}, [("xao", "v7")])
            r = Hx.iloc[0]; gr.append(dict(kich_ban=kb, bien_the=v, dR2_xao=r.dR2, lo=r.dR2_lo, hi=r.dR2_hi, dMdAPE_xao=r.dMdAPE))
            log(f"  (3) phép giả {v}: ΔR² {r.dR2:+.4f} [{r.dR2_lo:+.4f}; {r.dR2_hi:+.4f}] (đạt nếu KTC chứa 0 hoặc âm)")
        ghi_csv(pd.DataFrame(gr), KQ / f"a1b_{kb}_kiem_gia.csv")
    log(f"  ({(time.time() - t0) / 60:.1f} phút)")
log("Xong A1(b).")

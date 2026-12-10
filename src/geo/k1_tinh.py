# geo_k bước 1: một thành phố đích → (1) kiểm tương đương H0 với geo_i cách (b); (2) các ô (bậc, cách rút, n), mỗi ô 20 lần rút,
#   mỗi lần: H0/H1/H2 → chỉ số điểm trên tin đích ngoài mẫu hiệu chỉnh + bootstrap theo nhóm đơn vị (cùng trọng số W cho mọi lần rút).
# Ra: results/geo/k_kiem_{tp}.csv; results/geo/k_o/{tp}_{bac}_{rut}_n{N}.npz (ghi tạm rồi os.replace; có rồi thì bỏ qua).
#   rut = nn (ngẫu nhiên, như i3_tong_hop) | pt (phân tầng theo quận; kèm so H1 với rút ngẫu nhiên cùng chỉ số lần rút,
#   chấm trên phần giao: tin không thuộc mẫu nào trong hai mẫu).
# Mã thoát: 0 xong; 1 có ô lỗi (đã ghi k_log.txt); 3 kiểm tương đương không khớp → không chạy phần chính.
# Chạy: python src/geo/k1_tinh.py --tp dn [--thu]   (--thu: 2 lần rút, 50 lần bootstrap, ghi results/geo/k_thu/)
import sys, os, time, json, traceback, argparse
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd
import d_lib as DL
import k_lib as K

ap = argparse.ArgumentParser(); ap.add_argument("--tp", required=True, choices=["dn", "hcm", "hn"]); ap.add_argument("--thu", action="store_true")
A = ap.parse_args(); tp, THU = A.tp, A.thu
LAP = 2 if THU else K.LAP
B = 50 if THU else K.B
RA = K.OUT + ("k_thu/" if THU else "")
OD = RA + "k_o/"; os.makedirs(OD, exist_ok=True)
log = K.Log(RA + "k_log.txt")
log(f"\n===== k1_tinh {tp}{' THỬ' if THU else ''} {time.strftime('%Y-%m-%d %H:%M:%S')} (lần rút {LAP}, bootstrap {B}) =====")

D = K.nap(tp); y, n = D["y"], D["n"]
muc = pd.Series(D["muc"]).value_counts().to_dict()
log(f"{tp}: {n} tin, {D['Q']} quận, {len(set(D['nhom']))} nhóm đơn vị; tọa độ theo mức {muc}; không tọa độ {int((~D['ok']).sum())}; "
    f"vị trí khác nhau {len(D['U'])}")

# ---------- (1) kiểm tương đương: H0 = cách (b) của i3_tong_hop (luôn đủ 20 lần rút, chỉ số điểm) ----------
fk = RA + f"k_kiem_{tp}.csv"
ib = pd.read_csv(K.OUT + "i_bang.csv"); ih = pd.read_csv(K.OUT + "i_hieu.csv")
RUT20 = K.rut_nn(n, K.N_HC, K.LAP)
MK20 = []
for r in RUT20:
    mk = np.ones(n, bool); mk[r] = False; MK20.append(mk)
rows, md, PRH0 = [], {}, {}
if not THU:
    cl0, W0 = DL.trong_so(D["nhom"], 1000, 42); LO = 1000 // K.LAP
for b in K.BAC:
    cs, PRH0[b] = [], []
    for r, mk in zip(RUT20, MK20):
        pr, _ = K.hieu_chinh(D, D["P"][b], r, ("H0",)); PRH0[b].append(pr["H0"])
        cs.append(K.chi_so(y[mk], pr["H0"][mk]))
    md[b] = np.array([c["MdAPE"] for c in cs])
    t = ib[(ib.dich == tp) & (ib.bac == b)].iloc[0]
    for ten, v, ref in [("MdAPE_hc", md[b].mean(), t.MdAPE_hc), ("MdAPE_hc_min", md[b].min(), t.MdAPE_hc_min),
                        ("MdAPE_hc_max", md[b].max(), t.MdAPE_hc_max), ("R2_hc", np.mean([c["R2"] for c in cs]), t.R2_hc),
                        ("PPE10_hc", np.mean([c["PPE10"] for c in cs]), t.PPE10_hc)]:
        rows.append(dict(dich=tp, muc=f"i_bang {b} {ten}", gia_tri_k=v, gia_tri_i=ref, lech=v - ref,
                         loai="MdAPE (điều kiện)" if ten.startswith("MdAPE") else "khác (tham khảo)"))
for moi, nen in [("T1", "T0"), ("T3", "T1"), ("T2", "T0")]:
    t = ih[(ih.dich == tp) & (ih.so_sanh == f"{moi} − {nen}") & ih.cach.str.contains("(b)", regex=False)].iloc[0]
    rows.append(dict(dich=tp, muc=f"i_hieu {moi} − {nen} (b) dMdAPE", gia_tri_k=(md[moi] - md[nen]).mean(), gia_tri_i=t.dMdAPE,
                     lech=(md[moi] - md[nen]).mean() - t.dMdAPE, loai="MdAPE (điều kiện)"))
    if not THU:     # KTC theo đúng cách của i3 (lần lặp i dùng lần rút i // 50) — tham khảo, không là điều kiện
        bMd = []
        for i, mk in enumerate(MK20):
            Wr = W0[i * LO:(i + 1) * LO]
            bMd.append((DL.tv_boot(K.ape(y, PRH0[moi][i]), cl0, Wr, mk) - DL.tv_boot(K.ape(y, PRH0[nen][i]), cl0, Wr, mk)) * 100)
        lo, hi = np.percentile(np.concatenate(bMd), [2.5, 97.5])
        rows.append(dict(dich=tp, muc=f"i_hieu {moi} − {nen} (b) KTC dưới", gia_tri_k=lo, gia_tri_i=t.dMdAPE_lo, lech=lo - t.dMdAPE_lo, loai="KTC (tham khảo)"))
        rows.append(dict(dich=tp, muc=f"i_hieu {moi} − {nen} (b) KTC trên", gia_tri_k=hi, gia_tri_i=t.dMdAPE_hi, lech=hi - t.dMdAPE_hi, loai="KTC (tham khảo)"))
KT = pd.DataFrame(rows)
KT["nguong"] = np.where(KT.muc.str.contains("R2_hc"), 1e-4, 0.01)     # R² lệch ≤ 0,0001; MdAPE, PPE10, KTC lệch ≤ 0,01 điểm %
KT["khop"] = KT.lech.abs() <= KT.nguong
K.ghi_csv(KT, fk)
dk = KT[KT.loai == "MdAPE (điều kiện)"]
log(f"kiểm tương đương {tp}: {int(dk.khop.sum())}/{len(dk)} số MdAPE khớp (lệch lớn nhất {dk.lech.abs().max():.2e} điểm %); "
    f"tham khảo khớp {int(KT[KT.loai != 'MdAPE (điều kiện)'].khop.sum())}/{int((KT.loai != 'MdAPE (điều kiện)').sum())}")
if not dk.khop.all():
    log(f"KHÔNG KHỚP → dừng phần chính {tp}. Dòng lệch:\n{dk[~dk.khop].to_string()}")
    sys.exit(3)
del PRH0

# ---------- (2) các ô ----------
cl, W = DL.trong_so(D["nhom"], B, 42)
O_LIST = [(b, "nn", 200) for b in K.BAC] + [("T1", "nn", N) for N in K.N_LIST if N != 200] + [("T1", "pt", 200)]
loi = []
for bac, rut, N in O_LIST:
    f = OD + f"{tp}_{bac}_{rut}_n{N}.npz"
    if os.path.exists(f):
        log(f"  {tp} {bac} {rut} n={N}: đã có, bỏ qua"); continue
    K.cho_ram(log)
    t0 = time.time()
    try:
        p = D["P"][bac]
        pb = None
        if rut == "nn":
            RUT = K.rut_nn(n, N, LAP)
        else:
            RUT, pb = K.rut_pt(D["quan"], N, LAP); RUTN = K.rut_nn(n, N, LAP)
        met = {m: np.zeros((LAP, 3)) for m in K.CACH}; boot = {m: np.zeros((LAP, 3, B), np.float32) for m in K.CACH}
        TS, ncham, kt_td = [], [], []
        ss = {"pt": np.zeros((LAP, 3)), "nn": np.zeros((LAP, 3))}; bss = {"pt": np.zeros((LAP, 3, B), np.float32), "nn": np.zeros((LAP, 3, B), np.float32)}
        n_giao = []
        for i, r in enumerate(RUT):
            assert len(np.unique(r)) == N
            mk = np.ones(n, bool); mk[r] = False
            pr, ts = K.hieu_chinh(D, p, r)
            for m in K.CACH:
                met[m][i], boot[m][i] = K.cham(D, pr[m], mk, cl, W)
            TS.append(ts); ncham.append(int(mk.sum())); kt_td.append(float((~D["ok"][mk]).mean()))
            if rut == "pt":
                rn = RUTN[i]; mi = mk.copy(); mi[rn] = False; n_giao.append(int(mi.sum()))
                prn, _ = K.hieu_chinh(D, p, rn, ("H0", "H1"))
                ss["pt"][i], bss["pt"][i] = K.cham(D, pr["H1"], mi, cl, W)
                ss["nn"][i], bss["nn"][i] = K.cham(D, prn["H1"], mi, cl, W)
        T = pd.DataFrame(TS)
        luu = {f"met_{m}": met[m] for m in K.CACH} | {f"boot_{m}": boot[m] for m in K.CACH}
        luu |= {f"ts_{c}": T[c].values.astype(float) for c in T.columns}
        luu |= dict(n_cham=np.array(ncham), ti_le_dich_khong_toa_do=np.array(kt_td), B=np.array(B), LAP=np.array(LAP))
        if rut == "pt":
            luu |= dict(ss_pt=ss["pt"], ss_nn=ss["nn"], bss_pt=bss["pt"], bss_nn=bss["nn"], n_giao=np.array(n_giao),
                        phan_bo=np.array(json.dumps(pb, ensure_ascii=False)))
        tmp = f + ".tmp.npz"; np.savez(tmp, **luu); os.replace(tmp, f)
        log(f"  {tp} {bac} {rut} n={N}: MdAPE H0 {met['H0'][:, 1].mean():.2f} | H1 {met['H1'][:, 1].mean():.2f} | H2 {met['H2'][:, 1].mean():.2f}; "
            f"k trung vị {np.median(T.k):.1f} [{T.k.min():.1f}; {T.k.max():.1f}], h trung vị {np.median(T.h):.1f} km; "
            f"quận có tin hiệu chỉnh {np.median(T.Q_hc):.0f}/{D['Q']}"
            + (f"; H1 phân tầng {ss['pt'][:, 1].mean():.2f} vs ngẫu nhiên {ss['nn'][:, 1].mean():.2f} (phần giao)" if rut == "pt" else "")
            + f" — {time.time() - t0:.0f} s")
    except Exception:
        loi.append((bac, rut, N)); log(f"  {tp} {bac} {rut} n={N}: LỖI\n{traceback.format_exc()}")
log(f"k1_tinh {tp} xong; ô lỗi: {loi if loi else 'không có'}")
sys.exit(1 if loi else 0)

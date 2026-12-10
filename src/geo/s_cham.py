# geo_s: chấm một kỹ thuật ở một chế độ, từng (fold | vùng bị bỏ) một; ghi file sau mỗi việc, chạy lại thì bỏ qua phần đã có.
#   python src/geo/s_cham.py <nen|S3|S1|S2> <s42|s43|loro> [--thu]
# nen = E++ (họ B, LightGBM như geo_q). S3 = E++ + 10 cột bề mặt giá nhiều thang. S1 = định giá so sánh (attention K=20, K=40; bản 1/khoảng cách).
# S2 = E++ + 32 cột biểu diễn mạng đường (data/interim/geo_s/s2_emb.parquet, từ s2_bieu_dien.py).
# Chống rò rỉ: giá chỉ từ phần học của fold, khác đơn vị; hàng huấn luyện tính lồng (fold trong theo đơn vị); bỏ-một-tỉnh: vùng bị bỏ không cho giá.
# Mỗi việc bọc bằng buoc_nang (khóa dùng chung với geo_t). Mã thoát 3 = hết hạn 08:30.
import sys, os, json, time
sys.path.insert(0, "src/geo")
import s_lib as S
from s_lib import M
import numpy as np, pandas as pd, psutil
from khoa_nang import buoc_nang
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)

KT, CD = sys.argv[1], sys.argv[2]
THU = "--thu" in sys.argv
TT = "thu_" if THU else ""
log = S.Log(S.RES + ("s_log_thu.txt" if THU else "s_log.txt"))
t0 = time.time()
log(f"\n===== s_cham {KT} {CD} {'THỬ ' if THU else ''}{time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")
b, X, y, COLS = S.nap(THU)
n = len(b)
unit = b.unit.values; UC = pd.factorize(b.unit)[0]; XY = b[["X", "Y"]].values.astype(float); VG = pd.factorize(b.vung_ma)[0]
log(f"{n:,} tin, {b.unit.nunique():,} đơn vị, {b.vung_ma.nunique()} vùng; cột E++ (họ B, chưa gồm mức giá phường): {len(COLS)}")
VIEC = S.ds_viec(b, y, CD, THU)
if THU and CD != "loro":
    VIEC = VIEC[:1]

if KT == "S1":
    R = S.s1_hang(X)
if KT == "S2":
    E = S._read_goc(S.GOC_S + ("s2_emb_thu.parquet" if THU else "s2_emb.parquet"))
    E = E.set_index("listing_id").loc[b.listing_id.values]
    C2 = [c for c in E.columns if c.startswith("S2__")]; assert len(C2) == 32
    for c in C2:
        X[c] = E[c].values
    log(f"S2: 32 cột, tỉ lệ tin thiếu véc-tơ {E[C2[0]].isna().mean():.4f}")


def lam_S3(v):
    k, ten, tr, te, etr, ete, seed = v
    Ftr, Fte = S.s3_long(XY, VG, UC, unit, y, tr, te, seed)
    Xtr = pd.concat([X.iloc[tr][COLS].assign(te_phuong=etr).reset_index(drop=True), Ftr], axis=1)
    Xte = pd.concat([X.iloc[te][COLS].assign(te_phuong=ete).reset_index(drop=True), Fte], axis=1)
    p = M.fit_pred(Xtr, y[tr], Xte)
    # phép giả: cột của te tính từ giá đã xáo giữa các tin của phần học (cùng mô hình) → không được hơn nền
    rng = np.random.default_rng(S.SEED + k)
    Fx = S.s3_dac_trung(XY, VG, UC, te, tr, y[tr][rng.permutation(len(tr))])
    p_gia = M.fit_pred(Xtr, y[tr], pd.concat([X.iloc[te][COLS].assign(te_phuong=ete).reset_index(drop=True), Fx], axis=1)) if CD == "s42" else p * np.nan
    kt = dict(don_vi_chung_hoc_cham=int(len(np.intersect1d(UC[tr], UC[te]))), don_vi_chung_A_B=0,
              ti_le_cham_co_tin_o_800m=float((Fte["S3__so_tin_800m"] > 0).mean()), ti_le_cham_co_tin_o_50m=float((Fte["S3__so_tin_50m"] > 0).mean()),
              ti_le_hoc_co_tin_o_800m=float((Ftr["S3__so_tin_800m"] > 0).mean()), ti_le_hoc_co_tin_o_50m=float((Ftr["S3__so_tin_50m"] > 0).mean()))
    return dict(p=p, p_gia=p_gia), kt


def lam_S1(v):
    k, ten, tr, te, etr, ete, seed = v
    p_nen = S.nen(X, y, COLS, tr, te, etr, ete, TT + ten)
    e_tr = S.nen_trong(X, y, COLS, tr, etr, unit, seed, TT + ten)
    e = np.full(n, np.nan); e[tr] = e_tr
    mu = float(y[tr].mean())
    IN = S.trong(tr, unit, seed)
    u_tr = np.unique(unit[tr]); rng = np.random.default_rng(S.SEED)
    la_val = np.isin(unit[tr], rng.choice(u_tr, size=max(1, round(0.1 * len(u_tr))), replace=False))
    la_tr = np.zeros(n, bool); la_tr[tr] = True
    out, kt = {}, dict(don_vi_chung_hoc_cham=int(len(np.intersect1d(UC[tr], UC[te]))), n_val=int(la_val.sum()))
    # Dự đoán E++ của tin so sánh cho hàng học thuộc fold trong c: CV lồng CHỈ trong tr[a] (không chứa fold c), để mô hình và mức giá
    # phường không thấy y_i — giống lúc chấm (dự đoán của tin so sánh không thấy tin cần đoán). Lưu từng fold trong.
    E_IN = []
    for ci, (a, c) in enumerate(IN):
        fe = S.f_du("e2", f"{TT}{ten}_c{ci}")
        if os.path.exists(fe):
            ea = np.load(fe)["e"]
        else:
            trA = tr[a]; bA = b.iloc[trA].reset_index(drop=True)
            FO, TEA = M.chia(bA, y[trA], seed)
            ea = M.oof(X.iloc[trA].reset_index(drop=True), y[trA], COLS, FO, TEA)
            S.luu(fe, trA=trA, e=ea)
        ec = np.full(n, np.nan); ec[tr[a]] = ea; E_IN.append(ec)
    for K in (20, 40):
        ts = time.time()
        idx_tr = np.full((len(tr), K), -1); kc_tr = np.zeros((len(tr), K))
        for a, c in IN:
            assert len(np.intersect1d(UC[tr[a]], UC[tr[c]])) == 0
            idx_tr[c], kc_tr[c] = S.s1_cap(XY, UC, tr[c], tr[a], K)
        idx_te, kc_te = S.s1_cap(XY, UC, te, tr, K)
        # kiểm rò rỉ: tin so sánh của te phải thuộc phần học và khác đơn vị; LORO: không tin nào của vùng bị bỏ
        mte = idx_te >= 0; jte = idx_te[mte]
        kt[f"K{K}_cap_ngoai_phan_hoc"] = int((~la_tr[jte]).sum())
        kt[f"K{K}_cap_cung_don_vi"] = int((UC[jte] == np.repeat(UC[te], mte.sum(1))).sum())
        mtr = idx_tr >= 0
        kt[f"K{K}_cap_cung_don_vi_hoc"] = int((UC[idx_tr[mtr]] == np.repeat(UC[tr], mtr.sum(1))).sum())
        if CD == "loro":
            kt[f"K{K}_cap_tu_vung_bi_bo"] = int((VG[jte] == VG[te][0]).sum())
        assert kt[f"K{K}_cap_ngoai_phan_hoc"] == 0 and kt[f"K{K}_cap_cung_don_vi"] == 0 and kt[f"K{K}_cap_cung_don_vi_hoc"] == 0
        kt[f"K{K}_ti_le_cham_co_tin_so_sanh"] = float(mte.any(1).mean()); kt[f"K{K}_so_tin_so_sanh_tb"] = float(mte.sum(1).mean())
        kt[f"K{K}_kc_trung_vi_m"] = float(np.median(kc_te[mte])) if mte.any() else np.nan
        Ttr = None
        for ci, (a, c) in enumerate(IN):
            Tc = S.s1_dac_trung(R, y, E_IN[ci], mu, tr[c], e_tr[c], idx_tr[c], kc_tr[c])
            if Ttr is None:
                Ttr = {kk: np.zeros((len(tr),) + vv.shape[1:], vv.dtype) for kk, vv in Tc.items()}
            for kk, vv in Tc.items():
                Ttr[kk][c] = vv
        Tte = S.s1_dac_trung(R, y, e, mu, te, p_nen, idx_te, kc_te)
        net, info = S.s1_hoc(Ttr, y[tr], la_val)
        p_att, w = S.s1_doan(net, Tte)
        rb = S.s1_idw(Ttr); res = y[tr] - e_tr
        a_idw = float((rb @ res) / max(rb @ rb, 1e-9))
        p_idw = p_nen + a_idw * S.s1_idw(Tte)
        y_x = y.copy(); y_x[tr] = y[tr][np.random.default_rng(S.SEED + k).permutation(len(tr))]
        p_gia = S.s1_doan(net, S.s1_dac_trung(R, y_x, e, mu, te, p_nen, idx_te, kc_te))[0]
        out |= {f"p_K{K}": p_att, f"idw_K{K}": p_idw, f"gia_K{K}": p_gia, f"w0_K{K}": w[:, 0].astype(np.float32)}
        kt |= {f"K{K}_{kk}": vv for kk, vv in info.items()} | {f"K{K}_alpha_idw": a_idw, f"K{K}_trong_so_o_trong_tb": float(w[:, 0].mean()),
                                                                 f"K{K}_trong_so_lon_nhat_tb": float(w[:, 1:].max(1).mean())}
        if ten == "s42_f0":       # mẫu trọng số cho hình (vị trí tương đối, không giá)
            du = np.where(mte.sum(1) == K)[0]
            if len(du) >= 2:
                ch = np.random.default_rng(S.SEED).choice(du, 2, replace=False)
                out[f"mau_dxy_K{K}"] = (XY[idx_te[ch]] - XY[te[ch]][:, None, :]).astype(np.float32); out[f"mau_w_K{K}"] = w[ch]
        log(f"    K={K}: epoch tốt {info['epoch_tot']}/{info['epoch_chay']}, val {info['val_dau']:.4f} → {info['val_tot']:.4f}, α {info['alpha']:.3f}, "
            f"α bản đơn giản {a_idw:.3f}, có tin so sánh {kt[f'K{K}_ti_le_cham_co_tin_so_sanh']:.3f} ({time.time() - ts:.0f} s)")
    return out, kt


def lam_S2(v):
    k, ten, tr, te, etr, ete, seed = v
    p = M.fit_pred(X.iloc[tr][COLS + C2].assign(te_phuong=etr), y[tr], X.iloc[te][COLS + C2].assign(te_phuong=ete))
    return dict(p=p), dict(don_vi_chung_hoc_cham=int(len(np.intersect1d(UC[tr], UC[te]))), ti_le_cham_thieu_vec_to=float(X[C2[0]].iloc[te].isna().mean()))


import contextlib
GIU_TOI_DA = 40 * 60          # giữ khóa qua nhiều việc liên tiếp (đỡ chờ lại 5–7 phút mỗi việc), tối đa 40 phút rồi nhả cho tab khác
khoa = contextlib.ExitStack(); t_khoa = None
for v in VIEC:
    k, ten, tr, te, etr, ete, seed = v
    f = S.f_du(KT, TT + ten)
    if os.path.exists(f):
        log(f"  {KT} {ten}: đã có, bỏ qua"); continue
    if S.het_han():
        khoa.close(); log(f"  HẾT HẠN 08:30 → dừng trước {KT} {ten}"); sys.exit(3)
    if t_khoa is not None and time.time() - t_khoa > GIU_TOI_DA:
        khoa.close(); t_khoa = None; time.sleep(30)
    if t_khoa is None:
        khoa.enter_context(buoc_nang(f"geo_s:{KT}_{CD}{'_thu' if THU else ''}_tu_{ten}", ram_gb=1.0 if THU else S.ram_can()))
        t_khoa = time.time()
    if True:
        ts = time.time()
        p_nen = S.nen(X, y, COLS, tr, te, etr, ete, TT + ten)
        if KT == "nen":
            cs = M.chi_so(y[te], p_nen)
            log(f"  nen {ten}: n học {len(tr):,}, chấm {len(te):,}; MdAPE {cs['MdAPE']:.2f}% ({time.time() - ts:.0f} s)"); continue
        out, kt = {"S3": lam_S3, "S1": lam_S1, "S2": lam_S2}[KT](v)
        kt |= dict(ky_thuat=KT, viec=ten, n_hoc=int(len(tr)), n_cham=int(len(te)), giay=round(time.time() - ts))
        S.luu(f, te=te, kt=json.dumps(kt, ensure_ascii=False), **out)
        c0 = M.chi_so(y[te], p_nen)
        chinh = {"S3": ["p"], "S2": ["p"], "S1": ["p_K20", "p_K40", "idw_K20", "idw_K40"]}[KT]
        log(f"  {KT} {ten}: nền MdAPE {c0['MdAPE']:.2f}%; " + "; ".join(f"{c} {M.chi_so(y[te], out[c])['MdAPE'] - c0['MdAPE']:+.2f}" for c in chinh)
            + f" điểm % ({time.time() - ts:.0f} s)")
khoa.close()
log(f"s_cham {KT} {CD} xong ({time.time() - t0:.0f} s)")

# geo_kp Bước 2: đánh giá mô hình LightGBM trên 38.480 tin phát triển (GroupKFold 5 theo đơn vị, seed 42 & 43).
# So sánh:
#   - E++ + khối phố − E++ (seed 42 chính, seed 43 nhắc lại)
#   - E++ + nhóm A mạng hẻm + khối phố − (E++ + nhóm A) (seed 42, 43)
#   - E++ + khối phố (độ nhạy có service) − E++ (seed 42)
# Luật đọc (điểm 513): Δ MdAPE < 0 và ΔR² > 0, cả hai KTC (bootstrap 1.000 lần theo đơn vị) không chứa 0.
import os, sys, time
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/kaggle")
import r_lib
import numpy as np, pandas as pd, psutil
import t_lib as T
import q_mo_hinh as M

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
OUT_DIR = "data/interim/geo_kp/"
OOF = OUT_DIR + "oof/"
RES = "results/geo/"
os.makedirs(OOF, exist_ok=True); os.makedirs(RES, exist_ok=True)
log = r_lib.Log(RES + "kp_log.txt")


def gan_df(X, df, cols, prefix=""):
    out = []
    for c in cols:
        name = f"{prefix}{c}" if prefix else c
        if pd.api.types.is_numeric_dtype(df[c]):
            X[name] = df[c].values.astype(np.float32)
        else:
            X[name] = pd.Categorical(df[c].astype(str))
        out.append(name)
    return out


def chay_oof(ten, X, y, cols, FOLDS, TE, seed):
    f = f"{OOF}{ten}_s{seed}.npy"
    if os.path.exists(f):
        return np.load(f)
    q_lib_ram_check()
    p = M.oof(X, y, cols, FOLDS, TE)
    np.save(f + ".tmp.npy", p); os.replace(f + ".tmp.npy", f)
    return p


def q_lib_ram_check():
    import q_lib
    q_lib.ram_cho(log, nguong_gb=1.2)


if __name__ == "__main__":
    t0 = time.time()
    log(f"\n===== kp2_mo_hinh {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
    b = r_lib.nap_dev()
    X, y, COLS_EPP = T.khung_epp(b)

    # Khối phố chính & độ nhạy service
    kp_chinh = pd.read_parquet(OUT_DIR + "kp_chinh.parquet").set_index("listing_id").loc[b.listing_id.values].reset_index()
    kp_srv = pd.read_parquet(OUT_DIR + "kp_service.parquet").set_index("listing_id").loc[b.listing_id.values].reset_index()
    KP_COLS = [c for c in kp_chinh.columns if c != "listing_id"]
    c_kp = gan_df(X, kp_chinh, KP_COLS)
    c_kps = gan_df(X, kp_srv, KP_COLS, prefix="srv_")

    # Nhóm A mạng hẻm (q2_A)
    q2a = M.nap_dt(b, "q2_A.parquet")
    A_COLS = [c for c in q2a.columns if c != "listing_id"]
    c_a = gan_df(X, q2a, A_COLS)

    log(f"E++: {len(COLS_EPP)} cột; khối phố: {len(c_kp)} cột; nhóm A: {len(c_a)} cột")

    bt = M.Boot(b.unit.values, y)
    P = {}
    for seed in (42, 43):
        FOLDS, TE = M.chia(b, y, seed)
        P[("nen", seed)] = chay_oof("nen", X, y, COLS_EPP, FOLDS, TE, seed)
        md_nen = M.chi_so(y, P[("nen", seed)])["MdAPE"]
        log(f"  seed {seed} E++ nền: MdAPE = {md_nen:.3f}% ({time.time() - t0:.0f} s)")
        if seed == 42:
            # Điểm dừng 1: đối chiếu geo_q (25.643%)
            assert abs(md_nen - 25.643) <= 0.1, f"Điểm dừng 1 không khớp geo_q: {md_nen:.3f}%"
            # Kiểm trùng trực tiếp với t2_oof/nen_s42
            t2_p = np.full(len(b), np.nan)
            for k, (_, te) in enumerate(FOLDS):
                t2_p[te] = np.load(f"data/interim/geo_t/t2_oof/nen_s42_f{k}.npy")
            log(f"  Điểm dừng 1 đạt: E++ s42 = {md_nen:.3f}% (lệch vs t2_oof: {abs(md_nen - M.chi_so(y, t2_p)['MdAPE']):.4f})")

        P[("kp", seed)] = chay_oof("kp", X, y, COLS_EPP + c_kp, FOLDS, TE, seed)
        P[("A", seed)] = chay_oof("A", X, y, COLS_EPP + c_a, FOLDS, TE, seed)
        P[("A_kp", seed)] = chay_oof("A_kp", X, y, COLS_EPP + c_a + c_kp, FOLDS, TE, seed)
        if seed == 42:
            P[("kp_srv", seed)] = chay_oof("kp_srv", X, y, COLS_EPP + c_kps, FOLDS, TE, seed)
        log(f"  seed {seed} xong tất cả mô hình ({time.time() - t0:.0f} s)")

    rows = []
    SO_SANH = [
        (42, "kp", "nen", "E++ + khối phố − E++ (chính)"),
        (43, "kp", "nen", "E++ + khối phố − E++ (nhắc lại)"),
        (42, "A_kp", "A", "E++ + nhóm A + khối phố − (E++ + nhóm A)"),
        (43, "A_kp", "A", "E++ + nhóm A + khối phố − (E++ + nhóm A)"),
        (42, "kp_srv", "nen", "E++ + khối phố (có service) − E++ (độ nhạy)"),
        (42, "A", "nen", "E++ + nhóm A − E++ (tham khảo)"),
        (43, "A", "nen", "E++ + nhóm A − E++ (tham khảo)"),
    ]
    for seed, ma, mb, ten in SO_SANH:
        h = M.hieu(y, P[(ma, seed)], P[(mb, seed)], bt, ten)
        h.pop("_dd")
        ca = M.chi_so(y, P[(ma, seed)])
        cb = M.chi_so(y, P[(mb, seed)])
        dat = (h["dMdAPE_hi"] < 0) and (h["dR2_lo"] > 0)
        rows.append(dict(seed=seed, mdape_nen=cb["MdAPE"], mdape_moi=ca["MdAPE"], r2_nen=cb["R2"], r2_moi=ca["R2"], **h, dat_luat_513=dat))
        log(f"  [s{seed}] {ten}: ΔMdAPE {h['dMdAPE']:+.3f} [{h['dMdAPE_lo']:+.3f}; {h['dMdAPE_hi']:+.3f}], "
            f"ΔR2 {h['dR2']:+.4f} [{h['dR2_lo']:+.4f}; {h['dR2_hi']:+.4f}] → {'ĐẠT' if dat else 'KHÔNG ĐẠT'}")

    df_res = pd.DataFrame(rows)
    df_res.to_csv(RES + "kp_bang.csv", index=False, encoding="utf-8-sig")
    log(f"kp2 xong ({time.time() - t0:.0f} s) → {RES}kp_bang.csv")

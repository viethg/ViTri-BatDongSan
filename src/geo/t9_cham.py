# geo_t T9: chấm chung MỘT LẦN trên tập kiểm tra geo_q (data/lockbox/geo_q_test_ids.csv, md5 9650a1f6…) — LẦN DÙNG THỨ HAI của tập này.
# Điều kiện: geo_t xong (a), (b) (results/geo/t_bang.csv, t_dat.json) VÀ (geo_s xong: s_trang_thai.json tong = xong, HOẶC đã quá 09:30 → dùng
# những gì geo_s đã kết luận trong s_bang.csv). Chưa đủ → chờ (mỗi 2 phút) tới 10:30; quá 10:30 → không chấm, ghi lý do.
# E+++ = E++ + kỹ thuật đạt của geo_s (s_bang.csv, cột ket_luan) + nhóm đạt của geo_t (t_dat.json). Không có gì đạt → KHÔNG chấm.
# Quy ước ghép (ghi trước khi chấm):
#  - geo_t: hợp các nhóm A–G đạt; không nhóm nào đạt mà cả gói đạt → dùng cả gói A–G.
#  - S2, S3 (geo_s): thêm cột vào LightGBM như ở s_cham.py (S3 tính lồng trên phần phát triển, tập kiểm tra lấy giá từ toàn phần phát triển).
#  - S1 (geo_s): lớp hiệu chỉnh so sánh bằng attention đặt trên mô hình LightGBM E+++ (thay cho E++ làm "nền"), đúng quy trình s_cham.lam_S1,
#    cấu hình K geo_s đã chọn.
# Học trên toàn phần phát triển; ghi giờ chấm vào results/geo/t9_da_cham.txt TRƯỚC khi dự đoán; có file đó thì không dự đoán lại
# (chỉ tính lại chỉ số từ dự đoán đã lưu nếu có). Ra: data/interim/geo_t/t9_du_doan.parquet, results/geo/t9_kiem_tra.csv, t9_ket_luan.json.
import sys, os, json, time, hashlib, datetime as dt
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/tools")
import numpy as np, pandas as pd, psutil
import t_lib as T

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
log = T.Log(T.RES + "t9_log.txt")
DAU = T.RES + "t9_da_cham.txt"; KL = T.RES + "t9_ket_luan.json"; DD = T.GOC_T + "t9_du_doan.parquet"
MOC_S, HAN = dt.datetime(2026, 12, 7, 9, 30), dt.datetime(2026, 12, 7, 10, 30)
log(f"\n===== T9 {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")


def ket_thuc(d):
    T.ghi_json({**d, "luc": time.strftime("%Y-%m-%d %H:%M:%S")}, KL); log(f"T9 kết thúc: {d}"); sys.exit(0)


# ---------- chờ điều kiện ----------
def dieu_kien():
    t_xong = os.path.exists(T.RES + "t_bang.csv") and os.path.exists(T.RES + "t_dat.json")
    s_xong = T.doc_json(T.RES + "s_trang_thai.json").get("tong") == "xong"
    return t_xong, s_xong, dt.datetime.now() >= MOC_S


if not os.path.exists(DAU):
    n = 0
    while True:
        tx, sx, qua = dieu_kien()
        if tx and (sx or qua):
            break
        if dt.datetime.now() >= HAN:
            ket_thuc({"chay": False, "ly_do": f"quá 10:30 mà chưa đủ điều kiện (geo_t (a),(b) xong: {tx}; geo_s xong: {sx})"})
        if n % 15 == 0:
            log(f"chờ điều kiện: geo_t (a),(b) xong {tx}; geo_s xong {sx}; quá 09:30 {qua} ({time.strftime('%H:%M')})")
        n += 1; time.sleep(120)
    tx, sx, qua = dieu_kien()
    log(f"Đủ điều kiện lúc {time.strftime('%H:%M:%S')}: geo_s {'xong' if sx else 'CHƯA xong, đã quá 09:30 → dùng kết luận hiện có'}")

# ---------- chọn thành phần ----------
TD = T.doc_json(T.RES + "t_dat.json")
nhom_t = list(TD.get("nhom_dat", []))
if not nhom_t and TD.get("goi_dat"):
    nhom_t = list(T.NHOM); log("geo_t: không nhóm nào đạt riêng nhưng cả gói đạt → dùng cả gói A–G")
ky_s, K_S1 = [], 20
if os.path.exists(T.RES + "s_bang.csv"):
    SB = pd.read_csv(T.RES + "s_bang.csv")
    ckt = next((c for c in SB.columns if SB[c].astype(str).str.fullmatch(r"S[123].*").any()), None)
    if ckt is None or "ket_luan" not in SB.columns:
        log(f"s_bang.csv không đọc được cột kỹ thuật/ket_luan (cột: {list(SB.columns)}) → coi như geo_s không có kỹ thuật đạt")
    else:
        for _, r in SB.iterrows():
            kl = str(r["ket_luan"]).strip().lower()
            if kl.startswith("đạt") or kl == "dat":
                k = str(r[ckt])[:2]
                if k not in ky_s:
                    ky_s.append(k)
                if k == "S1":
                    m = [str(v) for v in r.values if "K40" in str(v)]
                    K_S1 = 40 if m else 20
        log(f"geo_s: kỹ thuật đạt {ky_s or 'không'}" + (f" (S1 K = {K_S1})" if "S1" in ky_s else ""))
else:
    log("Chưa có results/geo/s_bang.csv → geo_s không có kỹ thuật đạt")
log(f"E+++ = E++ + geo_s {ky_s or '[]'} + geo_t nhóm {nhom_t or '[]'}")
if not os.path.exists(DAU) and not ky_s and not nhom_t:
    ket_thuc({"chay": False, "ly_do": "không có kỹ thuật/nhóm nào đạt luật → không chạy T9 (giữ tập kiểm tra)", "ky_thuat_s": [], "nhom_t": []})

# ---------- dữ liệu (phát triển + kiểm tra; s_lib cài bộ lọc → gỡ ngay) ----------
import s_lib as S
import pandas as _pd
_pd.read_parquet = S._read_goc
import q_mo_hinh as M
from khoa_nang import buoc_nang

md5 = hashlib.md5(open("data/lockbox/geo_q_test_ids.csv", "rb").read()).hexdigest()
assert md5 == "9650a1f636c5dade16986a5fb518c153", "khóa đã đổi"
b = M.nap(("phat_trien", "kiem_tra"))
ids = set(pd.read_csv("data/lockbox/geo_q_test_ids.csv", usecols=["listing_id"]).listing_id)
assert set(b.listing_id[b.tap == "kiem_tra"]) == ids
dev = np.where(b.tap.values == "phat_trien")[0]; te = np.where(b.tap.values == "kiem_tra")[0]
assert len(dev) == 38480
log(f"Phát triển {len(dev):,} tin; kiểm tra {len(te):,} tin, {b.unit[te].nunique():,} đơn vị")
X, y, COLS = T.khung_epp(b)
Y, D = T.nap_t(b, X)
unit = b.unit.values; ph = b.phuong_k.values; UC = pd.factorize(b.unit)[0]; XY = b[["X", "Y"]].values.astype(float); VG = pd.factorize(b.vung_ma)[0]
n = len(b)
O = M.nap_dt(b, "q1_osm_U.parquet"); OSMC = [c for c in O.columns if c != "listing_id"]
COL_U = M.BASE["B"] + ["vung"] + M.gan(X, O, "U", OSMC)
COL_T = [c for g in nhom_t for c in Y[g]]
etr, ete = M.te_phuong(ph, unit, y, dev, te, 42)


def chi_so_va_luu(pred):
    yt = y[te]; bt_ = b.iloc[te].reset_index(drop=True)
    gia_tv = float(np.median(b.Price.values[dev]))
    rows = []
    pv = [("Gộp", np.ones(len(te), bool))] + [(v, (bt_.vung == v).values) for v in bt_.vung.value_counts().index]
    for ten, m in pv:
        bs = M.Boot(bt_.unit.values[m], yt[m])
        cs = {k: M.chi_so(yt[m], p[m]) for k, p in pred.items()}
        for a, c in [("E+++", "E++"), ("E+++", "U"), ("E++", "U")]:
            h = M.hieu(yt[m], pred[a][m], pred[c][m], bs, f"{a} − {c}"); h.pop("_dd")
            rows.append(dict(pham_vi=ten, n=int(m.sum()), n_don_vi=int(bt_.unit[m].nunique()), **h, MdAPE_a=cs[a]["MdAPE"], MdAPE_c=cs[c]["MdAPE"],
                             PPE10_a=cs[a]["PPE10"], PPE10_c=cs[c]["PPE10"], tien_trieu_moi_can=h["dMdAPE"] / 100 * gia_tv))
    H = pd.DataFrame(rows); H.to_csv(T.RES + "t9_kiem_tra.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 250)
    c = ["pham_vi", "n", "phep", "MdAPE_c", "MdAPE_a", "dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "dPPE10", "tien_trieu_moi_can"]
    log("T9 (gộp):\n" + H[H.pham_vi == "Gộp"][c].round(3).to_string(index=False))
    log("E+++ − E++ theo vùng:\n" + H[H.phep == "E+++ − E++"][c].round(3).to_string(index=False))
    g = H[H.pham_vi == "Gộp"].set_index("phep")
    # đối chiếu với dự đoán Q3 của geo_q (cùng dữ liệu, cùng mô hình → U và E++ phải gần như trùng)
    try:
        q3 = pd.read_parquet(T.GOC_T.replace("geo_t", "geo_q") + "q3_du_doan.parquet").set_index("listing_id").loc[bt_.listing_id.values]
        lech = {k: float(np.abs(q3[f"(B,{k})"].values - pred[k]).max()) for k in ("U", "E++")}
        log(f"Đối chiếu dự đoán Q3 geo_q: lệch tuyệt đối lớn nhất U {lech['U']:.2e}, E++ {lech['E++']:.2e}")
    except Exception as e:
        lech = f"không đối chiếu được: {e!r}"
    return dict(chay=True, ky_thuat_s=ky_s, K_S1=K_S1 if "S1" in ky_s else None, nhom_t=nhom_t,
                MdAPE={k: M.chi_so(yt, p)["MdAPE"] for k, p in pred.items()}, PPE10={k: M.chi_so(yt, p)["PPE10"] for k, p in pred.items()},
                E3_E2=g.loc["E+++ − E++", ["dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "tien_trieu_moi_can"]].to_dict(),
                E3_U=g.loc["E+++ − U", ["dMdAPE", "dMdAPE_lo", "dMdAPE_hi", "dR2", "tien_trieu_moi_can"]].to_dict(),
                gia_trung_vi_trieu=gia_tv, doi_chieu_q3=lech, lan_dung_tap_kiem_tra="thứ hai (lần một: geo_q Q3)")


if os.path.exists(DAU):
    log(f"T9 ĐÃ CHẤM ({open(DAU, encoding='utf-8').read().strip()}) → không dự đoán lại")
    if os.path.exists(DD):
        P = pd.read_parquet(DD).set_index("listing_id").loc[b.listing_id.values[te]]
        ket_thuc(chi_so_va_luu({k: P[k].values for k in ("U", "E++", "E+++")}))
    ket_thuc({"chay": True, "loi": "đã ghi giờ chấm nhưng không có dự đoán đã lưu (lỗi giữa chừng) → không chạy lại để giữ một lần"})

# ---------- cột geo_s ----------
COL_3 = COLS + COL_T
if "S2" in ky_s:
    E = S._read_goc(S.GOC_S + "s2_emb.parquet").set_index("listing_id").loc[b.listing_id.values]
    C2 = [c for c in E.columns if c.startswith("S2__")]; assert len(C2) == 32
    for c in C2:
        X[c] = E[c].values
    COL_3 = COL_3 + C2
    log(f"S2: 32 cột; tin kiểm tra thiếu véc-tơ {np.isnan(E[C2[0]].values[te]).mean():.4f}")
F3tr = F3te = None
if "S3" in ky_s:
    F3tr, F3te = S.s3_long(XY, VG, UC, unit, y, dev, te, 42)
    log(f"S3: 10 cột; tin kiểm tra có tin cùng ô 800 m: {(F3te['S3__so_tin_800m'] > 0).mean():.3f}")


def lgb(cols, tr, te_, etr_, ete_, Ftr=None, Fte=None):
    Xtr = X.iloc[tr][cols].assign(te_phuong=etr_).reset_index(drop=True); Xte = X.iloc[te_][cols].assign(te_phuong=ete_).reset_index(drop=True)
    if Ftr is not None:
        Xtr = pd.concat([Xtr, Ftr.reset_index(drop=True)], axis=1); Xte = pd.concat([Xte, Fte.reset_index(drop=True)], axis=1)
    return M.fit_pred(Xtr, y[tr], Xte)


T.ghi_json({"bat_dau_du_doan": time.strftime("%Y-%m-%d %H:%M:%S")}, T.RES + "t9_tam.json")
open(DAU, "w", encoding="utf-8").write(f"chấm lúc {time.strftime('%Y-%m-%d %H:%M:%S')}, khóa md5 {md5}, lần dùng thứ hai; "
                                      f"E+++ = E++ + geo_s {ky_s} + geo_t {nhom_t}\n")
pred = {}
with buoc_nang("geo_t:T9", ram_gb=1.5, han_phut=240):
    pred["U"] = lgb(COL_U, dev, te, etr, ete); log("  U xong")
    pred["E++"] = lgb(COLS, dev, te, etr, ete); log("  E++ xong")
    p3 = lgb(COL_3, dev, te, etr, ete, F3tr, F3te); log("  E+++ (LightGBM) xong")
    if "S1" in ky_s:
        # đúng quy trình s_cham.lam_S1 với tr = phần phát triển, te = tập kiểm tra; "nền" = LightGBM E+++ (COL_3 [+ S3])
        import torch; torch.set_num_threads(3)
        tr = dev; seed = 42; K = K_S1

        def nen_cv(rows_, et_):
            e_ = np.full(len(rows_), np.nan)
            for a, c in S.trong(rows_, unit, seed):
                Fa = Fc = None
                if F3tr is not None:
                    Fa, Fc = S.s3_long(XY, VG, UC, unit, y, rows_[a], rows_[c], seed)
                e_[c] = lgb(COL_3, rows_[a], rows_[c], et_[a], et_[c], Fa, Fc)
            return e_
        e_tr = nen_cv(tr, etr)
        e = np.full(n, np.nan); e[tr] = e_tr; mu = float(y[tr].mean())
        IN = S.trong(tr, unit, seed)
        E_IN = []
        for a, c in IN:
            trA = tr[a]; bA = b.iloc[trA].reset_index(drop=True)
            FO, TEA = M.chia(bA, y[trA], seed)
            ea = np.full(len(trA), np.nan)
            for (aa, cc), (ea_tr, ea_te) in zip(FO, TEA):
                Fa = Fc = None
                if F3tr is not None:
                    Fa, Fc = S.s3_long(XY, VG, UC, unit, y, trA[aa], trA[cc], seed)
                ea[cc] = lgb(COL_3, trA[aa], trA[cc], ea_tr, ea_te, Fa, Fc)
            ec = np.full(n, np.nan); ec[trA] = ea; E_IN.append(ec)
        R = S.s1_hang(X)
        u_tr = np.unique(unit[tr]); rng = np.random.default_rng(S.SEED)
        la_val = np.isin(unit[tr], rng.choice(u_tr, size=max(1, round(0.1 * len(u_tr))), replace=False))
        idx_tr = np.full((len(tr), K), -1); kc_tr = np.zeros((len(tr), K))
        for a, c in IN:
            idx_tr[c], kc_tr[c] = S.s1_cap(XY, UC, tr[c], tr[a], K)
        idx_te, kc_te = S.s1_cap(XY, UC, te, tr, K)
        Ttr = None
        for ci, (a, c) in enumerate(IN):
            Tc = S.s1_dac_trung(R, y, E_IN[ci], mu, tr[c], e_tr[c], idx_tr[c], kc_tr[c])
            if Ttr is None:
                Ttr = {kk: np.zeros((len(tr),) + vv.shape[1:], vv.dtype) for kk, vv in Tc.items()}
            for kk, vv in Tc.items():
                Ttr[kk][c] = vv
        Tte = S.s1_dac_trung(R, y, e, mu, te, p3, idx_te, kc_te)
        net, info = S.s1_hoc(Ttr, y[tr], la_val)
        p3, _ = S.s1_doan(net, Tte)
        log(f"  S1 (K={K}) xong: α {info.get('alpha')}")
    pred["E+++"] = p3
bt_ = b.iloc[te].reset_index(drop=True)
T.ghi_pq(pd.DataFrame({"listing_id": bt_.listing_id, "unit": bt_.unit, "vung": bt_.vung, "y": y[te], **pred}), DD)
ket_thuc(chi_so_va_luu(pred))

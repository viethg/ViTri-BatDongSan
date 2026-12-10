# geo_f F2 — runner nền: chấm giá đất nhà nước (bảng giá đất) ở TP. HCM, Hà Nội (bộ HF) và Đà Nẵng; OOF từng (thành phố, kịch bản, mô hình).
# Nền đúng định nghĩa geo_d (src/geo/d_lib.py, chỉ import, không sửa) cho HCM/HN: L0 = H2 bỏ co_gan_bien; K1 = L0 + mức giá khu vực.
# Đà Nẵng như geo_e (src/geo/e1_cham.py, chép phần cần): L0 = V2 bỏ 2 cờ vị trí; K1 = L0 + mức giá khu vực.
# "+NN" = thêm ln_gia_nn, nn_nhieu_doan (HCM/HN: results/geo/f1_dac_trung_<tp>.parquet; Đà Nẵng: results/geo/e_dac_trung.parquet).
# Kịch bản: S1 fold_don_vi_s42 (mức giá khu vực trong fold chia theo nhóm đơn vị); S2 fold_phuong (fold trong theo phường,
# như hcm_mo_hinh.py / 2a). Đuôi: S1_s43, S1_s44 chỉ K1, K1nn (phép chính).
# Canh gác: results/geo/f_trang_thai.json có tong, pid, lenh_chay_lai; pid khác còn sống thì thoát; chạy lại bỏ qua phần đã có.
# RAM: trước mỗi bước nạp/mô hình, RAM trống < 1,5 GB → chờ 5 phút rồi thử lại (tối đa 24 lần ≈ 2 giờ, quá thì bỏ bước, ghi lỗi).
# Chạy: python src/geo/f0_chay.py         (đầy đủ → results/geo/f_oof/, f_log.txt; rồi f2_tong_hop.py)
#       python src/geo/f0_chay.py --thu   (chạy thử: fold đầu, 20 cây → results/geo/f_thu/)
import sys, os, json, time, traceback, subprocess, gc
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib"); sys.path.insert(0, "src/w4")
import numpy as np, pandas as pd, psutil, lightgbm as lgb
from sklearn.model_selection import GroupKFold
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)

THU = "--thu" in sys.argv
OUT = "results/geo/f_thu/" if THU else "results/geo/"
OO = OUT + "f_oof/"
os.makedirs(OO, exist_ok=True)
TT = OUT + "f_trang_thai.json"
LOG = open(OUT + "f_log.txt", "a", encoding="utf-8")
t0 = time.time()
NJ = 2
NN = ["ln_gia_nn", "nn_nhieu_doan"]


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


trang_thai = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}
def ghi_tt():
    with open(TT + ".tmp", "w", encoding="utf-8") as f:
        json.dump(trang_thai, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)
def dat(k, **v):
    trang_thai[k] = {**v, "luc": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi_tt()

pid_cu = trang_thai.get("pid")
if pid_cu and int(pid_cu) != os.getpid() and psutil.pid_exists(int(pid_cu)):
    try:
        if "f0_chay.py" in " ".join(psutil.Process(int(pid_cu)).cmdline()):
            print(f"Runner khác (pid {pid_cu}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
trang_thai.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/f0_chay.py"] + (["--thu"] if THU else []))
ghi_tt()


def cho_ram(buoc):
    for lan in range(24):
        av = psutil.virtual_memory().available / 1e9
        if av >= 1.5:
            return True
        log(f"  RAM trống {av:.2f} GB < 1,5 GB trước {buoc} → chờ 5 phút (lần {lan + 1})"); time.sleep(300)
    return False


def ghi_pq(df, f):
    df.to_parquet(f + ".tmp.parquet", index=False); os.replace(f + ".tmp.parquet", f)


def fit_pred(Xtr, ytr, Xte, params):
    return lgb.LGBMRegressor(**params).fit(Xtr, ytr).predict(Xte)


# ---------------- TP. HCM, Hà Nội (bộ HF) ----------------
def loc_phuong_hf(b, y, trk, te):
    """Như loc() của hcm_mo_hinh.py với nhom = 'phuong' (kịch bản phường chưa thấy): fold trong theo phường."""
    from eval_lib import LocationEncoder, SEED
    grp = b.phuong.values
    sp = GroupKFold(5, shuffle=True, random_state=SEED).split(np.arange(len(trk)), groups=grp[trk])
    parts = [LocationEncoder().fit(b.iloc[trk[a]], y[trk[a]]).transform(b.iloc[trk[c]]) for a, c in sp]
    return pd.concat(parts).loc[b.index[trk]], LocationEncoder().fit(b.iloc[trk], y[trk]).transform(b.iloc[te])


def chay_hf(tp, kb, mohinh):
    import d_lib as D
    so_loi = 0
    can = [m for m in mohinh if not os.path.exists(OO + f"{tp}_{m}__{kb}.parquet")]
    if not can:
        log(f"{tp} {kb}: đã đủ, bỏ qua"); return 0
    if not cho_ram(f"nạp {tp} {kb}"):
        dat(f"{tp}_{kb}_nap", trang_thai="loi", loi="thiếu RAM"); return 1
    fold_col = {"S1": "fold_don_vi_s42", "S2": "fold_phuong", "S1_s43": "fold_don_vi_s43", "S1_s44": "fold_don_vi_s44"}[kb]
    try:
        ts = time.time()
        b, y, fold, MH = D.nap_hf(tp, fold_col)
        e = pd.read_parquet(f"results/geo/f1_dac_trung_{tp}.parquet", columns=["id"] + NN)
        e = e.set_index("id").reindex(b.id.values)
        for c in NN:
            b[c] = e[c].values
        L0 = MH["L0"][0]
        MHF = {"L0": (L0, False), "K1": (L0, True), "L0nn": (L0 + NN, False), "K1nn": (L0 + NN, True), "K5": (MH["K5"][0], True)}
        log(f"{tp} {kb}: nạp {len(b):,} tin CV, {b.nhom_don_vi.nunique():,} nhóm đơn vị, {b.phuong.nunique()} phường, fold {fold_col}; "
            f"có ln_gia_nn {int(b.ln_gia_nn.notna().sum()):,} ({100 * b.ln_gia_nn.notna().mean():.1f}%); L0 {len(L0)} cột "
            f"({time.time() - ts:.0f} s; bộ nhớ {psutil.Process().memory_info().rss / 1e9:.1f} GB)")
        if not os.path.exists(OO + f"{tp}_khung.parquet"):
            ghi_pq(pd.DataFrame({"id": b.id.values, "y": y, "nhom": b.nhom_don_vi.values, "phuong": b.phuong.values, "quan": b.quan.values,
                                 "ln_gia_nn": b.ln_gia_nn.values}), OO + f"{tp}_khung.parquet")
    except Exception:
        tb = traceback.format_exc(); log(f"LỖI nạp {tp} {kb}:\n" + tb); dat(f"{tp}_{kb}_nap", trang_thai="loi", loi=tb); return 1
    params = dict(D.PARAMS, n_jobs=NJ)
    if THU:
        params["n_estimators"] = 20
    LOCC = {}
    folds = sorted(np.unique(fold))[:1] if THU else sorted(np.unique(fold))
    for m in mohinh:
        k = f"{tp}_{m}__{kb}"; f = OO + k + ".parquet"
        if os.path.exists(f):
            log(f"  {k}: đã có, bỏ qua"); continue
        if not cho_ram(k):
            dat(k, trang_thai="loi", loi="thiếu RAM"); so_loi += 1; continue
        try:
            ts = time.time(); cols, use_loc = MHF[m]; pr = np.full(len(b), np.nan)
            for fo in folds:
                tr, te = np.flatnonzero(fold != fo), np.flatnonzero(fold == fo)
                Xtr, Xte = b.iloc[tr][cols], b.iloc[te][cols]
                if use_loc:
                    if fo not in LOCC:
                        LOCC[fo] = loc_phuong_hf(b, y, tr, te) if kb == "S2" else D.loc_hf(b, y, tr, te)
                    Ltr, Lte = LOCC[fo]; Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
                pr[te] = fit_pred(Xtr, y[tr], Xte, params)
            if not THU:
                assert np.isfinite(pr).all()
            ghi_pq(pd.DataFrame({"id": b.id.values, "y": y, "pred": pr}), f)
            mm = np.isfinite(pr); cs = D.chi_so(y[mm], pr[mm])
            log(f"  {k}: R² {cs['R2']:.4f}, MdAPE {cs['MdAPE']:.2f}% ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")
            dat(k, trang_thai="xong", giay=round(time.time() - ts))
            # kiểm chuyển code với OOF đã lưu của geo_d (S1) / hcm_mo_hinh, hn_mo_hinh (S2, K5 = h2)
            ref = {("S1", "L0"): f"results/geo/d_oof/{tp}_L0_p100.parquet", ("S1", "K1"): f"results/geo/d_oof/{tp}_K1_p100.parquet",
                   ("S1_s43", "K1"): f"results/geo/d_oof/{tp}_K1_p100_s43.parquet", ("S1_s44", "K1"): f"results/geo/d_oof/{tp}_K1_p100_s44.parquet",
                   ("S2", "K5"): "results/w4/oof_hcm/h2__fold_phuong.parquet"}.get((kb, m))
            if ref and not THU:
                try:
                    o = pd.read_parquet(ref).set_index("id").reindex(b.id.values)
                    log(f"    KIỂM {k} so với {ref}: lệch lớn nhất {np.nanmax(np.abs(o.pred.values - pr)):.3g}; thiếu {int(o.pred.isna().sum())}")
                except Exception as ex:
                    log(f"    (không kiểm được với {ref}: {ex!r})")
        except Exception:
            tb = traceback.format_exc(); log(f"LỖI {k}:\n" + tb); dat(k, trang_thai="loi", loi=tb); so_loi += 1
    del b, LOCC; gc.collect()
    return so_loi


# ---------------- Đà Nẵng (như geo_e) ----------------
def chay_dn(kb, mohinh):
    from eval_lib import load_p1, iter_folds_p1, location_features_p1, metrics
    from features import V2, CAT_P1
    import p1_model_lib as M
    so_loi = 0
    if all(os.path.exists(OO + f"dn_{m}__{kb}.parquet") for m in mohinh):
        log(f"dn {kb}: đã đủ, bỏ qua"); return 0
    if not cho_ram(f"nạp dn {kb}"):
        dat(f"dn_{kb}_nap", trang_thai="loi", loi="thiếu RAM"); return 1
    try:
        COL = {"S1": "fold_don_vi_s42", "S2": "fold_phuong", "S1_s43": "fold_don_vi_s43", "S1_s44": "fold_don_vi_s44"}[kb]
        SCH = "phuong" if kb == "S2" else "don_vi"
        b = load_p1()
        for c in CAT_P1:
            b[c] = b[c].astype("category")
        e = pd.read_parquet("results/geo/e_dac_trung.parquet")
        assert (e.scope_row.values == b.scope_row.values).all() and (e.id.values == b.id.values).all()
        for c in NN:
            b[c] = e[c].values
        y = b.y.values; cv = (b.tap == "cv").values; assert cv.sum() == 43187
        bcv = b[cv].reset_index(drop=True); yc = y[cv]
        L0 = [c for c in V2 if c not in ["co_gan_bien", "co_khu_do_thi"]]; assert len(L0) == 22
        MHF = {"L0": (L0, False), "K1": (L0, True), "L0nn": (L0 + NN, False), "K1nn": (L0 + NN, True)}
        folds = list(iter_folds_p1(b, COL))
        if THU:
            folds = folds[:1]
        log(f"dn {kb}: nạp {cv.sum():,} tin CV, fold {COL}; có ln_gia_nn {int(bcv.ln_gia_nn.notna().sum()):,}")
        if not os.path.exists(OO + "dn_khung.parquet"):
            ghi_pq(pd.DataFrame({"id": bcv.id.values, "y": yc, "nhom": bcv.nhom_don_vi.values, "phuong": bcv.phuong.values,
                                 "quan": bcv.quan.values, "ln_gia_nn": bcv.ln_gia_nn.values}), OO + "dn_khung.parquet")
    except Exception:
        tb = traceback.format_exc(); log(f"LỖI nạp dn {kb}:\n" + tb); dat(f"dn_{kb}_nap", trang_thai="loi", loi=tb); return 1
    params = dict(M.PARAMS_V4, n_jobs=NJ)
    if THU:
        params["n_estimators"] = 20
    LOCC = {}
    for m in mohinh:
        k = f"dn_{m}__{kb}"; f = OO + k + ".parquet"
        if os.path.exists(f):
            log(f"  {k}: đã có, bỏ qua"); continue
        try:
            ts = time.time(); cols, use_loc = MHF[m]; p = np.full(len(b), np.nan)
            for fo, tr, te in folds:
                Xtr, Xte = b.iloc[tr][cols], b.iloc[te][cols]
                if use_loc:
                    if fo not in LOCC:
                        LOCC[fo] = location_features_p1(b.iloc[tr], b.iloc[te], y[tr], SCH)
                    Ltr, Lte = LOCC[fo]; Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
                p[te] = fit_pred(Xtr, y[tr], Xte, params)
            pc = p[cv]
            if not THU:
                assert np.isfinite(pc).all()
            ghi_pq(pd.DataFrame({"id": bcv.id.values, "y": yc, "pred": pc}), f)
            mm = np.isfinite(pc); r = metrics(yc[mm], pc[mm])
            log(f"  {k}: R² {r['R2']:.4f}, MdAPE {r['MdAPE_pct']:.2f}% ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")
            dat(k, trang_thai="xong", giay=round(time.time() - ts))
            ref = f"results/geo/e_oof/{m}__{kb}.parquet"
            if not THU and os.path.exists(ref):
                o = pd.read_parquet(ref)
                assert len(o) == len(pc)
                log(f"    KIỂM {k} so với {ref}: lệch lớn nhất {np.abs(o.pred.values - pc).max():.3g}")
        except Exception:
            tb = traceback.format_exc(); log(f"LỖI {k}:\n" + tb); dat(k, trang_thai="loi", loi=tb); so_loi += 1
    del b; gc.collect()
    return so_loi


def tong_hop(sfx=""):
    try:
        r = subprocess.run([sys.executable, "src/geo/f2_tong_hop.py"] + ([sfx] if sfx else []) + (["--thu"] if THU else []),
                           capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        log(r.stdout[-6000:]); log(r.stderr[-3000:] if r.returncode else "")
        dat("tong_hop" + sfx, trang_thai="xong" if r.returncode == 0 else "loi", loi=r.stderr[-3000:] if r.returncode else "")
        return r.returncode == 0
    except Exception:
        tb = traceback.format_exc(); log("LỖI tổng hợp:\n" + tb); dat("tong_hop" + sfx, trang_thai="loi", loi=tb); return False


log(f"\n===== geo_f F2 {'CHẠY THỬ' if THU else 'đầy đủ'} bắt đầu {time.strftime('%Y-%m-%d %H:%M:%S')}, pid {os.getpid()}, n_jobs {NJ} =====")
TP_HF = [tp for tp in ["hcm", "hn"] if os.path.exists(f"results/geo/f1_dac_trung_{tp}.parquet")]
log(f"Thành phố HF có đặc trưng: {TP_HF}")
so_loi = 0
# bước chính: S2 (phép chính) trước, rồi S1
for kb in (["S2"] if THU else ["S2", "S1"]):
    for tp in TP_HF:
        so_loi += chay_hf(tp, kb, ["L0", "K1", "L0nn", "K1nn"] + (["K5"] if kb == "S2" and tp == "hcm" and not THU else []))
    so_loi += chay_dn(kb, ["K1", "L0nn", "K1nn"])
if THU:
    trang_thai["tong"] = "xong_thu"; ghi_tt(); log("Chạy thử xong."); sys.exit(0)
tong_hop()
# đuôi: phép chính ở S1 với lần chia fold seed 43, 44
if so_loi == 0:
    for s in (43, 44):
        log(f"\n----- ĐUÔI: fold seed {s} -----")
        for tp in TP_HF:
            so_loi += chay_hf(tp, f"S1_s{s}", ["K1", "K1nn"])
        so_loi += chay_dn(f"S1_s{s}", ["K1", "K1nn"])
    tong_hop("_duoi")
else:
    log(f"Bước chính có {so_loi} lỗi → KHÔNG chạy đuôi seed 43, 44.")
loi = [k for k, v in trang_thai.items() if isinstance(v, dict) and v.get("trang_thai") == "loi"]
trang_thai["tong"] = "xong"; trang_thai["buoc_loi"] = loi; ghi_tt()
log(f"Bước lỗi: {loi if loi else 'không có'}")
log(f"===== geo_f kết thúc {time.strftime('%Y-%m-%d %H:%M:%S')}, {time.time() - t0:.0f} s =====")

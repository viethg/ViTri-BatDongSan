# geo_d điều phối chạy nền: đường cong độ thưa ở TP. HCM (Kaggle, có tọa độ), TP. HCM và Hà Nội (bộ HF, không tọa độ) → OOF từng
# (thành phố, mức, bậc) → tổng hợp (d2_tong_hop.py: D1 cả Đà Nẵng đọc từ results/w4/thua/, D2 k/(n+k), hình).
# Canh gác đêm: results/geo/d_trang_thai.json có tong, pid, lenh_chay_lai; pid khác còn sống thì thoát; chạy lại bỏ qua phần đã có.
# Chạy: python src/geo/d0_chay.py         (đầy đủ → results/geo/d_oof/, d_muc/, d_log.txt)
#       python src/geo/d0_chay.py --thu   (chạy thử: Kaggle 100% + 2%, HCM/HN 2% → results/geo/d_thu/)
import sys, os, json, time, traceback, subprocess, gc
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, psutil, lightgbm as lgb
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
import d_lib as D

THU = "--thu" in sys.argv
OUT = "results/geo/d_thu/" if THU else "results/geo/"
OO, MM = OUT + "d_oof/", OUT + "d_muc/"
for p in (OO, MM):
    os.makedirs(p, exist_ok=True)
TT = OUT + "d_trang_thai.json"
LOG = open(OUT + "d_log.txt", "a", encoding="utf-8")
t0 = time.time()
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
        if "d0_chay.py" in " ".join(psutil.Process(int(pid_cu)).cmdline()):
            print(f"Runner khác (pid {pid_cu}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
trang_thai.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/d0_chay.py"] + (["--thu"] if THU else []))
ghi_tt()

def ghi_pq(df, f):
    df.to_parquet(f + ".tmp.parquet"); os.replace(f + ".tmp.parquet", f)
def ghi_csv(df, f):
    df.to_csv(f + ".tmp", index=False, encoding="utf-8-sig"); os.replace(f + ".tmp", f)

log(f"\n===== geo_d {'CHẠY THỬ' if THU else 'đầy đủ'} bắt đầu {time.strftime('%Y-%m-%d %H:%M:%S')}, pid {os.getpid()} =====")
KE_HOACH = {"kg": [1.0, 0.02], "hcm": [0.02], "hn": [0.02]} if THU else {tp: D.MUC for tp in ["kg", "hcm", "hn"]}
BAC = {"kg": ["L0", "K1", "K2", "K3", "K5"], "hcm": ["L0", "K1", "K5"], "hn": ["L0", "K1", "K5"]}
HT = lambda fs: "" if fs == 42 else f"_s{fs}"              # hậu tố theo seed chia fold (đuôi: 43, 44)
ten = lambda tp, m, p, fs: f"{tp}_{m}_p{int(round(p * 100)):03d}{HT(fs)}"


def chay_bo(fs):
    """Mọi (thành phố, mức, bậc) với lần chia fold seed fs; trả số bước lỗi/thiếu."""
    so_loi = 0
    for tp, mucs in KE_HOACH.items():
        can = [(p, m) for p in mucs for m in BAC[tp] if not os.path.exists(OO + ten(tp, m, p, fs) + ".parquet")]
        f_khung = OO + f"{tp}_khung{HT(fs)}.parquet"
        if not can and os.path.exists(f_khung):
            log(f"{tp}{HT(fs)}: đã đủ OOF, bỏ qua"); dat(tp + HT(fs), trang_thai="bo_qua_da_co"); continue
        try:
            ts = time.time()
            if tp == "kg":
                b, X, y, fold, MH = D.nap_kg(fs)
            else:
                b, y, fold, MH = D.nap_hf(tp, f"fold_don_vi_s{fs}"); X = b
            log(f"{tp}{HT(fs)}: nạp {len(b):,} tin phần CV, {b.nhom_don_vi.nunique():,} nhóm đơn vị, {b.phuong.nunique()} phường, fold seed {fs} "
                f"({time.time() - ts:.0f} s; bộ nhớ {psutil.Process().memory_info().rss / 1e9:.1f} GB)")
            log(f"  bậc: " + "; ".join(f"{m}: {len(c)} cột{' + mức giá khu vực' if l else ''}" for m, (c, l) in MH.items()))
            khung = pd.DataFrame({"id": b.id.values, "y": y, "fold": fold, "phuong": b.phuong.values, "nhom": b.nhom_don_vi.values})
            if tp != "kg":
                khung["quan"] = b.quan.values; khung["unit_cv"] = b.unit_cv.values
            ghi_pq(khung, f_khung)
            dat(f"{tp}_nap{HT(fs)}", trang_thai="xong", giay=round(time.time() - ts))
        except Exception:
            tb = traceback.format_exc(); log(f"LỖI nạp {tp}{HT(fs)}:\n" + tb); dat(f"{tp}_nap{HT(fs)}", trang_thai="loi", loi=tb); so_loi += 1; continue

        grp = b.nhom_don_vi.values
        for p in mucs:
            keep, so_nhom, K = D.giu(grp, p)                   # mặt nạ độ thưa: seed rút 42, không đổi theo seed chia fold
            f_muc = MM + f"{tp}_p{int(round(p * 100)):03d}{HT(fs)}.csv"
            if not os.path.exists(f_muc):
                r = dict(thanh_pho=tp, muc=p, fold_seed=fs, so_nhom=so_nhom, tong_nhom=K, **D.mo_ta_muc(b, fold, keep)); ghi_csv(pd.DataFrame([r]), f_muc)
                log(f"{tp}{HT(fs)} mức {p:.0%}: {so_nhom:,}/{K:,} nhóm; tin học mỗi fold {r['tin_hoc_min']:,}–{r['tin_hoc_max']:,}; phường có tin học "
                    f"{r['phuong_co_tin_hoc_min']}–{r['phuong_co_tin_hoc_max']}/{r['so_phuong']}; tin kiểm tra ở phường không còn tin học {r['tin_kt_phuong_khong_con_tin_hoc']:,}")
            LOCC = {}
            for m in BAC[tp]:
                k = ten(tp, m, p, fs); f = OO + k + ".parquet"
                if os.path.exists(f):
                    log(f"  {k}: đã có, bỏ qua"); dat(k, trang_thai="bo_qua_da_co"); continue
                try:
                    ts = time.time(); cols, use_loc = MH[m]; pr = np.full(len(b), np.nan)
                    for fo in sorted(np.unique(fold)):
                        tr, te = np.flatnonzero(fold != fo), np.flatnonzero(fold == fo); trk = tr[keep[tr]]
                        Xtr, Xte = X.iloc[trk][cols], X.iloc[te][cols]
                        if use_loc:
                            if fo not in LOCC:
                                LOCC[fo] = D.te_phuong_kg(b, y, trk, te) if tp == "kg" else D.loc_hf(b, y, trk, te)
                            Ltr, Lte = LOCC[fo]
                            if tp == "kg":
                                Xtr, Xte = Xtr.assign(te_phuong=Ltr), Xte.assign(te_phuong=Lte)
                            else:
                                Xtr, Xte = Xtr.join(Ltr), Xte.join(Lte)
                        pr[te] = lgb.LGBMRegressor(**D.PARAMS).fit(Xtr, y[trk]).predict(Xte)
                    assert np.isfinite(pr).all()
                    ghi_pq(pd.DataFrame({"id": b.id.values, "y": y, "pred": pr}), f)
                    cs = D.chi_so(y, pr)
                    log(f"  {k}: R² {cs['R2']:.4f}, MdAPE {cs['MdAPE']:.2f}% ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")
                    dat(k, trang_thai="xong", giay=round(time.time() - ts))
                    if p == 1.0 and m == "K5" and tp == "kg" and fs == 42:
                        log(f"  KIỂM Kaggle K5 100% so với (B+D,E+) của kg6 = 0,8850: {cs['R2']:.4f}")
                    if p == 1.0 and m == "K5" and tp == "hcm" and fs == 42:
                        try:
                            h2 = pd.read_parquet("results/w4/oof_hcm/h2__fold_don_vi_s42.parquet")
                            assert (h2.id.values == b.id.values).all()
                            log(f"  KIỂM HCM K5 100% so với OOF h2 đã lưu: lệch lớn nhất {np.abs(h2.pred.values - pr).max():.3g} "
                                f"(R² h2 {D.chi_so(y, h2.pred.values)['R2']:.4f}; khác 0 nếu h2 lưu với bộ cột khác)")
                        except Exception as e:
                            log(f"  (không kiểm được với h2: {e})")
                except Exception:
                    tb = traceback.format_exc(); log(f"LỖI {k}:\n" + tb); dat(k, trang_thai="loi", loi=tb); so_loi += 1
        del b, X, LOCC; gc.collect()
    return so_loi


def tong_hop(fs):
    try:
        r = subprocess.run([sys.executable, "src/geo/d2_tong_hop.py"] + ([HT(fs)] if fs != 42 else []), capture_output=True, text=True,
                           encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        log(r.stdout); log(r.stderr[-3000:] if r.returncode else "")
        dat("tong_hop" + HT(fs), trang_thai="xong" if r.returncode == 0 else "loi", loi=r.stderr[-3000:] if r.returncode else "")
    except Exception:
        tb = traceback.format_exc(); log("LỖI tổng hợp:\n" + tb); dat("tong_hop" + HT(fs), trang_thai="loi", loi=tb)


so_loi_chinh = chay_bo(42)
if not THU:
    tong_hop(42)
    # ĐUÔI (ưu tiên thấp): chỉ khi bước chính đủ, không lỗi; đổi seed chia fold 43, 44 (mặt nạ thưa, bootstrap vẫn seed 42)
    if so_loi_chinh == 0:
        for fs in (43, 44):
            log(f"\n----- ĐUÔI: lần chia fold seed {fs} -----")
            if chay_bo(fs) == 0:
                tong_hop(fs)
    else:
        log(f"Bước chính có {so_loi_chinh} lỗi → KHÔNG chạy đuôi seed 43, 44.")
loi = [k for k, v in trang_thai.items() if isinstance(v, dict) and v.get("trang_thai") == "loi"]
trang_thai["tong"] = "xong"; trang_thai["buoc_loi"] = loi; ghi_tt()
log(f"Bước lỗi: {loi if loi else 'không có'}")
log(f"===== geo_d kết thúc {time.strftime('%Y-%m-%d %H:%M:%S')}, {time.time() - t0:.0f} s =====")

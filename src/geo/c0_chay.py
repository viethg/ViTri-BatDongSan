# geo_c điều phối chạy nền: mốc gốc + 19 lần (R, seed) → đặc trưng tại điểm đã dịch → 4 mô hình OOF → tổng hợp (c2_tong_hop.py).
# Mỗi bước ghi file ngay (tạm rồi os.replace); chạy lại bỏ qua phần đã có; lỗi ghi traceback rồi làm bước sau.
# Chạy: python src/geo/c0_chay.py          (đầy đủ, ghi results/geo/c_dac_trung/, c_oof/, c_trang_thai.json, c_log.txt)
#       python src/geo/c0_chay.py --thu    (chạy thử: 500 tin, R = 0 và 25, seed 42 → results/geo/c_thu/)
import sys, os, json, time, traceback, subprocess
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/kaggle"); sys.path.insert(0, "src/lib")
import numpy as np, pandas as pd, psutil
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
from c_lib import nap_cv, dich, chuan_bi_vi_mo, khung, chia, oof, gan_vi_tri, chi_so, BASE, VIMO
from kg_osm import chuan_bi

THU = "--thu" in sys.argv
OUT = "results/geo/c_thu/" if THU else "results/geo/"
DT, OO = OUT + "c_dac_trung/", OUT + "c_oof/"
for p in (DT, OO):
    os.makedirs(p, exist_ok=True)
LOG = open(OUT + "c_log.txt", "a", encoding="utf-8")
TT = OUT + "c_trang_thai.json"
t0 = time.time()


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def ghi_pq(df, f):
    df.to_parquet(f + ".tmp.parquet"); os.replace(f + ".tmp.parquet", f)


trang_thai = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}
def ghi_tt():
    with open(TT + ".tmp", "w", encoding="utf-8") as f:
        json.dump(trang_thai, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)
def dat(k, **v):
    trang_thai[k] = {**v, "luc": time.strftime("%Y-%m-%d %H:%M:%S")}
    ghi_tt()

# chống chạy trùng (canh gác đêm: src/tools/canh_gac_dem.py đọc tong, pid, lenh_chay_lai)
pid_cu = trang_thai.get("pid")
if pid_cu and int(pid_cu) != os.getpid() and psutil.pid_exists(int(pid_cu)):
    try:
        if "c0_chay.py" in " ".join(psutil.Process(int(pid_cu)).cmdline()):
            print(f"Runner khác (pid {pid_cu}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
trang_thai.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/c0_chay.py"] + (["--thu"] if THU else []))
ghi_tt()


log(f"\n===== geo_c {'CHẠY THỬ' if THU else 'đầy đủ'} bắt đầu {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
b = nap_cv(500 if THU else None)
X0, y = khung(b)
FOLDS, TE = chia(b, y)
log(f"Phần CV: {len(b):,} tin, {b.unit.nunique():,} đơn vị, {b.phuong.nunique()} phường; ln(giá/m²) trung bình {y.mean():.3f}")
log("Position (số tin):", b.Position.fillna("không khai").value_counts().to_dict())
osm_bo = vi_mo = None
OSMC = None


def nap_kg5(k):
    o = pd.read_parquet(f"data/interim/kaggle/kg5_osm_{k}.parquet", filters=[("listing_id", "in", b.listing_id.tolist())])
    o = o.set_index("listing_id").loc[b.listing_id.values].reset_index()
    return o


# ---------- mốc gốc: (·,U), (·,E_xáo) ----------
f_goc = OO + "goc.parquet"
if os.path.exists(f_goc):
    log("goc: đã có, bỏ qua"); dat("goc", trang_thai="bo_qua_da_co")
else:
    try:
        ts = time.time(); pred = {}
        for lev, k in [("U", "U"), ("E_xáo", "EX")]:
            o = nap_kg5(k); OSMC = [c for c in o.columns if c != "listing_id"]
            X = X0.copy(); cols = gan_vi_tri(X, o, k, OSMC)
            for fam in ["B", "B+D"]:
                pred[f"({fam},{lev})"] = oof(X, y, BASE[fam] + cols, FOLDS, TE)
                log(f"  goc ({fam},{lev}): R² {chi_so(y, pred[f'({fam},{lev})'])['R2']:.4f}")
        ghi_pq(pd.DataFrame({"listing_id": b.listing_id, "unit": b.unit, "y": y, **pred}), f_goc)
        dat("goc", trang_thai="xong", giay=round(time.time() - ts))
    except Exception:
        tb = traceback.format_exc(); log("LỖI goc:\n" + tb); dat("goc", trang_thai="loi", loi=tb)

# ---------- các lần dịch ----------
LAN = [(0, 42)] + [(R, s) for R in (10, 25, 50, 100, 200, 500) for s in (42, 43, 44)]
if THU:
    LAN = [(0, 42), (25, 42)]
for R, s in LAN:
    k = f"R{R}_s{s}"; f_dt, f_oo = DT + k + ".parquet", OO + k + ".parquet"
    if os.path.exists(f_oo):
        log(f"{k}: đã có OOF, bỏ qua"); dat(k, trang_thai="bo_qua_da_co"); continue
    try:
        ts = time.time()
        if os.path.exists(f_dt):
            F = pd.read_parquet(f_dt); log(f"{k}: đặc trưng đã có, đọc lại")
        else:
            if osm_bo is None:
                osm_bo = chuan_bi(); vi_mo = chuan_bi_vi_mo(); log(f"  nạp OSM xong ({time.time() - t0:.0f} s)")
            XY = dich(b[["X", "Y"]].values, R, s)
            dd = np.hypot(*(XY - b[["X", "Y"]].values).T)
            F = osm_bo(XY, b.listing_id.values)
            F = pd.concat([F, vi_mo(XY)], axis=1)
            ghi_pq(F, f_dt)
            log(f"{k}: đặc trưng {F.shape[1] - 1} cột; độ dịch trung vị {np.median(dd):.1f} m, max {dd.max():.1f} m; "
                f"trung vị kc_khong_hem {F.kc_khong_hem_m.median():.1f} m, tỉ lệ gan_hem {F.gan_hem.mean():.3f} ({time.time() - ts:.0f} s)")
        if R == 0:      # kiểm tương đương với kg5 (E) và kg3 (vi mô)
            e = nap_kg5("E"); c28 = [c for c in e.columns if c != "listing_id"]
            lech = max(np.nanmax(np.abs(F[c].values - e[c].values)) for c in c28)
            lech_vm = max(np.nanmax(np.abs(F[c].values - b[c].values)) for c in VIMO)
            log(f"  KIỂM R = 0: lệch tuyệt đối lớn nhất so với kg5_osm_E {lech:.3g}, so với vi mô kg3 {lech_vm:.3g} "
                f"→ {'TRÙNG' if lech < 1e-6 and lech_vm < 1e-6 else 'KHÁC (xem lại)'}")
        OSMC = [c for c in F.columns if c not in ["listing_id"] + VIMO]
        X = X0.copy(); cE = gan_vi_tri(X, F, "E", OSMC); cEp = gan_vi_tri(X, F, "E", OSMC, vimo=True)
        pred = {}
        for fam in ["B", "B+D"]:
            for lev, cols in [("E", cE), ("E+", cEp)]:
                pred[f"({fam},{lev})"] = oof(X, y, BASE[fam] + cols, FOLDS, TE)
        ghi_pq(pd.DataFrame({"listing_id": b.listing_id, **pred}), f_oo)
        log(f"{k}: R² " + ", ".join(f"{m} {chi_so(y, p)['R2']:.4f}" for m, p in pred.items()) + f" ({time.time() - ts:.0f} s; tổng {time.time() - t0:.0f} s)")
        dat(k, trang_thai="xong", giay=round(time.time() - ts))
    except Exception:
        tb = traceback.format_exc(); log(f"LỖI {k}:\n" + tb); dat(k, trang_thai="loi", loi=tb)

# ---------- tổng hợp ----------
if not THU:
    try:
        r = subprocess.run([sys.executable, "src/geo/c2_tong_hop.py"], capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        log(r.stdout); log(r.stderr[-3000:] if r.returncode else "")
        dat("tong_hop", trang_thai="xong" if r.returncode == 0 else "loi", loi=r.stderr[-3000:] if r.returncode else "")
    except Exception:
        tb = traceback.format_exc(); log("LỖI tổng hợp:\n" + tb); dat("tong_hop", trang_thai="loi", loi=tb)
loi = [k for k, v in trang_thai.items() if isinstance(v, dict) and v.get("trang_thai") == "loi"]
trang_thai["tong"] = "xong"; trang_thai["buoc_loi"] = loi; ghi_tt()
log(f"Bước lỗi: {loi if loi else 'không có'}")
log(f"===== geo_c kết thúc {time.strftime('%Y-%m-%d %H:%M:%S')}, {time.time() - t0:.0f} s =====")

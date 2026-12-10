# PoC: kiểm hồi quy trước khi viết báo cáo (decision_log điểm 407). Chạy lại MỘT lượt toàn bộ bộ kiểm, cùng ngưỡng điểm 400–401; không đổi mô hình hay mã lõi.
#   Đà Nẵng (kiem_khop): K1, K2 (51.511 tin), K4, K0a 50 tin.  TP. HCM, Hà Nội (kiem_tp): K1, K2 (tập khóa + 20.000 tin CV), K4, K0a 50 tin.
#   Toàn bộ tập khóa qua đường một tin, 3 thành phố (≤ 1e-6).  K0b RÚT GỌN: Đà Nẵng 50 tin (bộ của K0a), TP. HCM 50 tin (seed 42).
#   kiem_khoang.py (16 mục, gồm AppTest mọi màn × 3 thành phố).  Độ bền 300 tin × 3 thành phố.
# Cách chạy giống poc/chay_dem.py: điểm lưu theo bước/lô (poc/trang_thai/hq_2711/), nhường RAM, thử lại 3 lần. Ghi hash commit; dừng nếu file đã theo dõi
# trong poc/ hoặc src/ bị sửa, hoặc HEAD đổi giữa các lần khởi động.
#   C:\Users\ADMIN\miniconda3\python.exe poc/chay_hoi_quy.py → results/w4/poc/hoi_quy_2711.csv, log_hoi_quy_2711.txt; poc/trang_thai/hq_2711/xong.json
# Chế độ RÚT GỌN (decision_log điểm 408; bản đầy đủ dừng lúc 16:05 giữa TP. HCM K2): python poc/chay_hoi_quy.py rut_gon
#   Giữ kết quả đã xong ở bản đầy đủ (commit f1df08c, poc/trang_thai/hq_2711/: Đà Nẵng K1, K2, K4, K0a, K0b 50 tin, TOÀN BỘ 8.324 tin; TP. HCM K1).
#   Chạy thêm: TP. HCM K4, K0a; Hà Nội K1, K4, K0a; mẫu ngẫu nhiên 5.000 tin tập khóa mỗi thành phố (seed 42, ≤ 1e-6) thay cho toàn bộ;
#   độ bền 300 × 3; kiem_khoang. Không chạy TP. HCM/Hà Nội K2, K0b. Điểm lưu poc/trang_thai/hq_2711_rg/ → results/w4/poc/hoi_quy_2711.csv (gộp cả hai bản).
import os, sys, gc, time, json, pickle, traceback, subprocess
from pathlib import Path
RUT_GON = len(sys.argv) > 1 and sys.argv[1] == "rut_gon"
POC = Path(__file__).resolve().parent; ROOT = POC.parent; TT0 = POC / "trang_thai" / "hq_2711"
TT = POC / "trang_thai" / ("hq_2711_rg" if RUT_GON else "hq_2711"); TT.mkdir(parents=True, exist_ok=True)
os.chdir(ROOT); sys.path.insert(0, str(POC))
os.environ.setdefault("PYTHONIOENCODING", "utf-8"); os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
PY = r"C:\Users\ADMIN\miniconda3\python.exe"
(ROOT / "results/w4/poc").mkdir(parents=True, exist_ok=True)
LOGF = open(ROOT / "results/w4/poc/log_hoi_quy_2711.txt", "a", encoding="utf-8")
def log(*a):
    s = f"[{time.strftime('%m-%d %H:%M:%S')}] " + " ".join(str(x) for x in a); print(s, file=LOGF, flush=True)
    try: print(s, flush=True)
    except Exception: pass

# ---------- commit: ghi hash, kiểm mã không bị sửa ----------
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, encoding="utf-8").stdout.strip()
HEAD = git("rev-parse", "HEAD"); BAN = git("status", "--porcelain", "--untracked-files=no", "--", "poc", "src")
if BAN:
    log(f"DỪNG: file đã theo dõi trong poc/ hoặc src/ bị sửa so với {HEAD[:7]}:\n{BAN}"); sys.exit(1)
fc = TT / "commit.txt"
if fc.exists() and fc.read_text().strip() != HEAD:
    log(f"DỪNG: HEAD đổi ({fc.read_text().strip()[:7]} → {HEAD[:7]}) giữa các lần khởi động; xóa {TT} để chạy lại từ đầu"); sys.exit(1)
fc.write_text(HEAD)

# ---------- RAM, đếm, điểm lưu (như chay_dem.py) ----------
def ram_trong_gb():
    import psutil; return psutil.virtual_memory().available / 2**30
DEM_F = TT / "dem.json"
def dem(k, them=1):
    d = json.loads(DEM_F.read_text(encoding="utf-8")) if DEM_F.exists() else {}
    d[k] = d.get(k, 0) + them; DEM_F.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); return d[k]
def cho_ram(nguong, buoc):
    while True:
        a = ram_trong_gb()
        if a >= nguong: return a
        log(f"NGHỈ: {buoc}: RAM trống {a:.2f} GB < {nguong} GB; nghỉ 60 giây"); dem("nghi_ram"); dem("nghi_ram_giay", 60); time.sleep(60)
xong = lambda k: (TT / f"{k}.xong").exists()
def danh_dau(k): (TT / f"{k}.xong").write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")
def kq_luu(k, R): (TT / f"{k}.kq.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
log(f"===== kiểm hồi quy PoC ({'RÚT GỌN, điểm 408' if RUT_GON else 'điểm 407'}), commit {HEAD}, PID {os.getpid()}, lần khởi động {dem('khoi_dong')} =====")

def chay_lo(ten, items, co, fn, nguong):
    tat_ca, n_lo = [], -(-len(items) // co)
    for k in range(n_lo):
        f = TT / f"{ten}_lo_{k}.pkl"
        if xong(f"{ten}_lo_{k}"):
            tat_ca += pickle.loads(f.read_bytes()); continue
        cho_ram(nguong, f"{ten} lô {k + 1}/{n_lo}"); t0 = time.time()
        ds = fn(items[k * co:(k + 1) * co]); f.write_bytes(pickle.dumps(ds)); danh_dau(f"{ten}_lo_{k}")
        log(f"{ten} lô {k + 1}/{n_lo} xong ({time.time() - t0:.0f} giây)"); tat_ca += ds
    return tat_ca

_NH = []
def nhung():
    if not _NH:
        import lib_poc as L; t0 = time.time(); _NH.append(L.NhungCau()); log(f"nạp mô hình nhúng {time.time() - t0:.0f} giây (md5 snapshot khớp)")
    return _NH[0]
def _K():
    import kiem_khop as K; return K
def _T():
    import kiem_tp as T; return T
def don_dn():
    """Bỏ dữ liệu Đà Nẵng của kiem_khop khỏi bộ nhớ."""
    if "kiem_khop" in sys.modules: sys.modules["kiem_khop"].ctx.cache_clear()
    gc.collect()
def doi_ten(R, them):
    for r in R: r["phep"] = f"{r['phep']} {them}"
    return R

# ======================================================================= các bước
def b_dn_k2():
    import pandas as pd
    K = _K(); cho_ram(1.5, "dn K2"); n = len(K.ctx()["b"]); LO = 5000; parts = []
    for k, i0 in enumerate(range(0, n, LO)):
        f = TT / f"dn_K2_lo_{k}.parquet"
        if xong(f"dn_K2_lo_{k}"): parts.append(pd.read_parquet(f)); continue
        cho_ram(1.5, f"dn K2 lô {k + 1}/{-(-n // LO)}"); t0 = time.time()
        P = K.k2_lo(i0, min(i0 + LO, n)); P.to_parquet(f, index=False); danh_dau(f"dn_K2_lo_{k}")
        log(f"dn K2 lô {k + 1}/{-(-n // LO)} xong ({time.time() - t0:.0f} giây)"); parts.append(P)
    return doi_ten(K.k2_tong(pd.concat(parts, ignore_index=True)), "(dn)")

def b_dn_k0(phep, nh):
    K = _K(); chon, mo_ta = K.chon_50(); log(f"dn {phep}: 50 tin {mo_ta}")
    ds = chay_lo(f"dn_{phep}", list(chon), 10, lambda js: K.k0_lo(js, nhung() if nh else None), 2.0 if nh else 1.5)
    R = K.k0_tong(ds, phep)
    return doi_ten(R, "(dn, 50 tin, RÚT GỌN; lần trước 1.000 tin)" if nh else "(dn)")

def b_tb(tp, co):
    T = _T(); cho_ram(1.5, f"{tp} toàn bộ"); n = len(T.ctx(tp)["XK"])
    R = T.tong_mot_tin(tp, chay_lo(f"{tp}_TB", list(range(n)), co, lambda js: T.mot_tin_lo(tp, js), 1.5), "toàn bộ tập khóa")
    T.bo(tp); return R

def b_k0a_tp(tp):
    T = _T(); cho_ram(1.5, f"{tp} K0a"); js = list(T.chon(tp, 50))
    return T.tong_mot_tin(tp, chay_lo(f"{tp}_K0a", js, 10, lambda j: T.mot_tin_lo(tp, j, shap=True), 1.5), "K0a (50 tin)")

def b_k0b_tp(tp, n):
    T = _T(); cho_ram(2.0, f"{tp} K0b"); js = list(T.chon(tp, n))
    R = T.tong_mot_tin(tp, chay_lo(f"{tp}_K0b{n}", js, 10, lambda j: T.mot_tin_lo(tp, j, nhung=nhung()), 2.0),
                       f"K0b ({n} tin nhúng lại, RÚT GỌN; lần trước 300 tin)", nguong="K0b")
    T.bo(tp); return R

def b_k2_tp(tp):
    import pandas as pd
    T = _T(); cho_ram(2.0, f"{tp} K2"); rows = T.k2_dong(tp); parts, n_lo = [], -(-len(rows) // 10000)
    for k in range(n_lo):
        f = TT / f"{tp}_K2_lo_{k}.parquet"
        if xong(f"{tp}_K2_lo_{k}"): parts.append(pd.read_parquet(f)); continue
        cho_ram(2.0, f"{tp} K2 lô {k + 1}/{n_lo}"); t0 = time.time()
        P = T.k2_lo(tp, rows[k * 10000:(k + 1) * 10000]); P.to_parquet(f, index=False); danh_dau(f"{tp}_K2_lo_{k}")
        log(f"{tp} K2 lô {k + 1}/{n_lo} xong ({time.time() - t0:.0f} giây)"); parts.append(P)
    return T.k2_tong(tp, pd.concat(parts, ignore_index=True))

def b_ben(tp):
    import kiem_ben as B
    cho_ram(2.0, f"{tp} độ bền"); ds = B.tao(tp, 300)
    return B.tong(tp, chay_lo(f"{tp}_ben", ds, 50, lambda x: B.chay(tp, x), 2.0))

def b_khoang():
    """Chạy poc/kiem_khoang.py trong tiến trình riêng (như lúc điểm 406), đọc results/w4/poc/kiem_khoang.csv."""
    import pandas as pd
    cho_ram(2.0, "kiem_khoang"); t0 = time.time()
    r = subprocess.run([PY, "poc/kiem_khoang.py"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    log("kiem_khoang (đuôi log):\n" + r.stdout[-2500:] + r.stderr[-3000:])
    if r.returncode != 0: raise RuntimeError(f"poc/kiem_khoang.py mã thoát {r.returncode}")
    d = pd.read_csv(ROOT / "results/w4/poc/kiem_khoang.csv", encoding="utf-8-sig")
    assert os.path.getmtime(ROOT / "results/w4/poc/kiem_khoang.csv") >= t0, "kiem_khoang.csv không được ghi lại"
    return [dict(phep=f"kiem_khoang {r_.muc}", khoi=r_.noi_dung, n=1, lech_lon_nhat=0.0 if r_.dat else 1.0, nguong="đạt", dat=bool(r_.dat),
                 ghi_chu=str(r_.ghi_chu) if pd.notna(r_.ghi_chu) else "") for r_ in d.itertuples()]

BUOC = [("dn_K1", lambda: doi_ten(_K().k1(), "(dn)")), ("dn_K2", b_dn_k2), ("dn_K4", lambda: doi_ten(_K().k4(), "(dn)")),
        ("dn_K0a", lambda: b_dn_k0("K0a", False)), ("dn_K0b50", lambda: b_dn_k0("K0b", True)), ("don_dn", lambda: (don_dn(), [])[1]),
        ("dn_TB", lambda: b_tb("dn", 500)),
        ("hcm_K1", lambda: _T().k1("hcm")), ("hcm_K2", lambda: b_k2_tp("hcm")), ("hcm_K4", lambda: _T().k4("hcm")),
        ("hcm_K0a", lambda: b_k0a_tp("hcm")), ("hcm_TB", lambda: b_tb("hcm", 2000)), ("hcm_K0b50", lambda: b_k0b_tp("hcm", 50)),
        ("hn_K1", lambda: _T().k1("hn")), ("hn_K2", lambda: b_k2_tp("hn")), ("hn_K4", lambda: _T().k4("hn")),
        ("hn_K0a", lambda: b_k0a_tp("hn")), ("hn_TB", lambda: (lambda R: (_T().bo("hn"), R)[1])(b_tb("hn", 2000))),
        ("ben_dn", lambda: b_ben("dn")), ("ben_hcm", lambda: b_ben("hcm")), ("ben_hn", lambda: b_ben("hn")),
        ("kiem_khoang", b_khoang)]
def b_mau(tp, n=5000):
    """Mẫu ngẫu nhiên n tin tập khóa (seed 42, kiem_tp.chon) qua đường một tin, vector câu đã lưu; ≤ 1e-6 (điểm 408)."""
    T = _T(); cho_ram(1.5, f"{tp} mẫu {n}"); js = list(T.chon(tp, n))
    R = T.tong_mot_tin(tp, chay_lo(f"{tp}_M{n}", js, 500, lambda j: T.mot_tin_lo(tp, j), 1.5), f"mẫu {n} tin tập khóa (seed 42)")
    T.bo(tp); return R

BUOC_CU = [b for b in BUOC if b[0] in ("dn_K1", "dn_K2", "dn_K4", "dn_K0a", "dn_K0b50", "dn_TB", "hcm_K1")]     # đã xong ở bản đầy đủ (f1df08c)
if RUT_GON:
    BUOC = [("hcm_K4", lambda: _T().k4("hcm")), ("hcm_K0a", lambda: b_k0a_tp("hcm")), ("hcm_M5000", lambda: b_mau("hcm")),
            ("hn_K1", lambda: _T().k1("hn")), ("hn_K4", lambda: _T().k4("hn")), ("hn_K0a", lambda: b_k0a_tp("hn")), ("hn_M5000", lambda: b_mau("hn")),
            ("ben_dn", lambda: b_ben("dn")), ("ben_hcm", lambda: b_ben("hcm")), ("ben_hn", lambda: b_ben("hn")), ("kiem_khoang", b_khoang)]
TG_F = TT / "thoi_gian.json"
def ghi_tg(ten, giay):
    d = json.loads(TG_F.read_text(encoding="utf-8")) if TG_F.exists() else {}
    d[ten] = d.get(ten, 0) + giay; TG_F.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
TRANG = {}
for ten, fn in BUOC:
    if xong(ten) and ten != "don_dn":
        TRANG[ten] = "xong"; log(f"{ten}: đã xong từ trước, bỏ qua"); continue
    for lan in range(1, 4):
        try:
            log(f"{ten}: bắt đầu (lần {lan}/3); RAM trống {ram_trong_gb():.2f} GB"); t0 = time.time()
            R = fn(); kq_luu(ten, R); danh_dau(ten); TRANG[ten] = "xong"; ghi_tg(ten, time.time() - t0)
            log(f"{ten}: xong ({time.time() - t0:.0f} giây); đạt {sum(bool(r.get('dat')) for r in R)}/{len(R)} mục"); break
        except Exception:
            ghi_tg(ten, time.time() - t0); log(f"{ten}: LỖI lần {lan}/3:\n{traceback.format_exc()}"); dem("thu_lai")
            if lan < 3: log(f"{ten}: nghỉ 5 phút rồi thử lại"); time.sleep(300)
            else: TRANG[ten] = "lỗi"; (TT / f"{ten}.loi").write_text(traceback.format_exc(), encoding="utf-8")

import pandas as pd
R = []
if RUT_GON:                                                                    # kết quả giữ từ bản đầy đủ (dừng 16:05)
    cu = (TT0 / "commit.txt").read_text().strip()
    for ten, _ in BUOC_CU:
        f = TT0 / f"{ten}.kq.json"
        if f.exists(): R += [dict(buoc=ten, **r, commit=cu, ban="đầy đủ (dừng 16:05)") for r in json.loads(f.read_text(encoding="utf-8"))]
for ten, _ in BUOC:
    f = TT / f"{ten}.kq.json"
    if f.exists(): R += [dict(buoc=ten, **r, commit=HEAD, ban="rút gọn" if RUT_GON else "đầy đủ") for r in json.loads(f.read_text(encoding="utf-8"))]
pd.DataFrame(R).to_csv(ROOT / "results/w4/poc/hoi_quy_2711.csv", index=False, encoding="utf-8-sig")   # cột commit, ban: dòng chạy ở commit nào
TG = json.loads(TG_F.read_text(encoding="utf-8")) if TG_F.exists() else {}
(TT / "xong.json").write_text(json.dumps(dict(luc=time.strftime("%Y-%m-%d %H:%M:%S"), commit=HEAD, trang=TRANG, phut={k: round(v / 60, 1) for k, v in TG.items()},
                                              dem=json.loads(DEM_F.read_text(encoding="utf-8"))), ensure_ascii=False, indent=1), encoding="utf-8")
log(f"Xong: {sum(r['dat'] for r in R)}/{len(R)} mục đạt; {TRANG}")

# PoC: runner chạy đêm, ĐỘC LẬP với phiên LLM (decision_log điểm 400). Do poc/giam_sat.py khởi động; chạy tay được:
#   C:\Users\ADMIN\miniconda3\python.exe poc/chay_dem.py
# Thứ tự: xuất dữ liệu → K0a → K1 → K2 → K4 → K0b. Dừng ở đó (không làm giao diện).
# Điểm lưu: poc/trang_thai/<bước>[_lo_<k>].xong, ghi SAU khi kết quả của bước/lô đã ghi ra file. Chạy lại thì bỏ qua phần đã xong.
# Nhường RAM: trước mỗi lô, RAM trống < ngưỡng của bước (xuất, K0b: 2 GB; còn lại: 1,5 GB) thì nghỉ 60 giây rồi đo lại (ghi log mỗi lần nghỉ).
# Lỗi: ghi traceback, thử lại tối đa 3 lần (nghỉ 5 phút); vẫn lỗi → bước "lỗi", bỏ qua bước phụ thuộc, chạy tiếp bước độc lập.
# Kết thúc: poc/BAO_CAO_DEM.md, results/w4/poc/kiem_khop.csv, poc/trang_thai/runner.hoan_tat.
import os, sys, time, json, pickle, traceback, subprocess
from pathlib import Path
POC = Path(__file__).resolve().parent; ROOT = POC.parent; TT = POC / "trang_thai"; TT.mkdir(exist_ok=True)
os.chdir(ROOT); sys.path.insert(0, str(POC))
os.environ.setdefault("PYTHONIOENCODING", "utf-8"); os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
PY = r"C:\Users\ADMIN\miniconda3\python.exe"
LOGF = open(TT / "log_chay_dem.txt", "a", encoding="utf-8")
def log(*a):
    s = f"[{time.strftime('%m-%d %H:%M:%S')}] " + " ".join(str(x) for x in a)
    print(s, file=LOGF, flush=True)
    try: print(s, flush=True)
    except Exception: pass

# ---------- RAM trống (psutil; không có thì GlobalMemoryStatusEx) ----------
def ram_trong_gb():
    try:
        import psutil; return psutil.virtual_memory().available / 2**30
    except Exception:
        import ctypes
        class MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                        ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MS(); m.dwLength = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ullAvailPhys / 2**30

# ---------- đếm (lưu qua các lần khởi động) ----------
DEM_F = TT / "dem.json"
def dem(k, them=1):
    d = json.loads(DEM_F.read_text(encoding="utf-8")) if DEM_F.exists() else {}
    d[k] = d.get(k, 0) + them; DEM_F.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); return d[k]

def cho_ram(nguong, buoc):
    while True:
        a = ram_trong_gb()
        if a >= nguong: return a
        log(f"NGHỈ: {buoc}: RAM trống {a:.2f} GB < {nguong} GB; nghỉ 60 giây"); dem("nghi_ram"); dem("nghi_ram_giay", 60); time.sleep(60)

# ---------- khóa: không chạy hai bản ----------
def pid_song(pid, chuoi):
    try:
        import psutil
        p = psutil.Process(pid); return p.is_running() and any(chuoi in str(x) for x in p.cmdline())
    except Exception:
        return False
LOCK = TT / "runner.lock"
if LOCK.exists():
    try: cu = int(LOCK.read_text().strip())
    except Exception: cu = -1
    if cu != os.getpid() and pid_song(cu, "chay_dem.py"):
        log(f"Đã có runner đang chạy (PID {cu}); thoát."); sys.exit(0)
LOCK.write_text(str(os.getpid()))
log(f"===== runner khởi động, PID {os.getpid()}, lần {dem('khoi_dong_runner')} =====")

xong = lambda k: (TT / f"{k}.xong").exists()
def danh_dau(k, noi_dung="xong"): (TT / f"{k}.xong").write_text(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {noi_dung}", encoding="utf-8")
def kq_luu(k, R): (TT / f"{k}.kq.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")

# ======================================================================= các bước
def b_xuat():
    """Xuất dữ liệu. Nếu poc/data đã đủ và khớp MANIFEST (đã chạy lúc 22:21 26/11) thì chỉ xác nhận, không tính lại."""
    if (POC / "data/MANIFEST_POC.csv").exists():
        try:
            r = subprocess.run([PY, "-c", "import sys; sys.path.insert(0,'poc'); import lib_poc as L; L.nap(); print('NAP_OK')"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            if "NAP_OK" in r.stdout:
                log("xuất dữ liệu: poc/data đã có và khớp MANIFEST_POC.csv (md5, đoạn mã, phiên bản); không tính lại"); return [{"phep": "xuất", "khoi": "poc/data có sẵn, khớp MANIFEST", "dat": True}]
            log("xuất dữ liệu: poc/data có nhưng không khớp:\n" + r.stdout[-2000:] + r.stderr[-3000:])
        except Exception:
            log(traceback.format_exc())
    cho_ram(2.0, "xuất dữ liệu")
    r = subprocess.run([PY, "poc/xuat_du_lieu.py"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    log("xuất dữ liệu (đuôi log):\n" + r.stdout[-3000:] + r.stderr[-5000:])
    if r.returncode != 0: raise RuntimeError(f"poc/xuat_du_lieu.py mã thoát {r.returncode}")
    return [{"phep": "xuất", "khoi": "chạy poc/xuat_du_lieu.py", "dat": True}]

def _K():
    import kiem_khop as K; return K

def b_k0(phep, nguong, nhung_moi):
    K = _K(); cho_ram(nguong, phep); chon, mo_ta = K.chon_50(); log(f"{phep}: 50 tin {mo_ta}")
    nh = None; tat_ca = []
    for k in range(5):
        f = TT / f"{phep}_lo_{k}.pkl"
        if xong(f"{phep}_lo_{k}"):
            tat_ca += pickle.loads(f.read_bytes()); continue
        cho_ram(nguong, f"{phep} lô {k + 1}/5")
        if nhung_moi and nh is None:
            t0 = time.time(); import lib_poc as L; nh = L.NhungCau(); log(f"{phep}: nạp mô hình nhúng {time.time() - t0:.0f} giây (md5 snapshot khớp)")
        t0 = time.time(); ds = K.k0_lo(chon[10 * k:10 * k + 10], nh)
        f.write_bytes(pickle.dumps(ds)); danh_dau(f"{phep}_lo_{k}")
        log(f"{phep} lô {k + 1}/5 xong ({time.time() - t0:.0f} giây); |Δ| lớn nhất trong lô {max(x['dy'] for x in ds):.3e}")
        tat_ca += ds
    return K.k0_tong(tat_ca, phep)

def b_k1():
    cho_ram(1.5, "K1"); return _K().k1()

def b_k2():
    import pandas as pd
    K = _K(); cho_ram(1.5, "K2"); n = len(K.ctx()["b"]); LO = 5000; parts = []
    for k, i0 in enumerate(range(0, n, LO)):
        f = TT / f"K2_lo_{k}.parquet"
        if xong(f"K2_lo_{k}"):
            parts.append(pd.read_parquet(f)); continue
        cho_ram(1.5, f"K2 lô {k + 1}/{-(-n // LO)}"); t0 = time.time()
        P = K.k2_lo(i0, min(i0 + LO, n)); P.to_parquet(f, index=False); danh_dau(f"K2_lo_{k}")
        log(f"K2 lô {k + 1}/{-(-n // LO)} xong ({time.time() - t0:.0f} giây)"); parts.append(P)
    cho_ram(1.5, "K2 tổng hợp"); return K.k2_tong(pd.concat(parts, ignore_index=True))

def b_k4():
    cho_ram(1.5, "K4"); return _K().k4()

# ---------- hàng chờ thứ hai (decision_log điểm 401): Đà Nẵng toàn bộ tập khóa; TP. HCM, Hà Nội; K0b 1.000 tin; độ bền; app ----------
def chay_lo(ten, items, co, fn, nguong):
    """Chia items thành lô `co`; mỗi lô: chờ RAM, fn(lô) → danh sách, lưu pickle, rồi dấu .xong. Trả danh sách gộp."""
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

def _T():
    import kiem_tp as T; return T

def b_tb(tp, co, nguong=1.5):
    """TOÀN BỘ tập khóa qua đường một tin (vector câu đã lưu), ≤ 1e-6."""
    T = _T(); cho_ram(nguong, f"{tp} toàn bộ"); n = len(T.ctx(tp)["XK"])
    R = T.tong_mot_tin(tp, chay_lo(f"{tp}_TB", list(range(n)), co, lambda js: T.mot_tin_lo(tp, js), nguong), "toàn bộ tập khóa")
    T.bo(tp); return R

def b_k0a_tp(tp):
    T = _T(); cho_ram(1.5, f"{tp} K0a"); js = list(T.chon(tp, 50))
    return T.tong_mot_tin(tp, chay_lo(f"{tp}_K0a", js, 10, lambda j: T.mot_tin_lo(tp, j, shap=True), 1.5), "K0a (50 tin)")

def b_k0b_tp(tp, n, co):
    T = _T(); cho_ram(2.0, f"{tp} K0b"); js = list(T.chon(tp, n))
    R = T.tong_mot_tin(tp, chay_lo(f"{tp}_K0b{n}", js, co, lambda j: T.mot_tin_lo(tp, j, nhung=nhung()), 2.0), f"K0b ({n} tin nhúng lại)", nguong="K0b")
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
    cho_ram(2.0, f"{tp} K2 tổng hợp"); return T.k2_tong(tp, pd.concat(parts, ignore_index=True))

def b_xuat_tp(tp, nguong):
    cho_ram(nguong, f"xuất {tp}")
    r = subprocess.run([PY, "poc/xuat_tp.py", tp], capture_output=True, text=True, encoding="utf-8", errors="replace")
    log(f"xuất {tp} (đuôi log):\n" + r.stdout[-2500:] + r.stderr[-4000:])
    if r.returncode != 0: raise RuntimeError(f"poc/xuat_tp.py {tp} mã thoát {r.returncode}")
    return [{"phep": f"{tp} xuất", "khoi": "poc/xuat_tp.py", "n": 0, "lech_lon_nhat": 0.0, "nguong": "—", "dat": True, "ghi_chu": ""}]

def b_ben(tp):
    import kiem_ben as B
    cho_ram(2.0, f"{tp} độ bền"); ds = B.tao(tp, 300)
    return B.tong(tp, chay_lo(f"{tp}_ben", ds, 50, lambda x: B.chay(tp, x), 2.0))

def b_app():
    import kiem_ben as B
    cho_ram(2.0, "app"); return B.chay_app()

BUOC = [("xuat", b_xuat, []), ("K0a", lambda: b_k0("K0a", 1.5, False), ["xuat"]), ("K1", b_k1, ["xuat"]), ("K2", b_k2, ["xuat"]),
        ("K4", b_k4, ["xuat"]), ("K0b", lambda: b_k0("K0b", 2.0, True), ["xuat"]),
        # hàng chờ thứ hai
        ("dn_TB_ban1", lambda: [], ["xuat"]),          # lần 1 (PCA một dòng chưa sửa): giữ để báo cáo, không chạy lại
        ("dn_TB_ban2", lambda: [], ["xuat"]),          # lần 2 (PCA lô 2 dòng): giữ để báo cáo, không chạy lại
        ("hcm_TB_ban1", lambda: [], ["xuat"]),         # TP. HCM lần 1 (PCA lô 2 dòng): giữ để báo cáo, không chạy lại
        ("dn_TB", lambda: b_tb("dn", 500), ["xuat"]),
        ("xuat_hcm", lambda: b_xuat_tp("hcm", 2.5), []), ("xuat_hn", lambda: b_xuat_tp("hn", 1.5), []),
        ("hcm_K1", lambda: _T().k1("hcm"), ["xuat_hcm"]), ("hcm_K2", lambda: b_k2_tp("hcm"), ["xuat_hcm"]), ("hcm_K4", lambda: _T().k4("hcm"), ["xuat_hcm"]),
        ("hcm_K0a", lambda: b_k0a_tp("hcm"), ["xuat_hcm"]), ("hcm_TB", lambda: b_tb("hcm", 2000), ["xuat_hcm"]),
        ("hcm_K0b", lambda: b_k0b_tp("hcm", 300, 50), ["xuat_hcm"]),
        ("hn_K1", lambda: _T().k1("hn"), ["xuat_hn"]), ("hn_K2", lambda: b_k2_tp("hn"), ["xuat_hn"]), ("hn_K4", lambda: _T().k4("hn"), ["xuat_hn"]),
        ("hn_K0a", lambda: b_k0a_tp("hn"), ["xuat_hn"]), ("hn_TB", lambda: b_tb("hn", 2000), ["xuat_hn"]),
        ("dn_K0b", lambda: b_k0b_tp("dn", 1000, 100), ["xuat"]),
        ("ben_dn", lambda: b_ben("dn"), ["xuat"]), ("ben_hcm", lambda: b_ben("hcm"), ["xuat_hcm"]), ("ben_hn", lambda: b_ben("hn"), ["xuat_hn"]),
        ("app", b_app, ["xuat", "xuat_hcm", "xuat_hn"])]
TG_F = TT / "thoi_gian.json"
def ghi_tg(ten, giay):
    d = json.loads(TG_F.read_text(encoding="utf-8")) if TG_F.exists() else {}
    d[ten] = d.get(ten, 0) + giay; TG_F.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
TRANG = {}
for ten, fn, phu_thuoc in BUOC:
    if xong(ten):
        TRANG[ten] = "xong"; log(f"{ten}: đã xong từ trước, bỏ qua"); continue
    hong = [p for p in phu_thuoc if TRANG.get(p) != "xong"]
    if hong:
        TRANG[ten] = f"bỏ qua (phụ thuộc lỗi: {', '.join(hong)})"; log(f"{ten}: {TRANG[ten]}"); continue
    for lan in range(1, 4):
        try:
            log(f"{ten}: bắt đầu (lần {lan}/3); RAM trống {ram_trong_gb():.2f} GB"); t0 = time.time()
            R = fn(); kq_luu(ten, R); danh_dau(ten); TRANG[ten] = "xong"; ghi_tg(ten, time.time() - t0)
            log(f"{ten}: xong ({time.time() - t0:.0f} giây); đạt {sum(bool(r.get('dat')) for r in R)}/{len(R)} mục"); break
        except Exception:
            ghi_tg(ten, time.time() - t0); log(f"{ten}: LỖI lần {lan}/3:\n{traceback.format_exc()}"); dem("thu_lai")
            if lan < 3: log(f"{ten}: nghỉ 5 phút rồi thử lại"); time.sleep(300)
            else: TRANG[ten] = "lỗi"; (TT / f"{ten}.loi").write_text(traceback.format_exc(), encoding="utf-8")

# ======================================================================= báo cáo
import pandas as pd
R = []
for ten, _, _ in BUOC:
    f = TT / f"{ten}.kq.json"
    if f.exists() and ten != "xuat": R += json.loads(f.read_text(encoding="utf-8"))
if R: pd.DataFrame(R).to_csv(ROOT / "results/w4/poc/kiem_khop.csv", index=False, encoding="utf-8-sig")
D = json.loads(DEM_F.read_text(encoding="utf-8")) if DEM_F.exists() else {}
gs = TT / "dem_giam_sat.json"; G = json.loads(gs.read_text(encoding="utf-8")) if gs.exists() else {}
o_ = lambda x: str(x).replace("|", r"\|")                     # ký tự | trong ô bảng markdown
md = [f"# Báo cáo chạy đêm PoC (kiểm khớp)\n", f"Viết lúc {time.strftime('%Y-%m-%d %H:%M:%S')} bởi `poc/chay_dem.py`. Ngưỡng chốt trước: docs/app/SPEC_POC.md mục 3 và \"Quyết định khi duyệt\" 3.\n",
      "## Trạng thái từng bước\n", "| Bước | Trạng thái | Thời gian (phút, gồm lần thử lại; bước làm từ lần chạy trước ghi —) |", "|---|---|---|"]
TG = json.loads(TG_F.read_text(encoding="utf-8")) if TG_F.exists() else {}
md += [f"| {t} | {TRANG.get(t, '?')} | {TG[t] / 60:.1f} |" if t in TG else f"| {t} | {TRANG.get(t, '?')} | — |" for t, _, _ in BUOC]
md += ["\n## Kết quả từng phép kiểm\n", "| Phép | Khối | n | Lệch lớn nhất | Ngưỡng | Đạt | Ghi chú |", "|---|---|---|---|---|---|---|"]
md += [f"| {r['phep']} | {o_(r['khoi'])} | {r['n']:,} | {r['lech_lon_nhat']:.3e} | {o_(r['nguong'])} | {'ĐẠT' if r['dat'] else '**KHÔNG ĐẠT**'} | {o_(r.get('ghi_chu', ''))} |" for r in R]
md += ["\n## Nghỉ, thử lại, khởi động lại\n",
       f"- Số lần nghỉ vì thiếu RAM: {D.get('nghi_ram', 0)} (tổng {D.get('nghi_ram_giay', 0) / 60:.0f} phút)",
       f"- Số lần thử lại vì lỗi: {D.get('thu_lai', 0)}",
       f"- Số lần runner khởi động: {D.get('khoi_dong_runner', 0)} (giám sát khởi động runner, kể cả lần đầu: {G.get('khoi_dong_lai_runner', 0)}; khởi động lại nhúng Hà Nội: {G.get('khoi_dong_lai_hn', 0)})",
       "\nNhật ký đầy đủ: `poc/trang_thai/log_chay_dem.txt`; số kiểm: `results/w4/poc/log_kiem_khop.txt`, `results/w4/poc/kiem_khop.csv`.",
       "\nCổng làm giao diện: K0a, K1, K2, K4 đạt hết và K0b đạt cả hai ngưỡng. Không đạt thì không nới ngưỡng; người dùng quyết."]
(POC / "BAO_CAO_DEM.md").write_text("\n".join(md) + "\n", encoding="utf-8")
(TT / "runner.hoan_tat").write_text(time.strftime("%Y-%m-%d %H:%M:%S") + " " + json.dumps(TRANG, ensure_ascii=False), encoding="utf-8")
log(f"Xong runner: {TRANG}; đã ghi poc/BAO_CAO_DEM.md")
try: LOCK.unlink()
except Exception: pass

# PoC: giám sát chạy đêm (rất nhẹ). 5 phút một vòng, cho HAI tiến trình:
#   (1) runner PoC poc/chay_dem.py — hoàn tất khi có poc/trang_thai/runner.hoan_tat;
#   (2) nhúng Hà Nội src/w4/hn_nhung_cv.py — hoàn tất khi có cache/w4/hn/vec_che.npy và log có dòng "] Xong (" sau dòng mở đầu cuối cùng.
# Không còn chạy mà chưa hoàn tất → khởi động lại đúng lệnh bằng C:\Users\ADMIN\miniconda3\python.exe. Không bao giờ hai bản:
#   kiểm tiến trình theo dòng lệnh (psutil) + file khóa. KHÔNG đụng tiến trình đang chạy.
# Giữ máy không ngủ (SetThreadExecutionState) suốt lúc còn việc; cả hai xong thì tự thoát.
# Ghi poc/trang_thai/TRANG_THAI.md mỗi vòng. Chạy:
#   pythonw poc/giam_sat.py                       (chạy thật, tách khỏi phiên; xem docs/app/CHAY_DEM.md)
#   python  poc/giam_sat.py --mot-vong --thu      (thử 1 vòng, KHÔNG khởi động gì, không giữ khóa)
import os, sys, time, json, subprocess, ctypes, traceback
from pathlib import Path
POC = Path(__file__).resolve().parent; ROOT = POC.parent; TT = POC / "trang_thai"; TT.mkdir(exist_ok=True)
os.chdir(ROOT)
PY = r"C:\Users\ADMIN\miniconda3\python.exe"
MOT_VONG, THU = "--mot-vong" in sys.argv, "--thu" in sys.argv
CHU_KY = 300; MAX_KD_LAI = 6                                   # tối đa 6 lần khởi động lại mỗi tiến trình (tránh vòng chết)
LOGF = open(TT / "log_giam_sat.txt", "a", encoding="utf-8")
def log(*a):
    s = f"[{time.strftime('%m-%d %H:%M:%S')}] " + ("(thử) " if THU else "") + " ".join(str(x) for x in a)
    print(s, file=LOGF, flush=True)
    try: print(s, flush=True)
    except Exception: pass
import psutil

def ram():
    return psutil.virtual_memory().available / 2**30

DEM_F = TT / "dem_giam_sat.json"
def dem(k, them=1):
    d = json.loads(DEM_F.read_text(encoding="utf-8")) if DEM_F.exists() else {}
    d[k] = d.get(k, 0) + them; DEM_F.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); return d[k]
def doc_dem():
    return json.loads(DEM_F.read_text(encoding="utf-8")) if DEM_F.exists() else {}

def tim(chuoi):
    """PID các tiến trình python đang chạy có `chuoi` trong dòng lệnh."""
    o = []
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if (p.info["name"] or "").lower().startswith("python") and any(chuoi in str(x) for x in (p.info["cmdline"] or [])): o.append(p.info["pid"])
        except Exception: pass
    return o

HN_LOG = ROOT / "results/w4/hn/log_hn_nhung_cv.txt"
def hn_xong():
    if not (ROOT / "cache/w4/hn/vec_che.npy").exists() or not HN_LOG.exists(): return False
    t = HN_LOG.read_text(encoding="utf-8", errors="replace"); i = t.rfind("=====")
    return "] Xong (" in t[i:]
def hn_tien_do():
    if not HN_LOG.exists(): return "chưa có log"
    dong = [x for x in HN_LOG.read_text(encoding="utf-8", errors="replace").splitlines() if x.strip()]
    return dong[-1] if dong else "log trống"

TIEN_TRINH = {
    "runner": dict(chuoi="chay_dem.py", lenh=[PY, "poc/chay_dem.py"], out=TT / "runner_stdout.txt", xong=lambda: (TT / "runner.hoan_tat").exists(),
                   khoa=TT / "runner.lock", dem="khoi_dong_lai_runner"),
    "hn": dict(chuoi="hn_nhung_cv.py", lenh=[PY, "src/w4/hn_nhung_cv.py"], out=ROOT / "cache/w4/hn_nhung_cv.out", xong=hn_xong,
               khoa=TT / "hn.lock", dem="khoi_dong_lai_hn"),
}
FLAGS = 0x08000000 | 0x00000200                                # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP

def khoi_dong(ten, T):
    if THU:
        log(f"{ten}: SẼ khởi động lại (chế độ thử: không làm)"); return None
    if doc_dem().get(T["dem"], 0) >= MAX_KD_LAI:
        log(f"{ten}: đã khởi động lại {MAX_KD_LAI} lần; KHÔNG khởi động nữa (cần người xem)"); return None
    env = dict(os.environ, PYTHONIOENCODING="utf-8", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
    p = subprocess.Popen(T["lenh"], cwd=str(ROOT), stdout=open(T["out"], "a", encoding="utf-8"), stderr=subprocess.STDOUT, env=env,
                         creationflags=FLAGS, close_fds=True)
    T["khoa"].write_text(str(p.pid)); n = dem(T["dem"])
    log(f"{ten}: đã khởi động lại (PID {p.pid}; lần {n}): {' '.join(T['lenh'])}"); return p.pid

def vong(k):
    tt = {}
    for ten, T in TIEN_TRINH.items():
        pids = tim(T["chuoi"])
        if len(pids) > 1: log(f"CẢNH BÁO {ten}: {len(pids)} bản đang chạy {pids} (không tự dừng bản nào)")
        if pids:
            if ten == "hn" and not THU: T["khoa"].write_text(str(pids[0]))
            tt[ten] = f"đang chạy (PID {', '.join(map(str, pids))})"
        elif T["xong"]():
            tt[ten] = "đã hoàn tất"
        else:
            pid = khoi_dong(ten, T); tt[ten] = f"không chạy, chưa hoàn tất → {'khởi động lại PID ' + str(pid) if pid else 'không khởi động'}"
    return tt

def duoi(f, n):
    if not f.exists(): return []
    return [x for x in f.read_text(encoding="utf-8", errors="replace").splitlines() if x.strip()][-n:]

def ghi_trang_thai(k, tt):
    D, G = (json.loads((TT / "dem.json").read_text(encoding="utf-8")) if (TT / "dem.json").exists() else {}), doc_dem()
    buoc = sorted(p.stem for p in TT.glob("*.xong")); loi = sorted(p.stem for p in TT.glob("*.loi"))
    gd = (TT / "giao_dien.md").read_text(encoding="utf-8") if (TT / "giao_dien.md").exists() else "(chưa có)"
    md = [f"# Trạng thái chạy đêm PoC\n", f"Cập nhật: **{time.strftime('%Y-%m-%d %H:%M:%S')}** (giám sát PID {os.getpid()}, vòng {k}{', THỬ' if THU else ''}). RAM trống: **{ram():.2f} GB**.\n",
          "## Tiến trình\n", f"- Runner PoC (`poc/chay_dem.py`): {tt['runner']}", f"- Nhúng Hà Nội (`src/w4/hn_nhung_cv.py`): {tt['hn']}; tiến độ: `{hn_tien_do()}`\n",
          "## Runner\n", f"- Bước/lô đã xong: {', '.join(buoc) if buoc else '(chưa)'}", f"- Bước lỗi: {', '.join(loi) if loi else 'không'}",
          f"- Nghỉ vì thiếu RAM: {D.get('nghi_ram', 0)} lần ({D.get('nghi_ram_giay', 0) / 60:.0f} phút); thử lại vì lỗi: {D.get('thu_lai', 0)}; runner khởi động: {D.get('khoi_dong_runner', 0)} lần",
          f"- Giám sát khởi động (kể cả lần đầu): runner {G.get('khoi_dong_lai_runner', 0)}, nhúng Hà Nội {G.get('khoi_dong_lai_hn', 0)}\n",
          "Nhật ký runner (8 dòng cuối):\n", "```"] + duoi(TT / "log_chay_dem.txt", 8) + ["```\n", "## Giao diện (dữ liệu giả)\n", gd, "\n## Sự kiện giám sát (10 dòng cuối)\n", "```"] + duoi(TT / "log_giam_sat.txt", 10) + ["```"]
    (TT / "TRANG_THAI.md").write_text("\n".join(md) + "\n", encoding="utf-8")

# ---------- khóa của chính giám sát ----------
GLOCK = TT / "giam_sat.lock"
if not THU:
    if GLOCK.exists():
        try: cu = int(GLOCK.read_text().strip())
        except Exception: cu = -1
        try: song = psutil.Process(cu).is_running() and any("giam_sat.py" in str(x) for x in psutil.Process(cu).cmdline())
        except Exception: song = False
        if song and cu != os.getpid():
            log(f"Đã có giám sát đang chạy (PID {cu}); thoát."); sys.exit(0)
    GLOCK.write_text(str(os.getpid()))
log(f"===== giám sát khởi động, PID {os.getpid()} =====")
ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
if not THU: ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
k = 0
try:
    while True:
        k += 1
        try:
            tt = vong(k); ghi_trang_thai(k, tt); log(f"vòng {k}: runner {tt['runner']}; hn {tt['hn']}; RAM trống {ram():.2f} GB")
            if all(T["xong"]() for T in TIEN_TRINH.values()) and not any(tim(T["chuoi"]) for T in TIEN_TRINH.values()):
                log("Cả hai tiến trình đã hoàn tất; giám sát thoát."); ghi_trang_thai(k, tt); break
        except Exception:
            log("LỖI vòng giám sát:\n" + traceback.format_exc())
        if MOT_VONG: break
        time.sleep(CHU_KY)
finally:
    if not THU:
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
        try:
            if GLOCK.read_text().strip() == str(os.getpid()): GLOCK.unlink()
        except Exception: pass

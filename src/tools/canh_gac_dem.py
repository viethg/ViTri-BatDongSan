"""Canh gác chạy đêm (điều phối, 05/12/2026, điểm 446).

Mỗi 15 phút quét results/geo/*_trang_thai.json. Một việc được canh khi file trạng thái có:
  "tong": "dang_chay" | "xong" | "dung_han"   (dung_han = cố ý dừng, không khởi động lại)
  "pid": số tiến trình đang chạy
  "lenh_chay_lai": ["src/geo/....py", "--tham-so", ...]   (đối số cho python, chạy từ thư mục gốc)
Nếu tong == "dang_chay" mà pid không còn sống → khởi động lại bằng lenh_chay_lai (tách khỏi cửa sổ),
tối đa 6 lần mỗi việc, cách nhau ít nhất 20 phút. Không khởi động lại khi RAM trống < 1,5 GB (chờ vòng sau).
Ghi nhật ký: results/geo/canh_gac_log.txt. Tự dừng lúc 14:00 (06/12: đổi từ 10:00, điểm 456) hoặc khi mọi việc xong.
Không đọc dữ liệu, không gọi mạng.
"""
import glob, json, os, subprocess, sys, time, datetime as dt

import psutil

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = r"C:\Users\ADMIN\miniconda3\python.exe"
LOG = os.path.join(GOC, "results", "geo", "canh_gac_log.txt")
SO_LAN_TOI_DA, CACH_PHUT, CHU_KY_GIAY, RAM_TOI_THIEU_GB = 6, 20, 900, 1.5
dem_lai, lan_cuoi = {}, {}


def ghi(m):
    s = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {m}"
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")


def song(pid):
    try:
        p = psutil.Process(int(pid))
        return p.is_running() and p.status() != psutil.STATUS_ZOMBIE
    except Exception:
        return False


def vong():
    vm = psutil.virtual_memory(); du = psutil.disk_usage(GOC)
    ram_gb, dia_gb = vm.available / 2**30, du.free / 2**30
    ghi(f"vòng quét: RAM trống {ram_gb:.1f} GB, đĩa trống {dia_gb:.1f} GB")
    if dia_gb < 2:
        ghi("CẢNH BÁO: đĩa trống < 2 GB")
    con_viec = False
    for f in sorted(glob.glob(os.path.join(GOC, "results", "geo", "*_trang_thai.json"))):
        ten = os.path.basename(f)
        try:
            tt = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            ghi(f"{ten}: không đọc được ({e.__class__.__name__}), bỏ qua vòng này"); con_viec = True; continue
        tong, pid, lenh = tt.get("tong"), tt.get("pid"), tt.get("lenh_chay_lai")
        if tong != "dang_chay":
            ghi(f"{ten}: tong={tong} → không canh"); continue
        con_viec = True
        if pid and song(pid):
            ghi(f"{ten}: pid {pid} đang sống"); continue
        if not lenh:
            ghi(f"{ten}: tiến trình chết nhưng thiếu lenh_chay_lai → không tự chạy lại được"); continue
        n = dem_lai.get(ten, 0)
        if n >= SO_LAN_TOI_DA:
            ghi(f"{ten}: đã khởi động lại {n} lần, ngừng thử"); continue
        if time.time() - lan_cuoi.get(ten, 0) < CACH_PHUT * 60:
            ghi(f"{ten}: chờ đủ {CACH_PHUT} phút từ lần trước"); continue
        if ram_gb < RAM_TOI_THIEU_GB:
            ghi(f"{ten}: RAM trống thấp, hoãn khởi động lại"); continue
        co = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS | subprocess.CREATE_NO_WINDOW
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        p = subprocess.Popen([PY] + list(lenh), cwd=GOC, env=env, creationflags=co,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dem_lai[ten] = n + 1; lan_cuoi[ten] = time.time()
        ghi(f"{ten}: pid {pid} đã chết → KHỞI ĐỘNG LẠI lần {n + 1}: pid mới {p.pid}, lệnh {lenh}")
    return con_viec


if __name__ == "__main__":
    ghi("=== bắt đầu canh gác ===")
    while True:
        try:
            con = vong()
        except Exception as e:
            ghi(f"lỗi vòng quét: {e!r}"); con = True
        if not con and len(sys.argv) < 2:
            ghi("không còn việc dang_chay → vẫn canh tiếp (việc có thể chưa đăng ký)")
        if dt.datetime.now().hour >= 14:
            ghi("=== 14:00, dừng canh gác ==="); break
        time.sleep(CHU_KY_GIAY)

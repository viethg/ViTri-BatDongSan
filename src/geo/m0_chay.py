# geo_m runner nền: m1_tinh cho dn → hcm → hn (mỗi thành phố một tiến trình con; tự bỏ qua (n, lần rút) đã có) → m2_tong_hop.
# Trạng thái: results/geo/m_trang_thai.json (tong: dang_chay | xong | dung_han, pid, lenh_chay_lai, từng bước).
# Chống chạy trùng: pid cũ còn sống và là m0_chay.py → thoát. Kiểm tương đương không khớp (m1 mã thoát 3) → dừng, tong = dung_han.
# Chạy (nền, tách khỏi phiên): Start-Process -WindowStyle Hidden C:\Users\ADMIN\miniconda3\python.exe src/geo/m0_chay.py (từ thư mục gốc)
import sys, os, json, time, subprocess, traceback
import psutil

PY = sys.executable
TT = "results/geo/m_trang_thai.json"
LOG = open("results/geo/m_log.txt", "a", encoding="utf-8")
def log(s):
    s = f"[m0 {time.strftime('%H:%M:%S')}] {s}"; print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
tt = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}
def ghi():
    with open(TT + ".tmp", "w", encoding="utf-8") as f: json.dump(tt, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)
def dat(k, **v):
    tt.setdefault("buoc", {})[k] = {**v, "luc": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi()

pc = tt.get("pid")
if pc and int(pc) != os.getpid() and psutil.pid_exists(int(pc)):
    try:
        if "m0_chay.py" in " ".join(psutil.Process(int(pc)).cmdline()):
            print(f"Runner khác (pid {pc}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
if tt.get("tong") == "dung_han":
    print("tong = dung_han (cố ý dừng) → không chạy lại."); sys.exit(0)
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["C:\\Users\\ADMIN\\miniconda3\\python.exe", "src/geo/m0_chay.py"],
          bat_dau=time.strftime("%Y-%m-%d %H:%M:%S"), buoc_loi=[]); ghi()
log(f"===== geo_m runner bắt đầu, pid {os.getpid()} =====")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def buoc(k, args, lan=1):
    ma = None
    for l in range(lan):
        while psutil.virtual_memory().available / 1e9 < 1.5:
            log(f"{k}: RAM trống < 1,5 GB → chờ 5 phút"); time.sleep(300)
        ts = time.time(); dat(k, trang_thai="dang_chay", lan=l + 1)
        try:
            with open(f"results/geo/m_chay_{k}.out", "a", encoding="utf-8") as f:
                r = subprocess.run([PY] + args, stdout=f, stderr=subprocess.STDOUT, env=ENV)
            ma = r.returncode
        except Exception:
            ma = -1; log(f"{k}: ngoại lệ\n{traceback.format_exc()}")
        tt_b = {0: "xong", 3: "khong_khop"}.get(ma, "loi")
        log(f"{k}: {tt_b} (mã {ma}) sau {time.time() - ts:.0f} s (lần {l + 1})")
        dat(k, trang_thai=tt_b, ma=ma, giay=round(time.time() - ts), lan=l + 1)
        if ma in (0, 3):
            return ma
    return ma


dung = False
for tp in ("dn", "hcm", "hn"):
    ma = buoc(f"m1_{tp}", ["src/geo/m1_tinh.py", "--tp", tp], lan=2)
    if ma == 3:
        dung = True; log(f"{tp}: kiểm tương đương với geo_k KHÔNG khớp → dừng (xem results/geo/m_kiem_{tp}.csv)"); break
if dung:
    tt.update(tong="dung_han", ly_do="kiểm tương đương với geo_k không khớp", ket_thuc=time.strftime("%Y-%m-%d %H:%M:%S")); ghi()
    log("===== geo_m runner dừng (dung_han) ====="); sys.exit(0)
buoc("m2_tong_hop", ["src/geo/m2_tong_hop.py"])
loi = [k for k, v in tt.get("buoc", {}).items() if v.get("trang_thai") == "loi"]
tt.update(tong="xong", buoc_loi=loi, ket_thuc=time.strftime("%Y-%m-%d %H:%M:%S")); ghi()
log(f"===== geo_m runner kết thúc; bước lỗi: {loi if loi else 'không có'} =====")

# geo_w runner nền: B (hướng) → A (tải DEM, địa hình; thêm vùng nước lũ UNOSAT, hạn 20 phút) → E, C (chỉ khi trước 05:30) → tổng hợp.
# Bỏ qua bước đã có đầu ra; ghi results/geo/w_trang_thai.json sau mỗi bước (tong, pid, lenh_chay_lai) như r0_chay.py. Bước lỗi thì ghi lại, làm bước tiếp.
# Chạy: Start-Process python src/geo/w0_chay.py   (chạy lại được bất cứ lúc nào)
import sys, os, json, time, subprocess
import psutil
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(GOC)
sys.path.insert(0, "src/geo")
from q_lib import Log, ram_cho
PY = sys.executable
TT = "results/geo/w_trang_thai.json"
log = Log("results/geo/w_chay_log.txt")
tt = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}
HAN_EC = "05:30"


def ghi():
    with open(TT + ".tmp", "w", encoding="utf-8") as f:
        json.dump(tt, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)


pid_cu = tt.get("pid")
if pid_cu and int(pid_cu) != os.getpid() and psutil.pid_exists(int(pid_cu)):
    try:
        if "w0_chay.py" in " ".join(psutil.Process(int(pid_cu)).cmdline()):
            print(f"Runner khác (pid {pid_cu}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/w0_chay.py"])
ghi()
log(f"\n===== runner geo_w bắt đầu {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8", "OMP_NUM_THREADS": "3", "MKL_NUM_THREADS": "3", "OPENBLAS_NUM_THREADS": "3"}


def dang_chay(ten):
    for p in psutil.process_iter(["cmdline"]):
        try:
            if p.pid != os.getpid() and any(ten in (c or "") for c in (p.info["cmdline"] or [])):
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False


def buoc(ten, lenh, xong_khi=None, han_giay=None):
    if xong_khi is not None and xong_khi():
        log(f"{ten}: đã có đầu ra, bỏ qua"); tt[ten] = {"trang_thai": "bo_qua_da_co"}; ghi(); return
    while dang_chay(lenh[0].split("/")[-1]):
        log(f"{ten}: tiến trình khác đang chạy cùng script → chờ 1 phút"); time.sleep(60)
        if xong_khi is not None and xong_khi():
            log(f"{ten}: đã xong (tiến trình khác)"); tt[ten] = {"trang_thai": "xong_noi_khac"}; ghi(); return
    ram_cho(log)
    ts = time.time()
    tt[ten] = {"trang_thai": "dang_chay", "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi()
    with open(f"results/geo/w_chay_{ten}.out", "a", encoding="utf-8") as f:
        try:
            r = subprocess.run([PY] + lenh, stdout=f, stderr=subprocess.STDOUT, env=ENV, timeout=han_giay)
            ma, kq = r.returncode, ("xong" if r.returncode == 0 else "loi")
        except subprocess.TimeoutExpired:
            ma, kq = None, "qua_han_bo_qua"
    tt[ten] = {"trang_thai": kq, "ma_thoat": ma, "giay": round(time.time() - ts), "luc": time.strftime("%Y-%m-%d %H:%M:%S")}
    ghi(); log(f"{ten}: {tt[ten]}")


co = lambda *fs: (lambda: all(os.path.exists(f) for f in fs))
dem_xong = lambda: os.path.exists("data/external/geo_w/dem/nguon.json") and json.load(open("data/external/geo_w/dem/nguon.json", encoding="utf-8")).get("xong") is True
buoc("w1_huong", ["src/geo/w1_huong.py"], co("results/geo/w_B.csv", "results/geo/w_b_tom_tat.json"))
buoc("w9_sau_B", ["src/geo/w9_tong_hop.py"])
buoc("w2a_tai_dem", ["src/geo/w2a_tai_dem.py"], dem_xong)
buoc("w2_dia_hinh", ["src/geo/w2_dia_hinh.py"], co("results/geo/w_A.csv"))
buoc("w9_sau_A", ["src/geo/w9_tong_hop.py"])
buoc("w2b_ngap", ["src/geo/w2b_ngap.py"], co("results/geo/w_A2.csv"), han_giay=20 * 60)
if time.strftime("%H:%M") < HAN_EC or os.path.exists("results/geo/w_E.csv"):
    buoc("w3_dien", ["src/geo/w3_dien.py"], co("results/geo/w_E.csv"))
else:
    tt["w3_dien"] = {"trang_thai": "bo_qua_qua_gio", "luc": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi(); log(f"w3_dien: đã quá {HAN_EC} → bỏ")
if time.strftime("%H:%M") < HAN_EC or os.path.exists("results/geo/w_C.csv"):
    buoc("w4_metro", ["src/geo/w4_metro.py"], co("results/geo/w_C.csv"))
else:
    tt["w4_metro"] = {"trang_thai": "bo_qua_qua_gio", "luc": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi(); log(f"w4_metro: đã quá {HAN_EC} → bỏ")
buoc("w2c_dia_hinh_kiem", ["src/geo/w2c_dia_hinh_kiem.py"], co("results/geo/w_A3.csv"))     # thêm 00:50: kiểm thêm số chính A (tham khảo)
buoc("w9_tong_hop", ["src/geo/w9_tong_hop.py"])
loi = [k for k, v in tt.items() if isinstance(v, dict) and v.get("trang_thai") in ("loi", "qua_han_bo_qua")]
tt["tong"] = "xong"; tt["buoc_loi"] = loi; ghi()
log(f"===== runner geo_w kết thúc {time.strftime('%Y-%m-%d %H:%M:%S')}; bước lỗi: {loi or 'không'} =====")

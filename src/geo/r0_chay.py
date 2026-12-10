# geo_r runner nền: chạy lần lượt R3 → R1 → R2, bỏ qua bước đã có đầu ra; ghi results/geo/r_trang_thai.json (tong, pid, lenh_chay_lai)
# để canh gác (src/geo/q_canh_gac.py quét mọi results/geo/*_trang_thai.json) khởi động lại khi chết. Chép từ q0_chay.py (không sửa file đó).
# Chạy: Start-Process python src/geo/r0_chay.py
import sys, os, json, time, subprocess, glob
import sys, os, json, time, subprocess, glob
import psutil
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(GOC)
sys.path.insert(0, "src/geo")
from q_lib import Log, ram_cho
PY = sys.executable
TT = "results/geo/r_trang_thai.json"
log = Log("results/geo/r_chay_log.txt")
tt = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}


def ghi():
    with open(TT + ".tmp", "w", encoding="utf-8") as f:
        json.dump(tt, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)


pid_cu = tt.get("pid")
if pid_cu and int(pid_cu) != os.getpid() and psutil.pid_exists(int(pid_cu)):
    try:
        if "r0_chay.py" in " ".join(psutil.Process(int(pid_cu)).cmdline()):
            print(f"Runner khác (pid {pid_cu}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/r0_chay.py"])
ghi()
log(f"\n===== runner geo_r bắt đầu {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def dang_chay(ten):
    for p in psutil.process_iter(["cmdline"]):
        try:
            if p.pid != os.getpid() and any(ten in (c or "") for c in (p.info["cmdline"] or [])):
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False


def buoc(ten, lenh, xong_khi):
    if xong_khi():
        log(f"{ten}: đã có đầu ra, bỏ qua"); tt[ten] = {"trang_thai": "bo_qua_da_co"}; ghi(); return
    while dang_chay(lenh[0].split("/")[-1]):
        log(f"{ten}: tiến trình khác đang chạy cùng script → chờ 2 phút"); time.sleep(120)
        if xong_khi():
            log(f"{ten}: đã xong (tiến trình khác)"); tt[ten] = {"trang_thai": "xong_noi_khac"}; ghi(); return
    ram_cho(log)
    ts = time.time()
    tt[ten] = {"trang_thai": "dang_chay", "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi()
    with open(f"results/geo/r_chay_{ten}.out", "a", encoding="utf-8") as f:
        r = subprocess.run([PY] + lenh, stdout=f, stderr=subprocess.STDOUT, env=ENV)
    tt[ten] = {"trang_thai": "xong" if r.returncode == 0 else "loi", "ma_thoat": r.returncode, "giay": round(time.time() - ts),
               "luc": time.strftime("%Y-%m-%d %H:%M:%S")}
    ghi(); log(f"{ten}: {tt[ten]}")


co = lambda *fs: (lambda: all(os.path.exists(f) for f in fs))
buoc("r3_on_dinh", ["src/geo/r3_on_dinh.py"], co("results/geo/r3_on_dinh.csv"))
buoc("r1_anh_huong", ["src/geo/r1_anh_huong.py"], co("results/geo/r1_anh_huong.csv", "figures/fig_geo_r_anh_huong.png"))
buoc("r2_nhieu", ["src/geo/r2_nhieu.py"], co("results/geo/r2_nhieu.csv", "figures/fig_geo_r_nhieu.png"))
loi = [k for k, v in tt.items() if isinstance(v, dict) and v.get("trang_thai") == "loi"]
tt["tong"] = "xong"; tt["buoc_loi"] = loi; ghi()
log(f"===== runner geo_r kết thúc {time.strftime('%Y-%m-%d %H:%M:%S')}; bước lỗi: {loi or 'không'} =====")

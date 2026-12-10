# geo_q runner nền: chạy lần lượt các bước, bỏ qua bước đã có đầu ra; ghi results/geo/q_trang_thai.json (tong, pid, lenh_chay_lai)
# để canh gác (src/geo/q_canh_gac.py → src/tools/canh_gac_dem.py) khởi động lại khi chết.
# Bước: q1_dac_trung → (nền) q2_dac_trung G D E A B C → q1_mo_hinh → q2_tang (hạn 09:00) → q3_cham (một lần) → q9_tong_hop.
# Chạy: Start-Process python src/geo/q0_chay.py
import sys, os, json, time, subprocess, glob
import psutil
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(GOC)
sys.path.insert(0, "src/geo")
from q_lib import Log, ram_cho
PY = sys.executable
TT = "results/geo/q_trang_thai.json"
log = Log("results/geo/q_chay_log.txt")
tt = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}


def ghi():
    with open(TT + ".tmp", "w", encoding="utf-8") as f:
        json.dump(tt, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)


pid_cu = tt.get("pid")
if pid_cu and int(pid_cu) != os.getpid() and psutil.pid_exists(int(pid_cu)):
    try:
        if "q0_chay.py" in " ".join(psutil.Process(int(pid_cu)).cmdline()):
            print(f"Runner khác (pid {pid_cu}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/q0_chay.py"])
ghi()
log(f"\n===== runner geo_q bắt đầu {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")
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
    with open(f"results/geo/q_chay_{ten}.out", "a", encoding="utf-8") as f:
        r = subprocess.run([PY] + lenh, stdout=f, stderr=subprocess.STDOUT, env=ENV)
    tt[ten] = {"trang_thai": "xong" if r.returncode == 0 else "loi", "ma_thoat": r.returncode, "giay": round(time.time() - ts),
               "luc": time.strftime("%Y-%m-%d %H:%M:%S")}
    ghi(); log(f"{ten}: {tt[ten]}")


co = lambda *fs: (lambda: all(os.path.exists(f) for f in fs))
buoc("q1_dac_trung", ["src/geo/q1_dac_trung.py"], co(*[f"data/interim/geo_q/q1_osm_{k}.parquet" for k in ["E", "U", "EX"]]))
NH = "G D E A B C".split()
if not all(os.path.exists(f"results/geo/q2_dt_{n}.json") for n in NH) and not dang_chay("q2_dac_trung.py"):
    con = [n for n in NH if not os.path.exists(f"results/geo/q2_dt_{n}.json")]
    subprocess.Popen([PY, "src/geo/q2_dac_trung.py"] + con, stdout=open("results/geo/q2_dt_chay.out", "a", encoding="utf-8"),
                     stderr=subprocess.STDOUT, env=ENV)
    log(f"q2_dac_trung: khởi động nền cho nhóm {con}")
buoc("q1_mo_hinh", ["src/geo/q1_mo_hinh.py"], co("results/geo/q1_hieu.csv"))
buoc("q2_tang", ["src/geo/q2_tang.py"], co("results/geo/q_epp.json", "results/geo/q_khai_pha.csv"))
buoc("q3_cham", ["src/geo/q3_cham.py"], co("results/geo/q3_da_cham.txt"))
buoc("q9_tong_hop", ["src/geo/q9_tong_hop.py"], co("results/geo/q_bang.csv", "figures/fig_geo_q_pipeline.png"))
loi = [k for k, v in tt.items() if isinstance(v, dict) and v.get("trang_thai") == "loi"]
tt["tong"] = "xong"; tt["buoc_loi"] = loi; ghi()
log(f"===== runner geo_q kết thúc {time.strftime('%Y-%m-%d %H:%M:%S')}; bước lỗi: {loi or 'không'} =====")

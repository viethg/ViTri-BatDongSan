# geo_t runner nền: T0a chọn ô → T0b tải (tiến trình con, không cần khóa) → T0c lọc từng ô → T1a đường gần tin → T1 đặc trưng từng vùng
# → T2 đánh giá (a), (b) → T9 chấm chung một lần (chờ điều kiện) → T8 tổng hợp.
# Ghi results/geo/t_trang_thai.json (tong, pid, lenh_chay_lai) để canh gác (src/geo/q_canh_gac.py) khởi động lại khi chết.
# Bước nào đã có đầu ra thì bỏ qua. Script của bước chưa viết xong (chưa có cờ trong results/geo/t_san_sang.json) → chờ.
# Bước lỗi → thử lại tối đa 4 lần, cách 3 phút (script được đọc lại mỗi lần nên sửa xong là chạy tiếp).
# Chạy: Start-Process python src/geo/t0_chay.py
import sys, os, json, time, subprocess, datetime as dt
import psutil
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(GOC)
sys.path.insert(0, "src/geo")
import pandas as pd
import t_lib as T
PY = sys.executable
TT = "results/geo/t_trang_thai.json"; SS = "results/geo/t_san_sang.json"
HAN_CUNG = dt.datetime(2026, 12, 7, 11, 30)          # quá giờ này runner tự kết thúc (canh gác dừng 12:00)
log = T.Log("results/geo/t_chay_log.txt")
tt = T.doc_json(TT)
ghi = lambda: T.ghi_json(tt, TT)

pid_cu = tt.get("pid")
if pid_cu and int(pid_cu) != os.getpid() and psutil.pid_exists(int(pid_cu)):
    try:
        if "t0_chay.py" in " ".join(psutil.Process(int(pid_cu)).cmdline()):
            print(f"Runner khác (pid {pid_cu}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/t0_chay.py"]); ghi()
log(f"\n===== runner geo_t bắt đầu {time.strftime('%Y-%m-%d %H:%M:%S')} (pid {os.getpid()}) =====")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def dang_chay(*tu):
    for p in psutil.process_iter(["cmdline"]):
        try:
            c = " ".join(p.info["cmdline"] or [])
            if p.pid != os.getpid() and all(t in c for t in tu):
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False


def cho(dk, mo_ta, giay=60):
    n = 0
    while not dk():
        if dt.datetime.now() >= HAN_CUNG:
            log(f"quá hạn cứng {HAN_CUNG:%H:%M} khi chờ: {mo_ta}"); return False
        if n % 10 == 0:
            log(f"chờ: {mo_ta} ({time.strftime('%H:%M')})")
        n += 1; time.sleep(giay)
    return True


def buoc(ten, lenh, xong_khi, co=None):
    if xong_khi():
        log(f"{ten}: đã có đầu ra, bỏ qua"); tt[ten] = {"trang_thai": "bo_qua_da_co"}; ghi(); return True
    if co and not cho(lambda: T.doc_json(SS).get(co), f"script của bước {ten} sẵn sàng (cờ {co})"):
        tt[ten] = {"trang_thai": "chua_kip"}; ghi(); return False
    for lan in range(1, 5):
        while dang_chay(*lenh):
            log(f"{ten}: tiến trình khác đang chạy cùng lệnh → chờ 2 phút"); time.sleep(120)
        if xong_khi():
            break
        ts = time.time()
        tt[ten] = {"trang_thai": "dang_chay", "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S"), "lan": lan}; ghi()
        with open(f"results/geo/t_chay_{ten}.out", "a", encoding="utf-8") as f:
            r = subprocess.run([PY] + lenh, stdout=f, stderr=subprocess.STDOUT, env=ENV)
        ok = r.returncode == 0 and xong_khi()
        tt[ten] = {"trang_thai": "xong" if ok else "loi", "ma_thoat": r.returncode, "giay": round(time.time() - ts), "lan": lan,
                   "luc": time.strftime("%Y-%m-%d %H:%M:%S")}
        ghi(); log(f"{ten}: {tt[ten]}")
        if ok:
            return True
        if dt.datetime.now() >= HAN_CUNG:
            break
        time.sleep(180)
    return xong_khi()


co = lambda *fs: (lambda: all(os.path.exists(f) for f in fs))
buoc("t0a_o", ["src/geo/t0a_o.py"], co("results/geo/t_o.csv"))
O = pd.read_csv("results/geo/t_o.csv", dtype={"o": str})
ds = list(O[O.tai].sort_values("gb").o)
log(f"Ô tải: {ds} ({O.gb[O.tai].sum():.2f} GB)")


def tai_nen():
    if all(T.tim_file(o) or os.path.exists(f"{T.GOC_T}ob_{o}.parquet") for o in ds) or dang_chay("t0b_tai.py"):
        return
    subprocess.Popen([PY, "src/geo/t0b_tai.py"], stdout=open("results/geo/t_tai_chay.out", "a", encoding="utf-8"), stderr=subprocess.STDOUT,
                     env=ENV, creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
    log("t0b_tai: khởi động tải nền")


for o in ds:
    dich = f"{T.GOC_T}ob_{o}.parquet"
    if not os.path.exists(dich):
        def co_file(o=o):
            tai_nen()
            if os.path.exists("results/geo/t0_tai.csv"):
                b_ = pd.read_csv("results/geo/t0_tai.csv", dtype={"o": str})
                if (b_.o == o).any() and str(b_[b_.o == o].trang_thai.iloc[0]).startswith(("CHẶN", "loi_tai")):
                    return "chan"
            return bool(T.tim_file(o))
        if not cho(lambda: co_file() is not False, f"tải xong ô {o}"):
            continue
        if co_file() == "chan":
            log(f"ô {o}: bị chặn khi tải (xem t0_tai.csv) → bỏ, làm tiếp ô khác"); tt[f"t0c_loc_{o}"] = {"trang_thai": "chan_het_dia"}; ghi(); continue
    buoc(f"t0c_loc_{o}", ["src/geo/t0c_loc.py", o], co(dich))
buoc("t1a_duong", ["src/geo/t1a_duong.py"], co(T.GOC_T + "duong_gan.parquet"), co="t1")
buoc("t1_dac_trung", ["src/geo/t1_dac_trung.py"], co(T.GOC_T + "t1_dt.parquet"), co="t1")
buoc("t2_danh_gia", ["src/geo/t2_danh_gia.py"], co("results/geo/t_bang.csv"), co="t2")
buoc("t9_cham", ["src/geo/t9_cham.py"], co("results/geo/t9_ket_luan.json"), co="t9")
buoc("t8_tong_hop", ["src/geo/t8_tong_hop.py"], co("results/geo/t8_xong.txt"), co="t8")
loi = [k for k, v in tt.items() if isinstance(v, dict) and v.get("trang_thai") in ("loi", "chua_kip")]
tt["tong"] = "xong"; tt["buoc_loi"] = loi; ghi()
log(f"===== runner geo_t kết thúc {time.strftime('%Y-%m-%d %H:%M:%S')}; bước lỗi/chưa kịp: {loi or 'không'} =====")

# geo_s runner nền: S3 → S1 → S2 (mỗi kỹ thuật: s42, s43, loro), rồi tổng hợp. Bỏ qua bước đã có đầu ra (s_cham.py tự bỏ qua từng fold đã có).
# Ghi results/geo/s_trang_thai.json (tong, pid, lenh_chay_lai) cho canh gác. Script của bước chưa có (đang viết) → chờ, kiểm lại mỗi 2 phút.
# Hạn 08:30: bước chưa xong bị bỏ; tổng hợp ghi kỹ thuật chưa xong (a) và (b) là "loại (chưa kịp)"; đặt tong = xong.
# Chạy: Start-Process python src/geo/s0_chay.py
import sys, os, json, time, subprocess, datetime as dt
import psutil
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(GOC)
PY = sys.executable
TT = "results/geo/s_trang_thai.json"
HAN = dt.datetime(2026, 12, 7, 8, 30)
LOG = open("results/geo/s_chay_log.txt", "a", encoding="utf-8")
tt = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}


def log(m):
    m = f"{time.strftime('%H:%M:%S')} {m}"; print(m, flush=True); LOG.write(m + "\n"); LOG.flush()


def ghi():
    with open(TT + ".tmp", "w", encoding="utf-8") as f:
        json.dump(tt, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)


pid_cu = tt.get("pid")
if pid_cu and int(pid_cu) != os.getpid() and psutil.pid_exists(int(pid_cu)):
    try:
        if "s0_chay.py" in " ".join(psutil.Process(int(pid_cu)).cmdline()):
            print(f"Runner khác (pid {pid_cu}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/s0_chay.py"])
ghi()
log(f"===== runner geo_s bắt đầu (pid {os.getpid()}) =====")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def buoc(ten, lenh, xong_file=None):
    if xong_file and os.path.exists(xong_file):
        tt[ten] = {"trang_thai": "bo_qua_da_co"}; ghi(); return
    if tt.get(ten, {}).get("trang_thai") == "xong":
        return
    while not os.path.exists(lenh[0]):
        if dt.datetime.now() >= HAN:
            tt[ten] = {"trang_thai": "chua_kip"}; ghi(); return
        tt[ten] = {"trang_thai": "cho_script"}; ghi(); time.sleep(120)
    if dt.datetime.now() >= HAN:
        tt[ten] = {"trang_thai": "chua_kip"}; ghi(); log(f"{ten}: hết hạn"); return
    ts = time.time()
    tt[ten] = {"trang_thai": "dang_chay", "bat_dau": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi()
    log(f"{ten}: bắt đầu")
    with open(f"results/geo/s_chay_{ten}.out", "a", encoding="utf-8") as f:
        r = subprocess.run([PY] + lenh, stdout=f, stderr=subprocess.STDOUT, env=ENV)
    tt[ten] = {"trang_thai": {0: "xong", 3: "chua_kip"}.get(r.returncode, "loi"), "ma_thoat": r.returncode,
               "giay": round(time.time() - ts), "luc": time.strftime("%Y-%m-%d %H:%M:%S")}
    ghi(); log(f"{ten}: {tt[ten]}")


for kt in ["S3", "S1"]:
    for cd in ["s42", "s43", "loro"]:
        buoc(f"{kt}_{cd}", ["src/geo/s_cham.py", kt, cd])
buoc("S2_bieu_dien", ["src/geo/s2_bieu_dien.py"], "data/interim/geo_s/s2_emb.parquet")
if os.path.exists("data/interim/geo_s/s2_emb.parquet"):
    for cd in ["s42", "s43", "loro"]:
        buoc(f"S2_{cd}", ["src/geo/s_cham.py", "S2", cd])
HAN = dt.datetime(2026, 12, 7, 9, 30)          # tổng hợp vẫn chạy sau 08:30 (chỉ đọc dự đoán đã có, ghi kết luận)
buoc("tong_hop", ["src/geo/s9_tong_hop.py"])
loi = [k for k, v in tt.items() if isinstance(v, dict) and v.get("trang_thai") in ("loi", "chua_kip")]
tt["tong"] = "xong"; tt["buoc_loi_hoac_chua_kip"] = loi; ghi()
log(f"===== runner geo_s kết thúc; bước lỗi/chưa kịp: {loi or 'không'} =====")

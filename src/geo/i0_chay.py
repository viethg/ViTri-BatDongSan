# geo_i runner nền: i1 dữ liệu chung → i2 mô hình (12 ô: 3 hướng × 4 bậc) → i3 tổng hợp (bảng, hiệu, hình).
# Trạng thái: results/geo/i_trang_thai.json (tong, pid, lenh_chay_lai, từng bước). Chống chạy trùng: pid cũ còn sống và là i0_chay.py → thoát.
# Mỗi bước là tiến trình con; i2 tự bỏ qua ô đã có; bước mô hình lỗi → chạy lại một lần.
# Chạy: python src/geo/i0_chay.py   (khởi chạy nền: Start-Process, xem docs/geo/NHAT_KY_geo_i.md)
import sys, os, json, time, subprocess, traceback
import psutil

PY = sys.executable
TT = "results/geo/i_trang_thai.json"
LOG = open("results/geo/i_log.txt", "a", encoding="utf-8")
def log(s):
    s = f"[i0 {time.strftime('%H:%M:%S')}] {s}"; print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
tt = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}
def ghi():
    with open(TT + ".tmp", "w", encoding="utf-8") as f: json.dump(tt, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)
def dat(k, **v):
    tt.setdefault("buoc", {})[k] = {**v, "luc": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi()

pc = tt.get("pid")
if pc and int(pc) != os.getpid() and psutil.pid_exists(int(pc)):
    try:
        if "i0_chay.py" in " ".join(psutil.Process(int(pc)).cmdline()):
            print(f"Runner khác (pid {pc}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/i0_chay.py"], bat_dau=time.strftime("%Y-%m-%d %H:%M:%S"), buoc_loi=[]); ghi()
log(f"===== geo_i runner bắt đầu, pid {os.getpid()} =====")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def buoc(k, args, xong_neu=None, lan=1):
    if xong_neu and all(os.path.exists(f) for f in xong_neu):
        log(f"{k}: đã có, bỏ qua"); dat(k, trang_thai="bo_qua_da_co"); return True
    for l in range(lan):
        while psutil.virtual_memory().available / 1e9 < 1.5:
            log(f"{k}: RAM trống < 1,5 GB → chờ 5 phút"); time.sleep(300)
        ts = time.time(); dat(k, trang_thai="dang_chay", lan=l + 1)
        r = None
        try:
            with open(f"results/geo/i_chay_{k}.out", "a", encoding="utf-8") as f:
                r = subprocess.run([PY] + args, stdout=f, stderr=subprocess.STDOUT, env=ENV)
            ok = r.returncode == 0
        except Exception:
            ok = False; log(f"{k}: ngoại lệ\n{traceback.format_exc()}")
        log(f"{k}: {'xong' if ok else 'LỖI (mã ' + str(getattr(r, 'returncode', None)) + ')'} sau {time.time() - ts:.0f} s (lần {l + 1})")
        dat(k, trang_thai="xong" if ok else "loi", giay=round(time.time() - ts), lan=l + 1)
        if ok: return True
    return False


ok = buoc("du_lieu", ["src/geo/i1_du_lieu.py"], [f"results/geo/i_dl_{t}.parquet" for t in ("dn", "hcm", "hn")] + ["results/geo/i_cot.json"])
ok = ok and buoc("mo_hinh", ["src/geo/i2_mo_hinh.py"], lan=2)
buoc("tong_hop", ["src/geo/i3_tong_hop.py"])
loi = [k for k, v in tt.get("buoc", {}).items() if v.get("trang_thai") == "loi"]
tt.update(tong="xong" if not loi else "xong_co_loi", buoc_loi=loi, ket_thuc=time.strftime("%Y-%m-%d %H:%M:%S")); ghi()
log(f"===== geo_i runner kết thúc; bước lỗi: {loi if loi else 'không có'} =====")

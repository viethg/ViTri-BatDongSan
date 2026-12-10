# geo_g runner nền (chạy đêm): G0 trích pbf → G1 tọa độ, OSM, kiểm 30 đơn vị (mỗi thành phố) → G2 mô hình (mỗi thành phố) → tổng hợp → đuôi seed 43, 44 → tổng hợp.
# Trạng thái: results/geo/g_trang_thai.json (tong, pid, lenh_chay_lai, từng bước) — canh gác src/tools/canh_gac_dem.py tự nhận.
# Chống chạy trùng: pid trong file trạng thái còn sống và là g0_chay.py → thoát. Mỗi bước là tiến trình con; bước tự bỏ qua phần đã có.
# Một thành phố lỗi ở G1 → bỏ G2 của thành phố đó, làm thành phố kia. Bước mô hình lỗi ô nào → chạy lại bước đó một lần.
# Chạy: python src/geo/g0_chay.py   (khởi chạy nền: Start-Process, xem docs/geo/NHAT_KY_geo_g.md)
import sys, os, json, time, subprocess, traceback
import psutil

PY = sys.executable
TT = "results/geo/g_trang_thai.json"
LOG = open("results/geo/g_log.txt", "a", encoding="utf-8")
def log(s):
    s = f"[g0 {time.strftime('%H:%M:%S')}] {s}"; print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
tt = json.load(open(TT, encoding="utf-8")) if os.path.exists(TT) else {}
def ghi():
    with open(TT + ".tmp", "w", encoding="utf-8") as f: json.dump(tt, f, ensure_ascii=False, indent=1)
    os.replace(TT + ".tmp", TT)
def dat(k, **v):
    tt.setdefault("buoc", {})[k] = {**v, "luc": time.strftime("%Y-%m-%d %H:%M:%S")}; ghi()

pc = tt.get("pid")
if pc and int(pc) != os.getpid() and psutil.pid_exists(int(pc)):
    try:
        if "g0_chay.py" in " ".join(psutil.Process(int(pc)).cmdline()):
            print(f"Runner khác (pid {pc}) còn sống → thoát."); sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=["src/geo/g0_chay.py"], bat_dau=time.strftime("%Y-%m-%d %H:%M:%S")); ghi()
log(f"===== geo_g runner bắt đầu, pid {os.getpid()} =====")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def buoc(k, args, xong_neu=None, lan=1):
    """Chạy một bước con; trả True nếu thành công. xong_neu: file đã có → bỏ qua."""
    if xong_neu and os.path.exists(xong_neu):
        log(f"{k}: đã có {xong_neu}, bỏ qua"); dat(k, trang_thai="bo_qua_da_co"); return True
    for l in range(lan):
        while psutil.virtual_memory().available / 1e9 < 1.5:
            log(f"{k}: RAM trống < 1,5 GB → chờ 5 phút"); time.sleep(300)
        ts = time.time(); dat(k, trang_thai="dang_chay", lan=l + 1)
        r = None
        try:
            with open(f"results/geo/g_chay_{k}.out", "a", encoding="utf-8") as f:
                r = subprocess.run([PY] + args, stdout=f, stderr=subprocess.STDOUT, env=ENV)
            ok = r.returncode == 0
        except Exception:
            ok = False; log(f"{k}: ngoại lệ\n{traceback.format_exc()}")
        log(f"{k}: {'xong' if ok else 'LỖI (mã ' + str(getattr(r, 'returncode', None)) + ')'} sau {time.time() - ts:.0f} s (lần {l + 1})")
        dat(k, trang_thai="xong" if ok else "loi", giay=round(time.time() - ts), lan=l + 1)
        if ok: return True
    return False


G = "data/interim/geo_g/"
ok_trich = buoc("trich_pbf", ["src/geo/g1_trich_pbf.py"])
ok_tp = {}
for tp in ["hcm", "hn"]:
    ok = ok_trich and buoc(f"toa_do_{tp}", ["src/geo/g1_toa_do.py", tp], G + f"{tp}_tin_xy.parquet")
    ok = ok and buoc(f"osm_{tp}", ["src/geo/g1_osm.py", tp], G + f"{tp}_tin_osm.parquet")
    if ok:
        buoc(f"kiem_{tp}", ["src/geo/g1_kiem.py", tp], f"results/geo/g1_kiem_30_{tp}.csv")
    ok_tp[tp] = ok
    if not ok: log(f"{tp}: G1 hỏng → bỏ G2 của {tp}")
ok_mh = {tp: buoc(f"mo_hinh_{tp}", ["src/geo/g2_mo_hinh.py", tp], lan=2) for tp in ok_tp if ok_tp[tp]}
buoc("tong_hop", ["src/geo/g2_tong_hop.py"])
if any(ok_mh.values()):                                     # đuôi: phép chính ở fold seed 43, 44
    for tp in [t for t, v in ok_mh.items() if v]:
        buoc(f"duoi_{tp}", ["src/geo/g2_mo_hinh.py", tp, "--duoi"], lan=2)
    buoc("tong_hop_duoi", ["src/geo/g2_tong_hop.py"])
loi = [k for k, v in tt.get("buoc", {}).items() if v.get("trang_thai") == "loi"]
tt.update(tong="xong", buoc_loi=loi, ket_thuc=time.strftime("%Y-%m-%d %H:%M:%S")); ghi()
log(f"===== geo_g runner kết thúc; bước lỗi: {loi if loi else 'không có'} =====")

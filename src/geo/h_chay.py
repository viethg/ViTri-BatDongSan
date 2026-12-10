# Runner nền geo_h (chạy đêm 06/12): các bước tuần tự, mỗi bước một tiến trình con; lỗi thì thử lại một lần rồi sang bước sau.
# Thứ tự: H2 trước (sửa lỗi chọn cụm), H1 sau (bậc chính L1, L3 trước ở cả hai lần chia, rồi các bậc còn lại), cuối cùng tổng hợp.
# Trạng thái: results/geo/h_trang_thai.json (tong, pid, lenh_chay_lai, buoc{...}, cap_nhat) — src/tools/canh_gac_dem.py đọc file này.
# Chống chạy trùng: runner khác còn sống → thoát; tiến trình con cũ còn sống → chờ. Chạy lại bỏ qua phần đã có (mỗi script đọc lại file đã ghi).
# Chạy (từ thư mục gốc):  C:\Users\ADMIN\miniconda3\python.exe src/geo/h_chay.py
import os, sys, json, time, subprocess, traceback, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
import psutil

F = os.path.join("results", "geo", "h_trang_thai.json")
LENH = ["src/geo/h_chay.py"]
BUOC = [("H2a", ["src/geo/h2a_chon_cum.py"]),
        ("H2_S1", ["src/geo/h2_nhom.py", "S1"]),
        ("H2_S2", ["src/geo/h2_nhom.py", "S2"]),
        ("H1_chinh_s43", ["src/geo/h1_thuoc_do.py", "43", "L1,L3"]),
        ("H1_chinh_s44", ["src/geo/h1_thuoc_do.py", "44", "L1,L3"]),
        ("H1_phu_s43", ["src/geo/h1_thuoc_do.py", "43", "L0,L2,L5,L4"]),
        ("H1_phu_s44", ["src/geo/h1_thuoc_do.py", "44", "L0,L2,L5,L4"]),
        ("H1_dg_s43", ["src/geo/h1_thuoc_do.py", "43", "danh_gia"]),
        ("H1_dg_s44", ["src/geo/h1_thuoc_do.py", "44", "danh_gia"]),
        ("H9", ["src/geo/h9_tong_hop.py"])]
LUON_CHAY = {"H1_dg_s43", "H1_dg_s44", "H9"}          # bước đọc-tổng hợp: chạy lại mỗi lần runner chạy (rẻ)
LOG = open(os.path.join("results", "geo", "h_chay_log.txt"), "a", encoding="utf-8")
def say(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a); print(s, flush=True); print(s, file=LOG, flush=True)


def doc_tt():
    try:
        return json.load(open(F, encoding="utf-8"))
    except Exception:
        return {}


def ghi_tt(tt):
    tt["cap_nhat"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tmp = F + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(tt, f, ensure_ascii=False, indent=1)
    os.replace(tmp, F)


def song(pid, chua):
    """pid còn sống VÀ dòng lệnh có chuỗi `chua` (tránh nhầm khi Windows dùng lại số pid)."""
    try:
        p = psutil.Process(int(pid))
        return p.is_running() and p.status() != psutil.STATUS_ZOMBIE and chua in " ".join(p.cmdline())
    except Exception:
        return False


tt = doc_tt()
if tt.get("pid") and int(tt["pid"]) != os.getpid() and song(tt["pid"], "h_chay.py"):
    say(f"Runner khác (pid {tt['pid']}) đang chạy → thoát."); sys.exit(0)
tt.update(tong="dang_chay", pid=os.getpid(), lenh_chay_lai=LENH, bat_dau=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
tt.setdefault("buoc", {})
ghi_tt(tt)
say(f"===== runner geo_h bắt đầu, pid {os.getpid()} =====")
env = dict(os.environ, PYTHONIOENCODING="utf-8", OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
env.pop("GEO_THU", None)

for ten, lenh in BUOC:
    tt = doc_tt(); b = tt["buoc"].get(ten, {})
    if b.get("trang_thai") == "xong" and ten not in LUON_CHAY:
        continue
    if b.get("pid_con") and song(b["pid_con"], lenh[0].split("/")[-1]):
        say(f"{ten}: tiến trình con cũ pid {b['pid_con']} còn sống → chờ")
        while song(b["pid_con"], lenh[0].split("/")[-1]):
            time.sleep(30)
    for lan in (1, 2):
        b.update(trang_thai="dang_chay", bat_dau=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), lan=lan, loi=None)
        out_path = os.path.join("results", "geo", f"h_chay_{ten}.out")
        try:
            with open(out_path, "a", encoding="utf-8") as out:
                out.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} lần {lan} =====\n"); out.flush()
                p = subprocess.Popen([sys.executable] + lenh, cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT)
                b["pid_con"] = p.pid; tt = doc_tt(); tt["buoc"][ten] = b; ghi_tt(tt)
                say(f"{ten}: bắt đầu lần {lan}, pid con {p.pid}")
                rc = p.wait()
            if rc == 0:
                b.update(trang_thai="xong", ket_thuc=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                tt = doc_tt(); tt["buoc"][ten] = b; ghi_tt(tt); say(f"{ten}: xong"); break
            duoi = open(out_path, encoding="utf-8", errors="replace").read().splitlines()[-6:]
            b.update(trang_thai="loi", loi=f"mã thoát {rc}; " + " | ".join(duoi))
        except Exception:
            b.update(trang_thai="loi", loi=traceback.format_exc()[-1500:])
        tt = doc_tt(); tt["buoc"][ten] = b; ghi_tt(tt); say(f"{ten}: LỖI lần {lan}: {str(b['loi'])[:400]}")
        if lan == 1:
            time.sleep(60)

tt = doc_tt(); tt["tong"] = "xong"
tt["buoc_loi"] = [k for k, v in tt["buoc"].items() if v.get("trang_thai") != "xong"]
ghi_tt(tt); say(f"===== runner xong; bước lỗi: {tt['buoc_loi'] or 'không'} =====")

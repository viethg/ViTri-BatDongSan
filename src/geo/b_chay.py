"""geo_b — chạy lại toàn bộ chuỗi B1 + B2 (phần tính toán), bỏ qua bước đã có đầu ra.
Chạy từ thư mục gốc:  python src/geo/b_chay.py [--lam-lai]
Trạng thái: results/geo/b_trang_thai.json (tong, pid, lenh_chay_lai, buoc{...}, cap_nhat) — cho bộ canh gác đêm.
B2 bước tải mạng (b2_mau) KHÔNG chạy lại nếu đã có results/geo/b2_mau_tin.csv (trần 20 lượt/tên miền đã dùng 17).
"""
import sys, os, json, subprocess, datetime, traceback
TT = "results/geo/b_trang_thai.json"
PY = sys.executable
BUOC = [
    ("b1_doc_qd59", ["src/geo/b1_doc_bang_gia.py"], "data/external/bang_gia_dat/qd59_dong_tho.parquet"),
    ("b1_doc_qd45", ["src/geo/b1_doc_qd45.py"], "data/external/bang_gia_dat/qd45_dong_tho.parquet"),
    ("b1_noi_qd59", ["src/geo/b1_noi_don_vi.py", "59"], "results/geo/b1_don_vi.csv"),
    ("b1_noi_qd45", ["src/geo/b1_noi_don_vi.py", "45"], "results/geo/b1_don_vi_qd45.csv"),
    ("b1_so_hai_bang", ["src/geo/b1_so_hai_bang.py"], "results/geo/b1_so_qd45_qd59.csv"),
    ("b2_mau", ["src/geo/b2_mau.py"], "results/geo/b2_mau_tin.csv"),
    ("b2_kiem_toa", ["src/geo/b2_kiem_toa.py"], "results/geo/b2_kiem_toa_tom_tat.csv"),
]

def doc():
    try:
        return json.load(open(TT, encoding="utf-8"))
    except Exception:
        return {}

def ghi(d):
    d["cap_nhat"] = datetime.datetime.now().isoformat(timespec="seconds")
    os.makedirs("results/geo", exist_ok=True)
    tmp = TT + ".tmp"; json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, TT)

def main():
    lam_lai = "--lam-lai" in sys.argv
    d = doc()
    pid_cu = d.get("pid")
    if pid_cu and pid_cu != os.getpid() and d.get("tong") == "dang_chay":
        try:
            import psutil
            if psutil.pid_exists(pid_cu):
                print("dang co ban khac chay (pid %s) -> thoat" % pid_cu); return
        except ImportError:
            pass
    d.update({"tong": "dang_chay", "pid": os.getpid(), "lenh_chay_lai": ["src/geo/b_chay.py"]})
    d.setdefault("buoc", {}); ghi(d)
    for ten, lenh, ra in BUOC:
        if os.path.exists(ra) and not (lam_lai and ten != "b2_mau"):
            d["buoc"][ten] = {"tt": "da_co", "ra": ra}; ghi(d); continue
        try:
            r = subprocess.run([PY] + lenh, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=3600)
            with open("results/geo/log_b_chay.txt", "a", encoding="utf-8") as f:
                f.write(f"\n=== {datetime.datetime.now():%Y-%m-%d %H:%M} {ten}\n{r.stdout[-4000:]}\n{r.stderr[-3000:]}\n")
            d = doc(); d.setdefault("buoc", {})
            d["buoc"][ten] = {"tt": "xong" if r.returncode == 0 else "loi", "ma": r.returncode, "ra": ra}
        except Exception as e:
            d = doc(); d.setdefault("buoc", {})
            d["buoc"][ten] = {"tt": "loi", "loi": traceback.format_exc()[-1500:]}
        ghi(d)
    d = doc(); d["tong"] = "xong"; d["pid"] = os.getpid(); ghi(d)
    print({k: v.get("tt") for k, v in d["buoc"].items()})

if __name__ == "__main__":
    main()

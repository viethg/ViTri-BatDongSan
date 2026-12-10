"""Khóa dùng chung cho bước nặng giữa các runner chạy đêm (điều phối, 07/12/2026).

Cách dùng trong runner:
    import sys; sys.path.insert(0, "src/tools")
    from khoa_nang import buoc_nang
    with buoc_nang("geo_s:S1_fold3", ram_gb=3.0):
        ... chạy bước nặng ...

- Chỉ MỘT bước nặng chạy tại một thời điểm trên cả máy (file khóa results/geo/_khoa_nang.lock, tạo nguyên tử).
- Trước khi vào: cần RAM trống >= ram_gb; không đủ thì chờ 300 s + jitter 0–120 s rồi thử lại.
- Khóa của tiến trình đã chết (pid không còn) hoặc quá han_phut thì tự gỡ.
- Ghi mọi lần chờ/vào/ra vào results/geo/_khoa_nang_log.txt.
"""
import os, time, random, json, contextlib, datetime

KHOA = "results/geo/_khoa_nang.lock"
LOG = "results/geo/_khoa_nang_log.txt"


def _ghi(s):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} pid={os.getpid()} {s}\n")


def _ram_trong_gb():
    try:
        import psutil
        return psutil.virtual_memory().available / 1e9
    except Exception:
        return 99.0


def _pid_song(pid):
    try:
        import psutil
        return psutil.pid_exists(pid)
    except Exception:
        return True


def _go_khoa_cu(han_phut):
    try:
        with open(KHOA, encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        return
    cu = time.time() - d.get("t", 0) > han_phut * 60
    if (not _pid_song(d.get("pid", -1))) or cu:
        try:
            os.remove(KHOA)
            _ghi(f"go khoa cu cua pid={d.get('pid')} ({d.get('ten')}), chet={not _pid_song(d.get('pid', -1))}, qua_han={cu}")
        except FileNotFoundError:
            pass


@contextlib.contextmanager
def buoc_nang(ten, ram_gb=2.0, han_phut=180, cho_giay=300):
    random.seed(os.getpid())
    while True:
        _go_khoa_cu(han_phut)
        ram = _ram_trong_gb()
        if ram >= ram_gb:
            try:
                fd = os.open(KHOA, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    json.dump({"pid": os.getpid(), "ten": ten, "t": time.time()}, f)
                break
            except FileExistsError:
                pass
        t = cho_giay + random.uniform(0, 120)
        _ghi(f"cho {t:.0f}s: {ten} (ram trong {ram:.1f} GB, can {ram_gb})")
        time.sleep(t)
    _ghi(f"vao: {ten}")
    try:
        yield
    finally:
        try:
            os.remove(KHOA)
        except FileNotFoundError:
            pass
        _ghi(f"ra: {ten}")


# ---------------- Chống tràn đĩa (07/12/2026) ----------------
# Thứ tự ưu tiên nơi chứa file lớn: D, E, rồi mới tới C (trong kho). Giữ lại du_tru_gb trống ở mỗi ổ.
UNG_VIEN_O = ["D:/geo_tam", "E:/geo_tam"]


def dia_trong_gb(duong_dan):
    import shutil
    p = duong_dan
    while p and not os.path.exists(p):
        p = os.path.dirname(p.rstrip("/\\"))
    return shutil.disk_usage(p or ".").free / 1e9


def chon_thu_muc(ten_con, can_gb, du_tru_gb=5.0, trong_kho=None):
    """Trả về thư mục (đã tạo) còn đủ chỗ cho can_gb, ưu tiên D rồi E; trong_kho (ổ C) là lựa chọn cuối.
    Không ổ nào đủ → raise RuntimeError('HET_DIA') để runner ghi trạng thái CHẶN, không làm đầy đĩa."""
    ds = [os.path.join(g, ten_con) for g in UNG_VIEN_O] + ([trong_kho] if trong_kho else [])
    for d in ds:
        try:
            os.makedirs(d, exist_ok=True)
            t = os.path.join(d, "_thu_ghi.tmp")
            open(t, "w").close(); os.remove(t)
        except Exception as e:
            _ghi(f"khong ghi duoc {d}: {e!r}")
            continue
        tr = dia_trong_gb(d)
        du = 8.0 if d == trong_kho else du_tru_gb       # ổ C giữ nhiều hơn
        if tr - can_gb >= du:
            _ghi(f"chon {d} cho {ten_con} (can {can_gb:.1f} GB, trong {tr:.1f} GB)")
            return d
        _ghi(f"bo qua {d}: trong {tr:.1f} GB, can {can_gb:.1f} + du tru {du}")
    raise RuntimeError("HET_DIA")


def kiem_dia(duong_dan, toi_thieu_gb=3.0):
    """Gọi trước mỗi lần ghi file lớn. Thiếu chỗ → raise RuntimeError('HET_DIA')."""
    tr = dia_trong_gb(duong_dan)
    if tr < toi_thieu_gb:
        _ghi(f"HET_DIA tai {duong_dan}: trong {tr:.1f} GB < {toi_thieu_gb}")
        raise RuntimeError("HET_DIA")
    return tr

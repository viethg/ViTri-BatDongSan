# vin2_c: thư viện chung cho công cụ cào tin căn hộ chủ đầu tư V (giao việc docs/giao_viec/20261205_vin2_c.md).
# Nguyên tắc: một kết nối; cách ≥ 5 s + ngẫu nhiên 0–3 s (hoặc theo Crawl-delay); User-Agent tự khai báo, không giả trình duyệt;
# gặp 403/429/503/trang thử thách: chờ 10 phút thử lại MỘT lần, lặp lại thì dừng nguồn. Không đăng nhập, không vượt Cloudflare/captcha.
# Ghi từng tin ngay (jsonl, nối dòng); trang_thai.json để chạy lại tiếp chỗ dừng; bỏ trùng ma_tin trong cùng ngày cào.
import os, re, sys, json, time, random, datetime
import requests

try:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
UA = "Mozilla/5.0 (compatible; vin2-nghien-cuu/0.1; cao-cham, 1 ket noi, >=5s/luot)"

TRUONG = ["nguon", "ma_tin", "url", "tieu_de", "mo_ta", "gia_vnd", "gia_text", "dien_tich", "loai_dien_tich",
          "dai_do_thi", "phan_khu", "toa", "tang", "ma_can", "huong_cua", "huong_ban_cong", "phong_ngu", "phong_tam",
          "noi_that", "phap_ly", "ngay_dang", "ngay_cap_nhat", "ngay_cao", "phi_moi_gioi"]

# ---------- che số điện thoại, email ----------
# Giao việc: chuỗi ≥ 8 chữ số liền, hoặc có dấu cách/chấm xen giữa → [SĐT]. Thêm gạch ngang và tiền tố +84.
RX_SDT = re.compile(r"(?<![\w])\+?\d(?:[ .\-]?\d){7,}(?![\w])")
RX_EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")
# phép kiểm sau khi che: dáng số di động/cố định VN (có thể xen dấu cách/chấm/gạch)
RX_KIEM_SDT = re.compile(r"(?:\+?84|0)(?:[ .\-]?\d){8,10}(?!\d)")


def che(s):
    if not s:
        return s
    s = RX_EMAIL.sub("[EMAIL]", s)
    return RX_SDT.sub("[SĐT]", s)


class DungNguon(Exception):
    """Nguồn chặn/từ chối lặp lại → dừng nguồn."""


class Phien:
    def __init__(self, nguon, crawl_delay=0, nhip_min=5.0, nhip_rand=3.0, log=None):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": UA, "Accept-Language": "vi,en;q=0.5"})
        self.nguon = nguon
        self.nhip_min = max(nhip_min, float(crawl_delay or 0))
        self.nhip_rand = nhip_rand
        self.t_cuoi = 0.0
        self.log = log or (lambda m: print(m, flush=True))
        self.so_luot = 0

    def _cho(self):
        w = self.t_cuoi + self.nhip_min + random.uniform(0, self.nhip_rand) - time.time()
        if w > 0:
            time.sleep(w)

    LUI = [60, 120, 300, 600]  # lỗi mạng: chờ lùi dần 1 → 2 → 5 → 10 phút, rồi 10 phút mãi

    @staticmethod
    def _bi_chan(r):
        """Bị chặn = 403/429, hoặc trang thử thách/captcha (kể cả khi kèm 503)."""
        if r.status_code in (403, 429):
            return True
        head = r.text[:3000] if "html" in r.headers.get("content-type", "") else ""
        return bool(re.search(r"<title>\s*(Just a moment|Attention Required)|cf-chl-|g-recaptcha|hcaptcha", head, re.I))

    def get(self, url):
        """Lỗi mạng / mất kết nối / 5xx thường: KHÔNG phải bị chặn → chờ lùi dần, thử mãi.
        Bị chặn: chờ 10 phút thử lại một lần; lặp lại → DungNguon."""
        lan_mang, lan_chan = 0, 0
        while True:
            self._cho()
            r, loi = None, None
            try:
                r = self.s.get(url, timeout=60)
            except requests.RequestException as e:
                loi = e.__class__.__name__
            finally:
                self.t_cuoi = time.time(); self.so_luot += 1
            if r is not None and self._bi_chan(r):
                lan_chan += 1
                if lan_chan >= 2:
                    raise DungNguon(f"bị chặn lặp lại ({r.status_code}) tại {url}")
                self.log(f"BI_CHAN ({r.status_code}) tại {url} → chờ 10 phút thử lại một lần")
                time.sleep(600); continue
            if r is not None and r.status_code < 500:
                return r
            w = self.LUI[min(lan_mang, len(self.LUI) - 1)]
            lan_mang += 1
            self.log(f"LOI_MANG ({loi or r.status_code}) lần {lan_mang} tại {url} → chờ {w // 60} phút thử lại")
            time.sleep(w)


def ghi_json_an_toan(obj, path):
    """Ghi tệp tạm rồi os.replace (nguyên tử) — tắt máy giữa chừng không để lại JSON hỏng."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False); f.flush(); os.fsync(f.fileno())
    for lan in range(5):  # Windows: tệp đích có thể đang bị chương trình khác mở (diệt virus...) → thử lại
        try:
            os.replace(tmp, path); return
        except PermissionError:
            time.sleep(1 + lan)
    os.replace(tmp, path)


def doc_json(path, mac_dinh):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return mac_dinh


def doc_jsonl(path):
    """Đọc từng dòng; bỏ dòng hỏng (vd. dòng cụt cuối tệp khi tắt máy giữa lúc ghi)."""
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            try:
                out.append(json.loads(ln))
            except Exception:
                pass
    return out


def va_dong_cut(path):
    """Tệp không kết thúc bằng xuống dòng (dòng cụt) → thêm '\\n' để dòng ghi tiếp không dính vào dòng hỏng."""
    if os.path.exists(path) and os.path.getsize(path) > 0:
        with open(path, "rb+") as f:
            f.seek(-1, os.SEEK_END)
            if f.read(1) != b"\n":
                f.write(b"\n")


class KhoGhi:
    """Thư mục data/raw/vin2/<nguon>/<yyyymmdd>[_thu]/: tin.jsonl (nối dòng), trang_thai.json, hang_doi.jsonl."""

    def __init__(self, nguon, thu=False):
        self.nguon = nguon
        goc_ng = os.path.join(GOC, "data", "raw", "vin2", nguon)
        os.makedirs(goc_ng, exist_ok=True)
        con_tro = os.path.join(goc_ng, "dang_chay_thu.json" if thu else "dang_chay.json")
        ngay = doc_json(con_tro, {}).get("ngay")  # lượt trước chưa xong → tiếp đúng thư mục ngày đó
        if not ngay:
            ngay = datetime.date.today().strftime("%Y%m%d")
            ghi_json_an_toan({"ngay": ngay}, con_tro)
        self.con_tro = con_tro
        self.ngay = ngay
        self.dir = os.path.join(goc_ng, ngay + ("_thu" if thu else ""))
        os.makedirs(self.dir, exist_ok=True)
        self.f_tin = os.path.join(self.dir, "tin.jsonl")
        self.f_tt = os.path.join(self.dir, "trang_thai.json")
        self.f_hd = os.path.join(self.dir, "hang_doi.jsonl")
        self.tt = doc_json(self.f_tt, {})
        va_dong_cut(self.f_tin); va_dong_cut(self.f_hd)
        self.da_co = {r["ma_tin"] for r in doc_jsonl(self.f_tin) if r.get("ma_tin")}
        self.f_log = os.path.join(GOC, "results", "vin2", f"log_c_{nguon}{'_thu' if thu else ''}.txt")
        os.makedirs(os.path.dirname(self.f_log), exist_ok=True)

    def log(self, m):
        dong = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} [{self.nguon}] {m}"
        print(dong, flush=True)
        with open(self.f_log, "a", encoding="utf-8") as f:
            f.write(dong + "\n")

    def luu_tt(self):
        ghi_json_an_toan(self.tt, self.f_tt)

    def ghi_tin(self, rec):
        if rec["ma_tin"] in self.da_co:
            return False
        out = {k: rec.get(k) for k in TRUONG}
        out["mo_ta"] = che(out.get("mo_ta")); out["tieu_de"] = che(out.get("tieu_de"))
        if rec.get("them"):
            out["them"] = rec["them"]
        with open(self.f_tin, "a", encoding="utf-8") as f:
            f.write(json.dumps(out, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())
        self.da_co.add(rec["ma_tin"])
        if len(self.da_co) % 100 == 0:
            self.log(f"đã ghi {len(self.da_co)} tin")
        return True

    # hàng đợi trang chi tiết (ghi nối, đọc lại khi chạy tiếp)
    def them_hang_doi(self, muc):
        with open(self.f_hd, "a", encoding="utf-8") as f:
            f.write(json.dumps(muc, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())

    def doc_hang_doi(self):
        out, seen = [], set()
        for m in doc_jsonl(self.f_hd):
            if m.get("ma_tin") and m["ma_tin"] not in seen:
                seen.add(m["ma_tin"]); out.append(m)
        return out

    def xong(self):
        """Đánh dấu lượt chạy đã xong → lần chạy sau mở thư mục ngày mới."""
        self.tt["xong"] = True; self.luu_tt()
        # không xóa file: ghi đè con trỏ thành rỗng (chỉ gọi khi chạy xong thật; DungNguon KHÔNG gọi hàm này)
        ghi_json_an_toan({"ngay": None, "xong_ngay": self.ngay}, self.con_tro)


def bay_gio():
    return datetime.datetime.now().isoformat(timespec="seconds")

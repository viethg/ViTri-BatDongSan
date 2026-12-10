"""geo_ng — tải một trang khi khảo sát nguồn (theo b2_lay.py, giao việc docs/giao_viec/20261209_geo_ng.md).
- requests, User-Agent tự khai báo, 1 kết nối, >= 5,5 giây giữa hai lượt cùng tên miền; trần lượt/tên miền.
- Tự đọc robots.txt của tên miền (lượt đầu) và TỪ CHỐI gọi đường dẫn bị Disallow cho nhóm "*"
  (hỗ trợ ký tự * và $, luật dài nhất thắng, Allow thắng khi bằng độ dài — theo cách Google).
- Lưu thân trang ở data/raw/geo_ng/<tên miền>/<băm>.html (ngoài git); đã có thì dùng lại.
- Đếm lượt ở data/raw/geo_ng/dem.json. Bị chặn (403/429/thử thách) → trả "BI_CHAN", không thử vượt.
Dùng:  from ng_lay import lay, robots_txt ; html, ma = lay(url)
Chạy:  python src/geo/ng_lay.py <url>
"""
import sys, os, re, json, time, hashlib
from urllib.parse import urlparse
import requests

THU = "data/raw/geo_ng"
DEM = os.path.join(THU, "dem.json")
UA = "Mozilla/5.0 (compatible; khao-sat-nguon-nghien-cuu/0.1; 1 ket noi, >=5s/luot)"
TOI_DA = 110
CHO = 5.5


def _doc_dem():
    try:
        return json.load(open(DEM, encoding="utf-8"))
    except Exception:
        return {}


def _ghi_dem(d):
    os.makedirs(THU, exist_ok=True)
    tmp = DEM + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, DEM)


def _get(url, mien, headers=None, luu=True):
    os.makedirs(os.path.join(THU, mien), exist_ok=True)
    f = os.path.join(THU, mien, hashlib.md5(url.encode()).hexdigest()[:16] + ".html")
    if os.path.exists(f):
        return open(f, encoding="utf-8", errors="ignore").read(), "cache"
    d = _doc_dem()
    e = d.setdefault(mien, {"n": 0, "t": 0, "url": []})
    if e["n"] >= TOI_DA:
        return None, f"het_luot({e['n']})"
    w = e["t"] + CHO - time.time()
    if w > 0:
        time.sleep(w)
    h = {"User-Agent": UA, "Accept-Language": "vi,en;q=0.5"}
    if headers:
        h.update(headers)
    try:
        r = requests.get(url, headers=h, timeout=60)
        ma = r.status_code
        r.encoding = r.encoding if (r.encoding and r.encoding.lower() != "iso-8859-1") else (r.apparent_encoding or "utf-8")
        txt = r.text
    except requests.RequestException as ex:
        ma = ex.__class__.__name__; txt = None
    d = _doc_dem(); e = d.setdefault(mien, {"n": 0, "t": 0, "url": []})
    e["n"] += 1; e["t"] = time.time(); e["url"].append(f"{ma} {url}")
    _ghi_dem(d)
    chan = (ma in (403, 429, 503)) or (txt is not None and re.search(
        r"<title>\s*(Just a moment|Attention Required|Access denied)|cf-chl-|g-recaptcha|hcaptcha|challenge-platform", txt[:5000], re.I))
    if txt is not None and ma == 200 and luu and not chan:
        tmp = f + ".tmp"
        open(tmp, "w", encoding="utf-8").write(txt); os.replace(tmp, f)
    if chan:
        return None, f"BI_CHAN {ma}"
    return (txt if ma == 200 else None), ma


def robots_txt(mien, scheme="https"):
    """Trả nội dung robots.txt (lưu đệm)."""
    t, ma = _get(f"{scheme}://{mien}/robots.txt", mien)
    return t, ma


def _luat_sao(txt):
    """Luật cho nhóm User-agent: * → list (allow:bool, mẫu)."""
    luat, nhom, cua_sao, vua_ua = [], [], False, False
    for dong in (txt or "").splitlines():
        dong = dong.split("#", 1)[0].strip()
        if ":" not in dong:
            continue
        k, v = [x.strip() for x in dong.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if not vua_ua:
                cua_sao = False
            vua_ua = True
            if v == "*":
                cua_sao = True
        elif k in ("allow", "disallow"):
            vua_ua = False
            if cua_sao and v:
                luat.append((k == "allow", v))
        else:
            vua_ua = False
    return luat


def _khop(mau, duong):
    rx = "^" + re.escape(mau).replace(r"\*", ".*")
    if rx.endswith(r"\$"):
        rx = rx[:-2] + "$"
    return re.match(rx, duong) is not None


def duoc_phep(url):
    u = urlparse(url)
    if u.path == "/robots.txt":
        return True, "robots"
    t, ma = robots_txt(u.netloc.lower(), u.scheme or "https")
    if t is None:
        return True, f"khong_co_robots({ma})"
    duong = (u.path or "/") + (("?" + u.query) if u.query else "")
    tot, kq = -1, (True, "khong_luat")
    for allow, mau in _luat_sao(t):
        if _khop(mau, duong):
            L = len(mau)
            if L > tot or (L == tot and allow):
                tot, kq = L, (allow, ("Allow " if allow else "Disallow ") + mau)
    return kq


def lay(url, headers=None):
    ok, ly_do = duoc_phep(url)
    if not ok:
        return None, f"ROBOTS_CAM {ly_do}"
    return _get(url, urlparse(url).netloc.lower(), headers)


if __name__ == "__main__":
    t, m = lay(sys.argv[1])
    print(m, len(t) if t else 0, _doc_dem().get(urlparse(sys.argv[1]).netloc.lower(), {}).get("n"))

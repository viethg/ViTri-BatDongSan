"""geo_gl — tải một trang guland.vn TRONG BỘ NHỚ (không lưu HTML), theo giới hạn điểm 508.
- requests, User-Agent tự khai báo, 1 kết nối, >= 6,5 giây/lượt (nhịp lưu ở data/raw/guland/nhip.json để giữ giữa các lần chạy).
- Kiểm robots.txt (nhóm "*", hỗ trợ * và $, luật dài nhất thắng) trước mỗi lượt; đường dẫn bị Disallow → không gọi.
- Dừng (raise DungNgay) khi: 403/429/503, captcha/thử thách Cloudflare, trang rỗng, chuyển hướng về trang chủ
  hoặc sang đường dẫn khác hẳn đường dẫn yêu cầu.
Dùng: from gl_lay import lay, DungNgay ; html = lay(url)
"""
import os, re, json, time
from urllib.parse import urlparse
import requests

UA = "Mozilla/5.0 (compatible; khao-sat-nguon-nghien-cuu/0.1; 1 ket noi, >=6s/luot)"
CHO = 6.5
NHIP = "data/raw/guland/nhip.json"
_robots = None


class DungNgay(Exception):
    pass


def _doc_nhip():
    try:
        return json.load(open(NHIP, encoding="utf-8"))
    except Exception:
        return {"t": 0, "n": 0}


def _ghi_nhip(s):
    os.makedirs(os.path.dirname(NHIP), exist_ok=True)
    tmp = NHIP + ".tmp"; json.dump(s, open(tmp, "w", encoding="utf-8")); os.replace(tmp, NHIP)


def _get(url):
    s = _doc_nhip()
    w = s["t"] + CHO - time.time()
    if w > 0:
        time.sleep(w)
    try:
        r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "vi,en;q=0.5"}, timeout=60)
    finally:
        s["t"] = time.time(); s["n"] += 1; _ghi_nhip(s)
    return r


def _luat(txt):
    luat, cua_sao, vua_ua = [], False, False
    for d in (txt or "").splitlines():
        d = d.split("#", 1)[0].strip()
        if ":" not in d:
            continue
        k, v = [x.strip() for x in d.split(":", 1)]; k = k.lower()
        if k == "user-agent":
            if not vua_ua:
                cua_sao = False
            vua_ua = True; cua_sao = cua_sao or v == "*"
        elif k in ("allow", "disallow"):
            vua_ua = False
            if cua_sao and v:
                luat.append((k == "allow", v))
        else:
            vua_ua = False
    return luat


def duoc_phep(url):
    global _robots
    if _robots is None:
        r = _get("https://guland.vn/robots.txt")
        if r.status_code != 200:
            raise DungNgay(f"robots.txt ma {r.status_code}")
        _robots = _luat(r.text)
    u = urlparse(url); duong = (u.path or "/") + (("?" + u.query) if u.query else "")
    tot, kq = -1, True
    for allow, mau in _robots:
        rx = "^" + re.escape(mau).replace(r"\*", ".*")
        if rx.endswith(r"\$"):
            rx = rx[:-2] + "$"
        if re.match(rx, duong) and (len(mau) > tot or (len(mau) == tot and allow)):
            tot, kq = len(mau), allow
    return kq


def lay(url):
    if not duoc_phep(url):
        raise DungNgay(f"robots Disallow: {url}")
    r = _get(url)
    t = r.text or ""
    if r.status_code in (403, 429, 503):
        raise DungNgay(f"ma {r.status_code}: {url}")
    if re.search(r"<title>\s*(Just a moment|Attention Required)|cf-chl-|challenge-platform|g-recaptcha|hcaptcha", t[:6000], re.I):
        raise DungNgay(f"thu thach/captcha: {url}")
    if r.status_code == 404:
        return None
    if r.status_code != 200 or len(t) < 2000:
        raise DungNgay(f"trang khac thuong (ma {r.status_code}, {len(t)} ky tu): {url}")
    p_yc, p_tl = urlparse(url).path.rstrip("/"), urlparse(r.url).path.rstrip("/")
    if p_tl in ("", "/") or (p_tl != p_yc and not p_tl.startswith(p_yc)):
        raise DungNgay(f"chuyen huong {url} -> {r.url}")
    return t

"""geo_b B2 — tải một trang khi khảo sát nguồn, có giới hạn: ≤ 20 lượt/tên miền, ≥ 5 giây giữa hai lượt cùng tên miền.
Chạy từ thư mục gốc:  python src/geo/b2_lay.py <url> [--mien-doc]
- Lưu thân trang vào data/raw/geo/b2/<tên miền>/<băm>.html (ngoài git); đã có thì dùng lại, không tải lại.
- Đếm lượt ở data/raw/geo/b2/dem.json. Bị chặn (403/429/thử thách) → ghi lại, không thử vượt.
- Dùng như thư viện: from b2_lay import lay; html, ma = lay(url)
"""
import sys, os, re, json, time, hashlib
from urllib.parse import urlparse
import requests

THU = "data/raw/geo/b2"
DEM = os.path.join(THU, "dem.json")
UA = "Mozilla/5.0 (compatible; khao-sat-nguon-nghien-cuu/0.1; 1 ket noi, >=5s/luot)"
TOI_DA = 20

def _doc_dem():
    try:
        return json.load(open(DEM, encoding="utf-8"))
    except Exception:
        return {}

def _ghi_dem(d):
    tmp = DEM + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, DEM)

def lay(url, headers=None):
    mien = urlparse(url).netloc.lower()
    os.makedirs(os.path.join(THU, mien), exist_ok=True)
    f = os.path.join(THU, mien, hashlib.md5(url.encode()).hexdigest()[:16] + ".html")
    if os.path.exists(f):
        return open(f, encoding="utf-8", errors="ignore").read(), "cache"
    d = _doc_dem()
    e = d.setdefault(mien, {"n": 0, "t": 0, "url": []})
    if e["n"] >= TOI_DA:
        return None, f"het_luot({e['n']})"
    w = e["t"] + 5.5 - time.time()
    if w > 0:
        time.sleep(w)
    h = {"User-Agent": UA, "Accept-Language": "vi,en;q=0.5"}
    if headers:
        h.update(headers)
    try:
        r = requests.get(url, headers=h, timeout=60)
        ma = r.status_code; txt = r.text
    except requests.RequestException as ex:
        ma = ex.__class__.__name__; txt = None
    e["n"] += 1; e["t"] = time.time(); e["url"].append(f"{ma} {url}")
    _ghi_dem(d)
    if txt is not None and ma == 200:
        tmp = f + ".tmp"
        open(tmp, "w", encoding="utf-8").write(txt); os.replace(tmp, f)
    chan = (ma in (403, 429)) or (txt is not None and re.search(r"<title>\s*(Just a moment|Attention Required)|cf-chl-|g-recaptcha|hcaptcha", txt[:3000], re.I))
    return (txt if ma == 200 else None), (f"BI_CHAN {ma}" if chan else ma)

if __name__ == "__main__":
    t, m = lay(sys.argv[1])
    print(m, len(t) if t else 0, _doc_dem().get(urlparse(sys.argv[1]).netloc.lower(), {}).get("n"))

"""geo_ng — muaban.net: đếm tin bán nhà/đất 3 thành phố (trang danh sách) và tỉ lệ tin chi tiết có lat_lng.
Chạy: python src/geo/ng_muaban.py [so_tin_chi_tiet_moi_tp]
Không lưu thông tin người đăng; chỉ in số tổng hợp."""
import sys, re, json
sys.path.insert(0, "src/geo")
from ng_lay import lay

TP = {"DN": "da-nang", "HCM": "ho-chi-minh", "HN": "ha-noi"}
K = int(sys.argv[1]) if len(sys.argv) > 1 else 4

def nd(t):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S)
    return json.loads(m.group(1))["props"]["pageProps"] if m else {}

for ma, s in TP.items():
    lks = []
    for loai in ("ban-nha", "ban-dat"):
        t, c = lay(f"https://muaban.net/bat-dong-san/{loai}-{s}")
        if not t:
            print(ma, loai, c); continue
        cl = nd(t).get("classified", {})
        print(ma, loai, "total", cl.get("total"))
        lks += [x["url"] for x in cl.get("items", [])][:K // 2]
    co = 0; n = 0; so_nha = 0
    for u in lks[:K]:
        t, c = lay("https://muaban.net" + u if u.startswith("/") else u)
        if not t:
            print("  ", c); continue
        n += 1
        m = re.search(r'"lat_lng":"([^"]*)"', t)
        if m and m.group(1).strip():
            co += 1
        a = re.search(r'"address":"([^"]*)"', t)
        if a and re.match(r"\s*(\d|Kiệt|Hẻm|K\d|H\d|Ngõ|Số)", a.group(1)):
            so_nha += 1
    print(ma, "chi_tiet", n, "co_lat_lng", co, "dia_chi_co_so_nha", so_nha)

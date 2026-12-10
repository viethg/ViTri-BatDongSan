"""geo_ng — alonhadat.com.vn: số trang danh sách bán nhà đất 3 thành phố, tỉ lệ tin chi tiết có gọi bản đồ tọa độ.
Chạy: python src/geo/ng_alonhadat.py [so_tin_moi_tp]. Chỉ in số tổng hợp."""
import sys, re
sys.path.insert(0, "src/geo")
from ng_lay import lay
TP = {"DN": "da-nang", "HCM": "ho-chi-minh", "HN": "ha-noi"}
K = int(sys.argv[1]) if len(sys.argv) > 1 else 4
for ma, s in TP.items():
    t, c = lay(f"https://alonhadat.com.vn/can-ban-nha-dat/{s}")
    if not t:
        print(ma, c); continue
    m = re.search(r"tổng số ([\d\.]+) trang", t)
    lks = sorted(set(re.findall(r"href='(/[a-z0-9-]+-\d{7,}\.html)'", t)))
    print(ma, "so_trang", m.group(1) if m else None, "tin_trang_1", len(lks))
    co = n = 0; so = 0
    for u in lks[:K]:
        d, c = lay("https://alonhadat.com.vn" + u)
        if not d:
            print("  ", c); continue
        n += 1
        x = re.search(r"ViewPropertyInFrame\(\s*'?(-?\d+\.\d+)", d)
        co += bool(x)
        a = re.search(r"<address[^>]*>(.*?)</address>", d, re.S)
        a = re.sub(r"<[^>]+>|\s+", " ", a.group(1)).strip() if a else ""
        so += bool(re.match(r"(Số )?\d|Kiệt|Hẻm|Ngõ|K\d", a))
    print(ma, "chi_tiet", n, "co_toa", co, "dia_chi_co_so", so)

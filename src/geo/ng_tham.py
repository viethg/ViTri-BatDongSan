"""geo_ng — xem nhanh một trang: mã, độ dài, tiêu đề, dấu vết tọa độ / khung dựng (Next.js, Nuxt), các liên kết khớp mẫu.
Chạy: python src/geo/ng_tham.py <url> [--lk <regex liên kết>] [--tim <regex>] [--n 15]
Chỉ in số tổng hợp và đoạn ngắn quanh từ khóa tọa độ; không in tên/số điện thoại người đăng.
"""
import sys, re, argparse
sys.path.insert(0, "src/geo")
from ng_lay import lay

RX_TOA = r"(lat(itude)?|lng|lon(gitude)?|lat_lng|toaDo|coordinates|geo\.position|ICBM|LatLng)"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("url"); a.add_argument("--lk"); a.add_argument("--tim"); a.add_argument("--n", type=int, default=15)
    a.add_argument("--rong", type=int, default=90)
    o = a.parse_args()
    t, ma = lay(o.url)
    print("MA", ma, "DAI", len(t) if t else 0)
    if not t:
        return
    m = re.search(r"<title[^>]*>(.*?)</title>", t, re.S | re.I)
    print("TIEU_DE", (m.group(1).strip()[:150] if m else None))
    print("KHUNG", {k: bool(re.search(p, t)) for k, p in
                    {"next": r"__NEXT_DATA__|self\.__next_f", "nuxt": r"__NUXT__|window\.__NUXT", "ld_json": r"application/ld\+json",
                     "react_root": r'id="root"|id="app"'}.items()})
    hits = [x for x in re.finditer(RX_TOA + r"[\"']?\s*[:=]\s*[\"']?(-?\d{1,3}\.\d{3,})", t)]
    print("SO_CAP_TOA", len(hits))
    for x in hits[:6]:
        s = max(0, x.start() - 40)
        print("  ~", re.sub(r"\s+", " ", t[s:x.end() + 30]))
    if o.tim:
        xs = list(re.finditer(o.tim, t, re.I))
        print("TIM", o.tim, len(xs))
        for x in xs[:o.n]:
            s = max(0, x.start() - o.rong)
            print("  ~", re.sub(r"\s+", " ", t[s:x.end() + o.rong]))
    if o.lk:
        lks = sorted(set(re.findall(r'href="([^"]*' + o.lk + r'[^"]*)"', t)))
        print("LIEN_KET", len(lks))
        for l in lks[:o.n]:
            print("  ", l)


if __name__ == "__main__":
    main()

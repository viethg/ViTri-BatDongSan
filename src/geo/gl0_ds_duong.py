"""geo_gl bước 1a: lấy danh sách trang theo đường (mua bán) từ sitemap guland (listing-mua-ban-road-1..4), lọc Đà Nẵng, TP. HCM.
Không lưu HTML/XML; chỉ ghi danh sách đường dẫn: data/raw/guland/ds_duong.csv (tp, url, loai_trang, quan_slug).
Chạy: python src/geo/gl0_ds_duong.py"""
import sys, re, os, csv, collections
sys.path.insert(0, "src/geo")
from gl_lay import lay

TP = {"DN": "-da-nang", "HCM": "-tp-ho-chi-minh"}
rows = []
for i in range(1, 5):
    t = lay(f"https://guland.vn/sitemap/listing-mua-ban-road-{i}.xml")
    L = re.findall(r"<loc>([^<]+)</loc>", t or "")
    print(f"road-{i}: {len(t or '')//1024} KB, {len(L)} duong dan", flush=True)
    for u in L:
        for tp, duoi in TP.items():
            if u.rstrip("/").endswith(duoi) and "-duong-" in u:
                m = re.match(r"https?://guland\.vn/(mua-ban-[a-z0-9-]+?)-duong-([a-z0-9-]+)-((?:quan|huyen|thi-xa|thanh-pho|phuong|xa)-[a-z0-9-]+)" + duoi + "$", u.rstrip("/"))
                rows.append({"tp": tp, "url": u, "loai_trang": m.group(1) if m else "", "quan_slug": m.group(3) if m else ""})
os.makedirs("data/raw/guland", exist_ok=True)
with open("data/raw/guland/ds_duong.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["tp", "url", "loai_trang", "quan_slug"]); w.writeheader(); w.writerows(rows)
for tp in TP:
    r = [x for x in rows if x["tp"] == tp]
    print(tp, len(r), "trang duong;", collections.Counter(x["loai_trang"] for x in r).most_common(6))

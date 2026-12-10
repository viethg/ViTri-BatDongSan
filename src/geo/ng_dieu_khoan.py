"""geo_ng — đọc trang điều khoản đã tải (đệm), bỏ thẻ, in các câu chứa từ khóa về thu thập/sao chép tự động.
Chạy: python src/geo/ng_dieu_khoan.py <url> [regex]"""
import sys, re, html
sys.path.insert(0, "src/geo")
from ng_lay import lay
t, ma = lay(sys.argv[1])
print("MA", ma)
if t:
    s = html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S))
    s = re.sub(r"<[^>]+>", " ", s); s = re.sub(r"\s+", " ", s).replace("\xa0", " ")
    rx = sys.argv[2] if len(sys.argv) > 2 else r"tự động|robot|phần mềm|công cụ|thu thập|sao chép|trích xuất|khai thác|crawl|scrap|spider|tải về|lưu trữ"
    cau = re.split(r"(?<=[\.;:])\s+", s)
    seen = 0
    for c in cau:
        if re.search(rx, c, re.I) and len(c) < 700:
            print("-", c.strip()[:500]); seen += 1
            if seen >= 15: break

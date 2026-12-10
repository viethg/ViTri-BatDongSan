"""geo_ng phần C — myoceancity.vn (MOC): mẫu nhỏ 2 tòa / dự án (ĐT1 = p1, ĐT7 = p2, ĐT17 = p3).
Đếm ô căn khách (không đăng nhập) xem được, trạng thái (màu), có giá không, thuộc tính trục căn.
Chạy: python src/geo/ng_moc.py   Ra: data/raw/geo_ng/mau_moc_truc_can.csv (thuộc tính trục căn, không có thông tin người)."""
import sys, re, csv, hashlib, collections
sys.path.insert(0, "src/geo")
from ng_lay import lay
MAU = {"#ff2600": "da_ban", "#f5e10a": "doc_quyen", "#0085f0": "con_hang"}
DT = {"p1": "ĐT1", "p2": "ĐT7", "p3": "ĐT17"}
rows = []
for p, dt in DT.items():
    t, _ = lay(f"https://myoceancity.vn/project/{p}.html")
    bs = sorted(set(re.findall(r"/project/" + p + r"/b(\d+)\.html", t)))[:2]
    for b in bs:
        h, c = lay(f"https://myoceancity.vn/project/{p}/b{b}.html")
        if not h:
            print(dt, b, c); continue
        tds = re.findall(r'<td code="([^"]*)" floor="([^"]*)"[^>]*style="background:(#[0-9a-fA-F]{6});"', h)
        tt = collections.Counter(MAU.get(x[2].lower(), x[2]) for x in tds)
        gia = len(re.findall(r"\d[\d,\.]*\s*(?:tỷ|triệu)", re.sub(r"<script.*?</script>", "", h, flags=re.S)))
        truc = []
        for khoi in h.split('["code"]=>')[1:]:
            khoi = khoi[:1500]
            g = lambda k: (re.search(r'\["' + k + r'"\]=>\s*string\(\d+\)\s*"([^"]*)"', khoi) or [None, ""])[1]
            m = re.match(r'\s*string\(\d+\)\s*"([^"]*)"', khoi)
            if m and g("DT_TT"):
                truc.append((m.group(1), g("bedroom_id"), g("home_direction_id"), g("DT_TT"), g("DT_Tim"), g("view_id")))
        truc = list(dict.fromkeys(truc))
        ten = re.search(r"<title>(.*?)</title>", h).group(1).replace("Bảng hàng - ", "")
        print(dt, "toa", b, "o_can", len(tds), dict(tt), "so_cum_gia", gia, "truc_can", len(truc), "thu_cap", h.count('class="status_fund_type"'))
        for x in truc[:5]:
            rows.append(dict(dt=dt, toa_id=b, truc=x[0], phong_ngu_id=x[1], huong_id=x[2], dt_thong_thuy=x[3], dt_tim_tuong=x[4], view_id=x[5]))
with open("data/raw/geo_ng/mau_moc_truc_can.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["dt", "toa_id", "truc", "phong_ngu_id", "huong_id", "dt_thong_thuy", "dt_tim_tuong", "view_id"])
    w.writeheader(); w.writerows(rows)
print("truc can ghi", len(rows))

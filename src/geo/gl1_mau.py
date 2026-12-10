"""geo_gl bước 1b: mẫu 100 tin có tọa độ mỗi thành phố (ĐN, TP. HCM) từ TRANG THEO ĐƯỜNG guland (đường chọn ngẫu nhiên seed 42).
- Chỉ dùng trang đường dạng có quận (địa chỉ cũ): mua-ban-bat-dong-san-duong-<đường>-<quận>-<tp>. Đường của trang = đường tham chiếu.
- Mỗi đường lấy tối đa 5 thẻ có tọa độ (để có nhiều đường); dừng khi đủ 100 tin hoặc đã thăm 80 trang của thành phố.
- Không lưu HTML. Chỉ ghi: mã tin, lat, lon, đường/phường/quận (địa chỉ cũ trong thẻ), địa chỉ mới, loại BĐS, diện tích, giá,
  ngày đăng (dạng "x ngày trước" như trang hiển thị), đặc điểm (mặt tiền/hẻm...), đường dẫn tin, trang đường nguồn.
  KHÔNG ghi tên, số điện thoại, ảnh, hồ sơ người đăng (khối hồ sơ bị bỏ khi tách thẻ).
- Ghi từng trang ngay: data/raw/guland/gl_mau.csv (tin), data/raw/guland/gl_da_tham.csv (trang đã thăm). Chạy lại thì bỏ qua trang đã thăm.
Chạy: python src/geo/gl1_mau.py
"""
import sys, os, re, csv, html, random
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
from street_norm import norm_key
from gl_lay import lay, DungNgay

K_TP, K_DUONG, MAX_TRANG = 100, 5, 250
F_TIN, F_THAM = "data/raw/guland/gl_mau.csv", "data/raw/guland/gl_da_tham.csv"
COT = ["tp", "trang_duong", "duong_trang_key", "ma_tin", "lat", "lon", "dia_chi_cu", "dia_chi_moi", "loai", "dac_diem",
       "dien_tich", "gia", "ngay_dang", "url"]


def sach(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def slug_duong(dc):
    m = re.match(r"\s*(?:Đường|Phố)\s+(.+?)\s*,", dc or "")
    return norm_key(m.group(1)).replace(" ", "-") if m else None


def the(t):
    out = []
    for blk in t.split('class="c-sdb-card__wrap"')[1:]:
        ma = re.search(r"Mã tin:\s*<b>(\d+)</b>", blk)
        if not ma:
            continue
        toa = re.search(r"/ban-do-gia\?lat=(-?[\d\.]+)&(?:amp;)?lng=(-?[\d\.]+)", blk)
        tle = re.search(r'c-sdb-card__tle">\s*<a href="([^"]+)"', blk)
        adr = [sach(x) for x in re.findall(r'data-type-adr">(.*?)</div>', blk, re.S)]
        cu = next((a for a in adr if re.search(r"Quận|Huyện|Thị xã", a)), "")
        moi = next((a for a in adr if "(Mới)" in a), "")
        inf = [sach(x) for x in re.findall(r'sdb-inf-data[^"]*"><b>(.*?)</b>', blk, re.S)]
        spc = re.search(r'c-sdb-card__spc">(.*?)</div>', blk, re.S)
        dd = [sach(x) for x in re.findall(r"<a[^>]*>(.*?)</a>", spc.group(1), re.S)] if spc else []
        # ngày: chỉ lấy cụm "x ... trước" trong khối hồ sơ, KHÔNG lấy tên/số điện thoại
        ng = re.search(r"<span>\s*(\d+\s*(?:giây|phút|giờ|ngày|tuần|tháng|năm)\s*trước)\s*</span>", blk)
        out.append(dict(ma_tin=ma.group(1), lat=toa.group(1) if toa else "", lon=toa.group(2) if toa else "",
                        dia_chi_cu=cu, dia_chi_moi=moi, loai=dd[0] if dd else "", dac_diem="; ".join(dd),
                        dien_tich=next((x for x in inf if x.endswith("m²")), ""), gia=inf[0] if inf else "",
                        ngay_dang=ng.group(1) if ng else "", url=tle.group(1) if tle else ""))
    return out


def main():
    os.makedirs("data/raw/guland", exist_ok=True)
    ds = list(csv.DictReader(open("data/raw/guland/ds_duong.csv", encoding="utf-8-sig")))
    da_tham = {r["url"] for r in csv.DictReader(open(F_THAM, encoding="utf-8-sig"))} if os.path.exists(F_THAM) else set()
    tin = list(csv.DictReader(open(F_TIN, encoding="utf-8-sig"))) if os.path.exists(F_TIN) else []
    moi_tin, moi_tham = not os.path.exists(F_TIN), not os.path.exists(F_THAM)
    ft = open(F_TIN, "a", encoding="utf-8-sig", newline=""); wt = csv.DictWriter(ft, fieldnames=COT)
    fh = open(F_THAM, "a", encoding="utf-8-sig", newline=""); wh = csv.DictWriter(fh, fieldnames=["tp", "url", "ma", "n_the", "n_co_toa", "n_ghi", "n_khop", "n_khop_co_toa"])
    if moi_tin: wt.writeheader()
    if moi_tham: wh.writeheader()
    try:
        for tp in ("DN", "HCM"):
            dsd = sorted(x["url"] for x in ds if x["tp"] == tp and x["loai_trang"] == "mua-ban-bat-dong-san" and x["quan_slug"])
            # v1 (80 + 9 trang đầu) đã thăm với cách lọc sai → bỏ qua, không tải lại
            random.Random(42).shuffle(dsd)
            n_tin = sum(1 for x in tin if x["tp"] == tp); n_trang = sum(1 for u in da_tham if u in set(dsd))
            ma_da = {x["ma_tin"] for x in tin if x["tp"] == tp}
            for u in dsd:
                if n_tin >= K_TP or n_trang >= MAX_TRANG:
                    break
                if u in da_tham:
                    continue
                t = lay(u); n_trang += 1
                if t is None:
                    wh.writerow({"tp": tp, "url": u, "ma": 404, "n_the": 0, "n_co_toa": 0, "n_ghi": 0}); fh.flush(); continue
                th = the(t); t = None
                duoi = u.split("guland.vn/mua-ban-bat-dong-san-duong-", 1)[-1]
                khop = []
                for x in th:
                    sl = [z for z in (slug_duong(x["dia_chi_cu"]), slug_duong(x["dia_chi_moi"])) if z]
                    z = next((z for z in sl if duoi.startswith(z + "-")), None)
                    if z:
                        x["duong_trang_key"] = z.replace("-", " "); khop.append(x)
                co = [x for x in khop if x["lat"] and x["ma_tin"] not in ma_da][:min(K_DUONG, K_TP - n_tin)]
                for x in co:
                    x.update(tp=tp, trang_duong=u); wt.writerow(x); ma_da.add(x["ma_tin"])
                ft.flush()
                wh.writerow({"tp": tp, "url": u, "ma": 200, "n_the": len(th), "n_co_toa": sum(bool(x["lat"]) for x in th), "n_ghi": len(co),
                             "n_khop": len(khop), "n_khop_co_toa": sum(bool(x["lat"]) for x in khop)}); fh.flush()
                n_tin += len(co)
                print(tp, f"trang {n_trang}: the {len(th)}, khop duong {len(khop)}, khop co toa {sum(bool(x['lat']) for x in khop)}, ghi {len(co)}, tong {n_tin}", flush=True)
            print(tp, "XONG: tin", n_tin, "trang", n_trang, flush=True)
    except DungNgay as e:
        print("DUNG NGAY:", e, flush=True); sys.exit(2)
    finally:
        ft.close(); fh.close()


if __name__ == "__main__":
    main()

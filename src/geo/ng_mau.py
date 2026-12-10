"""geo_ng — lấy mẫu nhỏ tin rao có tọa độ (≤ 30 tin / trang / thành phố) để kiểm chất lượng tọa độ.
Chạy: python src/geo/ng_mau.py <trang> [so_tin=30]
Ra: data/raw/geo_ng/mau_<trang>.csv (ngoài git). Chỉ giữ: ma_tin, tp, lat, lon, vi_tri (chữ địa chỉ trong tin),
    tieu_de_duong (tên đường trích từ tiêu đề nếu có), loai, dien_tich, gia, ngay. KHÔNG lưu tên, số điện thoại, ảnh người đăng.
Đệm trang ở data/raw/geo_ng/<tên miền>/ → chạy lại không tải lại.
"""
import sys, re, csv, os, html
sys.path.insert(0, "src/geo")
from ng_lay import lay

COT = ["trang", "tp", "ma_tin", "lat", "lon", "vi_tri", "tieu_de_duong", "loai", "dien_tich", "gia", "ngay", "url"]
RX_DUONG = re.compile(r"(?:đường|mặt tiền|mặt phố|phố|MT|kiệt|hẻm|ngõ)\s+((?:[A-ZĐÂĂÊÔƠƯÁÀẢÃẠ][\wÀ-ỹ]*\s?){1,4})", re.U)


def sach(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def duong_tu_tieu_de(t):
    m = RX_DUONG.search(t or "")
    return m.group(1).strip() if m else ""


# ---------- cafeland ----------
def cafeland_ds(tp, k):
    s = {"DN": "da-nang", "HCM": "ho-chi-minh", "HN": "ha-noi"}[tp]
    lks = []
    for p in ("", "page-2/"):
        t, c = lay(f"https://nhadat.cafeland.vn/nha-dat-ban-tai-{s}/{p}")
        if not t:
            print(tp, "ds", c); continue
        for u in re.findall(r'<a href="(https://nhadat\.cafeland\.vn/[a-z0-9-]+-\d{6,}\.html)"[^>]*class="realTitle"', t):
            if u not in lks:
                lks.append(u)
        if len(lks) >= k:
            break
    return lks[:k]


def cafeland_ct(u, t):
    m = re.search(r"maps\.google\.com/maps\?q=(-?\d+\.\d+),(-?\d+\.\d+)", t)
    vt = re.search(r"Vị trí:\s*(.*?)</div>", t, re.S)
    tt = re.search(r"<title>(.*?)</title>", t, re.S)
    loai = re.search(r"Loại địa ốc(?:\s|<[^>]+>)*([^<]+)", t)
    dt = re.search(r"Diện tích\s*</div>\s*<div[^>]*>(.*?)</div>", t, re.S)
    gia = re.search(r"Giá\s*</div>\s*<div[^>]*>(.*?)</div>", t, re.S)
    ngay = re.search(r"Ngày đăng:\s*([\d\-/]+)", t)
    return dict(ma_tin=re.search(r"-(\d{6,})\.html", u).group(1),
                lat=m.group(1) if m else "", lon=m.group(2) if m else "",
                vi_tri=sach(vt.group(1)).replace("Lưu tin", "").strip() if vt else "", tieu_de_duong=duong_tu_tieu_de(sach(tt.group(1)) if tt else ""),
                loai=sach(loai.group(1))[:60] if loai else "", dien_tich=sach(dt.group(1))[:30] if dt else "",
                gia=sach(gia.group(1))[:30] if gia else "", ngay=ngay.group(1) if ngay else "")


TRANG = {"cafeland": (cafeland_ds, cafeland_ct)}


# ---------- guland: đọc thẳng thẻ tin ở trang danh sách (không mở trang chi tiết) ----------
GL_TP = {"DN": "da-nang", "HCM": "tp-ho-chi-minh", "HN": "ha-noi"}  # "ho-chi-minh" chuyển về trang toàn quốc


def guland_the(t):
    """Tách thẻ tin; trả list dict (bỏ khối hồ sơ người đăng, không giữ)."""
    out = []
    for blk in t.split('class="c-sdb-card__wrap"')[1:]:
        ma = re.search(r"Mã tin:\s*<b>(\d+)</b>", blk)
        if not ma:
            continue
        toa = re.search(r"/ban-do-gia\?lat=(-?[\d\.]+)&(?:amp;)?lng=(-?[\d\.]+)", blk)
        tle = re.search(r'c-sdb-card__tle">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
        adr = [sach(x) for x in re.findall(r'data-type-adr">(.*?)</div>', blk, re.S)]
        cu = next((a for a in adr if "Quận" in a or "Huyện" in a or "Thị xã" in a), "")
        moi = next((a for a in adr if "(Mới)" in a), "")
        inf = [sach(x) for x in re.findall(r'sdb-inf-data[^"]*"><b>(.*?)</b>', blk, re.S)]
        dt = next((x for x in inf if x.endswith("m²")), "")
        gia = inf[0] if inf else ""
        loai = re.search(r'Đặc điểm BĐS:\s*</span>\s*<a[^>]*>(.*?)</a>', blk, re.S)
        out.append(dict(ma_tin=ma.group(1), lat=toa.group(1) if toa else "", lon=toa.group(2) if toa else "",
                        vi_tri=cu or moi, tieu_de_duong=moi, loai=sach(loai.group(1)) if loai else "",
                        dien_tich=dt, gia=gia, ngay="", url=tle.group(1) if tle else ""))
    return out


def guland_main(k=30, k_duong=8, n_duong=2, chi_tp=None):
    f = "data/raw/geo_ng/mau_guland.csv"
    moi = not os.path.exists(f)
    da = set() if moi else {(r["tp"], r["ma_tin"]) for r in csv.DictReader(open(f, encoding="utf-8-sig"))}
    tk = []
    with open(f, "a", encoding="utf-8-sig", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=COT + ["nhom"])
        if moi:
            w.writeheader()
        for tp, s in GL_TP.items():
            if chi_tp and tp != chi_tp:
                continue
            n_the = n_toa = 0; lay_tp = sum(1 for x in da if x[0] == tp)
            t, c = lay(f"https://guland.vn/mua-ban-bat-dong-san-{s}")
            if not t:
                print(tp, c); continue
            the = guland_the(t)
            n_the += len(the); n_toa += sum(bool(x["lat"]) for x in the)
            # trang theo đường: lấy liên kết đường (địa chỉ cũ, có quận) của các thẻ đầu
            lk_duong = []
            for blk in t.split('class="c-sdb-card__wrap"')[1:]:
                for l in re.findall(r'href="(/mua-ban-[a-z0-9-]+-duong-[a-z0-9-]+-(?:quan|huyen|thi-xa)-[a-z0-9-]+)"', blk):
                    if l not in lk_duong:
                        lk_duong.append(l)
            lk_duong.sort(key=lambda l: 0 if "-quan-" in l else 1)
            nhom_ds = []
            for l in lk_duong[:n_duong]:
                td, c = lay("https://guland.vn" + l)
                if not td:
                    print(tp, "duong", c); continue
                th = guland_the(td); n_the += len(th); n_toa += sum(bool(x["lat"]) for x in th)
                nhom_ds.append((l, [x for x in th if x["lat"]][:k_duong]))
            ds = [("chung", x) for x in the if x["lat"]]
            chon = [(l, x) for l, xs in nhom_ds for x in xs]
            chon += ds[: max(0, k - len(chon))]
            for nhom, x in chon[:k]:
                if (tp, x["ma_tin"]) in da:
                    continue
                x.update(trang="guland", tp=tp, nhom=nhom); w.writerow(x); da.add((tp, x["ma_tin"]))
            fo.flush()
            print(tp, "the_doc", n_the, "the_co_toa", n_toa, "ghi_mau", min(k, len(chon)), "duong", [l for l, _ in nhom_ds], flush=True)


def main():
    ten = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    if ten == "guland":
        if len(sys.argv) > 3:  # bổ sung một thành phố, không lấy trang đường: ng_mau.py guland 20 HCM
            return guland_main(k, n_duong=0, chi_tp=sys.argv[3])
        return guland_main(k)
    ds, ct = TRANG[ten]
    f = f"data/raw/geo_ng/mau_{ten}.csv"
    da = set()
    if os.path.exists(f):
        da = {r["url"] for r in csv.DictReader(open(f, encoding="utf-8-sig"))}
    moi = not os.path.exists(f)
    with open(f, "a", encoding="utf-8-sig", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=COT)
        if moi:
            w.writeheader()
        for tp in ("DN", "HCM", "HN"):
            lks = ds(tp, k)
            n = co = 0
            for u in lks:
                if u in da:
                    continue
                t, c = lay(u)
                if not t:
                    print(tp, c, u[-40:]); continue
                r = ct(u, t); r.update(trang=ten, tp=tp, url=u)
                w.writerow(r); fo.flush()
                n += 1; co += bool(r["lat"])
            print(tp, "lien_ket", len(lks), "moi", n, "co_toa", co, flush=True)


if __name__ == "__main__":
    main()

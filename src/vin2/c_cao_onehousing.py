# vin2_c: cào tin BÁN CĂN HỘ thuộc các đại đô thị chủ đầu tư V trên onehousing.vn (nguồn chính).
# Cách lấy: trang HTML /mua-ban-can-ho-chung-cu?page=N (dữ liệu nằm sẵn trong __NEXT_DATA__ do máy chủ dựng);
# KHÔNG gọi API api.onehousing.vn/onehousing-channel/... vì robots.txt của onehousing.vn có "Disallow: /onehousing-channel/".
# Trang chi tiết /bds/<slug>.<mã> (không bị Disallow) để lấy pháp lý, giá gồm phí môi giới, bàn giao...
# Chạy từ thư mục gốc:  python src/vin2/c_cao_onehousing.py [--thu 30] [--roi-homedy]
import os, sys, re, json, math, time, argparse, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c_cao_lib import Phien, KhoGhi, DungNguon, bay_gio

GOC_URL = "https://onehousing.vn"
DS_URL = GOC_URL + "/mua-ban-can-ho-chung-cu"
CRAWL_DELAY = 0  # robots.txt không có Crawl-delay cho User-agent: *


def next_data(html):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    return json.loads(m.group(1)) if m else None


def la_V(x):
    return (x.get("project_name") or "").strip().lower().startswith("vinhomes")


def la_can_ho(x):
    pt = x.get("property_type") or []
    pt = pt if isinstance(pt, list) else [pt]
    return any(str(t) in ("Chung cư", "APARTMENT") for t in pt)


def ms_iso(v):
    try:
        return datetime.datetime.fromtimestamp(int(v) / 1000).isoformat(timespec="seconds")
    except Exception:
        return None


def ban_ghi(ds, ct, url, tieu_de):
    """ds: mục ở trang danh sách; ct: property ở trang chi tiết (có thể rỗng)."""
    g = {**ds, **(ct or {})}
    gmin, gmax = g.get("min_selling_price"), g.get("max_selling_price")
    amin, amax = g.get("min_area"), g.get("max_area")
    ptam = g.get("number_of_bathrooms")
    ptam = ptam[0] if isinstance(ptam, list) and ptam else (ptam if not isinstance(ptam, list) else None)
    gia_ref = g.get("reference_selling_price_type") or ""
    geo = g.get("geolocation") or {}
    return {
        "nguon": "onehousing", "ma_tin": g.get("inventory_code"), "url": url, "tieu_de": tieu_de, "mo_ta": None,
        "gia_vnd": gmin if gmin == gmax else None, "gia_text": f"{gmin}" if gmin == gmax else f"{gmin}-{gmax}",
        "dien_tich": amin if amin == amax else None, "loai_dien_tich": None,  # trang không ghi thông thủy/tim tường
        "dai_do_thi": g.get("project_name"), "phan_khu": g.get("sector_name"), "toa": g.get("block_name"),
        "tang": g.get("floor_number"), "ma_can": g.get("property_code"),
        "huong_cua": None, "huong_ban_cong": ", ".join(g.get("directions") or []) or None,  # trang hiển thị "Hướng ban công"
        "phong_ngu": g.get("number_of_bedrooms"), "phong_tam": ptam, "noi_that": g.get("furniture_status"),
        "phap_ly": g.get("legal_status"), "ngay_dang": None, "ngay_cap_nhat": ms_iso(g.get("last_modified_date")),
        "ngay_cao": bay_gio(),
        "phi_moi_gioi": (True if "bao gồm phí môi giới" in gia_ref.lower() and "chưa bao gồm phí môi giới" not in gia_ref.lower()
                         else (False if gia_ref else None)),
        "them": {
            "gia_ghi_chu": gia_ref or None, "don_gia": g.get("min_unit_price"), "so_pn_hien_thi": g.get("number_of_bedrooms_displays"),
            "vi_tri_can": g.get("positions"), "tam_nhin": g.get("views"), "ban_giao": g.get("handover_status"),
            "thoi_diem_ban_giao": g.get("handover_date"), "hien_trang": g.get("usage_type"), "vay": g.get("mortgage_status"),
            "cat_lo": g.get("sell_for_cut_losses"), "ban_gap": g.get("urgent_sale"), "danh_gia_gia": g.get("good_price"),
            "loai_giao_dich": g.get("classify"), "luot_xem": (g.get("view_count") or {}).get("count"),
            "quan": g.get("district"), "phuong": g.get("ward"), "tinh": g.get("province"),
            "lat": geo.get("lat_cdnt"), "lon": geo.get("long_cdnt"), "tin_xac_thuc": g.get("is_verified_listing"),
        },
    }


def chay(thu=None):
    kho = KhoGhi("onehousing", thu=bool(thu))
    ph = Phien("onehousing", crawl_delay=CRAWL_DELAY, log=kho.log)
    tt = kho.tt
    tt.setdefault("trang_xong", []); tt.setdefault("dem", {})
    kho.log(f"BẮT ĐẦU thư mục {kho.dir} | thử={thu} | đã có {len(kho.da_co)} tin")
    try:
        # ---- Pha 1: duyệt trang danh sách căn hộ, xếp hàng các tin V ----
        if not tt.get("pha1_xong"):
            so_trang = tt.get("so_trang")
            p = 1
            while True:
                if so_trang and p > so_trang:
                    break
                if p in tt["trang_xong"]:
                    p += 1; continue
                if thu and len(kho.doc_hang_doi()) >= thu:
                    break
                url = DS_URL if p == 1 else f"{DS_URL}?page={p}"
                r = ph.get(url)
                try:
                    nd = next_data(r.text)
                except ValueError:
                    nd = None
                if not nd:  # trang trả về không đủ (bảo trì, mạng chập chờn) → không coi là hết trang; chờ rồi thử lại
                    tt["loi_trang"] = tt.get("loi_trang", 0) + 1; kho.luu_tt()
                    if tt["loi_trang"] > 6:
                        raise DungNguon(f"trang danh sách không có dữ liệu nhiều lần ({url})")
                    kho.log(f"trang {p} không có __NEXT_DATA__ → chờ 5 phút thử lại"); time.sleep(300); continue
                inv = (nd or {}).get("props", {}).get("pageProps", {}).get("inventory") or {}
                data = inv.get("data") or []
                if not so_trang:
                    tong = (inv.get("meta") or {}).get("total") or 0
                    so_trang = tt["so_trang"] = math.ceil(tong / 20)
                    tt["tong_hien_thi"] = tong
                    kho.log(f"tổng căn hộ hiển thị {tong} → {so_trang} trang")
                hrefs = dict((h.rsplit(".", 1)[-1], h) for h in re.findall(r'href="(/bds/[^"]+)"', r.text))
                n_v = 0
                for x in data:
                    d = tt["dem"]
                    if not la_can_ho(x):
                        d["khong_can_ho"] = d.get("khong_can_ho", 0) + 1; continue
                    if not la_V(x):
                        d["khong_V"] = d.get("khong_V", 0) + 1; continue
                    ma = x.get("inventory_code"); h = hrefs.get(ma)
                    if not ma or not h:
                        d["thieu_ma_url"] = d.get("thieu_ma_url", 0) + 1; continue
                    x = {k: v for k, v in x.items() if k not in ("galleries", "images", "is_liked")}
                    kho.them_hang_doi({"ma_tin": ma, "url": GOC_URL + h, "ds": x}); n_v += 1
                tt["trang_xong"].append(p); kho.luu_tt()
                kho.log(f"trang {p}/{so_trang}: {len(data)} mục, {n_v} tin V")
                if not data:
                    break
                if thu and len(kho.doc_hang_doi()) >= thu:
                    break
                p += 1
            if not thu:
                tt["pha1_xong"] = True; kho.luu_tt()
        # ---- Pha 2: trang chi tiết ----
        hd = kho.doc_hang_doi()
        if thu:
            hd = hd[:thu]
        kho.log(f"hàng đợi chi tiết: {len(hd)} tin V (đã ghi {len(kho.da_co)})")
        for m in hd:
            if m["ma_tin"] in kho.da_co:
                continue
            ct, tieu_de = {}, None
            try:
                r = ph.get(m["url"])
                nd = next_data(r.text) or {}
                ct = nd.get("props", {}).get("pageProps", {}).get("property") or {}
                t = re.search(r"<title>(.*?)</title>", r.text, re.S)
                tieu_de = re.sub(r"\s+", " ", t.group(1)).strip() if t else None
                ct = {k: v for k, v in ct.items() if k not in ("images", "galleries", "legal_status_tooltip")}
            except DungNguon:
                raise
            except Exception as e:  # trang chi tiết lỗi (tin vừa gỡ...) → giữ dữ liệu danh sách
                kho.log(f"chi tiết lỗi {m['ma_tin']}: {e.__class__.__name__}")
                tt["dem"]["chi_tiet_loi"] = tt["dem"].get("chi_tiet_loi", 0) + 1
            kho.ghi_tin(ban_ghi(m["ds"], ct, m["url"], tieu_de))
        tt["so_luot_tai"] = tt.get("so_luot_tai", 0) + ph.so_luot
        kho.log(f"XONG: {len(kho.da_co)} tin; đếm bỏ qua {tt['dem']}; lượt tải phiên này {ph.so_luot}")
        if not thu:
            kho.xong()
        else:
            kho.luu_tt()
        return kho
    except DungNguon as e:
        tt["dung"] = str(e); kho.luu_tt()
        kho.log(f"DỪNG NGUỒN: {e}")
        return kho


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--thu", type=int, default=None, help="chạy thử N tin (thư mục _thu riêng)")
    ap.add_argument("--roi-homedy", action="store_true", help="xong OneHousing thì chạy Homedy (nối tiếp, không song song)")
    a = ap.parse_args()
    chay(a.thu)
    if a.roi_homedy:
        import c_cao_homedy
        c_cao_homedy.chay(a.thu)

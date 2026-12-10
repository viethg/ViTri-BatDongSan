# vin2_c: cào tin BÁN CĂN HỘ thuộc các đại đô thị chủ đầu tư V trên homedy.com (nguồn phụ).
# Cách lấy: trang HTML tĩnh /ban-can-ho-<dự án>[/pN] và trang chi tiết .../<slug>-es<ID> (robots.txt: Allow: /, không Crawl-delay).
# Không đọc khối người đăng (tên, ảnh, số điện thoại); mô tả được che SĐT/email trước khi ghi.
# Chạy từ thư mục gốc:  python src/vin2/c_cao_homedy.py [--thu 30]
import os, sys, re, html, unicodedata, argparse
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c_cao_lib import Phien, KhoGhi, DungNguon, bay_gio, GOC

GOC_URL = "https://homedy.com"
CRAWL_DELAY = 0


def slug(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def ds_du_an():
    """Danh sách slug thử: tên đại đô thị V trong bảng ánh xạ (+ biến thể bỏ phần trong ngoặc). Slug sai → trang 404, bỏ qua."""
    bd = pd.read_csv(os.path.join(GOC, "data", "labels", "vin", "ban_do_ten.csv"))
    ten = (bd.groupby("dai_do_thi")["so_tin_sau_pheu"].sum().sort_values(ascending=False).index.tolist())
    out = []
    for t in ten:
        for v in (t, re.sub(r"\s*\(.*?\)", "", t)):
            sl = slug(v)
            if sl not in [o[1] for o in out]:
                out.append((t, sl))
    return out


def txt(s):
    s = re.sub(r"<br\s*/?>", "\n", s or "", flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"[ \t\r\f\v]+", " ", re.sub(r"\n\s*", "\n", s)).strip()


def gia_vnd(s):
    if not s:
        return None
    m = re.search(r"([\d.,]+)\s*(tỷ|triệu|nghìn|ngàn)", s.lower())
    if not m:
        return None
    so = float(m.group(1).replace(".", "").replace(",", "."))
    return int(round(so * {"tỷ": 1e9, "triệu": 1e6, "nghìn": 1e3, "ngàn": 1e3}[m.group(2)]))


def so(s):
    m = re.search(r"[\d.,]+", s or "")
    if not m:
        return None
    v = m.group(0)
    v = v.replace(".", "").replace(",", ".") if "," in v else v
    try:
        return float(v)
    except ValueError:
        return None


def doc_chi_tiet(h):
    """Chỉ đọc các khối thông tin bất động sản; bỏ qua khối người đăng."""
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    short = {txt(a): re.sub(r"\s+", " ", txt(b)) for a, b in re.findall(
        r'<div class="short-item">\s*<span>(.*?)</span>\s*<strong>(.*?)</strong>', h, re.S)}
    em = re.search(r'<div class="short-item">.*?<em>(.*?)</em>', h, re.S)
    mo_ta = re.search(r'<div class="description readmore"[^>]*>(.*?)</div>', h, re.S)
    attrs = {txt(a): txt(b) for a, b in re.findall(
        r'<div class="product-attributes--item">\s*<span>(.*?)</span>\s*<span>(.*?)</span>', h, re.S)}
    info = {txt(a): txt(b) for a, b in re.findall(
        r'<p class="lb-code">(.*?)</p>\s*<p class="code">(.*?)</p>', h, re.S)}
    dc = re.search(r'<div class="address">\s*<a [^>]*>(.*?)</a>', h, re.S)
    return {"tieu_de": txt(h1.group(1)) if h1 else None, "short": short,
            "mo_ta": txt(mo_ta.group(1)) if mo_ta else None, "attrs": attrs, "info": info,
            "don_gia": re.sub(r"\s+", " ", txt(em.group(1))) if em else None,
            "du_an_text": txt(dc.group(1)) if dc else None}


def lay(d, *keys):
    for k in keys:
        for kk, v in d.items():
            if kk.lower() == k.lower() and v:
                return v
    return None


def ban_ghi(ct, url, ddt):
    a, inf, sh = ct["attrs"], ct["info"], ct["short"]
    ma = inf.get("ID tin") or (re.search(r"-es(\d+)$", url) or [None, None])[1]
    gt = lay(sh, "Giá")
    dt = lay(sh, "Diện tích")
    return {
        "nguon": "homedy", "ma_tin": str(ma), "url": url, "tieu_de": ct["tieu_de"], "mo_ta": ct["mo_ta"],
        "gia_vnd": gia_vnd(gt), "gia_text": gt, "dien_tich": so(dt),
        "loai_dien_tich": ("thông thủy" if "thông thủy" in (dt or "").lower() else ("tim tường" if "tim tường" in (dt or "").lower() else None)),
        "dai_do_thi": ddt, "phan_khu": lay(a, "Phân khu"), "toa": lay(a, "Tòa", "Toà", "Block"), "tang": lay(a, "Tầng", "Tầng số"),
        "ma_can": lay(a, "Mã căn"), "huong_cua": lay(a, "Hướng cửa", "Hướng nhà", "Hướng cửa chính"),
        "huong_ban_cong": lay(a, "Hướng ban công"), "phong_ngu": so(lay(a, "Phòng ngủ", "Số phòng ngủ")),
        "phong_tam": so(lay(a, "Phòng tắm", "Phòng vệ sinh", "Số phòng vệ sinh", "Số toilet", "Toilet")),
        "noi_that": lay(a, "Nội thất", "Tình trạng nội thất"), "phap_ly": lay(a, "Pháp lý", "Giấy tờ pháp lý", "Tình trạng pháp lý"),
        "ngay_dang": inf.get("Ngày đăng"), "ngay_cap_nhat": None, "ngay_cao": bay_gio(), "phi_moi_gioi": None,
        "them": {"ngay_het_han": inf.get("Ngày hết hạn"), "loai_tin": inf.get("Loại tin"), "loai_hinh": lay(a, "Loại hình"),
                 "don_gia_text": ct["don_gia"], "du_an_text": ct["du_an_text"],
                 "thuoc_tinh_khac": {k: v for k, v in a.items() if k not in ("Loại hình",)}},
    }


def chay(thu=None):
    kho = KhoGhi("homedy", thu=bool(thu))
    ph = Phien("homedy", crawl_delay=CRAWL_DELAY, log=kho.log)
    tt = kho.tt
    tt.setdefault("du_an_xong", []); tt.setdefault("dem", {}); tt.setdefault("so_hien_thi", {})
    kho.log(f"BẮT ĐẦU thư mục {kho.dir} | thử={thu} | đã có {len(kho.da_co)} tin")
    try:
        # ---- Pha 1: trang danh sách theo dự án ----
        if not tt.get("pha1_xong"):
            for ddt, sl in ds_du_an():
                if sl in tt["du_an_xong"]:
                    continue
                goc = f"{GOC_URL}/ban-can-ho-{sl}"
                p, seen = tt.get("dang_" + sl, 1), set()
                while True:
                    url = goc if p == 1 else f"{goc}/p{p}"
                    r = ph.get(url)
                    if "/error/" in r.url or r.status_code == 404:
                        if p == 1:
                            tt["dem"]["slug_404"] = tt["dem"].get("slug_404", 0) + 1
                        break
                    if p == 1:
                        m = re.search(r"Có\s*([\d.]+)\s*C", html.unescape(r.text))
                        tt["so_hien_thi"][ddt + " | " + sl] = int(m.group(1).replace(".", "")) if m else None
                    items = list(dict.fromkeys(re.findall(rf'href="(/ban-can-ho-{re.escape(sl)}/[^"]+-es\d+)"', r.text)))
                    moi = [i for i in items if i not in seen]
                    for i in moi:
                        seen.add(i)
                        kho.them_hang_doi({"ma_tin": re.search(r"-es(\d+)$", i).group(1), "url": GOC_URL + i, "ddt": ddt})
                    kho.log(f"{sl} trang {p}: {len(moi)} tin mới")
                    tt["dang_" + sl] = p + 1; kho.luu_tt()
                    if not moi or f"/ban-can-ho-{sl}/p{p+1}" not in r.text:
                        break
                    if thu and len(kho.doc_hang_doi()) >= thu:
                        break
                    p += 1
                tt["du_an_xong"].append(sl); kho.luu_tt()
                if thu and len(kho.doc_hang_doi()) >= thu:
                    break
            if not thu:
                tt["pha1_xong"] = True; kho.luu_tt()
        # ---- Pha 2: chi tiết ----
        hd = kho.doc_hang_doi()
        if thu:
            hd = hd[:thu]
        kho.log(f"hàng đợi chi tiết: {len(hd)} (đã ghi {len(kho.da_co)}); số hiển thị theo dự án: {tt['so_hien_thi']}")
        bo = set(tt.get("bo_qua", []))
        for m in hd:
            if m["ma_tin"] in kho.da_co or m["ma_tin"] in bo:
                continue
            r = ph.get(m["url"])
            if "/error/" in r.url or r.status_code == 404:
                tt["dem"]["chi_tiet_404"] = tt["dem"].get("chi_tiet_404", 0) + 1; bo.add(m["ma_tin"]); continue
            rec = ban_ghi(doc_chi_tiet(r.text), m["url"], m["ddt"])
            lt, lh = (rec["them"]["loai_tin"] or ""), (rec["them"]["loai_hinh"] or "")
            if lt and lt != "Bán":
                tt["dem"]["khong_ban"] = tt["dem"].get("khong_ban", 0) + 1; bo.add(m["ma_tin"])
            elif lh and "căn hộ" not in lh.lower():
                k = "loai_" + slug(lh); tt["dem"][k] = tt["dem"].get(k, 0) + 1; bo.add(m["ma_tin"])
            else:
                kho.ghi_tin(rec)
            tt["bo_qua"] = sorted(bo); kho.luu_tt()
        kho.log(f"XONG: {len(kho.da_co)} tin; đếm bỏ qua {tt['dem']}; lượt tải phiên này {ph.so_luot}")
        if not thu:
            kho.xong()
        return kho
    except DungNguon as e:
        tt["dung"] = str(e); kho.luu_tt()
        kho.log(f"DỪNG NGUỒN: {e}")
        return kho


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--thu", type=int, default=None)
    chay(ap.parse_args().thu)

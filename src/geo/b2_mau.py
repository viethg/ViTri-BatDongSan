"""geo_b B2 — lấy mẫu tin chi tiết (Homedy, Meeyland) để kiểm tọa độ có phải của TỪNG TIN không.
Chạy từ thư mục gốc:  python src/geo/b2_mau.py [--n 15]
- Dùng b2_lay.lay (≤ 20 lượt/tên miền, ≥ 5 giây; có bộ nhớ đệm → chạy lại không tải lại).
- Chỉ ghi: mã tin, url, tiêu đề (che SĐT/email), phường/quận, tên đường trích được, vĩ độ, kinh độ, cờ.
  KHÔNG ghi tên/SĐT/ảnh người đăng.
Ra: results/geo/b2_mau_tin.csv ; cập nhật results/geo/b_trang_thai.json
"""
import sys, os, re, json, argparse, datetime
sys.path.insert(0, "src/geo"); sys.path.insert(0, "src/lib")
import pandas as pd
from b2_lay import lay, _doc_dem
from urllib.parse import urljoin

RX_SDT = re.compile(r"(?<![\w])\+?\d(?:[ .\-]?\d){7,}(?![\w])")
RX_EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")
def che(s):
    return RX_EMAIL.sub("[email]", RX_SDT.sub("[sdt]", s or ""))

TT = "results/geo/b_trang_thai.json"
def trang_thai(buoc, gt):
    try:
        d = json.load(open(TT, encoding="utf-8"))
    except Exception:
        d = {}
    d.setdefault("buoc", {})[buoc] = gt
    d["cap_nhat"] = datetime.datetime.now().isoformat(timespec="seconds")
    tmp = TT + ".tmp"; json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(tmp, TT)

def con_luot(mien):
    return 20 - _doc_dem().get(mien, {}).get("n", 0)

def homedy(n):
    ds, _ = lay("https://homedy.com/ban-nha-dat-da-nang")
    links = list(dict.fromkeys(re.findall(r'href="(/ban-[^"]*?-es\d+)"', ds or "")))
    # chỉ nhà đất (bỏ căn hộ: mục tiêu B2 ưu tiên nhà đất; căn hộ có tọa độ dự án)
    links = [l for l in links if not l.startswith("/ban-can-ho")] + [l for l in links if l.startswith("/ban-can-ho")]
    out = []
    for l in links:
        if len(out) >= n or con_luot("homedy.com") <= 1:
            break
        u = urljoin("https://homedy.com", l)
        t, m = lay(u)
        if not t:
            out.append({"nguon": "homedy", "url": u, "ma": m}); continue
        la = re.search(r"var _latitude = Number\(([-\d.]+)\)", t); lo = re.search(r"var _longtitude = Number\(([-\d.]+)\)", t)
        tit = re.search(r"<title>(.*?)</title>", t, re.S)
        # KHÔNG lấy các trường "name" trong JSON-LD: có chứa tên người/công ty (đã gặp 05/12, xóa khỏi file)
        out.append({"nguon": "homedy", "ma_tin": re.search(r"es(\d+)$", l).group(1), "url": u, "ma": m,
                    "tieu_de": che(tit.group(1).strip() if tit else ""), "vi_tri_chu": None,
                    "lat": float(la.group(1)) if la else None, "lon": float(lo.group(1)) if lo else None,
                    "loai": "can_ho" if l.startswith("/ban-can-ho") else "nha_dat"})
    return out

def meeyland(n):
    from b2_meey_dv import doc, dv, props
    ds, _ = lay("https://meeyland.com/mua-ban-nha-dat-da-nang")
    f = None
    links = list(dict.fromkeys(re.findall(r'href="(/ban-[a-z0-9\-]+-da-nang-p\d+/\d+)"', ds or "")))
    out = []
    for l in links:
        if len(out) >= n or con_luot("meeyland.com") <= 1:
            break
        u = urljoin("https://meeyland.com", l)
        t, m = lay(u)
        if not t:
            out.append({"nguon": "meeyland", "url": u, "ma": m}); continue
        try:
            t = t.encode("latin-1").decode("utf-8")
        except Exception:
            pass
        code = l.rsplit("/", 1)[1]
        art = None
        for o in props(t):
            if isinstance(o, dict) and isinstance(o.get("article"), dict) and str(o["article"].get("code")) == code \
                    and o["article"].get("location"):
                art = o["article"]; break
        rec = {"nguon": "meeyland", "ma_tin": code, "url": u, "ma": m}
        if art:
            c = (art.get("location") or {}).get("coordinates") or [None, None]
            rec.update({"tieu_de": che(art.get("title")), "vi_tri_chu": che(str(art.get("addressCrawl") or ""))[:200],
                        "phuong": (art.get("ward") or {}).get("name"), "duong_truong": str((art.get("street") or {}).get("name") if isinstance(art.get("street"), dict) else art.get("street")),
                        "lat": c[1], "lon": c[0], "correct": (art.get("location") or {}).get("correct"),
                        "an_dia_chi": art.get("hideAddress"), "tin_cao_lai": art.get("isCrawl"), "loai": (art.get("typeOfHouse") or {}).get("value")})
        out.append(rec)
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=15); a = ap.parse_args()
    os.makedirs("results/geo", exist_ok=True)
    rows = []
    for ten, fn in [("homedy", homedy), ("meeyland", meeyland)]:
        try:
            r = fn(a.n); rows += r
            trang_thai(f"b2_mau_{ten}", {"tt": "xong", "n": len(r)})
        except Exception as e:
            import traceback; traceback.print_exc()
            trang_thai(f"b2_mau_{ten}", {"tt": "loi", "loi": repr(e)})
    df = pd.DataFrame(rows)
    tmp = "results/geo/b2_mau_tin.csv.tmp"; df.to_csv(tmp, index=False, encoding="utf-8-sig"); os.replace(tmp, "results/geo/b2_mau_tin.csv")
    print(df.groupby("nguon").agg(n=("url", "size"), co_toa=("lat", lambda s: int(s.notna().sum()))).to_string())
    print({k: v["n"] for k, v in _doc_dem().items()})

if __name__ == "__main__":
    main()

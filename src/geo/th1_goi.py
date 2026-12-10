"""geo_thua bước 1: gọi API thửa theo điểm của cổng thông tin quy hoạch TP. HCM cho 50 điểm mẫu (giao việc 20261209_geo_thua, điểm 503).
Điểm cuối (đọc từ mã trang guest.map.demo.js, lệnh bấm bản đồ ở lớp vector):
    POST https://sqhkt-qlqh.tphcm.gov.vn/computing/930/api/v3.1/a-z/all   form: Lat, Lon
- Không đăng nhập, không gửi khóa/token/cookie nào; User-Agent tự khai báo; 1 kết nối; >= 5,5 giây/lượt.
- Dừng NGAY (thoát mã 2) nếu: mã 401/403/407/429/503, trang thử thách/captcha, phản hồi đòi quyền/khóa.
- Chỉ GHI: listing_id, mã thửa, số tờ, số thửa, diện tích thửa, đa giác thửa (Ranh), mục đích sử dụng đất. Mọi trường khác
  (kể cả tên chủ sử dụng nếu có) bỏ ngay khi đọc. Không ghi phản hồi thô ra đĩa. Log chỉ ghi TÊN trường, không ghi giá trị.
- Ghi từng điểm ngay vào data/raw/geo_thua/thua.jsonl; chạy lại thì bỏ qua điểm đã có.
Chạy (từ thư mục gốc): python src/geo/th1_goi.py [--n SO_DIEM_TOI_DA]
"""
import sys, os, re, json, time, argparse
import pandas as pd, requests

URL = "https://sqhkt-qlqh.tphcm.gov.vn/computing/930/api/v3.1/a-z/all"
UA = "Mozilla/5.0 (compatible; khao-sat-nguon-nghien-cuu/0.1; 1 ket noi, >=5s/luot)"
CHO = 5.5
VAO = "data/raw/geo_thua/mau_toa.csv"
RA = "data/raw/geo_thua/thua.jsonl"
TT = "data/raw/geo_thua/trang_thai.json"
LOG = "results/geo/th_log.txt"
GIU = {"mathuadat": "ma_thua", "soto": "so_to", "sothua": "so_thua", "dientich": "dien_tich_thua"}
RX_MUC_DICH = re.compile(r"(mucdich|loaidat|kyhieuloaidat|mdsd|ldat|kyhieu|chucnang)", re.I)


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")


def doc_tt():
    try:
        return json.load(open(TT, encoding="utf-8"))
    except Exception:
        return {"t": 0, "n": 0, "da_log_ten_truong": False}


def ghi_tt(s):
    tmp = TT + ".tmp"; json.dump(s, open(tmp, "w", encoding="utf-8")); os.replace(tmp, TT)


def tach(obj, tt):
    """Lấy đúng các trường được phép từ phản hồi (dict). Trả (dict giữ, danh sách tên trường thấy được)."""
    ten = sorted(obj.keys())
    ttc = obj.get("ThongTinChung")
    try:
        ttc = json.loads(ttc) if isinstance(ttc, str) else (ttc or {})
    except Exception:
        ttc = {}
    if not isinstance(ttc, dict):
        ttc = {}
    ten_ttc = sorted(ttc.keys())
    giu = {}
    for nguon in (ttc, obj):
        for k, v in nguon.items():
            kl = k.lower()
            if kl in GIU and GIU[kl] not in giu and v not in (None, ""):
                giu[GIU[kl]] = v
            if kl == "ranh" and "ranh" not in giu and v:
                giu["ranh"] = v if isinstance(v, str) else json.dumps(v)
            if RX_MUC_DICH.search(kl) and isinstance(v, (str, int, float)) and len(str(v)) <= 80:
                giu.setdefault("muc_dich", {})[k] = v
    dccb = obj.get("DCCB")
    try:
        dccb = json.loads(dccb) if isinstance(dccb, str) else dccb
    except Exception:
        dccb = None
    dl = dccb if isinstance(dccb, list) else ([dccb] if isinstance(dccb, dict) else [])
    for x in dl:
        if isinstance(x, dict):
            if not tt.get("da_log_dccb"):
                log("TEN_TRUONG DCCB:", sorted(x.keys())); tt["da_log_dccb"] = True
            for k, v in x.items():
                if RX_MUC_DICH.search(k.lower()) and isinstance(v, (str, int, float)) and len(str(v)) <= 80:
                    giu.setdefault("muc_dich", {}).setdefault(k, v)
    if isinstance(obj.get("blocked"), (bool, int, str)):
        giu["blocked"] = obj.get("blocked")
    if not tt.get("da_log_ten_truong"):
        log("TEN_TRUONG phan_hoi:", ten, "| ThongTinChung:", ten_ttc)
        tt["da_log_ten_truong"] = True
    return giu


def main():
    a = argparse.ArgumentParser(); a.add_argument("--n", type=int, default=50); o = a.parse_args()
    os.makedirs("data/raw/geo_thua", exist_ok=True)
    m = pd.read_csv(VAO)
    da = set()
    if os.path.exists(RA):
        da = {json.loads(l)["listing_id"] for l in open(RA, encoding="utf-8") if l.strip()}
    viec = [r for r in m.itertuples() if int(r.listing_id) not in da][:max(0, o.n - 0)]
    log(f"=== th1 bat dau: da co {len(da)}, se goi {len(viec)} diem")
    tt = doc_tt()
    for r in viec:
        w = tt["t"] + CHO - time.time()
        if w > 0:
            time.sleep(w)
        ma, kq, loi = None, None, None
        try:
            rq = requests.post(URL, data={"Lat": f"{r.lat:.7f}", "Lon": f"{r.lon:.7f}"},
                               headers={"User-Agent": UA, "Accept": "application/json, text/plain, */*"}, timeout=60)
            ma = rq.status_code; txt = rq.text
        except requests.RequestException as ex:
            loi = ex.__class__.__name__; txt = ""
        tt["t"] = time.time(); tt["n"] += 1; ghi_tt(tt)
        if re.search(r"locked", txt[:500], re.I) and ma == 200:
            rec = {"listing_id": int(r.listing_id), "thu_tu": int(r.thu_tu), "ma_http": ma, "co_thua": False, "khoa": True, "phan_loai": "locked"}
            with open(RA, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            log(f"diem {r.thu_tu}: ma={ma} LOCKED (tinh la khong co thua)")
            continue
        if ma in (401, 403, 407, 429, 503) or re.search(
                r"Just a moment|cf-chl-|captcha|Attention Required|unauthori[sz]ed|forbidden|invalid.{0,10}(token|key)|api[_ -]?key|đăng nhập",
                txt[:3000], re.I):
            log(f"DUNG: dau hieu chan/doi quyen o diem thu_tu={r.thu_tu} ma={ma}")
            sys.exit(2)
        if loi or ma != 200:
            log(f"diem {r.thu_tu}: loi={loi} ma={ma}")
            rec = {"listing_id": int(r.listing_id), "thu_tu": int(r.thu_tu), "ma_http": ma, "loi": loi, "co_thua": False}
        else:
            try:
                obj = json.loads(txt)
            except Exception:
                obj = None
            if isinstance(obj, dict):
                giu = tach(obj, tt); ghi_tt(tt)
                rec = {"listing_id": int(r.listing_id), "thu_tu": int(r.thu_tu), "ma_http": ma, "co_thua": bool(giu.get("ranh")),
                       "phan_loai": "thua" if giu.get("ranh") else "khac", **giu}
            else:
                rec = {"listing_id": int(r.listing_id), "thu_tu": int(r.thu_tu), "ma_http": ma, "co_thua": False,
                       "kieu_phan_hoi": type(obj).__name__ if obj is not None else "khong_phai_json",
                       "do_dai_mang": len(obj) if isinstance(obj, list) else None}
        del txt
        with open(RA, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        log(f"diem {r.thu_tu}: ma={ma} co_thua={rec['co_thua']} truong_giu={sorted(k for k in rec if k not in ('listing_id','thu_tu','ma_http','co_thua'))}")
    log("=== th1 xong", tt["n"], "luot tong")


if __name__ == "__main__":
    main()

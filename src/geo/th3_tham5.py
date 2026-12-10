"""geo_thua bước 2b (điểm 505): gọi tối đa 5 điểm (data/raw/geo_thua/tham5.csv, 5 quận khác nhau), CÙNG điểm cuối a-z/all.
>= 5,5 giây/lượt; không đăng nhập, không khóa/token/cookie. Dừng ngay nếu lỗi quyền / thử thách.
Dừng sớm khi kết luận đã rõ: 3 điểm "locked"/lỗi quyền (→ dừng hẳn) hoặc 3 điểm có thửa (→ đa số trả thửa).
Ghi từng điểm ngay vào data/raw/geo_thua/thua.jsonl (chỉ trường được phép, xem th1_goi.tach). Log: results/geo/th_log.txt.
Chạy: python src/geo/th3_tham5.py"""
import sys, re, json, time
sys.path.insert(0, "src/geo")
import pandas as pd, requests
from th1_goi import URL, UA, CHO, RA, log, doc_tt, ghi_tt, tach

RX_QUYEN = re.compile(r"Just a moment|cf-chl-|captcha|Attention Required|unauthori[sz]ed|forbidden|invalid.{0,10}(token|key)|api[_ -]?key|đăng nhập", re.I)


def main():
    m = pd.read_csv("data/raw/geo_thua/tham5.csv")
    da = {json.loads(l)["listing_id"] for l in open(RA, encoding="utf-8") if l.strip()}
    tt = doc_tt(); dem = {"thua": 0, "locked": 0, "quyen": 0, "khac": 0}
    log(f"=== th3 tham 5 diem (diem 505): {len(m)} diem, quan {sorted(m.quan)}")
    for r in m.itertuples():
        if int(r.listing_id) in da:
            continue
        w = tt["t"] + CHO - time.time()
        if w > 0:
            time.sleep(w)
        ma, txt, loi = None, "", None
        try:
            q = requests.post(URL, data={"Lat": f"{r.lat:.7f}", "Lon": f"{r.lon:.7f}"},
                              headers={"User-Agent": UA, "Accept": "application/json, text/plain, */*"}, timeout=60)
            ma, txt = q.status_code, q.text
        except requests.RequestException as ex:
            loi = ex.__class__.__name__
        tt["t"] = time.time(); tt["n"] += 1; ghi_tt(tt)
        rec = {"listing_id": int(r.listing_id), "thu_tu": int(r.thu_tu), "ma_http": ma, "co_thua": False, "dot": "tham5"}
        if ma in (401, 403, 407, 429, 503) or RX_QUYEN.search(txt[:3000]):
            loai = "quyen"
        elif re.search(r"locked", txt[:500], re.I):
            loai = "locked"; rec["khoa"] = True
        else:
            try:
                obj = json.loads(txt)
            except Exception:
                obj = None
            if isinstance(obj, dict):
                giu = tach(obj, tt); ghi_tt(tt); rec.update(giu); rec["co_thua"] = bool(giu.get("ranh"))
                loai = "thua" if rec["co_thua"] else "khac"
            else:
                loai = "khac"; rec["kieu_phan_hoi"] = type(obj).__name__ if obj is not None else ("loi_" + str(loi) if loi else "khong_phai_json")
        txt = None
        rec["phan_loai"] = loai; dem[loai] += 1
        with open(RA, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        log(f"tham5 diem thu_tu={r.thu_tu} quan={r.quan}: ma={ma} phan_loai={loai}")
        if loai == "quyen":
            log("DUNG: loi quyen / thu thach"); break
        if dem["locked"] + dem["quyen"] >= 3 or dem["thua"] >= 3:
            log("ket luan da ro, dung som"); break
    log("=== th3 ket qua:", dem, "| tong luot API:", tt["n"])


if __name__ == "__main__":
    main()

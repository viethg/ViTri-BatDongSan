# vin2_c: tự kiểm một tệp tin.jsonl: tỉ lệ có giá trị từng trường, tiêu chí bản thử, quét chuỗi giống SĐT/email sau khi che.
# python src/vin2/c_kiem.py data/raw/vin2/<nguon>/<ngay>/tin.jsonl
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c_cao_lib import TRUONG, RX_KIEM_SDT, RX_EMAIL, doc_jsonl

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

f = sys.argv[1]
R = doc_jsonl(f)  # bỏ dòng cụt/hỏng
n = len(R)
print(f"{f}: {n} tin, {len({r['ma_tin'] for r in R})} mã tin khác nhau")
co = lambda v: v not in (None, "", [], {})
for k in TRUONG:
    c = sum(co(r.get(k)) for r in R)
    print(f"  {k:15s} {c:5d}/{n}  {100*c/max(n,1):5.1f}%")
gia_dt = sum(co(r.get("gia_vnd")) and co(r.get("dien_tich")) for r in R)
toa = sum(co(r.get("toa")) for r in R)
sdt = [r["ma_tin"] for r in R for k in ("tieu_de", "mo_ta") if r.get(k) and (RX_KIEM_SDT.search(r[k]) or RX_EMAIL.search(r[k]))]
print(f"TIEU_CHI gia+dien_tich {100*gia_dt/max(n,1):.1f}% (cần ≥ 90) | toa {100*toa/max(n,1):.1f}% (OneHousing cần ≥ 70) | tin còn dáng SĐT/email: {len(sdt)} {sdt[:5]}")
nguon = R[0]["nguon"] if R else ""
dat = gia_dt >= 0.9 * n and len(sdt) == 0 and (nguon != "onehousing" or toa >= 0.7 * n) and n > 0
print("KET_QUA", "DAT" if dat else "KHONG_DAT")

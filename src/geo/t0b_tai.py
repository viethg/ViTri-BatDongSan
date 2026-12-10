# geo_t T0b: tải tuần tự các ô đã chọn (results/geo/t_o.csv, cột tai). Nơi tải chọn cho TỪNG file bằng
# khoa_nang.chon_thu_muc (ưu tiên D:/geo_tam, rồi E:/geo_tam, ổ C cuối cùng). Có tiếp tục khi đứt (Range), ghi .part rồi đổi tên.
# Ô đã lọc xong (data/interim/geo_t/ob_<o>.parquet) thì không tải lại. HET_DIA → bỏ ô, ghi "CHẶN: hết đĩa". Không giải nén.
# Ghi đường dẫn thật vào results/geo/t0_tai.csv.  Chạy: python src/geo/t0b_tai.py [ô ...]
import sys, os, time
sys.path.insert(0, "src/geo")
import pandas as pd, requests
import t_lib as T
from khoa_nang import chon_thu_muc, dia_trong_gb

log = T.Log(T.RES + "t_tai_log.txt")
R = pd.read_csv(T.RES + "t_o.csv", dtype={"o": str})
ds = sys.argv[1:] or list(R[R.tai].sort_values("gb").o)
assert set(ds) <= set(R.o[R.tai]), "ô ngoài danh sách được tải"
assert R.gb[R.tai].sum() <= T.TRAN_GB
BANG = T.RES + "t0_tai.csv"
bang = pd.read_csv(BANG, dtype={"o": str}).set_index("o").to_dict("index") if os.path.exists(BANG) else {}


def ghi_bang(o, **k):
    bang[o] = {**bang.get(o, {}), **k, "luc": time.strftime("%Y-%m-%d %H:%M:%S")}
    pd.DataFrame.from_dict(bang, orient="index").rename_axis("o").reset_index().to_csv(BANG, index=False, encoding="utf-8-sig")


log(f"\n===== T0b tải {ds} {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
for o in ds:
    can = int(round(float(R.gb[R.o == o].iloc[0]) * 1e9))
    if os.path.exists(f"{T.GOC_T}ob_{o}.parquet"):
        log(f"{o}: đã lọc xong, không tải lại"); continue
    co = T.tim_file(o)
    if co:
        log(f"{o}: đã có ở {co}, bỏ qua"); ghi_bang(o, duong_dan=co, gb=can / 1e9, trang_thai="da_co"); continue
    for lan in range(1, 31):
        part = T.tim_file(o, part=True)
        da = os.path.getsize(part) if part else 0
        if part is None:
            try:
                d = chon_thu_muc("open_buildings", can_gb=can / 1e9, trong_kho=T.TAI.rstrip("/"))
            except RuntimeError as e:
                log(f"{o}: CHẶN: hết đĩa ({e})"); ghi_bang(o, duong_dan="", gb=can / 1e9, trang_thai="CHẶN: hết đĩa"); break
            part = f"{d}/{o}_buildings.csv.gz.part"
        else:
            d = os.path.dirname(part)
            du = 8.0 if d.replace("\\", "/") == T.TAI.rstrip("/") else T.DIA_TRONG_GB
            if dia_trong_gb(d) - (can - da) / 1e9 < du:
                log(f"{o}: chỗ đang tải dở ({d}) không đủ phần còn lại → CHẶN: hết đĩa"); ghi_bang(o, duong_dan=part, gb=can / 1e9, trang_thai="CHẶN: hết đĩa"); break
        dich = part[:-5]
        try:
            ts = time.time()
            with requests.get(T.URL.format(o=o), headers={"Range": f"bytes={da}-"} if da else {}, stream=True, timeout=(30, 120)) as r:
                if da and r.status_code != 206:
                    log(f"{o}: máy chủ không trả 206 (mã {r.status_code}) → tải lại từ đầu"); da = 0
                r.raise_for_status()
                with open(part, "ab" if da else "wb") as f:
                    n = da; moc = time.time()
                    for kh in r.iter_content(1 << 20):
                        f.write(kh); n += len(kh)
                        if time.time() - moc > 120:
                            log(f"  {o}: {n / 1e9:.2f}/{can / 1e9:.2f} GB ({(n - da) / 1e6 / (time.time() - ts):.1f} MB/s)"); moc = time.time()
            if os.path.getsize(part) == can:
                os.replace(part, dich); log(f"{o}: xong {can / 1e9:.3f} GB → {dich} (lần {lan}, {time.time() - ts:.0f} s)")
                ghi_bang(o, duong_dan=dich, gb=can / 1e9, trang_thai="tai_xong"); break
            log(f"{o}: thiếu byte ({os.path.getsize(part)}/{can}) → tiếp tục")
        except Exception as e:
            log(f"{o}: lỗi lần {lan}: {e!r} → chờ 30 s rồi tiếp tục"); time.sleep(30)
    else:
        log(f"{o}: KHÔNG tải được sau 30 lần"); ghi_bang(o, duong_dan="", gb=can / 1e9, trang_thai="loi_tai")
log(f"T0b xong {time.strftime('%H:%M:%S')}")

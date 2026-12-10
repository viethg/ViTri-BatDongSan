# geo_w phần A, bước tải: Copernicus DEM GLO-30 (mô hình bề mặt 30 m), kho mở trên AWS (bucket copernicus-dem-30m, không cần tài khoản).
# Chỉ tải các ô 1° × 1° phủ tọa độ phần phát triển của bộ thứ hai (đệm 0,006° ≈ 650 m để lấy đủ bán kính 500 m ở mép ô). Trần 2 GB.
# Người dùng đã cho phép tải (giao việc geo_w). Không gửi thông tin gì ngoài tên ô. Ô không tồn tại (toàn biển) thì ghi nhận, bỏ qua.
# Chạy: python src/geo/w2a_tai_dem.py → data/external/geo_w/dem/*.tif, nguon.json
import sys, os, json, time, urllib.request, urllib.error
sys.path.insert(0, "src/geo")
import r_lib
import numpy as np, pandas as pd

log = r_lib.Log("results/geo/w_log.txt")
OUT = "data/external/geo_w/dem/"; os.makedirs(OUT, exist_ok=True)
NG = OUT + "nguon.json"
TRAN = 2 * 2**30
log(f"\n===== geo_w phần A: tải Copernicus DEM GLO-30 {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
b = r_lib.nap_dev()
ll = pd.read_parquet("data/interim/geo_q/q_scope.parquet", columns=["listing_id", "Latitude", "Longitude"]).set_index("listing_id").loc[b.listing_id.values]
D = 0.006
o = set()
for dla in (-D, D):
    for dlo in (-D, D):
        o |= set(zip(np.floor(ll.Latitude.values + dla).astype(int), np.floor(ll.Longitude.values + dlo).astype(int)))
o = sorted(o)
log(f"{len(o)} ô 1° × 1° phủ tọa độ của {len(b):,} tin phần phát triển (đệm {D}°)")
ng = json.load(open(NG, encoding="utf-8")) if os.path.exists(NG) else {"nguon": "Copernicus DEM GLO-30 (DSM), AWS Open Data, bucket copernicus-dem-30m", "o": {}}
tong = sum(v.get("byte", 0) for v in ng["o"].values())
for la, lo in o:
    ten = f"Copernicus_DSM_COG_10_{'N' if la >= 0 else 'S'}{abs(la):02d}_00_{'E' if lo >= 0 else 'W'}{abs(lo):03d}_00_DEM"
    f = OUT + ten + ".tif"
    if ng["o"].get(ten, {}).get("trang_thai") in ("xong", "khong_ton_tai") and (os.path.exists(f) or ng["o"][ten]["trang_thai"] == "khong_ton_tai"):
        continue
    if tong > TRAN:
        log(f"Đã vượt trần 2 GB ({tong / 2**30:.2f} GB) → dừng tải"); break
    url = f"https://copernicus-dem-30m.s3.amazonaws.com/{ten}/{ten}.tif"
    for lan in range(4):
        try:
            rq = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
            with urllib.request.urlopen(rq, timeout=120) as r, open(f + ".part", "wb") as g:
                while True:
                    buf = r.read(1 << 20)
                    if not buf:
                        break
                    g.write(buf)
            os.replace(f + ".part", f)
            ng["o"][ten] = {"trang_thai": "xong", "byte": os.path.getsize(f), "luc": time.strftime("%Y-%m-%d %H:%M:%S"), "url": url}
            tong += ng["o"][ten]["byte"]; break
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                ng["o"][ten] = {"trang_thai": "khong_ton_tai", "ma": e.code, "url": url}; break
            log(f"  {ten}: lỗi HTTP {e.code}, thử lại lần {lan + 1}"); time.sleep(10)
        except Exception as e:
            log(f"  {ten}: lỗi {type(e).__name__}, thử lại lần {lan + 1}"); time.sleep(10)
    else:
        ng["o"][ten] = {"trang_thai": "loi", "url": url}
    json.dump(ng, open(NG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(f"  {ten}: {ng['o'][ten]['trang_thai']} ({ng['o'][ten].get('byte', 0) / 2**20:.1f} MB; tổng {tong / 2**30:.2f} GB)")
tt = pd.Series([v["trang_thai"] for v in ng["o"].values()]).value_counts().to_dict()
ng["xong"] = all(ng["o"].get(f"Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM", {}).get("trang_thai") in ("xong", "khong_ton_tai") for la, lo in o)
ng["tong_byte"] = int(sum(v.get("byte", 0) for v in ng["o"].values())); ng["ngay_tai"] = time.strftime("%Y-%m-%d")
json.dump(ng, open(NG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log(f"Tải DEM: {tt}; tổng {ng['tong_byte'] / 2**30:.2f} GB; đủ: {ng['xong']}")
sys.exit(0 if ng["xong"] else 1)

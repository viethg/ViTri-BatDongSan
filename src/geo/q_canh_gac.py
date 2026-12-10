# geo_q: chạy canh gác đêm (src/tools/canh_gac_dem.py, KHÔNG sửa file đó) với giờ dừng 12:00 ngày 07/12/2026.
# canh_gac_dem.py tự dừng khi giờ ≥ 14 (sẽ dừng ngay nếu khởi động lúc khuya) → dùng lại hàm vong() của nó, tự đặt vòng lặp và giờ dừng.
import sys, os, time, datetime as dt
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(GOC, "src", "tools"))
import canh_gac_dem as cg

DUNG = dt.datetime(2026, 12, 7, 12, 0)
cg.ghi(f"=== bắt đầu canh gác (geo_q, giờ dừng {DUNG:%Y-%m-%d %H:%M}) ===")
while dt.datetime.now() < DUNG:
    try:
        cg.vong()
    except Exception as e:
        cg.ghi(f"lỗi vòng quét: {e!r}")
    time.sleep(cg.CHU_KY_GIAY)
cg.ghi("=== 12:00 07/12, dừng canh gác (geo_q) ===")

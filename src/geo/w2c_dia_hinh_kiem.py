# geo_w phần A, kiểm thêm SAU KHI THẤY SỐ CHÍNH (phân tích sau, vai "tham_khao", không dùng cho luật đọc điểm 491):
#   số chính A (thấp hơn xung quanh 500 m từ 1 m trở lên) chạy lại trên bốn nhóm con để người đọc biết con số đến từ đâu:
#   (1) đơn vị vùng thấp (độ cao trung vị của đơn vị < 50 m) và (2) vùng cao (≥ 50 m): ở vùng cao "thấp hơn xung quanh" là sườn dốc, thung lũng,
#       không phải chỗ trũng dễ ngập;
#   (3) chỉ tin đất và (4) chỉ tin nhà: GLO-30 là mô hình bề mặt nên với tin nhà, "thấp hơn xung quanh" có thể là nhà thấp tầng cạnh nhà cao.
# Chạy: python src/geo/w2c_dia_hinh_kiem.py → results/geo/w_A3.csv
import sys, time
sys.path.insert(0, "src/geo")
import w_lib
import numpy as np, pandas as pd

log = w_lib.Log("results/geo/w_log.txt")
t0 = time.time()
log(f"\n===== geo_w phần A, kiểm thêm sau khi thấy số (tham khảo) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
K = w_lib.Khung(log); b = K.b
T = pd.read_parquet("results/geo/w_dt_dia_hinh.parquet")
assert (T.listing_id.values == b.listing_id.values).all()
co = np.isfinite(T.lech_500.values) & np.isfinite(T.lech_200.values)
x = np.where(co, (T.lech_500.values <= -1).astype(float), np.nan)
cao_dv = T.do_cao.groupby(b.unit.values).transform("median").values
dat = (b["Property Type"] == "Đất").values
NHOM = [("A_co500_vungthap", "đơn vị vùng thấp (độ cao trung vị < 50 m)", co & (cao_dv < 50)),
        ("A_co500_vungcao", "đơn vị vùng cao (độ cao trung vị ≥ 50 m)", co & (cao_dv >= 50)),
        ("A_co500_dat", "chỉ tin đất", co & dat), ("A_co500_nha", "chỉ tin nhà", co & ~dat)]
ds = []
for ma, ten, m in NHOM:
    log(f"{ten}: {int(m.sum()):,} tin; tỉ lệ có cờ {np.nanmean(x[m]):.1%}")
    ds.append(K.chay("A", ma, f"Thấp hơn xung quanh 500 m từ 1 m trở lên — {ten}", x,
                     [dict(ma_so=ma.lower(), so_sanh="có so với không", vai="tham_khao", w={"x": 1})], hop_le=m))
w_lib.gop("A3", ds, log)
log(f"Kiểm thêm phần A xong ({time.time() - t0:.0f} s)")

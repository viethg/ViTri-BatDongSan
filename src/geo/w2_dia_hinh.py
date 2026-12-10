# geo_w phần A: địa hình trũng. Nguồn: Copernicus DEM GLO-30 (tải ở w2a). Đặc trưng: độ cao tại BĐS (ô lưới chứa tọa độ) trừ trung vị độ cao
#   các ô lưới có tâm trong bán kính 200 m và 500 m. Số chính: cờ "thấp hơn xung quanh 500 m từ 1 m trở lên" so với phần còn lại.
#   Số phụ: mỗi 1 m thấp hơn (liên tục, chặn ở phân vị 1–99%); bản 200 m (cờ và liên tục).
#   Giới hạn: GLO-30 là mô hình BỀ MẶT (lẫn nhà, cây), sai số đứng cỡ 2–4 m ở đô thị → dễ không phát hiện dù có thật.
# Chạy: python src/geo/w2_dia_hinh.py → results/geo/w_dt_dia_hinh.parquet, w_A.csv, w_a_tom_tat.json
import sys, os, json, time
sys.path.insert(0, "src/geo")
import w_lib
import numpy as np, pandas as pd, rasterio
from rasterio.windows import Window
from q_lib import ghi_pq

log = w_lib.Log("results/geo/w_log.txt")
t0 = time.time()
log(f"\n===== geo_w phần A (địa hình trũng, Copernicus DEM GLO-30) {time.strftime('%Y-%m-%d %H:%M:%S')} =====")
K = w_lib.Khung(log); b = K.b
DEM = "data/external/geo_w/dem/"
F_DT = "results/geo/w_dt_dia_hinh.parquet"
P, R = 22, 20                      # đệm (ô lưới) và nửa cạnh cửa sổ; 500 m ≈ 16,2 ô theo vĩ độ, ≤ 17,5 ô theo kinh độ ở 21,5° Bắc
M_VI = 110_700.0                   # mét cho 1° vĩ độ (10–22° Bắc)
duong_dan = lambda la, lo: f"{DEM}Copernicus_DSM_COG_10_N{la:02d}_00_E{lo:03d}_00_DEM.tif"


def nap_o(la, lo):
    """Ô (la, lo) đệm P ô lưới mỗi phía từ các ô kề (không có ô kề → NaN). Trả (mảng, transform) hoặc None."""
    if not os.path.exists(duong_dan(la, lo)):
        return None
    with rasterio.open(duong_dan(la, lo)) as ds:
        a = ds.read(1).astype(np.float32); tf = ds.transform; H, W = a.shape
        if ds.nodata is not None:
            a[a == ds.nodata] = np.nan
    pad = np.full((H + 2 * P, W + 2 * P), np.nan, dtype=np.float32); pad[P:P + H, P:P + W] = a
    for dla in (-1, 0, 1):
        for dlo in (-1, 0, 1):
            f = duong_dan(la + dla, lo + dlo)
            if (dla == 0 and dlo == 0) or not os.path.exists(f):
                continue
            with rasterio.open(f) as ds:
                assert ds.shape == (H, W), (f, ds.shape)
                r0, nr = (H - P, P) if dla == 1 else (0, P) if dla == -1 else (0, H)          # ô phía bắc: lấy P hàng dưới cùng
                c0, nc = (0, P) if dlo == 1 else (W - P, P) if dlo == -1 else (0, W)          # ô phía đông: lấy P cột trái
                v = ds.read(1, window=Window(c0, r0, nc, nr)).astype(np.float32)
            rr = 0 if dla == 1 else P + H if dla == -1 else P
            cc = P + W if dlo == 1 else 0 if dlo == -1 else P
            pad[rr:rr + nr, cc:cc + nc] = v
    return pad, tf


if os.path.exists(F_DT):
    T = pd.read_parquet(F_DT); log(f"Đã có {F_DT}, đọc lại")
else:
    ll = pd.read_parquet("data/interim/geo_q/q_scope.parquet", columns=["listing_id", "Latitude", "Longitude"]).set_index("listing_id").loc[b.listing_id.values]
    lat = ll.Latitude.values; lon = ll.Longitude.values
    o_la = np.floor(lat).astype(int); o_lo = np.floor(lon).astype(int)
    out = np.full((len(b), 5), np.nan)       # độ cao, trung vị 200, trung vị 500, số ô 200, số ô 500
    jj, ii = np.mgrid[-R:R + 1, -R:R + 1]
    for (la, lo), idx in sorted(pd.Series(np.arange(len(b))).groupby([o_la, o_lo]).indices.items()):
        r = nap_o(int(la), int(lo))
        if r is None:
            log(f"  ô N{la:02d} E{lo:03d}: không có file → {len(idx):,} tin không có độ cao"); continue
        pad, tf = r
        for i in idx:
            col = (lon[i] - tf.c) / tf.a; row = (lat[i] - tf.f) / tf.e
            ic = int(np.floor(col)); ir = int(np.floor(row))
            win = pad[ir + P - R: ir + P + R + 1, ic + P - R: ic + P + R + 1]
            if win.shape != (2 * R + 1, 2 * R + 1):
                continue
            dy = (ir + 0.5 + jj - row) * abs(tf.e) * M_VI
            dx = (ic + 0.5 + ii - col) * tf.a * 111_320.0 * np.cos(np.radians(lat[i]))
            d = np.hypot(dx, dy)
            v2 = win[d <= 200]; v5 = win[d <= 500]
            out[i] = (win[R, R], np.nanmedian(v2) if np.isfinite(v2).any() else np.nan, np.nanmedian(v5) if np.isfinite(v5).any() else np.nan,
                      np.isfinite(v2).sum(), np.isfinite(v5).sum())
        log(f"  ô N{la:02d} E{lo:03d}: {len(idx):,} tin ({time.time() - t0:.0f} s)")
        del pad
    T = pd.DataFrame({"listing_id": b.listing_id.values, "do_cao": out[:, 0], "lech_200": out[:, 0] - out[:, 1], "lech_500": out[:, 0] - out[:, 2],
                      "n_o_200": out[:, 3], "n_o_500": out[:, 4]})
    ghi_pq(T, F_DT)
assert (T.listing_id.values == b.listing_id.values).all()
co = np.isfinite(T.lech_500.values) & np.isfinite(T.lech_200.values)
log(f"Có độ cao: {int(co.sum()):,}/{len(b):,} tin; độ cao (m) phân vị 5/50/95: {np.nanpercentile(T.do_cao, [5, 50, 95]).round(1).tolist()}; "
    f"số ô lưới trung vị trong 200 m: {np.nanmedian(T.n_o_200):.0f}, trong 500 m: {np.nanmedian(T.n_o_500):.0f}")
tt = {"n_co_do_cao": int(co.sum())}
ds = []
for r_, vai_co in [(500, "chinh"), (200, "phu")]:
    lech = T[f"lech_{r_}"].values
    co_ = np.where(co, (lech <= -1).astype(float), np.nan)
    lo_, hi_ = np.nanpercentile(-lech[co], [1, 99])
    thap = np.where(co, np.clip(-lech, lo_, hi_), np.nan)
    pv = np.nanpercentile(lech[co], [1, 10, 25, 50, 75, 90, 99]).round(2).tolist()
    log(f"Bán kính {r_} m: độ cao trừ trung vị xung quanh (m), phân vị 1/10/25/50/75/90/99: {pv}; "
        f"tỉ lệ tin thấp hơn xung quanh từ 1 m trở lên: {np.nanmean(co_):.1%}; chặn bản liên tục ở [{lo_:.2f}; {hi_:.2f}] m")
    tt[f"r{r_}"] = dict(phan_vi_lech=pv, ti_le_co=float(np.nanmean(co_)), chan=[float(lo_), float(hi_)])
    ds.append(K.chay("A", f"A_co{r_}", f"Thấp hơn xung quanh {r_} m từ 1 m trở lên", co_,
                     [dict(ma_so=f"thap_{r_}", so_sanh="có so với không", vai=vai_co, w={"x": 1})], hop_le=co))
    ds.append(K.chay("A", f"A_lt{r_}", f"Mỗi 1 m thấp hơn so với xung quanh {r_} m (liên tục)", thap,
                     [dict(ma_so=f"thap_lt_{r_}", so_sanh="mỗi 1 m thấp hơn", vai="phu", w={"x": 1})], hop_le=co))
json.dump(tt, open("results/geo/w_a_tom_tat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
w_lib.gop("A", ds, log)
log(f"Phần A xong ({time.time() - t0:.0f} s)")

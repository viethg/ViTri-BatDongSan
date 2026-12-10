# geo_ov D2 bước 1: dựng 53 cột OSM của Đà Nẵng cho một biến thể bộ tiện ích; mỗi biến thể một file riêng (chạy lại bỏ qua file đã có).
# Biến thể: osm (OSM gốc, tính lại từ điểm thô — phải khớp bảng đã lưu), gop05 / gop08 (OSM ∪ Overture độ tin ≥ 0,5 / ≥ 0,8,
# điểm Overture không khớp điểm OSM cùng nhóm trong 50 m thì thêm), ov05 (Overture ≥ 0,5 thay hẳn OSM ở 7 nhóm).
# Chạy: python src/geo/ov1_dac_trung.py osm|gop05|gop08|ov05
# Ra: data/interim/geo_ov/dn_<biến thể>.parquet (scope_row, id, 53 cột), log results/geo/ov1_log.txt
import sys
sys.path.insert(0, "src/geo")
from ov_lib import *

BT = sys.argv[1]; assert BT in ("osm", "gop05", "gop08", "ov05")
log = Log(KQ / "ov1_log.txt")
out_f = TRUNG_GIAN / f"dn_{BT}.parquet"
log(f"\n===== ov1 {BT} {time.strftime('%Y-%m-%d %H:%M:%S')} | RAM trống {ram_trong():.1f} GB =====")
if out_f.exists():
    log(f"đã có {out_f}, bỏ qua"); sys.exit(0)

poi = poi_osm_dn()
if BT != "osm":
    from ov_gop import bo_gop
    poi = bo_gop(poi, BT, log)
pts = diem_don_vi_dn()
t0 = time.time()
Upoi, dem = cot_poi_don_vi(poi, pts)
log(f"POI: {len(poi):,} điểm | theo nhóm cột gốc: {dem} | điểm đơn vị {len(pts):,} | {time.time() - t0:.0f} giây")
T = bang_tin_dn(Upoi)

goc = pd.read_parquet(ROOT / "data/interim/listing_osm_features_p1.parquet").sort_values("scope_row").reset_index(drop=True)
lech = {c: float(np.nanmax(np.abs(T[c].values.astype(float) - goc[c].values.astype(float)))) for c in COT_POI_TAT}
khac_nan = {c: int((np.isnan(T[c].values.astype(float)) != np.isnan(goc[c].values.astype(float))).sum()) for c in COT_POI_TAT}
if BT == "osm":
    log(f"Kiểm tái tạo (25 cột POI, {len(T):,} tin): lệch tuyệt đối lớn nhất {max(lech.values()):.3e}; khác chỗ trống {sum(khac_nan.values())}")
    bad = {c: v for c, v in lech.items() if v > 1e-6}
    if bad:
        log(f"CỘT LỆCH: {bad}")
else:
    so = {c: round(float(np.nanmean(T[c].values.astype(float)) - np.nanmean(goc[c].values.astype(float))), 3) for c in COT_POI_TAT if lech[c] > 0}
    log(f"Hiệu trung bình (biến thể − OSM) của cột đổi: {so}")
ghi_pq(T, out_f)
log(f"đã ghi {out_f} ({time.time() - t0:.0f} giây)")

# Chạy lại toàn bộ (Tuần 2)

Dùng đúng Python: `C:\Users\ADMIN\miniconda3\python.exe` (dưới đây viết tắt `python`), chạy từ thư mục dự án, đặt `PYTHONUTF8=1`. Tất cả bước đều miễn phí, không gọi LLM.

| # | Lệnh | Tạo ra | Thời gian (ước lượng) |
|---|---|---|---|
| 0 | `src/w1/build_nb.py`, `src/w1/build_nb2.py`, `src/w1/build_nb3.py`, rồi `jupyter nbconvert --execute` ba notebook | `df_scope.parquet`, hình tuần 1 | vài phút |
| 1 | Ba script ở `docs/w2/README_location.md` | Ranh giới, vị trí, điểm lấy mẫu | vài phút |
| 2 | `python src/w2/step_tab_features.py` | `data/interim/tab_features.parquet` | ~2 phút |
| 3 | `python archive/w2_archive/step_folds.py` | `results/w2/folds.parquet` | < 1 phút |
| 4 | `python archive/w2_archive/step_baseline.py` | `results/w2/oof_baseline.parquet`, `feature_groups.csv` | ~10 phút |
| 5 | `python src/w2/step_osm_download.py`, `python src/w2/step_osm_features.py` | `data/interim/listing_osm_features.parquet` | Overpass vài phút |
| 6 | `python archive/w2_archive/step_osm_eval.py` | `results/w2/oof_osm.parquet`, `osm_groups.csv` | ~15 phút |
| 7 | `python src/w2/step_s2_composite.py` | `data/external/sentinel2/s2_median_2025.tif`, `data/external/dem/dem_danang.tif` | ~12 phút; cần ~4 GB đĩa tạm |
| 8 | `python src/w2/step_s2_features.py` | `data/interim/sat/*` | ~35 phút trên CPU |
| 9 | `python archive/w2_archive/step_sat_eval.py` | `results/w2/oof_sat.parquet`, `sat_compare.csv` | ~20 phút |
| 10 | `python archive/w2_archive/step_summary.py`, `python archive/w2_archive/fig_summary.py` | `results/w2/summary_table.csv`, hai hình tổng hợp | ~5 phút |

Không phụ thuộc thứ tự trên: `src/w2/step_data_checks.py` (sau bước 4), `src/w2/step_prelabel.py`, `src/w2/step_regex_holdout.py`.

**So sánh một nguồn dữ liệu mới:** ghép đặc trưng theo `scope_row`, dùng `load_base`, `load_folds`, `iter_folds`, `location_features`, `metrics`, `bootstrap_r2` trong `src/lib/eval_lib.py`; xem `archive/w2_archive/step_sat_eval.py` làm mẫu. Luôn so với "Mốc + tọa độ" và lấy lại mẫu theo phường ở kịch bản phường chưa thấy.

## Cột chính
**`data/interim/tab_features.parquet`** (một dòng mỗi tin): `<cột>_goc` = cột gốc đã bỏ giá trị vô lý; `re_*` = regex; `<cột>` = hợp nhất, gốc trước; `<cột>_thieu` = 1 nếu vẫn thiếu; `<cột>_nguon` = `goc`/`regex`/`thieu`; `co_*` = cờ từ văn bản (0 có thể là "không nhắc tới").

**`results/w2/folds.parquet`**: `fold_random`, `fold_unit`, `fold_ward` (0–4); `fold_time` (0 = học, 1 = kiểm tra).

**`data/interim/listing_osm_features.parquet`**, **`data/interim/sat/listing_sat_*.parquet`**: một dòng mỗi tin; `n_*_500m` = số đối tượng trong bán kính; `kc_*_m` = khoảng cách (m); `ti_le_*` = tỉ lệ diện tích; `s2_*` = chỉ số ảnh; `pcNN_*` = thành phần PCA của encoder (`_tb` trung bình, `_dl` độ lệch, `_min` nhỏ nhất); `dac_trung_muc_phuong` = 1 nếu dùng trung bình phường.

**`results/w2/data_flags.parquet`**: cờ nghi ngờ, chưa loại tin nào.

## Nguồn cần ghi trong báo cáo
© OpenStreetMap contributors (ODbL); Copernicus Sentinel-2 (ESA) và Copernicus DEM GLO-30 qua AWS Open Data; trọng số SSL4EO-S12 (CC-BY-4.0).

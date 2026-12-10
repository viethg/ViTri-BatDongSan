# Gắn vị trí cho tin đăng (Tuần 2)

Mỗi tin trong `df_scope.parquet` (50.537 tin) được gắn vào đơn vị **đường × phường** khi tên đường khớp với đường OSM nằm trong phường; nếu không thì chỉ giữ **mức phường**. Lý do các quy tắc: `decision_log.md`. Số liệu: `results_summary.md`, mục Tuần 2.

## Chạy lại (từ thư mục dự án, theo thứ tự)
| # | Script | Tạo ra |
|---|---|---|
| 1 | `python src/w2/build_wards.py` | `data/interim/wards_danang_56_old.gpkg`, `data/interim/wards_danang_47.gpkg`, `figures/fig_wards47_map.png` |
| 2 | `python src/w2/step_a_e.py` | `data/interim/street_keys.csv`, `data/interim/scope_ids.csv`, `data/labels/label_sample.csv` |
| 3 | `python src/w2/step_location.py` | tất cả file ở mục dưới |

Dữ liệu ngoài (đã tải, không tải lại khi chạy): `data/external/kontur/kontur_boundaries_VN_20230628.gpkg` (Kontur, ODbL); `data/external/osm/osm_named_highways_danang.json` (Overpass: `way["highway"]["name"]` trong khung 15,918–16,2155 N, 107,8188–108,3391 E, `out tags geom`) và `osm_ref_only_highways_danang.json` (cùng khung, `way["highway"]["ref"][!"name"]`). `src/lib/street_norm.py` là thư viện chuẩn hóa tên (chạy riêng để test). `archive/w2_archive/step_c_d.py` đã lỗi thời, **không chạy** (sẽ ghi đè `units_geom.gpkg`).

## File đầu ra và cột
**`data/interim/listing_location.parquet`**: một dòng mỗi tin.
- `id`: `r<số>` = dòng thứ `<số>` (đếm từ 0) của `data/raw/danang_raw.parquet`.
- `scope_row`: vị trí dòng trong `df_scope.parquet`.
- `phuong`: tên phường (theo NQ 1251, như trong tin).
- `unit_id`: `<khóa tên đường>|<phường>`; rỗng nếu chỉ ở mức phường.
- `muc_vi_tri`: `duong_phuong` hoặc `phuong`.
- `co_giap_ranh`: 1 nếu đường OSM chỉ nằm sát (< 300 m) chứ không trong phường.
- `ly_do`: `exact` (khớp đúng tên, đường cắt phường), `giap_ranh` (khớp tên, cách phường < 300 m), `ref` (khớp số hiệu ĐT/QL), `lech_xa` (khớp tên nhưng đường cách phường ≥ 300 m), `khong_khop` (không khớp tên/ref), `so_trung_ten` (đường tên dạng số có nhiều đoạn trùng tên cách > 500 m trong phường).

**`data/interim/units_geom.gpkg`** (EPSG:4326): một dòng mỗi đơn vị mức `duong_phuong`.
- `unit_id`, `street_name` (tên phổ biến nhất trong tin), `key` (khóa chuẩn hóa), `ward`, `osm_name` (tên OSM khớp), `refk` (mã ref nếu khớp theo ref), `ly_do`, `co_giap_ranh`, `n_tin`.
- `chieu_dai_m`: chiều dài đường trong phường sau khi gộp đường hai chiều; `chieu_dai_tho_m`: trước khi gộp; `n_way_bo`: số đoạn một chiều bị bỏ khi gộp; `so_diem`: số điểm lấy mẫu.
- `geometry`: phần đường nằm trong phường nới 30 m (`exact`, `ref`) hoặc 300 m (`giap_ranh`).

**`data/interim/unit_points.gpkg`** (EPSG:4326): điểm lấy ảnh/đặc trưng. `unit_id`, `thu_tu` (thứ tự dọc đường), `geometry`. Cách nhau 250 m, căn giữa; tối đa 20 điểm (khi đó chia đều); đơn vị < 250 m lấy 1 điểm giữa; bỏ điểm cách điểm khác của cùng đơn vị < 50 m.

**`data/interim/units_match.csv`**: mọi đơn vị (3.962), gồm cả đơn vị mức phường: khớp tên (`match`), `ly_do`, `dist_m` (khoảng cách đường OSM tới phường, m), `muc_vi_tri`, chiều dài.

**`data/interim/ward_mismatch.csv`**: đơn vị `lech_xa` để chẩn đoán: `phuong_trong_tin`, `phuong_osm_chinh` (phường chứa đoạn đường dài nhất), `phuong_osm_tat_ca` (mọi phường đường đi qua, kèm m), `dist_m`, `nhom_kc` (`300 m–1 km` / `>1 km`), `giap_nhau` (hai phường có chung ranh giới).

**`figures/fig_anhai_check.png`**: kiểm tra cụm An Hải Bắc / An Hải Nam.

## Lưu ý khi dùng
- Chạy bằng `C:/Users/ADMIN/miniconda3/python.exe`; các bước sau (đặc trưng, đánh giá): `docs/w2/README_pipeline.md`.
- Hệ tọa độ tính khoảng cách/chiều dài: UTM 49N (EPSG:32649); file lưu ở EPSG:4326.
- Ranh giới phường dựng từ OSM 2023, không phải bản đồ chính thức; hai điều chỉnh một phần (Hòa Minh → Thanh Khê Tây, Thuận Phước → Thanh Bình) không thể hiện được.

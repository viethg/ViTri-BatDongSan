> Từ 02/12/2026 không cập nhật file này; xem `LUONG_VIEC.md` và `docs/STATE.md`.

# Tiến độ theo tuần

File này theo dõi **đã làm gì, tuần nào**, và **việc tiếp theo**. Mỗi tuần thêm một mục; không sửa mục tuần cũ (nếu kết quả cũ bị thay, ghi ở tuần mới).
Chi tiết số liệu: `results_summary.md`. Lý do các lựa chọn: `decision_log.md`. Đặc tả bài toán: quy ước dự án.

---

## Tuần 1 (29/10 – 08/11/2026) — đã xong, đã báo cáo
Báo cáo: `VSF_08-11-2026-Week01_LeVietHoang.docx` (bản tóm tắt `reports/w1/Report_W1_summary.docx`).

| Việc | Kết quả chính | File |
|---|---|---|
| Khảo sát, chốt đề tài | Dự đoán log(giá/m²) từng tin; kế thừa Law et al. 2019, bỏ Street View, thêm OSM | báo cáo mục 3.1 |
| Bước 0: tải dữ liệu | 185.973 tin Đà Nẵng từ `tinixai/vietnam-real-estates` | `data/raw/danang_raw.parquet` |
| R1 tỉ lệ điền | Độ rộng đường 18,6% (nhà), số tầng 32,1% (nhà) → phải bổ sung từ mô tả | `fig2_fillrate.png`, `src/w1/R1_R3_phuong_sai.ipynb` |
| R2 phễu | 185.973 → 50.537 tin (22.513 nhà, 28.024 đất); khử trùng lặp bỏ 48,9% | `src/w1/R2_phieu_du_lieu.ipynb`, `df_scope.parquet`, `data/processed/df_scope_nodedup.parquet`, `results/w1/funnel.csv`, `fig1_funnel.png`, `fig_monthly.png`, `fig3_price_dist.png` |
| R3 phân rã phương sai | Quận 38,3%, phường 21,1%, đường × phường 16,0%, còn lại 24,7%; R² đc. 0,6251 → 0,7727 khi thêm đường × phường | `fig4_variance.png`, `results/w1/r1_r3_results.json` |
| R4 độ phủ LLM | 426 tin mẫu trong phạm vi; độ rộng đường (nhà) 22,9% → 60,5%, số tầng 35,6% → 82,9% | `src/w1/R4_R5_dac_trung.ipynb`, `fig_llm_coverage.png` |
| R5 tương quan, VIF | Mặt tiền → mặt tiền/√diện tích (VIF đất 3,84 → 1,14) | `fig5_spearman_house.png`, `fig6_spearman_land.png`, `results/w1/r5_results.json` |
| Resolver tên đường (sơ bộ) | 89,93% tin khớp tên OSM, trên dữ liệu **trước** lọc | `resolver.png` (đã bị thay ở Tuần 2) |

Notebook được sinh bởi `src/w1/build_nb.py`, `src/w1/build_nb2.py`, `src/w1/build_nb3.py`. Thư mục `old/`: bản cũ không đáng tin.
Vướng mắc cuối tuần 1: chưa có ranh giới phường → chưa cắt được đoạn đường của đơn vị.

---

## Tuần 2 (từ 08/11/2026)

### Đã làm (08/11)
| Việc | Kết quả chính | File |
|---|---|---|
| Ranh giới 47 phường (gỡ vướng tuần 1) | Dữ liệu dùng tên phường theo NQ 1251 (01/01/2025), không phải tên cũ. Dựng 47 phường bằng cách gộp 56 phường cũ (Kontur 2023, từ OSM) theo bảng quy đổi; 47/47 tên khớp, 50.537/50.537 tin gắn được phường | `src/w2/build_wards.py`, `data/interim/wards_danang_47.gpkg`, `data/interim/wards_danang_56_old.gpkg`, `figures/fig_wards47_map.png` |
| Chuẩn hóa tên đường | Sửa lỗi cắt nhầm họ "Dương", "Phó"; 1.938 → 1.924 khóa tên; đơn vị 3.967 → 3.962 | `src/lib/street_norm.py` (35 test), `src/w2/step_a_e.py`, `data/interim/street_keys.csv` |
| Khớp đường OSM, gắn vị trí từng tin | Bỏ fuzzy (sai chữ số), thêm khớp theo `ref` (ĐT/QL), quy tắc giáp ranh < 300 m, đường số trùng tên. **85,2% tin (43.067) ở mức đường × phường, 14,8% ở mức phường.** Thay số 89,93% của tuần 1 (số cũ không kiểm tra đường có nằm trong phường không) | `src/w2/step_location.py`, `data/interim/listing_location.parquet`, `data/interim/units_match.csv` |
| Chẩn đoán phường lệch | Lệch > 1 km rải rác, không phải lỗi ranh giới tập trung; bảng quy đổi An Hải Nam khớp | `data/interim/ward_mismatch.csv`, `figures/fig_anhai_check.png` |
| Hình học đơn vị, điểm lấy mẫu | 2.463 đơn vị có hình học (gộp đường hai chiều); **6.349 điểm** cách 250 m để lấy ảnh vệ tinh/OSM | `data/interim/units_geom.gpkg`, `data/interim/unit_points.gpkg` |
| Mẫu gán nhãn tay | 150 tin (75 nhà, 75 đất), seed 42, `id` nối ngược về `danang_raw` | `data/labels/label_sample.csv`, `data/interim/scope_ids.csv`, công cụ `src/w2/label_tool.html` |
| So sánh nguồn ảnh vệ tinh (sơ bộ, từ LLM) | Đề xuất Esri World Imagery zoom 18, 256×256 (~147 m/ảnh); điều khoản tải hàng loạt chưa đọc | `docs/w2/B_nguon_anh_ve_tinh.md` |
| Tài liệu | Hướng dẫn chạy lại và ý nghĩa cột | `docs/w2/README_location.md`, `decision_log.md` |

Dữ liệu ngoài đã tải: `data/external/kontur/` (28,5 MB nén), `data/external/osm/` (đường có tên 6,2 MB + đường chỉ có ref 17 KB). Thư viện đã cài: geopandas, shapely, pyproj.

### Đã làm (08/11, đợt 2): sửa dữ liệu, đặc trưng, đánh giá
Số đầy đủ: `results_summary.md` mục H–M. Cách chạy lại: `docs/w2/README_pipeline.md`.

| Việc | Kết quả chính | File |
|---|---|---|
| Sửa lỗi đọc ngày đăng, tạo lại `df_scope` | 196 → 0 tin mất ngày; vẫn 50.537 tin, 89 tin đổi bản; kết luận tuần 1 không đổi | `src/w1/build_nb.py`, `archive/backup_truoc_sua_ngay/` |
| Bóc đặc trưng bằng regex (miễn phí) | Độ rộng đường nhà 18,5% → 56,9%; số tầng nhà 32,0% → 86,3%; độ phủ gần bằng LLM cũ | `src/lib/regex_extract.py` (44 test), `src/w2/step_tab_features.py`, `data/interim/tab_features.parquet` |
| Khung đánh giá dùng chung | Fold cố định 4 kịch bản, bootstrap theo đơn vị, mô hình mốc | `src/lib/eval_lib.py`, `archive/w2_archive/step_folds.py`, `archive/w2_archive/step_baseline.py`, `results/w2/` |
| Đặc trưng OSM | 52 đặc trưng cho 2.463 đơn vị; thêm 0,012 R² ngoài tọa độ (đường chưa thấy) | `src/w2/step_osm_download.py`, `src/w2/step_osm_features.py`, `archive/w2_archive/step_osm_eval.py`, `data/interim/listing_osm_features.parquet` |
| Đọc điều khoản Esri | Cấm tải về và cấm dùng để huấn luyện: **không dùng** | `decision_log.md` |
| Ảnh Sentinel-2 + độ cao (miễn phí) | Ảnh tổng hợp 10 m, 2 encoder, PCA; không thêm được gì rõ rệt khi đã có OSM | `src/w2/step_s2_composite.py`, `src/w2/step_s2_features.py`, `archive/w2_archive/step_sat_eval.py`, `data/interim/sat/`, `figures/fig_s2_composite.png` |
| Đối chứng tọa độ, hình tổng hợp | Phần lớn mức tăng của OSM là do biết vị trí | `archive/w2_archive/step_summary.py`, `archive/w2_archive/fig_summary.py`, `figures/fig_model_compare.png`, `figures/fig_feature_groups.png` |
| Kiểm tra dữ liệu còn nợ | Diện tích nhà là diện tích đất (97,4%); gắn cờ tin nghi ngờ, chưa xóa | `src/w2/step_data_checks.py`, `results/w2/data_flags.parquet` |
| Gợi ý nhãn cho 150 tin; kiểm tra regex trên 40 tin mới | Người dùng gán nhãn (nên gán mù `label_sample.csv` cho 50 tin đầu, xem `decision_log.md` mục 9); regex tìm đúng 92–100% (nhãn do LLM đọc) | `src/w2/step_prelabel.py`, `data/labels/label_sample_prefill.csv`, `src/w2/step_regex_holdout.py`, `src/w2/label_tool.html` |

Dữ liệu ngoài tải thêm: `data/external/osm/features/` (31 MB), `data/external/sentinel2/` (115 MB), `data/external/dem/` (44 MB), trọng số SSL4EO (94 MB, `data/external/weights/`), trọng số ImageNet (98 MB, trong cache torch). Thư viện cài thêm vào miniconda: lightgbm, statsmodels, rasterio, pystac-client. Tất cả miễn phí.

### Đã làm (10/11): kiểm tra độ vững của OSM
- `archive/w2_archive/step_osm_robust.py`: 5 lần chia fold × cấu hình thường, 3 lần × cấu hình lớn; so cặp có/không OSM. OSM thêm +0,012 R² ngoài tọa độ ở đường chưa thấy, ổn định qua mọi lần. Số liệu: `results_summary.md` mục O.
- Kiểm tra OSM hiện tại qua Nominatim: theo hệ hành chính sau 07/2025, không có cấp quận (`decision_log.md` lần 4, điểm 5).
- Tương quan diện tích – mặt tiền trên mọi tin có mặt tiền (`results_summary.md` mục P).
- Bốn điểm mentor hỏi (`src/w2/step_mentor_checks.py`, `results_summary.md` mục Q, hình `figures/fig_pearson_spearman_gap.png`): diện tích sàn nghi 0,6% tin nhà (Shophouse 7,6%); VIF chỉ cao ở phòng ngủ/phòng tắm; 6 cặp Pearson–Spearman chênh > 0,10; danh sách cột chép lặp ở 5 script. Chưa sửa gì; 3 đề xuất xử lý diện tích sàn chờ chọn.
- Sửa lỗi mất dấu phẩy ở cột gốc và lỗi regex đọc "m2" (`regex_extract.py`, `step_tab_features.py`; `tab_features.parquet` tạo lại, bản cũ ở `archive/backup_truoc_sua_ngay/`): 20 tin đổi mặt tiền, 1 tin đổi độ rộng đường. Độ nhạy diện tích sàn (`archive/w2_archive/step_floorarea_sensitivity.py`): bỏ 136 tin nghi, R² +0,002. Chi tiết `results_summary.md` mục R.
- Hình tương quan cho báo cáo (`src/w2/fig_corr_report.py`): `fig5b_corr_house.png`, `fig6b_corr_land.png` (trên Spearman, dưới Pearson), `fig_corr_gap_examples.png`; hệ số góc ln mặt tiền theo ln diện tích. `results_summary.md` mục S.
- **Ghi chú khi chốt đặc trưng:** cân nhắc chặn trên hoặc gắn cờ cho tin có > 8 phòng ngủ (2,42% tin nhà có số phòng ngủ; khả năng nhà cho thuê từng phòng), vì nhóm này kéo Pearson phòng ngủ – phòng tắm từ 0,80 lên 0,93 (`results_summary.md` mục S). Chưa làm.

### Còn tồn tại
- `archive/w2_archive/step_c_d.py` đã lỗi thời (bị `step_location.py` thay), không chạy lại.
- Lần cài đầu nhầm sang Python 3.11 của hệ thống (scikit-learn, lightgbm, statsmodels); không ảnh hưởng dự án, chưa gỡ. Dự án chạy bằng `C:\Users\ADMIN\miniconda3\python.exe`.

### Nhật ký sự cố và cách xử lý (08/11, đợt 2)
| Sự cố | Cách xử lý |
|---|---|
| Cài scikit-learn, lightgbm, statsmodels vào Python 3.11 hệ thống, trong khi dự án chạy bằng miniconda | Cài lại lightgbm, statsmodels vào miniconda (scikit-learn đã có); bản 3.11 bỏ không dùng |
| Sửa lỗi ngày đăng làm `df_scope` đổi | Sao lưu trước vào `archive/backup_truoc_sua_ngay/`; `step_a_e.py` kiểm tra mẫu 150 tin vẫn còn trong phạm vi và không ghi đè |
| Fold theo phường xáo trộn cho cỡ fold lệch (2.854–13.542 tin) | Đổi sang `GroupKFold` không xáo trộn (~10.100 tin mỗi fold); xóa kết quả cũ, chạy lại từ đầu |
| Sau khi sửa regex (số tầng có gác lửng, mặt tiền theo "ngang", cờ 2 mặt tiền) kết quả mô hình đã chạy bị cũ | Dừng tiến trình đang chạy, xóa `results.csv`, chạy lại `step_baseline.py` và `step_osm_eval.py` |
| Dựng ảnh Sentinel-2: hết bộ nhớ (cần 465 MB một mảng 30 lớp), ổ C còn 6–9 GB | Viết lại để ghi từng cảnh ra đĩa rồi lấy trung vị theo khối; giảm 6 → 4 cảnh mỗi ô lưới (20 cảnh dùng được); file tạm tự xóa |
| Trọng số SSL4EO tải lỗi 404 | Lấy URL đúng từ mã nguồn torchgeo (băm commit khác) |
| Hình ảnh tổng hợp: khung phóng to nhầm vị trí | Căn khung quanh trung vị các điểm lấy mẫu |
| Regex nhầm "mặt tiền 7m5 Nguyễn Đức An" (độ rộng đường) thành mặt tiền, phát hiện khi so với 150 nhãn | Ưu tiên chữ "ngang" khi bóc mặt tiền; thêm test (lưu ý: sửa theo chính 150 tin này nên số khớp trên mẫu đó lạc quan, đã có thêm 40 tin mới để kiểm tra) |
| Lỗi báo cáo giữa chừng: nói OSM "giúp rất nhiều" ở phường chưa thấy | Đối chứng tọa độ cho thấy phần lớn là do biết vị trí; đã đính chính với người dùng và ghi ở `results_summary.md` mục K |

### File đã sửa hoặc ghi đè (đợt 2)
- **Chạy lại ghi đè (bản cũ ở `archive/backup_truoc_sua_ngay/`):** `df_scope.parquet`, `data/processed/df_scope_nodedup.parquet`, `results/w1/funnel.csv`, `results/w1/r1_r3_results.json`, `results/w1/r5_results.json`, ba notebook R1–R5, `figures/fig1..fig6`, `fig_monthly.png`, `fig_llm_coverage.png`, `data/interim/scope_ids.csv`, `data/interim/listing_location.parquet`, `data/interim/units_match.csv`. Hình `fig_wards47_map.png`, `fig_anhai_check.png` cũng được tạo lại.
- **Sửa mã:** `src/w1/build_nb.py` (đọc ngày ISO8601), `src/w2/step_a_e.py` (ISO8601, không ghi đè mẫu nhãn), `src/w2/label_tool.html` (điền sẵn cột `goi_y_*`), `docs/w2/README_location.md`.
- **Mục R1–R5 ở đầu `results_summary.md` giữ số cũ (trước sửa ngày)**; chênh lệch ghi ở mục H. Báo cáo tuần 1 (`.docx`) không sửa.
- **Bảng kết quả mô hình:** `results/w2/results.csv` chỉ có M0–M9 (bảng + vị trí + OSM); kết quả có ảnh nằm ở `results/w2/sat_compare.csv`, bảng đầy đủ nhất là `results/w2/summary_table.csv`. Nhật ký chạy: `results/w2/log_*.txt`.

### Kế hoạch tuần 1 → trạng thái
| Việc trong báo cáo tuần 1, mục 5 | Trạng thái |
|---|---|
| Ranh giới phường, cắt đường theo phường | Xong |
| Chuẩn hóa tên đường, tính lại đơn vị | Xong |
| Điểm cách 250 m dọc đường | Xong |
| Gán nhãn tay 100–150 tin | Đã có gợi ý nhãn; **chờ người dùng soát** |
| ΔR² cho số tầng/phòng ngủ/phòng tắm | Xong (`results/w2/feature_groups.csv`); VIF nhóm này chưa làm |
| Chi phí LLM trên 200 tin | Không làm: regex thay thế, chờ nhãn người |
| Tải thử ảnh vệ tinh, thử encoder | Xong, đổi sang Sentinel-2 toàn bộ 6.349 điểm vì Esri cấm |
| Dữ liệu OSM tiện ích | Xong |
| Kiểm tra thêm dữ liệu | Xong phần tin thuê, giá lệch, diện tích sàn/đất; gộp nhầm chưa đọc thêm |

### Việc tiếp theo (đề xuất, chưa làm)
Cập nhật cột trạng thái khi bắt đầu/xong.

| # | Việc | Dùng cho bước sau | Cần người dùng | Trạng thái |
|---|---|---|---|---|
| 1 | Gán nhãn 150 tin bằng `src/w2/label_tool.html` (gán mù 50 tin đầu bằng `label_sample.csv`, so với gợi ý, rồi mới dùng prefill cho phần còn lại), sau đó đo độ chính xác regex bằng nhãn người | Chốt đặc trưng; quyết định có cần LLM không | **Người dùng soát** | Chờ |
| 2 | Chốt 3 đề xuất ở `decision_log.md` (lần 3, mục 8): mốc gồm tọa độ, OSM trực tiếp, ảnh là kết quả âm | Hướng đi của báo cáo | **Người dùng/mentor** | Chờ |
| 3 | Thử khôi phục tên đường/phường cho 43.942 tin bị loại ở bước 4 của phễu; đo trước tỉ lệ cứu được và độ tin cậy | Thêm dữ liệu, giảm giới hạn lớn nhất của phạm vi | Không (miễn phí) | Chưa |
| 4 | Mô hình cuối: tinh chỉnh tham số trên fold cố định, nhiều seed, độ nhạy khi lọc tin có cờ, sai số theo quận và phân khúc | Kết quả chính của báo cáo | Không (miễn phí) | Chưa |
| 5 | Báo cáo tuần 2 theo mẫu tuần 1 (sửa lại câu "tên phường cũ" ở tuần 1) | Nộp mentor | Không | Chưa |
| 6 | Đối chiếu ranh giới Kontur 2023 với nguồn chính thức (VNSDI) nếu có lớp theo hệ 47 phường; đo xem số tin đổi phường nhiều không | Giảm nghi ngờ về ranh giới | **Người dùng mở VNSDI** (trang cần trình duyệt, có reCAPTCHA) | Chờ |

Không làm nếu chưa có quyết định: chạy LLM trả phí; mua ảnh độ phân giải cao.

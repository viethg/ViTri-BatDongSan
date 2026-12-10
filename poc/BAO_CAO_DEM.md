# Báo cáo chạy đêm PoC (kiểm khớp)

Viết lúc 2026-11-27 05:49:36 bởi `poc/chay_dem.py`. Ngưỡng chốt trước: docs/app/SPEC_POC.md mục 3 và "Quyết định khi duyệt" 3.

## Trạng thái từng bước

| Bước | Trạng thái | Thời gian (phút, gồm lần thử lại; bước làm từ lần chạy trước ghi —) |
|---|---|---|
| xuat | xong | — |
| K0a | xong | 0.3 |
| K1 | xong | — |
| K2 | xong | — |
| K4 | xong | — |
| K0b | xong | 0.9 |
| dn_TB_ban1 | xong | — |
| dn_TB_ban2 | xong | 34.6 |
| hcm_TB_ban1 | xong | 86.9 |
| dn_TB | xong | 18.8 |
| xuat_hcm | xong | 0.3 |
| xuat_hn | xong | 0.1 |
| hcm_K1 | xong | 0.1 |
| hcm_K2 | xong | 23.0 |
| hcm_K4 | xong | 0.0 |
| hcm_K0a | xong | 0.2 |
| hcm_TB | xong | 94.1 |
| hcm_K0b | xong | 2.5 |
| hn_K1 | xong | 0.1 |
| hn_K2 | xong | 20.9 |
| hn_K4 | xong | 0.0 |
| hn_K0a | xong | 0.2 |
| hn_TB | xong | 61.3 |
| dn_K0b | xong | 6.9 |
| ben_dn | xong | 1.9 |
| ben_hcm | xong | 1.8 |
| ben_hn | xong | 0.8 |
| app | xong | 0.3 |

## Kết quả từng phép kiểm

| Phép | Khối | n | Lệch lớn nhất | Ngưỡng | Đạt | Ghi chú |
|---|---|---|---|---|---|---|
| K0a | dự đoán một tin (vector đã lưu) | 50 | 0.000e+00 | ≤ 1e-6 mọi tin | ĐẠT | 50/50 tin đạt |
| K1 | mô hình từ file × ma trận đã lưu | 8,324 | 0.000e+00 | ≤ 1e-6 | ĐẠT |  |
| K2 | đặc trưng bảng: frontage_width (hợp nhất) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | nguồn của frontage_width | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | đặc trưng bảng: road_width (hợp nhất) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | nguồn của road_width | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | đặc trưng bảng: floor_count (hợp nhất) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | nguồn của floor_count | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | đặc trưng bảng: bedroom_count (hợp nhất) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | nguồn của bedroom_count | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | đặc trưng bảng: bathroom_count (hợp nhất) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | nguồn của bathroom_count | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | cờ co_kiet | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_mat_tien | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_lo_goc | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_2_mat_tien | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_cap4 | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_so | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_oto | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_kinh_doanh | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_gan_bien | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_noi_that | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_dang_thue | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_khu_do_thi | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_can_gap | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cờ co_toa_can_ho | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cột ln_area (như load_p1) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cột la_dat (như load_p1) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cột mt_tren_can_dt (như load_p1) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cột ln_road (như load_p1) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cột thang_idx (như load_p1) | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | cột loai | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | cột huong | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | định vị: số tin bị từ chối | 51,511 | 0.000e+00 | 0 | ĐẠT |  |
| K2 | định vị: unit_id và mức vị trí | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | định vị: unit_cv | 51,511 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| K2 | tọa độ x, y_utm | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | 53 cột OSM | 51,511 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | mức giá khu vực te_quan (tập khóa) | 8,324 | 0.000e+00 | ≤ 1e-9 | ĐẠT |  |
| K2 | mức giá khu vực te_phuong (tập khóa) | 8,324 | 0.000e+00 | ≤ 1e-9 | ĐẠT |  |
| K2 | mức giá khu vực te_unit (tập khóa) | 8,324 | 0.000e+00 | ≤ 1e-9 | ĐẠT |  |
| K2 | mức giá khu vực n_unit_train (tập khóa) | 8,324 | 0.000e+00 | ≤ 1e-9 | ĐẠT |  |
| K2 | văn bản đã che (so chuỗi) | 8,324 | 0.000e+00 | 0 chuỗi khác | ĐẠT |  |
| K2 | txt_ridge | 8,324 | 0.000e+00 | ≤ 1e-9 | ĐẠT | kiểu float32 |
| K2 | 15 cột điều chế dc_* | 8,324 | 0.000e+00 | bằng nhau | ĐẠT |  |
| K2 | PCA văn bản (vector đã lưu, theo lô) | 8,324 | 0.000e+00 | ≤ 1e-6 | ĐẠT | kiểu float32 |
| K2 | ma trận 131 cột ráp theo lô | 8,324 | 0.000e+00 | ≤ 1e-6 | ĐẠT |  |
| K2 | dự đoán từ ma trận ráp theo lô | 8,324 | 0.000e+00 | ≤ 1e-6 | ĐẠT |  |
| K4 | bộ mã hóa học lại × bản đã lưu (tin CV) | 2,000 | 0.000e+00 | 0 | ĐẠT | 2000 tin có đơn vị đã thấy |
| K0b | tỉ lệ tin \|Δ\| ≤ 0,001 | 50 | 0.000e+00 | ≥ 99% tin | ĐẠT | 50/50 tin |
| K0b | mọi tin \|Δ\| ≤ 0,01 | 50 | 0.000e+00 | ≤ 0,01 | ĐẠT |  |
| K0b | (tham khảo) lệch vector câu lớn nhất; số tin \|Δ\| ≤ 1e-6 | 50 | 1.170e-05 | — | ĐẠT | 50/50 tin |
| dn toàn bộ (lần 1, PCA một dòng chưa sửa) | dự đoán một tin (vector câu đã lưu) | 8,324 | 5.500e-03 | ≤ 1e-6 mọi tin | **KHÔNG ĐẠT** | 8,323/8,324 tin đạt; từ chối 0 |
| dn toàn bộ (lần 2, PCA lô 2 dòng) | dự đoán một tin (vector câu đã lưu) | 8,324 | 0.000e+00 | ≤ 1e-6 mọi tin | ĐẠT | 8,324/8,324 tin đạt; từ chối 0 |
| hcm toàn bộ (lần 1, PCA lô 2 dòng) | dự đoán một tin (vector câu đã lưu) | 50,213 | 3.533e-03 | ≤ 1e-6 mọi tin | **KHÔNG ĐẠT** | 50,202/50,213 tin đạt; từ chối 0 |
| dn toàn bộ tập khóa | dự đoán một tin (vector câu đã lưu) | 8,324 | 0.000e+00 | ≤ 1e-6 mọi tin | ĐẠT | 8,324/8,324 tin đạt; từ chối 0 |
| hcm xuất | poc/xuat_tp.py | 0 | 0.000e+00 | — | ĐẠT |  |
| hn xuất | poc/xuat_tp.py | 0 | 0.000e+00 | — | ĐẠT |  |
| hcm K1 | mô hình từ file × ma trận đã lưu | 50,213 | 0.000e+00 | ≤ 1e-6 | ĐẠT |  |
| hcm K2 | đặc trưng bảng: frontage_width (hợp nhất) | 70,213 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hcm K2 | nguồn của frontage_width | 70,213 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hcm K2 | đặc trưng bảng: road_width (hợp nhất) | 70,213 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hcm K2 | nguồn của road_width | 70,213 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hcm K2 | đặc trưng bảng: floor_count (hợp nhất) | 70,213 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hcm K2 | nguồn của floor_count | 70,213 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hcm K2 | đặc trưng bảng: bedroom_count (hợp nhất) | 70,213 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hcm K2 | nguồn của bedroom_count | 70,213 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hcm K2 | đặc trưng bảng: bathroom_count (hợp nhất) | 70,213 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hcm K2 | nguồn của bathroom_count | 70,213 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hcm K2 | 14 cờ | 70,213 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hcm K2 | định vị: số tin bị từ chối | 70,213 | 0.000e+00 | 0 | ĐẠT |  |
| hcm K2 | quận, phường, đơn vị (tin CV) so với df_scope | 20,000 | 0.000e+00 | 0 ô khác | ĐẠT |  |
| hcm K2 | cột bảng và cờ (tập khóa) so với ma trận | 50,213 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hcm K2 | loai, huong (tập khóa) | 50,213 | 1.000e+00 | 0 ô khác | **KHÔNG ĐẠT** |  |
| hcm K2 | mức giá khu vực (4 cột, tập khóa) | 50,213 | 0.000e+00 | ≤ 1e-9 | ĐẠT |  |
| hcm K2 | văn bản đã che (so chuỗi) | 50,213 | 0.000e+00 | 0 chuỗi khác | ĐẠT |  |
| hcm K2 | txt_ridge | 50,213 | 0.000e+00 | ≤ 1e-9 | ĐẠT |  |
| hcm K2 | 15 cột điều chế | 50,213 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hcm K2 | PCA văn bản (vector đã lưu) | 50,213 | 0.000e+00 | ≤ 1e-6 | ĐẠT |  |
| hcm K2 | dự đoán từ ma trận ráp theo lô | 50,213 | 0.000e+00 | ≤ 1e-6 | ĐẠT |  |
| hcm K4 | bộ mã hóa học lại × bản đã lưu (tin CV) | 2,000 | 0.000e+00 | 0 | ĐẠT | 2000 tin có đơn vị đã thấy |
| hcm K0a (50 tin) | dự đoán một tin (vector câu đã lưu) | 50 | 0.000e+00 | ≤ 1e-6 mọi tin | ĐẠT | 50/50 tin đạt; từ chối 0 |
| hcm toàn bộ tập khóa | dự đoán một tin (vector câu đã lưu) | 50,213 | 0.000e+00 | ≤ 1e-6 mọi tin | ĐẠT | 50,213/50,213 tin đạt; từ chối 0 |
| hcm K0b (300 tin nhúng lại) | tỉ lệ tin \|Δ\| ≤ 0,001 | 300 | 0.000e+00 | ≥ 99% tin | ĐẠT | 300/300 tin |
| hcm K0b (300 tin nhúng lại) | mọi tin \|Δ\| ≤ 0,01 | 300 | 0.000e+00 | ≤ 0,01 | ĐẠT | từ chối 0 |
| hcm K0b (300 tin nhúng lại) | (tham khảo) lệch vector câu lớn nhất; số tin \|Δ\| ≤ 1e-6 | 300 | 1.234e-04 | — | ĐẠT | 300/300 tin |
| hn K1 | mô hình từ file × ma trận đã lưu | 41,458 | 0.000e+00 | ≤ 1e-6 | ĐẠT |  |
| hn K2 | đặc trưng bảng: frontage_width (hợp nhất) | 61,458 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hn K2 | nguồn của frontage_width | 61,458 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hn K2 | đặc trưng bảng: road_width (hợp nhất) | 61,458 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hn K2 | nguồn của road_width | 61,458 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hn K2 | đặc trưng bảng: floor_count (hợp nhất) | 61,458 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hn K2 | nguồn của floor_count | 61,458 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hn K2 | đặc trưng bảng: bedroom_count (hợp nhất) | 61,458 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hn K2 | nguồn của bedroom_count | 61,458 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hn K2 | đặc trưng bảng: bathroom_count (hợp nhất) | 61,458 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hn K2 | nguồn của bathroom_count | 61,458 | 0.000e+00 | 0 tin khác | ĐẠT |  |
| hn K2 | 14 cờ | 61,458 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hn K2 | định vị: số tin bị từ chối | 61,458 | 0.000e+00 | 0 | ĐẠT |  |
| hn K2 | quận, phường, đơn vị (tin CV) so với df_scope | 20,000 | 0.000e+00 | 0 ô khác | ĐẠT |  |
| hn K2 | cột bảng và cờ (tập khóa) so với ma trận | 41,458 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hn K2 | loai, huong (tập khóa) | 41,458 | 0.000e+00 | 0 ô khác | ĐẠT |  |
| hn K2 | mức giá khu vực (4 cột, tập khóa) | 41,458 | 0.000e+00 | ≤ 1e-9 | ĐẠT |  |
| hn K2 | văn bản đã che (so chuỗi) | 41,458 | 0.000e+00 | 0 chuỗi khác | ĐẠT |  |
| hn K2 | txt_ridge | 41,458 | 0.000e+00 | ≤ 1e-9 | ĐẠT |  |
| hn K2 | 15 cột điều chế | 41,458 | 0.000e+00 | bằng nhau | ĐẠT |  |
| hn K2 | dự đoán từ ma trận ráp theo lô | 41,458 | 0.000e+00 | ≤ 1e-6 | ĐẠT |  |
| hn K4 | bộ mã hóa học lại × bản đã lưu (tin CV) | 2,000 | 0.000e+00 | 0 | ĐẠT | 2000 tin có đơn vị đã thấy |
| hn K0a (50 tin) | dự đoán một tin | 50 | 0.000e+00 | ≤ 1e-6 mọi tin | ĐẠT | 50/50 tin đạt; từ chối 0 |
| hn toàn bộ tập khóa | dự đoán một tin | 41,458 | 0.000e+00 | ≤ 1e-6 mọi tin | ĐẠT | 41,458/41,458 tin đạt; từ chối 0 |
| dn K0b (1000 tin nhúng lại) | tỉ lệ tin \|Δ\| ≤ 0,001 | 1,000 | 1.489e-03 | ≥ 99% tin | ĐẠT | 999/1,000 tin |
| dn K0b (1000 tin nhúng lại) | mọi tin \|Δ\| ≤ 0,01 | 1,000 | 1.489e-03 | ≤ 0,01 | ĐẠT | từ chối 0 |
| dn K0b (1000 tin nhúng lại) | (tham khảo) lệch vector câu lớn nhất; số tin \|Δ\| ≤ 1e-6 | 1,000 | 2.455e-04 | — | ĐẠT | 999/1,000 tin |
| dn độ bền | 300 tin giá trị biên: không sập, có giá hoặc từ chối rõ ràng | 300 | 0.000e+00 | 0 tin hỏng | ĐẠT | có giá 213, từ chối 87, lỗi 0 |
| hcm độ bền | 300 tin giá trị biên: không sập, có giá hoặc từ chối rõ ràng | 300 | 0.000e+00 | 0 tin hỏng | ĐẠT | có giá 213, từ chối 87, lỗi 0 |
| hn độ bền | 300 tin giá trị biên: không sập, có giá hoặc từ chối rõ ràng | 300 | 0.000e+00 | 0 tin hỏng | ĐẠT | có giá 213, từ chối 87, lỗi 0 |
| app dn | màn Định giá một tin (bấm Định giá) | 1 | 0.000e+00 | 0 lỗi | ĐẠT | 3 giây |
| app dn | màn Độ tin cậy theo phường | 1 | 0.000e+00 | 0 lỗi | ĐẠT |  |
| app hcm | màn Định giá một tin (bấm Định giá) | 1 | 0.000e+00 | 0 lỗi | ĐẠT | 2 giây |
| app hcm | màn Độ tin cậy theo phường | 1 | 0.000e+00 | 0 lỗi | ĐẠT |  |
| app hn | màn Định giá một tin (bấm Định giá) | 1 | 0.000e+00 | 0 lỗi | ĐẠT | 2 giây |
| app hn | màn Độ tin cậy theo phường | 1 | 0.000e+00 | 0 lỗi | ĐẠT |  |
| app | màn Tra tin tập kiểm tra cuối | 1 | 0.000e+00 | 0 lỗi | ĐẠT |  |
| app | màn Giới hạn | 1 | 0.000e+00 | 0 lỗi | ĐẠT |  |

## Nghỉ, thử lại, khởi động lại

- Số lần nghỉ vì thiếu RAM: 5 (tổng 5 phút)
- Số lần thử lại vì lỗi: 0
- Số lần runner khởi động: 8 (giám sát khởi động runner, kể cả lần đầu: 3; khởi động lại nhúng Hà Nội: 0)

Nhật ký đầy đủ: `poc/trang_thai/log_chay_dem.txt`; số kiểm: `results/w6/poc/log_kiem_khop.txt`, `results/w6/poc/kiem_khop.csv`.

Cổng làm giao diện: K0a, K1, K2, K4 đạt hết và K0b đạt cả hai ngưỡng. Không đạt thì không nới ngưỡng; người dùng quyết.

## Kiểm hồi quy và kiểm thử trước báo cáo (27/11; decision_log điểm 407–409)

Mục này viết tay (không do `chay_dem.py` sinh). Lưu ý: chạy lại `poc/chay_dem.py` sẽ ghi đè cả file này.

### Kiểm hồi quy (bản đầy đủ dừng 16:05, đổi sang bản rút gọn): 80/80 mục đạt

Đường tính giá đoán không đổi từ lần chạy toàn bộ tập khóa cuối (điểm 408): `git diff 90d20d2 HEAD` trên `lib_poc.py`, `giao_tiep.py` chỉ thêm đọc `khoang.json` và `khoang_90 = exp(y + q)`; dữ liệu PoC không đổi trừ `khoang.json`. Kết quả toàn bộ tập khóa ở trên (TP. HCM 50.213/50.213, Hà Nội 41.458/41.458) vẫn là bằng chứng chính.

| Phép | Commit | n | Lệch lớn nhất | Đạt | Ghi chú |
|---|---|---|---|---|---|
| Đà Nẵng K1 | f1df08c | 8.324 | 0 | 1/1 | |
| Đà Nẵng K2 | f1df08c | 51.511 | 0 | 46/46 | |
| Đà Nẵng K4 | f1df08c | 2.000 | 0 | 1/1 | |
| Đà Nẵng K0a | f1df08c | 50 | 0 | 1/1 | 50/50 tin |
| Đà Nẵng K0b (RÚT GỌN 50 tin; lần trước 1.000) | f1df08c | 50 | 0 (vector câu 1,17e-5) | 3/3 | 50/50 tin \|Δ\| ≤ 0,001 |
| Đà Nẵng toàn bộ tập khóa | f1df08c | 8.324 | 0 | 1/1 | 8.324/8.324 tin; 17,1 phút |
| TP. HCM K1 | f1df08c | 50.213 | 0 | 1/1 | |
| TP. HCM K4 | a633573 | 2.000 | 0 | 1/1 | |
| TP. HCM K0a | a633573 | 50 | 0 | 1/1 | 50/50 tin |
| TP. HCM mẫu 5.000 tin tập khóa (seed 42) | a633573 | 5.000 | 0 | 1/1 | 5.000/5.000 tin; 6,9 phút |
| Hà Nội K1 | a633573 | 41.458 | 0 | 1/1 | |
| Hà Nội K4 | a633573 | 2.000 | 0 | 1/1 | |
| Hà Nội K0a | a633573 | 50 | 0 | 1/1 | 50/50 tin |
| Hà Nội mẫu 5.000 tin tập khóa (seed 42) | a633573 | 5.000 | 0 | 1/1 | 5.000/5.000 tin; 5,5 phút |
| Độ bền Đà Nẵng / TP. HCM / Hà Nội | a633573 | 300 × 3 | 0 tin hỏng | 3/3 | mỗi thành phố: có giá 213, từ chối 87, lỗi 0 |
| kiem_khoang (hằng số, khoảng một tin, AppTest mọi màn × 3) | a633573 | — | 0 | 16/16 | |

Không chạy lại: K2 TP. HCM, Hà Nội (bản đầy đủ dừng ở TP. HCM K2 lô 4/8), K0b TP. HCM. Nghỉ chờ RAM: 2 lần (2 phút). Chi tiết: `results/w6/poc/hoi_quy_2711.csv`, `results/w6/poc/log_hoi_quy_2711.txt`.

### Khởi động sạch (theo HUONG_DAN, PowerShell mới)

| Đo | Kết quả |
|---|---|
| Máy chủ trả lời (`/_stcore/health`) | 5,9 giây |
| Dòng "You can now view your Streamlit app" | khoảng 7 giây |
| Lần định giá đầu, Đà Nẵng (AppTest, tiến trình mới) | 25,7 giây; lần sau 0,5 giây |
| Lần định giá đầu, TP. HCM | 18,2 giây nếu là thành phố đầu tiên; 1,0 giây nếu đã định giá Đà Nẵng trước; lần sau 0,5 giây |
| Lần định giá đầu, Hà Nội | 0,9 giây; lần sau 0,3 giây |

Thời gian định giá đo bằng AppTest (máy không có trình duyệt tự động), chưa đo bằng bấm trong trình duyệt: bước 2, 4 của `poc/KIEM_THU_NGUOI_DUNG.md`.

Lệch giữa HUONG_DAN/app và thực tế (chưa sửa):
1. Màn Giới hạn trong app còn ghi "Chỉ nhà đất Đà Nẵng", chỉ có số CV Đà Nẵng; tên tab trình duyệt "Định giá nhà đất Đà Nẵng (PoC)".
2. HUONG_DAN không nói tháng đăng chỉ chọn được đến 03/2026.
3. Lần định giá đầu, cửa sổ PowerShell in cảnh báo của thư viện tách từ (pyvi) và thanh "Loading weights": vô hại nhưng HUONG_DAN chưa nói.
4. Màn Tra tin ghi "121/124 mục kiểm khớp đạt": số này tính cả 2 lần chạy cũ đã thay và 1 ô hướng nhà đã chấp nhận (điểm 402); HUONG_DAN chưa giải thích.

### Câu thông báo đề xuất sửa (CHƯA SỬA, chờ duyệt)

| # | Câu hiện tại (rút gọn) | Vấn đề | Đề xuất |
|---|---|---|---|
| 1 | Mọi số trên app: "70.1 triệu đồng/m²", "13.7%", "ngoài khoảng 18.056–415 m²" | Dấu chấm thập phân; "18.056" đọc thành mười tám nghìn | Định dạng số kiểu Việt Nam (70,1; 13,7%; 18,1–415 m²); ngưỡng làm tròn 1 chữ số |
| 2 | Từ chối: "Đoạn đường (đường × phường × quận) không có trong dữ liệu: mô hình không đoán được tin cậy cho vị trí này, nên không đưa ra giá." | Ký hiệu ×, câu lủng củng | "Chưa định giá được: đoạn đường này chưa có trong dữ liệu của mô hình. Hãy chọn một đường trong danh sách." (dùng chung cho "Đường khác" và mọi biến thể) |
| 3 | Từ chối: "Phường không có đặc trưng OSM", "Phường không có tọa độ" | Lộ tên nguồn dữ liệu | "Chưa định giá được: thiếu dữ liệu bản đồ của phường này." |
| 4 | "Đường này chỉ định vị được tới phường: tọa độ, tiện ích xung quanh lấy theo cả phường. Trên tập kiểm tra cuối, sai số trung vị 13.7% so với 10.7%…" | Thuật ngữ "định vị", "tập kiểm tra cuối", "sai số trung vị" | "Chỉ biết tin nằm ở phường nào, không rõ đoạn đường, nên mô hình dùng vị trí và tiện ích trung bình của cả phường. Với các tin như vậy, giá đoán thường lệch khoảng 13,7% (so với 10,7% khi biết đoạn đường)." |
| 5 | "Phường có ít dữ liệu để đánh giá độ tin cậy (dưới 30 tin trên tập kiểm tra cuối)." | "tập kiểm tra cuối" | "Chưa đủ tin ở phường này để biết mô hình đoán chính xác đến đâu." |
| 6 | "Mặt tiền nhập (45 m) bị bỏ qua theo luật làm sạch của dữ liệu học (ngoài khoảng hợp lệ, chiều sâu lô dưới 3 m, hoặc nghi mất dấu phẩy)…" | Quá kỹ thuật | "Không dùng mặt tiền bạn nhập (45 m): giá trị này nằm ngoài khoảng hợp lệ hoặc có vẻ nhập nhầm (ví dụ 45 thay cho 4,5). Mô hình dùng số đọc được từ mô tả, nếu có." |
| 7 | "Mặt tiền nhập (8) khác giá trị đọc từ mô tả (5); mô hình dùng giá trị nhập (giá trị nhập trước, như dữ liệu học)." | Thiếu đơn vị; ngoặc kỹ thuật | "Mặt tiền bạn nhập (8 m) khác số trong mô tả (5 m). Mô hình dùng số bạn nhập; kiểm lại nếu nhập nhầm." |
| 8 | "… hiếm gặp với loại hình này (ngoài khoảng a–b của 99% dữ liệu học); dự đoán kém tin cậy." | "99% dữ liệu học" | "… ít gặp với loại hình này (99% tin mô hình đã học nằm trong khoảng a–b); giá đoán kém tin cậy hơn." |
| 9 | "Mô tả trống hoặc rất ngắn (dưới 50 ký tự): … sai số có thể lớn hơn (chưa đo riêng)." | "(chưa đo riêng)" | "Mô tả trống hoặc quá ngắn. Mô hình đọc nhiều thông tin từ mô tả, nên giá đoán có thể kém chính xác; hãy dán đầy đủ mô tả của tin." |
| 10 | "Giá/m² đoán nằm ở vùng ít dữ liệu (ngoài 99% giá/m² của dữ liệu học cùng loại hình)." | Thuật ngữ | "Giá đoán rất cao hoặc rất thấp so với các tin cùng loại mô hình đã học, nên kém tin cậy hơn." |
| 11 | "Chưa có khoảng dự đoán cho mô hình {v8/h8s/hn_7e} của …" | Lộ tên mô hình; hiện không còn xảy ra | Bỏ, hoặc "Chưa có khoảng 90% cho thành phố này." |
| 12 | Chọn thành phố: "Đà Nẵng (mô hình v8)" …; thanh bên: "(Đà Nẵng v8, TP. HCM h8s, Hà Nội hn_7e)" | Tên nội bộ | Chỉ tên thành phố; thanh bên: "Mô hình đã chấm trên tập kiểm tra cuối, không học lại trong app." Tên mô hình để ở HUONG_DAN |
| 13 | Câu dưới khoảng 90% (TP. HCM, Hà Nội): "…phân vị phần dư ngoài fold của h8s trên phần CV (khác cách U0 của Đà Nẵng)… trên CV (chéo fold) 90,0%"; Đà Nẵng: "theo cách U0 … trên CV 90,7%" | Thuật ngữ, tên nội bộ | "Khoảng 90%: khoảng giá mà khoảng 9/10 tin thật rơi vào. Kiểm trên tin mô hình chưa thấy: chứa 90,0% số tin (tập kiểm tra cuối)." Cách tính để ở HUONG_DAN |
| 14 | Biểu đồ: trục "Đóng góp vào ln(giá/m²)"; chú thích "Đóng góp cộng được trên thang ln(giá/m²), tính so với mốc của mô hình…" | "ln", "mốc" | Trục "Mức ảnh hưởng"; "Thanh dài hơn = ảnh hưởng lớn hơn. Phần trăm là mức đẩy lên/kéo xuống xấp xỉ của riêng từng nhóm, không cộng dồn được." |
| 15 | Cụm từ: "…điểm văn bản (thang ln giá/m²)… Số trong mô tả đã được che (<số>, <đv>)…" | Thuật ngữ, ký hiệu | "Các cụm từ trong mô tả làm giá đoán tăng/giảm nhiều nhất. Mọi con số trong mô tả được che trước khi mô hình đọc, nên mô hình không lấy giá hay diện tích từ mô tả." |
| 16 | "Sai số trung vị (MdAPE) trên tập kiểm tra cuối: X% (n = N tin)." | MdAPE, n | "Ở phường này, một nửa số tin kiểm tra có giá đoán lệch dưới X% so với giá rao (N tin)." |
| 17 | Màn Tra tin: "Kiểm khớp: 121/124 mục kiểm khớp đạt (poc/BAO_CAO_DEM.md)"; "Độ phủ khoảng U0 90%", "Khoảng U0 90%"; "Mã tin" (r50…) | Số gây hiểu nhầm, đường dẫn file, U0 | "Kiểm khớp: đường tính một tin cho đúng giá đoán đã chấm ở toàn bộ 8.324 tin."; "Khoảng 90%"; "Mã tin (nội bộ)" |
| 18 | Màn phường: cột "MdAPE", "MdPE", "n tập kiểm tra cuối", "n dữ liệu học (CV)"; khung "Không có ranh phường trên máy…" | Thuật ngữ | "Sai số trung vị (%)", "Lệch trung vị (%, dương = đoán cao)", "Số tin kiểm tra", "Số tin học"; "Chưa có bản đồ phường của thành phố này; hiện bảng xếp hạng." |
| 19 | Chữ "Đang tính…" khi lần đầu mất 18–26 giây | Người dùng tưởng treo | "Đang tính… (lần đầu mất khoảng 20–30 giây để nạp mô hình đọc mô tả)" |
| 20 | Lỗi không bắt (ví dụ md5 dữ liệu lệch): Streamlit hiện traceback tiếng Anh, "md5 … lệch: dừng" | Quá kỹ thuật | Bắt lỗi ở app: "App không chạy được vì dữ liệu mô hình khác bản đã kiểm. Chạy lại bước xuất dữ liệu (README_KY_THUAT.md)." |

Ngoài câu thông báo: màn Giới hạn và tên tab cần cập nhật cho 3 thành phố (mục lệch 1 ở trên).

### Checklist kiểm tay

`poc/KIEM_THU_NGUOI_DUNG.md`: 15 bước; màn nên chụp: bước 2 (Định giá Đà Nẵng), 12 (Tra tin tập kiểm tra cuối), 13 (Độ tin cậy theo phường).

**Cập nhật (27/11 chiều, decision_log điểm 410–411):** cả 20 mục trên đã sửa theo đề xuất và nguyên tắc người dùng duyệt; kiểm `poc/kiem_chu.py` 23/23, `kiem_khoang` 16/16.

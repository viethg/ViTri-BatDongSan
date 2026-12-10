# Hình báo cáo tuần 3

Tạo bởi `src/w3/hinh_tuan3.py` (commit gốc 3e47679e9192cda7ba0e8de4f5924519468cd27a+sua_chua_commit), 19/11/2026. Không học lại mô hình nào; chỉ phần CV (43.187 tin), lần chia s42. Không hình nào chứa ô của bộ ảnh 0,6 m. Số đã vẽ của từng hình: `results/w3/hinh_w3_<số>.csv`.

## Hình 1. Hai thẻ chấm tay T4

- File: `figures/fig_w3_t4_vi_du_the.png`
- Nguồn: data/labels/w3/t4_khoa.csv, data/labels/w3/t4_nhan.csv, data/interim/units_geom_p1.gpkg, data/interim/wards_danang_47.gpkg, data/external/osm/osm_named_highways_danang.json
- Cách tính: (a) rút 1 đơn vị bằng seed 42 trong 47 đơn vị tầng A nhãn “Đúng” (xếp theo mã thẻ); (b) the_49. Khung, đoạn gán và 3 điểm (5%, 50%, 95% tổng chiều dài các mảnh) dựng như thẻ chấm trong src/w3/t4_dinh_vi.py. Không dùng ô nền bản đồ hay ảnh chụp.

| Hình | Mã thẻ | Đơn vị | Tầng | Nhãn | Ghi chú người chấm | Số tin CV | Số cụm (cách > 500 m) | Dài đoạn gán (m) |
|---|---|---|---|---|---|---|---|---|
| (a) | the_07 | An Trung Đông 7, An Hải Nam | A | Đúng |  | 16 | 1 | 390 |
| (b) | the_49 | Đà Sơn, Hòa Khánh Nam | B | Một phần | 2 không thấy ghi tên, đường gần 2 nhất ghi Nam Cao | 58 | 2 | 2.761 |

## Hình 2. Tọa độ và OSM theo bốn kịch bản

- File: `figures/fig_w3_vi_tri_kich_ban.png`
- Nguồn: results/w2/p1_ladder_delta.csv (thang tuần 2)
- Cách tính: Đọc nguyên ΔR² và KTC 95% (bootstrap theo nhóm đơn vị, 1.000 lần) của hai bước thang v3 − v2 và v4 − v3; kịch bản đơn vị chưa thấy lấy lần chia s42. Kịch bản tin tương lai chỉ có 11.545 tin kiểm tra.

| Kịch bản | Lần chia | Phép | ΔR² | KTC 2,5% | KTC 97,5% | n tin |
|---|---|---|---|---|---|---|
| Đơn vị chưa thấy | fold_don_vi_s42 | Tọa độ (v3 − v2) | 0,0324 | 0,0257 | 0,0404 | 43.187 |
| Đơn vị chưa thấy | fold_don_vi_s42 | OSM (v4 − v3) | 0,0124 | 0,0076 | 0,0173 | 43.187 |
| Ngẫu nhiên | fold_ngau_nhien | Tọa độ (v3 − v2) | 0,0045 | 0,0036 | 0,0055 | 43.187 |
| Ngẫu nhiên | fold_ngau_nhien | OSM (v4 − v3) | 0,0048 | 0,0040 | 0,0059 | 43.187 |
| Phường chưa thấy | fold_phuong | Tọa độ (v3 − v2) | 0,3718 | 0,1111 | 0,6006 | 43.187 |
| Phường chưa thấy | fold_phuong | OSM (v4 − v3) | 0,0747 | 0,0227 | 0,1462 | 43.187 |
| Tin tương lai | fold_thoi_gian | Tọa độ (v3 − v2) | 0,0017 | −0,0005 | 0,0041 | 11.545 |
| Tin tương lai | fold_thoi_gian | OSM (v4 − v3) | 0,0024 | 0,0008 | 0,0040 | 11.545 |

## Hình 3. Sai số còn lại: giữa và trong đơn vị

- File: `figures/fig_w3_tran_don_vi.png (vẽ lại 20/11, T11b: định nghĩa G, G*)`
- Nguồn: OOF s42 của v3, v4, v6 (results/w2/oof_p1/); định nghĩa ở decision_log điểm 195–200; đối chiếu results/w3/t11b_phan_ra.csv
- Cách tính: Sai số r = ln giá rao − ln giá đoán, mọi tin phần CV; r̄_j = trung bình r trong đơn vị j. G = Σ n_j·r̄_j² (không trừ r̄ chung); T = Σ (r_i − r̄_j)²; s² = T/(N − J); G* = G − J·s². Phần giữa = G*/N; phần trong = (T + J·s²)/N; tỉ lệ giữa = G*/Σr². Trục trái = MSE / phương sai của ln(giá/m²) (chia N, 0,5235) = 1 − R² (kiểm bằng assert); trục phải = MSE, cùng một thang. Nhãn % = tỉ lệ giữa. KTC: bootstrap 1.000 lần theo nhóm đơn vị, cùng bộ lấy mẫu lại với g2_do_re.py; khớp t11b_phan_ra.csv (assert); KTC trên trục trái = KTC của phần giữa (MSE) chia cho phương sai toàn mẫu.

| Mô hình | 1 − R² | Phần giữa (1 − R²) | KTC 2,5% | KTC 97,5% | MSE | Phần giữa (MSE) | Phần trong (MSE) | Tỉ lệ giữa | Tỉ lệ KTC 2,5% | Tỉ lệ KTC 97,5% |
|---|---|---|---|---|---|---|---|---|---|---|
| v3 | 0,1768 | 0,0463 | 0,0397 | 0,0538 | 0,0925 | 0,0242 | 0,0683 | 0,2620 | 0,2318 | 0,2951 |
| v4 | 0,1643 | 0,0373 | 0,0312 | 0,0444 | 0,0860 | 0,0195 | 0,0665 | 0,2272 | 0,1955 | 0,2594 |
| v6 | 0,1590 | 0,0360 | 0,0292 | 0,0440 | 0,0832 | 0,0189 | 0,0644 | 0,2265 | 0,1911 | 0,2632 |

## Hình 4. Các biến thể ảnh theo ba nhóm

- File: `figures/fig_w3_anh_tong_v2.png`
- Nguồn: results/w3/t1_anh.csv, t2_dinov3.csv, t9_anh06.csv
- Cách tính: Đọc nguyên ΔR² và KTC 95% (bootstrap theo nhóm đơn vị, 1.000 lần, một bộ lấy mẫu lại chung T1/T2/T9). Cùng số với fig_w3_anh_tong.png, chỉ sắp lại theo nhóm, hai ô có trục dọc riêng: (a) 7 phép trên nền v4; (b) cả 55 cột theo nền.

| Ô | Nhóm | Mã | Mô tả | Nguồn | ΔR² | KTC 2,5% | KTC 97,5% |
|---|---|---|---|---|---|---|---|
| (a) | Học sâu, nền v4 | M1 | ResNet50, Sentinel-2 | t1_anh.csv | −0,0010 | −0,0034 | 0,0010 |
| (a) | Học sâu, nền v4 | D1 | DINOv3, Sentinel-2 | t2_dinov3.csv | −0,0022 | −0,0060 | 0,0004 |
| (a) | Học sâu, nền v4 | E1 | DINOv3, ảnh 0,6 m | t9_anh06.csv | −0,0026 | −0,0060 | 0,0003 |
| (a) | Học sâu, nền v4 | D2 | D1 so với M1 | t2_dinov3.csv | −0,0013 | −0,0035 | 0,0008 |
| (a) | Học sâu, nền v4 | E2 | E1 so với D1 | t9_anh06.csv | −0,0003 | −0,0023 | 0,0017 |
| (a) | Công thức, nền v4 | M2 | 19 chỉ số phổ | t1_anh.csv | −0,0013 | −0,0037 | 0,0006 |
| (a) | Công thức, nền v4 | M3 | 4 cột địa hình | t1_anh.csv | −0,0010 | −0,0027 | 0,0006 |
| (b) | Cả 55 cột, theo nền | v5 − v4 | trên v4, tuần 2 | t1_anh.csv | −0,0011 | −0,0046 | 0,0014 |
| (b) | Cả 55 cột, theo nền | M4 | trên v3 | t1_anh.csv | 0,0035 | −0,0011 | 0,0080 |
| (b) | Cả 55 cột, theo nền | M6 | trên v2 | t1_anh.csv | 0,0359 | 0,0264 | 0,0460 |

## Hình 5. Tương quan thành phần PCA với chỉ số phổ

- File: `figures/fig_w3_anh_tuong_quan.png`
- Nguồn: cache/w2/emb_ssl4eo_224_p1.npz, cache/w3/emb_dinov3_224.npy, cache/w3/t9_emb_diem.npy (vector, không phải ô ảnh); data/interim/sat/point_indices_p1.parquet
- Cách tính: PCA 32 chiều (whiten, seed 42) khớp trên 6.357 điểm lấy mẫu như khi dựng đặc trưng; điểm số PCA và chỉ số phổ lấy trung bình theo đơn vị; tương quan hạng Spearman trên 1.925 đơn vị phần CV có điểm lấy mẫu. Dấu của thành phần PCA là tùy ý. Bảng dưới chỉ ghi thành phần 1; đủ 3 × 8 × 19 hệ số ở results/w3/hinh_w3_5.csv.

| Chỉ số phổ | (a) ResNet50 S-2 | (b) DINOv3 S-2 | (c) DINOv3 0,6 m |
|---|---|---|---|
| NDVI 300 m | −0,62 | 0,23 | −0,26 |
| NDVI 1 km | −0,62 | 0,43 | −0,39 |
| NDVI 3 km | −0,64 | 0,77 | −0,50 |
| NDBI 300 m | 0,48 | −0,14 | 0,11 |
| NDBI 1 km | 0,59 | −0,30 | 0,23 |
| NDBI 3 km | 0,67 | −0,33 | 0,34 |
| MNDWI 300 m | 0,56 | −0,16 | 0,29 |
| MNDWI 1 km | 0,46 | −0,36 | 0,34 |
| MNDWI 3 km | 0,50 | −0,86 | 0,43 |
| Độ sáng 300 m | 0,49 | −0,21 | 0,30 |
| Độ sáng 1 km | 0,66 | −0,22 | 0,34 |
| Độ sáng 3 km | 0,42 | 0,35 | 0,08 |
| Tỉ lệ xây dựng 300 m | 0,59 | −0,16 | 0,20 |
| Tỉ lệ xây dựng 1 km | 0,68 | −0,17 | 0,26 |
| Tỉ lệ xây dựng 3 km | 0,60 | 0,13 | 0,10 |
| Tỉ lệ nước 300 m | −0,18 | 0,01 | −0,10 |
| Tỉ lệ nước 1 km | −0,11 | −0,31 | 0,08 |
| Tỉ lệ nước 3 km | 0,35 | −0,91 | 0,41 |
| Độ lệch NDVI 1 km | −0,42 | 0,03 | −0,14 |

## Hình 6. Láng giềng theo vector ảnh (vẽ lại)

- File: `figures/fig_w3_t2_lang_gieng_dinov3.png, figures/fig_w3_t2_lang_gieng_resnet.png (tách 19/11 từ fig_w3_t2_lang_gieng.png)`
- Nguồn: data/external/sentinel2/s2_median_2025.tif; vector cache/w3/emb_dinov3_224.npy, cache/w2/emb_ssl4eo_224_p1.npz
- Cách tính: Không tiêu đề trong ảnh; cách chọn 6 đơn vị gốc (seed 42, mỗi quận một đơn vị ≥ 10 tin phần CV) và 5 láng giềng (cosin lớn nhất, cách xa hơn 2,24 km) giữ nguyên như src/w3/t2_dinov3.py. Mỗi bộ mã hóa một file (6 hàng × 6 ô); ô đầu mỗi hàng ghi “Gốc”. Chỉ có ảnh Sentinel-2. Đủ danh sách láng giềng và cosin ở results/w3/hinh_w3_6.csv.

| Đơn vị gốc | Quận |
|---|---|
| Trường Sơn, Hòa Thọ Tây | Cẩm Lệ |
| Phan Châu Trinh, Bình Thuận | Hải Châu |
| Phan Văn Định, Hòa Khánh Bắc | Liên Chiểu |
| Nguyễn Thức Tự, Hòa Hải | Ngũ Hành Sơn |
| Phước Trường 15, Phước Mỹ | Sơn Trà |
| Lý Triện, An Khê | Thanh Khê |

## Hình 7. 40 cặp cấu hình LightGBM / XGBoost

- File: `figures/fig_w3_t3_cap.png`
- Nguồn: results/w3/t3_tim.csv (cột R2 = XGBoost, R2_lightgbm = cấu hình song sinh của results/w2/p1_v6_tim.csv)
- Cách tính: Mỗi điểm là một cặp cấu hình cùng tham số; R² trên phần CV, lần chia s42. Đủ 40 cặp ở results/w3/hinh_w3_7.csv.

| Số cặp | XGBoost hơn | Trung vị hiệu (XGB − LGBM) | Cặp tô đậm: R² LGBM | Cặp tô đậm: R² XGB |
|---|---|---|---|---|
| 40.0 | 2.0 | −0,0015 | 0,8410 | 0,8396 |

## Hình 8. v6: giá dự đoán theo giá rao

- File: `figures/fig_w3_v6_du_doan.png`
- Nguồn: OOF v6 s42 (results/w2/oof_p1/v6__fold_don_vi_s42.parquet); giá rao = exp(y) của load_p1
- Cách tính: Giá/m² dự đoán = exp(OOF), không hiệu chỉnh độ lệch (như T10). Hexbin 70 ô trên hai trục log; màu = số tin mỗi ô (thang log).

| n tin | Giá rao nhỏ nhất | Giá rao lớn nhất | Dự đoán nhỏ nhất | Dự đoán lớn nhất | Tỉ lệ dự đoán > rao (%) |
|---|---|---|---|---|---|
| 43187.0 | 0,50 | 1.428,6 | 1,69 | 538,0 | 48,6 |

## Hình 9. v6: sai số theo nhóm giá

- File: `figures/fig_w3_v6_sai_so_theo_gia.png (vẽ lại 19/11: hai ô)`
- Nguồn: OOF v6 s42; giá rao = exp(y); giá dự đoán = exp(OOF)
- Cách tính: Hai ô cùng trục dọc: (a) 10 nhóm theo thập phân vị giá/m² rao; (b) 10 nhóm theo thập phân vị giá/m² dự đoán (khớp results/w3/t11_theo_gia_du_doan.csv, đã kiểm bằng assert). Cột = MdAPE = trung vị |dự đoán/rao − 1| × 100; điểm = MdPE = trung vị (dự đoán − rao)/rao × 100; dự đoán không hiệu chỉnh độ lệch. KTC: bootstrap 1.000 lần theo nhóm đơn vị, cùng bộ lấy mẫu lại với T10 (trung vị có trọng số). Số của (b) ở results/w3/hinh_w3_9_du_doan.csv.

(a) Theo giá rao

| Nhóm | n tin | Giá thấp nhất | Giá cao nhất | MdAPE (%) | KTC 2,5% | KTC 97,5% | MdPE (%) | MdPE KTC 2,5% | MdPE KTC 97,5% |
|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4320.0 | 0,5 | 38,6 | 19,7 | 16,8 | 23,0 | 13,5 | 10,5 | 17,8 |
| 2.0 | 4355.0 | 38,6 | 51,0 | 11,5 | 10,5 | 12,7 | 6,9 | 4,7 | 9,0 |
| 3.0 | 4291.0 | 51,0 | 62,0 | 10,9 | 10,0 | 11,8 | 3,3 | 1,8 | 4,9 |
| 4.0 | 4322.0 | 62,0 | 73,5 | 11,8 | 10,9 | 12,6 | 2,1 | 0,4 | 3,9 |
| 5.0 | 4322.0 | 73,5 | 86,0 | 12,5 | 11,5 | 13,4 | 3,5 | 1,9 | 5,2 |
| 6.0 | 4302.0 | 86,0 | 101,9 | 12,1 | 11,4 | 13,0 | 1,1 | −0,3 | 2,6 |
| 7.0 | 4319.0 | 101,9 | 124,1 | 11,9 | 11,2 | 12,7 | −2,6 | −4,0 | −1,3 |
| 8.0 | 4318.0 | 124,1 | 153,2 | 12,9 | 12,0 | 13,9 | −5,8 | −7,5 | −4,2 |
| 9.0 | 4319.0 | 153,2 | 206,1 | 14,2 | 13,2 | 15,3 | −10,3 | −12,3 | −8,5 |
| 10.0 | 4319.0 | 206,1 | 1.428,6 | 21,9 | 19,1 | 24,1 | −20,9 | −23,6 | −18,0 |

(b) Theo giá dự đoán

| Nhóm | n tin | Giá thấp nhất | Giá cao nhất | MdAPE (%) | KTC 2,5% | KTC 97,5% | MdPE (%) | MdPE KTC 2,5% | MdPE KTC 97,5% |
|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 4319.0 | 1,7 | 41,2 | 14,5 | 12,9 | 16,8 | 1,4 | −0,7 | 3,9 |
| 2.0 | 4319.0 | 41,2 | 52,8 | 11,5 | 10,6 | 12,5 | 0,4 | −1,1 | 1,8 |
| 3.0 | 4318.0 | 52,8 | 63,3 | 11,2 | 10,4 | 12,0 | 0,4 | −1,1 | 1,9 |
| 4.0 | 4319.0 | 63,3 | 75,1 | 12,2 | 11,1 | 13,4 | 0,4 | −1,0 | 1,6 |
| 5.0 | 4319.0 | 75,1 | 87,8 | 12,2 | 11,4 | 12,9 | 0,2 | −0,9 | 1,4 |
| 6.0 | 4318.0 | 87,8 | 102,6 | 13,4 | 12,5 | 14,1 | 0,3 | −0,9 | 1,9 |
| 7.0 | 4319.0 | 102,6 | 120,3 | 15,1 | 14,1 | 16,1 | −1,0 | −2,6 | 0,9 |
| 8.0 | 4318.0 | 120,3 | 143,8 | 14,8 | 13,8 | 15,9 | −1,4 | −3,0 | 0,5 |
| 9.0 | 4319.0 | 143,8 | 181,1 | 15,6 | 14,2 | 16,9 | −3,6 | −5,5 | −1,7 |
| 10.0 | 4319.0 | 181,1 | 538,0 | 14,9 | 13,6 | 16,4 | −5,1 | −7,2 | −2,1 |

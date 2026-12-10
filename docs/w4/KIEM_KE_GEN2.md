# Kiểm kê kết quả thế hệ 2 (25/11/2026; chỉ đọc, không chạy, không mở lại)

**Cách kiểm:**
- Đọc `docs/w2/gen2/README_gen2.md`, `BAN_DO_FILE.md`, `results_summary.md` các mục Y, Z, AA, và decision_log.
- Tính md5 của 5 file parquet: **cả 5 khớp md5 lúc đóng băng** (16/11).
- `git log`: sau tag `dong_bang_gen2_20261116`, các file kết quả và code thế hệ 2 chỉ bị đổi đường dẫn khi sắp xếp thư mục ngày 22/11, không đổi nội dung.

**Không dùng:**
- con số đã rút ở sàn nhiễu (README mục 4.5);
- mọi câu ở README mục 4.7.

**Số phép thử:** thế hệ 2 không tính vào con số 43 (điểm 338). Nếu báo cáo cuối trích kết quả của thế hệ 2, ghi kèm câu đó.

**Cột "Trích được":** trích vào báo cáo cuối mà không phải chạy thêm.
- **Có**: trích được.
- **Có, kèm điều kiện**: trích được, nhưng phải kèm câu hoặc lưu ý ghi ở ô đó.
- **Không**.

## Bảng kiểm kê

| Mã | Nội dung (1 dòng) | File kết quả | Còn hợp lệ? | Đang dùng ở đâu | Trích được |
|---|---|---|---|---|---|
| **Y1** | Phân rã sai số v6: 22,6% [19,1; 26,1] nằm giữa các đơn vị; trần khoảng 0,036 R² | `results/w2/g2_do_re_phan_ra.csv`, `log_g2_do_re.txt` | Có, nhưng định nghĩa đã được thay bằng G* ở T11b (v6: 22,7% [19,1; 26,3]). Bộ rút mẫu giữ nguyên | Báo cáo tuần 3 (trần 0,036); T11b và G* của 2b, h2p, h7 dùng chung bộ rút mẫu | **Có, kèm điều kiện:** trích số G* của T11b; số Y1 chỉ để đối chiếu |
| **Y2–Y3** | OSM giảm sai số ở nhóm thưa tin không khác nhóm dày tin: hiệu +0,0018 [−0,0039; +0,0082]. Ở tin chỉ biết phường: −0,0037 [−0,0124; +0,0037] | `g2_do_re_lat_cat.csv` | Có (OSM_P1, OOF tuần 2) | Lý do cho B chạy trước A | **Có, kèm điều kiện:** chỉ là mô tả phụ; dải mật độ chưa chạm tới chế độ thật sự thưa. Đường cong độ thưa (điểm 339) sẽ là số chính |
| **Y4** | 773 tài sản có đổi giá (dưới cổng 1.000); 69,7% là tăng giá | `g2_do_re_doi_gia.csv` | Có | Lý do bỏ hướng "tin đăng lại đổi giá" | **Có** (một câu, lý do không làm) |
| **B1 (Z1, Z4)** | Khoảng 90%: T0 phủ 83,7% [82,3; 85,0] ở đơn vị chưa thấy; U0 phủ 90,7% [89,6; 91,6], đổi lại rộng hơn 37%. U0 áp cho đơn vị đã có dữ liệu thì phủ thừa (94,6%) | `g2_b1_do_phu.csv`, `g2_b1_luat.csv`, `g2_b1_phan_vi.csv`, `oof_g2/b1_*.parquet`; hình `figures/fig_g2_b_do_phu.png` | Có. md5 khớp; chạy thử T0 (A) của script chấm trùng B1 | Danh sách chấm tuần 6 (T0, U0 cho v6). `src/w6/cham_tap_khoa.py` đọc `g2_b1_phan_vi.csv`, `b1_khoang.parquet` và assert md5 | **Có**: kết luận chính H2. Lưu ý: U0 trên tập khóa dùng phương án (A), khác B1 về cách chia (điểm 338) |
| **Z3** | Khoảng có độ rộng như nhau phủ thiếu ở nhóm khó (Shophouse 76,6%, Hòa Vang 78,7%, chỉ biết phường 84,2%); độ rộng theo độ khó kéo mọi nhóm về ±3,1 điểm | `g2_b1_do_phu_nhom.csv` | Có | — | **Có** (câu phụ "được viết" ở README 4.2) |
| **Z2** | Tự định giá: nửa số tin dễ nhất có MdAPE 10,18% [9,74; 10,64], ngưỡng đặt trước 10,0% | `g2_b1_tu_dinh_gia.csv` | Có | — | **Có, kèm điều kiện:** chỉ ở dạng kết quả âm ("không đạt ngưỡng đặt trước"), ngưỡng không dời |
| **B2 phần 1** | Thêm OSM vào mô hình độ khó (U3 so với U2) làm điểm Winkler tốt lên 2,22% [1,12; 3,74], dưới ngưỡng 3%; thêm ảnh (U4 so với U3) 0,06% | `g2_b2_luat.csv`, `g2_b2_quan_trong.csv`, `oof_g2/b2_khoang.parquet` | Số đúng (md5 khớp). B2 dang dở: phần 2–5 chưa chạy; U3 đã bỏ khỏi danh sách chấm. **Chưa có trong results_summary** | — | **Có, kèm điều kiện:** chỉ mô tả, ghi "dưới ngưỡng phát hiện". Trước khi trích phải chép số từ `g2_b2_luat.csv` vào results_summary (chép, không chạy) |
| **AA1** | Bộ phân loại vị trí vi mô: mặt tiền 53,0%, hẻm 15,0%, không rõ 32,0%; 395/3.060 đơn vị có cả hai loại, chứa 88,6% số tin hẻm | `log_g2_c_vi_tri.txt`, `g2_c_vi_tri_*.csv`, `data/interim/vi_tri_vi_mo_p1.parquet` | Độ phủ đúng (md5 khớp). **Độ đúng chưa kiểm** | Báo cáo tuần 3 nêu vị trí vi mô là hướng chưa chạy | **Có, kèm điều kiện:** chỉ là độ phủ, ghi "chưa kiểm độ đúng" |
| **Nhãn 195 tin** | 195 tin đọc tay (100 mặt tiền, 41 hẻm, 54 không rõ; 22 tin ghi độ rộng, 8 tin ghi độ sâu) | `results/w2/audit/g2_vi_tri_nhan.csv`; `g2_vi_tri_khoa.csv` (đầu ra bộ phân loại) | **Chưa chấm; chưa xác nhận ai gán** (điểm 82) | T7 tuần 3 dùng danh sách id để loại các tin này khỏi khung rút | **Không**, ở vai trò thước đo. Muốn dùng phải: (1) người dùng xác nhận ai gán; (2) chạy chấm (dưới 1 phút). Không chạy thì chỉ ghi được "có mẫu 195 tin, chưa chấm" |
| **AA2** | Xu hướng giá theo tháng: +36,5% từ 06/2025 tới 03/2026 (nhà +31,9%, đất +38,4%) | `g2_c_san_nhieu_tau.csv` | Số đúng, nhưng chưa làm các phép kiểm đã khai (thành phần tin theo tháng, …) | — | **Không** (README 4.6: phải kiểm trước) |
| **AA3** | Sàn nhiễu giá rao: W 0,0644; L 0,0044; U 0,0172; không kẹp chặt được | `g2_c_san_nhieu_*.csv`, `oof_g2/c_san_nhieu_cap.parquet` | Có (md5 khớp) | — | **Có, kèm điều kiện:** chỉ đúng câu "được viết" ở README 4.5 (con số 62%), ghi "mức chắc chắn thấp; dùng lớp vị trí chưa kiểm". Không dùng con số đã rút |
| **PROTOCOL 7** | Quy ước: một cách chia s42; luật giữ/bỏ 7.2 (a), (c); kịch bản mô tả 7.3; chỉ số khoảng 7.4 | `PROTOCOL.md` mục 7 | Có | Mọi phép thử tuần 3–6 | **Có** (phần phương pháp) |

## Chưa có kết quả (không trích)
- **Hướng A:** chưa bắt đầu.
  - Câu tương ứng nằm ở README mục 4.7, không dùng.
  - Đường cong độ thưa mới (điểm 339) là phép riêng, không phải A.
- **B2 phần 2–5:** chưa chạy.
- **C đợt 2:** chưa chạy. Gồm chấm nhãn, hồi quy H3, lượt thử "v6 + vị trí vi mô".
- **C3:** chưa chạy. Vector văn bản đã làm riêng ở 2b tuần 4.
- **DINOv3 của thế hệ 2:** không chạy. DINOv3 ở T2 tuần 3 là phép riêng.

## Tóm tắt: trích được ngay
1. **B1:** kết luận chính H2 và câu phụ theo nhóm (Z3).
2. **Kết quả âm, ghi đúng là âm:** Y4 (lý do bỏ hướng đổi giá), tự định giá Z2 (không đạt ngưỡng).
3. **Kèm lưu ý:** Y1 (trích qua G* của T11b), Y2–Y3, B2 phần 1 (sau khi chép số vào results_summary), độ phủ AA1, câu sàn nhiễu AA3 (62%), PROTOCOL 7.

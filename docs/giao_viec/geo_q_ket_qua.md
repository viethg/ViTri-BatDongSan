# Kết quả geo_q — pipeline vị trí cấp căn trên toàn bộ tin có tọa độ của bộ Kaggle (tab code, 06/12/2026, 23:04–23:40)

Giao việc: [20261206_geo_q.md](20261206_geo_q.md). Nhật ký chi tiết, sự cố: [NHAT_KY_geo_q.md](../geo/NHAT_KY_geo_q.md). Mọi bước xong trước hạn 09:00; không nhóm nào "chưa kịp", không ý nào "quá nặng".

**Tóm tắt.** Trên tập kiểm tra cuối mới (5.927 tin, 1.437 đơn vị chưa từng dùng, ngoài TP. HCM cũ), thêm tọa độ căn + OSM tại căn + vi mô hẻm (E+) giảm MdAPE **−4,62 điểm %** [−6,19; −3,14] so với chỉ vị trí cấp đơn vị (U). Thêm 3 nhóm khai phá đạt luật (E++) giảm thêm **−1,23 điểm %** [−2,29; −0,31]. Theo luật điểm 471, cả hai KTC đều không chứa 0 → cả hai câu đủ điều kiện lên slide.

## 1. Phễu và khóa (Q0)
- 236.226 tin → **44.407 tin** thuộc 12 nhãn tỉnh, 18 vùng (tỉnh cũ). Trong đó 33.934 tin ngoài TP. HCM cũ.
  - Bước loại nhiều nhất: thiếu tọa độ (−126.242), trùng Listing ID (−11.663), giá/m² ngoài ngưỡng (−4.421).
  - Bảng theo nhãn: [q0_pheu_bang.csv](../../results/geo/q0_pheu_bang.csv). Bảng theo vùng: [q0_vung.csv](../../results/geo/q0_vung.csv).
- "Tọa độ trong ranh tỉnh": điểm phải nằm trong đa giác Kontur 2023 của một tỉnh cũ thuộc lãnh thổ tỉnh mới (sáp nhập 07/2025) của nhãn. Lý do: nhãn TP. HCM của nhiều tin đã theo tỉnh mới (gồm cả Bình Dương, Bà Rịa – Vũng Tàu). Có 63 tin bị loại ở bước này.
- TP. HCM cũ có 10.473 tin, **trùng đúng** tập kg0.
- Đơn vị dựng như kg3, nhưng đường lấy từ PBF: 9.708 đơn vị. 28,8% tin ở mức phường vì trong 300 m không có đường có tên không phải hẻm, chủ yếu ở vùng ven.
- **Khóa:**
  - 20% đơn vị vùng ngoài TP. HCM cũ, phân tầng theo vùng, seed 42 → 5.927 tin.
  - md5 `9650a1f6…153`. Commit `4eb1ff8` lúc 23:15:55, chỉ gồm 2 file khóa, trước mọi mô hình.
  - Phát triển: 38.480 tin, 8.271 đơn vị.

## 2. Đặc trưng như cũ, CV theo vùng (Q1)
**Kiểm khớp geo_c** (đúng 8.553 tin CV cũ, fold kg6, đặc trưng tính lại từ PBF): **đạt**. Lệch từng mô hình nằm trong −0,27…+0,24 điểm %. (B,E+) − (B,U) = −2,96, so với geo_c −2,70 (lệch 0,26) — [q1_kiem_khop_geo_c.csv](../../results/geo/q1_kiem_khop_geo_c.csv).

Mô hình gộp trên phần phát triển (GroupKFold 5 theo đơn vị, seed 42, có biến vùng; KTC bootstrap 1.000 lần theo đơn vị):

| Phạm vi | n tin | (B,U) | (B,E+) | E+ − U (điểm %) | E+ − E_xáo |
|---|---|---|---|---|---|
| Gộp | 38.480 | 30,63% | 26,45% | **−4,18** [−4,89; −3,54] | −3,45 [−4,03; −2,84] |
| TP. HCM cũ | 10.473 | | | −2,04 [−2,78; −1,31] | −2,00 [−2,68; −1,40] |
| Ngoài TP. HCM cũ | 28.007 | | | −5,00 [−6,09; −4,05] | −3,94 [−4,65; −3,28] |

- Họ B+D (có Position, Alley Width, Road Type), gộp: 28,66% → 25,41%, Δ −3,24 [−3,86; −2,63].
- Theo vùng: cả 6/6 vùng có ≥ 2.000 tin đều có Δ âm, KTC không chứa 0 — Bình Dương −5,45; Đăk Lăk −7,33; Hà Nội −2,09; Đồng Nai −7,65; Bà Rịa – Vũng Tàu −8,12; TP. HCM cũ −2,04.
- Bảng đủ: [q_bang.csv](../../results/geo/q_bang.csv). Hình: [fig_geo_q_tinh.png](../../figures/fig_geo_q_tinh.png).

## 3. Khai phá 45 ý (Q2)
**Tầng 1** (seed 42; gốc (B,E+) 26,45%): **40/45 ý qua**. Theo nhóm: A 8/8, B 6/6, C 3/5, D 4/6, E 7/8, F 8/8, G 4/4. Δ MdAPE của ý thật nằm trong −0,65…−0,01.
- Ý giả: **1/5 qua** — G2 xáo được −0,117 và ΔR² +0,0007. Đó cũng là Δ MdAPE nhỏ nhất của ý giả.
- Cách đọc: ngưỡng tầng 1 (−0,05 và ΔR² > 0) gần mức nhiễu, vì nhiều ý thật chỉ nhỉnh hơn ý giả tốt nhất. Tầng 1 chỉ có tác dụng sàng thô; tầng 2 mới là phép kiểm. Chi tiết: [q_tang1.csv](../../results/geo/q_tang1.csv).

**Tầng 2** (seed 43). Mỗi nhóm là một khối các ý của nhóm đã qua tầng 1. Holm với m = 7 nhóm. Luật đạt: Δ MdAPE < 0, ΔR² > 0, và cả hai KTC không chứa 0 sau Holm.

| Nhóm | Δ MdAPE [KTC 95%] | ΔR² [KTC 95%] | p nhóm / mức Holm | Đạt |
|---|---|---|---|---|
| G bối cảnh OSM nhiều bán kính | −0,60 [−0,90; −0,30] | +0,0022 [+0,0009; +0,0033] | 0,002 / 0,0071 | **có** |
| E môi trường | −0,44 [−0,79; −0,14] | +0,0019 [+0,0008; +0,0031] | 0,002 / 0,0083 | **có** |
| C độ trung tâm mạng đường | −0,50 [−0,82; −0,20] | +0,0022 [+0,0008; +0,0035] | 0,008 / 0,0100 | **có** |
| A mạng hẻm | −0,34 [−0,63; −0,06] | +0,0019 [+0,0011; +0,0027] | 0,016 / 0,0125 | không |
| F giá lân cận | −0,69 [−1,16; −0,32] | +0,0018 [+0,0001; +0,0036] | 0,030 / 0,0167 | không |
| D hình học lô | −0,23 [−0,54; +0,07] | +0,0019 | 0,108 / 0,025 | không |
| B tiếp cận theo đường đi | −0,28 [−0,59; +0,01] | −0,0002 | 0,790 / 0,05 | không |

- **E++ = E+ + nhóm G, E, C** (24 cột). Chọn tự động theo luật.
- Seed 44 (chỉ mô tả): E++ − E+ = −0,72 [−1,08; −0,39].
- Bảng: [q_tang2.csv](../../results/geo/q_tang2.csv), [q_khai_pha.csv](../../results/geo/q_khai_pha.csv).

**Cần điều phối xác nhận — cách hiểu luật "KTC không chứa 0":** tôi hiểu luật là KTC của **cả ΔMdAPE và ΔR²** đều không chứa 0 (lấy p nhóm = max của hai p). Tôi chọn cách thận trọng này và ghi vào code **trước khi chạy**. Nếu luật chỉ xét KTC của ΔMdAPE thì nhóm F (p MdAPE < 0,001) và có thể cả A sẽ đạt. Tôi không chạy lại theo cách hiểu đó.

## 4. Tập kiểm tra cuối mới (Q3)
Chấm **một lần** lúc 23:34:54. Học trên toàn bộ phần phát triển; chấm 5.927 tin. Tiền/căn = MdAPE × giá trung vị phần phát triển (3,6 tỷ đồng).

| Mô hình | MdAPE | PPE10 | R² | Sai số trung vị mỗi căn |
|---|---|---|---|---|
| (B,U) | 31,61% | 17,2% | 0,850 | ~1,14 tỷ |
| (B,E+) | 26,99% | 20,2% | 0,879 | ~0,97 tỷ |
| (B,E++) | 25,76% | 20,1% | 0,885 | ~0,93 tỷ |
| (B+D,U) | 30,38% | 18,1% | 0,857 | ~1,09 tỷ |
| (B+D,E+) | 26,65% | 20,0% | 0,882 | ~0,96 tỷ |
| (B+D,E++) | 24,99% | 21,4% | 0,889 | ~0,90 tỷ |

| Hiệu (KTC 95% bootstrap theo đơn vị) | Δ MdAPE (điểm %) | ΔR² | Δ PPE10 (điểm %) | Tiền/căn |
|---|---|---|---|---|
| (B,E+) − (B,U) | **−4,62** [−6,19; −3,14] | +0,030 [+0,023; +0,037] | +2,99 [+1,74; +4,24] | ~−166 triệu |
| (B,E++) − (B,E+) | **−1,23** [−2,29; −0,31] | +0,006 [+0,001; +0,011] | −0,08 [−1,44; +1,29] | ~−44 triệu |
| (B+D,E+) − (B+D,U) | −3,73 [−5,14; −2,50] | +0,025 | +1,97 [+0,35; +3,62] | ~−134 triệu |
| (B+D,E++) − (B+D,E+) | −1,66 [−2,92; −0,40] | +0,007 | +1,38 [−0,19; +2,88] | ~−60 triệu |

- Theo vùng (E+ − U, họ B): Δ âm ở 13/17 vùng (TP. HCM cũ không có tin kiểm tra). KTC không chứa 0 ở Bình Dương −4,24, Đồng Nai −6,24, Đăk Lăk −9,11, Bà Rịa – Vũng Tàu −6,77, Quảng Ninh −7,34, Long An −9,18. Hà Nội (−1,29), Khánh Hòa và Hải Phòng có KTC chứa 0. Các vùng < 200 tin kiểm tra có KTC rất rộng.
- Bảng: [q_kiem_tra_moi.csv](../../results/geo/q_kiem_tra_moi.csv), [q3_mo_hinh.csv](../../results/geo/q3_mo_hinh.csv). Hình: [fig_geo_q_pipeline.png](../../figures/fig_geo_q_pipeline.png). Cột CV trên hình dùng fold seed 44: U 30,1%, E+ 26,3%, E++ 25,5%.
- Lưu ý khi trình bày: E++ giảm MdAPE nhưng **không** tăng PPE10 ở họ B (−0,08 [−1,44; +1,29]).

## 5. So với ước đoán (điểm 471, 473, 474)
| Mục | Ước đoán | Thực tế | Đánh giá |
|---|---|---|---|
| Tin ngoài TP. HCM cũ / tổng | 25–45 / 35–55 nghìn | 33,9 / 44,4 nghìn | trong khoảng |
| Q1 CV gộp E+ − U | −1,5 đến −3,5 | −4,18 | mạnh hơn khoảng ước |
| ≥ 70% vùng ≥ 2.000 tin có Δ âm | | 6/6 | đúng |
| Tầng 1 số ý qua | 8–20/45 | 40/45 | lệch xa: ngưỡng quá lỏng |
| Ý giả qua | 0–1/5 | 1/5 | đúng (ở biên) |
| ≥ 1 nhóm đạt tầng 2 | ~65% | 3 nhóm | |
| E++ − E+ ở CV | −0,5 đến −2,5 | −0,72 (seed 44) | trong khoảng |
| Q3 E+ − U | −1,0 đến −3,5 | −4,62 | mạnh hơn khoảng ước |
| Q3 E++ − E+ | 0 đến −1,5 | −1,23 | trong khoảng |
| Q3 E++ − E+ bằng 50–100% mức CV | | ~170% của seed 44 | trên khoảng; KTC rộng |

## 6. Giới hạn
- Tọa độ do người đăng ghim; chưa kiểm sai số ghim ngoài TP. HCM (geo_c chỉ đo ở TP. HCM).
- Tin cào 04–09/2025, giá rao (không phải giá giao dịch). Một nguồn dữ liệu.
- OSM ở các tỉnh phủ không đều. Ví dụ ở Quảng Ninh, 98% tin không có khối nhà trong 20 m. Nhóm D vì thế yếu một phần do dữ liệu.
- 28,8% tin có đơn vị ở mức phường. Kịch bản "đơn vị chưa thấy" ở vùng ven vì thế gần với "phường chưa thấy" hơn.
- Tầng 1 không phân biệt được ý thật với ý giả tốt nhất. Lựa chọn E++ dựa hoàn toàn vào tầng 2 (seed 43) và Q3.
- Sự cố đã ghi trong nhật ký: (1) lỗi kiểu cột ở ý A8 được sửa sau khi đã thấy bảng tầng 2 trước sửa; luật không đổi và E++ không đổi. (2) q3_cham lỗi sau khi đã dự đoán; chỉ số tính từ đúng dự đoán đã ghi (`src/geo/q3b_chi_so.py`).

## 7. Số phép thử và việc cho điều phối
- **61 phép thử**: Q1 2 (kiểm khớp, gộp); tầng 1 có 45 ý thật và 5 ý giả; tầng 2 có 7 nhóm; seed 44 có 1; Q3 có 1.
- Tôi không ghi `decision_log.md`, `results/CHI_MUC_PHEP_THU.md`, `results_summary.md`. Điều phối cập nhật các file này.
- Canh gác `src/geo/q_canh_gac.py` vẫn chạy nền đến 12:00 07/12; runner đã ở trạng thái `xong`. Bản gốc `src/tools/canh_gac_dem.py` không sửa; nó tự dừng khi giờ ≥ 14, nên nếu khởi động lúc khuya sẽ thoát ngay.
- Có thể xóa tay file tạm `data/interim/geo_q/nodes_8648.idx` (671 MB).
- Không commit gì ngoài 2 file khóa.

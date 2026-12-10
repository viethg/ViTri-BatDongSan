# Kết quả geo_r — ảnh hưởng từng yếu tố vị trí cấp căn, độ chính xác tọa độ cần, độ ổn định E++ (tab code, 06/12 23:45 – 07/12 00:20)

Giao việc: [20261207_geo_r.md](20261207_geo_r.md). Nhật ký và sự cố: [NHAT_KY_geo_r.md](../geo/NHAT_KY_geo_r.md). Xong trước hạn 09:00.

Chỉ dùng phần phát triển 38.480 tin. Tập kiểm tra cuối mới bị loại bằng cột id của file khóa ở mọi lần đọc; không đọc file nào của Q3.

**Tóm tắt.**
- **R1:** so trong cùng đơn vị, căn sát hẻm rẻ hơn khoảng 10% giá/m². Bốn yếu tố qua luật lên slide. Các yếu tố môi trường (kênh rạch, khu công nghiệp, nghĩa trang, công viên…) không tách được khỏi 0.
- **R2:** tọa độ lệch tối đa 50 m vẫn giữ khoảng 85% mức giảm sai số; lệch 200 m còn khoảng 55%.
- **R3:** E++ − E+ ở fold seed 44 là −0,72 điểm % [−1,08; −0,39].

## 1. R1 — chênh giá/m² theo từng yếu tố, so trong cùng đơn vị
**Cách làm.** Hồi quy tuyến tính ln(giá/m²) có hiệu ứng cố định đơn vị, sai số chuẩn gom cụm theo đơn vị.
- Mẫu: 34.597 tin thuộc đơn vị có ≥ 2 tin. Loại 60 tin thiếu quãng đi theo mạng.
- Biến kiểm soát họ B: ln diện tích, loại, mặt tiền, chiều dài, phòng ngủ, số tầng, hướng. Chỗ thiếu điền trung vị kèm cột chỉ báo thiếu. Bốn biến số bị chặn ở phân vị 1–99% vì có giá trị hỏng.
- Đây là chênh trong cùng đơn vị sau khi kiểm soát đặc điểm, **không phải ảnh hưởng nhân quả**.

**Bản (b): mọi yếu tố cùng lúc** — % thay đổi giá/m² [KTC 95%]:

| Yếu tố | Gộp | TP. HCM cũ | Ngoài TP. HCM cũ | Đơn vị có biến thay đổi | Lên slide |
|---|---|---|---|---|---|
| Sát hẻm (đường có tên gần nhất là hẻm) | **−9,8** [−15,6; −3,6] | −9,9 [−15,0; −4,4] | −6,3 [−17,7; +6,8] | 834 | **có** |
| Xa đường không phải hẻm thêm 100 m (đi theo mạng) | **−0,38** [−0,68; −0,09] | −3,0 [−5,0; −1,1] | −0,34 [−0,63; −0,05] | 4.401 | **có** |
| Closeness mạng đường 500 m, +1 độ lệch chuẩn | **−11,7** [−15,1; −8,2] | −8,6 [−15,2; −1,5] | −11,0 [−14,5; −7,3] | 4.152 | **có** |
| Mật độ giao lộ 300 m, +1 độ lệch chuẩn | **+26,6** [+17,4; +36,6] | +11,9 [+4,2; +20,1] | +34,5 [+18,3; +52,9] | 4.193 | **có** |
| Cao tốc / quốc lộ lớn trong 100 m | +24,7 [+14,1; +36,2] | −3,0 [−16,9; +13,1] | +29,1 [+16,4; +43,2] | 280 | không (trái dấu) |
| Xa đường lớn thêm 100 m | −0,79 [−1,68; +0,11] | −3,2 [−4,8; −1,4] | −0,60 [−1,39; +0,21] | 4.401 | không |
| Kênh rạch trong 100 m | +6,9 [−2,9; +17,6] | +19,0 [+3,9; +36,4] | −4,0 [−14,7; +8,1] | 225 | không |
| Công viên, mảng xanh trong 300 m | +5,2 [−0,6; +11,2] | +1,7 [−3,1; +6,8] | +6,8 [−3,2; +17,7] | 680 | không |
| Nghĩa trang trong 300 m | +4,3 [−1,8; +10,8] | +2,8 [−7,4; +14,2] | +4,4 [−3,2; +12,6] | 301 | không |
| Sông, hồ trong 200 m | +3,5 [−0,7; +7,9] | −1,3 [−6,7; +4,4] | +7,3 [+1,6; +13,3] | 844 | không |
| Khu công nghiệp trong 300 m | +2,2 [−3,4; +8,1] | +3,9 [−3,1; +11,3] | +1,2 [−6,0; +9,1] | 396 | không |
| Chùa, nhà thờ trong 100 m | −2,0 [−8,3; +4,7] | −2,8 [−10,1; +5,2] | +1,7 [−8,1; +12,5] | 295 | không |

- Mọi yếu tố đều ước được, không yếu tố nào bất biến trong mọi đơn vị. Các biến 0/1 chỉ thay đổi bên trong 225–844 đơn vị nên KTC rộng.
- KTC bootstrap 1.000 lần theo đơn vị khớp KTC gom cụm. Bốn yếu tố "có" cũng đạt theo KTC bootstrap.
- Luật lên slide (điểm 476): KTC bản (b) gộp không chứa 0 và cùng dấu ở cả hai nhóm.

**Bản (a): từng yếu tố riêng, gộp.** Cùng dấu với bản (b). Lệch đáng kể:
- Công viên: +11,0 [+5,2; +17,2] ở bản (a), còn +5,2 và KTC chứa 0 ở bản (b).
- Sông, hồ: +0,2 ở bản (a), +3,5 ở bản (b).
- Sát hẻm: −10,5 [−16,6; −4,0].

Bảng đủ cả hai bản, ba phạm vi: [r1_anh_huong.csv](../../results/geo/r1_anh_huong.csv). Hình: [fig_geo_r_anh_huong.png](../../figures/fig_geo_r_anh_huong.png).

**Cách đọc bốn yếu tố lên slide:**
- **Sát hẻm:** rõ nhất và dễ nói nhất. Ngoài TP. HCM cũ cùng dấu nhưng KTC chứa 0, vì chỉ 330 đơn vị có biến thay đổi.
- **Quãng đi ra đường không phải hẻm:** ở TP. HCM cũ là −3,0% mỗi 100 m. Số gộp nhỏ (−0,38%) vì ngoài TP. HCM cũ quãng đi rất dài (trung vị 168 m, p99 5,5 km) và quan hệ không tuyến tính. Nên dẫn số TP. HCM cũ, hoặc nói rõ "mỗi 100 m".
- **Mật độ giao lộ:** +26,6% ứng với +1 độ lệch chuẩn toàn bộ (44 giao lộ). Trong cùng đơn vị, độ lệch chuẩn chỉ 8,7 giao lộ, tương ứng khoảng +5%. Không nên dẫn con số +27% mà không kèm chú thích này.
- **Closeness:** dấu âm, ngược với ước đoán. Theo định nghĩa đã dùng, closeness cao nghĩa là các nút tới được trong 500 m ít và nằm gần, tức cụm đường nhỏ, khép kín. Phân bố có giá trị cực lớn (p50 3,1; p99 5,1; độ lệch chuẩn 1,96). Khó giải thích cho người nghe; đề nghị cân nhắc trước khi đưa lên slide.

## 2. R2 — tọa độ lệch bao nhiêu thì còn dùng được
**Cách làm.** Dịch mỗi tin một vector đều trong đĩa bán kính R (seed 42), tính lại toàn bộ đặc trưng E+ và E++ tại điểm đã dịch. Đơn vị, mức U và fold seed 42 giữ như geo_q. Phép kiểm R = 0 trùng geo_q tuyệt đối (E+ 26,453%). Mốc (B,U) là 30,63%.

Phần mức giảm MdAPE so với U còn giữ được (%, KTC 95% bootstrap theo đơn vị):

| R (m) | E+ gộp | E++ gộp | E+ TP. HCM cũ | E+ ngoài |
|---|---|---|---|---|
| 0 | 100 (giảm 4,18 điểm %) | 100 (giảm 4,99) | 100 (giảm 2,04) | 100 (giảm 5,00) |
| 25 | 96 [90; 103] | 95 [89; 100] | 99 [82; 120] | 98 [90; 104] |
| 50 | **85** [79; 92] | **88** [82; 94] | 83 [63; 111] | 87 [80; 93] |
| 100 | 71 [64; 79] | 74 [66; 81] | 59 [34; 78] | 77 [68; 84] |
| 200 | 55 [45; 64] | 55 [46; 64] | 30 [0; 49] | 57 [46; 67] |

- **Theo luật 476: "định vị sai ≤ 50 m là đủ"** — 50 m là R lớn nhất còn giữ ≥ 80%, ở cả E+ và E++. Lưu ý KTC của E+ ở 50 m chạm 79%.
- TP. HCM cũ mất nhanh hơn: ở 200 m còn 30%, trong khi ngoài TP. HCM cũ còn 57%. Lý do có thể là đô thị dày, hẻm ngắn; đây là lập luận, chưa kiểm.
- Ở 200 m, mức giảm gộp vẫn là 2,29 điểm % [1,70; 2,99], KTC không chứa 0.
- Bảng: [r2_nhieu.csv](../../results/geo/r2_nhieu.csv). Hình: [fig_geo_r_nhieu.png](../../figures/fig_geo_r_nhieu.png).

## 3. R3 — độ ổn định ở fold seed 44
Dùng lại OOF seed 44 của geo_q, không học lại. Bootstrap theo đơn vị.

| Phạm vi | n tin | E+ − U (điểm %) | E++ − E+ (điểm %) |
|---|---|---|---|
| Gộp | 38.480 | −3,83 [−4,43; −3,20] | **−0,72** [−1,08; −0,39] |
| TP. HCM cũ | 10.473 | −2,14 [−2,88; −1,35] | −0,76 [−1,20; −0,21] |
| Ngoài TP. HCM cũ | 28.007 | −4,59 [−5,42; −3,73] | −0,78 [−1,23; −0,37] |
| Bình Dương | 5.903 | −4,98 [−6,87; −3,52] | −0,51 [−1,12; +0,25] |
| Đăk Lăk | 3.976 | −6,79 [−9,76; −4,37] | −1,36 [−2,54; +0,25] |
| Hà Nội | 3.882 | −1,66 [−2,57; −0,70] | −1,02 [−2,37; +0,11] |
| Đồng Nai | 2.330 | −9,75 [−14,64; −5,42] | −0,84 [−3,10; +1,37] |
| Bà Rịa – Vũng Tàu | 2.161 | −7,86 [−10,34; −4,93] | +0,71 [−0,99; +1,85] |

- E+ − U: âm ở 6/6 vùng lớn, cả 6 KTC không chứa 0.
- E++ − E+: âm ở 5/6 vùng lớn, nhưng chỉ TP. HCM cũ có KTC không chứa 0. Bà Rịa – Vũng Tàu dương. Kết luận: E++ ổn định ở mức gộp, chưa đủ mạnh để khẳng định cho từng vùng.
- Bảng đủ 18 vùng: [r3_on_dinh.csv](../../results/geo/r3_on_dinh.csv).

## 4. So với ước đoán điểm 476
| Mục | Ước đoán | Thực tế (bản b, gộp) | Đánh giá |
|---|---|---|---|
| Quãng đi ra đường không phải hẻm, mỗi 100 m | −2 đến −6% | −0,38% (TP. HCM cũ −3,0%) | đúng dấu; gộp nhỏ hơn khoảng |
| Sát hẻm | −5 đến −15% | −9,8% | đúng |
| Kênh rạch 100 m | −2 đến −8% | +6,9%, KTC chứa 0 | sai dấu, không kết luận được |
| Khu công nghiệp 300 m | −3 đến −10% | +2,2%, KTC chứa 0 | sai dấu, không kết luận được |
| Nghĩa trang 300 m | −2 đến −8% | +4,3%, KTC chứa 0 | sai dấu, không kết luận được |
| Công viên 300 m | 0 đến +5% | +5,2%, KTC chứa 0 | sát biên trên |
| Cao tốc/trunk 100 m | −5 đến +5% | +24,7% | ngoài khoảng xa; trái dấu giữa hai nhóm |
| Sông hồ 200 m | −3 đến +6% | +3,5% | trong khoảng |
| Chùa/nhà thờ 100 m | −4 đến +3% | −2,0% | trong khoảng |
| Closeness, mỗi độ lệch chuẩn | 0 đến +4% | −11,7% | sai dấu |
| Mật độ giao lộ, mỗi độ lệch chuẩn | 0 đến +4% | +26,6% | ngoài khoảng xa |
| Số yếu tố có KTC không chứa 0 | ≥ 4 | 5 | đúng |
| R2, còn lại ở 25 / 50 / 100 / 200 m | 85–100 / 70–90 / 45–70 / 20–45% | 96 / 85 / 71 / 55% | 25 và 50 m đúng; 100 và 200 m giữ nhiều hơn ước |
| R3, E++ − E+ seed 44 | −0,5 đến −1,5, KTC không chứa 0 | −0,72 [−1,08; −0,39] | đúng |
| R3, E+ − U âm ở vùng lớn | 6/6 | 6/6 | đúng |

## 5. Giới hạn
- R1 không phải nhân quả. Các yếu tố bất lợi (kênh rạch, khu công nghiệp, nghĩa trang) có dấu dương nhưng KTC chứa 0. Trong cùng một đơn vị, căn gần các yếu tố này có thể khác căn xa ở những điểm không quan sát được. Nhãn OSM ở tỉnh cũng thưa.
- Hiệu ứng "cao tốc/quốc lộ lớn" dương mạnh ngoài TP. HCM cũ nhiều khả năng phản ánh mặt tiền đường lớn, không phải tiếng ồn.
- Quan hệ tuyến tính "mỗi 100 m" không hợp với quãng đi rất dài ở vùng ven.
- 28,8% tin có đơn vị ở mức phường; ở đó "so trong cùng đơn vị" là so trong cùng phường.
- R2 chỉ dùng một seed dịch (42) và nhiễu đều trong đĩa. Sai số ghim thật của người đăng chưa được đo ngoài TP. HCM.
- Giá rao, tin cào 04–09/2025, tọa độ do người đăng ghim.
- R3 dùng fold seed 44 trên cùng phần phát triển đã dùng để chọn E++ (seed 42 và 43), nên không độc lập hoàn toàn với bước chọn.
- Sự cố đã sửa, chi tiết trong nhật ký: bootstrap R1 lần đầu sai do ma trận kém điều kiện; tâm Ninh Thuận ở R2 lần đầu lệch geo_q.

## 6. Việc cho điều phối
- Tôi không ghi `decision_log.md`, chỉ mục phép thử hay `results_summary.md`, và không commit.
- Canh gác `src/geo/q_canh_gac.py` đã theo dõi `r_trang_thai.json` nên không cần bản thứ hai; runner ở trạng thái `xong`.
- Cần quyết: closeness và mật độ giao lộ có lên slide không. Cả hai qua luật nhưng khó diễn giải, và cần chú thích về độ lệch chuẩn.

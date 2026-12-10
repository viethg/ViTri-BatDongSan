# Kết quả geo_w — thị trường có trả giá cho một thuộc tính vị trí cụ thể không (tab code, 08/12/2026, xong 01:20)

**Tóm tắt 3 dòng**
1. **Hướng nhà: chưa phát hiện.** Hướng Tây so với hướng Đông, tự khai: +2,3% [−2,2; +7,1], p phép giả 0,42; tính tự động từ bản đồ: −0,4% [−2,1; +1,4], p 0,65; hai cách trái dấu nhau. Đường dây điện cao thế trong 50 m: −2,0% [−9,3; +4,9], chưa phát hiện. Ga metro: chỉ 4 đơn vị có thay đổi bên trong, không ước.
2. **Thấp hơn xung quanh 500 m từ 1 m trở lên: −2,6% [−4,6; −0,6], p phép giả < 0,002 → đạt cả ba điều của luật điểm 491 ("có phát hiện").** Nhưng con số này đến từ ngoài TP. HCM cũ (−3,2%), từ đơn vị vùng cao và từ tin đất; ở TP. HCM cũ là −0,1% [−4,2; +3,6], ở đơn vị vùng thấp là −1,1% [−3,5; +1,4].
3. **Đề nghị của tab code: số ở dòng 2 chỉ nên vào phụ lục, không lên trang chính**, và gọi là "vị trí thấp hơn xung quanh", không gọi là "trũng, dễ ngập" (lý do ở mục 4). Tổng 38 hồi quy; không đụng tập kiểm tra cuối; không đổi mô hình nào.

Giao việc: [20261208_geo_w.md](20261208_geo_w.md). Nhật ký (cách làm chốt trước, nguồn tải, diễn biến): [NHAT_KY_geo_w.md](../geo/NHAT_KY_geo_w.md). Bảng đủ: [w_bang.csv](../../results/geo/w_bang.csv) (66 dòng); luật đọc: [w_luat.csv](../../results/geo/w_luat.csv); hình: [fig_geo_w_rung.png](../../figures/fig_geo_w_rung.png); nhật ký số: [w_log.txt](../../results/geo/w_log.txt).

## 1. Cách làm (đúng khung giao việc)
- Mẫu: phần phát triển của bộ thứ hai, 38.480 tin, 8.271 đơn vị; loại 60 tin thiếu quãng đi ra đường không phải hẻm (như R1 của geo_r); mỗi hồi quy chỉ giữ đơn vị có ≥ 2 tin → 34.597 tin khi dùng mọi tin (khớp geo_r).
- Hồi quy tuyến tính ln(giá/m²) có hiệu ứng cố định đơn vị; biến kiểm soát như `r1_anh_huong.py` cộng `gan_hem` và quãng đi ra đường không phải hẻm; phần B bỏ hướng tự khai khỏi biến kiểm soát. Mỗi thuộc tính một hồi quy riêng.
- Khoảng trong ngoặc vuông là KTC 95% bootstrap 1.000 lần theo đơn vị (seed 42). "p phép giả": xáo thuộc tính giữa các tin trong cùng đơn vị 500 lần (seed 42), tỉ lệ lần có |β giả| ≥ |β thật|; mức nhỏ nhất đo được là 0,002. Bảng có thêm cột `p_cum` (p theo sai số chuẩn gom cụm theo đơn vị) để đối chiếu.
- "Đơn vị thay đổi bên trong" = đơn vị có ≥ 2 giá trị khác nhau của thuộc tính.
- Kiểm độc lập khung tính: hồi quy B1 gộp bằng biến giả đơn vị tường minh (không khử trung bình) cho đúng +2,283% và −0,470% như khung chung.

## 2. Số chính và luật đọc điểm 491
Luật "có phát hiện": (1) KTC 95% không chứa 0; (2) p phép giả < 0,05; (3) cùng dấu ở TP. HCM cũ và ngoài TP. HCM cũ. Hướng nhà: B1 và B2 phải cùng dấu.

| Số chính | Tin trong mẫu | Đơn vị thay đổi bên trong | Gộp, % thay đổi giá/m² | p phép giả | TP. HCM cũ | Ngoài TP. HCM cũ | (1) | (2) | (3) | Kết luận |
|---|---|---|---|---|---|---|---|---|---|---|
| B1: hướng Tây so với Đông, tự khai | 7.643 | 1.114 (209 có cả Tây và Đông) | +2,3 [−2,2; +7,1] | 0,418 | −1,0 [−9,7; +8,2] | +3,4 [−1,9; +8,5] | không | không | không | **chưa phát hiện** |
| B2: hướng Tây so với Đông, tính từ OSM | 26.600 | 3.249 (1.530 có cả Tây và Đông) | −0,4 [−2,1; +1,4] | 0,652 | −0,0 [−2,7; +3,3] | −0,4 [−2,6; +2,1] | không | không | có | **chưa phát hiện** |
| A: thấp hơn xung quanh 500 m từ 1 m trở lên | 34.595 | 1.854 | −2,6 [−4,6; −0,6] | < 0,002 | −0,1 [−4,2; +3,6] | −3,2 [−5,7; −0,7] | có | có | có | **có phát hiện** (đọc kèm mục 4) |
| E: đường dây điện cao thế trong 50 m | 34.597 | 278 | −2,0 [−9,3; +4,9] | 0,458 | +0,7 [−9,4; +11,0] | −6,2 [−14,9; +3,5] | không | không | không | **chưa phát hiện** |
| C: trong 500 m quanh ga metro tuyến 1 | 34.597 | 4 | không ước | — | — | — | — | — | — | chỉ báo số đếm |

- Hướng nhà: B1 và B2 **trái dấu** (+2,3% và −0,4%), tỉ lệ trùng cung 47,8% ≥ 40% nên đọc cả hai → chưa phát hiện. Ở TP. HCM cũ, B1 chỉ có 47 đơn vị có cả tin hướng Tây và tin hướng Đông (dưới 50), nên dòng TP. HCM cũ của B1 gần như không có lực.
- C: 14 ga, 29 tin trong 500 m quanh ga (125 tin trong 1.000 m), 4 đơn vị có cả tin trong và ngoài 500 m.
- "Chưa phát hiện" nghĩa là số liệu này không đủ để tách khỏi 0; thiếu lực và sai số đo đều kéo ước lượng về 0.
- Theo luật đưa lên slide của điểm 491: A có p phép giả < 0,01 nên về hình thức đủ điều kiện lên trang chính; tab code đề nghị chỉ để phụ lục (mục 4). Bốn số còn lại: một dòng ở phụ lục 7d.

## 3. Số phụ
| Số phụ | Đơn vị thay đổi bên trong | Gộp | p phép giả | TP. HCM cũ | Ngoài TP. HCM cũ |
|---|---|---|---|---|---|
| B1: Nam so với Bắc, tự khai | 1.114 (774 có cả hai) | −0,5 [−3,2; +2,1] | 0,730 | −1,7 [−6,1; +2,5] | +0,0 [−3,2; +3,3] |
| B2: Nam so với Bắc, tính từ OSM | 3.249 (1.541 có cả hai) | −1,5 [−3,4; +0,3] | 0,100 | −0,8 [−3,9; +2,6] | −1,9 [−4,1; +0,7] |
| A: mỗi 1 m thấp hơn so với xung quanh 500 m | 4.368 | −0,58 [−0,90; −0,23] | < 0,002 | −0,23 [−1,18; +0,67] | −0,58 [−0,92; −0,23] |
| A: thấp hơn xung quanh 200 m từ 1 m trở lên | 1.909 | −1,8 [−3,9; +0,2] | 0,030 | **+3,6** [−0,5; +7,3] | −3,0 [−5,4; −0,6] |
| A: mỗi 1 m thấp hơn so với xung quanh 200 m | 4.363 | −0,54 [−1,00; −0,12] | < 0,002 | +0,15 [−0,82; +1,08] | −0,61 [−1,09; −0,10] |
| A thêm: trong hoặc cách vùng nước vệ tinh ghi nhận khi lũ ≤ 50 m (UNOSAT) | 557 | −4,1 [−9,1; +0,8] | 0,008 | −6,6 [−12,6; +0,4] | −0,4 [−8,1; +7,4] |

- B1 bản 8 hướng (mốc Đông, gộp, tham khảo): Đông Nam −0,4; Nam +2,0; Tây Nam +1,9; Tây +2,3; Tây Bắc +2,2; Bắc −0,5; Đông Bắc +3,1; mọi KTC đều chứa 0. Ở TP. HCM cũ cả 7 hướng đều âm so với Đông (−1,0 đến −7,7), ở ngoài cả 7 hướng đều dương (+1,9 đến +5,8); không KTC nào tách khỏi 0.
- Vùng nước lũ: 2.615 tin có cờ (6,8%), trong đó 2.574 tin đến từ một bộ duy nhất (khu vực TP. HCM, ảnh ra-đa ngày 18/12/2017). KTC chứa 0 nên không đạt điều (1) dù p phép giả 0,008 (xem mục 4, điểm c về p phép giả).

## 4. Đọc số chính A: vì sao chỉ nên để phụ lục
Các phép dưới đây chạy **sau khi thấy số chính A** (phân tích sau, vai "tham khảo", không dùng cho luật):

| Nhóm con của số chính A | Tin trong mẫu | Đơn vị thay đổi bên trong | Gộp | p phép giả |
|---|---|---|---|---|
| Đơn vị vùng thấp (độ cao trung vị của đơn vị < 50 m) | 25.485 | 1.461 | −1,1 [−3,5; +1,4] | 0,280 |
| Đơn vị vùng cao (≥ 50 m; không có tin nào ở TP. HCM cũ) | 9.110 | 393 | −4,8 [−8,5; −1,0] | < 0,002 |
| Chỉ tin đất | 26.311 | 1.365 | −3,1 [−5,3; −0,8] | 0,002 |
| Chỉ tin nhà | 6.983 | 508 | −0,6 [−4,0; +3,5] | 0,728 |

- **(a) Điều (3) chỉ đạt trên danh nghĩa.** TP. HCM cũ là −0,07% với KTC [−4,2; +3,6]: cùng dấu nhưng thực chất bằng 0. Bản 200 m ở TP. HCM cũ còn trái dấu (+3,6%); tin nhà ở TP. HCM cũ +3,4% [−0,4; +7,5].
- **(b) Con số đến từ vùng cao và tin đất, không phải từ vùng dễ ngập.** Ở đơn vị vùng thấp (nơi "trũng" mới có nghĩa là dễ ngập) chưa tách khỏi 0. Ở vùng cao, "thấp hơn xung quanh" là lô ở sườn dốc, dưới thung lũng so với lô nằm trên mặt đường.
- **(c) p phép giả ở đây lạc quan hơn thực tế.** Phép xáo giả định các tin trong một đơn vị đổi chỗ cho nhau được. Độ cao thay đổi trơn dọc theo đơn vị, và các tin nằm gần nhau trong cùng đơn vị (kể cả tin rao lại) vừa cùng độ cao vừa cùng mặt bằng giá, nên xáo phá cấu trúc này. Thước đo có tính đến điều đó là KTC bootstrap theo đơn vị ([−4,6; −0,6], mép trên sát 0) và `p_cum` = 0,016. Với 4 số chính đã ước, 0,016 nhân 4 là 0,064. Hướng nhà không vướng điểm này vì hai bên của cùng một đơn vị xen kẽ nhau.
- **(d) Nguồn độ cao là mô hình bề mặt** (lẫn nhà, cây), sai số đứng cỡ 2–4 m ở đô thị, ô lưới 30 m. Với tin nhà, "thấp hơn xung quanh" có thể chỉ là nhà thấp tầng cạnh nhà cao. Tin đất ít vướng hơn, và chính tin đất cho −3,1%.
- Cách viết đề nghị nếu đưa vào phụ lục: "Bất động sản ở vị trí thấp hơn xung quanh từ 1 m trở lên có giá rao/m² thấp hơn khoảng 2,6% so với bất động sản khác trong cùng đơn vị; thấy rõ ở vùng cao và ở tin đất, chưa thấy ở TP. HCM cũ. Giá rao, một nguồn tin, không phải nhân quả."

## 5. Đối chiếu B1 với B2
- B2: 1.460.193 way đi được bằng xe trong OSM (16 loại `highway`; bỏ footway, path, pedestrian, steps, cycleway). **Loại 8.129 tin** cách đường đó > 30 m; còn 30.351 tin có hướng (0 tin nằm đúng trên đường). Khoảng cách trung vị tới đường 10,4 m; 13,2% tin cách đường < 3 m.
- Trên 8.327 tin vừa có khai hướng vừa có hướng tính từ OSM: **trùng cung 47,8%** (mốc ngẫu nhiên 25%), ngược cung (lệch 180°) 13,7%. Theo khoảng cách tới đường: 0–3 m 34,6%; 3–10 m 46,9%; 10–20 m 54,6%; 20–30 m 52,1% (tọa độ ghim sát tim đường thì hướng tính ra kém tin cậy).
- Bảng chéo (hàng: tự khai; cột: tính từ OSM), file [w_b_doi_chieu.csv](../../results/geo/w_b_doi_chieu.csv):

| | Đông | Nam | Tây | Bắc |
|---|---|---|---|---|
| **Đông** | 518 | 166 | 136 | 149 |
| **Nam** | 745 | 1.579 | 713 | 471 |
| **Tây** | 132 | 157 | 495 | 126 |
| **Bắc** | 538 | 405 | 605 | 1.392 |

- Lưu ý cách gom: hướng tự khai gom Đông Nam, Tây Nam vào Nam và Đông Bắc, Tây Bắc vào Bắc (theo giao việc) nên cung Nam, Bắc rộng 135° còn cung Đông, Tây rộng 45°; hướng tính từ OSM chia đều 4 cung 90°. Vì vậy nhiều tin tự khai Nam/Bắc rơi vào cột Đông/Tây của OSM, và tỉ lệ trùng 47,8% bị kéo thấp một phần do cách gom, không chỉ do sai số tọa độ.
- So trong cùng đơn vị là so hai bên đường (hai bên quay mặt về hai hướng ngược nhau).

## 6. So với ước đoán điểm 491
| Số | Ước đoán | Thực tế | Nhận xét |
|---|---|---|---|
| B1, Tây so với Đông | −1 đến −4%; xác suất đạt luật 35% | +2,3% [−2,2; +7,1], chưa phát hiện | Trái dấu ước đoán; KTC vẫn chứa cả khoảng ước |
| B1, Nam so với Bắc | 0 đến +3% | −0,5% [−3,2; +2,1] | Hơi ngoài khoảng, KTC chứa khoảng ước |
| B2, Tây so với Đông | 0 đến −3%; 25% | −0,4% [−2,1; +1,4], chưa phát hiện | Trong khoảng |
| Tỉ lệ trùng cung B1–B2 | 45–65% | 47,8% | Trong khoảng, sát mép dưới |
| A, thấp hơn xung quanh 500 m | 0 đến −2%; 15% | −2,6% [−4,6; −0,6], đạt luật | Âm hơn khoảng ước; rơi vào trường hợp được cho 15% |
| E, đường dây điện 50 m | −2 đến −8%; 20%; có thể < 50 đơn vị | −2,0% [−9,3; +4,9]; 278 đơn vị | Ở mép khoảng; đủ đơn vị để ước nhưng KTC rộng |
| C, ga metro | không ước điểm, dự kiến < 50 đơn vị | 4 đơn vị | Đúng dự kiến |
| Ít nhất một số chính đạt luật | khoảng 50% | 1 số (A) | — |

## 7. Giới hạn
- **Giá rao, không phải giá giao dịch; một nguồn tin; tọa độ do người đăng ghim** (sai vài chục mét là thường) → thuộc tính tính từ tọa độ bị nhiễu, kéo ước lượng về 0. Không phải ước lượng nhân quả.
- Trung bình khoảng 5 tin mỗi đơn vị; thuộc tính ít thay đổi trong đơn vị thì thiếu lực (E: 278 đơn vị, KTC rộng ±7 điểm %; C: 4 đơn vị).
- Hướng tự khai chỉ có ở 25,5% tin (9.807/38.480), người khai hướng có thể khác người không khai. Hướng tính từ OSM giả định mặt tiền quay ra đường đi được bằng xe gần nhất; nhà trong hẻm chưa có trên bản đồ sẽ bị gán sai.
- Độ cao: xem mục 4 điểm (d). Bản liên tục chặn ở phân vị 1–99% (±11 m với 500 m).
- Vùng nước lũ UNOSAT: ảnh ra-đa gần như không thấy nước giữa khu nhà dày; mỗi bộ là một đợt, một ngày chụp; lớp của khu vực TP. HCM có thể lẫn mặt nước thường xuyên. Giấy phép CC BY-SA.
- Đường dây điện: chỉ way `power=line` có trên OSM (11.569 way, 32.922 km cả nước); đường dây chưa vẽ thì tin bị gán "không có".
- 4 phép kiểm ở mục 4 làm sau khi thấy số, chỉ để hiểu số chính A đến từ đâu.

## 8. Số hồi quy đã chạy và việc lệch so với giao việc
- **38 hồi quy** (mỗi hồi quy kèm 1.000 lần bootstrap và 500 lần xáo): B 9 (3 bản × 3 phạm vi), A 12 (4 bản × 3), A thêm vùng nước lũ 3, E 3, C 0 (không ước), kiểm thêm số chính A 11 (4 nhóm × 3 phạm vi, trừ 1 ô không có tin).
- **Ngoài giao việc, tab code tự thêm:** 4 phép kiểm ở mục 4 (11 hồi quy, vai "tham khảo"). Lý do: số chính A đạt luật nhưng TP. HCM cũ gần 0; không kiểm thì dễ đọc nhầm thành "trũng, dễ ngập".
- Bản đồ vùng từng ngập: tìm được trên HDX trong hạn (5 bộ UNOSAT, 88 MB). Lần chạy đầu bị cắt ở đúng phút 20 khi đang chạy hồi quy cuối; cờ đã lưu nên chạy nốt hồi quy (26 giây), không tải lại. Hai bộ đồng bằng sông Hồng bị giải nén chung một thư mục (tên thư mục cắt 60 ký tự) nên các lớp của chúng được đọc hai lần; cờ là phép "hoặc" nên không ảnh hưởng số.
- Tải về: Copernicus DEM GLO-30 từ kho mở trên AWS, 23 ô (1 ô toàn biển không tồn tại), 0,73 GB; UNOSAT 0,09 GB; tổng 0,82 GB < 2 GB. Chi tiết nguồn, ngày tải: [NHAT_KY_geo_w.md](../geo/NHAT_KY_geo_w.md) và hai file `nguon.json` trong `data/external/geo_w/`.
- Hình: chú thích cuối hình liệt kê biến kiểm soát chung, không ghi riêng rằng hai dòng hướng nhà đã bỏ hướng tự khai khỏi biến kiểm soát.
- Không ghi `decision_log.md`, không commit, không xóa file, không đọc Description và 4 cột người đăng, không đọc file nào của Q3. Tập kiểm tra cuối chỉ được loại qua cột id (`r_lib`).
- Code: [w_lib.py](../../src/geo/w_lib.py), [w0_chay.py](../../src/geo/w0_chay.py), [w1_huong.py](../../src/geo/w1_huong.py), [w2a_tai_dem.py](../../src/geo/w2a_tai_dem.py), [w2_dia_hinh.py](../../src/geo/w2_dia_hinh.py), [w2b_ngap.py](../../src/geo/w2b_ngap.py), [w2c_dia_hinh_kiem.py](../../src/geo/w2c_dia_hinh_kiem.py), [w3_dien.py](../../src/geo/w3_dien.py), [w4_metro.py](../../src/geo/w4_metro.py), [w9_tong_hop.py](../../src/geo/w9_tong_hop.py).

# Báo cáo: mô hình giá căn hộ của chủ đầu tư V

Hướng phụ của dự án định giá bất động sản từ tin rao. Thực hiện 29/11/2026 theo `docs/vin/SPEC_VIN.md` (bản 2) và nhật ký `docs/vin/NHAT_KY_VIN.md` (V1–V13). Mọi số lấy từ log trong `results/vin/`. Tên đại đô thị và phân khu được thay bằng mã `ĐT…`, `PK…`; tên thật chỉ có trong bảng ánh xạ nội bộ.

**Tóm tắt.** Trên 9.549 tin phần CV của kịch bản chính (định giá một phân khu chưa có giao dịch nào trong dữ liệu học), mô hình cuối (c3: đặc trưng căn hộ + 39 đặc trưng OpenStreetMap) có sai số % trung vị 10,8% và 47% số tin sai dưới 10%. Trên tập kiểm tra cuối (1.865 tin, 12 phân khu, mở một lần), sai số % trung vị là 13,3%, nhưng R² chỉ 0,02. Mức giá khu vực, tinh chỉnh tham số và văn bản đều không qua luật giữ. Giá/m² khác nhau chủ yếu giữa các đại đô thị (71% phương sai); giữa các phân khu trong cùng đại đô thị chỉ khoảng 1–2%.

---

## 1. Dữ liệu và phạm vi

**Câu hỏi.** Có bao nhiêu tin căn hộ của chủ đầu tư V trong bộ dữ liệu, ở đâu, và nhận diện chúng thế nào cho đáng tin?

**Đã làm.**
- Quét toàn bộ 762.800 tin căn hộ chung cư của bộ dữ liệu gốc (63 tỉnh). Mỗi tỉnh lọc qua các bước: bỏ tin cho thuê; giữ tin có giá và diện tích > 0; giữ tin có phường và (đường hoặc tên dự án); giữ giá/m² trong [0,5; 1.500] triệu; khử trùng lặp luật C trên toàn bộ căn hộ của tỉnh.
- Nhận diện tin của chủ đầu tư V: cột dự án chứa tên thương hiệu, hoặc cột trống mà tiêu đề chứa tên thương hiệu. Tin chỉ nhắc tên thương hiệu trong mô tả thì không tính.
- Lập bảng hai cấp tên: phân khu thuộc đại đô thị. Bảng và danh sách 168 tên ứng viên không ghi thương hiệu đều do người dùng duyệt. Kết quả: thêm 2 tên của phân khu PK26 và một đại đô thị đứng riêng (412 tin, Hà Nội).
- Tỉnh có ít nhất 300 tin mới đưa vào mô hình.

**Kết quả.**

| Tỉnh | Tin | Đại đô thị | Phân khu | Tin rõ phân khu |
|---|---:|---:|---:|---:|
| Hà Nội | 11.519 | 17 | 33 | 8.127 |
| TP. HCM | 6.055 | 4 | 11 | 3.285 |
| Hưng Yên | 669 | 2 | 4 | 2 |
| Thanh Hóa, Bắc Ninh, Bắc Giang và 3 tỉnh khác (chỉ đếm) | 219, 33, 28, ≤ 4 | | | |
| Đà Nẵng | 0 | | | |

- **Kiểm lại:** số tin Hà Nội (11.024) và TP. HCM (6.056) trước khi thêm tên khớp đúng phép đo nhanh ngày 25/11.
- **Tin chỉ ghi cấp đại đô thị:** 37,8% số tin (6.829) không cho biết phân khu.
- **Cờ quảng cáo mở bán:** Hà Nội 9,8%, TP. HCM 22,1%, Hưng Yên 43,5%.

**Đúng hay sai so với ước đoán.** Không có ước đoán ghi trước cho phần này.

**Giới hạn.**
- Khoảng 340 tin (khoảng 2%) bị mất ở bước khử trùng lặp, vì bản được giữ lại của nhóm trùng không ghi tên thương hiệu.
- Bước "có phường" làm mất nhiều tin nhất: Hà Nội từ 26.686 còn 19.536 tin trên dòng.
- Hưng Yên gần như vắng mặt ở kịch bản chính, vì 667/669 tin chỉ ghi cấp đại đô thị.

## 2. Phương sai của giá/m²

**Câu hỏi.** Giá/m² khác nhau chủ yếu giữa các đại đô thị, giữa các phân khu, hay giữa các căn trong cùng phân khu?

**Đã làm.** Tách tổng bình phương lồng nhau của ln(giá/m²) trên phần CV. Phần "giữa nhóm" được trừ phần ảo do nhóm ít tin, như cách G*. KTC bootstrap theo đại đô thị (hình `figures/fig_vin_phuong_sai.png`).

**Kết quả.**

| Tập | Giữa đại đô thị | Giữa phân khu trong đại đô thị | Trong phân khu |
|---|---|---|---|
| Mọi tin phần CV (16.378) | 71,2% [44,1; 80,7] | 1,1% [0,0; 2,8] | 27,6% [18,2; 54,7] |
| Tin rõ phân khu (9.549) | 72,1% | 2,3% | 25,6% |
| Hà Nội | 62,1% | 1,3% | 36,6% |
| TP. HCM | 83,6% | 1,2% | 15,2% |

**Đúng hay sai so với ước đoán.**

| Thành phần | Ước đoán | Đo được | Kết luận |
|---|---|---|---|
| Giữa đại đô thị | 35–55% | 71% | sai, cao hơn |
| Giữa phân khu trong đại đô thị | 10–25% | 1–2% | sai, thấp hơn nhiều |
| Trong phân khu | 30–50% | 28% | sai, hơi thấp |

**Giới hạn.** TP. HCM chỉ có 3–4 đại đô thị, nên KTC của tỉnh này rất rộng. Phân khu "chưa rõ" được tính như một phân khu ở tập "mọi tin".

## 3. Thang mô hình ở kịch bản chính

**Câu hỏi.** Mỗi lớp thông tin có giúp định giá một phân khu mới hay không, khi đã có giao dịch thứ cấp của các phân khu khác?

**Đã làm.**
- **Kịch bản chính:** GroupKFold 5 fold theo phân khu, seed 42. Cả phần học lẫn phần kiểm tra chỉ dùng tin rõ phân khu (phương án (d) người dùng chọn).
- **Mô hình:** LightGBM.
- **Luật giữ:** KTC 95% của ΔR² (bootstrap theo cặp, theo nhóm phân khu) không chứa 0. Tọa độ, OSM và văn bản còn phải có ΔR² ≥ 0,005. Bậc không được giữ thì bậc sau dựng trên bậc giữ gần nhất.
- **Các bậc:**
  - c0: diện tích, phòng ngủ, phòng tắm, hướng, tháng, tỉnh, cộng 8 đặc trưng regex đạt kiểm.
  - c1: thêm mức giá khu vực trong fold (quận, đại đô thị, phân khu).
  - c2: thêm tọa độ phân khu.
  - c3: thêm 39 cột OSM tại điểm phân khu.
  - c4: thử 40 cấu hình tham số.
  - c5: thêm điểm Ridge TF-IDF trên văn bản đã che số, cộng 6 cờ.
- Hình: `figures/fig_vin_thang.png`.

**Kết quả** (9.549 tin):

| Bậc | MdAPE | PPE10 | R² | ΔR² so với nền [KTC 95%] | Quyết định |
|---|---:|---:|---:|---|---|
| c0 | 15,6% | 32,5% | 0,350 | — | mốc |
| c1 | 17,0% | 33,9% | 0,183 | −0,166 [−0,577; +0,100] | không giữ |
| c2 (trên c0) | 9,6% | 51,7% | 0,538 | +0,188 [−0,033; +0,482] | không giữ |
| **c3 (trên c0)** | **10,8%** | **47,2%** | **0,602** | **+0,252 [+0,096; +0,529]** | **giữ** |
| c4 (trên c3) | 9,9% | 50,5% | 0,623 | +0,021 [−0,034; +0,081] | không giữ |
| c5 (trên c3) | 11,1% | 45,9% | 0,594 | −0,008 [−0,040; +0,013] | không giữ |

- MdPE của bậc cuối là −0,5%. MAE là 12,0 triệu/m².
- **Đặc trưng regex:** đo trên 50 tin gán nhãn mù bởi một phiên khác (không xem code regex); người dùng kiểm 15 tin và thấy nhãn đúng. Giữ 8/17 đặc trưng có precision ≥ 0,8. Bỏ các đặc trưng view, "lâu dài", studio (precision 0,5–0,6) và những đặc trưng không đo được.
- **Kiểm c1 (người dùng yêu cầu):** fold trong chia đúng theo phân khu, không có rò rỉ.
  - c1 làm kém chính ở nhóm tin có đại đô thị đã thấy (7.435 tin): SSE tăng từ 429 lên 623.
  - Lý do: phần học chỉ có 2–3 đại đô thị nhiều phân khu, nên cây không học được quan hệ giữa mức giá đại đô thị và giá.
- **Kiểm rò rỉ c5:**
  - 30 cụm từ nặng nhất mỗi chiều hầu hết là tên vị trí, không có cụm nào còn chữ số.
  - Văn bản giống hệt nằm ở ≥ 2 fold: 8 tin. Không có tin mẫu.
  - Phép giả (xáo văn bản trong từng fold) cho ΔR² −0,017, **không đạt** ngưỡng ±0,002. Độ lệch ở phía âm, tức là học quá khớp, không phải rò rỉ.

**Đúng hay sai so với ước đoán.**

| Mục | Ước đoán | Đo được | Kết luận |
|---|---|---|---|
| R² c0 | 0,20–0,45 | 0,35 | đúng |
| c1 − c0 | +0,15 đến +0,35 | −0,17 | sai, ngược dấu |
| c2 − c1 (đo c2 − c0) | 0 đến +0,02 | +0,19, không giữ | sai |
| c3 − c2 (đo c3 − c0) | 0 đến +0,02 | +0,25 | sai, lớn hơn nhiều |
| c4 − c3 | 0 đến +0,02 | +0,021 | sát cận trên, không giữ |
| c5 − c4 (đo c5 − c3) | +0,02 đến +0,06 | −0,008 | sai |
| MdAPE bậc cuối | 7–11% | 10,8% | đúng |
| PPE10 bậc cuối | 50–65% | 47,2% | sai, thấp hơn |

**Giới hạn.**
- Chỉ có 26 phân khu ở phần CV của kịch bản chính, nên KTC rất rộng.
- **Ba lần sửa sau khi đã thấy số:**
  - c1: hai lần, ở cách xử lý cấp không có tin (thêm cột đếm; đặt mức giá về trống). Lần 1 cho R² −1,49, lần 2 cho −1,35.
  - c2: dựng sai nền, đã chuyển sang dựng trên c0.
  - Cả ba đều ghi ở nhật ký V10, và kết quả lần lỗi vẫn được giữ.
- **OSM:** tải từ Geofabrik (bản 28/11/2026). Mỗi phân khu chỉ có một điểm. Có 5 phân khu rõ tên (cùng 10 nhóm "chưa rõ") dùng tâm đại đô thị làm tọa độ thô, và 2 phân khu không có tọa độ. Với 46 điểm khác nhau cho 39 cột, mô hình dễ ghép tin với đại đô thị lân cận.
- Kết quả c4 lạc quan, vì cấu hình được chọn trên chính phần CV.

## 4. Kịch bản phân tích

**Câu hỏi.** Mô hình làm được gì khi cả đại đô thị đều chưa thấy? Và khi chỉ là căn chưa thấy trong một phân khu đã có tin?

**Đã làm.** Chạy cùng các bậc ở hai kịch bản:
- **đại đô thị chưa thấy:** 5 fold theo nhóm đại đô thị, mọi tin phần CV;
- **ngẫu nhiên theo tài sản:** 5 fold theo nhóm tài sản.

Thêm một bản độ nhạy đã khai báo trước: kịch bản chính, nhưng phần học có thêm nhóm "chưa rõ phân khu". Bản này là cận trên lạc quan.

**Kết quả** (bậc cuối c3):

| Kịch bản | MdAPE | PPE10 | R² | c3 − c0 |
|---|---:|---:|---:|---|
| Đại đô thị chưa thấy | 24,9% | 18,1% | 0,24 | +1,06 [−0,02; +2,89] |
| Ngẫu nhiên theo tài sản | 6,4% | 67,7% | 0,79 | +0,25 [+0,20; +0,32] |
| Độ nhạy: có nhóm "chưa rõ" khi học | 14,1% | 36,3% | 0,52 | |

- Ở kịch bản ngẫu nhiên, mức giá khu vực đã đủ: c1 − c0 = +0,25. Tọa độ, OSM và văn bản thêm rất ít; riêng văn bản +0,009 [+0,002; +0,022].
- Ở bản độ nhạy, c1 lên 0,65 (so với 0,18 ở kịch bản chính). Tức là phần lớn lợi ích của mức giá khu vực đến từ chính các căn của phân khu đang kiểm tra, nằm dưới nhãn "chưa rõ". Đây đúng là lý do người dùng chọn phương án (d).

**Đúng hay sai so với ước đoán.**

| Mục | Ước đoán | Đo được | Kết luận |
|---|---|---|---|
| MdAPE, đại đô thị chưa thấy | 12–20% | 24,9% | sai, kém hơn |
| Tọa độ và OSM giúp nhiều hơn ở kịch bản đại đô thị chưa thấy | +0,02 đến +0,10 | +1,06 | đúng chiều, cỡ lớn hơn nhiều |
| MdAPE, ngẫu nhiên theo tài sản | 5–8% | 6,4% | đúng |

**Giới hạn.** Kịch bản đại đô thị chưa thấy có 17 nhóm, trong đó 3 đại đô thị chiếm 66% số tin, nên KTC rất rộng.

## 5. Tập kiểm tra cuối

**Câu hỏi.** Con số trên phần CV có giữ được trên các phân khu chưa từng dùng khi chọn mô hình không?

**Đã làm.**
- Tập khóa gồm 12 phân khu (1.865 tin), chọn theo phân khu, phân tầng theo tỉnh, seed 42. Tập này được commit trước mọi mô hình (md5 `2fe70b36…`).
- Giao id với các tập khóa của dự án chính bằng 0.
- Mở một lần, chấm danh sách ghi trước: c1, c4 và bậc cuối c3, học trên toàn phần CV.

**Kết quả.**

| Bậc | MdAPE [KTC] | MdPE | PPE10 | R² [KTC] |
|---|---|---:|---:|---|
| c1 | 15,9% [9,2; 22,9] | −4,7% | 32,5% | 0,10 [−0,78; 0,49] |
| **c3 (bậc cuối)** | **13,3% [9,9; 18,7]** | **−9,2%** | **36,6%** | **0,02 [−0,56; 0,39]** |
| c4 | 12,8% [9,2; 18,1] | −8,9% | 39,6% | 0,15 [−0,29; 0,42] |

**Theo tỉnh (c3).**

| Tỉnh | Phần CV: MdAPE / PPE10 | Tập khóa: n / MdAPE / PPE10 / R² |
|---|---|---|
| Hà Nội | 8,9% / 54,8% | 1.307 / 10,8% / 45,8% / 0,36 |
| TP. HCM | 16,5% / 28,3% | 558 / 23,6% / 15,2% / −0,60 |

- **G\* (đơn vị là phân khu):** trên tập khóa, phần sai số giữa phân khu chiếm 57,5% tổng bình phương sai số; trên phần CV là 48,7%.
- **Theo nhóm giá (phần CV):** sai số lớn nhất ở hai đầu. Nhóm giá đoán thấp nhất có MdAPE 15,4% và đoán thấp 15%; nhóm cao nhất có MdAPE 16,1%.
- **Theo loại tin (phần CV):** tin quảng cáo có MdAPE 12,4%, tin thường 10,6%.

**Đúng hay sai so với ước đoán.** Không có ước đoán riêng cho tập khóa. So với phần CV, tập khóa kém hơn: MdAPE 13,3% so với 10,8%, R² 0,02 so với 0,60. Mô hình đoán thấp có hệ thống, MdPE −9,2%.

**Giới hạn.**
- Chỉ có 12 phân khu, TP. HCM chỉ 3 phân khu, nên một phân khu đắt bị đoán thấp đủ làm R² sụp.
- c4 tốt hơn c3 trên tập khóa (ΔR² +0,13 [+0,01; +0,31]), nhưng c4 không qua luật trên phần CV, nên bậc cuối không đổi.

### 5b. Tập khóa theo phân khu (phân tích mô tả, thêm sau khi mở)

**Câu hỏi.** Sai số c3 trên tập khóa đến từ đâu: các phân khu mà đại đô thị của chúng đã có phân khu khác ở phần học, hay các phân khu mà đại đô thị chưa thấy?

**Đã làm.**
- Người dùng yêu cầu phân tích này sau khi tập khóa đã mở (nhật ký V15). Không đổi mô hình, không chấm mô hình nào khác.
- Tính lại đúng dự đoán c3 của lần chấm. MdAPE khớp đến 4 chữ số (13,3101%), R² cũng khớp. Dự đoán từng tin chỉ nằm trong bộ nhớ.
- "Đại đô thị đã thấy" nghĩa là đại đô thị có tin rõ phân khu khác trong phần học (phần CV rõ phân khu).
- Phân khu dưới 30 tin chỉ báo n. Log: `results/vin/log_vin_tap_khoa_mo_ta.txt`; bảng: `results/vin/vin_tap_khoa_phan_khu.csv`.

**Kết quả: theo phân khu** (c3)

| Phân khu | Đại đô thị | Tỉnh | Số tin | Đại đô thị đã thấy | Tin "chưa rõ" cùng đại đô thị ở phần CV (không dùng để học) | MdAPE | MdPE |
|---|---|---|---:|---|---:|---:|---:|
| PK12 | ĐT2 | TP. HCM | 389 | có (2.726 tin học) | 740 | 17,3% | −17,1% |
| PK26 | ĐT5 | Hà Nội | 379 | không | 634 | 14,2% | −13,9% |
| PK20 | ĐT3 | Hà Nội | 244 | có (1.951) | 866 | 8,1% | −7,2% |
| PK36 | ĐT11 | Hà Nội | 230 | không | 0 | 12,2% | −0,9% |
| PK6 | ĐT1 | Hà Nội | 223 | có (2.758) | 1.691 | 8,1% | +7,1% |
| PK21 | ĐT3 | Hà Nội | 170 | có (1.951) | 866 | 10,0% | −7,8% |
| PK24 | ĐT4 | TP. HCM | 114 | không | 1.282 | 60,0% | −60,0% |
| PK45 | ĐT18 | TP. HCM | 55 | không | 0 | 58,6% | +58,6% |
| PK49 | ĐT22 | Hà Nội | 41 | không | 0 | 34,2% | +34,2% |
| PK42 | ĐT15 | Hà Nội | 17 | không | 193 | (< 30 tin) | |
| PK52 | ĐT25 | Hà Nội | 2 | không | 0 | (< 30 tin) | |
| PK47 | ĐT20 | Hà Nội | 1 | không | 0 | (< 30 tin) | |

**Kết quả: theo nhóm** (c3; KTC bootstrap theo phân khu)

| Nhóm | Tin | Phân khu | MdAPE [KTC] | MdPE [KTC] | PPE10 [KTC] | R² | Phần trong tổng bình phương sai số |
|---|---:|---:|---|---|---|---:|---:|
| Đại đô thị đã thấy | 1.026 | 4 | 11,2% [8,1; 16,5] | −7,9% [−15,9; +7,1] | 44,4% [26,5; 62,3] | −0,03 | 29,2% |
| Đại đô thị chưa thấy | 839 | 8 | 17,2% [13,2; 57,4] | −10,7% [−53,4; +25,0] | 27,1% [4,1; 39,4] | −0,47 | 70,8% |

R² trong từng nhóm âm, vì phương sai trong nhóm nhỏ hơn phương sai của cả tập khóa.

**Cách đọc** (sau khi thấy số, mô tả):
- Khi đại đô thị đã thấy, sai số trên tập khóa (11,2%) gần với phần CV (10,8%).
- Phần lớn sai số của tập khóa (71% tổng bình phương) nằm ở 8 phân khu có đại đô thị chưa thấy, chủ yếu ba phân khu:
  - PK24 bị đoán thấp 60%, là phân khu cao cấp trong một đại đô thị;
  - PK45 bị đoán cao 59%, ở xa trung tâm;
  - PK49 bị đoán cao 34%.
- PK24 và PK26 thuộc đại đô thị có nhiều tin "chưa rõ phân khu" ở phần CV (1.282 và 634 tin). Theo phương án (d), các tin này không dùng để học ở kịch bản chính, nên với mô hình, hai đại đô thị này là "chưa thấy".
- Đây là cái giá của phương án (d) khi áp vào định giá thật. Ngoài đánh giá, các tin "chưa rõ" vẫn có thể dùng làm dữ liệu học; điều này chưa đo trên tập khóa.

**Giới hạn.**
- Chỉ có 12 phân khu, 4 trong nhóm "đã thấy", nên KTC rất rộng.
- Phân tích làm sau khi mở tập khóa và chỉ để mô tả. Nó không dùng để đổi mô hình hay luật.

## 6. Khoảng dự đoán (c3)

**Câu hỏi.** Khoảng dự đoán dựng từ phần dư ngoài fold có phủ đúng mức cam kết trên phân khu mới không?

**Đã làm.** Lấy phân vị phần dư ngoài fold của kịch bản chính, có hiệu chỉnh mẫu hữu hạn, cách dựng như `khoang_tp.py`.

**Kết quả.**

| Mức | Độ rộng (% giá đoán) | Phủ: CV cùng mẫu | Phủ: CV chéo fold | Phủ: tập khóa |
|---|---:|---:|---|---|
| 90% | 64,0% | 90,0% | 86,1% [76,0; 93,3] | 84,2% [64,5; 94,4], hụt trên 10,8% |
| 80% | 46,9% | 80,0% | 74,9% [63,3; 85,4] | 75,6% [57,3; 87,6], hụt trên 17,2% |

**Đúng hay sai so với ước đoán.** Không có ước đoán ghi trước. Khoảng phủ thiếu khoảng 5–6 điểm phần trăm trên phân khu mới, và phần hụt nằm lệch về phía trên.

**Giới hạn.** Khoảng có độ rộng cố định cho mọi tin, rất rộng (±30%), nên ít giá trị cho định giá từng căn.

## 7. Số phép thử

- 5 phép quyết định: c1 − c0, c2 − c0, c3 − c0, c4 − c3, c5 − c3.
- 10 phép phân tích: cùng 5 hiệu ấy ở hai kịch bản phân tích.
- Các phép mô tả (độ nhạy metro, độ nhạy nhóm "chưa rõ", phép giả, phân rã) không tính.
- Có 1 phép giữ: c3.

## Điều này nói gì cho việc định giá phân khu mới

- **Đã đo:** với căn hộ của chủ đầu tư V, giá/m² gần như do đại đô thị quyết định (71% phương sai), còn phân khu trong cùng đại đô thị gần như cùng mức giá (1–2%).
- **Đã đo:** với phân khu chưa có giao dịch, đặc trưng OpenStreetMap quanh phân khu là lớp duy nhất qua luật giữ. Nó đưa sai số % trung vị trên phần CV từ 15,6% xuống 10,8%, nhưng trên 12 phân khu của tập khóa chỉ còn 13,3%, với xu hướng đoán thấp 9%.
- **Đã đo:** mức giá khu vực theo đại đô thị, tinh chỉnh tham số và văn bản tin rao đều không thêm được gì ở kịch bản chính. Mức giá khu vực chỉ hữu ích khi chính phân khu đó đã có tin, kể cả tin ghi dưới nhãn đại đô thị.
- **Suy luận, chưa kiểm:** vì phân khu trong cùng đại đô thị gần như cùng giá, cách định giá phân khu mới đơn giản và có thể tốt hơn là lấy mức giá của các phân khu khác cùng đại đô thị làm điểm xuất phát, rồi chỉnh theo đặc trưng căn. Cây quyết định với ít đại đô thị không tự học được quan hệ này. Phép thử "mức giá đại đô thị làm điểm xuất phát" chưa chạy.
- **Suy luận:** sai số trên tập khóa cho thấy kết quả phụ thuộc mạnh vào việc phân khu mới thuộc loại nào (cao cấp, xa trung tâm, mới mở bán). Muốn con số ổn định cần nhiều phân khu hơn mức 38 phân khu rõ tên hiện có.

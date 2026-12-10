# Quy ước đánh giá (PROTOCOL), bản 1

**Trạng thái:** chốt ngày 12/11/2026 bởi người dùng (Lê Việt Hoàng). **Có hiệu lực từ 12/11/2026**, sau khi giai đoạn 1 (dựng tầng 1) được duyệt; số liệu dựng thật ở `results_summary.md` mục U.
**Vị trí:** thư mục gốc của dự án. LLM đọc file này trước mọi bước dựng lại.
**Căn cứ:** `results_summary.md` mục T–T5 (rà soát 11–12/11/2026); `decision_log.md`; `docs/STATE.md`.
**Bổ sung:** mục 2.4 (12/11/2026); mục 7 (14/11/2026: chỉ dùng lần chia s42, luật giữ/bỏ mới, kịch bản mô tả, chỉ số khoảng dự đoán, mục chấm thêm trên tập kiểm tra cuối). Mục 7 chỉ áp dụng cho phép chạy từ 14/11/2026.

**Mục đích.** Cố định cách đo, để mọi kết quả từ tuần 2 trở đi so sánh được với nhau. Việc thử nghiệm về sau (đặc trưng mới, mô hình mới, tham số mới) không làm phải chạy lại toàn bộ.

---

## 0. Ba tầng quy tắc

| Tầng | Gồm | Được đổi không | Khi đổi thì |
|---|---|---|---|
| 1. Thước đo | phễu dữ liệu, biến mục tiêu, nhóm, tập kiểm tra cuối, fold, chỉ số | Không | Nâng lên bản 2, ghi lý do, chạy lại toàn bộ |
| 2. Thang phiên bản và luật giữ/bỏ | các bậc v0–v6, mốc so sánh, luật | Không | Như tầng 1 |
| 3. Thử nghiệm | đặc trưng, làm sạch X, mô hình, tham số, phân tích lỗi | Có | Chạy lại các mô hình bị ảnh hưởng, ghi sổ kết quả |

**Câu hỏi để phân loại một việc mới:** việc này có làm đổi số dòng, biến mục tiêu y, cách chia fold hay cách tính chỉ số không? Có thì thuộc tầng 1. Không thì thuộc tầng 3.

Mọi con số đưa vào báo cáo phải trỏ về một dòng của sổ kết quả (mục 4.3), hoặc về một file bằng chứng có ghi tên.

---

## 1. Tầng 1: thước đo

### 1.1 Phễu dữ liệu
**Nguyên tắc xóa dòng.** Một dòng chỉ bị xóa vì một trong hai lý do:
- **Tiêu chí chất lượng:** y không tồn tại hoặc sai.
- **Tiêu chí phạm vi:** tin nằm ngoài câu hỏi nghiên cứu. Khi đó phải đo và nêu hướng lệch của mẫu.

Mọi vấn đề khác chỉ gắn cờ (1.7).

Kết quả của phễu: **`data/processed/df_scope_p1.parquet`, 51.511 tin** (nhà 22.860, đất 28.651; U1). So với `df_scope.parquet` cũ (50.537 tin): chung 50.389 tin, thêm 1.122, mất 148. File cũ chuyển vào `archive/w2_archive/` ở giai đoạn 2.

| Bước | Quy tắc | Tiêu chí | Căn cứ |
|---|---|---|---|
| 1 | Loại tin có tên bắt đầu bằng "cho thuê" | Chất lượng | Không còn tin ghi giá thuê lọt qua; đọc 15 tin dưới 1 tỷ có chữ thuê/tháng: không tin nào là tin thuê (T5/1c) |
| 2 | Giữ Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse; bỏ căn hộ chung cư | Phạm vi | Căn hộ có thang giá, đặc trưng và lớp ảnh khác. Đọc 10 tin nhóm nhà có chữ "căn hộ/CC": không tin nào là căn hộ (T4/7) |
| 3 | Giá > 0 và diện tích > 0 | Chất lượng | Không có y |
| 4 | Có đủ tên đường **và** tên phường | Phạm vi | Câu hỏi nghiên cứu cần biết đoạn đường. Tên đường không khôi phục được từ mô tả (đọc 20 ca, 5 đúng; T4/5b). Nhóm 5.271 tin có đường mà thiếu phường cũng loại, vì lợi ích thấp so với công sức |
| 5 | Giá/m² trong **[0,5; 1.500] triệu/m²**, chung cho mọi loại hình (thay cho p1–p99 theo loại hình) | Chất lượng | Mục 1.2 |
| 6 | Loại tin nhà **nghi mạnh ghi diện tích sàn** vào cột diện tích | Chất lượng | Mục 1.3 |
| 7 | Khử trùng lặp, quy tắc A | Chất lượng | Mục 1.4 |

### 1.2 Ngưỡng giá/m² (bước 5)
- **Mục đích của bộ lọc là bắt lỗi nhập**, không phải bỏ giá cực đoan thật. Giá thật dù cực đoan vẫn đúng, và y lấy log đã hạn chế ảnh hưởng của chúng.
- **Lỗi nhập phải loại**, vì chúng làm hỏng thước đo. Một tin lệch 1.000 lần có sai số ln(1.000) ≈ 6,9 trên thang log. Sai số trung vị của mô hình chỉ khoảng 0,15, nên khi bình phương, một tin như vậy nặng bằng khoảng 2.000 tin bình thường.
- **Không dùng phân vị (p1–p99) hay quy tắc IQR.** Hai cách này chỉ bắt giá trị hiếm về thống kê, không phân biệt được lỗi với giá thật.
  - p1–p99 cắt 2.014 tin. Đọc 40 tin bị cắt: 37 là giá thật.
  - Riêng Hòa Vang mất 23,9% số tin, các quận khác mất 0,1–2,1% (T4/6).
- **Cách chọn ngưỡng:** đọc mẫu theo khoảng giá, với luật đặt trước khi đọc: ngưỡng nằm ở chỗ mà ít nhất 80% tin đọc tay ngoài ngưỡng là lỗi nhập (T5/1).

  | Giá/m² (triệu) | Số tin | Lỗi nhập / 10 tin đọc |
  |---|---:|---:|
  | < 0,5 | 40 | 8 |
  | 0,5–1 | 23 | 2 |
  | 1–5 | 173 | 0 |
  | 600–800 | 22 | 2 |
  | 800–1.000 | 17 | 1 |
  | 1.000–1.500 | 18 | 6 |
  | > 1.500 | 28 | 9 |

  Ngưỡng mới chỉ cắt 68 tin.
- **Vùng giáp ngưỡng** [0,5; 1) và (1.000; 1.500] giữ lại và gắn cờ `gia_m2_bien`.
- **Bằng chứng cho báo cáo** (giai đoạn 1 xuất ra):
  - histogram ln(giá/m²) có vạch đánh dấu ba cách: p1/p99, hàng rào IQR, ngưỡng chọn;
  - bảng số tin bị cắt theo từng cách, kèm tỉ lệ giá thật trong mẫu đọc;
  - bảng mẫu đọc ở trên.

### 1.3 Diện tích sàn (bước 6)
- **Định nghĩa:** diện tích = con số người đăng điền vào cột diện tích. Chỉ can thiệp khi chắc chắn con số đó là diện tích sàn.
- **Nghi mạnh** (chỉ xét nhóm nhà) khi đủ cả hai điều kiện:
  - (a) cột diện tích bằng con số đứng sau nhãn sàn ("DT sàn", "diện tích sử dụng", "DTSD", "tổng diện tích sàn"), hoặc bằng số tầng × một con số m² khác trong mô tả (lệch ±5%);
  - (b) cột diện tích khác con số đứng sau nhãn đất ("DT đất", "công nhận", "sổ", "thổ cư").
- **Số đo trên tập cũ** (Q/C):
  - 136/22.514 tin nhà (0,60%); riêng Shophouse 66/872 (7,6%), chủ yếu tin dự án ghi "tổng DTSD".
  - Kiểm chéo: 3.849 tin có nhãn đất thì 95,7% có cột diện tích bằng số đất; 2.356 tin có nhãn sàn thì chỉ 90 tin có cột diện tích bằng số sàn.
  - Đọc 20 tin nghi mạnh: 2 báo nhầm.
- **Số đo thật trên `df_scope_p1`** (bước 6 chạy trước khử trùng lặp, U1): loại 202 tin, gồm Nhà 93/36.025 (0,26%), Biệt thự 17/2.729 (0,62%), Shophouse 92/1.515 (6,07%). Chạy trên tập cũ ra đúng 136 tin như mục Q/C.
- **Xử lý: loại.** Không sửa, không nội suy, vì:
  - ảnh hưởng nhỏ: bỏ 136 tin khi học, R² chỉ đổi +0,0024 [−0,0002; +0,0050] (3 seed, `floorarea_sensitivity.csv`);
  - sửa bằng code thì tốn công hơn lợi ích;
  - diện tích sử dụng / số tầng không ra diện tích đất (tầng lửng, tum, khoảng lùi).
- **Báo cáo phải nêu:** số tin bị loại theo loại hình; tỉ lệ báo nhầm ước từ mẫu đọc; Shophouse mất khoảng 7,6% và vì sao.
- **Không xử lý:** các trường hợp nhập nhằng như diện tích công nhận so với diện tích thực tế, hay diện tích sử dụng nhỏ hơn diện tích bán. Coi là nhiễu tự nhiên, gắn cờ `nhieu_so_m2` khi mô tả có ≥ 2 con số m² lệch nhau > 2% (khoảng 13,6% nhóm nhà).

### 1.4 Khử trùng lặp, quy tắc A (bước 7)
- **Định nghĩa:** hai tin trùng khi
  - cùng mô tả sau chuẩn hóa (NFC, chữ thường, ký tự không phải chữ/số thành khoảng trắng, giữ chữ số; chỉ so khi mô tả dài ≥ 50 ký tự; so khớp chuỗi y hệt), **hoặc**
  - cùng (đường, phường, giá, diện tích).

  Các nhóm được nối bắc cầu. Tên đường dạng số chỉ gộp khi mô tả giống nhau. Mỗi nhóm giữ **tin mới nhất**, nguyên một dòng. Đây là quy tắc của tuần 1, giữ nguyên.
- **Lưu bảng thành viên** `results/w2/dup_groups_p1.parquet`: mỗi tin gốc thuộc nhóm nào, và tin nào được giữ. Tầng 3 có thể dùng bảng này để bù ô trống từ tin cùng nhóm, hoặc dùng số lần đăng lại làm đặc trưng.
- **Đã xét và không chọn:**

  | Phương án | Còn lại (tập cũ) | Lý do không chọn |
  |---|---:|---|
  | B: thêm loại hình vào khóa | 51.768 | Tách cả cặp cùng tài sản: đọc 20 nhóm trộn loại, 15 cùng tài sản, 0 khác (T2/A3) |
  | C: không nối bắc cầu | 51.240 | Không sửa được lỗi chính (lô tiêu chuẩn); chỉ thêm 703 tin |
  | Chỉ khớp mô tả | 89.120 (tập mới, U1) | Tin đăng lại thường được viết lại mô tả (cả 20 nhóm trộn loại đã đọc đều có ít nhất 2 mô tả khác nhau, phần lớn là cùng tài sản), nên sẽ giữ lại nhiều bản của cùng một tài sản |
  | D: A + kiểm tra mâu thuẫn mặt tiền/số tầng | — | Cần thêm code và vòng đọc để hiệu chỉnh; lợi ích ước 1–2,5% số tin |
- **Giới hạn:** lô tiêu chuẩn trong khu quy hoạch (cùng đường, diện tích, giá) có thể bị gộp nhầm. Ước 1–2,5% tập cuối, mẫu đọc nhỏ (T5/3). Thiệt hại chủ yếu là mất bản lặp có cùng y.
- Vì cùng (đường, phường), các tin trùng theo khóa thuộc tính luôn nằm trong cùng đơn vị, nên không rò rỉ ở kịch bản chính.

### 1.5 Biến mục tiêu
y = ln(giá/m²), giá/m² tính bằng triệu đồng/m². Sau phễu, không sửa giá hay diện tích của tin nào.

### 1.6 Nhóm
- **Nhóm tài sản:** các tin nối với nhau qua khóa gần trùng. Tiêu đề chuẩn hóa = NFC, chữ thường, gộp khoảng trắng.
  - (i) cùng (tiêu đề, giá, diện tích, phường), khác đường;
  - (ii) cùng (tiêu đề, giá, diện tích), khác phường;
  - (iii) cùng (tiêu đề, diện tích, đơn vị), khác giá.
- **Nhóm đơn vị:** `unit_cv` (tên đường chuẩn hóa | phường), nối các đơn vị có tin cùng nhóm (i), hoặc (iv): cùng mô tả chuẩn hóa, cùng phường, khác đường.
  - (iv) bắt các cặp tên đường gõ sai (Phước Trường / Phước Tường; T5/2). Nhờ đó chúng luôn nằm chung fold.
  - Về sau nếu gộp tên đường gõ sai, chỉ đặc trưng vị trí đổi (tầng 3); fold đã lưu không đổi.
  - Thực tế trong `df_scope_p1`, (iv) không gộp thêm đơn vị nào: các cặp gõ sai có cùng mô tả đã bị bước 7 gộp từ trước (U5). Các đơn vị tách đôi vì gõ sai mà mô tả khác nhau vẫn còn; ghi vào giới hạn.
- Lưu `results/w2/groups_p1.parquet` (mỗi tin: nhóm tài sản, nhóm đơn vị).

### 1.7 Cờ
Cờ là một cột 0/1. Cờ không xóa và không sửa dữ liệu. Có hai loại:
- **Cờ đặc trưng** (lô góc, nhà cấp 4, có sổ, kiệt, tòa căn hộ…): là đầu vào của mô hình. Khai báo trong `features.py`.
- **Cờ chất lượng** (`gia_m2_bien`, `nhieu_so_m2`, `nghi_duong_rong`, `nghi_can_ho`, nhiều lô, tin dự án, giá trong mô tả lệch cột giá): **mặc định không là đầu vào.** Dùng để:
  - thử "bỏ tin có cờ khi học" ở tầng 3, đánh giá theo luật 2.2;
  - báo sai số riêng theo nhóm có cờ;
  - chọn tin ưu tiên gán nhãn tay.

### 1.8 Tập kiểm tra cuối (lockbox)
- Khoảng **15% số tin**, chọn theo nhóm đơn vị, seed 42. Như vậy tập này cũng là "đơn vị chưa thấy".
- **Phân tầng theo số tin trong từng phường:**
  - xáo các nhóm của phường;
  - thêm lần lượt từng nhóm khi tổng của phường còn dưới 15%;
  - nhóm nào làm tổng vượt 20% thì bỏ qua, xét nhóm kế tiếp.
  - Kết quả thật: 8.324 tin (16,2%), 909 nhóm đơn vị; tỉ lệ theo phường 8,3–19,8%; phần CV 43.187 tin (U6).
- **Tin được bảo vệ** (nhóm chứa chúng không được chọn): mẫu 150 tin gán nhãn; 40 tin holdout regex; mọi tin đã được đọc từng tin trong `results/w2/audit/` (các file đọc tay, mẫu in ra). Thực tế: 1.016 id, trong đó 475 id thuộc `df_scope_p1`, nằm ở 330 nhóm đơn vị (`protected_ids.csv`).
- Mẫu 150 tin còn 149 (r98166 bị loại ở bước 6); holdout còn 39/40 (r112659 bị gộp vào nhóm giữ r147300). Không thay tin khác.
- Lưu `W2/eval/lockbox_ids.csv`. Không xem dự đoán, sai số hay đọc tin của tập này.
- **Chấm một lần duy nhất ở cuối dự án:** chấm đồng thời v1, v3 và phiên bản cuối, với cấu hình đã ghi trong `decision_log.md` trước khi chấm.
- **Phần CV** = `df_scope_p1` trừ tập kiểm tra cuối. Mọi so sánh và quyết định chỉ dùng phần này.

### 1.9 Kịch bản và fold (trên phần CV)
| Kịch bản | Vai trò | Cách chia |
|---|---|---|
| **Đơn vị chưa thấy** (đường × phường) | **Chính** | 5 fold theo nhóm đơn vị. Mọi tin của một đơn vị nằm chung một fold, nên mô hình dự đoán một tin mà chưa thấy tin nào trên đoạn đường đó |
| Ngẫu nhiên | Phụ | 5 fold theo nhóm tài sản |
| Phường chưa thấy | Phụ | 5 fold theo 47 phường, không xáo trộn |
| Tin tương lai | Phụ | Học trên tin đến 31/12/2025, kiểm tra trên tin từ 01/01/2026 |

- **Vì sao kịch bản chính là đơn vị chưa thấy:**
  - Câu hỏi của dự án là OSM và ảnh có cho biết thêm về một vị trí mà mô hình chưa biết giá hay không.
  - Chia ngẫu nhiên thì mô hình chỉ cần nhớ giá trung bình của đoạn đường.
  - Chia theo phường chỉ có 47 nhóm, kết quả bất ổn: khoảng tin cậy của mốc cũ là [−0,22; 0,64].
- **Cách gán nhóm vào fold:** xáo thứ tự nhóm theo seed, rồi lần lượt đưa mỗi nhóm vào fold đang có ít tin nhất.
- Lần chia chính: seed 42. Thêm 4 lần chia phụ (seed 43–46), chỉ cho kịch bản chính, dùng cho luật 2.2(b).
- Lưu `results/w2/folds_p1.parquet`. **Không bao giờ tạo lại.**
- **Giới hạn chấp nhận:**
  - Phường chưa thấy: khoảng 68 tin có bản gần trùng ở phường khác.
  - Tin tương lai: tin đăng lại có giá mới là thông tin hợp lệ, vì khi dùng thật thì cũng đã thấy tin cũ.

### 1.10 Chỉ số
- **R²** của y, tính trên toàn bộ dự đoán ngoài fold (OOF) của kịch bản.
- **MdAPE:** trung vị của |giá/m² dự đoán − giá/m² thật| / giá/m² thật, tính bằng %.
- **ΔR² so theo cặp:** hai mô hình cùng fold, cùng seed, chỉ khác đúng một thành phần.
- **Khoảng tin cậy 95%:** bootstrap 1.000 lần, lấy phân vị. Đơn vị lấy mẫu lại:
  - phường chưa thấy: theo phường;
  - các kịch bản khác: theo nhóm đơn vị.
- Mức giá khu vực (quận, phường, đơn vị) tính chỉ từ tập học của từng fold.
- Báo riêng theo nhà / đất / shophouse, kèm n.

---

## 2. Tầng 2: thang phiên bản và luật

### 2.1 Thang phiên bản
Mỗi bậc thêm đúng một thứ so với bậc trước. Mọi bậc chạy trên phần CV của `df_scope_p1`. Danh sách cột khai báo trong `src/lib/features.py`.

| Bậc | Nội dung | Số cũ tương ứng |
|---|---|---|
| v0 | Hồi quy tuyến tính: ln diện tích × loại hình | M0 |
| v1 (baseline) | LightGBM: ln diện tích, nhà/đất, loại hình, mặt tiền/√diện tích, ln độ rộng đường, số tầng, phòng ngủ, phòng tắm (đều lấy từ cột gốc đã làm sạch), tháng đăng, mức giá khu vực (quận, phường, đơn vị) | M5 |
| v2 | v1 + giá trị regex khi cột gốc trống (hợp nhất theo 3.1) + cờ đặc trưng từ mô tả (gồm `co_toa_can_ho` mới) + hướng nhà | M6 |
| v3 | v2 + tọa độ đơn vị | Mốc + tọa độ |
| v4 | v3 + OSM, đưa thẳng vào mô hình | Mốc + OSM |
| v5 | v4 + Sentinel-2 (SSL4EO-S12, cửa sổ 2,24 km, PCA 32 chiều) | — |
| v6 | Bậc cuối được giữ + tinh chỉnh tham số | — |

- **Mốc so sánh cho OSM và ảnh là v3.** Tọa độ đơn vị cũng lấy từ OSM (vị trí đoạn đường). Theo số cũ, riêng tọa độ đã làm R² tăng 0,033, còn phần OSM thêm trên nền đó là 0,012. Ảnh so với v2 tăng 0,035, nhưng so với v3 chỉ tăng 0,002.
- **OSM đưa thẳng vào mô hình.** Cách hai bước theo phần dư (như paper) không cho OSM kết hợp với đặc điểm căn nhà, và kém hơn theo số cũ: 0,8214 so với 0,8418 ở đơn vị chưa thấy; 0,4368 so với 0,7776 ở phường chưa thấy. Cách hai bước chỉ báo như một dòng phụ để so với paper.
- **Dòng phụ khác** (không phải bậc): "bảng + tọa độ, không mức giá khu vực"; LLM, chỉ chạy nếu nhãn người cho thấy regex kém rõ rệt.
- Biến thể ảnh của v5 được chọn sau khi đã xem kết quả cũ. Phải ghi điều này trong báo cáo.
- **Danh sách đặc trưng theo code**, khác bảng 3.4.3 báo cáo tuần 1 (phải đính chính):
  - Mặt tiền/√diện tích không lấy log. Mô hình cây chỉ dùng thứ tự giá trị, nên kết quả như nhau.
  - Độ rộng đường để dạng số liên tục, ô trống khi thiếu.
  - Giữ cả phòng ngủ và phòng tắm.

### 2.2 Luật giữ/bỏ một bậc
**Viết cho báo cáo:** một thành phần mới chỉ được giữ khi
- (a) mức tăng R² chắc chắn lớn hơn 0: khoảng tin cậy 95% của ΔR², ở kịch bản chính, lần chia chính, không chứa 0;
- (b) mức tăng lặp lại được: ΔR² dương ở ít nhất 4/5 lần chia;
- (c) riêng thành phần tốn tiền hoặc tốn công lớn (LLM, ảnh, dữ liệu trả phí): mức tăng trung bình ≥ 0,005 mới đáng giữ.

Kịch bản phụ chỉ để báo cáo. Nếu một kịch bản phụ cho ΔR² có khoảng tin cậy nằm hẳn dưới 0 thì phải nêu, nhưng không tự động bỏ. Chỉ các bậc v1–v6 là phép thử chính thức; các phép thử ở tầng 3 chỉ để mô tả.

### 2.3 Tinh chỉnh tham số (v6)
- Chỉ trên phần CV, theo kịch bản chính, lần chia chính.
- Ngân sách cố định, ghi trước: số cấu hình và vùng tham số.
- Báo R² trước và sau khi tinh chỉnh. Con số sau tinh chỉnh là lạc quan; con số trung thực là điểm trên tập kiểm tra cuối.

### 2.4 Thay đổi sau khi đã có bậc cuối (thêm ngày 12/11/2026)
- Bậc cuối hiện tại: **v6** (v4 + tham số `v6_thu_24`; `results_summary.md` mục X1).
- Mọi thay đổi ở tầng 3 (đặc trưng mới, nguồn ảnh mới, mô hình mới) muốn đưa vào mô hình cuối phải **qua luật 2.2 khi so theo cặp với bậc cuối hiện tại**, trên cùng fold. Thành phần tốn tiền hoặc tốn công lớn (ảnh, LLM, dữ liệu mới) phải qua cả điều kiện (c).
- Trước khi chạy, mỗi thử nghiệm được ghi vào `decision_log.md`: thử gì, cấu hình nào, ngân sách bao nhiêu.
- Báo cáo nêu **tổng số phép thử đã làm**, để người đọc biết có bao nhiêu lần thử mới ra một kết quả dương.
- Phép thử mô tả (bỏ hoặc thêm một nhóm) không dùng để đổi mô hình cuối.

---

## 3. Tầng 3: làm sạch đặc trưng X (đổi được, chỉ cần chạy lại)

### 3.1 Hợp nhất nguồn
Lấy giá trị từ nguồn đầu tiên **qua được kiểm tra hợp lệ** (3.2), theo thứ tự: cột gốc → regex → (LLM nếu có). Không nguồn nào qua thì để trống.

### 3.2 Kiểm tra hợp lệ
- **Không thể có, coi là không hợp lệ:** chiều sâu = diện tích/mặt tiền < 3 m. Đọc 10 ca nguồn cột gốc: 9 sai rõ (T3/5).
- **Mất dấu phẩy:** cột gốc ≈ 10 × regex, và có bằng chứng (số regex có phần lẻ, hoặc mặt tiền gốc làm chiều sâu < 6 m) → dùng regex.
- **Độ rộng đường ≥ 20 m mà mô tả có kiệt/hẻm/ngõ:** chỉ gắn cờ `nghi_duong_rong`, cả hai nguồn. Đọc 20 ca cột gốc: 5 sai, dưới ngưỡng 14 đã đặt trước; regex sai khoảng 30% sau đính chính (T5/4).
- Khoảng hợp lệ đã có trong `step_tab_features.py`: giữ nguyên.

### 3.3 Regex
- **"m2" sau một con số** (x là số đứng trước "m2"; căn cứ là tỉ lệ khớp cột gốc ở T2/C):

  | Mẫu | Mặt tiền | Độ rộng đường |
  |---|---|---|
  | (a) số ≥ 10 + "m2" | x | trống |
  | (b) số có phần lẻ + "m2" | x | x |
  | (c) số nguyên một chữ số + "m2" | x,2 | x,2 |
  | (d) khác | trống | trống |
- **Số khoảng cách:** số đứng sau "cách", "tới", "đến" trong cùng mệnh đề (đến dấu câu gần nhất) không phải kích thước.
- **Cờ mới:** `co_toa_can_ho` (cả tòa nhà cho thuê theo phòng; T4/7).
- Mỗi quy tắc có test trong `src/lib/regex_extract.py`.

### 3.4 Kiểm tra độ chính xác regex
So với nhãn người, dung sai 0,1 m cho mét; số tầng và số phòng phải khớp đúng. Nhãn lấy từ mẫu 150 tin, gán mù 50 tin đầu.

---

## 4. Vận hành
1. **Git:** `git init`. Commit trước mỗi lần chạy chính thức. Dữ liệu lớn đưa vào `.gitignore`, chỉ lưu md5.
2. **`src/lib/features.py`:** khai báo cột của từng bậc. Mọi script đọc từ đây, không chép tay.
3. **Sổ kết quả `results/w2/registry.csv`:** chỉ ghi thêm. Cột: `run_id`, thời điểm, git commit, md5 của `df_scope_p1` / `groups_p1` / `folds_p1` / `tab_features` / bảng OSM / bảng ảnh, bậc, kịch bản, lần chia, seed, n, R², MdAPE, đường dẫn file OOF.
4. **Đọc OOF để tính ΔR²:** kiểm md5 hai lần chạy khớp nhau về `df_scope_p1` và `folds_p1`. Lệch thì dừng.
5. **Bộ nhớ đệm (ảnh, OSM):** khóa theo md5 của đầu vào (`unit_points.gpkg`).
6. **Script lỗi thời** (`step_c_d.py`, các script đọc `folds.parquet` cũ): chuyển vào `archive/w2_archive/`.
7. Mọi quyết định mới ghi vào `decision_log.md`, có trỏ tới mục tương ứng của file này.
8. Python: `C:\Users\ADMIN\miniconda3\python.exe`.

---

## 5. Giới hạn đã biết (ghi vào báo cáo)
- **Bước 4 làm lệch mẫu.** Nhóm thiếu tên đường (32.371 tin có phường) rẻ hơn tập giữ lại khoảng 16% với Nhà/Đất/Biệt thự, đắt hơn 39% với Shophouse. Hòa Vang rẻ hơn 30%, Ngũ Hành Sơn rẻ hơn 26% (T4/5d). Kết quả chỉ áp dụng cho tin có ghi tên đường.
- Lô tiêu chuẩn trong khu quy hoạch có thể bị gộp nhầm khi khử trùng lặp (ước 1–2,5%).
- Bước 6 có thể loại nhầm khoảng 10% số tin nghi (2/20 báo nhầm).
- Tên đường gõ sai tách một đường thành hai đơn vị; chưa đo quy mô.
- Ngưỡng tuyệt đối không bắt được lỗi giá nằm trong ngưỡng (ví dụ 1–2 triệu/m² ở đường đắt).
- Diện tích công nhận và diện tích thực tế có thể khác nhau; coi là nhiễu.
- Tin đăng lại với tiêu đề viết lại không được nối thành nhóm tài sản.
- Rò rỉ nhỏ qua liên kết (ii) khác phường: 23 tin có bản gần trùng giữa tập kiểm tra cuối và phần CV; 38 tin trải hai fold của kịch bản chính (U6, U7).
- Tập kiểm tra cuối không chứa 330 nhóm đơn vị có tin đã đọc tay khi rà soát, nên không hoàn toàn ngẫu nhiên.
- Ranh giới phường chưa đối chiếu nguồn chính thức; bảng quy đổi 56 → 47 lấy từ bài báo.
- Một số mô tả có dạng văn bản kiểu mẫu, có thể do máy sinh từ cột số.
- Chưa có nhãn người cho đặc trưng bóc từ mô tả.
- **Lỗi nhập giá nằm trong ngưỡng** [0,5; 1.500] triệu/m² còn sót: 18/30 tin bị đoán sai nặng nhất là lỗi nhập (nhãn LLM đọc). Lỗi nặng ước dưới 0,1% số tin. Bỏ 0,2% tin lệch trên 5 lần khỏi phép chấm thì R² của v6 lên 0,862 (cận trên, vì bỏ theo chính sai số). Không đổi kết luận của phép so theo cặp; MdAPE cùng chiều với R² ở mọi bậc.
- **Shophouse dự đoán kém** (R² 0,485, MdAPE 23,1% ở v6); 93% shophouse là tin dự án (giá đặt cọc, vốn ban đầu, giá quảng cáo), nên chưa tách được nguyên nhân. Cờ "tin dự án" để sau.
- Mô hình thiếu biến loại đất (thổ cư, nông nghiệp, cây lâu năm) và không phân biệt khách sạn lớn.
- v6 được chọn trên lần chia s42, nên R² 0,8410 hơi lạc quan; con số ít lạc quan hơn là ΔR² trung bình trên s43–s46 (+0,0058).
- Giá là giá rao, không phải giá giao dịch.
- Ảnh Sentinel-2 10 m thô hơn nhiều so với ảnh khoảng 0,3 m của paper.

## 6. Khi nào được nâng lên bản 2
Chỉ khi phát hiện lỗi làm sai số dòng, biến mục tiêu hoặc fold, và ảnh hưởng ước tính trên 1% số tin hoặc làm đổi kết luận của một bậc. Mỗi lần nâng phải ghi lý do và chạy lại toàn bộ.
---

## 7. Bổ sung ngày 14/11/2026 (quyết định của người dùng)

**Phạm vi áp dụng.** Chỉ áp dụng cho các phép chạy từ 14/11/2026. Mọi kết quả của tuần 2 (thang v0–v6, bảng luật, sổ kết quả) giữ nguyên và vẫn đọc theo các mục 1–2 ở trên. Đây là mục bổ sung, không nâng lên bản 2: số dòng, biến mục tiêu, fold đã lưu và cách tính R², MdAPE không đổi. Lý do và số liệu kiểm: `decision_log.md` mục 14/11/2026.

### 7.1 Chỉ dùng lần chia s42 (thay câu "thêm 4 lần chia phụ" ở 1.9 cho các phép so mới)
- Mọi phép so mới chỉ chạy trên lần chia chính `fold_don_vi_s42`. Không lặp trên s43–s46.
- Lý do: tuần 2 đo được R² của v6 dao động 0,838–0,842 và ΔR² của OSM dao động 0,011–0,014 qua 5 lần chia. Mức dao động này nhỏ hơn độ rộng khoảng tin cậy bootstrap ở s42, nên lặp 5 lần chia không thêm thông tin đáng với chi phí.
- Các cột `fold_don_vi_s43`–`s46` vẫn nằm trong `folds_p1.parquet`, không xóa, không tạo lại.

### 7.2 Luật giữ/bỏ từ 14/11/2026 (thay 2.2 cho các phép so mới)
Một thành phần mới chỉ được giữ khi
- (a) khoảng tin cậy 95% của ΔR², ở kịch bản chính, lần chia s42, không chứa 0;
- (c) riêng thành phần tốn tiền hoặc tốn công lớn (LLM, ảnh, dữ liệu mới): ΔR² ở s42 ≥ 0,005.

Điều kiện (b) của 2.2 (dương ở ít nhất 4/5 lần chia) bỏ. Mục 2.4 giữ nguyên, đọc với luật này.

### 7.3 Kịch bản mô tả (bổ sung 1.9)
Ba kịch bản dưới đây chỉ để mô tả. Chúng không dùng để giữ hay bỏ thành phần nào của mô hình cuối.

| Kịch bản | Cách chia |
|---|---|
| Thưa dần | Fold kiểm tra của s42 giữ nguyên; trong phần học chỉ giữ p% số nhóm tài sản |
| Khối không gian | 5 fold theo ô lưới vuông cạnh b km (UTM 49N); nhóm đơn vị và nhóm tài sản nằm gọn trong một fold |
| Quận chưa thấy | Mỗi quận một fold |

- Fold của hai kịch bản sau lưu ở file riêng `results/w2/folds_p1_khoi.parquet`. **Không sửa, không tạo lại `folds_p1.parquet`.**
- Chỉ dùng phần CV.

### 7.4 Chỉ số phụ cho khoảng dự đoán (bổ sung 1.10)
Không thay R² và MdAPE.
- **Độ phủ:** tỉ lệ tin có giá thật nằm trong khoảng dự đoán, so với mức cam kết (80%, 90%).
- **Độ rộng trung vị** của khoảng, tính bằng % giá.
- **Điểm Winkler** (độ rộng cộng mức phạt khi giá thật nằm ngoài khoảng; thấp hơn là tốt hơn). So hai biến thể theo cặp, bootstrap theo nhóm đơn vị.
- **MdAPE theo hạng tin cậy.**

### 7.5 Chấm tập kiểm tra cuối (bổ sung 1.8)
- Vẫn chỉ một lần mở, ở tuần 6.
- Ngoài v1, v3 và phiên bản cuối, lần chấm đó chấm thêm các mục của hướng A và B **đã ghi thành danh sách trong `decision_log.md` (mục 14/11/2026) và commit trước khi chạy A/B**. Không thêm mục nào vào danh sách sau khi A/B đã chạy.

### 7.6 Cờ chất lượng làm đầu vào của mô hình sai số (bổ sung 1.7)
- Cờ chất lượng vẫn không là đầu vào của mô hình giá.
- Mô hình độ lớn sai số (hướng B) được dùng cờ chất lượng, **trừ mọi cờ tính từ giá hoặc giá/m²**. Danh sách từng cờ kèm nguồn tính: `decision_log.md` mục 14/11/2026.

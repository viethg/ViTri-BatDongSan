# Dự đoán giá bất động sản Đà Nẵng từ đặc trưng nhà đất, ảnh vệ tinh và bản đồ OSM: báo cáo tuần 4

Báo cáo tuần 4 (⟦CHỜ: ngày nộp⟧) · Lê Việt Hoàng

<!--
BẢN KHUNG (tạo 22/11/2026; cập nhật lần 1 ngày 25/11/2026: thêm các mục 3.6, 3.9–3.12, điền ô, thêm chỗ đặt hình; cập nhật lần 2 ngày 26/11/2026: thêm 3.7 (7e → v8) và 3.8 (khai phá, phép gộp v9) từ results_summary.md#AD3–AD4 và experiments/khai_pha/BAO_CAO_KHAI_PHA.md, đánh số lại mục 3.9–3.13 và Bảng 15–23). Quy ước:
  ⟦CHỜ: …⟧  = chưa có số (phép chưa chạy xong, hoặc số trên tập kiểm tra cuối chưa mở).
  ⟦ĐIỀN: …⟧ = đã có số ở nguồn, chưa viết thành văn; hoặc phần người dùng tự viết.
  ⟦HÌNH: tên file⟧ = chỗ đặt hình; bản nháp ở figures/_nhap_w4/, ghi chú đọc hình ở figures/_nhap_w4/doc_hinh.md.
  Mọi số chép từ results_summary.md mục AC (ghi ở dòng "nguồn") và đã đối chiếu với csv/log ngày 25/11/2026; mục 3.7–3.8 chép từ mục AD3–AD4 và báo cáo khai phá, đối chiếu với results/w6/*.csv ngày 26/11/2026.
  Theo dõi: docs/w4/THEO_DOI_BAO_CAO_TUAN4.md và `python src/tools/theo_doi_bao_cao.py`.
  Xuất docx: pandoc docs/w4/BAO_CAO_TUAN4_KHUNG.md -o <tên>.docx (chú thích HTML tự mất).
-->

## 1. Tóm tắt tuần

<!-- nguồn: toàn bộ mục 3; viết SAU CÙNG (25/11/2026; cập nhật 26/11/2026 theo mục 3.7–3.8) -->

Tuần 4 trả lời câu hỏi còn mở của tuần 3: vị trí đóng góp bao nhiêu so với một mô hình chỉ có đặc trưng của chính bất động sản. Tuần này cũng thử nội dung mô tả, một nguồn thông tin khác nhau giữa các tin trong cùng đơn vị, rồi mở rộng sang căn hộ chung cư Đà Nẵng và nhà đất TP. HCM. Mọi số tính trên phần CV, lần chia s42; tập kiểm tra cuối chưa mở. Quy ước thang đo, khoảng tin cậy và phép thử giữ như tuần 3 (mục 3.1).

- **Thiết kế.** Có 87 phép thử tính từ tuần 3; báo cáo này trình bày 40 phép (31 của tuần 4 và 9 của 7e, phép gộp). Mọi phép đều ghi trước khi chạy. Một lỗi thiết kế ở phép đo 2c được sửa trước khi chốt kết luận (mục 3.1).
- **Tổng đóng góp của vị trí.** Mô hình không có vị trí (L0) đạt R² 0,445. Thêm cả năm dạng vị trí tăng R² thêm +0,389 ở kịch bản chính, +0,414 khi phường chưa thấy. Mỗi dạng đứng riêng (trừ vị trí đọc từ mô tả) đã lấy được 79–98% mức đó, nên các dạng gần như thay được cho nhau (mục 3.3).
- **Tin rao lệch giá.** Sai số của v6 không chứa tín hiệu "người bán tự sửa giá" nào rõ hơn một mô hình không biết gì. Kết luận âm tính theo quy tắc ghi trước (mục 3.4).
- **Văn bản mô tả → v7, v8.** Thêm 32 cột vector mô tả đã che con số vào v6 tăng R² +0,0059 [+0,0036; +0,0089], thành v7 (mục 3.5). Đọc toàn bộ từ vựng bằng TF-IDF và Ridge (7e) thêm +0,0179 [+0,0134; +0,0233] so với v7, MdAPE −0,61 điểm, tỉ lệ tin sai dưới 20% +2,2 điểm. 7e thành v8, mô hình cuối nhà đất: R² 0,8648, MdAPE 12,84%. Mức tăng giữ chiều ở cả 4 lần chia dự phòng, không do giá lọt qua chữ, không do học thuộc tin trùng, và không phải do tên đường (mục 3.7).
- **Tinh chỉnh và khai phá.** Bốn phép tinh chỉnh trên v7 (sửa OSM, lọc đặc trưng, ghép mô hình, giá láng giềng) đều không giữ (mục 3.6). Khai phá rộng 50 ý trên nền v7 (50 → 41 → 10 → 3): chỉ ba ý văn bản qua. Gộp cả ba vào v8 thêm +0,0028 [+0,0014; +0,0043], dưới ngưỡng 0,005, nên không giữ (mục 3.8).
- **Căn hộ chung cư.** Với dự án chưa có trong dữ liệu học, bậc cuối c3 (cột gốc + tọa độ dự án) đạt R² 0,198, MdAPE 18,6%. Khi dự án đã có trong dữ liệu học: R² 0,683, MdAPE 8,7%. Cái khó là mức giá riêng của từng dự án (mục 3.9).
- **TP. HCM.** Lặp thang của Đà Nẵng, không dùng dữ liệu ngoài: bậc cuối h7 đạt R² 0,800, MdAPE 16,5%. Vector mô tả giúp cả ở đây (+0,0146). Bỏ một phường khỏi dữ liệu học làm R² giảm chỉ khoảng 0,05–0,06, so với 0,43–0,50 ở Đà Nẵng (mục 3.10).
- **Tuần tới:** chấm tập kiểm tra cuối cho v8, c3, h7; đường cong độ thưa dữ liệu giá; Hà Nội nhà đất; báo cáo cuối (mục 6).

## 2. Thuật ngữ mới

Bảng 1 gồm các thuật ngữ xuất hiện lần đầu ở tuần 4. Thuật ngữ cũ (đơn vị, phần CV, phép quyết định, phép phân tích, KTC bootstrap, G*, các độ đo) xem Bảng 1 của báo cáo tuần 3.

| Thuật ngữ | Nghĩa | Chi tiết |
|----|----|----|
| Mô hình nội tại (L0) | LightGBM chỉ có đặc trưng của chính bất động sản: cột của v2, bỏ hai cờ vị trí đọc từ mô tả (gần biển, khu đô thị), không có mức giá khu vực. Cờ mặt tiền và cờ trong kiệt vẫn ở L0, vì là đặc điểm của chính lô đất | 3.3 |
| Dạng vị trí (K1–K6) | Mỗi dạng là một nhóm cột vị trí thêm vào L0: K1 mức giá khu vực, K2 tọa độ, K3 OSM, K4 ảnh, K6 vị trí đọc từ mô tả, K5 cả năm dạng (= v5) | 3.3 |
| Đóng góp khi đứng riêng | ΔR² = R²(L0 + một dạng) − R²(L0). Chưa phải đóng góp riêng phần, vì các dạng trùng thông tin với nhau | 3.3 |
| Mức trùng giữa các dạng | Tổng các mức đứng riêng (K1, K2, K3, K4, K6) trừ mức của K5. Chỉ để mô tả, không kiểm định | 3.3 |
| Nhóm tài sản, lần đầu, lần cuối | Nhóm các tin là bản đăng lại của cùng một bất động sản; lần đầu và lần cuối xếp theo ngày đăng | 3.4 |
| Đổi giá (Δ thô, Δ đã khử thời gian) | Δ thô = ln(giá/m²) lần cuối − lần đầu. Δ đã khử thời gian = Δ thô − τ, với τ là chênh giá trung bình giữa tháng của lần cuối và tháng của lần đầu | 3.4 |
| Mốc không biết gì (B0) | Dự đoán bằng giá trung bình theo tháng đăng, tính trên tập học của từng fold | 3.4 |
| P1, E2, dP1, dE2 | P1: tương quan hạng Spearman giữa sai số lần đầu r_f và Δ, trên các nhóm đổi giá. E2: tỉ lệ nhóm có giá đổi về phía dự đoán (dấu Δ ngược dấu r_f), trừ tỉ lệ kỳ vọng khi xáo trộn Δ giữa các nhóm. dP1, dE2: hiệu của v6 so với B0 | 3.4 |
| Che nhãn | Thay mọi con số, đơn vị tiền và diện tích trong mô tả bằng ký hiệu, để vector mô tả không mang sẵn giá hay diện tích (Phụ lục A) | 3.5 |
| Mô hình nhúng, vector mô tả | Mô hình ngôn ngữ đã học sẵn, biến một đoạn văn thành một vector; ở đây là `vietnamese-embedding` (PhoBERT-base, 768 chiều, tối đa 256 token) | 3.5 |
| Token | Đơn vị chữ mà mô hình nhúng đọc (một từ hoặc một phần của từ); văn bản dài hơn 256 token bị cắt | 3.5 |
| D-txt, A-txt | D-txt: phép quyết định, v6 + 32 cột PCA của vector mô tả. A-txt: phép phân tích, v2 + 32 cột đó | 3.5 |
| v7 | v6 + 32 cột PCA của vector mô tả đã che, cùng tham số v6. Mô hình cuối nhà đất Đà Nẵng cho đến khi có v8 | 3.5 |
| Độ bền theo lần chia | Chạy lại cùng phép so ở các lần chia s43–s46 (dự phòng). Chỉ là phép đo, không dùng để quyết định | 3.5 |
| Giá láng giềng (7d) | Trung bình ln(giá/m²) của tin học ở 10 đơn vị gần nhất, không tính đơn vị cùng nhóm | 3.6 |
| Ghép mô hình (7c) | Trung bình có trọng số của LightGBM, XGBoost và Ridge; trọng số học trong fold học | 3.6 |
| Tin chỉ biết phường | Tin có tên đường nhưng không định vị được tới đoạn đường, nên vị trí chỉ ở mức phường | 3.6 |
| TF-IDF | Biểu diễn văn bản bằng trọng số của từng cụm âm tiết: cụm càng hay gặp trong tin và càng hiếm trong toàn bộ tin thì trọng số càng lớn | 3.7 |
| Ridge, điểm Ridge | Ridge: hồi quy tuyến tính có phạt độ lớn hệ số. Điểm Ridge: dự đoán ln(giá/m²) của Ridge trên TF-IDF, dùng làm một cột đầu vào của LightGBM; tin học nhận điểm từ fold trong lồng nhau | 3.7 |
| Cột điều chế | 15 cột ghi trước từ phép đo phần dư của v7: độ sâu lô, diện tích sàn và 13 cờ cụm từ (hẻm xe hơi, nở hậu, lô góc, sổ riêng…) | 3.7 |
| 7e, 7e-txt, 7e-dc | 7e: phép quyết định, v7 + điểm Ridge + 15 cột điều chế. 7e-txt: chỉ thêm điểm Ridge. 7e-dc: chỉ thêm 15 cột điều chế | 3.7 |
| v8 | v7 + điểm Ridge + 15 cột điều chế, cùng tham số v6. Mô hình cuối nhà đất Đà Nẵng | 3.7 |
| Gần trùng, tin mẫu | Gần trùng: tin kiểm tra có tin học với cos vector văn bản đã che ≥ 0,97 và diện tích lệch ≤ 1%. Tin mẫu: văn bản đã che (≥ 50 ký tự) trùng nguyên văn một tin học ở đơn vị khác | 3.7 |
| Phép giả | Chạy lại đúng đường ống nhưng xáo văn bản giữa các tin; mức tăng phải gần 0, nếu không thì mức tăng đến từ cách dựng đường ống | 3.7 |
| Mức giá theo tên đường | Mức giá phường cộng hiệu ứng của tên đường gộp qua mọi phường, co về mức phường, tính lồng trong fold | 3.7 |
| Khai phá rộng | Thử nhanh nhiều ý trong một lượt với luật lọc ghi trước; là khám phá, không tính vào số phép thử | 3.8 |
| KTC Holm | KTC nới rộng để tính đến việc so nhiều ý cùng lúc (hiệu chỉnh Holm), tránh chọn nhầm ý chỉ thắng do may | 3.8 |
| v9 | v8 + ba ý khai phá được đề xuất (T06, T07, T08); không giữ | 3.8 |
| Dự án, đơn vị chung cư | Dự án: tên dự án chung cư sau khi chuẩn hóa và đối chiếu. Đơn vị chung cư = dự án; tin không gán được dự án thì đơn vị = (đường × phường) như nhà đất | 3.9 |
| Luật khử trùng lặp B′, C | B′: nối hai tin khi cùng tiêu đề, giá, diện tích; hoặc cùng mô tả (giữ chữ số) và diện tích lệch dưới 1 m². C: B′ thêm "cùng dự án, cùng giá, cùng diện tích". Chung cư dùng luật C | 3.9 |
| Kịch bản dự án chưa thấy | Fold gom theo nhóm dự án: mọi tin của một dự án nằm cùng một fold, nên dự án ở phần kiểm tra chưa có trong dữ liệu học | 3.9 |
| Nguồn tọa độ (a), (b) | (a) tọa độ cấp đường/phường như nhà đất; (b) tọa độ dự án tìm tự động: tên dự án có trong OSM (bậc 1), giao lộ nhắc trong tin (bậc 2), không có thì giữ (a) (bậc 3) | 3.9 |
| Thang h0–h7 | Các bậc mô hình của TP. HCM, tương ứng v0–v7 của Đà Nẵng nhưng không có tọa độ, OSM, ảnh. h2p: h2 với tham số của v6. h7: h2p + vector mô tả | 3.10 |
| MdPE | Sai số % có dấu trung vị: trung vị của (dự đoán − giá rao)/giá rao. Dương là đoán cao hơn giá rao | 3.11 |
| Tỉ lệ < 10%, < 20% (PPE10, PPE20) | Phần trăm số tin có sai số % tuyệt đối dưới 10% (hoặc 20%) | 3.7, 3.11 |
| Rà soát độc lập | Một phiên đọc lại toàn bộ mã, số và câu chữ trước khi mở tập kiểm tra cuối, xếp lỗi theo ba loại: [A] đổi kết luận, [B] đổi số, [C] câu chữ hoặc kiểm thêm | 3.12 |

Bảng 1. Thuật ngữ mới của tuần 4.

## 3. Phương pháp và kết quả chi tiết

Mục 3 đi theo thứ tự công việc của tuần:

- thiết kế và quy ước (3.1);
- mức sẵn sàng dữ liệu cho các hướng mở rộng (3.2);
- nhà đất Đà Nẵng: tổng đóng góp của vị trí (3.3), sai số của v6 và việc đổi giá (3.4), vector mô tả và v7 (3.5), các tinh chỉnh thêm trên v7 (3.6), từ vựng của văn bản và v8 (3.7), khai phá rộng và phép gộp (3.8);
- căn hộ chung cư Đà Nẵng (3.9);
- nhà đất TP. HCM (3.10);
- chỉ số sai số ngoài R² cho cả ba thị trường (3.11);
- rà soát độc lập trước khi mở tập kiểm tra cuối (3.12);
- tổng hợp các phép thử và bậc cuối (3.13).

Mỗi mục trình bày mục đích, cách làm, kết quả, ý nghĩa và giới hạn.

### 3.1. Thiết kế và quy ước của tuần 4

<!-- nguồn: docs/w4/SPEC_TUAN4.md (Quy ước chung); results/CHI_MUC_PHEP_THU.md (Tuần 4, Tuần 6); results_summary.md#AC14, AD4 (số phép thử); decision_log.md điểm 205–355 -->

**Mục đích.** Giữ cho số của tuần 4 so được trực tiếp với tuần 2–3, và giữ kỷ luật "ghi trước khi chạy" khi số phép thử tăng.

**Cách làm.** Giữ nguyên quy ước của tuần 3 (báo cáo tuần 3, mục 3.1): chỉ phần CV (43.187 tin nhà đất), lần chia s42, R² và ΔR² trên thang log, KTC bootstrap 1.000 lần theo nhóm đơn vị, ghi trước khi chạy. Các điểm mới:

- **Số phép thử:** 87 tính từ tuần 3:
  - tuần 3: 12;
  - tuần 4: 31, gồm 2a (12 phép phân tích), 2b (2), chung cư c1–c6 (6) và d1–d3 (3), TP. HCM (4), 7a–7d (4);
  - sau rà soát độc lập: 7e (3), mức giá theo tên đường (2), phép gộp v9 (4), trình bày ở mục 3.7–3.8; đường cong độ thưa dữ liệu giá (35 phép phân tích), chưa trình bày trong báo cáo này (mục 6).
  - Không đếm tuần 2 và thế hệ 2 (người dùng quyết, decision_log điểm 338). Các phép đo (2c, đính chính, chẩn đoán, chỉ số sai số, độ bền, tin chỉ biết phường, kiểm trung thực và học thuộc của 7e) và khai phá rộng (mục 3.8) không tính.
- **Phép đo 2c có mốc "không biết gì" (B0).** Sai số lần đầu r_f và đổi giá Δ cùng chứa giá lần đầu, với dấu ngược nhau. Chỉ riêng nhiễu của giá lần đầu đã đủ tạo tương quan âm (hồi quy về trung bình), kể cả với mô hình không biết gì. Vì vậy mọi chỉ số đều tính cả cho B0, và chỉ kết luận khi v6 khác B0 rõ ràng.
- **Sửa lỗi thiết kế trước khi chốt.** Bản đầu của 2c khử thời gian bằng chênh dự đoán của chính v6, nên phép so nghiêng sẵn về phía v6. Bản sửa khử thời gian bằng bảng trung bình theo tháng, như nhau cho cả ba mô hình (decision_log điểm 219–220). Đây là sửa lỗi, không phải đổi quy tắc sau khi xem số.
- **Cổng kiểm trước khi chạy:**
  - 2b: bốn cổng che nhãn (a)–(d), trong đó cổng (d) là đọc tay 50 tin và người dùng đọc lại 10 tin (Phụ lục A);
  - chung cư và TP. HCM: tập kiểm tra cuối dựng và khóa trước mọi mô hình; mẫu đọc tay cho luật khử trùng lặp và luật gán dự án.

| Mã | Câu hỏi | Loại | Nền so sánh | Trạng thái | Mục |
|----|----|----|----|----|----|
| Việc 1 | Dữ liệu cho chung cư, Hà Nội, TP. HCM có đủ không | Đo | — | Đã chạy | 3.2 |
| Đính chính | Kịch bản tin tương lai có lạc quan do bản sao không | Đo | — | Đã chạy | 4 |
| 2a (12 phép) | Mỗi dạng vị trí thêm bao nhiêu vào mô hình nội tại | PT | L0 | Đã chạy | 3.3 |
| 2c | Sai số của v6 có khớp với việc người bán đổi giá không | Đo | B0, v1 | Đã chạy, đã chốt | 3.4 |
| 2b: D-txt | Vector mô tả thêm gì vào v6 | QĐ | v6 | Đã chạy: giữ, là v7 | 3.5 |
| 2b: A-txt | Vector mô tả thêm gì vào v2 | PT | v2 | Đã chạy | 3.5 |
| 2b: phân rã, che/chưa che, độ bền | Văn bản giảm phần sai số nào; con số có lọt qua bước che không; mức tăng có phụ thuộc lần chia không | Đo | v6 | Đã chạy | 3.5 |
| 7a, 7b, 7c, 7d | Sửa OSM; lọc đặc trưng; ghép mô hình; giá láng giềng | 4 QĐ | v7 | Đã chạy: không giữ | 3.6 |
| Tin chỉ biết phường | Bao nhiêu tin có thể định vị tốt hơn, v7 sai thêm bao nhiêu ở các tin này | Đo | — | Đã chạy | 3.6 |
| 7e; 7e-txt, 7e-dc | Điểm Ridge trên TF-IDF và 15 cột điều chế thêm gì vào v7 | 1 QĐ, 2 PT | v7 | Đã chạy: giữ, là v8 | 3.7 |
| 7e: kiểm trung thực, học thuộc, độ bền | Giá có lọt qua chữ không; mức tăng có do tin trùng không; có phụ thuộc lần chia không | Đo | v7 | Đã chạy | 3.7 |
| Mức giá theo tên đường | Mức tăng của 7e có phải là mức giá theo tên đường không | 2 PT | v7, v8 | Đã chạy: không phân biệt được với 0 | 3.7 |
| Khai phá rộng | 50 ý rẻ trên nền v7 | Khám phá | v7 | Đã chạy: 3 ý đề xuất | 3.8 |
| v9 = v8 + T06 + T07 + T08; v8 + từng ý | Ba ý khai phá thêm gì vào v8 | 1 QĐ, 3 PT | v8 | Đã chạy: không giữ | 3.8 |
| Chung cư c1–c6 | Regex, mức giá khu vực, tọa độ, OSM, ảnh, tham số v6 | 5 QĐ, 1 PT | bậc trước | Đã chạy: c3 giữ | 3.9 |
| Chung cư d1–d3 | Tọa độ dự án có tốt hơn vị trí cấp đường/phường không | 2 QĐ, 1 PT | nguồn (a) | Đã chạy: không phân biệt được | 3.9 |
| Chung cư: chẩn đoán | Vì sao c0 kém mốc trung bình | Đo | mốc trung bình | Đã chạy | 3.9 |
| TP. HCM h2, h2p, h7; h2 − h1 ở phường chưa thấy | Lặp thang Đà Nẵng không dùng dữ liệu ngoài | 3 QĐ, 1 PT | bậc trước | Đã chạy: giữ cả ba | 3.10 |
| Sai số ngoài R² | MAE, RMSE, MdAPE, MdPE theo nhóm giá cho v6, v7, h2p, h7, c3 | Đo | — | Đã chạy | 3.11 |
| Rà soát độc lập | Có lỗi nào trước khi mở tập kiểm tra cuối không | Đo | — | Đã xong | 3.12 |

Bảng 2. Các phép thử và phép đo trong báo cáo này (QĐ: phép quyết định; PT: phép phân tích; Đo: phép đo, không tính vào số phép thử; khám phá cũng không tính).

### 3.2. Mức sẵn sàng dữ liệu cho các hướng mở rộng

<!-- nguồn: results_summary.md#AC1; results/w4/do_san_sang.json; results/w4/log_do_san_sang.txt -->

**Mục đích.** Trước khi mở rộng phạm vi (chung cư, thành phố khác), đo xem dữ liệu còn bao nhiêu tin sau cùng phễu lọc và định vị được đến đâu.

**Cách làm.** Chạy lại phễu nhà đất cho chung cư Đà Nẵng, Hà Nội và TP. HCM. Với chung cư, bước 4 nới thành "có tên đường hoặc tên dự án". Đối chiếu tên dự án chung cư với OSM.

**Kết quả** (chép từ AC1):

- Chung cư Đà Nẵng: 7.468 tin sau khử trùng lặp; 10.116 nếu nới bước 4. 84,0% số tin có tên dự án (73 dự án); 44 dự án có từ 10 tin trở lên, chứa 98,5% số tin có tên dự án.
- Khớp tên dự án với OSM: đúng tên 16,2%; khớp lỏng có vẻ đúng thêm 11,6% (mới đọc tên, chưa kiểm trên bản đồ).
- Sau khử trùng lặp: Hà Nội 268.868 tin nhà đất, 75.099 tin chung cư; TP. HCM 306.313 và 45.576.
- Bản đăng trùng nằm ở 2 fold: 19 nhóm (38 tin) ở kịch bản chính; 259 nhóm ở kịch bản tin tương lai (mục 4).

**Ý nghĩa.** Chung cư Đà Nẵng làm trước, vì dùng lại được toàn bộ đường ống và dữ liệu vị trí của Đà Nẵng. Tên dự án là "đơn vị" tự nhiên của chung cư, nhưng OSM chỉ khớp đúng tên cho khoảng 16% số tin, nên cần cách tìm tọa độ dự án riêng (mục 3.9). TP. HCM và Hà Nội đủ lớn để lặp lại thang nhà đất mà không cần dữ liệu ngoài; TP. HCM làm ở tuần này (mục 3.10), Hà Nội để tuần sau (mục 6).

**Giới hạn.** Số tin ở đây là phép đếm sơ bộ. Phễu chính thức của chung cư và TP. HCM (mục 3.9, 3.10) dùng luật khử trùng lặp riêng nên số khác.

### 3.3. Tổng đóng góp của thông tin vị trí (2a)

<!-- nguồn: results_summary.md#AC4; results/w4/w4_2a.csv; results/w4/log_w4_2a.txt; decision_log.md điểm 212–214 -->

**Mục đích.** Tuần 3 chưa đo được tổng đóng góp của vị trí, vì mức giá khu vực đi vào ngay từ v1, cùng bước với đặc trưng nội tại (báo cáo tuần 3, mục 3.3). Mục này dựng một mô hình không có thông tin vị trí nào (L0) rồi thêm riêng từng dạng.

**Cách làm.**

- L0 gồm 22 cột: cột của v2, bỏ hai cờ vị trí đọc từ mô tả, không có mức giá khu vực.
- Thêm riêng từng dạng: K1 mức giá khu vực, K2 tọa độ, K3 53 cột OSM, K4 55 cột ảnh, K6 hai cờ vị trí đọc từ mô tả; K5 là cả năm dạng (dùng lại dự đoán của v5).
- Tham số cố định của tuần 2. Hai kịch bản: đơn vị chưa thấy (s42) và phường chưa thấy; ở kịch bản phường chưa thấy, bootstrap rút theo phường.
- 6 phép × 2 kịch bản = 12 phép phân tích. Quy tắc đọc (ghi trước): KTC nằm hẳn trên 0 là "có đóng góp khi đứng riêng"; KTC chứa 0 là "không phân biệt được với 0"; KTC nằm hẳn dưới 0 là "làm kém".

**Kết quả.** L0 đạt R² 0,4452 ở kịch bản chính và 0,3875 ở kịch bản phường chưa thấy.

| Dạng vị trí thêm vào L0 | Đơn vị chưa thấy (s42) | Tỉ lệ so với K5 | Phường chưa thấy | Tỉ lệ so với K5 |
|---|---|---|---|---|
| K1 mức giá khu vực | +0,3434 [+0,3220; +0,3652] | 88% | −0,0526 [−0,2945; +0,2577] | — |
| K2 tọa độ | +0,3766 [+0,3570; +0,3980] | 97% | +0,3450 [+0,2563; +0,4283] | 83% |
| K3 OSM | +0,3834 [+0,3602; +0,4071] | 98% | +0,3978 [+0,3190; +0,4723] | 96% |
| K4 ảnh (55 cột) | +0,3727 [+0,3527; +0,3944] | 96% | +0,3282 [+0,1836; +0,4268] | 79% |
| K6 vị trí đọc từ mô tả | +0,0576 [+0,0475; +0,0671] | 15% | +0,0641 [+0,0340; +0,0896] | 15% |
| K5 cả năm dạng (= v5) | +0,3894 [+0,3684; +0,4118] | 100% | +0,4137 [+0,3577; +0,4821] | 100% |

Bảng 3. ΔR² (thang log) so với L0 [KTC 95%], tham số cố định của tuần 2. Theo quy tắc, 11/12 phép "có đóng góp khi đứng riêng"; riêng K1 ở kịch bản phường chưa thấy "không phân biệt được với 0". Cùng chiều trên thang giá gốc: ΔMAE của K5 là −16,8 triệu/m² (kịch bản chính) và −16,5 triệu/m² (phường chưa thấy).

- Đứng riêng, K2, K3, K4 lấy được 79–98% mức tăng của K5 ở cả hai kịch bản; K1 lấy được 88% ở kịch bản chính. Mức trùng: 1,144 ở kịch bản chính, 0,669 ở kịch bản phường chưa thấy.
- Ở kịch bản phường chưa thấy, mức giá khu vực (chỉ còn cấp quận) không phân biệt được với 0; OSM đứng riêng lấy được 96% của K5.

⟦HÌNH: fig_w4_2a_thang_vi_tri.png⟧

Hình 1. Mức tăng R² so với L0 của từng dạng vị trí, hai kịch bản cạnh nhau; vạch là KTC 95%.

**Ý nghĩa.**

1. Vị trí giải thích thêm khoảng 0,39 R² trên nền 0,445 của đặc trưng nội tại; tức gần một nửa phương sai của ln(giá/m²) đến từ vị trí.
2. Các dạng gần như thay được cho nhau: dạng nào vào trước cũng lấy gần hết phần của vị trí. Vì vậy ở thang v1–v6 (tuần 2–3), tọa độ, OSM và ảnh "trông" đóng góp ít chỉ vì mức giá khu vực đã vào trước từ v1.
3. Khi chưa có giá của khu vực xung quanh (phường chưa thấy), OSM, tọa độ và ảnh thay được cho mức giá khu vực. Kết quả này khớp với Hình 3 và mục 3.3 của tuần 3.

**Giới hạn.** "Đứng riêng" chưa phải đóng góp riêng phần (không tách kiểu Shapley). Kịch bản phường chưa thấy chỉ có 47 phường nên KTC rộng. Tham số chưa tinh chỉnh cho từng mô hình.

### 3.4. Sai số của v6 và việc người bán đổi giá (2c)

<!-- nguồn: results_summary.md#AC3; results/w4/w4_2c_chi_so.csv; results/w4/w4_2c_do_nhay.csv; results/w4/log_w4_2c.txt; decision_log.md điểm 205–210, 219–220, 228, 336 -->

**Mục đích.** Khoảng 77% sai số của v6 nằm giữa các tin trong cùng đơn vị (báo cáo tuần 3, mục 3.4). Một giả thuyết là một phần sai số đó là tin rao lệch giá mà người bán tự sửa ở lần đăng sau. Mục này kiểm giả thuyết trên các tài sản được đăng lại với giá khác.

**Cách làm.**

- Nhóm tài sản có ít nhất 2 tin trong phần CV: 768 nhóm đổi giá (249 giảm, 519 tăng), 497 nhóm không đổi.
- Kiểm tay 30 nhóm đổi giá trước khi tính: 28 cùng tài sản, 1 khác tài sản, 1 không rõ (ngưỡng dừng là 6).
- Sai số lần đầu r_f của ba mô hình: v6, v1 và mốc B0. Cần B0 vì r_f và Δ cùng chứa giá lần đầu với dấu ngược nhau, nên tương quan âm xuất hiện cả khi mô hình không biết gì (mục 3.1).
- Khử thời gian bằng τ lấy từ bảng trung bình theo tháng, như nhau cho cả ba mô hình. Bản đầu dùng chênh dự đoán của v6 (Δ = r6 lần cuối − r6 lần đầu), nên nghiêng sẵn về phía v6; đã sửa trước khi chốt (điểm 219–220).
- Chỉ số và quy tắc kết luận ghi trước (điểm 208):
  - P1: Spearman(r_f, Δ) trên nhóm đổi giá; E2: tỉ lệ nhóm có giá đổi về phía dự đoán, trừ tỉ lệ kỳ vọng khi xáo trộn;
  - dP1, dE2: hiệu của v6 so với B0; P3 = P1(v6) − P1(v1);
  - quy tắc: KTC của dP1 nằm dưới 0 **và** KTC của dE2 nằm trên 0 thì kết luận "sai số của v6 chứa phần rao lệch giá mà người bán tự sửa, rõ hơn mô hình không biết gì"; không đạt thì "chưa thấy v6 khác mô hình không biết gì".

**Kết quả.**

| Chỉ số (Δ đã khử thời gian) | v6 | v1 | B0 |
|---|---|---|---|
| P1 Spearman(r_f, Δ) | −0,177 [−0,247; −0,104] | −0,087 [−0,159; −0,014] | −0,069 [−0,153; +0,007] |
| E2 = P2 − E0 | +0,068 [+0,033; +0,102] | +0,018 [−0,020; +0,057] | +0,025 [−0,009; +0,061] |

| Hiệu | Δ đã khử thời gian | Δ thô |
|---|---|---|
| dP1 = P1(v6) − P1(B0) | −0,108 [−0,188; −0,021] | −0,099 [−0,175; −0,022] |
| dE2 = E2(v6) − E2(B0) | +0,042 [−0,002; +0,083] | +0,006 [−0,031; +0,042] |
| P3 = P1(v6) − P1(v1) | −0,090 [−0,148; −0,034] | −0,101 [−0,157; −0,043] |

Bảng 4. Chỉ số 2c cho ba mô hình (trên) và hiệu so với mốc (dưới), KTC 95% bootstrap theo nhóm đơn vị; 768 nhóm đổi giá.

- Theo quy tắc ghi trước: "chưa thấy v6 khác mô hình không biết gì" (KTC của dP1 nằm dưới 0, nhưng KTC của dE2 chứa 0).
- Độ nhạy:
  - ĐN1 (bỏ |Δ thô| > ln 2, 764 nhóm) và ĐN3 (hai lần đăng cách ≥ 14 ngày, 580 nhóm) giữ chiều: dP1 −0,098 và −0,088; dE2 +0,039 và +0,035, KTC của dE2 đều chứa 0.
  - ĐN2 (sai số trừ trung bình đơn vị, 756 nhóm) đảo dấu: dP1 +0,056 [−0,009; +0,118]. P1 của B0 là −0,267, mạnh hơn v6 (−0,212).

**Ý nghĩa.** Kết luận âm tính, người dùng đã chốt ngày 22/11 (điểm 228). Độ nhạy 2 đo **lệch so với trung bình đơn vị**: với đại lượng này, mô hình không biết gì làm ngang hoặc hơn v6, nên không suy ra được người bán tự sửa giá theo mức nào (cách đọc sửa theo rà soát độc lập, điểm 336). Không dùng 2c làm bằng chứng rằng sai số còn lại của v6 là do người bán rao lệch.

**Giới hạn.** Mẫu chỉ gồm tài sản được đăng lại; hai lần đăng cách nhau ngắn (trung vị 16 ngày); không phân biệt được rao lệch thật với lỗi nhập giá; nhóm đổi giá gần như chỉ nối qua khóa tiêu đề, diện tích, đơn vị.

### 3.5. Thông tin trong mô tả: vector văn bản và v7 (2b)

<!-- nguồn: results_summary.md#AC5, AC6, AC7, AC15; results/w4/w4_2b.csv, w4_2b_phan_ra.csv, w4_2b_phan_ra_hieu.csv, w4_2b_do_che.csv, do_ben_d_txt.csv; results/w4/log_w4_2b_nhung_che.txt; decision_log.md điểm 215–225, 255–256, 281, 336–337 -->

**Mục đích.** Đặc trưng cấp đơn vị (tọa độ, OSM, ảnh) chỉ còn tranh phần nhỏ sai số giữa các đơn vị (trần khoảng 0,036, báo cáo tuần 3, mục 3.4). Phần lớn sai số nằm trong đơn vị, nên cần thông tin khác nhau giữa các tin. Mô tả là nguồn như vậy rẻ nhất: regex mới đọc được vài con số, còn mô tả nói thêm về tình trạng nhà, vị trí trong kiệt, pháp lý…

**Cách làm.**

1. **Chọn mô hình nhúng:** `vietnamese-embedding` (PhoBERT-base, 768 chiều, 256 token, chạy trên CPU). Luật ghi trước: đổi sang `bge-m3` nếu quá 20% số tin bị cắt. Chạy thử 500 tin: 6,6% bị cắt; toàn phần CV (43.187 văn bản): 6,5%, nên giữ.
2. **Che nhãn:** thay mọi token có chữ số, mọi đơn vị tiền và diện tích, và số viết bằng chữ quanh các đơn vị đó (Phụ lục A). Cổng kiểm: (a), (b) bằng 0; (c) lần đầu tìm ra một chỗ lộ ("sáu mươi ba mét"), đã mở rộng luật, còn 0; (d) LLM đọc 50 tin, 0 tin lộ; người dùng đọc lại 10 tin và xác nhận sạch.
3. **Giảm chiều:** PCA 32 thành phần, khớp trong từng fold, chỉ trên tin học; giữ 64,1–64,2% phương sai.
4. **Phép thử:** D-txt, quy tắc giữ là KTC nằm trên 0 và ΔR² ≥ 0,005; qua thì gọi là v7, dùng cho tập kiểm tra cuối, không tinh chỉnh lại. A-txt so với v2.
5. **Phép đo kèm:**
   - phân rã sai số giữa/trong đơn vị của v7 so với v6 (như Hình 4 tuần 3);
   - mức giá và diện tích còn lọt qua bước che: ridge trên 5.000 tin, vector đã che so với vector chưa che;
   - độ bền: D-txt − v6 ở bốn lần chia dự phòng s43–s46, cùng cấu hình (theo rà soát độc lập, mục 3.12).

**Kết quả.**

| Phép | Loại | R² nền → mới | ΔR² [KTC 95%] | MdAPE nền → mới | ΔMAE (triệu/m²) | Kết luận theo quy tắc |
|---|---|---|---|---|---|---|
| D-txt = v6 + 32 PCA văn bản | QĐ | 0,8410 → 0,8469 | +0,0059 [+0,0036; +0,0089] | 13,38% → 13,45% | −0,27 | **giữ: là v7** |
| A-txt = v2 + 32 PCA văn bản | PT | 0,7908 → 0,8041 | +0,0133 [+0,0100; +0,0170] | 17,16% → 16,90% | −0,78 | có đóng góp |

Bảng 5. Vector mô tả thêm vào v6 và v2 (phần CV, s42).

- D-txt qua quy tắc giữ, nên v7 = v6 + 32 cột PCA văn bản đã che, cùng tham số v6. Người dùng chấp nhận v7 là mô hình cuối nhà đất sau khi xem phép đo che/chưa che (24/11, điểm 281); sau đó v8 thay v7 (mục 3.7).
- ΔR² vượt ngưỡng 0,005 không nhiều: đầu dưới KTC là 0,0036. MdAPE nhích lên 0,07 điểm % trong khi MAE giảm, tức phần cải thiện nằm ở các tin sai số lớn (mục 3.11).

| Thành phần (thang 1 − R²) | v6 | v7 | v7 − v6 (KTC theo cặp) |
|---|---|---|---|
| Giữa đơn vị (= trần cấp đơn vị) | 0,0360 [0,0292; 0,0440] | 0,0328 [0,0272; 0,0392] | −0,0032 [−0,0060; −0,0012] |
| Trong đơn vị | 0,1230 [0,1112; 0,1351] | 0,1203 [0,1089; 0,1320] | −0,0027 [−0,0038; −0,0016] |
| Tỉ lệ phần giữa | 22,7% [19,1; 26,3] | 21,4% [18,3; 24,9] | −1,2 điểm % [−2,3; −0,3] |
| 1 − R² | 0,1590 | 0,1531 | −0,0059 [−0,0092; −0,0035] |

Bảng 6. Phân rã sai số còn lại của v6 và v7 thành phần giữa và trong đơn vị (định nghĩa G* như tuần 3).

- Phần giảm 0,0059 chia gần đều: 54% ở phần giữa đơn vị, 46% ở phần trong đơn vị; KTC của cả hai đều không chứa 0.
- **Che/chưa che** (R² ngoài fold của ridge trên 5.000 tin): dự đoán ln(diện tích) 0,4459 → 0,3495; ln(giá) 0,5611 → 0,4951; ln(giá/m²) 0,5184 → 0,5111. Che làm giảm rõ thông tin về diện tích và tổng giá, nhưng gần như không đổi thông tin về giá/m².
- **Độ bền:** ΔR² của v7 − v6 là +0,0059 (s42), +0,0057 (s43), +0,0063 (s44), +0,0064 (s45), +0,0051 (s46); trung bình s43–s46 +0,0059. KTC nằm trên 0 và ΔR² ≥ 0,005 ở cả 4 lần chia dự phòng.

⟦HÌNH: fig_w4_2b_v7.png⟧

Hình 2. (a) Phần sai số còn lại (1 − R²) của v6 và v7, tách phần giữa và trong đơn vị; nhãn % là tỉ lệ phần giữa. (b) Mức tăng R² của v7 so với v6 ở 5 lần chia, đường đứt là ngưỡng giữ 0,005; vạch là KTC 95%.

**Ý nghĩa.** Vector mô tả là đặc trưng đầu tiên vượt được trần của đặc trưng cấp đơn vị: nó giảm cả phần sai số trong đơn vị, phần mà tọa độ, OSM và ảnh không với tới. Tín hiệu giá/m² trong vector đến chủ yếu từ phần chữ (vị trí, loại hình, mô tả nhà), không từ con số: che con số làm vector mất nhiều thông tin về diện tích và tổng giá, nhưng gần như không mất thông tin về giá/m². Mức tăng nhỏ nhưng ổn định qua các lần chia.

**Giới hạn.**

- Văn bản dài hơn 256 token bị cắt (6,5%).
- Phép đo che/chưa che không chứng minh 0 rò rỉ; nó chỉ cho thấy con số không phải nguồn chính của tín hiệu. Vector đã che vẫn đoán được ln(diện tích) với R² 0,35, vì mô tả loại căn và quy mô gắn với diện tích; diện tích vốn đã là đầu vào của v6.
- 19 nhóm tài sản (38 tin) nằm ở 2 fold. Tin gần trùng theo vector (mục 3.12) chiếm 0,67% phần CV; bỏ ra, v7 − v6 không đổi.
- Tập kiểm tra cuối chưa được nhúng; nhúng ở bước chấm (mục 6).

### 3.6. Các tinh chỉnh thêm trên v7 (7a–7d) và tin chỉ biết phường

<!-- nguồn: results_summary.md#AC12, AC14; results/w4/w4_7a.csv, w4_7b.csv, w4_7c.csv, w4_7d.csv, w4_7d_phan_ra.csv, tin_muc_phuong.csv; results/w4/log_w4_7a.txt, log_w4_7a_osm.txt, log_tin_muc_phuong.txt; docs/w4/SPEC_NHA_DAT_7ABC.md; docs/w4/SPEC_7D_VI_TRI.md; decision_log.md điểm 310–333 -->

**Mục đích.** Sau khi có v7, thử bốn cách rẻ nhất còn lại để cải thiện mô hình cuối nhà đất trên cùng dữ liệu: sửa định nghĩa OSM, bỏ bớt đặc trưng, ghép mô hình, và thêm giá của khu vực lân cận. Đồng thời đo xem định vị tốt hơn giúp được bao nhiêu tin.

**Cách làm.**

- 7a: sửa OSM theo Phụ lục A của báo cáo tuần 3 (tách chợ/siêu thị khỏi cửa hàng tiện lợi; khử trùng lặp đối tượng; tổng tiện ích chỉ tính 10 nhóm), và gộp cách viết hướng nhà (13 → 9 giá trị).
- 7b: lọc đặc trưng trong fold học (bỏ cột gần như hằng, cột có |Spearman| ≥ 0,95 với cột khác, cột có gain < 0,1%): 115 → 90–95 cột.
- 7c: ghép LightGBM + XGBoost + Ridge, trọng số học trong fold học.
- 7d: thêm trung bình ln(giá/m²) của tin học ở 10 đơn vị gần nhất (không tính đơn vị cùng nhóm), kèm khoảng cách trung bình.
- Cả bốn là phép quyết định, nền v7, cùng quy tắc giữ như D-txt.
- Tin chỉ biết phường (phép đo): phân loại nguyên nhân không định vị được, đếm số tin có thể cứu, và so MdAPE của v7.

**Kết quả.**

| Phép (QĐ) | R² | ΔR² so với v7 [KTC 95%] | MdAPE | Kết luận |
|---|---|---|---|---|
| nền v7 | 0,8469 | — | 13,45% | — |
| 7a: OSM sửa định nghĩa + gộp hướng nhà | 0,8462 | −0,0007 [−0,0016; +0,0001] | 13,52% | không giữ |
| 7b: lọc đặc trưng | 0,8439 | −0,0029 [−0,0061; −0,0010] | 13,57% | làm kém |
| 7c: ghép ba mô hình (trọng số khoảng 0,5 / 0,5 / 0) | 0,8470 | +0,0001 [−0,0007; +0,0007] | 13,42% | không giữ |
| 7d: giá láng giềng | 0,8476 | +0,0008 [−0,0016; +0,0035] | 13,49% | không giữ |

Bảng 7. Bốn phép tinh chỉnh trên v7 (phần CV, s42).

- Không phép nào qua quy tắc giữ; v7 giữ nguyên sau bốn phép này. v8 đến từ 7e (mục 3.7).
- 7a đã kiểm: cột cũ tính lại khớp bản đã lưu (lệch 0). Kiểm bằng mắt 6 đơn vị: ở An Thượng, nhóm "chợ/siêu thị" cũ đếm 56–57 đối tượng, gần như toàn là cửa hàng tiện lợi; nhóm mới cho 0 chợ và 2–3 siêu thị. Lần chạy đầu có lỗi code (bỏ nhầm 2 cột khoảng cách tới chợ); sửa và chạy lại đúng spec, hai lần cùng kết luận.
- 7d: phần sai số giữa đơn vị gần như không đổi (0,0328 → 0,0325); MAE −0,03, RMSE −0,32 triệu/m², KTC đều chứa 0.
- **Tin chỉ biết phường:** 6.185 tin phần CV (14,3%).
  - Đường cùng tên trong OSM nằm xa phường: 300 m – 1 km 1.352 tin; 1 – 3 km 1.598; > 3 km 734.
  - Tên gần khớp: 1.986 tin, trong đó 1.454 lệch chữ số (khớp nhầm). OSM không có đường: 479 tin.
  - Ước cứu được khoảng 1.884 tin (4,4% phần CV), tất cả cần kiểm tay.
  - v7 sai nhiều hơn ở các tin này: MdAPE 17,2% so với 12,9% ở tin biết đường (hiệu +4,3 điểm [+2,3; +6,3]).

⟦HÌNH: fig_w4_7a_kiem_osm.png⟧ (tùy chọn: hình kiểm bằng mắt 6 đơn vị của 7a; có thể đưa vào phụ lục)

**Ý nghĩa.** Ba cách tinh chỉnh trên cùng dữ liệu đổi R² không quá 0,003, và giá láng giềng không thêm gì: v7 đã gần trần của hướng "sắp xếp lại thông tin đang có" trên cùng bộ đặc trưng. Mức tăng tiếp theo đến từ việc đọc kỹ hơn chính văn bản (mục 3.7). Sửa OSM cho đúng nghĩa không thêm thông tin dự báo, vì tọa độ, mức giá khu vực và văn bản đã mang phần lớn thông tin vị trí. Định vị tốt hơn có thể giúp 14% tin chỉ biết phường, nhưng phần cứu được nhỏ (khoảng 4% phần CV) và phải kiểm tay; lợi ích trên toàn bộ ước tối đa khoảng 0,2 điểm MdAPE.

**Giới hạn.** 7a không làm khoảng cách tới viền vùng và vùng nhiều mảnh (multipolygon), vì cần tải thêm dữ liệu OSM. 7c: XGBoost chỉ giảm MSE trong fold khoảng 0,5%, không thấy ở phần kiểm tra. Ước lượng số tin cứu được chưa kiểm tay.

### 3.7. Từ vựng của văn bản đã che: TF-IDF và Ridge (7e)

<!-- nguồn: results_summary.md#AD3 (và AD1 cho phép đo phần dư); docs/w6/SPEC_7E.md bản 2; results/w6/7e.csv, 7e_alpha.csv, 7e_phan_ra.csv, 7e_phan_ra_hieu.csv, 7e_cum_tu.csv, 7e_hoc_thuoc.csv, 7e_kiem_quet.csv, 7e_kiem_bo_gia.csv, 7e_kiem_gia.csv, 7e_te_duong.csv, 7e_te_duong_phan_ra_hieu.csv, 7e_ben.csv, gop_phan_ra.csv (KTC phần trong của v8); results/w6/log_7e*.txt; decision_log.md điểm 342–353 -->

**Mục đích.** v7 chỉ dùng văn bản qua 32 thành phần PCA của vector câu. Phép đo phần dư của v7 cho thấy từng cụm từ riêng lẻ tương quan rất yếu với phần dư trong đơn vị (mọi |ρ| ≤ 0,045; decision_log điểm 343). 7e hỏi: dùng toàn bộ từ vựng một cách có giám sát, cộng 15 đặc trưng điều chế, có thêm được ít nhất 0,005 R² so với v7 không?

**Cách làm.**

- **Văn bản:** văn bản đã che của 2b (43.187 tin, Phụ lục A). Trước khi chạy đã kiểm: trong văn bản chỉ có hai thẻ `<số>` và `<đv>`.
- **Điểm Ridge:** TF-IDF trên cụm 1–3 âm tiết liền nhau (cụm xuất hiện ở ít nhất 20 tin và không quá 50% số tin, tối đa 50.000 cụm), rồi Ridge (alpha 3) dự đoán ln(giá/m²). Kết quả là một cột "điểm Ridge". Cấu hình cố định trước, không tinh chỉnh.
- **Chống rò rỉ:** với tin kiểm tra, từ vựng, trọng số IDF và Ridge chỉ khớp trên tin học của fold ngoài. Với tin học, điểm lấy từ 5 fold trong lồng nhau theo nhóm đơn vị, nên không tin nào nhận điểm từ mô hình đã học chính nó.
- **15 cột điều chế** (danh sách ghi trước từ phép đo phần dư, không lọc):
  - độ sâu lô (diện tích/mặt tiền) và diện tích sàn (diện tích × số tầng);
  - 13 cờ cụm từ: hẻm xe hơi, nở hậu, tóp hậu, lô góc, sổ riêng, chính chủ, bán gấp, nhà nát/đất trống, kinh doanh, view, pháp lý chưa hoàn chỉnh, thang máy, dòng tiền.
- **Phép so** (tham số v6, s42, bootstrap theo cặp 1.000 lần theo nhóm đơn vị):
  - 7e = v7 + điểm Ridge + 15 cột (QĐ);
  - 7e-txt = v7 + điểm Ridge (PT);
  - 7e-dc = v7 + 15 cột (PT).
- **Quy tắc giữ:** như D-txt (KTC nằm trên 0 và ΔR² ≥ 0,005); qua thì 7e là v8.
- **Chặn ghi trước:** ΔR² vượt +0,02 thì dừng, kiểm rò rỉ trước khi áp quy tắc.
- **Ước đoán ghi trước:** ΔR² từ +0,002 đến +0,006; MdAPE đổi dưới 0,2 điểm.

**Kết quả.**

| Phép | Loại | R² | ΔR² so với v7 [KTC 95%] | ΔMdAPE (điểm %) | ΔMAE (triệu/m²) | ΔPPE10 (điểm %) | ΔPPE20 (điểm %) | Kết luận |
|---|---|---|---|---|---|---|---|---|
| nền v7 | — | 0,8469 | — | (MdAPE 13,45%) | (MAE 21,24) | (PPE10 39,1%) | (PPE20 66,2%) | — |
| **7e** | QĐ | 0,8648 | **+0,0179 [+0,0134; +0,0233]** | −0,61 [−0,82; −0,42] | −1,41 [−1,82; −1,03] | +1,60 [+1,05; +2,13] | +2,24 [+1,65; +2,78] | **giữ → v8** |
| 7e-txt | PT | 0,8642 | +0,0173 [+0,0130; +0,0225] | −0,60 [−0,80; −0,40] | −1,32 [−1,71; −0,96] | +1,42 [+0,86; +1,98] | +1,99 [+1,44; +2,54] | có đóng góp |
| 7e-dc | PT | 0,8474 | +0,0005 [−0,0004; +0,0014] | −0,08 [−0,20; +0,03] | −0,08 [−0,15; +0,01] | +0,19 [−0,10; +0,48] | +0,29 [+0,02; +0,57] | không phân biệt được với 0 |

Bảng 8. 7e và hai phần của nó so với v7 (phần CV, s42). Mọi hiệu kèm KTC 95% theo cặp.

- 7e qua quy tắc giữ và vượt cả mức 0,01, nên **v8 = v7 + điểm Ridge + 15 cột điều chế**, cùng tham số v6. v8 đạt R² 0,8648, MdAPE 12,84%, MAE 19,83 triệu/m², PPE20 68,5%.
- Gần như toàn bộ mức tăng đến từ điểm Ridge. 15 cột điều chế không phân biệt được với 0; phần trùng giữa hai phần ((7e-txt + 7e-dc) − 7e) là −0,0001.
- Riêng điểm Ridge đạt R² ngoài fold 0,735 (alpha 3). Độ nhạy alpha, chỉ mô tả: alpha 1 cho 0,736, alpha 10 cho 0,707.
- Mức tăng lớn hơn hẳn ước đoán ghi trước. Điểm ước lượng (+0,0179) dưới ngưỡng chặn 0,02, nhưng đầu trên KTC (+0,0233) vượt ngưỡng. Vì vậy các phép kiểm ở Bảng 10 chạy trước khi chấp nhận v8.

| Thành phần (thang 1 − R²) | v7 | v8 (7e) | v8 − v7 [KTC theo cặp] |
|---|---|---|---|
| Giữa đơn vị | 0,0328 [0,0272; 0,0392] | 0,0209 [0,0179; 0,0244] | −0,0119 [−0,0161; −0,0084] |
| Trong đơn vị | 0,1203 [0,1089; 0,1320] | 0,1142 [0,1037; 0,1251] | −0,0060 [−0,0081; −0,0040] |
| Tỉ lệ phần giữa | 21,4% [18,3; 24,9] | 15,5% [13,3; 17,8] | — |
| 1 − R² | 0,1531 | 0,1352 | −0,0179 [−0,0233; −0,0134] |

Bảng 9. Phân rã sai số còn lại của v7 và v8 (G* như Bảng 6).

- Cả hai phần đều giảm. Phần giữa đơn vị giảm 0,0119 (36% của 0,0328), gấp khoảng 2 lần phần trong đơn vị (0,0060).
- **Cụm từ có hệ số lớn** (Ridge khớp một lần trên toàn phần CV, chỉ để đọc):
  - không cụm nào chứa chữ số hay đơn vị giá, diện tích; cụm có `<số>` chỉ là số đã che đứng cạnh chữ ("`<số>` tầng");
  - phần lớn là địa danh: phía tăng giá có biển, Hoàng Sa, Hồ Nghinh, Nguyễn Văn Linh, Phạm Văn Đồng, Hải Châu, Sơn Trà; phía giảm giá có Hòa Vang, Hòa Tiến, Hòa Bắc, thôn, xã, quốc lộ, khu công nghiệp;
  - còn lại là đặc điểm tài sản: tầng, mặt tiền, góc, kinh doanh, khách sạn (tăng); vườn, kiệt, trọ, đất ở (giảm).

| Phép kiểm | Loại | n tin | ΔR² [KTC 95%] | Quy tắc ghi trước | Kết quả |
|---|---|---|---|---|---|
| 7e − v7, toàn bộ (để so) | QĐ | 43.187 | +0,0179 [+0,0134; +0,0233] | — | — |
| 7e − v7, bỏ tin có bản gần trùng ở tin học | Đo | 42.898 | +0,0178 [+0,0133; +0,0235] | còn ≥ 0,01 thì loại khả năng học thuộc | loại; 289 tin gần trùng chỉ chiếm 1,3% phần giảm SSE |
| 7e − v7, bỏ tin mẫu | Đo | 43.181 | +0,0179 [+0,0134; +0,0235] | như trên | loại; 6 tin mẫu chiếm 0,1% |
| 7e-txt − v7, học lại sau khi bỏ mọi cụm từ có thể chứa giá | Đo | 43.187 | +0,0172 [+0,0128; +0,0226] | thấp hơn 7e-txt (+0,0173) không quá 0,003 | không thấy rò rỉ giá |
| Phép giả: xáo văn bản giữa các tin, cùng đường ống 7e-txt | Đo | 43.187 | +0,0004 [−0,0001; +0,0010] | \|ΔR²\| ≤ 0,002 | đạt |

Bảng 10. Kiểm trung thực và kiểm học thuộc của 7e. Hai dòng "bỏ tin" chấm lại dự đoán ngoài fold đã lưu, không học lại. Gần trùng: có tin học với cos vector văn bản đã che ≥ 0,97 và diện tích lệch ≤ 1%. Tin mẫu: văn bản đã che (≥ 50 ký tự) trùng nguyên văn một tin học ở đơn vị khác.

- **Quét giá lọt qua chữ** (toàn bộ 49.598 cụm của từ vựng):
  - không cụm nào chứa tỷ, tỉ, triệu, tr, nghìn, ngàn; "củ" có 1 cụm;
  - cụm có "giá" nặng nhất là lời quảng cáo không kèm độ lớn ("giá chỉ", "giá siêu", "giá cực tốt"), vì con số đã che;
  - tổng cộng 2.339 cụm bị đánh dấu, chiếm 4,1% tổng |hệ số|. Các cụm này bị bỏ ở dòng thứ tư của Bảng 10.

**Mức giá theo tên đường.**

| Phép | Loại | n tin | ΔR² [KTC 95%] | Δ phần giữa [KTC] | Δ phần trong [KTC] | Kết luận |
|---|---|---|---|---|---|---|
| 7e − v7, tin có tên đường đã xuất hiện ở tin học (ở phường khác) | Đo | 32.112 | +0,0210 [+0,0156; +0,0282] | — | — | 91,7% phần giảm SSE |
| 7e − v7, tin có tên đường chưa xuất hiện | Đo | 11.075 | +0,0076 [+0,0041; +0,0119] | — | — | 8,3% phần giảm SSE |
| (a) v7 + mức giá theo tên đường − v7 | PT | 43.187 | +0,0012 [−0,0002; +0,0027] | −0,0017 [−0,0032; −0,0004] | +0,0005 [−0,0000; +0,0009] | không phân biệt được với 0 |
| (b) v8 + mức giá theo tên đường − v8 | PT | 43.187 | +0,0005 [−0,0001; +0,0012] | −0,0008 [−0,0013; −0,0002] | +0,0002 [−0,0002; +0,0006] | không phân biệt được với 0 |

Bảng 11. Mức tăng của 7e theo tên đường (phép đo) và hai phép phân tích dùng trực tiếp mức giá theo tên đường. Mức giá theo tên đường = mức giá phường cộng hiệu ứng của tên đường gộp qua mọi phường, co về mức phường, tính lồng 5 fold trong theo nhóm đơn vị; tin chỉ biết phường để trống.

- **Đính chính cách đọc.** Hai dòng đầu của Bảng 11 lúc đầu được đọc là "phần lớn mức tăng của điểm Ridge là mức giá theo tên đường, xuyên qua ranh phường". Cách đọc này không đứng được:
  - việc 92% phần giảm SSE nằm ở nhóm có tên đường đã xuất hiện chỉ là tương quan, vì nhóm này chiếm 74% số tin, phần lớn ở khu trung tâm và ven biển;
  - dựng trực tiếp mức giá theo tên đường chỉ lấy lại khoảng **7%** mức tăng của 7e-txt (+0,0012 so với +0,0173);
  - thêm cột này vào v8 gần như không thêm gì, tức văn bản đã chứa phần nhỏ đó.
- Như vậy mức tăng của 7e **không phải do tên đường**. Văn bản mang thông tin khác: tên khu, gần biển, mô tả tài sản. Nhóm tên đường chưa xuất hiện vẫn tăng +0,0076, KTC nằm trên 0.

| Lần chia | R² v7 → v8 | ΔR² [KTC 95%] | ΔMdAPE (điểm %) |
|---|---|---|---|
| s42 (phép chính) | 0,8469 → 0,8648 | +0,0179 [+0,0134; +0,0233] | −0,61 |
| s43 | 0,8441 → 0,8627 | +0,0186 [+0,0146; +0,0231] | −0,68 |
| s44 | 0,8444 → 0,8647 | +0,0203 [+0,0158; +0,0258] | −0,78 |
| s45 | 0,8451 → 0,8617 | +0,0166 [+0,0130; +0,0207] | −0,66 |
| s46 | 0,8468 → 0,8627 | +0,0159 [+0,0126; +0,0195] | −0,69 |

Bảng 12. Độ bền của 7e − v7 (phép đo, v7 chạy lại ở từng lần chia). Kết quả giữ nguyên chiều ở 4 cách chia fold khác.

- Trung bình s43–s46 là +0,0179 (nhỏ nhất +0,0159). KTC nằm trên 0 và ΔR² ≥ 0,005 ở cả 4 lần chia dự phòng.

**Ý nghĩa.**

1. Đọc toàn bộ từ vựng có giám sát lấy được nhiều hơn hẳn vector câu: +0,0179 so với +0,0059 của v7 − v6. 7e cải thiện cả tin điển hình (MdAPE −0,61 điểm, PPE20 +2,2 điểm), trong khi v7 chủ yếu giảm sai số lớn (mục 3.11).
2. Phần lớn mức tăng là thông tin vị trí đọc từ chữ: phần sai số giữa đơn vị giảm 36%. Ở kịch bản đơn vị chưa thấy, mô tả nói được điều mà mức giá khu vực, tọa độ và OSM chưa bắt được (tên khu, gần biển, đặc điểm lô). Thông tin này hợp lệ, vì mô tả có trước giá.
3. Các phép kiểm không thấy giá lọt qua chữ, không thấy học thuộc bản trùng, và loại cách đọc "mức giá theo tên đường".
4. v8 thay v7 làm mô hình cuối nhà đất. Tập kiểm tra cuối vẫn đóng.

**Giới hạn.**

- alpha, ngưỡng tần suất cụm và số cụm tối đa không tinh chỉnh, nên kết quả có thể thấp hơn mức tốt nhất.
- Điểm Ridge của tin học đến từ mô hình học trên 4/5 tin học; điểm của tin kiểm tra đến từ mô hình học trên toàn bộ tin học. Đây là cách làm chuẩn của xếp chồng mô hình, nhưng hai loại điểm không hoàn toàn cùng phân phối.
- Các phép kiểm chỉ loại được những kiểu rò rỉ đã nêu, không chứng minh 0 rò rỉ. Văn bản đã che vẫn còn chữ chỉ quy mô ("biệt thự", "lô góc").
- Phần chấm v8 trên tập kiểm tra cuối chưa viết vào script chấm.

### 3.8. Khai phá rộng trên nền v7 và phép gộp vào v8

<!-- nguồn: experiments/khai_pha/BAO_CAO_KHAI_PHA.md; experiments/khai_pha/KHO_Y_TUONG.md; results_summary.md#AD4; results/w6/gop.csv, gop_phan_ra.csv, gop_phan_ra_hieu.csv, gop_kiem.csv, log_gop.txt; decision_log.md điểm 354–355 -->

**Mục đích.** Thử nhanh nhiều ý rẻ trong một lượt để tìm ý đáng đưa vào phép quyết định, thay vì viết spec cho từng ý. Khai phá chạy song song với 7e, trên nền v7. Đây là khám phá: không tính vào số phép thử, không ghi vào sổ kết quả; ý được đề xuất phải qua một phép quyết định ghi trước mới thành bậc mới.

**Cách làm.**

- **Kho ý:** 50 ý thuộc bốn nhóm: văn bản đã che (T), đặc trưng từ cột có sẵn (F), mô hình (M), nhiễu nhãn và mẫu học (N). Mỗi ý ghi trước phần sai số nhắm tới (giữa hay trong đơn vị) và cách kiểm cơ chế. Lọc thô còn 41 ý.
- **Hiệu chuẩn cấu hình rẻ** (400 cây, tốc độ học 0,05): v7 − v6 đạt +0,0052, nằm trong khoảng ghi trước [+0,003; +0,009], đúng dấu ở cả ba phép mốc. Hai phép giả đo sàn nhiễu.
- **Sàng lọc** (cấu hình rẻ, s42): qua khi ΔR² ≥ +0,001 và dương ở ít nhất 3/5 fold; lấy tối đa 15 ý.
- **Đủ chuẩn** (tham số v6, s42, bootstrap 1.000 lần theo nhóm đơn vị, KTC hiệu chỉnh Holm cho nhiều phép so; s43–s46 chỉ tính điểm). Đề xuất giữ khi:
  - KTC Holm nằm trên 0;
  - ΔR² ≥ 0,005 nếu ý tốn kém (mô hình văn bản lồng, nhiều mô hình cho mỗi dự đoán);
  - dương ở cả 4 lần chia s43–s46.
- **Phép gộp** (decision_log điểm 354, ghi trước khi chạy):
  - v9 = v8 + ba ý được đề xuất, so với v8 (QĐ), cùng quy tắc giữ;
  - ba PT: v8 + từng ý, so với v8.
  - Code của ba ý chuyển nguyên văn từ mã khai phá. Kiểm: v7 + từng ý lệch 0 so với dự đoán của khai phá; v8 lệch 0 so với dự đoán của 7e.

**Kết quả.** Số ý qua từng bước: 50 (kho) → 41 (sau lọc thô, đều chạy sàng lọc) → 10 (qua sàng lọc, chạy đủ chuẩn) → 3 (đề xuất giữ).

| Ý (nhóm) | ΔR² so với v7 [KTC 95%] | KTC Holm > 0 | Dương ở s43–s46 | Đề xuất |
|---|---|---|---|---|
| T08 TF-IDF tiêu đề + Ridge (T) | +0,0116 [+0,0079; +0,0161] | có | 4/4 | **giữ** |
| T06 TF-IDF → SVD 64 chiều (T) | +0,0077 [+0,0056; +0,0098] | có | 4/4 | **giữ** |
| T07 TF-IDF + Ridge, mục tiêu phần dư trong đơn vị (T) | +0,0076 [+0,0055; +0,0102] | có | 4/4 | **giữ** |
| T04 Điểm Ridge trên vector câu 768 chiều (T) | +0,0047 [+0,0025; +0,0070] | có | 4/4 | bỏ: tốn kém, < 0,005 |
| T05 Như T04, mục tiêu phần dư trong đơn vị (T) | +0,0026 [+0,0014; +0,0038] | có | 4/4 | bỏ: tốn kém, < 0,005 |
| F06 Thành phần đơn vị và vị trí tương đối (F) | +0,0019 [+0,0001; +0,0039] | không | 4/4 | bỏ |
| F07 Độ rộng đường cấp đơn vị (F) | +0,0010 [−0,0011; +0,0029] | không | 3/4 | bỏ |
| M05 Trung bình 5 hạt giống (M) | +0,0009 [+0,0005; +0,0013] | có | 4/4 | bỏ: tốn kém, < 0,005 |
| N07 Bỏ tin mẫu quảng cáo khỏi phần học (N) | +0,0009 [+0,0002; +0,0016] | có | 0/4 | bỏ |
| F13 Số trường thiếu và nguồn giá trị (F) | +0,0005 [−0,0002; +0,0012] | không | 3/4 | bỏ |

Bảng 13. Mười ý đủ chuẩn của khai phá, trên nền v7 (phần CV, s42; R² v7 0,8469). F06, F07, N07 tính thống kê của cột không có giá trên mọi tin phần CV, kể cả tin kiểm tra của fold; không cột nào dùng giá.

- Cả 3 ý được đề xuất đều đọc văn bản qua TF-IDF. Không ý nào ngoài nhóm văn bản qua được.
- Kiểm cơ chế: T07 khớp (giảm phần trong đơn vị −0,0075 trên tổng −0,0076). T08 và T06 không khớp với phần ghi trước là "nhắm phần trong đơn vị"; T08 giảm chủ yếu phần giữa (−0,0086).

| Phép | Loại | R² | ΔR² so với v8 [KTC 95%] | ΔMdAPE (điểm %) | ΔMAE (triệu/m²) | Δ phần giữa [KTC] | Δ phần trong [KTC] | Kết luận |
|---|---|---|---|---|---|---|---|---|
| **v9 = v8 + T06 + T07 + T08** | QĐ | 0,8648 → 0,8677 | +0,0028 [+0,0014; +0,0043] | −0,08 [−0,19; +0,05] | −0,28 [−0,44; −0,13] | −0,0003 [−0,0012; +0,0006] | −0,0026 [−0,0036; −0,0016] | **không giữ** (< 0,005) |
| v8 + T06 | PT | 0,8665 | +0,0017 [+0,0008; +0,0026] | −0,04 [−0,14; +0,08] | −0,12 [−0,21; −0,03] | −0,0007 [−0,0013; −0,0002] | −0,0010 [−0,0016; −0,0003] | có đóng góp |
| v8 + T07 | PT | 0,8653 | +0,0005 [−0,0005; +0,0015] | −0,03 [−0,13; +0,08] | −0,02 [−0,13; +0,11] | +0,0010 [+0,0004; +0,0017] | −0,0015 [−0,0023; −0,0008] | không phân biệt được với 0 |
| v8 + T08 | PT | 0,8656 | +0,0008 [−0,0001; +0,0018] | +0,01 [−0,08; +0,12] | −0,09 [−0,18; −0,00] | −0,0003 [−0,0009; +0,0003] | −0,0005 [−0,0011; +0,0001] | không phân biệt được với 0 |

Bảng 14. Phép gộp ba ý khai phá vào v8 (phần CV, s42; KTC 95% theo cặp). ΔPPE10 và ΔPPE20 của v9: +0,13 [−0,25; +0,49] và +0,20 [−0,18; +0,59] điểm %.

- Trên nền v7, ba ý cho +0,0077 (T06), +0,0076 (T07), +0,0116 (T08). Trên nền v8 chỉ còn +0,0017, +0,0005, +0,0008; gộp cả ba được +0,0028.
- v9 có KTC nằm trên 0 nhưng dưới ngưỡng 0,005 cho thành phần tốn kém, nên **không qua luật giữ**. v8 là mô hình cuối nhà đất.
- Ước đoán ghi trước "+0,002 đến +0,005" đúng; "chủ yếu từ T07" sai, vì T06 đóng góp nhiều nhất.
- Các phép kiểm chỉ chạy khi giữ (quét giá trong tiêu đề, phép giả, độ bền) không chạy.

**Ý nghĩa.** Ba ý thắng của khai phá khai thác lại cùng một nguồn với 7e: từ vựng của văn bản đã che. Điểm Ridge của 7e đã chứa phần lớn thông tin đó, nên chồng thêm chỉ được +0,0028. Mọi ý không dùng văn bản (đặc trưng mới từ cột có sẵn, đổi mô hình, đổi mẫu học) đều không qua, khớp với 7a–7d (mục 3.6). Phần còn lại mà v9 cải thiện nằm trong đơn vị. T07 nhắm đúng phần này (−0,0015) nhưng lại làm phần giữa đơn vị kém đi (+0,0010).

**Giới hạn.**

- Sàng lọc dùng cấu hình rẻ và một lần chia; ý trượt ở bước này vẫn có thể có ích với tham số đầy đủ.
- Ba ý được chọn trên nền v7, không phải v8.
- Khai phá không ghi trước từng ý vào decision_log; chỉ phép gộp là phép quyết định.
- KTC Holm dùng hai cách xấp xỉ (chuẩn và phân vị); hai cách cùng kết luận cho cả 10 ý.

### 3.9. Căn hộ chung cư Đà Nẵng

<!-- nguồn: results_summary.md#AC8, AC9, AC11; docs/w4/SPEC_CHUNG_CU.md; results/w4/log_cc_dung_pham_vi.txt, log_cc_toa_do.txt, log_cc_regex_v2.txt, cc_c0_c2.csv, cc_c3_c6.csv, cc_d1_d3.csv, cc_phan_ra.csv, cc_chan_doan_bang.csv; decision_log.md điểm 226–310 -->

**Mục đích.** Chung cư bị loại ở bước 2 của phễu từ tuần 1, vì đặc trưng, thang giá và ảnh vệ tinh khác nhà đất. Mục này mở rộng phạm vi sang chung cư Đà Nẵng bằng đường ống riêng. Với chung cư, vị trí là một điểm (tòa nhà của dự án), nên hỏi trực tiếp được câu "vị trí chính xác hơn có giúp không", điều nhà đất không làm được.

#### 3.9.1. Dữ liệu

- **Phễu (bước 4 nới):** 185.973 tin Đà Nẵng → 185.968 (bỏ tin cho thuê) → 30.729 (chỉ căn hộ chung cư) → 22.999 (giá, diện tích > 0) → 19.707 (có phường và có đường hoặc tên dự án) → 19.690 (giá/m² trong [0,5; 1.500] triệu) → **9.449** (khử trùng lặp luật C). Cờ quảng cáo mở bán của chủ đầu tư: 30,7% số tin, gắn cờ, không loại.
- **Khử trùng lặp:** luật A của nhà đất loại 48,6% số tin và gộp nhầm có hệ thống (tin không có tên đường bị nối chỉ theo phường, giá, diện tích), nên cần luật riêng. Kết quả đọc tay, nhãn do LLM gán:
  - Mẫu 1, 30 nhóm mà luật B′ tách ra: 14 cùng căn, 3 khác căn, 13 không rõ (phần lớn là quảng cáo mở bán). 3/30 không vượt ngưỡng ghi trước, nên **chọn luật C**.
  - Mẫu 2, 30 nhóm B′: 29 cùng căn, 1 khác căn.
  - Mẫu 3, 20 nhóm B′ có từ 2 tên dự án: 20/20 cùng căn.
- **Gán dự án:** luật bản 1 chỉ chọn đúng 15/28 tin ở mẫu 4, dưới ngưỡng 80%, nên dừng và viết lại. Luật bản 2 đúng 27/28 trên một mẫu kiểm mới (mẫu 5); người dùng đã đọc chéo. Kết quả: 85 dự án, 93,7% số tin có dự án; phần không có dự án gồm 157 đơn vị (đường × phường), 599 tin.
- **Tập kiểm tra cuối** (khóa trước mọi mô hình): 1.585 tin (16,8%), 102 nhóm dự án, 28 dự án có tên; chọn theo nhóm dự án, phân tầng theo quận. Phần CV: 7.848 tin. 16 tin đã đọc tay thuộc nhóm khóa bị bỏ hẳn.
- **Tọa độ dự án** (tự động, thay cho định vị tay):
  - bậc 1, tên dự án có trong OSM: 18 dự án, 29,7% số tin;
  - bậc 2, giao lộ nhắc trong tin: 28 dự án, 46,6%;
  - bậc 3, giữ vị trí cấp đường/phường: 23,7%.

#### 3.9.2. Đặc trưng

- Cột gốc (trên 13.655 tin sau luật B′): phòng ngủ 91,2%, phòng tắm 84,8%, hướng nhà 53,2%, hướng ban công 50,4%, số tầng 0,3%.
- Regex riêng cho chung cư (tầng của căn, hướng nhìn, pháp lý, nội thất, căn góc…), đo độ chính xác trên 50 tin gán tay. Bản 1 đạt 8/16 đặc trưng; bản 2 (50 tin mới) chỉ thêm "nội thất đầy đủ" (precision 0,88). Bộ cuối gồm 9 đặc trưng.
- Vị trí cấp dự án: tọa độ (nguồn (b)), OSM 53 cột và ảnh 55 cột tính lại tại điểm dự án; mức giá khu vực trong fold theo phường và quận.

#### 3.9.3. Thang c0–c6 và phép so nguồn tọa độ d1–d3

**Cách làm.** Kịch bản dự án chưa thấy (fold theo nhóm dự án, s42), phần CV 7.848 tin, KTC bootstrap theo nhóm dự án. Mỗi bậc so với bậc liền trước còn được giữ; c1, c2 không giữ nên c3 so với c0. Quy tắc giữ như PROTOCOL 7.2 (thành phần tốn kém cần thêm ΔR² ≥ 0,005).

| Bậc | R² [KTC 95%] | MdAPE | Phép so | ΔR² [KTC 95%] | Kết luận |
|---|---|---|---|---|---|
| c0 cột gốc | −0,109 [−0,358; +0,027] | 26,5% | — | — | — |
| c1 + regex | −0,049 [−0,283; +0,077] | 24,6% | c1 − c0 | +0,059 [−0,006; +0,132] | không giữ |
| c2 + mức giá khu vực | +0,091 [−0,126; +0,201] | 20,0% | c2 − c1 | +0,140 [−0,056; +0,350] | không giữ |
| **c3 cột gốc + tọa độ dự án** | +0,198 [−0,165; +0,397] | 18,6% | c3 − c0 | +0,307 [+0,075; +0,506] | **giữ** |
| c4 + OSM (53 cột) | +0,068 [−0,322; +0,294] | 25,7% | c4 − c3 | −0,130 [−0,384; +0,107] | không giữ |
| c5 + ảnh (55 cột), PT | −0,059 [−0,461; +0,172] | 27,8% | c5 − c4 | −0,127 [−0,318; +0,035] | không phân biệt được với 0 |
| c6 = c4, tham số v6 | +0,071 [−0,303; +0,299] | 25,6% | c6 − c4 | +0,002 [−0,074; +0,095] | không giữ |

Bảng 15. Thang chung cư, kịch bản dự án chưa thấy. Bậc cuối chung cư: c3.

| Tập so (n tin) | d1 (tọa độ) | d2 (+ OSM), QĐ chính | d3 (+ ảnh), PT |
|---|---|---|---|
| E: dự án bậc 1, 2 (6.408) — phép thử | +0,005 [−0,172; +0,150] | −0,147 [−0,531; +0,180] | −0,212 [−0,624; +0,101] |
| Chỉ bậc 1 (2.713) — độ nhạy | −0,005 [−0,193; +0,149] | −0,222 [−0,693; −0,042] | −0,317 [−1,133; +0,003] |
| Bỏ 5 dự án ghi nhầm đường/phường (5.035) — phép đo | −0,036 [−0,222; +0,106] | −0,134 [−0,635; +0,184] | −0,223 [−0,778; +0,097] |
| Toàn phần CV (7.848) — mô tả | −0,020 [−0,178; +0,095] | −0,078 [−0,376; +0,168] | −0,144 [−0,452; +0,107] |

Bảng 16. ΔR² khi thay vị trí cấp đường/phường (a) bằng tọa độ dự án (b), cùng mô hình và tham số.

- Kết luận theo d2: tọa độ dự án tự động **không phân biệt được** với vị trí cấp đường/phường. Ở bậc 1, thêm OSM tại điểm dự án làm kém.
- 5 dự án có từ 10% số tin ghi đường/phường lệch xa điểm dự án; bỏ chúng ra vẫn không có mức tăng.
- Phân rã sai số (đơn vị = dự án hoặc đường × phường; 140 đơn vị): phần giữa đơn vị 56,2% [42,3; 68,1] ở c0, 55,6% [41,4; 68,0] ở c3.

#### 3.9.4. Vì sao c0 kém mốc trung bình (chẩn đoán)

**Cách làm.** Phép đo, không là phép thử: kiểm đường ống; chấm lại c0, c3 khi chia ngẫu nhiên theo nhóm tài sản (dự án đã thấy); R² trong dự án; ba mô hình đơn giản trên cột của c0; đọc tay 20 tin của 5 dự án có tổng bình phương sai số lớn nhất; bỏ tin quảng cáo rồi học lại.

**Kết quả.**

- Đường ống không lỗi: nhãn, fold, đường chạy đều khớp; 0/140 nhóm dự án nằm ở hai fold.
- Chênh lệch giữa dự án chiếm 68% phương sai của y; 32,4% nằm trong dự án.
- Với dự án mới, mốc trung bình có R² −0,019, MdAPE 20,7%; c0 −0,109 và 26,5%; c3 +0,198 và 18,6%. Với dự án đã thấy: mốc −0,000 và 20,1%; c0 +0,286 [+0,122; +0,380] và 17,4%; c3 +0,683 [+0,522; +0,783] và 8,7%.
- Ba mô hình đơn giản trên cột c0 (tuyến tính chỉ ln diện tích, tuyến tính đủ cột, LightGBM nông) đều ngang mốc: hiệu từ −0,005 đến −0,026, KTC đều chứa 0. c0 với tham số tuần 2 kém mốc 0,090.
- Đọc tay 20 tin: 16 là giá bán từng căn, 4 là giá đại diện, 0 tin sai giá hay diện tích. Mức giá cực đoan (khoảng 150 và 25–30 triệu/m²) là thật.
- 22 tin (0,28%) có giá/m² ngoài [15; 400] triệu, chiếm khoảng 11% tổng bình phương sai số; bỏ ra không đổi kết luận. Bỏ tin quảng cáo (còn 5.284 tin): c3 R² 0,191, cũng không đổi kết luận.
- Phương sai y của chung cư 0,172, nhà đất 0,524. MdAPE 18,6% của c3 nằm giữa nhà đất v1 (20,6%) và v2 (17,2%).

⟦HÌNH: fig_w4_cc_chan_doan_gia_du_an.png⟧

Hình 3. Giá/m² chung cư theo dự án (phần CV, dự án có ≥ 30 tin; hộp là p25–p75, đường đứt là trung vị toàn bộ chung cư). Hình có sẵn từ phép chẩn đoán, không vẽ lại.

⟦HÌNH: fig_w4_cc_da_thay_moi.png⟧

Hình 4. Chung cư: R² (a) và MdAPE (b) của mốc trung bình, c0 và c3 khi dự án mới (chia theo dự án, kịch bản chính) và khi dự án đã thấy (chia ngẫu nhiên theo nhóm tài sản); vạch là KTC 95%.

**Ý nghĩa.** Với chung cư, cái khó không nằm ở căn hộ mà ở dự án: trung vị giá/m² của 32 dự án lớn chênh nhau khoảng 6 lần, còn trong từng dự án thì hẹp. Khi dự án đã có trong dữ liệu học, c3 đoán khá tốt (MdAPE 8,7%). Khi dự án mới, đặc trưng của căn hộ không đoán được mức giá chung của dự án; chỉ tọa độ dự án giúp được một phần. R² của chung cư thấp còn vì phương sai giá chỉ bằng khoảng 1/3 nhà đất, nên báo kèm MdAPE và RMSE thang log. Mỗi dự án chỉ có một vector OSM/ảnh, nên mô hình cây có thể học thuộc mức giá từng dự án qua vector đó rồi đoán sai cho dự án mới; đây là cách đọc sau khi chạy, chưa kiểm.

**Giới hạn.**

- Tọa độ dự án là tự động, gần đúng: bậc 2 lệch tòa thật khoảng vài chục đến vài trăm mét. d1–d3 không cải thiện, nhưng chưa loại được khả năng tọa độ chính xác sẽ giúp.
- Chỉ có khoảng 140 đơn vị, nên KTC rất rộng (độ rộng KTC của R² khoảng 0,4–0,6).
- 30,7% số tin là quảng cáo mở bán của chủ đầu tư (giá đại diện, không phải giá từng căn).
- Luật khử trùng lặp và luật gán dự án mới, nhãn đọc tay do LLM gán (người dùng đọc chéo luật gán).

### 3.10. Nhà đất TP. HCM

<!-- nguồn: results_summary.md#AC10; docs/w4/SPEC_HCM.md bản 2; results/w4/hcm_pheu.csv, hcm_thang.csv, hcm_phan_ra.csv, hcm_h7.csv, hcm_h7_phan_ra.csv, hcm_regex_cham*.csv; results/w2/p1_ladder_r2.csv (Đà Nẵng đặt cạnh); decision_log.md điểm 282–306 -->

**Mục đích.** Kiểm xem các kết luận của Đà Nẵng có lặp lại ở một thị trường lớn hơn nhiều không, khi chỉ dùng dữ liệu của bộ tin (không tọa độ, không OSM, không ảnh). Hai câu hỏi chính: (i) sai số nằm giữa hay trong đơn vị; (ii) mất bao nhiêu khi phường chưa thấy.

**Cách làm.**

- **Phễu:** 1.357.526 tin → 633.543 (đủ đường, phường, quận) → 632.922 (giá/m² trong [0,5; 1.500] triệu) → khử trùng lặp → **306.567 tin**. Bước 6 chỉ gắn cờ (0,72% số tin), khác Đà Nẵng (loại).
- **Kiểm tay** (LLM đọc): 30 nhóm trùng lặp có 0 nhóm khác tài sản; 30/30 cặp tên đường → khóa đúng.
- **Tập kiểm tra cuối:** 50.213 tin (16,4%), khóa trước mọi mô hình. Phần CV 256.354 tin.
- **Regex** (50 tin, nhãn mù): 5 số đo đạt (số tầng 0,90; còn lại 1,00). Cờ mặt tiền (0,67) và cờ khu đô thị (0/5) không đạt; sửa một lần, chấm trên 50 tin mới vẫn không đạt (0,68 và 0,33), nên bỏ khỏi h2. Ở TP. HCM, "mặt tiền 4m" thường chỉ bề ngang; "khu dân cư" là lời quảng cáo chung.
- **Thang** h0 → h7, kịch bản đơn vị chưa thấy (s42), KTC theo nhóm đơn vị. h7 dùng cùng mô hình nhúng và cùng luật che như v7.

**Kết quả.**

| Bậc | R² [KTC 95%] | MdAPE | Phép so | ΔR² [KTC 95%] | Kết luận | Đà Nẵng (s42) |
|---|---|---|---|---|---|---|
| h0 tuyến tính | 0,203 [0,175; 0,229] | 36,2% | — | — | — | v0 0,052 |
| h1 cột gốc + mức giá khu vực | 0,710 [0,689; 0,729] | 19,5% | h1 − h0 | +0,507 (mô tả) | — | v1 0,726 |
| h2 + regex, cờ | 0,777 [0,761; 0,792] | 17,3% | h2 − h1 | +0,067 [+0,061; +0,072] | **giữ** | v2 0,791 |
| h2p tham số v6 | 0,786 [0,771; 0,800] | 16,8% | h2p − h2 | +0,009 [+0,008; +0,010] | **giữ** | v6 0,841 (có tọa độ, OSM) |
| **h7 + 32 PCA văn bản đã che** | 0,800 | 16,5% | h7 − h2p | +0,0146 [+0,0132; +0,0161] | **giữ** | v7 0,847 |

Bảng 17. Thang TP. HCM (phần CV 256.354 tin) đặt cạnh Đà Nẵng. Phương sai y khác nhau (TP. HCM 0,569, Đà Nẵng 0,524), nên R² chỉ so hướng. Bậc cuối TP. HCM: h7.

- **(i) Phân rã:** phần giữa đơn vị của h2p là 13,0% [11,5; 14,5], phần trong đơn vị 87,0%; h7: 12,5% [11,0; 14,0]. Phần giảm từ h2p sang h7 nằm chủ yếu trong đơn vị (khoảng 81%); ở Đà Nẵng, v7 − v6 chia gần đều.
- **(ii) Phường chưa thấy:**

| | Kịch bản chính | Phường chưa thấy | Mất |
|---|---|---|---|
| TP. HCM h1 | 0,710 | 0,648 | 0,062 |
| TP. HCM h2 | 0,777 | 0,728 | 0,049 |
| Đà Nẵng v1 | 0,726 | 0,222 | 0,504 |
| Đà Nẵng v2 | 0,791 | 0,362 | 0,429 |

Bảng 18. R² ở kịch bản chính và khi phường chưa thấy. Phép phân tích h2 − h1 ở phường chưa thấy: +0,080 [+0,071; +0,092].

⟦HÌNH: fig_w4_ba_thi_truong.png⟧

Hình 5. Ba thị trường. (a) Phần sai số nằm giữa các đơn vị: Đà Nẵng v6, v7; TP. HCM h2p, h7; chung cư c3 (đơn vị = dự án). (b) R² ở kịch bản chính và khi phường chưa thấy: Đà Nẵng v1, v2; TP. HCM h1, h2. Vạch là KTC 95%.

**Ý nghĩa.**

- Ở cả hai thành phố nhà đất, phần lớn sai số nằm giữa các tin trên cùng đoạn đường (Đà Nẵng 77–79%, TP. HCM 87–88%); chung cư ngược lại (khoảng 56% nằm giữa các dự án). v6 có tọa độ và OSM còn h2p thì không, nên chỉ so hướng, không so số.
- Ở TP. HCM, mức giá khu vực gần như không hỏng khi bỏ một phường: mỗi quận có khoảng 12 phường, nên mức giá cấp quận vẫn sát. Ở Đà Nẵng, mức giá khu vực hỏng nặng (47 phường, giá trong quận chênh nhiều). Vì vậy dữ liệu vị trí ngoài (tọa độ, OSM, ảnh) quan trọng ở Đà Nẵng hơn.
- Vector mô tả giúp ở cả hai thành phố, và ở TP. HCM giúp cả tin điển hình (mục 3.11).

**Giới hạn.** TP. HCM không có tọa độ, OSM, ảnh, nên thang không trọn như Đà Nẵng. Hiệu phân rã giữa h2p và h7 chỉ so điểm, chưa có KTC. Bước 6 chỉ gắn cờ, khác Đà Nẵng.

### 3.11. Chỉ số sai số ngoài R²

<!-- nguồn: results_summary.md#AC13; results/w4/sai_so_thang_goc.csv, sai_so_theo_nhom_gia.csv, log_sai_so_thang_goc.txt; decision_log.md điểm 325–327 -->

**Mục đích.** R² trên thang log khó đọc với người dùng cuối và khó so giữa các thị trường có phương sai giá khác nhau. Mục này báo sai số trên thang giá gốc (triệu đồng/m²) cho các bậc cuối, và xem mức tăng của v7, h7 nằm ở tin nào.

**Cách làm.** Dùng dự đoán ngoài fold đã lưu (s42; chung cư fold dự án), không học lại. Giá dự đoán = exp(dự đoán log), không hiệu chỉnh độ lệch. KTC: bootstrap 1.000 lần theo nhóm, theo cặp. Thêm MdPE theo 10 nhóm giá dự đoán.

**Kết quả.**

| | MAE | MdAE | RMSE (triệu/m²) | MdAPE | MdPE | < 10% | < 20% |
|---|---|---|---|---|---|---|---|
| nhà đất v6 | 21,50 | 10,80 | 43,68 | 13,38% | −0,63% | 39,4% | 66,0% |
| nhà đất v7 | 21,24 | 10,83 | 42,91 | 13,45% | −0,37% | 39,1% | 66,2% |
| **v7 − v6** | **−0,27 [−0,48; −0,10]** | +0,03 [−0,12; +0,19] | **−0,76 [−1,20; −0,40]** | +0,07 [−0,08; +0,23] | +0,27 [+0,04; +0,49] | −0,33 [−0,79; +0,12] | +0,26 [−0,17; +0,67] |
| TP. HCM h2p | 38,73 | 19,91 | 74,81 | 16,80% | −1,36% | 32,0% | 57,0% |
| TP. HCM h7 | 37,60 | 19,62 | 72,58 | 16,54% | −1,21% | 32,4% | 57,8% |
| **h7 − h2p** | **−1,13 [−1,31; −0,95]** | **−0,30 [−0,40; −0,19]** | **−2,23 [−2,71; −1,81]** | **−0,26 [−0,35; −0,17]** | +0,16 [−0,01; +0,34] | **+0,36 [+0,17; +0,54]** | **+0,79 [+0,60; +0,98]** |
| chung cư c3 | 20,77 | 12,25 | 36,47 | 18,59% | −1,67% | 29,4% | 53,0% |

Bảng 19. Sai số trên thang giá gốc. Hàng hiệu: KTC 95% theo cặp; in đậm là KTC không chứa 0.

- MdPE theo 10 nhóm giá dự đoán (nhóm thấp nhất → cao nhất): v6 +1,4 → −5,1%; v7 +1,3 → −4,3%; h2p −2,8 → −1,3%; h7 −3,0 → −0,9%; c3 +0,9 → +20,7% và +34,5% ở hai nhóm cao nhất.
- v8 (mục 3.7): MAE 19,83 triệu/m², MdAPE 12,84%, tỉ lệ < 10% 40,7%, tỉ lệ < 20% 68,5%. MdAE, RMSE, MdPE và MdPE theo nhóm giá chưa đo cho v8.

⟦HÌNH: fig_w4_mdpe_nhom_gia.png⟧

Hình 6. MdPE theo 10 nhóm giá/m² dự đoán: (a) Đà Nẵng nhà đất v6, v7; (b) TP. HCM h7; (c) chung cư c3. Trục dọc riêng cho từng ô; vạch là KTC 95%.

**Ý nghĩa.** Mức tăng R² của v7 (+0,006) đến từ việc giảm sai số lớn (MAE −0,27, RMSE −0,76 triệu/m²); tin điển hình không tốt hơn (MdAE, MdAPE, tỉ lệ < 10% và < 20% không đổi). Ở TP. HCM, văn bản cải thiện cả tin điển hình: MdAPE −0,26 điểm, thêm 0,8 điểm % số tin sai dưới 20%. Nhà đất Đà Nẵng có xu hướng đoán thấp ở nhóm giá cao (khoảng −4 đến −5%). Chung cư bị đoán quá cao mạnh ở nhóm giá dự đoán cao nhất, khớp với việc khó đoán mức giá của dự án mới.

**Giới hạn.** Không hiệu chỉnh độ lệch khi đổi từ thang log về thang gốc, nên MdPE âm nhẹ một phần do cách đổi. KTC của c3 rất rộng (ít dự án).

### 3.12. Rà soát độc lập trước khi mở tập kiểm tra cuối

<!-- nguồn: results_summary.md#AC15; results/w4/do_ben_d_txt.csv; results/w6/thu/log_cham.txt (#6b); decision_log.md điểm 336–337 -->

**Mục đích.** Đọc lại toàn bộ mã, số và câu chữ trước khi mở tập kiểm tra cuối, vì sau khi mở thì không sửa được nữa.

**Cách làm và kết quả.**

- Không có lỗi loại [A] (đổi kết luận) hay [B] (đổi số); 8 điểm loại [C] (câu chữ hoặc kiểm thêm), đã xử lý.
- Kiểm thêm độ bền của v7 − v6 qua 5 lần chia (mục 3.5): KTC > 0 và ΔR² ≥ 0,005 ở 4/4 lần chia dự phòng.
- Đếm tin gần trùng giữa phần học và phần kiểm tra (cos vector văn bản đã che ≥ 0,97 và diện tích lệch ±1%): nhà đất 0,67% số tin, bỏ ra v7 0,8469 → 0,8466, v7 − v6 không đổi; TP. HCM 0,75% số tin, h7 không đổi. Phép đếm này sẽ báo lại trên tập kiểm tra cuối.
- Sửa câu chữ: rò rỉ của kịch bản tin tương lai là "ít nhất" 0,002 (mục 4); độ nhạy 2 của 2c đọc là lệch so với trung bình đơn vị (mục 3.4); số phép thử đếm từ tuần 3 (mục 3.1).

**Ý nghĩa.** Kết luận của tuần 4 không đổi sau rà soát; mức tăng của văn bản không phụ thuộc lần chia s42 và không do tin gần trùng.

**Giới hạn.** Rà soát do một phiên khác của cùng công cụ làm, không phải người thứ hai. Rà soát làm trước 7e và khai phá rộng; hai mục 3.7–3.8 có các phép kiểm riêng (kiểm trung thực, học thuộc, độ bền, kiểm chuyển code).

### 3.13. Tổng hợp các phép thử và bậc cuối

<!-- nguồn: results/CHI_MUC_PHEP_THU.md (Tuần 4, Tuần 6); results/w2/registry.csv (bậc w4_*, w6_*); results_summary.md#AC4, AC6, AC8, AC9, AC10, AC12, AC14, AD3, AD4; results/w3/t3_xgboost.csv, t6_osm.csv; results/w6/7e.csv, 7e_te_duong.csv, gop.csv -->

Bảng 20 gồm mọi phép thử trình bày trong báo cáo này, xếp theo thị trường.

| Mã | Câu hỏi | Loại | Nền so sánh | ΔR² [KTC 95%] | Kết luận |
|---|---|---|---|---|---|
| 2a, s42 (6 phép) | Mỗi dạng vị trí thêm bao nhiêu khi đứng riêng | PT | L0 | +0,0576 (K6) đến +0,3894 (K5), mọi KTC > 0 | có đóng góp khi đứng riêng (6/6) |
| 2a, phường chưa thấy (6 phép) | Như trên, khi phường chưa thấy | PT | L0 | K1 −0,0526 [−0,2945; +0,2577]; còn lại +0,0641 đến +0,4137, KTC > 0 | 5/6 có đóng góp; K1 không phân biệt được với 0 |
| D-txt | Vector mô tả thêm gì vào v6 | QĐ | v6 | +0,0059 [+0,0036; +0,0089] | **giữ → v7** |
| A-txt | Vector mô tả thêm gì vào v2 | PT | v2 | +0,0133 [+0,0100; +0,0170] | có đóng góp |
| 7a | OSM sửa định nghĩa, gộp hướng nhà | QĐ | v7 | −0,0007 [−0,0016; +0,0001] | không giữ |
| 7b | Lọc đặc trưng | QĐ | v7 | −0,0029 [−0,0061; −0,0010] | làm kém |
| 7c | Ghép LightGBM + XGBoost + Ridge | QĐ | v7 | +0,0001 [−0,0007; +0,0007] | không giữ |
| 7d | Giá láng giềng | QĐ | v7 | +0,0008 [−0,0016; +0,0035] | không giữ |
| 7e | Điểm Ridge trên TF-IDF + 15 cột điều chế | QĐ | v7 | +0,0179 [+0,0134; +0,0233] | **giữ → v8** |
| 7e-txt | Chỉ điểm Ridge | PT | v7 | +0,0173 [+0,0130; +0,0225] | có đóng góp |
| 7e-dc | Chỉ 15 cột điều chế | PT | v7 | +0,0005 [−0,0004; +0,0014] | không phân biệt được với 0 |
| Tên đường (a) | Mức giá theo tên đường | PT | v7 | +0,0012 [−0,0002; +0,0027] | không phân biệt được với 0 |
| Tên đường (b) | Như (a), trên v8 | PT | v8 | +0,0005 [−0,0001; +0,0012] | không phân biệt được với 0 |
| v9 | Gộp T06 + T07 + T08 | QĐ | v8 | +0,0028 [+0,0014; +0,0043] | không giữ (< 0,005) |
| T06 | TF-IDF → SVD 64 chiều | PT | v8 | +0,0017 [+0,0008; +0,0026] | có đóng góp |
| T07 | TF-IDF + Ridge, mục tiêu phần dư trong đơn vị | PT | v8 | +0,0005 [−0,0005; +0,0015] | không phân biệt được với 0 |
| T08 | TF-IDF tiêu đề + Ridge | PT | v8 | +0,0008 [−0,0001; +0,0018] | không phân biệt được với 0 |
| c1 | Regex chung cư | QĐ | c0 | +0,059 [−0,006; +0,132] | không giữ |
| c2 | Mức giá khu vực | QĐ | c1 | +0,140 [−0,056; +0,350] | không giữ |
| c3 | Tọa độ dự án | QĐ | c0 | +0,307 [+0,075; +0,506] | **giữ** |
| c4 | OSM tại dự án | QĐ | c3 | −0,130 [−0,384; +0,107] | không giữ |
| c5 | Ảnh tại dự án | PT | c4 | −0,127 [−0,318; +0,035] | không phân biệt được với 0 |
| c6 | Tham số v6 | QĐ | c4 | +0,002 [−0,074; +0,095] | không giữ |
| d1 | Tọa độ dự án so với cấp đường/phường | QĐ | nguồn (a) | +0,005 [−0,172; +0,150] | không phân biệt được |
| d2 | Như d1, thêm OSM (phép chính) | QĐ | nguồn (a) | −0,147 [−0,531; +0,180] | không phân biệt được |
| d3 | Như d2, thêm ảnh | PT | nguồn (a) | −0,212 [−0,624; +0,101] | không phân biệt được |
| h2 | Regex, cờ (TP. HCM) | QĐ | h1 | +0,067 [+0,061; +0,072] | **giữ** |
| h2p | Tham số v6 (TP. HCM) | QĐ | h2 | +0,009 [+0,008; +0,010] | **giữ** |
| h2 − h1, phường chưa thấy | Regex khi phường chưa thấy | PT | h1 | +0,080 [+0,071; +0,092] | có đóng góp |
| h7 | Vector mô tả (TP. HCM) | QĐ | h2p | +0,0146 [+0,0132; +0,0161] | **giữ** |

Bảng 20. 40 phép thử trong báo cáo này: 31 của tuần 4 (12 + 2 + 4 + 6 + 3 + 4) và 9 sau rà soát độc lập (7e 3, mức giá theo tên đường 2, phép gộp 4). Cộng 12 phép của tuần 3 và 35 phép của đường cong độ thưa (chưa trình bày ở đây), tổng 87.

⟦HÌNH: fig_w4_tong_hop_phep_thu.png⟧

Hình 7. Chín phép quyết định nhắm cải thiện mô hình cuối nhà đất Đà Nẵng từ tuần 3: mỗi dòng là ΔR² so với nền của phép đó, vạch là KTC 95%; đường dọc ở 0 và ở ngưỡng giữ 0,005; ký hiệu theo kết luận. Hai dòng trên cùng là phép của tuần 3.

**Bậc cuối.**

| Thị trường | Bậc cuối | R² phần CV | MdAPE phần CV | Tập kiểm tra cuối |
|---|---|---|---|---|
| Nhà đất Đà Nẵng | v8 | 0,8648 | 12,84% | ⟦CHỜ: chấm tập khóa⟧ |
| Chung cư Đà Nẵng | c3 | 0,198 | 18,6% | ⟦CHỜ: chấm tập khóa⟧ |
| Nhà đất TP. HCM | h7 | 0,800 | 16,5% | ⟦CHỜ: chấm tập khóa⟧ |

Bảng 21. Bậc cuối của ba thị trường. Tập kiểm tra cuối chưa mở; chấm theo danh sách đã ghi trước (mục 6). Phần chấm v8 chưa viết vào script chấm (mục 6).

**Ý nghĩa.** Từ tuần 3, trong chín phép quyết định nhắm cải thiện mô hình cuối nhà đất, chỉ hai phép dùng văn bản được giữ: vector mô tả (v7) và điểm Ridge trên TF-IDF (v8). Các cách đổi thuật toán, thêm hoặc bớt cột trên cùng dữ liệu, và chồng thêm ý văn bản lên v8 đều không qua quy tắc (Hình 7). Ở chung cư, chỉ tọa độ dự án được giữ. Ở TP. HCM, mọi bậc được giữ, kể cả vector mô tả.

## 4. Đính chính so với báo cáo tuần 3

<!-- nguồn: results_summary.md#AC2, AC15; results/w4/w4_dc_tin_tuong_lai.csv; results/w4/log_w4_dc.txt -->

**Kịch bản tin tương lai.** Có 259 nhóm tài sản có tin ở cả phần học (đăng đến 31/12/2025) và phần kiểm tra (từ 01/01/2026). Bỏ 272/11.545 tin (2,36%) thuộc các nhóm này khỏi phần kiểm tra, không học lại mô hình:

| | Phần kiểm tra cũ (n = 11.545) | Bỏ tin có bản sao (n = 11.273) | Hiệu |
|---|---|---|---|
| R² v2 | 0,8697 | 0,8680 | −0,0017 |
| R² v3 | 0,8714 | 0,8697 | −0,0017 |
| R² v4 | 0,8738 | 0,8721 | −0,0017 |
| R² v6 | 0,8836 | 0,8818 | −0,0018 |
| ΔR² tọa độ (v3 − v2) | +0,0017 [−0,0005; +0,0041] | +0,0017 [−0,0006; +0,0040] | 0,0000 |
| ΔR² OSM (v4 − v3) | +0,0024 [+0,0008; +0,0040] | +0,0024 [+0,0007; +0,0040] | 0,0000 |

Bảng 22. Kịch bản tin tương lai trước và sau khi bỏ tin có bản sao ở phần học.

Rò rỉ làm R² của kịch bản tin tương lai cao hơn **ít nhất** 0,002: phép đo chỉ bỏ bản sao đã biết, còn bản gần trùng chưa bắt được có thể làm phần rò rỉ lớn hơn. Kết luận về tọa độ và OSM (mục 3.3 tuần 3) không đổi. Giới hạn: mô hình vẫn đã học trên các bản sao, vì không học lại.

Rà soát độc lập (mục 3.12) không tìm thấy lỗi nào khác làm đổi số hay kết luận của báo cáo tuần 3.

## 5. Vướng mắc và giới hạn

Các giới hạn ở mục 5 của báo cáo tuần 2 và tuần 3 vẫn giữ nguyên. Dưới đây chỉ gồm điểm mới của tuần 4.

- **Các dạng vị trí trùng nhau gần hết.** Mỗi dạng đứng riêng lấy được phần lớn đóng góp của cả năm dạng (mục 3.3). Vì vậy mức tăng của một dạng ở thang v1–v6 phụ thuộc thứ tự thêm, không đo "giá trị" của dạng đó.
- **Sai số còn lại của v6 chưa giải thích được bằng rao lệch giá.** 2c âm tính; phần sai số trong đơn vị vẫn chưa rõ nguồn gốc (mục 3.4).
- **Vector mô tả:** mức tăng nhỏ (+0,006), sát ngưỡng, và chủ yếu ở các tin sai số lớn; không chứng minh được 0 rò rỉ qua bước che, chỉ biết con số không phải nguồn chính (mục 3.5, 3.11).
- **Từ vựng của văn bản (v8):** mức tăng +0,0179 lớn hơn hẳn ước đoán ghi trước, và đầu trên KTC vượt ngưỡng nghi rò rỉ 0,02. Các phép kiểm (giá lọt qua chữ, học thuộc, phép giả, độ bền) không thấy vấn đề, nhưng chỉ loại được những kiểu rò rỉ đã nêu. Mức tăng chủ yếu là thông tin vị trí đọc từ chữ; nguồn cụ thể (tên khu, gần biển, mô tả tài sản) mới là cách đọc, chưa tách riêng được (mục 3.7).
- **Gần trần trên dữ liệu hiện có:** bốn cách tinh chỉnh v7 đều không qua; ngoài văn bản, không ý nào của khai phá rộng qua, và chồng thêm ý văn bản lên v8 chỉ được +0,0028 (mục 3.6, 3.8). 14% tin chỉ biết phường sai nhiều hơn khoảng 4 điểm MdAPE, nhưng phần cứu được nhỏ và phải kiểm tay (mục 3.6).
- **Chung cư:** mức giá riêng của dự án mới gần như không đoán được từ dữ liệu hiện có; tọa độ dự án tự động, gần đúng; luật khử trùng lặp và gán dự án mới, nhãn đọc tay do LLM gán; KTC rất rộng vì chỉ có khoảng 140 đơn vị (mục 3.9).
- **TP. HCM:** thiếu tọa độ, OSM, ảnh nên không so số trực tiếp với Đà Nẵng; bước 6 của phễu chỉ gắn cờ (mục 3.10).
- **Thang đo:** mọi số là phần CV; tập kiểm tra cuối chưa mở.

## 6. Kế hoạch tuần tiếp theo

**Kế hoạch tuần 3 → trạng thái.**

| Việc trong kế hoạch tuần 3 (mục 6) | Trạng thái ở tuần 4 |
|---|---|
| 1. Sửa và kiểm từng cột OSM, ảnh (Phụ lục A tuần 3) | Làm ở 7a (sửa định nghĩa chợ/siêu thị, khử trùng lặp đối tượng, tổng tiện ích 10 nhóm): không giữ (mục 3.6). Phần cần tải thêm dữ liệu OSM (khoảng cách tới viền vùng, vùng nhiều mảnh) không làm |
| 2. Đo trực tiếp đóng góp của vị trí | Đã làm: 2a (mục 3.3) |
| 3. Xin ý kiến mentor về hướng tiếp theo (vị trí nhỏ hơn đơn vị; OSM/ảnh khi dữ liệu thưa) | ⟦ĐIỀN: người dùng tự viết⟧ |
| 4. Google Open Buildings | Không làm: cần tải dữ liệu, kỳ vọng thấp |
| 5. Xác nhận quyền dùng bộ ảnh 0,6 m | Đã được cho phép |
| 6. Xem lại đặc trưng bảng (giá trị hợp nhất, hướng nhà) | Gộp cách viết hướng nhà: làm ở 7a (mục 3.6). Đảo ưu tiên hợp nhất cột gốc/regex: chưa làm |
| 7. Tập kiểm tra cuối giữ nguyên | Giữ nguyên, chưa mở |

Bảng 23. Trạng thái các việc trong kế hoạch tuần 3.

**Kế hoạch tuần 5.**

1. **Chấm tập kiểm tra cuối** cho v8, c3, h7 theo danh sách chấm đã ghi trước, kèm các chỉ số của mục 3.11 và phép đếm tin gần trùng (mục 3.12). Trước đó cần viết phần chấm v8 vào script chấm và chạy thử trên phần CV cho khớp dự đoán đã lưu.
2. **Đường cong độ thưa dữ liệu giá** (`docs/w6/SPEC_DUONG_CONG_THUA.md`, đã duyệt): lặp các bậc của 2a khi dữ liệu giá thưa dần (100% đến 2%), để đo OSM và ảnh có ích đến đâu khi thiếu giá xung quanh. Phép phân tích, chỉ phần CV, không đổi mô hình cuối. Đã chạy (35 phép phân tích, decision_log điểm 344–345); kết quả trình bày ở báo cáo sau.
3. **Hà Nội nhà đất** (`docs/w6/SPEC_HA_NOI.md`, đã duyệt): bản rút gọn như TP. HCM, không tọa độ, OSM, ảnh hay vector mô tả; tập kiểm tra cuối riêng, khóa trước mọi mô hình.
4. **Báo cáo cuối.**

Số phép thử: 87 tính đến 26/11/2026, đã gồm 35 phép của đường cong độ thưa (mục 3.1); Hà Nội thêm 3.

## 7. Tài liệu tham khảo

1. Law, S., Paige, B., & Russell, C. (2019). Take a look around: Using street view and satellite images to estimate house prices. *ACM Transactions on Intelligent Systems and Technology*, *10*(5), 1–19.
2. TiniX AI. (2026). *Tinix Vietnam Real Estate Listings 2025-2026* [Bộ dữ liệu]. Hugging Face. <https://huggingface.co/datasets/tinixai/vietnam-real-estates>
3. Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. In *Findings of the Association for Computational Linguistics: EMNLP 2020* (pp. 1037–1042).
4. Dang, V. T. *vietnamese-embedding* [Mô hình]. Hugging Face. <https://huggingface.co/dangvantuan/vietnamese-embedding>. Giấy phép Apache-2.0.
5. Tran, V. T. *pyvi: Python Vietnamese Core NLP Toolkit* [Phần mềm]. <https://github.com/trungtv/pyvi>

Nguồn dữ liệu và công cụ khác: OpenStreetMap; Kontur Boundaries for Vietnam (2023); Sentinel-2 L2A và Copernicus DEM (AWS Open Data); LightGBM; XGBoost (7c, T3). Chung cư và TP. HCM không dùng nguồn dữ liệu mới.

## Phụ lục A. Quy tắc che nhãn cho vector mô tả

<!-- nguồn: docs/w4/SPEC_TUAN4.md mục 2b; src/w4/w4_2b_che.py; results_summary.md#AC5, AC6 -->

**Các bước che** (áp cho tiêu đề + " . " + mô tả, chuẩn hóa Unicode NFC):

1. Thay mọi token có chữ số bằng `<số>`.
2. Che đơn vị tiền và diện tích bằng `<đv>`:
   - luôn che: tỷ, tỉ, triệu, trieu, nghìn, ngàn, vnđ, vnd, m2, m², mét vuông, met vuong;
   - chỉ che khi đứng ngay sau số (vì dễ nhầm, ví dụ "công viên", "hợp đồng"): ty, tr, đồng, đ, ha, sào, công, mét.
3. Che số viết bằng chữ đứng trong khoảng 3 từ quanh một `<đv>`.
4. Mở rộng sau cổng (c): chuỗi từ hai từ số liền nhau trở lên có "mươi/mười/trăm/rưỡi/lăm/linh/lẻ", hoặc đứng ngay trước "mét", che cả chuỗi.
5. Giữ cụm mô tả giá không có con số ("giá rẻ"…).

**Cổng kiểm** (đạt cả bốn mới chạy phép thử):

| Cổng | Nội dung | Kết quả |
|---|---|---|
| (a) | Số tin còn chữ số | 0 |
| (b) | Số tin còn đơn vị tiền hoặc diện tích | 0 |
| (c) | Số tin còn số viết bằng chữ cạnh "giá" hoặc "diện tích" | Lần đầu tìm ra một chỗ lộ thật ("sáu mươi ba mét"); mở rộng luật (bước 4), còn 0 |
| (d) | LLM đọc 50 tin đã che (seed 42); người dùng đọc lại 10 tin | 0 tin lộ; người dùng xác nhận sạch |

**Ví dụ** (câu dựng để minh họa, không phải tin thật; đầu ra chạy bằng hàm `che` của `src/w4/w4_2b_che.py`):

- Trước: "Bán nhà 3 tầng kiệt ô tô, diện tích 85 m2, giá 4,2 tỷ, cách biển sáu mươi mét."
- Sau: "Bán nhà `<số>` tầng kiệt ô tô, diện tích `<số>` `<số>` giá `<số>` `<đv>`, cách biển `<số>` `<đv>`."
- Bước 1 thay cả token dính liền chữ số và dấu câu (ví dụ "m2," thành `<số>`), nên một số dấu phẩy cũng mất; không ảnh hưởng mục đích che.

# Dự đoán giá bất động sản Đà Nẵng từ đặc trưng nhà đất, ảnh vệ tinh và bản đồ OSM: báo cáo tuần 4

Báo cáo tuần 4 (27/11/2026) · Lê Việt Hoàng

## 1. Tóm tắt tuần

Tuần 4 trả lời câu hỏi còn mở của tuần 3: vị trí đóng góp bao nhiêu, và phần sai số còn lại có giảm được bằng thông tin khác không. Tuần này dùng văn bản mô tả, mở rộng sang căn hộ chung cư Đà Nẵng, nhà đất TP. HCM và Hà Nội, rồi chấm tập kiểm tra cuối của cả ba khu vực. Quy ước thang đo, khoảng tin cậy và phép thử giữ như tuần 3 (mục 3.1).

- **Thiết kế.** Có 93 phép thử tính từ tuần 3; báo cáo này trình bày 81 phép. Mọi phép đều ghi trước khi chạy. Tập kiểm tra cuối được mở một lần, sau khi đóng băng mô hình, danh sách chấm và mã (mục 3.17).
- **Giá trị của vị trí.** Mô hình không có vị trí (L0) đạt R² 0,445; thêm cả năm dạng vị trí tăng thêm +0,389. Các dạng trùng nhau khoảng 3/4 giá trị. Chia công bằng giá trị Shapley, OSM đóng góp nhiều nhất: 27% ở kịch bản chính, 43% khi phường chưa có dữ liệu giá. Khi dữ liệu giá thưa dần, phần thêm của tọa độ và OSM vào mức giá khu vực tăng từ khoảng 0,045 lên khoảng 0,20 (mục 3.3, 3.9, 3.10).
- **Văn bản mô tả.** Vector câu thêm +0,0059 (v7). Đọc toàn bộ từ vựng bằng TF-IDF và Ridge thêm +0,0179 [+0,0134; +0,0233] so với v7, MdAPE giảm 0,61 điểm (v8, mô hình cuối nhà đất). Mức tăng không do giá lọt qua chữ, không do học thuộc tin trùng, không do cách dựng đường ống, và giữ chiều ở 5 lần chia. Văn bản giảm chủ yếu phần sai số giữa các đơn vị; khi đơn vị đã có trong dữ liệu học, mức tăng còn +0,0097 và phần giữa đơn vị gần như biến mất. Văn bản thay cho thông tin vị trí ở đoạn đường chưa có dữ liệu giá (mục 3.7).
- **Tinh chỉnh trên cùng dữ liệu.** Bốn phép tinh chỉnh v7 (sửa OSM, lọc đặc trưng, ghép mô hình, giá láng giềng) đều không giữ. Khai phá rộng 41 ý: chỉ ý văn bản qua; gộp ba ý vào v8 thêm +0,0028, dưới ngưỡng, không giữ (mục 3.6, 3.8).
- **Ba thành phố.** Bước văn bản (cấu hình 7e) lặp lại ở TP. HCM (+0,041) và Hà Nội (+0,063). Mức tăng lớn hơn ở nơi mô hình nền thiếu dữ liệu vị trí (mục 3.12, 3.13).
- **Chung cư.** Với dự án chưa có trong dữ liệu học, c3 đạt R² 0,198, MdAPE 18,6%; với dự án đã thấy, MdAPE 8,7%. Cái khó là mức giá riêng của từng dự án. Văn bản thêm +0,074 nhưng không giữ, vì phép giả không đạt với 58 dự án (mục 3.11).
- **Tập kiểm tra cuối.** Bậc cuối: Đà Nẵng v8 R² 0,898, MdAPE 11,2%; TP. HCM h8s 0,849 và 14,9%; Hà Nội hn_7e 0,828 và 14,5%; chung cư c3 0,506 với KTC rất rộng. Mức tăng của văn bản lặp lại gần như y hệt phần CV: +0,019, +0,043, +0,062. Số tập khóa của Đà Nẵng cao hơn CV, một phần do cách chọn tập khóa; số CV là ước lượng thận trọng hơn (mục 3.17).
- **Theo thời gian.** Khi học đến 12/2025 và đoán các tháng sau, v8 đạt R² 0,890 nhưng đoán thấp dần: −2,8% ở tháng 1, −5,2% ở tháng 3/2026. Dùng thật cần học lại định kỳ (mục 3.15).
- **Tuần tới:** bậc vector câu cho Hà Nội, báo cáo cuối và một bản demo chạy cục bộ (mục 6).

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
| Dự án, đơn vị chung cư | Dự án: tên dự án chung cư sau khi chuẩn hóa và đối chiếu. Đơn vị chung cư = dự án; tin không gán được dự án thì đơn vị = (đường × phường) như nhà đất | 3.11 |
| Luật khử trùng lặp B′, C | B′: nối hai tin khi cùng tiêu đề, giá, diện tích; hoặc cùng mô tả (giữ chữ số) và diện tích lệch dưới 1 m². C: B′ thêm "cùng dự án, cùng giá, cùng diện tích". Chung cư dùng luật C | 3.11 |
| Kịch bản dự án chưa thấy | Fold gom theo nhóm dự án: mọi tin của một dự án nằm cùng một fold, nên dự án ở phần kiểm tra chưa có trong dữ liệu học | 3.11 |
| Nguồn tọa độ (a), (b) | (a) tọa độ cấp đường/phường như nhà đất; (b) tọa độ dự án tìm tự động: tên dự án có trong OSM (bậc 1), giao lộ nhắc trong tin (bậc 2), không có thì giữ (a) (bậc 3) | 3.11 |
| Thang h0–h7 | Các bậc mô hình của TP. HCM, tương ứng v0–v7 của Đà Nẵng nhưng không có tọa độ, OSM, ảnh. h2p: h2 với tham số của v6. h7: h2p + vector mô tả | 3.12 |
| MdPE | Sai số % có dấu trung vị: trung vị của (dự đoán − giá rao)/giá rao. Dương là đoán cao hơn giá rao | 3.14 |
| Tỉ lệ < 10%, < 20% (PPE10, PPE20) | Phần trăm số tin có sai số % tuyệt đối dưới 10% (hoặc 20%) | 3.7, 3.14 |
| Rà soát độc lập | Một phiên đọc lại toàn bộ mã, số và câu chữ trước khi mở tập kiểm tra cuối, xếp lỗi theo ba loại: [A] đổi kết luận, [B] đổi số, [C] câu chữ hoặc kiểm thêm | 3.16 |
| SHAP | Cách chia một dự đoán của mô hình cây thành phần đóng góp của từng đặc trưng (TreeSHAP); tổng các phần cộng hằng số bằng dự đoán | 3.7 |
| Kịch bản chia ngẫu nhiên | Fold chia ngẫu nhiên theo nhóm tài sản, nên đơn vị của tin kiểm tra thường đã có trong dữ liệu học | 3.7 |
| Đường cong độ thưa | Lặp các bậc của 2a khi chỉ giữ 50%, 25%, 10%, 5%, 2% số nhóm đơn vị có giá ở phần học; phần kiểm tra giữ đủ | 3.9 |
| Giá trị Shapley | Chia tổng giá trị của 4 dạng vị trí cho từng dạng bằng trung bình mức thêm của dạng đó qua mọi thứ tự thêm (16 tổ hợp); phần thông tin chung được chia đều | 3.10 |
| c3_7e | c3 + cấu hình 7e (điểm Ridge, 15 cột điều chế); chỉ để mô tả | 3.11 |
| Lóng giá | Từ lóng chỉ đơn vị giá đứng sau con số ("tỏi" = tỷ; "củ", "lít", "k") mà luật che không bắt | 3.12 |
| h8, h8s | h8: h7 + cấu hình 7e. h8s: như h8 nhưng bỏ khỏi từ vựng các cụm có lóng giá. Bậc cuối TP. HCM là h8s | 3.12 |
| hn_nen, hn_7e | Hà Nội. hn_nen: cột gốc, regex, hướng, tháng, mức giá khu vực, tham số v6. hn_7e: hn_nen + cấu hình 7e, từ vựng bỏ lóng giá như h8s | 3.13 |
| Khoảng T0, U0 | Hai cách lập khoảng dự đoán từ phần dư ngoài fold, định nghĩa như phép khoảng dự đoán của thế hệ 2 (decision_log điểm 338); độ phủ là tỉ lệ giá rao nằm trong khoảng | 3.14 |
| Kịch bản tin tương lai | Học trên tin đăng đến 31/12/2025, kiểm tra trên tin từ 01/01/2026; bỏ 272 tin có bản sao ở phần học | 3.15 |
| Đóng băng | Chốt mô hình, danh sách chấm và mã bằng một commit trước khi mở tập kiểm tra cuối; sau đó không đổi mô hình | 3.17 |

Bảng 1. Thuật ngữ mới của tuần 4.

## 3. Phương pháp và kết quả chi tiết

Mục 3 đi theo thứ tự công việc của tuần:

- thiết kế và quy ước (3.1);
- mức sẵn sàng dữ liệu cho các hướng mở rộng (3.2);
- nhà đất Đà Nẵng: tổng đóng góp của vị trí (3.3), sai số của v6 và việc đổi giá (3.4), vector mô tả và v7 (3.5), các tinh chỉnh thêm trên v7 (3.6), từ vựng của văn bản và v8 (3.7), khai phá rộng và phép gộp (3.8), vị trí khi dữ liệu giá thưa (3.9), chia giá trị vị trí cho từng dạng (3.10);
- căn hộ chung cư Đà Nẵng (3.11);
- nhà đất TP. HCM (3.12) và Hà Nội (3.13);
- chỉ số sai số ngoài R² và khoảng dự đoán (3.14);
- kịch bản tin tương lai (3.15);
- rà soát độc lập (3.16);
- tập kiểm tra cuối (3.17);
- tổng hợp các phép thử và bậc cuối (3.18).

Mỗi mục trình bày mục đích, cách làm, kết quả, ý nghĩa và giới hạn.

### 3.1. Thiết kế và quy ước của tuần 4

**Mục đích.** Giữ cho số của tuần 4 so được trực tiếp với tuần 2–3, và giữ kỷ luật "ghi trước khi chạy" khi số phép thử tăng.

**Cách làm.** Giữ nguyên quy ước của tuần 3 (báo cáo tuần 3, mục 3.1): chỉ phần CV (43.187 tin nhà đất), lần chia s42, R² và ΔR² trên thang log, KTC bootstrap 1.000 lần theo nhóm đơn vị, ghi trước khi chạy. Các điểm mới:

- **Số phép thử:** 93 tính từ tuần 3:
  - tuần 3: 12;
  - tuần 4, trước rà soát độc lập: 31, gồm 2a (12 phép phân tích), 2b (2), chung cư c1–c6 (6) và d1–d3 (3), TP. HCM (4), 7a–7d (4);
  - sau rà soát độc lập: 7e (3), mức giá theo tên đường (2), phép gộp v9 (4), đường cong độ thưa (35), TP. HCM h8 và h8s (2), 7e ở kịch bản chia ngẫu nhiên (1), Hà Nội (1), chung cư c3_7e (1), kịch bản tin tương lai (1).
  - Báo cáo này trình bày 81 phép (93 trừ 12 của tuần 3).
  - Không đếm tuần 2 và thế hệ 2 (người dùng quyết, decision_log điểm 338). Các phép đo (2c, đính chính, chẩn đoán, chỉ số sai số, độ bền, tin chỉ biết phường, kiểm trung thực và học thuộc, SHAP, khoảng dự đoán), giá trị Shapley (mô tả) và khai phá rộng (mục 3.8) không tính.
- **Phép đo 2c có mốc "không biết gì" (B0).** Sai số lần đầu r_f và đổi giá Δ cùng chứa giá lần đầu, với dấu ngược nhau. Chỉ riêng nhiễu của giá lần đầu đã đủ tạo tương quan âm (hồi quy về trung bình), kể cả với mô hình không biết gì. Vì vậy mọi chỉ số đều tính cả cho B0, và chỉ kết luận khi v6 khác B0 rõ ràng.
- **Sửa lỗi thiết kế trước khi chốt.** Bản đầu của 2c khử thời gian bằng chênh dự đoán của chính v6, nên phép so nghiêng sẵn về phía v6. Bản sửa khử thời gian bằng bảng trung bình theo tháng, như nhau cho cả ba mô hình (decision_log điểm 219–220). Đây là sửa lỗi, không phải đổi quy tắc sau khi xem số.
- **Cổng kiểm trước khi chạy:**
  - 2b: bốn cổng che nhãn (a)–(d), trong đó cổng (d) là đọc tay 50 tin và người dùng đọc lại 10 tin (Phụ lục A);
  - chung cư, TP. HCM và Hà Nội: tập kiểm tra cuối dựng và khóa trước mọi mô hình; mẫu đọc tay cho luật khử trùng lặp, luật gán dự án và khóa địa chỉ;
  - mọi phép văn bản có ΔR² > 0,02: dừng và chạy bộ kiểm rò rỉ (quét từ vựng, gần trùng, tin mẫu, phép giả) trước khi áp quy tắc giữ.
- **Tập kiểm tra cuối:** mở một lần, sau khi đóng băng mô hình, danh sách chấm và mã (mục 3.17).

| Mã | Câu hỏi | Loại | Nền so sánh | Trạng thái | Mục |
|----|----|----|----|----|----|
| Việc 1 | Dữ liệu cho chung cư, Hà Nội, TP. HCM có đủ không | Đo | — | Đã chạy | 3.2 |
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
| SHAP v8; 7e ở kịch bản chia ngẫu nhiên | v8 dựa vào đặc trưng nào; văn bản giúp ở kịch bản nào | Đo; 1 PT | v7 | Đã chạy | 3.7 |
| Khai phá rộng | 50 ý rẻ trên nền v7 | Khám phá | v7 | Đã chạy: 3 ý đề xuất | 3.8 |
| v9 = v8 + T06 + T07 + T08; v8 + từng ý | Ba ý khai phá thêm gì vào v8 | 1 QĐ, 3 PT | v8 | Đã chạy: không giữ | 3.8 |
| Đường cong độ thưa (35 phép) | Tọa độ, OSM, ảnh thêm bao nhiêu khi dữ liệu giá thưa dần | PT | L0, K1 | Đã chạy | 3.9 |
| Giá trị Shapley | Chia giá trị vị trí cho 4 dạng | Mô tả | L0 | Đã chạy | 3.10 |
| Chung cư c1–c6 | Regex, mức giá khu vực, tọa độ, OSM, ảnh, tham số v6 | 5 QĐ, 1 PT | bậc trước | Đã chạy: c3 giữ | 3.11 |
| Chung cư d1–d3 | Tọa độ dự án có tốt hơn vị trí cấp đường/phường không | 2 QĐ, 1 PT | nguồn (a) | Đã chạy: không phân biệt được | 3.11 |
| Chung cư: chẩn đoán | Vì sao c0 kém mốc trung bình | Đo | mốc trung bình | Đã chạy | 3.11 |
| Chung cư c3_7e | Văn bản thêm gì cho chung cư | QĐ | c3 | Đã chạy: không giữ (phép giả không đạt) | 3.11 |
| TP. HCM h2, h2p, h7; h2 − h1 ở phường chưa thấy | Lặp thang Đà Nẵng không dùng dữ liệu ngoài | 3 QĐ, 1 PT | bậc trước | Đã chạy: giữ cả ba | 3.12 |
| TP. HCM h8, h8s | Văn bản (cấu hình 7e) thêm gì vào h7 | 2 QĐ | h7 | Đã chạy: giữ h8s | 3.12 |
| Hà Nội hn_7e | Văn bản thêm gì vào mô hình nền | QĐ | hn_nen | Đã chạy: giữ | 3.13 |
| Sai số ngoài R² | MAE, RMSE, MdAPE, MdPE theo nhóm giá cho v6, v7, h2p, h7, c3 | Đo | — | Đã chạy | 3.14 |
| Khoảng dự đoán v8 | T0, U0 phủ đúng mức không | Đo | v6 | Đã chạy | 3.14 |
| Tin tương lai | v6, v7, v8 khi đoán tin các tháng sau | PT | v7, v6 | Đã chạy | 3.15 |
| Rà soát độc lập; kiểm toán mã 7e; hợp nhất so với regex | Có lỗi nào trước khi mở tập kiểm tra cuối không | Đo | — | Đã xong | 3.16 |
| Tập kiểm tra cuối | Chấm một lần mọi mục trong danh sách | Đo | — | Đã chấm | 3.17 |
| Đính chính | Kịch bản tin tương lai có lạc quan do bản sao không | Đo | — | Đã chạy | 4 |

Bảng 2. Các phép thử và phép đo trong báo cáo này (QĐ: phép quyết định; PT: phép phân tích; Đo: phép đo, không tính vào số phép thử; khám phá và mô tả cũng không tính).

### 3.2. Mức sẵn sàng dữ liệu cho các hướng mở rộng

**Mục đích.** Trước khi mở rộng phạm vi (chung cư, thành phố khác), đo xem dữ liệu còn bao nhiêu tin sau cùng phễu lọc và định vị được đến đâu.

**Cách làm.** Chạy lại phễu nhà đất cho chung cư Đà Nẵng, Hà Nội và TP. HCM. Với chung cư, bước 4 nới thành "có tên đường hoặc tên dự án". Đối chiếu tên dự án chung cư với OSM.

**Kết quả** (chép từ AC1):

- Chung cư Đà Nẵng: 7.468 tin sau khử trùng lặp; 10.116 nếu nới bước 4. 84,0% số tin có tên dự án (73 dự án); 44 dự án có từ 10 tin trở lên, chứa 98,5% số tin có tên dự án.
- Khớp tên dự án với OSM: đúng tên 16,2%; khớp lỏng có vẻ đúng thêm 11,6% (mới đọc tên, chưa kiểm trên bản đồ).
- Sau khử trùng lặp: Hà Nội 268.868 tin nhà đất, 75.099 tin chung cư; TP. HCM 306.313 và 45.576.
- Bản đăng trùng nằm ở 2 fold: 19 nhóm (38 tin) ở kịch bản chính; 259 nhóm ở kịch bản tin tương lai (mục 4).

**Ý nghĩa.** Chung cư Đà Nẵng làm trước, vì dùng lại được toàn bộ đường ống và dữ liệu vị trí của Đà Nẵng. Tên dự án là "đơn vị" tự nhiên của chung cư, nhưng OSM chỉ khớp đúng tên cho khoảng 16% số tin, nên cần cách tìm tọa độ dự án riêng (mục 3.11). TP. HCM và Hà Nội đủ lớn để lặp lại thang nhà đất mà không cần dữ liệu ngoài; TP. HCM làm trước (mục 3.12), Hà Nội làm sau (mục 3.13).

**Giới hạn.** Số tin ở đây là phép đếm sơ bộ. Phễu chính thức của chung cư và TP. HCM (mục 3.11, 3.12) dùng luật khử trùng lặp riêng nên số khác.

### 3.3. Tổng đóng góp của thông tin vị trí (2a)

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

**Mục đích.** Đặc trưng cấp đơn vị (tọa độ, OSM, ảnh) chỉ còn tranh phần nhỏ sai số giữa các đơn vị (trần khoảng 0,036, báo cáo tuần 3, mục 3.4). Phần lớn sai số nằm trong đơn vị, nên cần thông tin khác nhau giữa các tin. Mô tả là nguồn như vậy rẻ nhất: regex mới đọc được vài con số, còn mô tả nói thêm về tình trạng nhà, vị trí trong kiệt, pháp lý…

**Cách làm.**

1. **Chọn mô hình nhúng:** `vietnamese-embedding` (PhoBERT-base, 768 chiều, 256 token, chạy trên CPU). Luật ghi trước: đổi sang `bge-m3` nếu quá 20% số tin bị cắt. Chạy thử 500 tin: 6,6% bị cắt; toàn phần CV (43.187 văn bản): 6,5%, nên giữ.
2. **Che nhãn:** thay mọi token có chữ số, mọi đơn vị tiền và diện tích, và số viết bằng chữ quanh các đơn vị đó (Phụ lục A). Cổng kiểm: (a), (b) bằng 0; (c) lần đầu tìm ra một chỗ lộ ("sáu mươi ba mét"), đã mở rộng luật, còn 0; (d) LLM đọc 50 tin, 0 tin lộ; người dùng đọc lại 10 tin và xác nhận sạch.
3. **Giảm chiều:** PCA 32 thành phần, khớp trong từng fold, chỉ trên tin học; giữ 64,1–64,2% phương sai.
4. **Phép thử:** D-txt, quy tắc giữ là KTC nằm trên 0 và ΔR² ≥ 0,005; qua thì gọi là v7, dùng cho tập kiểm tra cuối, không tinh chỉnh lại. A-txt so với v2.
5. **Phép đo kèm:**
   - phân rã sai số giữa/trong đơn vị của v7 so với v6 (như Hình 4 tuần 3);
   - mức giá và diện tích còn lọt qua bước che: ridge trên 5.000 tin, vector đã che so với vector chưa che;
   - độ bền: D-txt − v6 ở bốn lần chia dự phòng s43–s46, cùng cấu hình (theo rà soát độc lập, mục 3.16).

**Kết quả.**

| Phép | Loại | R² nền → mới | ΔR² [KTC 95%] | MdAPE nền → mới | ΔMAE (triệu/m²) | Kết luận theo quy tắc |
|---|---|---|---|---|---|---|
| D-txt = v6 + 32 PCA văn bản | QĐ | 0,8410 → 0,8469 | +0,0059 [+0,0036; +0,0089] | 13,38% → 13,45% | −0,27 | **giữ: là v7** |
| A-txt = v2 + 32 PCA văn bản | PT | 0,7908 → 0,8041 | +0,0133 [+0,0100; +0,0170] | 17,16% → 16,90% | −0,78 | có đóng góp |

Bảng 5. Vector mô tả thêm vào v6 và v2 (phần CV, s42).

- D-txt qua quy tắc giữ, nên v7 = v6 + 32 cột PCA văn bản đã che, cùng tham số v6. Người dùng chấp nhận v7 là mô hình cuối nhà đất sau khi xem phép đo che/chưa che (24/11, điểm 281); sau đó v8 thay v7 (mục 3.7).
- ΔR² vượt ngưỡng 0,005 không nhiều: đầu dưới KTC là 0,0036. MdAPE nhích lên 0,07 điểm % trong khi MAE giảm, tức phần cải thiện nằm ở các tin sai số lớn (mục 3.14).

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
- 19 nhóm tài sản (38 tin) nằm ở 2 fold. Tin gần trùng theo vector (mục 3.16) chiếm 0,67% phần CV; bỏ ra, v7 − v6 không đổi.
- Tập kiểm tra cuối được nhúng ở bước chấm, cùng luật che và cùng mô hình nhúng (mục 3.17).

### 3.6. Các tinh chỉnh thêm trên v7 (7a–7d) và tin chỉ biết phường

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

**Ý nghĩa.** Ba cách tinh chỉnh trên cùng dữ liệu đổi R² không quá 0,003, và giá láng giềng không thêm gì: v7 đã gần trần của hướng "sắp xếp lại thông tin đang có" trên cùng bộ đặc trưng. Mức tăng tiếp theo đến từ việc đọc kỹ hơn chính văn bản (mục 3.7). Sửa OSM cho đúng nghĩa không thêm thông tin dự báo, vì tọa độ, mức giá khu vực và văn bản đã mang phần lớn thông tin vị trí. Định vị tốt hơn có thể giúp 14% tin chỉ biết phường, nhưng phần cứu được nhỏ (khoảng 4% phần CV) và phải kiểm tay; lợi ích trên toàn bộ ước tối đa khoảng 0,2 điểm MdAPE.

**Giới hạn.** 7a không làm khoảng cách tới viền vùng và vùng nhiều mảnh (multipolygon), vì cần tải thêm dữ liệu OSM. 7c: XGBoost chỉ giảm MSE trong fold khoảng 0,5%, không thấy ở phần kiểm tra. Ước lượng số tin cứu được chưa kiểm tay.

### 3.7. Từ vựng của văn bản đã che: TF-IDF và Ridge (7e)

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

**Đặc trưng nào v8 dựa vào (SHAP, phép đo).** Học lại 5 mô hình fold của v8 từ điểm Ridge đã lưu (dự đoán khớp dự đoán ngoài fold của 7e, lệch 0), rồi tính SHAP (Lundberg & Lee, 2017) cho 43.187 tin kiểm tra, mỗi tin dùng mô hình của fold chứa nó.

- |SHAP| trung bình (thang log giá/m²), 8 đặc trưng đầu: điểm Ridge văn bản 0,273; tháng đăng tin 0,071; mức giá phường 0,059; độ rộng đường 0,056; khoảng cách tới trung tâm 0,056; diện tích 0,038; số điểm du lịch trong 500 m 0,034; số tầng 0,030. 32 thành phần PCA văn bản cộng lại 0,086.
- Tháng đăng tin đứng thứ hai: đóng góp tăng đều từ khoảng −0,2 (6/2025) lên +0,1 (3/2026). Đây là xu hướng giá rao tăng trong mẫu (mục 3.15).
- SHAP trung bình khi cờ bằng 1, quy ra %: thang máy +1,71% (1.235 tin); lô góc hoặc hai mặt tiền +1,03% (10.209 tin); kinh doanh +0,29%; hẻm xe hơi −2,01% (4.621 tin); cần bán gấp −0,45%; nhà nát hoặc đất trống −0,43%; các cờ khác dưới 0,35%. Phần lớn nhỏ, vì điểm Ridge đã chứa cùng thông tin.

⟦HÌNH: fig_w6_shap_v8_tam_quan_trong.png⟧

Hình 3. |SHAP| trung bình của v8, 15 đặc trưng đầu (phần CV, s42).

**Văn bản giúp ở kịch bản nào (phép phân tích).** Chạy lại v7 và 7e ở kịch bản chia ngẫu nhiên, cùng cấu hình. Giả thuyết ghi trước: khi đơn vị đã có trong dữ liệu học, văn bản giúp ít hơn; kỳ vọng ΔR² ≤ +0,009, tức không quá một nửa mức của kịch bản chính.

| Kịch bản | R² v7 → 7e | ΔR² [KTC 95%] | ΔMdAPE (điểm %) | Δ phần giữa | Δ phần trong |
|---|---|---|---|---|---|
| Đơn vị chưa thấy (chính, s42) | 0,8469 → 0,8648 | +0,0179 [+0,0134; +0,0233] | −0,61 | −0,0119 | −0,0060 |
| Chia ngẫu nhiên | 0,8875 → 0,8972 | +0,0097 [+0,0080; +0,0116] | −0,26 [−0,39; −0,12] | −0,0014 [−0,0019; −0,0009] | −0,0083 [−0,0102; −0,0066] |

Bảng 13. 7e − v7 ở hai kịch bản (phần CV).

- Giả thuyết bằng số **bị bác, sát ngưỡng**: +0,0097 so với ngưỡng +0,009. Mức tăng còn khoảng 54% của kịch bản chính.
- Phần cơ chế được ủng hộ: khi đơn vị đã có trong dữ liệu học, phần giảm ở sai số giữa đơn vị gần như mất (−0,0014 so với −0,0119), còn phần trong đơn vị vẫn giữ và lớn hơn.

⟦HÌNH: H4_van_ban_giam_sai_so.png⟧

Hình 4. Phần giảm sai số của 7e so với v7, tách phần giữa và trong đơn vị, ở kịch bản đơn vị chưa thấy và kịch bản chia ngẫu nhiên.


**Ý nghĩa.**

1. Đọc toàn bộ từ vựng có giám sát lấy được nhiều hơn hẳn vector câu: +0,0179 so với +0,0059 của v7 − v6. 7e cải thiện cả tin điển hình (MdAPE −0,61 điểm, PPE20 +2,2 điểm), trong khi v7 chủ yếu giảm sai số lớn (mục 3.14).
2. Văn bản giúp ở hai mức. Ở mọi kịch bản, nó phân biệt các tin cùng đoạn đường nhờ mô tả tài sản (phần trong đơn vị). Ở đoạn đường chưa có dữ liệu giá, nó còn thay cho thông tin vị trí: phần sai số giữa đơn vị giảm 36%, và phần này gần như biến mất khi đơn vị đã có trong dữ liệu học. Mô tả nói được điều mà mức giá khu vực, tọa độ và OSM chưa bắt được (tên khu, gần biển, đặc điểm lô). Thông tin này hợp lệ, vì mô tả có trước giá. Kết quả cùng chiều với các nghiên cứu cho thấy mô tả tin rao mang thông tin mà cột số không có (Shen & Ross, 2021; Baur và cộng sự, 2023).
3. Các phép kiểm không thấy giá lọt qua chữ, không thấy học thuộc bản trùng, và loại cách đọc "mức giá theo tên đường".
4. v8 thay v7 làm mô hình cuối nhà đất. Mức tăng lặp lại trên tập kiểm tra cuối (mục 3.17).

**Giới hạn.**

- alpha, ngưỡng tần suất cụm và số cụm tối đa không tinh chỉnh, nên kết quả có thể thấp hơn mức tốt nhất.
- Điểm Ridge của tin học đến từ mô hình học trên 4/5 tin học; điểm của tin kiểm tra đến từ mô hình học trên toàn bộ tin học. Đây là cách làm chuẩn của xếp chồng mô hình, nhưng hai loại điểm không hoàn toàn cùng phân phối.
- Các phép kiểm chỉ loại được những kiểu rò rỉ đã nêu, không chứng minh 0 rò rỉ. Văn bản đã che vẫn còn chữ chỉ quy mô ("biệt thự", "lô góc").
- Lóng chỉ đơn vị giá ("tỏi", "củ", "k") còn khoảng 130 lần trong văn bản Đà Nẵng; chúng chỉ lộ loại đơn vị, không lộ độ lớn, và phép bỏ cụm giá không đổi kết quả.
- Phần đóng góp riêng của thông tin vị trí và mô tả tài sản trong văn bản mới suy ra gián tiếp (qua kịch bản chia ngẫu nhiên), chưa tách trực tiếp.

### 3.8. Khai phá rộng trên nền v7 và phép gộp vào v8

**Mục đích.** Thử nhanh nhiều ý rẻ trong một lượt để tìm ý đáng đưa vào phép quyết định, thay vì viết spec cho từng ý. Khai phá chạy song song với 7e, trên nền v7. Đây là khám phá: không tính vào số phép thử, không ghi vào sổ kết quả; ý được đề xuất phải qua một phép quyết định ghi trước mới thành bậc mới.

**Cách làm.**

- **Kho ý:** 50 ý thuộc bốn nhóm: văn bản đã che (T), đặc trưng từ cột có sẵn (F), mô hình (M), nhiễu nhãn và mẫu học (N). Mỗi ý ghi trước phần sai số nhắm tới (giữa hay trong đơn vị) và cách kiểm cơ chế. Lọc thô còn 41 ý.
- **Hiệu chuẩn cấu hình rẻ** (400 cây, tốc độ học 0,05): v7 − v6 đạt +0,0052, nằm trong khoảng ghi trước [+0,003; +0,009], đúng dấu ở cả ba phép mốc. Hai phép giả đo sàn nhiễu.
- **Sàng lọc** (cấu hình rẻ, s42): qua khi ΔR² ≥ +0,001 và dương ở ít nhất 3/5 fold; lấy tối đa 15 ý.
- **Đủ chuẩn** (tham số v6, s42, bootstrap 1.000 lần theo nhóm đơn vị, KTC hiệu chỉnh Holm (Holm, 1979) cho nhiều phép so; s43–s46 chỉ tính điểm). Đề xuất giữ khi:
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

Bảng 14. Mười ý đủ chuẩn của khai phá, trên nền v7 (phần CV, s42; R² v7 0,8469). F06, F07, N07 tính thống kê của cột không có giá trên mọi tin phần CV, kể cả tin kiểm tra của fold; không cột nào dùng giá.

- Cả 3 ý được đề xuất đều đọc văn bản qua TF-IDF. Không ý nào ngoài nhóm văn bản qua được.
- Kiểm cơ chế: T07 khớp (giảm phần trong đơn vị −0,0075 trên tổng −0,0076). T08 và T06 không khớp với phần ghi trước là "nhắm phần trong đơn vị"; T08 giảm chủ yếu phần giữa (−0,0086).

| Phép | Loại | R² | ΔR² so với v8 [KTC 95%] | ΔMdAPE (điểm %) | ΔMAE (triệu/m²) | Δ phần giữa [KTC] | Δ phần trong [KTC] | Kết luận |
|---|---|---|---|---|---|---|---|---|
| **v9 = v8 + T06 + T07 + T08** | QĐ | 0,8648 → 0,8677 | +0,0028 [+0,0014; +0,0043] | −0,08 [−0,19; +0,05] | −0,28 [−0,44; −0,13] | −0,0003 [−0,0012; +0,0006] | −0,0026 [−0,0036; −0,0016] | **không giữ** (< 0,005) |
| v8 + T06 | PT | 0,8665 | +0,0017 [+0,0008; +0,0026] | −0,04 [−0,14; +0,08] | −0,12 [−0,21; −0,03] | −0,0007 [−0,0013; −0,0002] | −0,0010 [−0,0016; −0,0003] | có đóng góp |
| v8 + T07 | PT | 0,8653 | +0,0005 [−0,0005; +0,0015] | −0,03 [−0,13; +0,08] | −0,02 [−0,13; +0,11] | +0,0010 [+0,0004; +0,0017] | −0,0015 [−0,0023; −0,0008] | không phân biệt được với 0 |
| v8 + T08 | PT | 0,8656 | +0,0008 [−0,0001; +0,0018] | +0,01 [−0,08; +0,12] | −0,09 [−0,18; −0,00] | −0,0003 [−0,0009; +0,0003] | −0,0005 [−0,0011; +0,0001] | không phân biệt được với 0 |

Bảng 15. Phép gộp ba ý khai phá vào v8 (phần CV, s42; KTC 95% theo cặp). ΔPPE10 và ΔPPE20 của v9: +0,13 [−0,25; +0,49] và +0,20 [−0,18; +0,59] điểm %.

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

### 3.9. Giá trị của dữ liệu vị trí khi dữ liệu giá thưa (đường cong độ thưa)

**Mục đích.** Tuần 3 gợi ý rằng tọa độ, OSM và ảnh có ích nhất ở nơi thiếu giá xung quanh (báo cáo tuần 3, mục 3.3). Mục này đo trực tiếp: lặp các bậc của 2a khi dữ liệu giá ở phần học thưa dần.

**Cách làm.**

- Chỉ cắt phần học, rút theo nhóm đơn vị, lồng nhau (mức thấp là tập con của mức cao): 100%, 50%, 25%, 10%, 5%, 2%. Phần kiểm tra giữ đủ 43.187 tin ở mọi mức.
- Ở mỗi mức chạy L0, K1–K5 như 2a, cùng tham số của 2a. 35 phép phân tích: 5 dạng × 5 mức thưa (đứng riêng), K5 − K1 ở 6 mức, và 4 phép độ dốc (mức 2% trừ mức 100%).
- Kiểm: L0 và K1 ở mức 100% chạy qua mã mới khớp dự đoán của 2a, lệch 0. Độ nhạy: thêm hai seed rút (43, 44) và một cấu hình nhỏ ở mức 2%.

**Kết quả.**

| Mức | Tin học mỗi fold | Tin kiểm tra ở phường không còn tin học | R² L0 | R² K1 | R² K5 |
|---|---|---|---|---|---|
| 100% | 34,5–34,6 nghìn | 0 | 0,4452 | 0,7886 | 0,8345 |
| 50% | 15,7–17,0 nghìn | 14 | 0,4167 | 0,7694 | 0,8141 |
| 25% | 7,8–9,0 nghìn | 154 | 0,3530 | 0,7496 | 0,7935 |
| 10% | 3,2–4,4 nghìn | 1.367 | 0,2945 | 0,6874 | 0,7572 |
| 5% | 1,9–3,0 nghìn | 2.075 | 0,2395 | 0,6168 | 0,6931 |
| 2% | 0,9–1,9 nghìn | 8.012 | 0,1197 | 0,4182 | 0,6196 |

Bảng 16. R² của L0, K1, K5 ở từng mức dữ liệu giá (seed rút 42).

| Mức | 100% | 50% | 25% | 10% | 5% | 2% |
|---|---|---|---|---|---|---|
| K5 − K1 [KTC 95%] | +0,046 [0,036; 0,057] | +0,045 [0,032; 0,059] | +0,044 [0,033; 0,056] | +0,070 [0,052; 0,091] | +0,076 [0,055; 0,100] | +0,201 [0,152; 0,248] |
| Seed rút 43 / 44 | — | +0,046 / +0,053 | +0,047 / +0,044 | +0,028 / +0,035 | +0,102 / +0,079 | +0,180 / +0,188 |

Bảng 17. Phần tọa độ, OSM, ảnh và hai cờ vị trí đọc từ mô tả thêm vào mức giá khu vực (K5 − K1).

| Độ dốc (mức 2% trừ mức 100%) | ΔR² [KTC 95%] | Đọc |
|---|---|---|
| Tọa độ (K2 − L0) | +0,153 [+0,100; +0,212] | lớn hơn khi thưa |
| OSM (K3 − L0) | +0,085 [+0,024; +0,143] | lớn hơn khi thưa |
| Ảnh (K4 − L0) | +0,042 [−0,064; +0,121] | không phân biệt được với 0 |
| K5 − K1 | +0,155 [+0,105; +0,204] | lớn hơn khi thưa |

Bảng 18. Thay đổi đóng góp khi dữ liệu giá thưa từ 100% xuống 2%.

- Từ 100% xuống 25%, phần thêm vào mức giá khu vực đứng yên ở 0,044–0,046. Ở 10%, seed 42 cho 0,070 nhưng hai seed khác cho 0,028 và 0,035, nên không bền. Ở 5%, tăng rõ và bền qua 3 seed (0,076–0,102). Ở 2%, khoảng 0,18–0,20.
- Cơ chế ở mức 2%: 8.012 tin kiểm tra (19%) nằm ở phường không còn tin học nào, nên mức giá khu vực chỉ còn cấp quận; K1 − L0 tụt từ 0,34–0,40 xuống 0,30. Tọa độ và OSM vẫn có cho mọi tin, nên thay được phần đó.
- Cả 25 phép đứng riêng đều có đóng góp (KTC trên 0).

⟦HÌNH: H6_duong_cong_do_thua.png⟧

Hình 5. Mức tăng R² so với L0 của từng dạng vị trí (đường màu) và phần tọa độ, OSM, ảnh, cờ vị trí thêm vào mức giá khu vực (K5 − K1, đường đứt đen), theo phần nhóm đơn vị còn dữ liệu giá ở phần học (seed rút 42); vùng mờ là KTC 95%.

**Ý nghĩa.** Khi còn từ 25% số đoạn đường có dữ liệu giá trở lên (khoảng 8 nghìn tin học), tọa độ, OSM, ảnh và hai cờ vị trí chỉ thêm khoảng 0,045 R² vào mức giá khu vực. Khi dữ liệu giá thưa tới 5% (khoảng 2–3 nghìn tin học), phần này tăng lên khoảng 0,08–0,10; ở 2% là khoảng 0,20. Phần tăng đến từ tọa độ và OSM; ảnh vệ tinh không phân biệt được với 0. Dữ liệu vị trí ngoài vì vậy đáng giá nhất khi mở rộng sang khu vực có ít giao dịch.

**Giới hạn.** Chỉ đo kiểu thưa "thiếu hẳn một số đoạn đường", không đo kiểu "đoạn đường nào cũng có ít tin". Tham số chỉnh ở mật độ đầy đủ. Ở mức 2%, kết quả dao động mạnh giữa các seed vì chỉ còn khoảng 60 nhóm. Tọa độ giả định có ở mọi nơi.

### 3.10. Chia giá trị vị trí cho từng dạng (giá trị Shapley)

**Mục đích.** Mục 3.3 cho thấy các dạng vị trí trùng nhau gần hết, nên mức thêm của một dạng phụ thuộc thứ tự thêm: dạng vào trước nhận gần hết phần chung. Mục này chia tổng giá trị vị trí cho từng dạng bằng giá trị Shapley (Shapley, 1953), tức trung bình mức thêm của mỗi dạng qua mọi thứ tự.

**Cách làm.**

- Bốn dạng trên nền L0: mức giá khu vực (K1), tọa độ (K2), OSM 53 cột (K3), ảnh 55 cột (K4). Chạy đủ 16 tổ hợp, ở kịch bản chính và kịch bản phường chưa thấy.
- Cấu hình rẻ (tham số v6, 400 cây, tốc độ học 0,05) cho cả 16 tổ hợp, để tổ hợp nào cũng cùng cấu hình. Đối chiếu 6 mô hình có ở cả hai cấu hình (L0, K1–K5, hai kịch bản): R² bản rẻ lệch cấu hình của 2a tối đa 0,0059, và lệch gần đều nhau nên hiệu số gần như không đổi (K5 − L0: +0,387 so với +0,389).
- Phép mô tả, không tính vào số phép thử. KTC bootstrap theo nhóm đơn vị (theo phường ở kịch bản phường chưa thấy).

**Kết quả.**

| Dạng | Kịch bản chính: Shapley [KTC 95%] | Tỉ lệ | Phường chưa thấy: Shapley [KTC 95%] | Tỉ lệ |
|---|---|---|---|---|
| K1 mức giá khu vực | +0,088 [+0,083; +0,095] | 22,9% | −0,004 [−0,085; +0,098] | −0,8% |
| K2 tọa độ | +0,097 [+0,092; +0,103] | 25,2% | +0,127 [+0,087; +0,167] | 30,8% |
| K3 OSM | +0,105 [+0,096; +0,113] | 27,2% | +0,176 [+0,111; +0,239] | 42,8% |
| K4 ảnh | +0,095 [+0,089; +0,102] | 24,7% | +0,112 [+0,049; +0,156] | 27,3% |
| Tổng (cả bốn dạng so với L0) | +0,385 | 100% | +0,411 | 100% |
| Phần trùng (tổng đứng riêng − tổng) | +1,084 [+1,025; +1,148] | | +0,611 [+0,425; +0,912] | |

Bảng 19. Giá trị Shapley của bốn dạng vị trí (ΔR² so với L0, cấu hình rẻ).

⟦HÌNH: H3_shapley_vi_tri.png⟧

Hình 6. Tỉ lệ giá trị Shapley của bốn dạng vị trí ở hai kịch bản.

**Ý nghĩa.**

- Ở kịch bản chính, khoảng 3/4 tổng giá trị đứng riêng của bốn dạng là phần chung (tổng đứng riêng 1,469, gộp cả bốn chỉ 0,385). Chia công bằng thì bốn dạng gần ngang nhau (23–27%), OSM nhỉnh nhất.
- Khi phường chưa có dữ liệu giá, mức giá khu vực mất hết giá trị, còn OSM chiếm 43%. OSM mô tả "xung quanh có gì", nên chuyển được sang nơi chưa có giá; tọa độ chỉ cho biết "ở đâu", và chỉ có ích khi quanh đó đã có giá để nội suy.
- Cách đọc cũ "OSM thêm gần 0" (thang v1–v6) là do thứ tự thêm, không phải do OSM vô dụng. Kết quả này khớp với đường cong độ thưa (mục 3.9).

**Giới hạn.** Shapley chỉ là cách chia mô tả, không phải đóng góp nhân quả. Cấu hình rẻ. Kịch bản phường chưa thấy chỉ có 47 phường nên KTC rộng.

### 3.11. Căn hộ chung cư Đà Nẵng

**Mục đích.** Chung cư bị loại ở bước 2 của phễu từ tuần 1, vì đặc trưng, thang giá và ảnh vệ tinh khác nhà đất. Mục này mở rộng phạm vi sang chung cư Đà Nẵng bằng đường ống riêng. Với chung cư, vị trí là một điểm (tòa nhà của dự án), nên hỏi trực tiếp được câu "vị trí chính xác hơn có giúp không", điều nhà đất không làm được.

#### 3.11.1. Dữ liệu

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

#### 3.11.2. Đặc trưng

- Cột gốc (trên 13.655 tin sau luật B′): phòng ngủ 91,2%, phòng tắm 84,8%, hướng nhà 53,2%, hướng ban công 50,4%, số tầng 0,3%.
- Regex riêng cho chung cư (tầng của căn, hướng nhìn, pháp lý, nội thất, căn góc…), đo độ chính xác trên 50 tin gán tay. Bản 1 đạt 8/16 đặc trưng; bản 2 (50 tin mới) chỉ thêm "nội thất đầy đủ" (precision 0,88). Bộ cuối gồm 9 đặc trưng.
- Vị trí cấp dự án: tọa độ (nguồn (b)), OSM 53 cột và ảnh 55 cột tính lại tại điểm dự án; mức giá khu vực trong fold theo phường và quận.

#### 3.11.3. Thang c0–c6 và phép so nguồn tọa độ d1–d3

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

Bảng 20. Thang chung cư, kịch bản dự án chưa thấy. Bậc cuối chung cư: c3.

| Tập so (n tin) | d1 (tọa độ) | d2 (+ OSM), QĐ chính | d3 (+ ảnh), PT |
|---|---|---|---|
| E: dự án bậc 1, 2 (6.408) — phép thử | +0,005 [−0,172; +0,150] | −0,147 [−0,531; +0,180] | −0,212 [−0,624; +0,101] |
| Chỉ bậc 1 (2.713) — độ nhạy | −0,005 [−0,193; +0,149] | −0,222 [−0,693; −0,042] | −0,317 [−1,133; +0,003] |
| Bỏ 5 dự án ghi nhầm đường/phường (5.035) — phép đo | −0,036 [−0,222; +0,106] | −0,134 [−0,635; +0,184] | −0,223 [−0,778; +0,097] |
| Toàn phần CV (7.848) — mô tả | −0,020 [−0,178; +0,095] | −0,078 [−0,376; +0,168] | −0,144 [−0,452; +0,107] |

Bảng 21. ΔR² khi thay vị trí cấp đường/phường (a) bằng tọa độ dự án (b), cùng mô hình và tham số.

- Kết luận theo d2: tọa độ dự án tự động **không phân biệt được** với vị trí cấp đường/phường. Ở bậc 1, thêm OSM tại điểm dự án làm kém.
- 5 dự án có từ 10% số tin ghi đường/phường lệch xa điểm dự án; bỏ chúng ra vẫn không có mức tăng.
- Phân rã sai số (đơn vị = dự án hoặc đường × phường; 140 đơn vị): phần giữa đơn vị 56,2% [42,3; 68,1] ở c0, 55,6% [41,4; 68,0] ở c3.

#### 3.11.4. Vì sao c0 kém mốc trung bình (chẩn đoán)

**Cách làm.** Phép đo, không là phép thử: kiểm đường ống; chấm lại c0, c3 khi chia ngẫu nhiên theo nhóm tài sản (dự án đã thấy); R² trong dự án; ba mô hình đơn giản trên cột của c0; đọc tay 20 tin của 5 dự án có tổng bình phương sai số lớn nhất; bỏ tin quảng cáo rồi học lại.

**Kết quả.**

- Đường ống không lỗi: nhãn, fold, đường chạy đều khớp; 0/140 nhóm dự án nằm ở hai fold.
- Chênh lệch giữa dự án chiếm 68% phương sai của y; 32,4% nằm trong dự án.
- Với dự án mới, mốc trung bình có R² −0,019, MdAPE 20,7%; c0 −0,109 và 26,5%; c3 +0,198 và 18,6%. Với dự án đã thấy: mốc −0,000 và 20,1%; c0 +0,286 [+0,122; +0,380] và 17,4%; c3 +0,683 [+0,522; +0,783] và 8,7%.
- Ba mô hình đơn giản trên cột c0 (tuyến tính chỉ ln diện tích, tuyến tính đủ cột, LightGBM nông) đều ngang mốc: hiệu từ −0,005 đến −0,026, KTC đều chứa 0. c0 với tham số tuần 2 kém mốc 0,090.
- Đọc tay 20 tin: 16 là giá bán từng căn, 4 là giá đại diện, 0 tin sai giá hay diện tích. Mức giá cực đoan (khoảng 150 và 25–30 triệu/m²) là thật.
- 22 tin (0,28%) có giá/m² ngoài [15; 400] triệu, chiếm khoảng 11% tổng bình phương sai số; bỏ ra không đổi kết luận. Bỏ tin quảng cáo (còn 5.284 tin): c3 R² 0,191, cũng không đổi kết luận.
- Phương sai y của chung cư 0,172, nhà đất 0,524. MdAPE 18,6% của c3 nằm giữa nhà đất v1 (20,6%) và v2 (17,2%).

⟦HÌNH: fig_w4_cc_chan_doan_gia_du_an.png, chờ vẽ lại với mã dự án thay tên⟧

Hình 7. Giá/m² chung cư theo dự án (phần CV, dự án có ≥ 30 tin; hộp là p25–p75, đường đứt là trung vị toàn bộ chung cư). Tên dự án được thay bằng mã.

⟦HÌNH: fig_w4_cc_da_thay_moi.png⟧

Hình 8. Chung cư: R² (a) và MdAPE (b) của mốc trung bình, c0 và c3 khi dự án mới (chia theo dự án, kịch bản chính) và khi dự án đã thấy (chia ngẫu nhiên theo nhóm tài sản); vạch là KTC 95%.

#### 3.11.5. Văn bản cho chung cư (c3_7e)

**Cách làm.** Áp đúng cấu hình 7e lên c3 (điểm Ridge trên TF-IDF của văn bản đã che, 15 cột điều chế; từ vựng bỏ lóng giá như TP. HCM), kịch bản dự án chưa thấy, KTC theo nhóm dự án. Một phép quyết định, cùng quy tắc giữ và cùng điều khoản dừng khi ΔR² > 0,02. Ước đoán ghi trước: −0,01 đến +0,05.

**Kết quả.**

- c3_7e − c3: ΔR² **+0,0737 [+0,0125; +0,1701]** (R² 0,198 → 0,272); ΔMdAPE −0,77 [−2,44; +0,56] điểm; ΔMAE −0,65 [−1,93; +0,48] triệu/m². Vượt cận trên ước đoán.
- Vì ΔR² > 0,02, chạy bộ kiểm rò rỉ như 7e:
  - quét từ vựng đạt: không cụm giá; cụm mạnh nhất là tên dự án, mỗi tên chỉ nằm trong một fold;
  - gần trùng và tin mẫu: 0 tin;
  - phép giả (xáo văn bản giữa các tin): −0,0033 [−0,0354; +0,0258], **không đạt** quy tắc |ΔR²| ≤ 0,002.
- Theo quy tắc, **không giữ**; bậc cuối chung cư vẫn là c3. c3_7e được chấm trên tập kiểm tra cuối chỉ để mô tả, với cam kết ghi trước rằng kết quả đó không được dùng để đổi bậc cuối (mục 3.17).
- Phép giả âm, tức văn bản bị xáo làm mô hình kém đi chứ không tăng giả. Nhưng với 58 dự án, KTC của phép giả rộng khoảng ±0,03, nên phép kiểm này không đủ nhạy. Không sửa quy tắc sau khi thấy kết quả.

**Ý nghĩa.** Với chung cư, cái khó không nằm ở căn hộ mà ở dự án: trung vị giá/m² của 32 dự án lớn chênh nhau khoảng 6 lần, còn trong từng dự án thì hẹp. Khi dự án đã có trong dữ liệu học, c3 đoán khá tốt (MdAPE 8,7%). Khi dự án mới, đặc trưng của căn hộ không đoán được mức giá chung của dự án; chỉ tọa độ dự án giúp được một phần. R² của chung cư thấp còn vì phương sai giá chỉ bằng khoảng 1/3 nhà đất, nên báo kèm MdAPE và RMSE thang log. Mỗi dự án chỉ có một vector OSM/ảnh, nên mô hình cây có thể học thuộc mức giá từng dự án qua vector đó rồi đoán sai cho dự án mới; đây là cách đọc sau khi chạy, chưa kiểm. Văn bản có thể giúp (c3_7e), nhưng chưa đủ bằng chứng để giữ.

**Giới hạn.**

- Tọa độ dự án là tự động, gần đúng: bậc 2 lệch tòa thật khoảng vài chục đến vài trăm mét. d1–d3 không cải thiện, nhưng chưa loại được khả năng tọa độ chính xác sẽ giúp.
- Chỉ có khoảng 140 đơn vị, nên KTC rất rộng (độ rộng KTC của R² khoảng 0,4–0,6).
- 30,7% số tin là quảng cáo mở bán của chủ đầu tư (giá đại diện, không phải giá từng căn).
- Luật khử trùng lặp và luật gán dự án mới, nhãn đọc tay do LLM gán (người dùng đọc chéo luật gán).

### 3.12. Nhà đất TP. HCM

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
| h7 + 32 PCA văn bản đã che | 0,800 | 16,5% | h7 − h2p | +0,0146 [+0,0132; +0,0161] | **giữ** | v7 0,847 |
| h8 = h7 + cấu hình 7e | 0,8415 | 15,0% | h8 − h7 | +0,0411 [+0,0373; +0,0450] | qua quy tắc; dừng kiểm rò rỉ | v8 0,865 |
| **h8s = h8 bỏ cụm lóng giá** | 0,8414 | 15,0% | h8s − h7 | +0,0410 [+0,0373; +0,0450] | **giữ** | v8 0,865 |

Bảng 22. Thang TP. HCM (phần CV 256.354 tin) đặt cạnh Đà Nẵng. Phương sai y khác nhau (TP. HCM 0,569, Đà Nẵng 0,524), nên R² chỉ so hướng. Bậc cuối TP. HCM: h8s.

- **(i) Phân rã:** phần giữa đơn vị của h2p là 13,0% [11,5; 14,5], phần trong đơn vị 87,0%; h7: 12,5% [11,0; 14,0]. Phần giảm từ h2p sang h7 nằm chủ yếu trong đơn vị (khoảng 81%); ở Đà Nẵng, v7 − v6 chia gần đều.
- **(ii) Phường chưa thấy:**

| | Kịch bản chính | Phường chưa thấy | Mất |
|---|---|---|---|
| TP. HCM h1 | 0,710 | 0,648 | 0,062 |
| TP. HCM h2 | 0,777 | 0,728 | 0,049 |
| Đà Nẵng v1 | 0,726 | 0,222 | 0,504 |
| Đà Nẵng v2 | 0,791 | 0,362 | 0,429 |

Bảng 23. R² ở kịch bản chính và khi phường chưa thấy. Phép phân tích h2 − h1 ở phường chưa thấy: +0,080 [+0,071; +0,092].

- **(iii) Bước văn bản 7e (h8, h8s).** Áp đúng cấu hình 7e lên h7, cùng quy tắc giữ và cùng điều khoản dừng khi ΔR² > 0,02. Mốc h7 chạy lại lệch 0.
  - h8 − h7: +0,0411 [+0,0373; +0,0450]; ΔMdAPE −1,49 điểm; ΔMAE −3,82 triệu/m²; ΔPPE10 +3,00 và ΔPPE20 +4,18 điểm %. Riêng điểm Ridge đạt R² 0,747.
  - Vì ΔR² > 0,02, dừng để kiểm rò rỉ. Cổng che số của TP. HCM: chữ số 0, đơn vị rõ 0, nhưng 906 tin (0,35%) có lóng giá ngay sau con số ("tỏi" 636, "củ" 183, "k" 78, "lít" 11) mà luật che không bắt. Lớp che giữ nguyên; thay vào đó, h8s bỏ khỏi từ vựng TF-IDF mọi cụm chứa "tỏi" hoặc "lít", và các cụm "`<số>` củ", "`<số>` k" (không bỏ "củ", "k" đứng riêng, vì "Củ Chi" và "k" = "không"). h8s được ghi là ứng viên chính thức thay h8, tính thêm 1 phép thử.
  - Kiểm h8s: quét từ vựng không còn cụm số liền đơn vị giá; bỏ 1.920 tin gần trùng vẫn còn +0,0410, nhóm gần trùng chỉ chiếm 0,8% phần giảm SSE; 906 tin lóng giá chiếm 0,01%; phép giả −0,0002 [−0,0005; +0,0000], đạt.
  - h8s − h7: **+0,0410 [+0,0373; +0,0450]**, ΔMdAPE −1,50 [−1,65; −1,35]; h8s − h8 bằng 0. Giữ: **bậc cuối TP. HCM là h8s**.
  - Phân rã: 79% phần giảm nằm trong đơn vị (Δ giữa −0,0084, Δ trong −0,0326). Ở Đà Nẵng thì ngược lại: phần giữa đơn vị giảm nhiều hơn.


⟦HÌNH: fig_w4_ba_thi_truong.png⟧

Hình 9. Ba thị trường. (a) Phần sai số nằm giữa các đơn vị: Đà Nẵng v6, v7; TP. HCM h2p, h7; chung cư c3 (đơn vị = dự án). (b) R² ở kịch bản chính và khi phường chưa thấy: Đà Nẵng v1, v2; TP. HCM h1, h2. Vạch là KTC 95%.

**Ý nghĩa.**

- Ở cả hai thành phố nhà đất, phần lớn sai số nằm giữa các tin trên cùng đoạn đường (Đà Nẵng 77–79%, TP. HCM 87–88%); chung cư ngược lại (khoảng 56% nằm giữa các dự án). v6 có tọa độ và OSM còn h2p thì không, nên chỉ so hướng, không so số.
- Ở TP. HCM, mức giá khu vực gần như không hỏng khi bỏ một phường: mỗi quận có khoảng 12 phường, nên mức giá cấp quận vẫn sát. Ở Đà Nẵng, mức giá khu vực hỏng nặng (47 phường, giá trong quận chênh nhiều). Vì vậy dữ liệu vị trí ngoài (tọa độ, OSM, ảnh) quan trọng ở Đà Nẵng hơn.
- Văn bản giúp ở cả hai thành phố, và ở TP. HCM giúp cả tin điển hình (mục 3.14). Bước 7e thêm +0,041 ở TP. HCM, hơn 2 lần Đà Nẵng; một cách giải thích là mô hình nền của TP. HCM không có tọa độ, OSM hay ảnh, nên văn bản còn nhiều thông tin chưa dùng.

**Giới hạn.** TP. HCM không có tọa độ, OSM, ảnh, nên thang không trọn như Đà Nẵng. Vector câu của h7 vẫn nhúng từ văn bản còn lóng giá (906 tin, 0,35%); h8s chỉ bỏ lóng khỏi từ vựng TF-IDF. Hiệu phân rã giữa h2p và h7 chỉ so điểm, chưa có KTC. Bước 6 chỉ gắn cờ, khác Đà Nẵng.

### 3.13. Nhà đất Hà Nội

**Mục đích.** Kiểm thêm ở một thị trường thứ ba hai điều có thể khác theo thị trường: cấu trúc sai số giữa và trong đơn vị, và bước văn bản (7e) có lặp lại không. Đây là bản rút gọn, không lặp lại các câu hỏi phương pháp đã trả lời ở Đà Nẵng.

**Cách làm.**

- **Phễu:** 1.140.542 tin → 268.739 tin nhà đất (nhà 226.528, đất 42.211). Không chạm điểm dừng nào: tin sai thành phố 289 (0,056%), tin chạm trần giá/m² 457 (0,089%).
- **Tập kiểm tra cuối:** 41.458 tin (15,4%), 3.233 nhóm đơn vị, khóa trước mọi mô hình. Phần CV 227.281 tin.
- **Đặc trưng:** dùng nguyên regex của TP. HCM, không gán nhãn lại; không tọa độ, OSM, ảnh.
- **Hai bậc:** hn_nen (cột gốc, regex, hướng, tháng, mức giá khu vực, tham số v6) và hn_7e (hn_nen + cấu hình 7e, từ vựng bỏ lóng giá như h8s). Một phép quyết định, quy tắc như 7e, kể cả điều khoản dừng khi ΔR² > 0,02. Không làm bậc vector câu (PCA) và kịch bản phường chưa thấy.
- **Kiểm tay:** 30 tin đọc địa chỉ: 24 khớp, 4 không rõ, 2 khác phường cùng quận, 0 khác thành phố.

**Kết quả.**

| Bậc | R² | MdAPE | Phần giữa đơn vị (G*) | Phép so | ΔR² [KTC 95%] | Kết luận |
|---|---|---|---|---|---|---|
| hn_nen | 0,7508 | 17,72% | 18,3% | — | — | — |
| **hn_7e** | 0,8142 | 14,82% | 12,9% | hn_7e − hn_nen | **+0,0634 [+0,0532; +0,0764]** | **giữ** |

Bảng 24. Thang Hà Nội (phần CV 227.281 tin, s42). Bậc cuối Hà Nội: hn_7e.

- hn_7e − hn_nen: ΔMdAPE −2,90 [−3,19; −2,63] điểm; ΔMAE −11,09 [−12,80; −9,74] triệu/m²; ΔPPE10 +5,38 và ΔPPE20 +7,77 điểm %. Δ phần giữa −0,0217; Δ phần trong −0,0417.
- Vì ΔR² > 0,02, chạy đủ bộ kiểm rò rỉ: quét từ vựng không có cụm số liền đơn vị giá; 261 tin gần trùng và 53 tin mẫu chiếm 0% phần giảm SSE; phép giả +0,0000 [−0,0006; +0,0009]. Có 306 tin lóng giá (0,13%); các cụm này đã bị bỏ khỏi từ vựng.

⟦ĐIỀN: bậc vector câu hn_pca và hn_pca_7e (phép phân tích, chạy sáng 27/11)⟧

**Ý nghĩa.**

- Bước văn bản lặp lại ở thị trường thứ ba. Đặt cạnh nhau, mức tăng lớn dần khi mô hình nền nghèo thông tin vị trí: Đà Nẵng +0,018 (nền có tọa độ, OSM, ảnh và vector câu), TP. HCM +0,041 (nền có vector câu, không tọa độ), Hà Nội +0,063 (nền không có văn bản, không tọa độ). Không so thẳng R² giữa các thành phố, vì phương sai giá khác nhau (Hà Nội 0,477).
- Nếu cộng cả bước vector câu ở Đà Nẵng và TP. HCM để so cùng điều kiện với Hà Nội, phần văn bản thêm khoảng +0,024 ở Đà Nẵng và khoảng +0,056 ở TP. HCM.

**Giới hạn.** Độ chính xác của regex chưa đo trên Hà Nội. Mẫu kiểm địa chỉ chỉ có một lượt đọc, do LLM làm từ hiểu biết sẵn có, không tra bản đồ và không có người đọc chéo; với 30 tin, phép kiểm chỉ bắt được lỗi khóa vị trí khá phổ biến. Không có phép đếm gần trùng theo vector câu.

### 3.14. Chỉ số sai số ngoài R² và khoảng dự đoán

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

Bảng 25. Sai số trên thang giá gốc. Hàng hiệu: KTC 95% theo cặp; in đậm là KTC không chứa 0.

- MdPE theo 10 nhóm giá dự đoán (nhóm thấp nhất → cao nhất): v6 +1,4 → −5,1%; v7 +1,3 → −4,3%; h2p −2,8 → −1,3%; h7 −3,0 → −0,9%; c3 +0,9 → +20,7% và +34,5% ở hai nhóm cao nhất.
- **v8** (từ dự đoán ngoài fold, không học lại): MAE 19,83, MdAE 10,36, RMSE 40,11 triệu/m²; MdAPE 12,84%; MdPE −0,33%; tỉ lệ < 10% 40,7%, < 20% 68,5%. So với v7: MdAE −0,47 [−0,64; −0,29], RMSE −2,81 [−3,97; −1,78] triệu/m²; MdPE không đổi. MdPE theo 10 nhóm giá đi từ +0,2% ở nhóm rẻ nhất xuống −3,1% ở nhóm đắt nhất (v7: +1,3% → −4,3%), tức v8 bớt đoán thấp ở nhóm giá cao.

**Khoảng dự đoán của v8** (phép đo; cùng cách với v6; phần CV, 5 fold s42; KTC theo nhóm đơn vị):

| Mô hình | Cách | Mức | Độ phủ [KTC 95%] | Hụt dưới / trên | Độ rộng trung vị (% giá đoán) | Winkler |
|---|---|---|---|---|---|---|
| v6 | T0 | 90% | 83,7% [82,3; 85,0] | 7,6% / 8,7% | 67,7% | 1,370 |
| v6 | U0 | 90% | 90,9% [89,9; 91,8] | 4,5% / 4,6% | 92,8% | 1,317 |
| v8 | T0 | 90% | 85,5% [84,4; 86,6] | 6,8% / 7,7% | 65,8% | 1,210 |
| v8 | U0 | 90% | 90,7% [89,8; 91,6] | 4,7% / 4,6% | 82,7% | 1,184 |
| v6 | T0 | 80% | 70,7% [69,1; 72,3] | 13,9% / 15,5% | 45,9% | 1,038 |
| v6 | U0 | 80% | 81,2% [79,9; 82,6] | 9,5% / 9,3% | 63,2% | 1,009 |
| v8 | T0 | 80% | 73,0% [71,7; 74,3] | 13,0% / 14,0% | 45,6% | 0,928 |
| v8 | U0 | 80% | 81,4% [80,2; 82,6] | 9,3% / 9,2% | 57,9% | 0,914 |

Bảng 26. Khoảng dự đoán T0, U0 của v6 và v8 trên phần CV. Winkler càng nhỏ càng tốt (phạt cả độ rộng lẫn việc trượt khỏi khoảng).

- Trên phần CV, U0 phủ đúng mức danh nghĩa với cả v6 và v8, và với v8 hẹp hơn (độ rộng trung vị 82,7% so với 92,8% giá đoán ở mức 90%). T0 phủ thiếu, nhưng với v8 thiếu ít hơn v6.
- Khoảng vẫn rộng: ở mức 90%, khoảng của U0 rộng khoảng 4/5 giá đoán. Đủ để sàng lọc, chưa đủ để định giá từng căn. Kết quả trên tập kiểm tra cuối ở mục 3.17.


⟦HÌNH: fig_w4_mdpe_nhom_gia.png⟧

Hình 10. MdPE theo 10 nhóm giá/m² dự đoán: (a) Đà Nẵng nhà đất v6, v7, v8; (b) TP. HCM h7; (c) chung cư c3. Trục dọc riêng cho từng ô; vạch là KTC 95%.

**Ý nghĩa.** Mức tăng R² của v7 (+0,006) đến từ việc giảm sai số lớn (MAE −0,27, RMSE −0,76 triệu/m²); tin điển hình không tốt hơn (MdAE, MdAPE, tỉ lệ < 10% và < 20% không đổi). Ở TP. HCM, văn bản cải thiện cả tin điển hình: MdAPE −0,26 điểm, thêm 0,8 điểm % số tin sai dưới 20%. Nhà đất Đà Nẵng có xu hướng đoán thấp ở nhóm giá cao (khoảng −4 đến −5%). Chung cư bị đoán quá cao mạnh ở nhóm giá dự đoán cao nhất, khớp với việc khó đoán mức giá của dự án mới.

**Giới hạn.** Không hiệu chỉnh độ lệch khi đổi từ thang log về thang gốc, nên MdPE âm nhẹ một phần do cách đổi. KTC của c3 rất rộng (ít dự án).

### 3.15. Kịch bản tin tương lai và độ trôi theo thời gian

**Mục đích.** Tập kiểm tra cuối được chọn theo nhóm đơn vị, không theo thời gian, nên không trả lời được câu gần với cách dùng thật nhất: học đến hôm nay, đoán tin đăng tháng sau thì sai bao nhiêu. Trước đây kịch bản này mới đo cho v6 (báo cáo tuần 3; đính chính ở mục 4).

**Cách làm.** Học trên tin đăng đến 31/12/2025, kiểm tra trên tin từ 01/01/2026; dùng bản đính chính (bỏ 272 tin có bản sao ở phần học, còn 11.273 tin). Chạy v6, v7, v8 cùng cấu hình; v6 tính lại khớp dự đoán cũ, lệch 0. Một phép phân tích; ước đoán ghi trước cho v8 − v7: +0,005 đến +0,012.

**Kết quả.**

| Mô hình | R² | MdAPE | Tỉ lệ < 10% | Tỉ lệ < 20% |
|---|---|---|---|---|
| v6 | 0,8818 | 11,41% | 45,4% | 73,1% |
| v7 | 0,8807 | 11,93% | 43,1% | 71,9% |
| v8 | 0,8895 | 11,55% | 44,7% | 73,2% |

Bảng 27. Kịch bản tin tương lai (11.273 tin kiểm tra, từ 01/2026).

- v8 − v7: +0,0087 [+0,0060; +0,0121], trong khoảng ước đoán. v8 − v6: +0,0077 [+0,0040; +0,0124]. v7 − v6: −0,0010 [−0,0031; +0,0013].
- Trên tin điển hình, v8 không hơn v6: MdAPE 11,55% so với 11,41%, tỉ lệ < 10% 44,7% so với 45,4%. Ở kịch bản này, phần lợi của văn bản nằm ở các tin sai lớn.
- **MdPE theo tháng kiểm tra:** cả ba mô hình đều đoán thấp, và đoán thấp dần theo thời gian. Với v8: −2,8% ở tháng 1, −3,4% ở tháng 2, −5,2% ở tháng 3/2026.

⟦HÌNH: H5_tin_tuong_lai.png⟧

Hình 11. MdPE theo tháng kiểm tra của v6, v7, v8 (kịch bản tin tương lai).

**Ý nghĩa.**

- Kịch bản này dễ hơn kịch bản chính, vì phần lớn tin tháng sau nằm trên đoạn đường đã có giá trong dữ liệu học; R² cỡ 0,88–0,89, MdAPE khoảng 11,5%.
- Văn bản vẫn giúp, nhưng ít hơn kịch bản chính (+0,0087 so với +0,0179), khớp với phép chia ngẫu nhiên (mục 3.7): khi vị trí đã biết, văn bản chủ yếu còn phần mô tả tài sản.
- Giá rao tăng đều trong mẫu (tháng đăng tin đứng thứ hai trong SHAP của v8), nên mô hình học đến một thời điểm sẽ đoán thấp dần, khoảng thêm 1 điểm % mỗi tháng. Dùng thật cần học lại định kỳ hoặc cộng một chỉ số xu hướng giá.

**Giới hạn.** Chỉ có 3 tháng kiểm tra. Mô hình vẫn đã học trên các bản gần trùng chưa bắt được (mục 4). Xu hướng là của giá rao, chưa chắc là của giá giao dịch.

### 3.16. Rà soát độc lập trước khi mở tập kiểm tra cuối

**Mục đích.** Đọc lại toàn bộ mã, số và câu chữ trước khi mở tập kiểm tra cuối, vì sau khi mở thì không sửa được nữa.

**Cách làm và kết quả.**

- Không có lỗi loại [A] (đổi kết luận) hay [B] (đổi số); 8 điểm loại [C] (câu chữ hoặc kiểm thêm), đã xử lý.
- Kiểm thêm độ bền của v7 − v6 qua 5 lần chia (mục 3.5): KTC > 0 và ΔR² ≥ 0,005 ở 4/4 lần chia dự phòng.
- Đếm tin gần trùng giữa phần học và phần kiểm tra (cos vector văn bản đã che ≥ 0,97 và diện tích lệch ±1%): nhà đất 0,67% số tin, bỏ ra v7 0,8469 → 0,8466, v7 − v6 không đổi; TP. HCM 0,75% số tin, h7 không đổi. Trên tập kiểm tra cuối: 82 tin nhà đất (1%), bỏ ra R² v8 gần như không đổi (mục 3.17).
- Sửa câu chữ: rò rỉ của kịch bản tin tương lai là "ít nhất" 0,002 (mục 4); độ nhạy 2 của 2c đọc là lệch so với trung bình đơn vị (mục 3.4); số phép thử đếm từ tuần 3 (mục 3.1).

- **Kiểm toán mã của 7e** (một phiên riêng, chỉ đọc mã và log): TF-IDF và Ridge của mỗi fold ngoài chỉ khớp trên tin học của fold đó; điểm của tin học lấy từ fold trong theo nhóm đơn vị, không tin nào được chấm bởi mô hình đã học chính nó; văn bản đưa vào là bản đã che (cả tiêu đề và mô tả); 15 cột điều chế không dùng giá; bootstrap dùng chung bộ trọng số cho các mô hình so cặp; không chỗ nào đọc tập kiểm tra cuối. Không thấy rò rỉ. Các điểm nhỏ được nêu (từ lóng chưa che, thiếu vài assert ở phân rã, chưa có KTC cho hiệu phần giữa) đã xử lý hoặc ghi vào giới hạn.
- **Giá trị hợp nhất so với regex** (việc hứa ở tuần 3, chỉ đếm, không chạy mô hình): trong 37 ca giá trị hợp nhất lệch nhãn mà regex không lệch, 29 ca là cột gốc có giá trị mà mô tả không nhắc. Nhãn chỉ đọc mô tả, nên các ca này bị tính là "đọc thừa" dù có thể đúng: đây là lỗi đo. Mâu thuẫn thật giữa cột gốc và mô tả chỉ có 5 ca, nằm ở 3/50 tin. Trên toàn phần CV, tối đa 9,73% số tin có ít nhất một đặc trưng mà hai nguồn khác nhau. Không đổi thứ tự ưu tiên cột gốc trước, regex sau; ý "thêm cờ hai nguồn lệch nhau" đã được thử trong khai phá (F13) và không qua.

**Ý nghĩa.** Kết luận của tuần 4 không đổi sau rà soát; mức tăng của văn bản không phụ thuộc lần chia s42 và không do tin gần trùng.

**Giới hạn.** Rà soát do một phiên khác của cùng công cụ làm, không phải người thứ hai. Rà soát làm trước 7e và khai phá rộng; các mục sau có phép kiểm riêng (kiểm trung thực, học thuộc, độ bền, kiểm chuyển code, kiểm toán mã 7e).

### 3.17. Tập kiểm tra cuối

**Mục đích.** Chấm một lần, trên dữ liệu chưa phiên nào nhìn thấy, mọi mô hình trong danh sách đã ghi trước, để có ước lượng không bị ảnh hưởng bởi các lựa chọn đã làm trên phần CV.

**Cách làm.**

- **Đóng băng** (commit 04fd1b2, decision_log điểm 388): danh sách chấm, mô hình cuối và mã. Trước khi đóng băng, mọi phần chấm đã chạy thử trên phần CV và khớp dự đoán ngoài fold đã lưu (lệch ≤ 8,9e-16).
- **Danh sách chấm:** Đà Nẵng nhà đất v1, v3, v6, v7, v8 và các cặp liền kề, khoảng T0/U0 trên v6 và v8; chung cư c3 và c3_7e (chỉ mô tả); TP. HCM h7, h8s; Hà Nội hn_nen, hn_7e.
- **Cam kết ghi trước khi chấm** (điểm 397): sau khi mở không đổi mô hình hay bậc cuối; chỉ sửa lỗi cơ học của phần chấm và phải ghi rõ (không có lỗi nào phải sửa); mọi số đều báo, kể cả số xấu; kết quả của c3_7e không dùng để đổi bậc cuối chung cư.
- **Chấm:** văn bản tập khóa được che bằng cùng luật, cổng tự động của cả bốn phần đều bằng 0. Vector câu của tập khóa TP. HCM dùng lại bản nhúng ngày 25/11, sau khi kiểm cùng danh sách tin, cùng md5 văn bản đã che và cùng cấu hình nhúng (điểm 396). Mỗi mô hình học trên toàn phần CV rồi đoán tập khóa. KTC bootstrap 1.000 lần theo nhóm đơn vị (chung cư theo nhóm dự án).

**Kết quả.**

| Khu vực | Mục | n CV / tập khóa | R² CV | R² tập khóa [KTC 95%] | MdAPE CV | MdAPE tập khóa [KTC 95%] |
|---|---|---|---|---|---|---|
| Đà Nẵng nhà đất | v1 | 43.187 / 8.324 | 0,7260 | 0,7563 [0,7224; 0,7849] | 20,59% | 19,65% [18,36; 20,77] |
| | v3 | | 0,8232 | 0,8564 [0,8322; 0,8755] | 14,90% | 13,24% [12,40; 14,12] |
| | v6 | | 0,8410 | 0,8725 [0,8534; 0,8878] | 13,38% | 11,89% [11,15; 12,61] |
| | v7 | | 0,8469 | 0,8799 [0,8631; 0,8938] | 13,45% | 11,67% [10,95; 12,50] |
| | **v8** | | 0,8648 | **0,8984 [0,8846; 0,9094]** | 12,84% | **11,17% [10,63; 11,76]** |
| | v8 − v7 | | +0,0179 | +0,0185 [+0,0134; +0,0241] | −0,61 | −0,51 [−0,96; −0,07] |
| Chung cư | mốc trung bình | 7.848 / 1.585 | −0,0190 | −0,0027 [−0,3330; −0,0001] | 20,66% | 28,85% [20,63; 40,24] |
| | **c3** | | 0,1982 | **0,5056 [−0,0422; 0,6681]** | 18,59% | **19,14% [14,95; 27,95]** |
| | c3_7e (mô tả) | | 0,2719 | 0,5936 [0,2045; 0,7067] | 17,81% | 16,92% [13,26; 23,90] |
| | c3_7e − c3 | | +0,0737 | +0,0880 [+0,0298; +0,2441] | −0,78 | −2,23 [−4,66; −0,65] |
| TP. HCM | h7 | 256.354 / 50.213 | 0,8004 | 0,8056 [0,7903; 0,8205] | 16,54% | 16,62% [16,01; 17,25] |
| | **h8s** | | 0,8414 | **0,8486 [0,8372; 0,8590]** | 15,04% | **14,88% [14,42; 15,33]** |
| | h8s − h7 | | +0,0410 | +0,0429 [+0,0378; +0,0485] | −1,50 | −1,74 [−2,03; −1,47] |
| Hà Nội | hn_nen | 227.281 / 41.458 | 0,7508 | 0,7661 [0,7389; 0,7900] | 17,72% | 17,55% [17,12; 18,07] |
| | **hn_7e** | | 0,8142 | **0,8283 [0,8083; 0,8459]** | 14,82% | **14,52% [14,21; 14,85]** |
| | hn_7e − hn_nen | | +0,0634 | +0,0622 [+0,0536; +0,0721] | −2,90 | −3,03 [−3,37; −2,72] |

Bảng 28. Phần CV đặt cạnh tập kiểm tra cuối. Bậc cuối in đậm. Hàng hiệu: MdAPE tính bằng điểm %. Các cặp v3 − v1, v6 − v3, v7 − v6 trên tập khóa: +0,1001, +0,0162, +0,0074 (CV: +0,0973, +0,0177, +0,0059).

⟦HÌNH: H1_bac_thang_da_nang.png⟧

Hình 12. Đà Nẵng nhà đất: R² và MdAPE của v1, v3, v6, v7, v8 trên phần CV và tập kiểm tra cuối; vạch là KTC 95%.

⟦HÌNH: H2_ba_thanh_pho.png⟧

Hình 13. Mức tăng R² nhờ văn bản ở ba thành phố: Đà Nẵng v6 → v8, TP. HCM h2p → h8s, Hà Nội hn_nen → hn_7e; phần CV và tập kiểm tra cuối. h2p không nằm trong danh sách chấm, nên TP. HCM chỉ có số CV (trên tập khóa, h7 → h8s thêm +0,043). Mô hình nền của Đà Nẵng đã có tọa độ, OSM và ảnh.

| Mô hình | Cách | Mức | Độ phủ CV | Độ phủ tập khóa [KTC 95%] | Độ rộng trung vị CV / tập khóa (% giá đoán) |
|---|---|---|---|---|---|
| v6 | T0 | 90% | 83,7% | 87,0% [84,5; 88,9] | 67,7 / 67,6 |
| v6 | U0 | 90% | 90,9% | 92,3% [90,5; 93,7] | 92,8 / 90,0 |
| v8 | T0 | 90% | 85,5% | 89,0% [87,3; 90,3] | 65,8 / 65,3 |
| v8 | U0 | 90% | 90,7% | 93,2% [91,8; 94,2] | 82,7 / 80,7 |
| v8 | T0 | 80% | 73,0% | 78,3% [76,2; 80,1] | 45,6 / 45,6 |
| v8 | U0 | 80% | 81,4% | 84,7% [82,8; 86,2] | 57,9 / 56,3 |

Bảng 29. Khoảng dự đoán trên tập kiểm tra cuối (Đà Nẵng nhà đất).

| Khu vực | Mô hình | Phần giữa đơn vị: CV | Tập khóa [KTC 95%] |
|---|---|---|---|
| Đà Nẵng nhà đất | v6 | 22,7% | 35,3% [29,9; 41,7] |
| | v7 | 21,4% | 32,7% [27,7; 38,3] |
| | v8 | 15,5% | 24,1% [19,8; 29,1] |
| Chung cư | c3 | 56,7% | 60,0% [39,1; 76,6] |
| TP. HCM | h7 | 12,5% | 16,0% [14,2; 17,9] |
| | h8s | 10,4% | 13,5% [11,7; 15,3] |
| Hà Nội | hn_nen | 18,3% | 18,6% [16,1; 21,2] |
| | hn_7e | 12,9% | 12,6% [10,3; 15,0] |

Bảng 30. Tỉ lệ sai số nằm giữa các đơn vị (G*), phần CV và tập kiểm tra cuối.

**Vì sao R² tập khóa Đà Nẵng cao hơn phần CV** (phép đo, chỉ đọc file, điểm 399):

- Không do tách sai: 0% tin tập khóa có đơn vị (đường × phường) xuất hiện trong phần CV, ở cả ba thành phố. 100% có phường xuất hiện trong phần CV, đúng thiết kế.
- Không do phương sai giá: phương sai của y ở tập khóa (0,456) còn thấp hơn phần CV (0,524), tức kéo R² xuống. Chênh lệch nằm ở sai số: MSE thang log của v8 là 0,046 ở tập khóa, so với 0,071 ở phần CV.
- R² của v8 ở 5 fold CV dao động 0,848–0,879; tập khóa cao hơn fold tốt nhất 0,019.
- Khoảng 1/5 chênh lệch do cách chọn tập khóa: luật chọn bỏ những nhóm làm vượt 20% số tin của phường (decision_log điểm 4). Tập khóa không có nhóm đơn vị nào trên 300 tin, chỉ 4% tin nằm trong nhóm 101–300 tin (phần CV 29%), và gần như không có shophouse (9 tin, phần CV 830). Nhóm lớn và shophouse đều khó đoán hơn.
- Phần còn lại hợp với việc mô hình học trên toàn phần CV (nhiều hơn 25% so với mỗi fold) cộng biến động mẫu; muốn tách hai phần này phải học lại mô hình, chưa làm.
- Tin gần trùng giữa phần CV và tập khóa: 82 tin (1%); bỏ ra, R² v8 0,8984 → 0,8978.

**Ý nghĩa.**

- **Mức tăng của văn bản lặp lại trên dữ liệu chưa từng thấy**, gần như y hệt phần CV, ở cả ba thành phố: +0,019 (Đà Nẵng), +0,043 (TP. HCM), +0,062 (Hà Nội). Đây là kết quả vững nhất của báo cáo.
- **Mức tuyệt đối nên báo theo khoảng.** Đà Nẵng: R² 0,865 (CV, thận trọng) đến 0,898 (tập khóa), MdAPE 11–13%. TP. HCM và Hà Nội: phần CV và tập khóa gần nhau.
- **Chung cư:** R² 0,51 nhưng KTC từ −0,04 đến 0,67, tức gần như không kết luận được. c3_7e cao hơn c3 cả trên tập khóa (+0,088), nhưng theo cam kết, bậc cuối vẫn là c3.
- **Khoảng dự đoán:** trên tập khóa, T0 phủ gần đúng (89,0% ở mức 90%) và hẹp hơn, còn U0 phủ dư (93,2%). Kết quả này ngược với phần CV. Không đổi phương pháp sau khi xem số; báo cả hai.
- **Sai số giữa đơn vị:** ở Đà Nẵng, tỉ lệ phần giữa đơn vị trên tập khóa cao hơn phần CV (v8: 24,1% so với 15,5%). Một phần là vì sai số trong đơn vị nhỏ hơn hẳn; thứ tự v6 > v7 > v8 giữ nguyên.

**Giới hạn.** Tập khóa chỉ mở một lần, nên không có ước lượng thứ hai. Tập khóa Đà Nẵng "dễ" hơn phần CV do cách chọn. Tập khóa chia theo đơn vị, không theo thời gian (kịch bản thời gian ở mục 3.15). MdPE của v8 trên tập khóa dương (+0,6%), khác phần CV (âm).

### 3.18. Tổng hợp các phép thử và bậc cuối

Bảng 31 gồm mọi phép thử trình bày trong báo cáo này, xếp theo thị trường.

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
| Độ thưa (35 phép) | Tọa độ, OSM, ảnh khi dữ liệu giá thưa dần | PT | L0, K1 | K5 − K1: +0,046 (100%) đến +0,201 (2%) | 34/35 KTC > 0; độ dốc của ảnh không phân biệt được với 0 |
| 7e, chia ngẫu nhiên | Văn bản khi đơn vị đã thấy | PT | v7 | +0,0097 [+0,0080; +0,0116] | có đóng góp; giả thuyết ≤ +0,009 bị bác sát ngưỡng |
| c3_7e | Văn bản cho chung cư | QĐ | c3 | +0,0737 [+0,0125; +0,1701] | không giữ (phép giả không đạt) |
| h8 | Cấu hình 7e (TP. HCM) | QĐ | h7 | +0,0411 [+0,0373; +0,0450] | qua quy tắc; thay bằng h8s |
| h8s | Như h8, bỏ cụm lóng giá | QĐ | h7 | +0,0410 [+0,0373; +0,0450] | **giữ** |
| hn_7e | Cấu hình 7e (Hà Nội) | QĐ | hn_nen | +0,0634 [+0,0532; +0,0764] | **giữ** |
| Tin tương lai: v8 − v7 | Văn bản khi đoán tin các tháng sau | PT | v7 | +0,0087 [+0,0060; +0,0121] | có đóng góp |

Bảng 31. 81 phép thử trong báo cáo này: 31 của tuần 4 trước rà soát độc lập (12 + 2 + 4 + 6 + 3 + 4) và 50 sau đó (7e 3, mức giá theo tên đường 2, phép gộp 4, đường cong độ thưa 35, h8 và h8s 2, chia ngẫu nhiên 1, Hà Nội 1, chung cư 1, tin tương lai 1). Cộng 12 phép của tuần 3, tổng 93.

⟦HÌNH: fig_w4_tong_hop_phep_thu.png⟧

Hình 14. Chín phép quyết định nhắm cải thiện mô hình cuối nhà đất Đà Nẵng từ tuần 3: mỗi dòng là ΔR² so với nền của phép đó, vạch là KTC 95%; đường dọc ở 0 và ở ngưỡng giữ 0,005; ký hiệu theo kết luận. Hai dòng trên cùng là phép của tuần 3.

**Bậc cuối.**

| Thị trường | Bậc cuối | R² phần CV | MdAPE phần CV | R² tập khóa [KTC 95%] | MdAPE tập khóa |
|---|---|---|---|---|---|
| Nhà đất Đà Nẵng | v8 | 0,8648 | 12,84% | 0,8984 [0,8846; 0,9094] | 11,17% |
| Chung cư Đà Nẵng | c3 | 0,198 | 18,59% | 0,506 [−0,042; 0,668] | 19,14% |
| Nhà đất TP. HCM | h8s | 0,8414 | 15,04% | 0,8486 [0,8372; 0,8590] | 14,88% |
| Nhà đất Hà Nội | hn_7e | 0,8142 | 14,82% | 0,8283 [0,8083; 0,8459] | 14,52% |

Bảng 32. Bậc cuối của bốn phần (ba thị trường nhà đất và chung cư Đà Nẵng), trên phần CV và tập kiểm tra cuối (mục 3.17).

**Ý nghĩa.** Từ tuần 3, trong chín phép quyết định nhắm cải thiện mô hình cuối nhà đất, chỉ hai phép dùng văn bản được giữ: vector mô tả (v7) và điểm Ridge trên TF-IDF (v8). Các cách đổi thuật toán, thêm hoặc bớt cột trên cùng dữ liệu, và chồng thêm ý văn bản lên v8 đều không qua quy tắc (Hình 14). Ở chung cư, chỉ tọa độ dự án được giữ. Ở TP. HCM và Hà Nội, bước văn bản được giữ, với mức tăng lớn hơn Đà Nẵng. Trên tập kiểm tra cuối, mức tăng của văn bản lặp lại ở cả ba thành phố.

## 4. Đính chính so với báo cáo tuần 3

**Kịch bản tin tương lai.** Có 259 nhóm tài sản có tin ở cả phần học (đăng đến 31/12/2025) và phần kiểm tra (từ 01/01/2026). Bỏ 272/11.545 tin (2,36%) thuộc các nhóm này khỏi phần kiểm tra, không học lại mô hình:

| | Phần kiểm tra cũ (n = 11.545) | Bỏ tin có bản sao (n = 11.273) | Hiệu |
|---|---|---|---|
| R² v2 | 0,8697 | 0,8680 | −0,0017 |
| R² v3 | 0,8714 | 0,8697 | −0,0017 |
| R² v4 | 0,8738 | 0,8721 | −0,0017 |
| R² v6 | 0,8836 | 0,8818 | −0,0018 |
| ΔR² tọa độ (v3 − v2) | +0,0017 [−0,0005; +0,0041] | +0,0017 [−0,0006; +0,0040] | 0,0000 |
| ΔR² OSM (v4 − v3) | +0,0024 [+0,0008; +0,0040] | +0,0024 [+0,0007; +0,0040] | 0,0000 |

Bảng 33. Kịch bản tin tương lai trước và sau khi bỏ tin có bản sao ở phần học.

Rò rỉ làm R² của kịch bản tin tương lai cao hơn **ít nhất** 0,002: phép đo chỉ bỏ bản sao đã biết, còn bản gần trùng chưa bắt được có thể làm phần rò rỉ lớn hơn. Kết luận về tọa độ và OSM (mục 3.3 tuần 3) không đổi. Giới hạn: mô hình vẫn đã học trên các bản sao, vì không học lại.

Rà soát độc lập (mục 3.16) không tìm thấy lỗi nào khác làm đổi số hay kết luận của báo cáo tuần 3.

**Đính chính trong tuần.** Cách đọc "mức tăng của 7e chủ yếu là mức giá theo tên đường, xuyên qua ranh phường" đã được ghi rồi bác bỏ bằng phép phân tích (mục 3.7, Bảng 11). Mức giá theo tên đường chỉ lấy lại khoảng 7% mức tăng.

## 5. Vướng mắc và giới hạn

Các giới hạn ở mục 5 của báo cáo tuần 2 và tuần 3 vẫn giữ nguyên. Dưới đây chỉ gồm điểm mới của tuần 4.

- **Dữ liệu là giá rao, không phải giá giao dịch.** Mọi kết luận về độ chính xác là so với giá rao.
- **Các dạng vị trí trùng nhau gần hết.** Mức tăng của một dạng ở thang v1–v6 phụ thuộc thứ tự thêm; giá trị Shapley chia lại công bằng hơn nhưng chỉ là mô tả, không phải nhân quả (mục 3.3, 3.10).
- **Sai số còn lại của v6 chưa giải thích được bằng rao lệch giá.** 2c âm tính (mục 3.4).
- **Văn bản (v7, v8):** các phép kiểm chỉ loại được những kiểu rò rỉ đã nêu, không chứng minh 0 rò rỉ. Lóng giá lọt qua lớp che ở TP. HCM (906 tin) và Hà Nội (306 tin) đã được bỏ khỏi từ vựng, nhưng vector câu của TP. HCM vẫn nhúng từ văn bản còn lóng. Phần đóng góp riêng của vị trí và của mô tả tài sản trong văn bản mới suy ra gián tiếp (mục 3.7, 3.12, 3.13).
- **Gần trần trên dữ liệu hiện có:** bốn cách tinh chỉnh v7 không qua; ngoài văn bản, không ý nào của khai phá rộng qua; chồng thêm ý văn bản lên v8 chỉ được +0,0028 (mục 3.6, 3.8).
- **Chung cư:** mức giá riêng của dự án mới gần như không đoán được từ dữ liệu hiện có; chỉ khoảng 140 đơn vị nên KTC rất rộng, kể cả trên tập kiểm tra cuối; phép giả không đủ nhạy để kết luận về văn bản (mục 3.11).
- **TP. HCM, Hà Nội:** không có tọa độ, OSM, ảnh; Hà Nội không có bậc vector câu, chưa đo độ chính xác regex, và khóa địa chỉ chỉ được LLM đọc 30 tin (mục 3.12, 3.13).
- **Khoảng dự đoán:** rộng khoảng 2/3 đến 4/5 giá đoán ở mức 90%; T0 và U0 cho kết quả ngược nhau giữa phần CV và tập kiểm tra cuối (mục 3.14, 3.17).
- **Theo thời gian:** giá rao tăng đều trong mẫu; mô hình học đến một thời điểm đoán thấp dần khoảng 1 điểm % mỗi tháng. Tập kiểm tra cuối chia theo đơn vị nên không đo được điều này (mục 3.15).
- **Tập kiểm tra cuối Đà Nẵng dễ hơn phần CV** do cách chọn (ít nhóm đơn vị lớn, gần như không có shophouse). Số CV là ước lượng thận trọng hơn (mục 3.17).

## 6. Kế hoạch tuần tiếp theo

**Kế hoạch tuần 3 → trạng thái.**

| Việc trong kế hoạch tuần 3 (mục 6) | Trạng thái ở tuần 4 |
|---|---|
| 1. Sửa và kiểm từng cột OSM, ảnh (Phụ lục A tuần 3) | OSM: làm ở 7a (sửa định nghĩa chợ/siêu thị, khử trùng lặp đối tượng, tổng tiện ích 10 nhóm; kiểm bằng mắt 6 đơn vị): không giữ (mục 3.6). Phần cần tải thêm dữ liệu OSM không làm. Ảnh: không sửa riêng từng cột, vì giá trị của ảnh đã đo ở 2a, đường cong độ thưa và Shapley (mục 3.3, 3.9, 3.10) |
| 2. Đo trực tiếp đóng góp của vị trí | Đã làm: 2a (mục 3.3) |
| 3. Xin ý kiến mentor về hướng tiếp theo (vị trí nhỏ hơn đơn vị; OSM/ảnh khi dữ liệu thưa) | ⟦ĐIỀN: người dùng tự viết phần ý kiến mentor⟧. Vị trí nhỏ hơn đơn vị: làm gián tiếp qua văn bản (mục 3.7); OSM, ảnh khi dữ liệu thưa: mục 3.9 |
| 4. Google Open Buildings | Không làm: cần tải dữ liệu; là đặc trưng cấp đơn vị nên bị trần chặn; các sửa OSM ở 7a đã không qua |
| 5. Xác nhận quyền dùng bộ ảnh 0,6 m | Đã được cho phép |
| 6. Xem lại đặc trưng bảng (giá trị hợp nhất, hướng nhà) | Gộp cách viết hướng nhà: làm ở 7a, không vào mô hình cuối vì 7a không giữ (mục 3.6). Giá trị hợp nhất so với regex: đã phân tích, chênh lệch chủ yếu do cách đo, không đổi thứ tự ưu tiên (mục 3.16) |
| 7. Tập kiểm tra cuối giữ nguyên | Giữ đến khi đóng băng; mở và chấm một lần ngày 26/11 (mục 3.17) |
| (Báo cáo tóm tắt tuần 3) Mở rộng sang chung cư, TP. HCM, Hà Nội | Đã làm (mục 3.11–3.13) |

Bảng 34. Trạng thái các việc trong kế hoạch tuần 3.

**Kế hoạch đến báo cáo cuối (1/12/2026).**

1. **Hà Nội, bậc vector câu:** nhúng phần CV (chạy qua đêm 26/11), rồi hai phép phân tích hn_pca và hn_pca_7e trên phần CV, để Hà Nội có cùng bậc thang với hai thành phố kia. Không đổi bậc cuối hn_7e.
2. **Báo cáo cuối:** tổng hợp các tuần; một trang đánh giá mô hình dùng được hay chưa theo từng mục đích (tham khảo, sàng lọc, định giá từng căn); giới hạn và hướng tiếp theo.
3. **Bản demo chạy cục bộ:** tra một tin của tập kiểm tra cuối (giá rao, giá đoán, khoảng, lý do chính); bản đồ độ tin cậy theo phường; giá trị của từng loại dữ liệu. Không đưa lên mạng, không dùng ảnh vệ tinh, không hiện văn bản gốc.
4. Không đổi mô hình nào sau khi đã mở tập kiểm tra cuối.

Số phép thử: 93 tính đến 26/11/2026; bậc vector câu của Hà Nội thêm 2.
## 7. Tài liệu tham khảo

1. Law, S., Paige, B., & Russell, C. (2019). Take a look around: Using street view and satellite images to estimate house prices. *ACM Transactions on Intelligent Systems and Technology*, *10*(5), 1–19.
2. TiniX AI. (2026). *Tinix Vietnam Real Estate Listings 2025-2026* [Bộ dữ liệu]. Hugging Face. <https://huggingface.co/datasets/tinixai/vietnam-real-estates>
3. Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. In *Findings of the Association for Computational Linguistics: EMNLP 2020* (pp. 1037–1042).
4. Dang, V. T. *vietnamese-embedding* [Mô hình]. Hugging Face. <https://huggingface.co/dangvantuan/vietnamese-embedding>. Giấy phép Apache-2.0.
5. Tran, V. T. *pyvi: Python Vietnamese Core NLP Toolkit* [Phần mềm]. <https://github.com/trungtv/pyvi>
6. Shen, L., & Ross, S. (2021). Information value of property description: A machine learning approach. *Journal of Urban Economics*, *121*, 103299.
7. Baur, K., Rosenfelder, M., & Lutz, B. (2023). Automated real estate valuation with machine learning models using property descriptions. *Expert Systems with Applications*, *213*, 119147.
8. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. In *Advances in Neural Information Processing Systems 30* (pp. 4765–4774).
9. Shapley, L. S. (1953). A value for n-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the Theory of Games II* (pp. 307–317). Princeton University Press.
10. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, *6*(2), 65–70.

Nguồn dữ liệu và công cụ khác: OpenStreetMap; Kontur Boundaries for Vietnam (2023); Sentinel-2 L2A và Copernicus DEM (AWS Open Data); LightGBM; XGBoost (7c, T3). Chung cư, TP. HCM và Hà Nội không dùng nguồn dữ liệu mới.

## Phụ lục A. Quy tắc che nhãn cho vector mô tả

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

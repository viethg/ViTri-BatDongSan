# Dự đoán giá bất động sản Đà Nẵng từ đặc trưng nhà đất, ảnh vệ tinh và bản đồ OSM: báo cáo tuần 4

Báo cáo tuần 4 (27/11/2026, bổ sung 29/11/2026) · Lê Việt Hoàng

## 1. Tóm tắt tuần

Tuần 3 kết thúc với hai câu hỏi mở: thông tin vị trí đóng góp tổng cộng bao nhiêu, và phần sai số còn lại (77% nằm giữa các tin trên cùng một đoạn đường) có giảm được bằng thông tin khác không. Tuần 4 trả lời hai câu hỏi đó, rồi kiểm xem câu trả lời có đứng được ở thị trường khác và trên dữ liệu chưa từng thấy hay không. Báo cáo đi theo bốn câu hỏi (mục 4–7); Bảng 4 ở mục 3 cho biết từng việc của tuần nằm ở đâu.

- **Vị trí giải thích khoảng 2/5 phương sai giá, nhưng các nguồn vị trí gần như thay được cho nhau.** Thêm cả năm dạng vị trí vào mô hình chỉ có đặc trưng của căn nhà làm R² tăng từ 0,445 lên 0,835. Ở kịch bản chính, mỗi dạng trong bốn dạng chính (mức giá khu vực, tọa độ, OSM, ảnh) đứng riêng đã lấy được 88–98% phần đó. Tọa độ và OSM thêm được nhiều nhất ở nơi chưa có dữ liệu giá xung quanh, và phần chúng thêm đến từ độ phân giải cấp đoạn đường (mục 4).
- **Phần sai số còn lại không phải do người bán rao lệch giá, và không giảm được bằng cách sắp xếp lại dữ liệu có sẵn.** Phép đo trên các tài sản đăng lại không thấy v6 khác mô hình không biết gì; bốn cách tinh chỉnh và mọi ý khai phá không dùng văn bản (trong 41 ý) đều không qua quy tắc giữ (mục 5).
- **Văn bản mô tả là nguồn duy nhất còn thêm được đáng kể.** Vector câu thêm +0,006 R² (v7); đọc toàn bộ từ vựng bằng TF-IDF và Ridge thêm tiếp +0,018 và giảm MdAPE 0,6 điểm (v8). Bộ kiểm không thấy giá lọt qua chữ hay mô hình học thuộc tin trùng. Mức tăng chủ yếu nằm ở phần sai số giữa các đoạn đường, gợi ý rằng văn bản bù một phần thông tin vị trí ở đoạn đường chưa có dữ liệu giá (mục 5.4).
- **Kết quả lặp lại ở TP. HCM và Hà Nội; chung cư là bài toán khác.** Tính đủ hai bậc văn bản, mức tăng là +0,024 ở Đà Nẵng, +0,056 ở TP. HCM và +0,068 ở Hà Nội. Với chung cư, cái khó là mức giá riêng của từng dự án: dự án đã thấy đạt MdAPE 8,7%, dự án mới 18,6% (mục 6).
- **Trên tập kiểm tra cuối, các kết luận giữ được.** Tập này được mở một lần sau khi đóng băng mô hình; mức tăng nhờ văn bản lặp lại gần như y hệt phần CV (+0,019, +0,043, +0,062). Bảng 1 cho các bậc cuối. Hai điểm cần lưu ý khi dùng: khoảng dự đoán 90% phủ 89–93% giá rao nhưng rộng 65–94% giá đoán, và mô hình đoán thấp dần theo thời gian vì giá rao tăng (mục 7).
- **Kết luận.** Mô hình cuối nhà đất là v8 (Đà Nẵng), h8s (TP. HCM), hn_7e (Hà Nội); chung cư là c3. Bằng chứng của tuần gợi ý bước tiếp theo nên là dữ liệu tốt hơn (giá giao dịch, địa chỉ chính xác, thông tin cấp căn) hơn là thuật toán tốt hơn.
- **Bổ sung 28–29/11, sau khi đã mở tập kiểm tra cuối** (không đổi mô hình cuối nào). Đưa tọa độ và OSM từ cấp phường lên cấp đoạn đường thêm +0,037 R² (mục 4.5). Trên một bộ tin rao thứ hai có tọa độ từng tin (TP. HCM), gắn đúng tọa độ thêm +0,018 R² trên tập kiểm tra riêng, toàn bộ ở phần sai số trong đoạn đường (mục 4.5). Trên cùng đoạn đường, tin trong kiệt rẻ hơn mặt tiền khoảng 37%, nhưng 1/3 số tin không cho biết vị trí; khi dữ liệu giá thưa, văn bản chỉ bù được 1/5 phần của tọa độ, OSM và ảnh (mục 5.7). Với căn hộ của một chủ đầu tư lớn (chủ đầu tư V), 71% phương sai giá nằm giữa các đại đô thị, và mô hình đoán 12 phân khu mới với MdAPE 13,3% (mục 6.6).
- **Bản thử nghiệm khái niệm** đã chạy được ở cả ba thành phố (mục 7.6). **Việc còn lại:** báo cáo cuối (mục 10).

| Thị trường | Bậc cuối | R² phần CV | MdAPE phần CV | R² tập khóa [KTC 95%] | MdAPE tập khóa |
|---|---|---|---|---|---|
| Nhà đất Đà Nẵng | v8 | 0,8648 | 12,84% | 0,8984 [0,8846; 0,9094] | 11,17% |
| Chung cư Đà Nẵng | c3 | 0,198 | 18,59% | 0,506 [−0,042; 0,668] | 19,14% |
| Nhà đất TP. HCM | h8s | 0,8414 | 15,04% | 0,8486 [0,8372; 0,8590] | 14,88% |
| Nhà đất Hà Nội | hn_7e | 0,8142 | 14,82% | 0,8283 [0,8083; 0,8459] | 14,52% |
| Căn hộ chủ đầu tư V (bổ sung 29/11) | c3 | 0,602 | 10,8% | 0,02 [−0,56; 0,39] | 13,3% |

Bảng 1. Bậc cuối của các phần, trên phần CV và tập kiểm tra cuối (mục 7.2). Căn hộ chủ đầu tư V có tập kiểm tra cuối riêng, mở ngày 29/11 (mục 6.6).

## 2. Thuật ngữ mới

Bảng 2 gồm các khái niệm xuất hiện lần đầu ở tuần 4; Bảng 3 gồm các bậc mô hình của ba thị trường. Thuật ngữ cũ (đơn vị, phần CV, phép quyết định, phép phân tích, KTC bootstrap, G*, các độ đo) xem Bảng 1 của báo cáo tuần 3.

| Thuật ngữ | Nghĩa | Mục |
|----|----|----|
| Mô hình nội tại (L0) | LightGBM chỉ có đặc trưng của chính bất động sản: cột của v2, bỏ hai cờ vị trí đọc từ mô tả (gần biển, khu đô thị), không có mức giá khu vực. Cờ mặt tiền và cờ trong kiệt vẫn ở L0, vì là đặc điểm của chính lô đất | 4.1 |
| Dạng vị trí | Một nhóm cột vị trí thêm vào L0: mức giá khu vực (K1), tọa độ (K2), OSM (K3), ảnh (K4), vị trí đọc từ mô tả (K6); "tất cả" là cả năm dạng (K5, tức v5) | 4.1 |
| Đóng góp khi đứng riêng | R²(L0 + một dạng) − R²(L0). Chưa phải đóng góp riêng phần, vì các dạng trùng thông tin với nhau | 4.1 |
| Giá trị Shapley | Trung bình mức thêm của một dạng qua mọi thứ tự thêm (16 tổ hợp của 4 dạng); phần thông tin chung được chia đều | 4.2 |
| Đường cong độ thưa | Lặp các phép của mục 4.1 khi chỉ giữ 50%, 25%, 10%, 5%, 2% số nhóm đơn vị có giá ở phần học; phần kiểm tra giữ đủ | 4.3 |
| Nhóm tài sản; Δ đổi giá | Nhóm tài sản: các tin là bản đăng lại của cùng một bất động sản. Δ = ln(giá/m²) lần đăng cuối − lần đăng đầu; Δ đã khử thời gian trừ thêm chênh giá trung bình giữa hai tháng đăng | 5.1 |
| Mốc không biết gì (B0) | Dự đoán bằng giá trung bình theo tháng đăng, tính trên tập học của từng fold | 5.1 |
| Che nhãn | Thay mọi con số, đơn vị tiền và diện tích trong tiêu đề và mô tả bằng ký hiệu, để văn bản không mang sẵn giá hay diện tích (Phụ lục A) | 5.2 |
| Vector câu | Vector 768 chiều mà một mô hình ngôn ngữ đã học sẵn (`vietnamese-embedding`, PhoBERT-base) gán cho một đoạn văn; văn bản dài hơn 256 token bị cắt | 5.2 |
| TF-IDF | Biểu diễn văn bản bằng trọng số của từng cụm âm tiết: cụm càng hay gặp trong tin và càng hiếm trong toàn bộ tin thì trọng số càng lớn | 5.4 |
| Điểm Ridge | Dự đoán ln(giá/m²) của hồi quy Ridge trên TF-IDF, dùng làm một cột đầu vào của LightGBM. Tin học nhận điểm từ các fold trong lồng nhau, nên không tin nào được chấm bởi mô hình đã học chính nó | 5.4 |
| Cột điều chế | 15 cột ghi trước từ phép đo phần dư của v7: độ sâu lô, diện tích sàn và 13 cờ cụm từ (hẻm xe hơi, nở hậu, lô góc, sổ riêng…) | 5.4 |
| Bộ kiểm rò rỉ | Bốn phép kiểm chạy khi một phép văn bản tăng R² quá 0,02: quét từ vựng tìm giá lọt qua chữ; bỏ tin gần trùng; bỏ tin mẫu; phép giả (mục 3) | 3, 5.4 |
| Gần trùng, tin mẫu | Gần trùng: tin kiểm tra có tin học với cos vector văn bản đã che ≥ 0,97 và diện tích lệch ≤ 1%. Tin mẫu: văn bản đã che (≥ 50 ký tự) trùng nguyên văn một tin học ở đơn vị khác | 5.4 |
| Phép giả | Chạy lại đúng đường ống nhưng xáo văn bản giữa các tin; mức tăng phải gần 0, nếu không thì mức tăng đến từ cách dựng đường ống | 5.4 |
| Tiếng lóng chỉ giá | Từ lóng chỉ đơn vị giá đứng sau con số ("tỏi" = tỷ; "củ", "lít", "k") mà luật che không bắt | 6.2 |
| Kịch bản chia ngẫu nhiên | Fold chia ngẫu nhiên theo nhóm tài sản, nên đơn vị của tin kiểm tra thường đã có trong dữ liệu học | 5.4 |
| Kịch bản dự án chưa thấy | Chung cư: fold gom theo nhóm dự án, nên dự án ở phần kiểm tra chưa có trong dữ liệu học | 6.4 |
| Khai phá rộng | Thử nhanh nhiều ý trong một lượt với luật lọc ghi trước; là khám phá, không tính vào số phép thử | 5.5 |
| KTC Holm | KTC nới rộng để tính đến việc so nhiều ý cùng lúc, tránh chọn nhầm ý chỉ thắng do may | 5.5 |
| SHAP | Cách chia một dự đoán của mô hình cây thành phần đóng góp của từng đặc trưng; tổng các phần cộng hằng số bằng dự đoán | 5.4 |
| MdPE; PPE10, PPE20 | MdPE: trung vị của (dự đoán − giá rao)/giá rao, dương là đoán cao. PPE10, PPE20: phần trăm số tin có sai số % tuyệt đối dưới 10%, 20% | 7.3 |
| Khoảng dự đoán T0, U0 | Giá đoán nhân với exp của phân vị 5% và 95% (mức 90%) của sai số log ngoài fold, cùng độ rộng tương đối cho mọi tin. T0 lấy sai số từ một vòng chia ngẫu nhiên trong tập học; U0 từ một vòng chia theo nhóm đơn vị | 7.3 |
| Kịch bản tin tương lai | Học trên tin đăng đến 31/12/2025, kiểm tra trên tin từ 01/01/2026 | 7.4 |
| Đóng băng | Chốt mô hình, danh sách chấm và mã bằng một commit trước khi mở tập kiểm tra cuối; sau đó không đổi mô hình | 7.2 |

Bảng 2. Khái niệm mới của tuần 4.

| Bậc | Đà Nẵng nhà đất | TP. HCM nhà đất | Hà Nội nhà đất | Chung cư Đà Nẵng |
|---|---|---|---|---|
| Nền không có văn bản | v6: cột gốc, regex, mức giá khu vực, tọa độ, OSM, tham số tinh chỉnh | h2p: cột gốc, regex, mức giá khu vực, tham số của v6 (không tọa độ, OSM, ảnh) | hn_nen: như h2p, dùng regex của TP. HCM | c0: cột gốc |
| + vector câu | v7 = v6 + 32 thành phần PCA của vector câu | h7 = h2p + 32 thành phần PCA | hn_pca (chỉ mô tả, chạy sau) | — |
| + điểm Ridge và 15 cột điều chế | **v8** = v7 + điểm Ridge + cột điều chế | h8 = h7 + điểm Ridge + cột điều chế; **h8s** = h8 với từ vựng bỏ tiếng lóng chỉ giá | **hn_7e** = hn_nen + điểm Ridge + cột điều chế (từ vựng như h8s); hn_pca_7e (chỉ mô tả) | c3_7e (chỉ mô tả, không giữ) |
| Vị trí | — | — | — | **c3** = c0 + tọa độ dự án |

Bảng 3. Các bậc mô hình của tuần 4; bậc cuối in đậm. "7e" là tên của cấu hình điểm Ridge cộng 15 cột điều chế.

## 3. Các việc trong tuần và cách đọc kết quả

### 3.1. Bản đồ tuần

Mỗi việc của tuần sinh ra từ kết quả của việc trước đó. Bảng 4 xếp các việc theo bốn câu hỏi của báo cáo; cột cuối cho biết kết quả dẫn tới việc nào tiếp theo.

| Việc | Kết quả chính | Dẫn tới | Mục |
|---|---|---|---|
| **Câu hỏi 1. Vị trí đóng góp bao nhiêu?** | | | |
| Đo tổng đóng góp của vị trí so với mô hình nội tại | Vị trí thêm khoảng 0,39 R²; ở kịch bản chính, mỗi dạng đứng riêng lấy 88–98% phần đó | Chia lại giá trị cho từng dạng; đo khi dữ liệu thưa | 4.1 |
| Chia giá trị cho bốn dạng bằng giá trị Shapley | Bốn dạng gần ngang nhau (23–27%); khi phường chưa có giá, OSM chiếm 43% | — | 4.2 |
| Đường cong độ thưa | Tọa độ và OSM chỉ thêm nhiều khi còn từ 5% số đoạn đường có giá trở xuống | Dữ liệu vị trí ngoài chỉ đáng giá khi mở rộng sang nơi ít giao dịch | 4.3 |
| *Bổ sung 28/11:* tọa độ và OSM cấp phường so với cấp đoạn đường | +0,037 R²; 79% phần giảm nằm giữa các đoạn đường | Cần vị trí chi tiết hơn đoạn đường | 4.5 |
| *Bổ sung 29/11:* bộ dữ liệu thứ hai có tọa độ từng tin | Gắn đúng tọa độ +0,018 R² (tập kiểm tra riêng), toàn bộ trong đoạn đường | Giao thức kiểm cho dữ liệu có tọa độ | 4.5 |
| **Câu hỏi 2. Phần sai số còn lại giảm được bằng gì?** | | | |
| Sai số của v6 và việc người bán đổi giá | Chưa thấy v6 khác mô hình không biết gì | Tìm thông tin khác nhau giữa các tin: văn bản | 5.1 |
| Vector câu của mô tả (v7) | +0,006 R², giảm được cả phần sai số trong đơn vị | Thử tinh chỉnh thêm; đọc văn bản kỹ hơn | 5.2 |
| Bốn cách tinh chỉnh trên v7 | Không cách nào qua quy tắc giữ | Đọc toàn bộ từ vựng của văn bản | 5.3 |
| Từ vựng có giám sát: TF-IDF và Ridge (v8) | +0,018 R², MdAPE −0,6 điểm; qua bộ kiểm rò rỉ | Áp cùng cấu hình sang TP. HCM, Hà Nội, chung cư | 5.4 |
| Khai phá rộng 41 ý, phép gộp v9 | Chỉ ý văn bản qua; chồng lên v8 chỉ thêm +0,003 | Dừng tinh chỉnh trên dữ liệu hiện có | 5.5 |
| *Bổ sung 28/11:* vị trí trong đoạn đường (mặt tiền hay trong kiệt) | Trong kiệt rẻ hơn khoảng 37%; 1/3 số tin không cho biết | Tọa độ từng căn mới đo được cho mọi tin | 5.7 |
| *Bổ sung 28/11:* văn bản khi dữ liệu giá thưa | Văn bản chỉ bù khoảng 1/5 phần của tọa độ, OSM và ảnh | Bản đồ không thay được ở khu vực mới | 5.7 |
| **Câu hỏi 3. Kết quả có lặp lại ở thị trường khác không?** | | | |
| Đếm dữ liệu cho chung cư, TP. HCM, Hà Nội | Đủ để mở rộng; tên dự án khớp đúng tên trên OSM ở 16% số tin có tên dự án (đếm sơ bộ) | Làm TP. HCM, Hà Nội, rồi chung cư | 6.1 |
| Nhà đất TP. HCM | Văn bản thêm +0,041; 87% sai số nằm trong đơn vị | Lặp ở Hà Nội | 6.2 |
| Nhà đất Hà Nội | Văn bản thêm +0,063 | Chấm tập kiểm tra cuối | 6.3 |
| Căn hộ chung cư Đà Nẵng | Chỉ tọa độ dự án được giữ; dự án mới khó đoán | Cần dữ liệu cấp dự án | 6.4 |
| *Bổ sung 29/11:* căn hộ chủ đầu tư V (Hà Nội, TP. HCM, Hưng Yên) | 71% phương sai giữa đại đô thị; MdAPE 13,3% trên 12 phân khu mới | Cần ghi đúng phân khu; thử lấy giá đại đô thị làm điểm xuất phát | 6.6 |
| **Câu hỏi 4. Mô hình cuối đứng vững đến đâu?** | | | |
| Rà soát lại trước khi mở tập kiểm tra cuối | Không có lỗi làm đổi số hay kết luận | Đóng băng và mở tập kiểm tra cuối | 7.1 |
| Tập kiểm tra cuối | Mọi kết luận giữ được; R² Đà Nẵng cao hơn phần CV | Báo độ chính xác theo khoảng | 7.2 |
| Sai số trên thang giá gốc, khoảng dự đoán | Khoảng 90% phủ 89–93% nhưng rộng | Dùng để tham khảo, chưa đủ để định giá từng căn | 7.3 |
| Kịch bản tin tương lai | Đoán thấp dần theo thời gian | Khi dùng thật cần học lại định kỳ | 7.4 |
| Bản thử nghiệm khái niệm | Ứng dụng chạy cục bộ cho đúng số đã chấm | Dùng để trình bày kết quả | 7.6 |

Bảng 4. Các việc của tuần 4, xếp theo bốn câu hỏi của báo cáo. Dòng in nghiêng là phần bổ sung 28–29/11, làm sau khi đã mở tập kiểm tra cuối.

### 3.2. Cách đọc kết quả

Quy ước của tuần 3 được giữ nguyên (báo cáo tuần 3, mục 3.1). Mọi so sánh dùng phần CV (43.187 tin nhà đất Đà Nẵng) với lần chia s42 và kịch bản đơn vị chưa thấy. R² và ΔR² tính trên thang log. KTC 95% lấy bằng bootstrap 1.000 lần theo nhóm đơn vị. Một thành phần mới được giữ khi KTC của mức tăng R² nằm hẳn trên 0; nếu thành phần tốn kém (mô hình văn bản, ảnh, dữ liệu mới) thì mức tăng còn phải từ 0,005 trở lên. Mọi phép thử được ghi vào nhật ký quyết định trước khi chạy, kèm ước đoán; ước đoán sai vẫn được báo.

Tuần này thêm một quy ước cho văn bản. Mọi phép văn bản có ΔR² > 0,02 phải dừng lại để chạy **bộ kiểm rò rỉ** trước khi áp quy tắc giữ. Bộ kiểm có bốn phép. Quét toàn bộ từ vựng tìm cụm có thể chứa giá. Bỏ các tin kiểm tra có bản gần trùng ở phần học, rồi chấm lại. Bỏ các tin dùng văn mẫu, rồi chấm lại. Và phép giả: xáo văn bản giữa các tin rồi chạy lại đúng đường ống; mức tăng phải về gần 0 (|ΔR²| ≤ 0,002). Bộ kiểm này được dùng cho cả bốn thị trường; kết quả gom ở Bảng 14 (mục 5.4).

Tuần 4 có 84 phép thử, tức 96 phép tính từ tuần 3. Các phép đo, phép chẩn đoán và lượt khai phá rộng không tính vào số này; danh sách đầy đủ ở Phụ lục B. Tập kiểm tra cuối được mở đúng một lần, sau khi đóng băng mô hình, danh sách chấm và mã (mục 7.2).

## 4. Câu hỏi 1: Vị trí đóng góp bao nhiêu, và khi nào cần dữ liệu vị trí ngoài?

Tuần 3 chưa đo được tổng đóng góp của vị trí, vì mức giá khu vực đi vào mô hình ngay từ v1, cùng bước với các đặc trưng của căn nhà (báo cáo tuần 3, mục 3.3). Mục 4.1 tách vị trí ra khỏi mô hình rồi thêm lại từng dạng; mục 4.2 chia giá trị cho từng dạng; mục 4.3 xem giá trị đó đổi thế nào khi dữ liệu giá thưa dần.

### 4.1. Tổng đóng góp của vị trí

**Đã làm gì.** Một mô hình không có thông tin vị trí nào, gọi là L0, được dựng từ 22 cột: các cột của v2, bỏ hai cờ vị trí đọc từ mô tả và không có mức giá khu vực. Rồi từng dạng vị trí được thêm riêng vào L0: mức giá khu vực, tọa độ, 53 cột OSM, 55 cột ảnh, hai cờ vị trí đọc từ mô tả, và cả năm dạng cùng lúc (chính là v5). Sáu mô hình chạy ở hai kịch bản, đơn vị chưa thấy và phường chưa thấy, với tham số cố định của tuần 2; tổng cộng 12 phép phân tích.

**Kết quả.** L0 đạt R² 0,445 ở kịch bản chính (0,3875 ở kịch bản phường chưa thấy); thêm cả năm dạng vị trí đưa R² lên 0,835, tức vị trí giải thích thêm khoảng 2/5 phương sai của ln(giá/m²) so với mô hình nội tại. Điều đáng chú ý là dạng nào đứng riêng cũng lấy được gần hết phần đó (Hình 1): tọa độ, OSM và ảnh mỗi dạng lấy 79–98% mức tăng của cả năm dạng ở cả hai kịch bản, mức giá khu vực lấy 88% ở kịch bản chính. Ở kịch bản chính, cộng các mức đứng riêng được gấp khoảng 4 lần mức của cả năm dạng gộp lại, tức phần lớn thông tin vị trí là chung giữa các dạng: tổng mức tăng đứng riêng của năm dạng vượt mức tăng khi gộp 1,144 ở kịch bản chính và 0,669 ở kịch bản phường chưa thấy. Ngoại lệ duy nhất là mức giá khu vực ở kịch bản phường chưa thấy: khi phường chưa có tin nào trong dữ liệu học, nó chỉ còn thông tin cấp quận và không phân biệt được với 0, trong khi OSM đứng riêng vẫn lấy được 96%. Bảng số đầy đủ ở Phụ lục F (Bảng 38).

⟦HÌNH: fig_w4_2a_thang_vi_tri.png⟧

Hình 1. Mức tăng R² so với L0 của từng dạng vị trí, hai kịch bản cạnh nhau; vạch là KTC 95%.

**Ý nghĩa.** Ở thang v1–v6 của tuần 2–3, tọa độ, OSM và ảnh "trông" đóng góp ít chỉ vì mức giá khu vực đã vào trước từ v1 và lấy gần hết phần chung. Câu hỏi đúng không phải "dạng nào quan trọng nhất", mà là "dạng nào còn dùng được khi các dạng khác vắng mặt". Kết quả ở kịch bản phường chưa thấy khớp với Hình 3 và mục 3.3 của tuần 3: ở nơi chưa có giá xung quanh, OSM, tọa độ và ảnh thay được cho mức giá khu vực. Hai việc tiếp theo trả lời câu hỏi đó: chia giá trị chung một cách công bằng (mục 4.2), và đo trực tiếp khi dữ liệu giá thưa dần (mục 4.3).

**Giới hạn.** 0,39 là phần thêm vào L0; một phần thông tin vị trí có thể đã lẫn sẵn trong các cột của L0 (loại hình, mặt tiền), nên đây chưa phải toàn bộ vai trò của vị trí. Kịch bản phường chưa thấy chỉ có 47 phường, nên KTC rộng. Tham số không được tinh chỉnh cho từng mô hình.

### 4.2. Chia giá trị vị trí cho từng dạng

**Đã làm gì.** Vì các dạng trùng nhau, mức thêm của một dạng phụ thuộc vào thứ tự thêm. Giá trị Shapley (Shapley, 1953) giải quyết điều này bằng cách lấy trung bình mức thêm của mỗi dạng qua mọi thứ tự. Phép tính dùng bốn dạng (mức giá khu vực, tọa độ, OSM, ảnh), nên phải chạy đủ 16 tổ hợp ở cả hai kịch bản. Để 16 tổ hợp cùng cấu hình, mọi mô hình dùng cấu hình rẻ (400 cây, tốc độ học 0,05); trên 6 mô hình có ở cả hai cấu hình, R² lệch tối đa 0,006 và hiệu số gần như không đổi (+0,387 so với +0,389).

**Kết quả.** Ở kịch bản chính, tổng các mức đứng riêng của bốn dạng là 1,469 trong khi gộp cả bốn chỉ được 0,385, và khi chia công bằng thì bốn dạng gần ngang nhau, mỗi dạng 23–27% tổng giá trị vị trí, OSM nhỉnh nhất (Hình 2). Khi phường chưa có dữ liệu giá, bức tranh đổi hẳn: mức giá khu vực mất hết giá trị, OSM chiếm 43%, tọa độ 31%, ảnh 27%. Bảng số kèm KTC ở Phụ lục F (Bảng 39).

⟦HÌNH: H3_shapley_vi_tri.png⟧

Hình 2. Tỉ lệ giá trị Shapley của bốn dạng vị trí ở hai kịch bản.

**Ý nghĩa.** Một cách đọc là OSM và ảnh mô tả "xung quanh có gì", còn tọa độ cho biết vị trí tương đối giữa các phường; cả ba mang được sang nơi chưa có giá. Mức giá khu vực thì không, vì phường đó chưa có giá để lấy trung bình. Cách đọc cũ "OSM thêm gần 0" là do thứ tự thêm, không phải do OSM vô dụng.

**Giới hạn.** Giá trị Shapley là một cách chia để mô tả, không phải đóng góp nhân quả. Phép tính dùng cấu hình rẻ, và kịch bản phường chưa thấy chỉ có 47 phường.

### 4.3. Khi dữ liệu giá thưa dần

**Đã làm gì.** Kịch bản phường chưa thấy là trường hợp cực đoan. Để đo dần từng mức, phần học được cắt bớt theo nhóm đơn vị ở sáu mức (100%, 50%, 25%, 10%, 5%, 2%), lồng nhau, trong khi phần kiểm tra giữ đủ 43.187 tin. Ở mỗi mức, L0 và các dạng vị trí được chạy như mục 4.1. Đại lượng chính là phần mà tọa độ, OSM, ảnh và cờ vị trí thêm vào mức giá khu vực (K5 − K1). Phép độ nhạy thêm hai seed rút.

**Kết quả.** Phần thêm này đứng yên ở khoảng 0,045 R² khi còn từ 25% số đoạn đường có giá trở lên, rồi tăng mạnh khi dữ liệu thưa hơn: khoảng 0,08–0,10 ở mức 5% và khoảng 0,20 ở mức 2% (Hình 3, Bảng 5). Mức 10% không bền: seed 42 cho 0,070, hai seed khác chỉ cho 0,028 và 0,035. Cơ chế nhìn thấy được ở mức 2%: 19% số tin kiểm tra nằm ở phường không còn tin học nào, nên mức giá khu vực của chúng chỉ còn cấp quận, trong khi tọa độ và OSM vẫn có cho mọi tin. Phần tăng đến từ tọa độ và OSM; ảnh không phân biệt được với 0 (Bảng 6).

| Mức | 100% | 50% | 25% | 10% | 5% | 2% |
|---|---|---|---|---|---|---|
| K5 − K1 [KTC 95%] | +0,046 [0,036; 0,057] | +0,045 [0,032; 0,059] | +0,044 [0,033; 0,056] | +0,070 [0,052; 0,091] | +0,076 [0,055; 0,100] | +0,201 [0,152; 0,248] |
| Seed rút 43 / 44 | — | +0,046 / +0,053 | +0,047 / +0,044 | +0,028 / +0,035 | +0,102 / +0,079 | +0,180 / +0,188 |

Bảng 5. Phần tọa độ, OSM, ảnh và hai cờ vị trí đọc từ mô tả thêm vào mức giá khu vực (K5 − K1).

| Độ dốc (mức 2% trừ mức 100%) | ΔR² [KTC 95%] | Đọc |
|---|---|---|
| Tọa độ (K2 − L0) | +0,153 [+0,100; +0,212] | lớn hơn khi thưa |
| OSM (K3 − L0) | +0,085 [+0,024; +0,143] | lớn hơn khi thưa |
| Ảnh (K4 − L0) | +0,042 [−0,064; +0,121] | không phân biệt được với 0 |
| K5 − K1 | +0,155 [+0,105; +0,204] | lớn hơn khi thưa |

Bảng 6. Thay đổi đóng góp khi dữ liệu giá thưa từ 100% xuống 2%.

⟦HÌNH: H6_duong_cong_do_thua.png⟧

Hình 3. Mức tăng R² so với L0 của từng dạng vị trí (đường màu) và phần tọa độ, OSM, ảnh, cờ vị trí thêm vào mức giá khu vực (K5 − K1, đường đứt đen), theo phần nhóm đơn vị còn dữ liệu giá ở phần học (seed rút 42); vùng mờ là KTC 95%.

**Ý nghĩa.** Với Đà Nẵng hiện tại, nơi đa số đoạn đường đã có tin, dữ liệu vị trí ngoài chỉ thêm khoảng 0,045 R². Nó đáng giá nhất khi mở rộng sang khu vực có ít giao dịch (khoảng 2–3 nghìn tin học trở xuống). R² của từng mô hình ở từng mức ở Phụ lục F (Bảng 40).

**Giới hạn.** Phép đo chỉ mô phỏng kiểu thưa "thiếu hẳn một số đoạn đường", chưa mô phỏng kiểu "đoạn đường nào cũng có ít tin". Tham số được chỉnh ở mật độ đầy đủ. Ở mức 2% chỉ còn khoảng 60 nhóm, nên kết quả dao động mạnh giữa các seed.

### 4.4. Trả lời câu hỏi 1

Vị trí giải thích khoảng 2/5 phương sai giá so với mô hình chỉ có đặc trưng của căn nhà, nhưng thông tin đó lặp lại gần hết giữa các nguồn. Mức giá khu vực đã mang phần lớn thông tin đó; tọa độ và OSM thêm được nhiều nhất ở nơi chưa có giá, và ảnh vệ tinh không thêm được gì mà tọa độ và OSM chưa có. Hệ quả cho câu hỏi tiếp theo: muốn giảm phần sai số còn lại, phải tìm thông tin khác nhau giữa các tin trên cùng một đoạn đường, không phải thêm một nguồn vị trí nữa.

### 4.5. Bổ sung 28–29/11: vị trí chi tiết hơn đoạn đường

Các phép đo trong mục này (và mục 5.7, 6.6) làm sau khi đã mở tập kiểm tra cuối, nên chỉ để hiểu thêm, không đổi mô hình cuối nào. Các phép đo vị trí ở mục 4.5 và 5.7 có khai báo và ước đoán ghi trước khi chạy; phần bộ dữ liệu thứ hai và căn hộ chủ đầu tư V có khai báo trước nhưng có bước làm hoặc sửa sau khi thấy số, ghi rõ ở từng đoạn. Không phép nào tính vào 96 phép thử của Phụ lục B.

**Độ phân giải: phường so với đoạn đường.** Giữ nguyên mô hình v4, chỉ thay tọa độ và các cột OSM của mọi tin bằng giá trị của cả phường (phần CV, kịch bản đơn vị chưa thấy). R² giảm từ 0,836 xuống 0,799: đưa tọa độ và OSM từ cấp phường lên cấp đoạn đường thêm +0,037 [+0,028; +0,046] và giảm MdAPE 2,8 điểm, tức 82% giá trị của tọa độ và OSM đến từ chỗ chúng chi tiết hơn phường. Nhưng 79% phần sai số giảm được nằm giữa các đoạn đường; sai số giữa các tin trên cùng đoạn đường chỉ giảm 0,008. Ở kịch bản phường chưa thấy, mức thêm lớn hơn nhiều (+0,128), nhưng KTC rất rộng vì chỉ có 47 phường. Ước đoán ghi trước (+0,025 đến +0,040 ở kịch bản chính) đúng.

**Bộ dữ liệu thứ hai có tọa độ từng tin.** Câu hỏi còn mở sau phép đo trên là: tọa độ chi tiết hơn đoạn đường có giúp không? Tin rao Đà Nẵng không có tọa độ từng tin, nên đề tài thử trên một bộ tin rao công khai khác (TP. HCM, tin đăng 8–9/2025, 10.473 tin nhà đất sau lọc). Bộ này có tọa độ của từng tin nhưng cột thông tin nghèo hơn, nên MdAPE chung cao hơn bộ chính và chỉ so trong cùng bộ. Đoạn đường được dựng bằng đường có tên không phải hẻm gần nhất trong 300 m, ghép với phường. Phép kiểm đầu tiên (tọa độ có tách được tin mặt đường với tin trong hẻm không) cho AUC 0,44 và không đạt, vì giả định sai rằng đường có tên trên bản đồ là đường chính, trong khi bản đồ TP. HCM đặt tên cho nhiều hẻm. Phép so chính đặt cạnh nhau hai mô hình giống hệt: một dùng tọa độ thật của từng tin, một dùng cùng các tọa độ đó nhưng xáo giữa các tin trên cùng đoạn đường. Phần chênh là giá trị của vị trí dưới cấp đoạn đường.

| Mô hình (không có ô khai báo vị trí) | R² CV | MdAPE CV | R² tập kiểm tra riêng | MdAPE tập kiểm tra riêng |
|---|---|---|---|---|
| Tọa độ tâm đoạn đường | 0,834 | 24,4% | 0,849 | 24,0% |
| Tọa độ thật nhưng xáo trong đoạn đường (mốc so sánh) | 0,845 | 24,3% | 0,847 | 23,8% |
| Tọa độ thật của từng tin | 0,860 | 23,3% | 0,865 | 23,2% |
| Tọa độ thật + đặc trưng vi mô từ bản đồ | 0,876 | 21,7% | 0,879 | 21,7% |

Bảng 7. Bộ dữ liệu thứ hai (TP. HCM): 8.553 tin ở phần CV, 1.920 tin ở tập kiểm tra riêng (505 đoạn đường, giữ từ trước mọi mô hình, mở một lần).

Tọa độ thật hơn tọa độ xáo +0,015 R² [+0,009; +0,021] trên phần CV và +0,018 [+0,008; +0,028] trên tập kiểm tra riêng; toàn bộ phần sai số giảm nằm trong đoạn đường. So với tâm đoạn đường, tọa độ thật vẫn thêm +0,016 [+0,005; +0,026] trên tập kiểm tra riêng. Đặc trưng vi mô từ bản đồ (đường có tên gần nhất là hẻm hay không, khoảng cách tới đường chính, tới đường lớn) thêm +0,016 trên phần CV và +0,014 [+0,007; +0,024] trên tập kiểm tra riêng. Giới hạn: thiết kế phép đo đổi ba lần sau khi thấy số (mỗi lần ghi nhật ký trước bước tiếp theo), và theo luật ban đầu phép đo đã dừng ở bước kiểm đầu tiên; tập kiểm tra riêng cho cùng kết luận. Dữ liệu chỉ một tháng, một thành phố, giá rao.

**Giao thức kiểm.** Từ hai phép đo này và mục 4.1–4.3, đề tài viết một giao thức 7 bước để đo giá trị của OSM và ảnh vệ tinh khi có dữ liệu tọa độ từng căn (tài liệu kèm "Giao thức kiểm giá trị của OSM và ảnh vệ tinh khi có tọa độ chính xác"): tính trước phần sai số còn sửa được, đo bằng thang từ mô hình nội tại và giá trị Shapley, so tọa độ thật với tọa độ xáo trong đơn vị (không so với tâm đơn vị), chấm theo kịch bản và độ thưa, và tính đặc trưng vi mô từ bản đồ.

## 5. Câu hỏi 2: Phần sai số còn lại giảm được bằng gì?

Ở v6, khoảng 77% sai số bình phương nằm giữa các tin trên cùng một đoạn đường (báo cáo tuần 3, mục 3.4). Mục 4 vừa cho thấy thêm một nguồn vị trí nữa sẽ không chạm được phần này. Mục 5 thử lần lượt các khả năng còn lại, theo đúng thứ tự đã làm: sai số có phải do người bán rao lệch giá không (5.1); mô tả của tin có thêm được gì không (5.2); sắp xếp lại dữ liệu có sẵn có giúp không (5.3); đọc kỹ toàn bộ từ vựng của mô tả thì sao (5.4); và một lượt khai phá rộng để chắc không bỏ sót hướng nào (5.5).

### 5.1. Có phải do người bán rao lệch giá?

**Đã làm gì.** Nếu một phần sai số là do tin rao lệch giá, thì khi tài sản được đăng lại, người bán sẽ có xu hướng sửa giá về phía mô hình dự đoán. Giả thuyết này được kiểm trên 768 nhóm tài sản có ít nhất hai tin với giá khác nhau (249 nhóm giảm giá, 519 nhóm tăng giá). Kiểm tay 30 nhóm trước khi tính: 28 nhóm đúng là cùng một tài sản.

Phép đo có một bẫy thống kê. Sai số của lần đăng đầu r_f và mức đổi giá Δ cùng chứa giá của lần đăng đầu, với dấu ngược nhau, nên hai đại lượng tương quan âm ngay cả khi mô hình không biết gì (hồi quy về trung bình). Vì vậy mọi chỉ số được tính cho ba mô hình: v6, v1 và một mốc "không biết gì" B0 chỉ đoán bằng giá trung bình theo tháng; chỉ kết luận khi v6 khác B0 rõ ràng. Hai chỉ số chính, ghi trước, là P1 (tương quan hạng Spearman giữa r_f và Δ) và E2 (tỉ lệ nhóm có giá đổi về phía dự đoán, trừ tỉ lệ kỳ vọng khi xáo trộn). Quy tắc: kết luận "có" chỉ khi KTC của hiệu P1 giữa v6 và B0 nằm dưới 0 **và** KTC của hiệu E2 nằm trên 0. Bản đầu của phép đo khử xu hướng thời gian bằng dự đoán của chính v6, nên nghiêng sẵn về phía v6; lỗi này được sửa trước khi chốt, bằng bảng giá trung bình theo tháng áp như nhau cho cả ba mô hình (nhật ký quyết định, điểm 219–220).

**Kết quả.** Câu trả lời là chưa thấy. v6 có tương quan âm mạnh hơn B0, nhưng tỉ lệ nhóm đổi giá về phía dự đoán không khác B0 có ý nghĩa (KTC của dE2 chứa 0; Bảng 8). Kết luận giữ nguyên khi bỏ các nhóm đổi giá quá mạnh (764 nhóm còn lại; dP1 −0,098, dE2 +0,039) hoặc chỉ giữ các lần đăng cách nhau từ 14 ngày (580 nhóm; dP1 −0,088, dE2 +0,035); KTC của dE2 vẫn chứa 0. Khi so sai số đã trừ trung bình của đơn vị (756 nhóm), hiệu P1 còn đổi dấu, +0,056 [−0,009; +0,118]: P1 của mô hình không biết gì là −0,267, mạnh hơn của v6 (−0,212).

| Chỉ số (Δ đã khử thời gian) | v6 | v1 | B0 |
|---|---|---|---|
| P1 Spearman(r_f, Δ) | −0,177 [−0,247; −0,104] | −0,087 [−0,159; −0,014] | −0,069 [−0,153; +0,007] |
| E2 = P2 − E0 | +0,068 [+0,033; +0,102] | +0,018 [−0,020; +0,057] | +0,025 [−0,009; +0,061] |

| Hiệu | Δ đã khử thời gian | Δ thô |
|---|---|---|
| dP1 = P1(v6) − P1(B0) | −0,108 [−0,188; −0,021] | −0,099 [−0,175; −0,022] |
| dE2 = E2(v6) − E2(B0) | +0,042 [−0,002; +0,083] | +0,006 [−0,031; +0,042] |
| P3 = P1(v6) − P1(v1) | −0,090 [−0,148; −0,034] | −0,101 [−0,157; −0,043] |

Bảng 8. Chỉ số 2c cho ba mô hình (trên) và hiệu so với mốc (dưới), KTC 95% bootstrap theo nhóm đơn vị; 768 nhóm đổi giá.

**Ý nghĩa.** Không có bằng chứng rằng phần sai số còn lại của v6 là do người bán rao lệch rồi tự sửa; người dùng đã chốt kết luận âm tính này ngày 22/11. Như vậy phần sai số trong đơn vị nhiều khả năng đến từ khác biệt thật giữa các căn mà mô hình chưa thấy. Nguồn rẻ nhất mô tả những khác biệt đó là đoạn mô tả của tin.

**Giới hạn.** Mẫu chỉ gồm tài sản được đăng lại, và hai lần đăng cách nhau ngắn (trung vị 16 ngày). Phép đo không phân biệt được rao lệch giá với lỗi nhập giá.

### 5.2. Mô tả của tin: vector câu và v7

**Đã làm gì.** Mô tả nói về những thứ regex chỉ đọc được một phần: tình trạng nhà, vị trí trong kiệt, pháp lý, tiện ích xung quanh. Cách rẻ nhất để đưa mô tả vào mô hình là biến nó thành vector bằng một mô hình ngôn ngữ đã học sẵn. Quy trình gồm ba bước.

1. **Che nhãn.** Mọi con số, đơn vị tiền và diện tích, và số viết bằng chữ quanh các đơn vị đó được thay bằng ký hiệu chung (Phụ lục A), để vector không mang sẵn giá hay diện tích. Văn bản phải qua bốn cổng kiểm; cổng thứ ba tìm ra một chỗ lộ thật ("sáu mươi ba mét"), luật được mở rộng và chạy lại còn 0. Trợ lý AI đọc 50 tin đã che, người dùng đọc lại 10 tin; không tin nào lộ.
2. **Nhúng.** Mô hình `vietnamese-embedding` (PhoBERT-base) biến mỗi văn bản thành vector 768 chiều; 6,5% số tin dài hơn 256 token bị cắt, dưới ngưỡng ghi trước 20%.
3. **Nén và thêm vào v6.** PCA nén vector còn 32 thành phần (giữ 64,1–64,2% phương sai), khớp trong từng fold và chỉ trên tin học. Phép quyết định thêm 32 cột này vào v6; nếu qua quy tắc giữ, mô hình mới là v7.

**Kết quả.** Vector câu thêm +0,0059 R² vào v6, vượt ngưỡng 0,005 không nhiều (Bảng 9), nên v7 được giữ. Điều quan trọng hơn con số là vị trí của phần giảm: lần đầu tiên một đặc trưng giảm được phần sai số trong đơn vị, phần mà trần 0,036 của tuần 3 không tính tới. Phần giảm chia gần đều, 54% ở phần giữa các đơn vị và 46% ở phần trong đơn vị, cả hai có KTC không chứa 0 (Bảng 10, Hình 4a). Mức tăng ổn định qua bốn lần chia dự phòng: +0,0057, +0,0063, +0,0064 và +0,0051 (Hình 4b).

| Phép | Loại | R² nền → mới | ΔR² [KTC 95%] | MdAPE nền → mới | ΔMAE (triệu/m²) | Kết luận theo quy tắc |
|---|---|---|---|---|---|---|
| D-txt = v6 + 32 PCA văn bản | QĐ | 0,8410 → 0,8469 | +0,0059 [+0,0036; +0,0089] | 13,38% → 13,45% | −0,27 | **giữ: là v7** |
| A-txt = v2 + 32 PCA văn bản | PT | 0,7908 → 0,8041 | +0,0133 [+0,0100; +0,0170] | 17,16% → 16,90% | −0,78 | có đóng góp |

Bảng 9. Vector mô tả thêm vào v6 và v2 (phần CV, s42).

| Thành phần (thang 1 − R²) | v6 | v7 | v7 − v6 (KTC theo cặp) |
|---|---|---|---|
| Giữa đơn vị (= trần cấp đơn vị) | 0,0360 [0,0292; 0,0440] | 0,0328 [0,0272; 0,0392] | −0,0032 [−0,0060; −0,0012] |
| Trong đơn vị | 0,1230 [0,1112; 0,1351] | 0,1203 [0,1089; 0,1320] | −0,0027 [−0,0038; −0,0016] |
| Tỉ lệ phần giữa | 22,7% [19,1; 26,3] | 21,4% [18,3; 24,9] | −1,2 điểm % [−2,3; −0,3] |
| 1 − R² | 0,1590 | 0,1531 | −0,0059 [−0,0092; −0,0035] |

Bảng 10. Phân rã sai số còn lại của v6 và v7 thành phần giữa và trong đơn vị (định nghĩa G* như tuần 3).

⟦HÌNH: fig_w4_2b_v7.png⟧

Hình 4. (a) Phần sai số còn lại (1 − R²) của v6 và v7, tách phần giữa và trong đơn vị; nhãn % là tỉ lệ phần giữa. (b) Mức tăng R² của v7 so với v6 ở 5 lần chia, đường đứt là ngưỡng giữ 0,005; vạch là KTC 95%.

Một phép đo kèm theo trả lời câu hỏi tín hiệu đến từ đâu. Trên 5.000 tin, hồi quy ridge dùng vector chưa che đoán được ln(diện tích) với R² 0,4459 và ln(giá) 0,5611; dùng vector đã che, hai con số giảm còn 0,3495 và 0,4951. Nhưng khả năng đoán ln(giá/m²) gần như không đổi (0,5184 so với 0,5111). Tức là che con số làm vector mất thông tin về quy mô, nhưng tín hiệu về giá/m² nằm ở phần chữ: vị trí, loại hình, mô tả nhà.

**Ý nghĩa.** Mô tả mang thông tin mà tọa độ, OSM và ảnh không có. Nhưng +0,006 là nhỏ, và MdAPE thậm chí nhích lên 0,07 điểm trong khi MAE giảm: v7 chủ yếu sửa các tin sai lớn, chưa cải thiện tin điển hình (mục 7.3). Có hai hướng đi tiếp: thử thêm các cách tinh chỉnh rẻ trên nền v7 (mục 5.3), và đọc văn bản kỹ hơn thay vì nén nó qua 32 thành phần PCA (mục 5.4).

**Giới hạn.** Phép đo che/chưa che không chứng minh không có rò rỉ; nó chỉ cho thấy con số không phải nguồn chính của tín hiệu. Vector đã che vẫn đoán được diện tích ở mức R² 0,35, vì mô tả loại căn và quy mô gắn với diện tích; diện tích vốn đã là đầu vào của v6.

### 5.3. Sắp xếp lại dữ liệu có sẵn

**Đã làm gì.** Trước khi đi sâu vào văn bản, bốn cách rẻ nhất trên cùng dữ liệu được thử trên nền v7, mỗi cách là một phép quyết định: sửa định nghĩa OSM theo Phụ lục A của tuần 3 và gộp các cách viết hướng nhà; lọc bỏ đặc trưng thừa trong fold học; ghép LightGBM, XGBoost và Ridge; và thêm giá trung bình của 10 đơn vị lân cận. Song song, một phép đo xem định vị tốt hơn giúp được bao nhiêu tin.

**Kết quả.** Không cách nào qua quy tắc giữ; cách tốt nhất là giá láng giềng, chỉ +0,0008 với KTC chứa 0, còn lọc đặc trưng làm mô hình kém đi (Bảng 11).

| Phép (QĐ) | R² | ΔR² so với v7 [KTC 95%] | MdAPE | Kết luận |
|---|---|---|---|---|
| nền v7 | 0,8469 | — | 13,45% | — |
| 7a: OSM sửa định nghĩa + gộp hướng nhà | 0,8462 | −0,0007 [−0,0016; +0,0001] | 13,52% | không giữ |
| 7b: lọc đặc trưng | 0,8439 | −0,0029 [−0,0061; −0,0010] | 13,57% | làm kém |
| 7c: ghép ba mô hình (trọng số khoảng 0,5 / 0,5 / 0) | 0,8470 | +0,0001 [−0,0007; +0,0007] | 13,42% | không giữ |
| 7d: giá láng giềng | 0,8476 | +0,0008 [−0,0016; +0,0035] | 13,49% | không giữ |

Bảng 11. Bốn phép tinh chỉnh trên v7 (phần CV, s42).

Việc sửa OSM đáng một câu riêng, vì định nghĩa cũ sai thật: kiểm bằng mắt 6 đơn vị cho thấy ở An Thượng, nhóm "chợ/siêu thị" cũ đếm 56–57 đối tượng, gần như toàn là cửa hàng tiện lợi; định nghĩa mới cho 0 chợ và 2–3 siêu thị. Vậy mà sửa cho đúng nghĩa không thêm được gì vào dự báo, vì tọa độ, mức giá khu vực và văn bản đã mang phần thông tin này.

Về định vị, 6.185 tin phần CV (14,3%) chỉ định vị được tới phường. Nguyên nhân chính là đường cùng tên trên OSM nằm xa phường (cách 300 m – 1 km: 1.352 tin; 1 – 3 km: 1.598 tin; hơn 3 km: 734 tin); 1.986 tin chỉ khớp gần đúng tên, trong đó 1.454 tin lệch chữ số; 479 tin có đường không tồn tại trên OSM. v7 sai nhiều hơn ở các tin này: MdAPE 17,2% so với 12,9%, hiệu +4,3 điểm [+2,3; +6,3]. Ước tính cứu được khoảng 1.884 tin (4,4% phần CV), nhưng tất cả cần kiểm tay, và lợi ích trên toàn bộ dữ liệu ước thô tối đa khoảng 0,2 điểm MdAPE.

**Ý nghĩa.** Trên cùng bộ đặc trưng, v7 đã gần trần của hướng "sắp xếp lại thông tin đang có". Mức tăng tiếp theo phải đến từ thông tin mới, và nguồn gần nhất là chính văn bản, vốn mới được dùng qua 32 thành phần PCA.

**Giới hạn.** Phép sửa OSM chưa làm khoảng cách tới viền vùng và vùng nhiều mảnh, vì cần tải thêm dữ liệu. Lần chạy đầu của phép này có lỗi mã (bỏ nhầm 2 cột khoảng cách tới chợ); sau khi sửa và chạy lại, hai lần cho cùng kết luận. Ước lượng 0,2 điểm MdAPE nhân tỉ lệ tin với chênh lệch MdAPE, nên chỉ là ước thô.

### 5.4. Đọc toàn bộ từ vựng: TF-IDF, Ridge và v8

#### 5.4.1. Cách làm và kết quả

**Đã làm gì.** Từng cụm từ riêng lẻ tương quan rất yếu với phần dư của v7 (mọi |ρ| ≤ 0,045), nên câu hỏi là dùng toàn bộ từ vựng cùng lúc, có giám sát theo giá, thì được bao nhiêu. Văn bản đã che được biến thành một cột "điểm Ridge" qua hai bước. Bước một đếm các cụm 1–3 âm tiết liền nhau theo kiểu TF-IDF, giữ cụm xuất hiện ở ít nhất 20 tin và không quá nửa số tin, tối đa 50.000 cụm. Bước hai cho hồi quy Ridge (alpha 3) học ln(giá/m²) từ các cụm đó. Để không rò rỉ, từ vựng và Ridge chỉ được khớp trên tin học của fold; tin học nhận điểm từ 5 fold trong lồng nhau, nên không tin nào được chấm bởi mô hình đã học chính nó. Ngoài điểm Ridge, phép thử (gọi là 7e) thêm 15 cột điều chế ghi trước. Ước đoán ghi trước là ΔR² từ +0,002 đến +0,006.

**Kết quả.** Mức tăng gấp ba lần ước đoán: +0,0179 [+0,0134; +0,0233], MdAPE giảm 0,61 điểm, tỉ lệ tin sai dưới 20% tăng 2,2 điểm (Bảng 12). 7e qua quy tắc giữ và trở thành **v8**. Gần như toàn bộ mức tăng đến từ điểm Ridge; 15 cột điều chế không phân biệt được với 0. Riêng điểm Ridge đã đoán được giá/m² với R² ngoài fold 0,735, tức chỉ từ văn bản đã che, một mô hình tuyến tính giải thích được gần 3/4 phương sai của ln(giá/m²); con số này ít nhạy với alpha (0,736 với alpha 1, 0,707 với alpha 10).

| Phép | Loại | R² | ΔR² so với v7 [KTC 95%] | ΔMdAPE (điểm %) | ΔMAE (triệu/m²) | ΔPPE10 (điểm %) | ΔPPE20 (điểm %) | Kết luận |
|---|---|---|---|---|---|---|---|---|
| nền v7 | — | 0,8469 | — | (MdAPE 13,45%) | (MAE 21,24) | (PPE10 39,1%) | (PPE20 66,2%) | — |
| **7e** | QĐ | 0,8648 | **+0,0179 [+0,0134; +0,0233]** | −0,61 [−0,82; −0,42] | −1,41 [−1,82; −1,03] | +1,60 [+1,05; +2,13] | +2,24 [+1,65; +2,78] | **giữ → v8** |
| 7e-txt | PT | 0,8642 | +0,0173 [+0,0130; +0,0225] | −0,60 [−0,80; −0,40] | −1,32 [−1,71; −0,96] | +1,42 [+0,86; +1,98] | +1,99 [+1,44; +2,54] | có đóng góp |
| 7e-dc | PT | 0,8474 | +0,0005 [−0,0004; +0,0014] | −0,08 [−0,20; +0,03] | −0,08 [−0,15; +0,01] | +0,19 [−0,10; +0,48] | +0,29 [+0,02; +0,57] | không phân biệt được với 0 |

Bảng 12. 7e và hai phần của nó so với v7 (phần CV, s42). Mọi hiệu kèm KTC 95% theo cặp.

Khác với v7, v8 cải thiện cả tin điển hình chứ không chỉ tin sai lớn. Phần giảm nằm nhiều ở sai số giữa các đơn vị: phần này giảm 0,0119, tức 36% của chính nó ở v7, gấp đôi mức giảm của phần trong đơn vị (0,0060; Bảng 13).

| Thành phần (thang 1 − R²) | v7 | v8 (7e) | v8 − v7 [KTC theo cặp] |
|---|---|---|---|
| Giữa đơn vị | 0,0328 [0,0272; 0,0392] | 0,0209 [0,0179; 0,0244] | −0,0119 [−0,0161; −0,0084] |
| Trong đơn vị | 0,1203 [0,1089; 0,1320] | 0,1142 [0,1037; 0,1251] | −0,0060 [−0,0081; −0,0040] |
| Tỉ lệ phần giữa | 21,4% [18,3; 24,9] | 15,5% [13,3; 17,8] | — |
| 1 − R² | 0,1531 | 0,1352 | −0,0179 [−0,0233; −0,0134] |

Bảng 13. Phân rã sai số còn lại của v7 và v8 (G* như Bảng 10).

Mức tăng vượt xa ước đoán và đầu trên của KTC vượt ngưỡng 0,02, nên trước khi giữ v8, bộ kiểm rò rỉ được chạy đủ (mục 5.4.2).

#### 5.4.2. Kiểm rò rỉ

**Kết quả.** Không phép kiểm nào thấy dấu hiệu rò rỉ ở Đà Nẵng (cột đầu của Bảng 14). Bỏ mọi cụm có thể chứa giá rồi học lại, mức tăng còn +0,0172, gần như nguyên vẹn. Bỏ tin gần trùng hay tin mẫu không đổi kết quả, nên mô hình không học thuộc bản trùng. Phép giả xáo văn bản giữa các tin đưa mức tăng về +0,0004: mức tăng biến mất khi văn bản không còn khớp với tin của nó, nên không đến từ cách dựng đường ống. Mức tăng cũng giữ chiều ở cả bốn lần chia dự phòng (từ +0,0159 đến +0,0203). Bảng 14 gom kết quả của bộ kiểm cho cả bốn thị trường, để không phải mô tả lại ở các mục sau; chi tiết của Đà Nẵng ở Phụ lục E.

| Phép kiểm | Đà Nẵng (7e → v8) | TP. HCM (h8s) | Hà Nội (hn_7e) | Chung cư (c3_7e) |
|---|---|---|---|---|
| Mức tăng ΔR² [KTC 95%] | +0,0179 [+0,0134; +0,0233] | +0,0410 [+0,0373; +0,0450] | +0,0634 [+0,0532; +0,0764] | +0,0737 [+0,0125; +0,1701] |
| Quét từ vựng | Không cụm nào chứa tỷ, triệu, nghìn…; 2.339 cụm bị đánh dấu (4,1% tổng \|hệ số\|) | Không còn cụm số liền đơn vị giá | Không có cụm số liền đơn vị giá | Không có cụm giá; cụm mạnh nhất là tên dự án, mỗi tên nằm trong một fold |
| Bỏ mọi cụm có thể chứa giá, học lại | +0,0172 | — | — | — |
| Tin gần trùng | 289 tin, 1,3% phần giảm SSE; còn +0,0178 | 1.920 tin, 0,8% phần giảm SSE; còn +0,0410 | 261 tin, 0% phần giảm SSE | 0 tin |
| Tin mẫu | 6 tin, 0,1% | — | 53 tin, 0% | 0 tin |
| Tiếng lóng chỉ giá | khoảng 130 lần ("tỏi", "củ", "k"); chỉ lộ loại đơn vị, không bỏ | 906 tin (0,35%); bỏ khỏi từ vựng; chiếm 0,01% phần giảm | 306 tin (0,13%); bỏ khỏi từ vựng | Bỏ khỏi từ vựng như TP. HCM |
| Phép giả (\|ΔR²\| ≤ 0,002) | +0,0004 [−0,0001; +0,0010], đạt | −0,0002 [−0,0005; +0,0000], đạt | +0,0000 [−0,0006; +0,0009], đạt | −0,0033 [−0,0354; +0,0258], **không đạt** |
| Kết luận | Giữ (v8) | Giữ (h8s) | Giữ | Không giữ |

Bảng 14. Bộ kiểm rò rỉ ở bốn thị trường. "—": phép kiểm không chạy ở thị trường đó.

Một lượt kiểm toán mã riêng cho 7e, chỉ đọc mã và log, xác nhận các điểm then chốt: từ vựng và Ridge chỉ khớp trên tin học, văn bản đưa vào là bản đã che, 15 cột điều chế không dùng giá, và không chỗ nào đọc tập kiểm tra cuối (Phụ lục E).

#### 5.4.3. Mức tăng đến từ đâu

**Từ những cụm nào.** Khớp Ridge một lần trên toàn phần CV để đọc hệ số, phần lớn các cụm nặng nhất là địa danh. Phía tăng giá có biển, Hoàng Sa, Hồ Nghinh, Nguyễn Văn Linh, Phạm Văn Đồng, Hải Châu, Sơn Trà; phía giảm giá có Hòa Vang, Hòa Tiến, Hòa Bắc, thôn, xã, quốc lộ, khu công nghiệp. Phần còn lại là đặc điểm tài sản: tầng, mặt tiền, góc, kinh doanh, khách sạn làm tăng giá; vườn, kiệt, trọ, đất ở làm giảm giá. Không cụm nặng nào chứa chữ số hay đơn vị giá.

**Có phải chỉ là mức giá theo tên đường?** Vì nhiều cụm nặng là tên đường, một cách đọc tự nhiên là điểm Ridge chỉ học "mức giá của tên đường", mang qua ranh phường. Cách đọc này được kiểm bằng cách dựng trực tiếp một cột mức giá theo tên đường (mức giá phường cộng hiệu ứng của tên đường gộp qua mọi phường, co về mức phường) rồi thêm vào v7. Cột này chỉ lấy lại khoảng 7% mức tăng của điểm Ridge (+0,0012 so với +0,0173), và thêm vào v8 thì gần như không thêm gì (Bảng 15). Kết luận đúng mức là: một cột mức giá theo tên đường dựng theo cách này chỉ giải thích phần nhỏ mức tăng; phần còn lại đến từ các cụm khác, trong đó có cả tên đường và tên khu mà mô tả nhắc tới, việc gần biển, và mô tả tài sản. Nhóm tin có tên đường chưa từng xuất hiện ở tin học vẫn tăng +0,0076, với KTC trên 0.

| Phép | Loại | n tin | ΔR² [KTC 95%] | Δ phần giữa [KTC] | Δ phần trong [KTC] | Kết luận |
|---|---|---|---|---|---|---|
| 7e − v7, tin có tên đường đã xuất hiện ở tin học (ở phường khác) | Đo | 32.112 | +0,0210 [+0,0156; +0,0282] | — | — | 91,7% phần giảm SSE |
| 7e − v7, tin có tên đường chưa xuất hiện | Đo | 11.075 | +0,0076 [+0,0041; +0,0119] | — | — | 8,3% phần giảm SSE |
| (a) v7 + mức giá theo tên đường − v7 | PT | 43.187 | +0,0012 [−0,0002; +0,0027] | −0,0017 [−0,0032; −0,0004] | +0,0005 [−0,0000; +0,0009] | không phân biệt được với 0 |
| (b) v8 + mức giá theo tên đường − v8 | PT | 43.187 | +0,0005 [−0,0001; +0,0012] | −0,0008 [−0,0013; −0,0002] | +0,0002 [−0,0002; +0,0006] | không phân biệt được với 0 |

Bảng 15. Mức tăng của 7e theo tên đường (phép đo) và hai phép phân tích dùng trực tiếp mức giá theo tên đường. Mức giá theo tên đường = mức giá phường cộng hiệu ứng của tên đường gộp qua mọi phường, co về mức phường, tính lồng 5 fold trong theo nhóm đơn vị; tin chỉ biết phường để trống.

**Ở kịch bản nào.** Nếu văn bản chủ yếu bù thông tin vị trí, nó phải giúp ít hơn khi đoạn đường đã có trong dữ liệu học. Chạy lại ở kịch bản chia ngẫu nhiên, mức tăng còn +0,0097, khoảng 54% của kịch bản chính (Bảng 16). Ngưỡng ghi trước là +0,009, nên giả thuyết bằng số bị bác, sát ngưỡng. Nhưng cơ chế thì được ủng hộ rõ: khi đơn vị đã thấy, phần giảm ở sai số giữa các đơn vị gần như biến mất (−0,0014 so với −0,0119), còn phần giảm trong đơn vị vẫn giữ (Hình 5).

| Kịch bản | R² v7 → 7e | ΔR² [KTC 95%] | ΔMdAPE (điểm %) | Δ phần giữa | Δ phần trong |
|---|---|---|---|---|---|
| Đơn vị chưa thấy (chính, s42) | 0,8469 → 0,8648 | +0,0179 [+0,0134; +0,0233] | −0,61 | −0,0119 | −0,0060 |
| Chia ngẫu nhiên | 0,8875 → 0,8972 | +0,0097 [+0,0080; +0,0116] | −0,26 [−0,39; −0,12] | −0,0014 [−0,0019; −0,0009] | −0,0083 [−0,0102; −0,0066] |

Bảng 16. 7e − v7 ở hai kịch bản (phần CV).

⟦HÌNH: H4_van_ban_giam_sai_so.png⟧

Hình 5. Phần giảm sai số của 7e so với v7, tách phần giữa và trong đơn vị, ở kịch bản đơn vị chưa thấy và kịch bản chia ngẫu nhiên.

**v8 dựa vào đặc trưng nào.** Theo SHAP (Lundberg & Lee, 2017), điểm Ridge áp đảo mọi đặc trưng khác, với |SHAP| trung bình 0,273, gần gấp bốn đặc trưng thứ hai (Hình 6). Đặc trưng thứ hai là tháng đăng tin: đóng góp của nó tăng đều từ khoảng −0,2 ở 6/2025 lên +0,1 ở 3/2026, tức là xu hướng giá rao tăng trong mẫu (mục 7.4). Các cờ cụm từ đóng góp nhỏ, vì điểm Ridge đã chứa cùng thông tin; bảng cờ ở Phụ lục E.

⟦HÌNH: fig_w6_shap_v8_tam_quan_trong.png⟧

Hình 6. |SHAP| trung bình của v8, 15 đặc trưng đầu (phần CV, s42).

#### 5.4.4. Ý nghĩa và giới hạn

**Ý nghĩa.** Đọc toàn bộ từ vựng có giám sát lấy được gấp ba lần vector câu (+0,018 so với +0,006), và cải thiện cả tin điển hình. Văn bản giúp ở hai mức. Ở mọi kịch bản, nó phân biệt các tin trên cùng một đoạn đường nhờ mô tả tài sản. Ở đoạn đường chưa có dữ liệu giá, nó còn bù một phần thông tin vị trí, qua tên khu, việc gần biển, đặc điểm khu vực; phần này gần như biến mất khi đơn vị đã thấy. Thông tin này dùng được khi định giá, vì mô tả có sẵn trước khi cần định giá và con số đã được che. Kết quả cùng chiều với các nghiên cứu cho thấy mô tả tin rao mang thông tin mà cột số không có (Shen & Ross, 2021; Baur và cộng sự, 2023). Bước tiếp theo tự nhiên là xem cấu hình này có lặp lại ở thị trường khác không (mục 6).

**Giới hạn.** alpha, ngưỡng tần suất cụm và số cụm tối đa không được tinh chỉnh. Điểm Ridge của tin học và của tin kiểm tra đến từ mô hình học trên lượng tin hơi khác nhau (4/5 và toàn bộ tin học); đây là cách làm chuẩn của xếp chồng mô hình nhưng hai loại điểm không hoàn toàn cùng phân phối. Bộ kiểm chỉ loại được những kiểu rò rỉ đã nêu; văn bản đã che vẫn còn chữ chỉ quy mô ("biệt thự", "lô góc"). Vai trò "bù thông tin vị trí" mới được suy ra gián tiếp qua kịch bản chia ngẫu nhiên, chưa tách trực tiếp.

### 5.5. Khai phá rộng: còn hướng nào khác không?

**Đã làm gì.** Để chắc rằng không bỏ sót hướng nào rẻ, 50 ý thuộc bốn nhóm (văn bản, đặc trưng từ cột có sẵn, mô hình, mẫu học) được thử nhanh trong một lượt trên nền v7, chạy song song với 7e. Đây là khám phá, không tính vào số phép thử. Cấu hình rẻ được hiệu chuẩn trước (nó tái tạo đúng mức tăng đã biết của v7); 41 ý qua lọc thô được sàng lọc, 10 ý qua sàng lọc được chạy đủ chuẩn với KTC hiệu chỉnh Holm cho việc so nhiều ý (Holm, 1979). Ba ý được đề xuất giữ được gộp vào v8 thành phép quyết định v9.

**Kết quả.** Chỉ ba ý qua, và cả ba đều đọc văn bản qua TF-IDF. Không ý nào ngoài nhóm văn bản qua được. Trên nền v7, ba ý thêm +0,008 đến +0,012; nhưng trên nền v8, gộp cả ba chỉ thêm +0,0028 [+0,0014; +0,0043], dưới ngưỡng 0,005 dành cho thành phần tốn kém, nên v9 không được giữ. Hai bảng kết quả đầy đủ ở Phụ lục D (Bảng 34, 35).

**Ý nghĩa.** Ba ý thắng khai thác lại đúng nguồn mà điểm Ridge đã dùng, nên chồng thêm được rất ít. Kết quả âm của mọi ý không dùng văn bản khớp với mục 5.3: trên dữ liệu tin rao hiện có, hướng sắp xếp lại đã gần hết dư địa.

**Giới hạn.** Sàng lọc dùng cấu hình rẻ và một lần chia, nên một ý trượt ở bước này vẫn có thể có ích với tham số đầy đủ. Ba ý được chọn trên nền v7, không phải v8.

### 5.6. Trả lời câu hỏi 2

Phần sai số còn lại không giảm được bằng các cách sắp xếp lại dữ liệu có sẵn, và cũng không có bằng chứng rằng nó do người bán rao lệch giá. Thứ duy nhất giảm được nó là văn bản mô tả: v8 thêm tổng cộng +0,024 R² so với v6, qua bộ kiểm rò rỉ, và ổn định qua các lần chia. Câu hỏi tiếp theo là kết quả này có phải đặc thù của Đà Nẵng không.

### 5.7. Bổ sung 28/11: vị trí trong đoạn đường và văn bản khi dữ liệu thưa

**Vị trí trong đoạn đường.** Bộ đọc vị trí từ mô tả (mặt tiền, trong kiệt, không rõ; kèm độ rộng và độ sâu kiệt) đã dựng từ tuần 2 nhưng chưa chấm. Chấm trên 195 nhãn đọc mù cho độ đúng 86% ở lớp mặt tiền và 72% ở lớp trong kiệt, dưới ngưỡng 90% đã đặt; người dùng kiểm lại 30 nhãn và đồng ý 29. Vì vậy hồi quy dưới đây chỉ là mô tả. Hồi quy chỉ so các tin trên cùng một đoạn đường (hiệu ứng cố định đoạn đường; mô hình gộp đất và nhà dùng 375 đoạn đường có cả tin mặt tiền và tin trong kiệt, riêng đất 206, riêng nhà 238) cho thấy tin tự khai trong kiệt rẻ hơn tin mặt tiền 36,9% [33,6; 40,1] với đất và 37,3% [35,0; 39,5] với nhà (Hình 7). Kiệt dưới 3 m rẻ hơn kiệt từ 4,5 m thêm 22,4% [18,9; 25,8]; vào sâu từ 50 m trở lên không thấy chênh thêm (−1,3% [−9,6; +7,6]); mức chênh khác nhau theo quận (từ −32% ở Liên Chiểu đến −44% ở Hải Châu). Khối vị trí này giải thích 17–22% phương sai trong đoạn đường. Nhưng khoảng 1/3 số tin trong các đoạn đường dùng cho hồi quy (32,9%) không nói mình ở mặt tiền hay trong kiệt. Sai phân loại thường làm mức chênh nhỏ đi; hiệu chỉnh theo độ đúng đo được đẩy mức chênh lên khoảng −55%. Với nhà, mức chênh còn lẫn giá trị công trình.

⟦HÌNH: fig_w6_abc_b_vi_mo.png⟧

Hình 7. Chênh giá/m² so với tin mặt tiền trên cùng đoạn đường, theo lớp vị trí và độ rộng kiệt (bộ đọc vị trí chưa đạt ngưỡng: số mô tả).

**Văn bản khi dữ liệu thưa.** Trên đường cong độ thưa (mục 4.3), thêm văn bản (cấu hình v8, không có vector câu) vào mô hình chỉ có mức giá khu vực.

| Phần đoạn đường còn giá | Văn bản thêm vào mức giá khu vực | Tọa độ, OSM, ảnh thêm vào mức giá khu vực | Tỉ lệ văn bản bù được |
|---|---|---|---|
| 100% | +0,047 | +0,046 | 101% |
| 25% | +0,036 | +0,044 | 82% |
| 10% | +0,048 | +0,070 | 69% |
| 5% | +0,048 | +0,076 | 63% |
| 2% | +0,043 | +0,201 | 21% [16; 28] |

Bảng 17. Văn bản so với tọa độ, OSM và ảnh khi dữ liệu giá thưa dần (ΔR², phần CV Đà Nẵng, seed rút 42; ở mức 2%, ba seed cho tỉ lệ 19–44%).

Văn bản thêm khoảng +0,04 đến +0,05 ở mọi mức, trong khi tọa độ, OSM và ảnh thêm từ +0,046 lên +0,201. Lý do: mô hình văn bản cũng học từ giá, nên khi thiếu giá nó yếu đi cùng lúc với mức giá khu vực (R² của riêng điểm văn bản giảm từ 0,73 xuống 0,35). Ước đoán ghi trước (bù 30–80% ở mức 2%) sai về phía thấp. Phép xáo văn bản ở mức 2% đạt với mô hình chỉ có mức giá khu vực (−0,0003) nhưng không đạt với mô hình đủ vị trí (+0,0033), nên số của mô hình đủ vị trí ở mức này không dùng làm kết luận.

## 6. Câu hỏi 3: Kết quả có lặp lại ở thị trường khác không?

Mọi kết luận đến lúc này đều từ một thành phố với khoảng 43 nghìn tin. Mục 6 kiểm hai điều có thể khác theo thị trường: cấu trúc sai số (giữa hay trong đơn vị), và bước văn bản có lặp lại không. TP. HCM và Hà Nội là hai thị trường nhà đất lớn hơn nhiều nhưng không có tọa độ, OSM hay ảnh; chung cư Đà Nẵng là một bài toán khác về bản chất, vì đơn vị là dự án chứ không phải đoạn đường.

### 6.1. Dữ liệu có đủ không

Dữ liệu đủ để mở rộng. Sau cùng phễu lọc và khử trùng lặp, TP. HCM còn 306.313 tin nhà đất và 45.576 tin chung cư, Hà Nội còn 268.868 và 75.099, đủ để lặp lại thang nhà đất mà không cần dữ liệu ngoài. Chung cư Đà Nẵng còn 7.468 tin, hoặc 10.116 nếu chấp nhận tin chỉ có tên dự án; 84,0% có tên dự án, thuộc 73 dự án, và 44 dự án có từ 10 tin trở lên chứa 98,5% số tin đó; nhưng tên dự án chỉ khớp đúng với OSM ở 16% số tin, nên cần một cách tìm tọa độ dự án riêng (mục 6.4). Các số ở đây là phép đếm sơ bộ; phễu chính thức của từng thị trường dùng luật khử trùng lặp riêng (Phụ lục C).

### 6.2. Nhà đất TP. HCM

**Đã làm gì.** Phễu TP. HCM đi từ khoảng 1,36 triệu tin xuống 306.567 tin; 50.213 tin (16,4%) được khóa làm tập kiểm tra cuối trước mọi mô hình, phần CV còn 256.354 tin. Regex được chấm lại trên 50 tin: năm số đo đạt, nhưng cờ mặt tiền và cờ khu đô thị không đạt kể cả sau một lần sửa, nên bị bỏ (ở TP. HCM, "mặt tiền 4m" thường chỉ bề ngang của nhà, và "khu dân cư" là lời quảng cáo chung). Thang h0–h8s lặp lại thang của Đà Nẵng, trừ các bậc tọa độ, OSM và ảnh.

**Kết quả.** Cấu trúc sai số giống Đà Nẵng nhưng còn nghiêng hơn về phía trong đơn vị: 87% sai số của h2p nằm giữa các tin trên cùng đoạn đường (Đà Nẵng 77%). Bước văn bản lặp lại và lớn hơn: vector câu thêm +0,015, rồi cấu hình 7e thêm tiếp +0,041 (Bảng 18), với MdAPE giảm 1,50 điểm [−1,65; −1,35]; riêng điểm Ridge đạt R² 0,747. Khác Đà Nẵng, 79% phần giảm của bước 7e nằm trong đơn vị (phần giữa giảm 0,0084, phần trong giảm 0,0326).

| Bậc | R² [KTC 95%] | MdAPE | Phép so | ΔR² [KTC 95%] | Kết luận | Đà Nẵng (s42) |
|---|---|---|---|---|---|---|
| h0 tuyến tính | 0,203 [0,175; 0,229] | 36,2% | — | — | — | v0 0,052 |
| h1 cột gốc + mức giá khu vực | 0,710 [0,689; 0,729] | 19,5% | h1 − h0 | +0,507 (mô tả) | — | v1 0,726 |
| h2 + regex, cờ | 0,777 [0,761; 0,792] | 17,3% | h2 − h1 | +0,067 [+0,061; +0,072] | **giữ** | v2 0,791 |
| h2p tham số v6 | 0,786 [0,771; 0,800] | 16,8% | h2p − h2 | +0,009 [+0,008; +0,010] | **giữ** | v6 0,841 (có tọa độ, OSM) |
| h7 + 32 PCA văn bản đã che | 0,800 | 16,5% | h7 − h2p | +0,0146 [+0,0132; +0,0161] | **giữ** | v7 0,847 |
| h8 = h7 + cấu hình 7e | 0,8415 | 15,0% | h8 − h7 | +0,0411 [+0,0373; +0,0450] | qua quy tắc; dừng kiểm rò rỉ | v8 0,865 |
| **h8s = h8 bỏ cụm lóng giá** | 0,8414 | 15,0% | h8s − h7 | +0,0410 [+0,0373; +0,0450] | **giữ** | v8 0,865 |

Bảng 18. Thang TP. HCM (phần CV 256.354 tin) đặt cạnh Đà Nẵng. Phương sai y khác nhau (TP. HCM 0,569, Đà Nẵng 0,524), nên R² chỉ so hướng. Bậc cuối TP. HCM: h8s.

Bản đầu h8 (chưa bỏ tiếng lóng) cho h8 − h7 +0,0411 [+0,0373; +0,0450], MAE giảm 3,82 triệu/m², tỉ lệ tin sai dưới 10% và 20% tăng 3,00 và 4,18 điểm. Bước 7e ở TP. HCM là chỗ bộ kiểm rò rỉ bắt được một lỗi thật. Mức tăng vượt 0,02 nên công việc dừng lại, và phép quét tìm ra 906 tin (0,35%) có tiếng lóng chỉ giá ngay sau con số ("tỏi" 636 lần, "củ" 183, "k" 78, "lít" 11) mà luật che không bắt. Lớp che được giữ nguyên; thay vào đó, mô hình h8s bỏ khỏi từ vựng mọi cụm chứa "tỏi" hoặc "lít" và các cụm "`<số>` củ", "`<số>` k" (giữ "củ", "k" đứng riêng, vì "Củ Chi" là địa danh và "k" thường là "không"). Mức tăng gần như không đổi (+0,0410), và h8s qua đủ bộ kiểm (Bảng 14), nên h8s là bậc cuối TP. HCM. Bản khai báo của phép này có sót điều khoản dừng khi ΔR² > 0,02; lỗi khai báo được ghi lại, và điều khoản vẫn được áp khi thấy kết quả.

Một khác biệt lớn nữa là khi phường chưa thấy, TP. HCM chỉ mất 0,05–0,06 R², trong khi Đà Nẵng mất 0,43–0,50 (Bảng 19, Hình 8b).

| | Kịch bản chính | Phường chưa thấy | Mất |
|---|---|---|---|
| TP. HCM h1 | 0,710 | 0,648 | 0,062 |
| TP. HCM h2 | 0,777 | 0,728 | 0,049 |
| Đà Nẵng v1 | 0,726 | 0,222 | 0,504 |
| Đà Nẵng v2 | 0,791 | 0,362 | 0,429 |

Bảng 19. R² ở kịch bản chính và khi phường chưa thấy. Phép phân tích h2 − h1 ở phường chưa thấy: +0,080 [+0,071; +0,092].

⟦HÌNH: fig_w4_ba_thi_truong.png⟧

Hình 8. Ba thị trường. (a) Phần sai số nằm giữa các đơn vị: Đà Nẵng v6, v7; TP. HCM h2p, h7; chung cư c3 (đơn vị = dự án). (b) R² ở kịch bản chính và khi phường chưa thấy: Đà Nẵng v1, v2; TP. HCM h1, h2. Vạch là KTC 95%.

**Ý nghĩa.** Mỗi quận của TP. HCM có khoảng 12 phường, nên khi bỏ một phường, mức giá cấp quận vẫn còn sát; Đà Nẵng chỉ có 47 phường và giá trong một quận chênh nhiều. Vì vậy dữ liệu vị trí ngoài quan trọng ở Đà Nẵng hơn ở TP. HCM. Văn bản thì giúp ở cả hai nơi, và ở TP. HCM giúp cả tin điển hình (MdAPE giảm 1,5 điểm).

**Giới hạn.** Thang TP. HCM không trọn như Đà Nẵng, vì không có tọa độ, OSM và ảnh. Vector câu của h7 vẫn được nhúng từ văn bản còn tiếng lóng; h8s chỉ bỏ tiếng lóng khỏi từ vựng TF-IDF. Hiệu phân rã giữa h2p và h7 mới so điểm, chưa có KTC.

### 6.3. Nhà đất Hà Nội

**Đã làm gì.** Hà Nội là bản rút gọn, không lặp lại các câu hỏi phương pháp đã trả lời ở Đà Nẵng. Phễu đi từ khoảng 1,14 triệu tin xuống 268.739 tin nhà đất; 41.458 tin (15,4%) được khóa làm tập kiểm tra cuối. Hà Nội dùng nguyên regex của TP. HCM, và trợ lý AI đọc địa chỉ của 30 tin để kiểm khóa vị trí (24 khớp, 4 không rõ, 2 khác phường cùng quận, 0 khác thành phố). Thang có hai bậc: hn_nen (không có văn bản) và hn_7e (thêm cấu hình 7e, từ vựng như h8s). Bậc vector câu được chạy sau, khi đã nhúng xong phần CV, như hai phép phân tích chỉ để mô tả.

**Kết quả.** Bước văn bản thêm +0,063 R² (Bảng 20), MdAPE giảm 2,90 điểm [−3,19; −2,63], MAE giảm 11,09 triệu/m² [−12,80; −9,74], và tỉ lệ tin sai dưới 10%, 20% tăng 5,38 và 7,77 điểm. Phần giảm chia cho cả hai phía (phần giữa các đơn vị −0,0217, phần trong −0,0417). hn_7e qua đủ bộ kiểm rò rỉ (Bảng 14) và là bậc cuối Hà Nội.

| Bậc | R² | MdAPE | Phần giữa đơn vị (G*) | Phép so | ΔR² [KTC 95%] | Kết luận |
|---|---|---|---|---|---|---|
| hn_nen | 0,7508 | 17,72% | 18,3% | — | — | — |
| **hn_7e** | 0,8142 | 14,82% | 12,9% | hn_7e − hn_nen | **+0,0634 [+0,0532; +0,0764]** | **giữ** |

Bảng 20. Thang Hà Nội (phần CV 227.281 tin, s42). Bậc cuối Hà Nội: hn_7e.

Bậc vector câu, chạy sau, cho kết quả nằm trong khoảng ước đoán ở cả ba phép so (Bảng 21). Vector câu thêm +0,025, nhưng phần lớn trùng với từ vựng TF-IDF, nên khi đã có 7e nó chỉ thêm +0,005. Phép giả xáo vector câu giữa các tin cho −0,0029 [−0,0040; −0,0018], **không đạt** quy tắc |ΔR²| ≤ 0,002. Độ lệch về phía âm, tức 32 cột nhiễu làm mô hình kém đi một chút; rò rỉ thì sẽ cho lệch dương. Kết quả được ghi đúng là không đạt, không sửa ngưỡng; vì hai phép chỉ để mô tả, không quyết định nào phụ thuộc vào nó.

| Mô hình | R² | MdAPE | Phần giữa đơn vị | So sánh | ΔR² [KTC 95%] | Ước đoán ghi trước |
|---|---|---|---|---|---|---|
| hn_nen | 0,7508 | 17,72% | 18,3% | — | — | — |
| hn_pca | 0,7754 | 16,67% | 16,2% | hn_pca − hn_nen | +0,0247 [+0,0198; +0,0321] | +0,010 đến +0,030 |
| hn_7e (bậc cuối) | 0,8142 | 14,82% | 12,9% | — | — | — |
| hn_pca_7e | 0,8191 | 14,57% | 12,0% | hn_pca_7e − hn_pca | +0,0437 [+0,0362; +0,0525] | +0,035 đến +0,055 |
| | | | | hn_pca_7e − hn_7e | +0,0050 [+0,0038; +0,0066] | 0 đến +0,005 |

Bảng 21. Bậc vector câu của Hà Nội (phần CV).

**Ý nghĩa.** Có đủ hai bậc văn bản ở cả ba thành phố, phép so cùng điều kiện là từ nền không có văn bản đến mô hình có cả hai bậc: +0,024 ở Đà Nẵng, +0,056 ở TP. HCM và +0,068 ở Hà Nội. Mức tăng lớn hơn ở hai thành phố không có tọa độ và OSM, khớp với cách đọc "văn bản bù thông tin vị trí". Nhưng chưa tách được nguyên nhân, vì ba nơi còn khác nhau ở cỡ mẫu (43 nghìn so với hơn 200 nghìn tin), phương sai giá (Đà Nẵng 0,524, TP. HCM 0,569, Hà Nội 0,477) và cấu trúc sai số; ở TP. HCM phần lớn mức giảm lại nằm trong đơn vị, không phải giữa các đơn vị như cách đọc đó gợi ý. Ở cả ba nơi, bước đếm cụm từ có giám sát thêm nhiều hơn bước vector câu.

**Giới hạn.** Bậc vector câu chạy sau khi đã mở tập kiểm tra cuối, nên chỉ là phép mô tả trên phần CV. Độ chính xác của regex chưa được đo trên Hà Nội. Mẫu kiểm địa chỉ chỉ có một lượt đọc, không tra bản đồ, không có người đọc chéo, nên chỉ bắt được các lỗi khóa vị trí khá phổ biến.

### 6.4. Căn hộ chung cư Đà Nẵng

**Đã làm gì.** Chung cư bị loại khỏi phễu nhà đất từ tuần 1, vì đặc trưng và thang giá khác hẳn. Với chung cư, vị trí là một điểm (tòa nhà của dự án), nên có thể hỏi trực tiếp câu mà nhà đất không hỏi được: vị trí chính xác hơn có giúp không? Đường ống riêng cho chung cư cần ba quyết định mới, mỗi quyết định được kiểm trên mẫu đọc tay (chi tiết ở Phụ lục C). Luật khử trùng lặp của nhà đất gộp nhầm có hệ thống, nên chung cư dùng luật riêng; sau phễu còn 9.449 tin. Mỗi tin được gán vào một dự án (85 dự án, 93,7% số tin), và đơn vị chia fold là dự án. Tọa độ dự án được dò tự động theo ba bậc: tên dự án có trong OSM (30% số tin), giao lộ nhắc trong tin (47%), còn lại giữ vị trí cấp đường/phường. Tập kiểm tra cuối gồm 1.585 tin, khóa trước mọi mô hình. Thang c0–c6 chạy ở kịch bản dự án chưa thấy, và phép so d1–d3 thay vị trí cấp đường/phường bằng tọa độ dự án.

**Kết quả.** Chỉ tọa độ dự án được giữ: c3, gồm cột gốc cộng tọa độ dự án, đạt R² 0,198 và MdAPE 18,6% với dự án chưa thấy (Bảng 22). Regex, mức giá khu vực, OSM và ảnh đều không qua quy tắc giữ. Nhưng phép so d1–d3 cho thấy tọa độ dự án dò tự động không tốt hơn vị trí cấp đường/phường (Bảng 23); tức là cái giúp là có thông tin vị trí, chưa phải có vị trí chính xác.

| Bậc | R² [KTC 95%] | MdAPE | Phép so | ΔR² [KTC 95%] | Kết luận |
|---|---|---|---|---|---|
| c0 cột gốc | −0,109 [−0,358; +0,027] | 26,5% | — | — | — |
| c1 + regex | −0,049 [−0,283; +0,077] | 24,6% | c1 − c0 | +0,059 [−0,006; +0,132] | không giữ |
| c2 + mức giá khu vực | +0,091 [−0,126; +0,201] | 20,0% | c2 − c1 | +0,140 [−0,056; +0,350] | không giữ |
| **c3 cột gốc + tọa độ dự án** | +0,198 [−0,165; +0,397] | 18,6% | c3 − c0 | +0,307 [+0,075; +0,506] | **giữ** |
| c4 + OSM (53 cột) | +0,068 [−0,322; +0,294] | 25,7% | c4 − c3 | −0,130 [−0,384; +0,107] | không giữ |
| c5 + ảnh (55 cột), PT | −0,059 [−0,461; +0,172] | 27,8% | c5 − c4 | −0,127 [−0,318; +0,035] | không phân biệt được với 0 |
| c6 = c4, tham số v6 | +0,071 [−0,303; +0,299] | 25,6% | c6 − c4 | +0,002 [−0,074; +0,095] | không giữ |

Bảng 22. Thang chung cư, kịch bản dự án chưa thấy. Bậc cuối chung cư: c3.

| Tập so (n tin) | d1 (tọa độ) | d2 (+ OSM), QĐ chính | d3 (+ ảnh), PT |
|---|---|---|---|
| E: dự án bậc 1, 2 (6.408) — phép thử | +0,005 [−0,172; +0,150] | −0,147 [−0,531; +0,180] | −0,212 [−0,624; +0,101] |
| Chỉ bậc 1 (2.713) — độ nhạy | −0,005 [−0,193; +0,149] | −0,222 [−0,693; −0,042] | −0,317 [−1,133; +0,003] |
| Bỏ 5 dự án ghi nhầm đường/phường (5.035) — phép đo | −0,036 [−0,222; +0,106] | −0,134 [−0,635; +0,184] | −0,223 [−0,778; +0,097] |
| Toàn phần CV (7.848) — mô tả | −0,020 [−0,178; +0,095] | −0,078 [−0,376; +0,168] | −0,144 [−0,452; +0,107] |

Bảng 23. ΔR² khi thay vị trí cấp đường/phường (a) bằng tọa độ dự án (b), cùng mô hình và tham số.

**Vì sao chung cư khó.** c0 có R² âm, tức kém cả việc đoán mọi căn bằng giá trung bình, nên một loạt phép chẩn đoán được chạy trước khi tin vào thang. Đường ống không có lỗi, và giá cực đoan là thật (đọc tay 20 tin của 5 dự án sai nhiều nhất: 16 là giá từng căn, 4 là giá đại diện, không tin nào sai số liệu). Vấn đề nằm ở cấu trúc dữ liệu: 68% phương sai giá nằm giữa các dự án, và trung vị giá/m² của 32 dự án lớn chênh nhau khoảng 6 lần (Hình 9). Khi dự án đã có trong dữ liệu học, c3 đoán khá tốt, MdAPE 8,7% và R² 0,683 [0,522; 0,783], so với c0 (R² 0,286 [0,122; 0,380], MdAPE 17,4%) và mốc trung bình (MdAPE 20,1%); con số R² này xấp xỉ đúng phần chênh lệch giữa các dự án, tức mô hình mới nắm được mức giá của dự án, chưa phân biệt được các căn trong cùng dự án (Hình 10). Với dự án mới, đặc trưng của căn hộ không đoán được mức giá chung của dự án. R² thấp còn vì giá chung cư vốn ít phân tán (phương sai 0,172, bằng khoảng 1/3 nhà đất): chỉ đoán bằng giá trung bình đã có MdAPE khoảng 20%, nên c3 chỉ hơn mốc đó khoảng 2 điểm. MdAPE 18,6% của c3 nằm giữa nhà đất v1 (20,6%) và v2 (17,2%).

⟦HÌNH: H7_cc_gia_theo_du_an.png⟧

Hình 9. Giá/m² chung cư theo dự án (phần CV, dự án có ≥ 30 tin; hộp là p25–p75, đường đứt là trung vị toàn bộ chung cư). Tên dự án được thay bằng mã DA01–DA32, xếp theo trung vị giá giảm dần.

⟦HÌNH: fig_w4_cc_da_thay_moi.png⟧

Hình 10. Chung cư: R² (a) và MdAPE (b) của mốc trung bình, c0 và c3 khi dự án mới (chia theo dự án, kịch bản chính) và khi dự án đã thấy (chia ngẫu nhiên theo nhóm tài sản); vạch là KTC 95%.

**Văn bản cho chung cư.** Áp cấu hình 7e lên c3 cho +0,0737 R² [+0,0125; +0,1701] (R² từ 0,198 lên 0,272), vượt cận trên của ước đoán; MdAPE giảm 0,78 điểm [−2,44; +0,56] và MAE giảm 0,65 triệu/m² [−1,93; +0,48], cả hai KTC chứa 0. Bộ kiểm rò rỉ không thấy cụm giá, tin gần trùng hay tin mẫu, nhưng phép giả không đạt (Bảng 14), nên theo quy tắc, c3_7e không được giữ. Điểm ước lượng của phép giả âm và KTC chứa 0, tức không có dấu hiệu tăng giả; nhưng với 58 dự án, KTC của phép giả rộng khoảng ±0,03, nên phép kiểm không đủ nhạy để kết luận. Quy tắc không được sửa sau khi thấy kết quả.

**Ý nghĩa.** Với chung cư, cái khó không nằm ở căn hộ mà ở dự án. Muốn đoán được dự án mới cần dữ liệu cấp dự án (chủ đầu tư, năm bàn giao, phân khúc); muốn phân biệt các căn trong một dự án cần dữ liệu cấp căn (tầng, view, nội thất). Một cách đọc sau khi chạy, chưa kiểm: mỗi dự án chỉ có một vector OSM và ảnh, nên mô hình cây có thể học thuộc mức giá từng dự án qua vector đó rồi đoán sai cho dự án mới, điều có thể giải thích vì sao OSM và ảnh làm kém đi.

**Giới hạn.** Tọa độ dự án chỉ gần đúng, nên chưa loại được khả năng tọa độ chính xác sẽ giúp. Chỉ có khoảng 140 đơn vị, nên KTC rất rộng (độ rộng KTC của R² khoảng 0,4–0,6). 30,7% số tin là quảng cáo mở bán của chủ đầu tư, tức giá đại diện. Các luật khử trùng lặp và gán dự án đều mới, với nhãn do trợ lý AI gán; người dùng mới đọc chéo luật gán dự án.

### 6.5. Trả lời câu hỏi 3

Hai kết quả chính của Đà Nẵng lặp lại ở TP. HCM và Hà Nội: phần lớn sai số nằm giữa các tin trên cùng đoạn đường, và văn bản là nguồn thêm được đáng kể, với mức tăng còn lớn hơn ở hai thành phố không có dữ liệu vị trí ngoài. Chung cư thì khác: nút thắt là mức giá riêng của từng dự án, và dữ liệu tin rao hiện có chưa đủ để đoán nó. Tất cả các kết quả này vẫn là trên phần CV, nơi mọi lựa chọn đã được làm; mục 7 kiểm chúng trên dữ liệu chưa từng thấy.

### 6.6. Bổ sung 29/11: căn hộ của chủ đầu tư V

Câu hỏi đặt ra từ góc nhìn của chủ đầu tư: khi một phân khu mới mở bán trong một đại đô thị đã có tin rao thứ cấp, tin rao của các phân khu khác giúp ước giá/m² chính xác đến đâu? Đề tài quét 762.800 tin căn hộ toàn quốc, nhận diện tin của chủ đầu tư V theo tên dự án, và giữ 18.243 tin ở Hà Nội (11.519), TP. HCM (6.055) và Hưng Yên (669), thuộc 23 đại đô thị và 48 nhóm phân khu. Tên được mã hóa. Quy trình giống chung cư Đà Nẵng: lọc, khử tin đăng lại, bảng tên hai cấp (phân khu → đại đô thị) do người dùng duyệt, đọc đặc trưng căn hộ từ mô tả (8/17 đặc trưng đạt kiểm), tập kiểm tra cuối riêng giữ từ trước mọi mô hình, rồi thêm lần lượt từng nhóm thông tin. 37,8% tin chỉ ghi tên đại đô thị; để phép đo "phân khu chưa thấy" đúng nghĩa, chỉ tin rõ phân khu được dùng ở kịch bản chính (38 phân khu: 26 ở phần CV, 12 ở tập kiểm tra cuối), nên Hưng Yên gần như vắng mặt.

**Phương sai.** 71% phương sai ln(giá/m²) nằm giữa các đại đô thị, chỉ 1–2% giữa các phân khu trong cùng đại đô thị, 28% trong từng phân khu (Hình 11). Ước đoán ghi trước cho phần giữa phân khu là 10–25%, sai hẳn.

| Bậc | Thêm gì | MdAPE | R² | ΔR² so với nền [KTC 95%] | Kết luận |
|---|---|---|---|---|---|
| c0 | đặc trưng căn hộ | 15,6% | 0,350 | — | mốc |
| c1 | + mức giá khu vực | 17,0% | 0,183 | −0,166 [−0,577; +0,100] | không giữ |
| c2 | + tọa độ phân khu | 9,6% | 0,538 | +0,188 [−0,033; +0,482] | không giữ |
| c3 | c0 + OSM quanh phân khu | 10,8% | 0,602 | +0,252 [+0,096; +0,529] | **giữ: bậc cuối** |
| c4 | c3 + tinh chỉnh tham số | 9,9% | 0,623 | +0,021 [−0,034; +0,081] | không giữ |
| c5 | c3 + văn bản | 11,1% | 0,594 | −0,008 [−0,040; +0,013] | không giữ |

Bảng 24. Thang mô hình căn hộ chủ đầu tư V, kịch bản phân khu chưa thấy (phần CV, 9.549 tin).

Chỉ OSM qua quy tắc giữ. Một cách giải thích, chưa kiểm: mỗi phân khu chỉ có một điểm tọa độ, các phân khu cùng đại đô thị nằm sát nhau nên có cột OSM gần như giống nhau, nên OSM chủ yếu giúp mô hình nhận ra phân khu mới thuộc đại đô thị nào. Mức giá khu vực không giúp vì phần học có quá ít đại đô thị nhiều phân khu; khi cho thêm các tin chỉ ghi tên đại đô thị vào phần học (bản độ nhạy), R² của c1 lên 0,65, vì các tin đó chứa chính căn của phân khu đang đoán. Ở kịch bản đại đô thị chưa thấy, bậc cuối có MdAPE 24,9%; khi căn cần đoán thuộc phân khu đã có tin, 6,4%.

**Trên tập kiểm tra cuối** (12 phân khu, 1.865 tin, mở một lần ngày 29/11): MdAPE 13,3% [9,9; 18,7], đoán thấp có hệ thống khoảng 9%, R² chỉ 0,02 [−0,56; 0,39] vì vài phân khu đắt bị đoán thấp; khoảng dự đoán 90% phủ 84%. Tách sau khi mở (mô tả, không ghi trước): 4 phân khu có đại đô thị đã có tin trong phần học cho MdAPE 11,2% [8,1; 16,5]; 8 phân khu thuộc đại đô thị chưa thấy cho 17,2% và chiếm 71% tổng bình phương sai số. Bậc c4 tốt hơn c3 trên tập kiểm tra cuối (+0,13 R²) nhưng không được đổi vì đã không qua quy tắc trên phần CV.

Giới hạn: ít phân khu nên KTC rất rộng; ba lần sửa mã sau khi thấy số (hai ở mức giá khu vực, một ở nền của c2), đều ghi nhật ký; phép xáo văn bản không đạt về phía âm (học quá khớp, không phải rò rỉ); năm phân khu chỉ có tọa độ thô; giá là giá rao.

⟦HÌNH: fig_vin_phuong_sai.png⟧

Hình 11. Phần phương sai ln(giá/m²) căn hộ chủ đầu tư V: giữa đại đô thị, giữa phân khu trong đại đô thị, trong phân khu.

## 7. Câu hỏi 4: Mô hình cuối đứng vững đến đâu?

Mọi lựa chọn từ tuần 1 đến giờ đều được làm trên phần CV, nên các con số ở mục 4–6 có thể lạc quan một chút. Mục 7 kiểm theo bốn hướng: rà soát lại trước khi mở tập kiểm tra cuối (7.1); chấm một lần trên tập kiểm tra cuối (7.2); đọc sai số trên thang giá gốc và khoảng dự đoán, là những con số người dùng thật sẽ thấy (7.3); và đoán tin của các tháng sau (7.4).

### 7.1. Rà soát lại trước khi mở tập kiểm tra cuối

Một phiên AI riêng (không phải người thứ hai) đọc lại toàn bộ mã, số và câu chữ trước khi mở tập kiểm tra cuối, vì sau khi mở thì không sửa được nữa. Lượt rà soát không tìm thấy lỗi nào làm đổi kết luận hay đổi số; 8 điểm về câu chữ hoặc cần kiểm thêm đều đã được xử lý. Hai việc kiểm thêm đáng nêu: mức tăng của v7 giữ ở cả bốn lần chia dự phòng (mục 5.2), và tin gần trùng giữa phần học và phần kiểm tra chỉ chiếm 0,67% số tin nhà đất (0,75% ở TP. HCM), bỏ ra không đổi kết quả. Lượt rà soát làm trước 7e và khai phá; các việc sau có phép kiểm riêng (bộ kiểm rò rỉ, kiểm toán mã 7e). Việc hứa ở tuần 3 là so giá trị hợp nhất với regex cũng được làm ở bước này; chênh lệch chủ yếu do cách đo của nhãn, nên thứ tự ưu tiên cột gốc trước, regex sau được giữ (Phụ lục E).

### 7.2. Tập kiểm tra cuối

**Đã làm gì.** Trước khi mở, danh sách chấm, mô hình cuối và mã được đóng băng bằng một commit, sau khi chạy thử mọi phần chấm trên phần CV và khớp dự đoán đã lưu. Bốn cam kết được ghi trước: không đổi mô hình hay bậc cuối sau khi mở; chỉ sửa lỗi cơ học của phần chấm và phải ghi rõ (thực tế không có lỗi nào); báo mọi số, kể cả số xấu; và kết quả của c3_7e không được dùng để đổi bậc cuối chung cư. Văn bản của tập khóa được che bằng cùng luật; mỗi mô hình học trên toàn phần CV rồi đoán tập khóa.

**Kết quả.** Kết quả vững nhất của tuần đứng được: mức tăng của bước TF-IDF lặp lại gần như y hệt phần CV ở cả ba thành phố, +0,019 ở Đà Nẵng (CV +0,018), +0,043 ở TP. HCM (CV +0,041) và +0,062 ở Hà Nội (CV +0,063) (Bảng 25). Hình 13 vẽ mức tăng tính từ nền không có văn bản, nên Đà Nẵng ở đó là v6 → v8; TP. HCM chỉ có số CV vì h2p không nằm trong danh sách chấm.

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

Bảng 25. Phần CV đặt cạnh tập kiểm tra cuối. Bậc cuối in đậm. Hàng hiệu: MdAPE tính bằng điểm %. Các cặp v3 − v1, v6 − v3, v7 − v6 trên tập khóa: +0,1001, +0,0162, +0,0074 (CV: +0,0973, +0,0177, +0,0059).

⟦HÌNH: H1_bac_thang_da_nang.png⟧

Hình 12. Đà Nẵng nhà đất: R² và MdAPE của v1, v3, v6, v7, v8 trên phần CV và tập kiểm tra cuối; vạch là KTC 95%.

⟦HÌNH: H2_ba_thanh_pho.png⟧

Hình 13. Mức tăng R² nhờ văn bản ở ba thành phố: Đà Nẵng v6 → v8, TP. HCM h2p → h8s, Hà Nội hn_nen → hn_7e; phần CV và tập kiểm tra cuối. h2p không nằm trong danh sách chấm, nên TP. HCM chỉ có số CV (trên tập khóa, h7 → h8s thêm +0,043). Mô hình nền của Đà Nẵng đã có tọa độ và OSM.

Hai kết quả cần giải thích thêm.

**R² của Đà Nẵng trên tập khóa cao hơn phần CV khoảng 0,03, ở mọi mô hình.** Một phép đo chỉ đọc file xét lần lượt các khả năng. Không phải do tách sai: ở cả ba thành phố, không tin nào của tập khóa có đơn vị xuất hiện trong phần CV. Không phải do phương sai giá: phương sai của y ở tập khóa (0,456) còn thấp hơn phần CV (0,524), điều này kéo R² xuống. Chênh lệch nằm ở sai số: MSE thang log của v8 là 0,046 ở tập khóa so với 0,071 ở phần CV, và R² của tập khóa còn cao hơn fold CV tốt nhất 0,019. R² của v8 ở 5 fold CV dao động 0,848–0,879. Khoảng 1/5 chênh lệch là do cách chọn tập khóa: luật chọn bỏ những nhóm làm vượt 20% số tin của một phường, nên tập khóa không có nhóm đơn vị nào trên 300 tin và chỉ 4,4% số tin ở nhóm 101–300 tin, trong khi phần CV có 20,8% ở nhóm 101–300 và 7,8% ở nhóm trên 300; nhóm lớn khó đoán hơn. Tập khóa cũng gần như không có shophouse (9 tin, so với 830 ở phần CV), nhưng yếu tố này giải thích rất ít (MSE từ 0,0708 xuống 0,0693). Bỏ 82 tin gần trùng giữa phần CV và tập khóa, R² của v8 từ 0,8984 xuống 0,8978. Phần còn lại hợp với việc mô hình cuối học trên toàn phần CV (nhiều hơn mỗi fold 25%) cộng biến động mẫu; muốn tách hai phần này phải học lại mô hình. Vì vậy độ chính xác của Đà Nẵng nên được báo theo khoảng: R² 0,865 (CV, thận trọng) đến 0,898 (tập khóa), MdAPE 11–13%. Ở TP. HCM và Hà Nội, phần CV và tập khóa gần nhau.

**R² của chung cư tăng từ 0,20 lên 0,51 trên tập khóa, trong khi MdAPE gần như không đổi (18,6% và 19,1%).** Tập khóa chung cư có 102 nhóm nhưng chỉ 28 dự án có tên, nên R² phụ thuộc mạnh vào việc các dự án trong tập khóa chênh nhau nhiều hay ít; mốc đoán bằng giá trung bình cũng xấu đi, từ MdAPE 20,7% lên 28,9%. Điều này gợi ý tập khóa có các dự án lệch xa mức trung bình hơn; khi đó cùng một mức sai số cho R² cao hơn. Đây là cách đọc, chưa kiểm bằng phương sai của tập khóa. KTC của R² từ −0,04 đến 0,67 cho thấy không kết luận được gì từ con số 0,51. Với chung cư, MdAPE là số chính, và nó ổn định quanh 19%. c3_7e cao hơn c3 cả trên tập khóa (+0,088), nhưng theo cam kết, bậc cuối vẫn là c3.

Tỉ lệ sai số nằm giữa các đơn vị cũng đổi trên tập khóa (Bảng 26). Ở Đà Nẵng, tỉ lệ này tăng (v8: 24,1% so với 15,5% ở phần CV), một phần vì sai số trong đơn vị của tập khóa nhỏ hơn hẳn; thứ tự v6 > v7 > v8 giữ nguyên. Đây là một trong các "số xấu" phải báo: trên dữ liệu mới, phần sai số giữa các đoạn đường chiếm tỉ lệ lớn hơn. Một số xấu khác là MdPE của v8 trên tập khóa dương (+0,6%), khác dấu với phần CV.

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

Bảng 26. Tỉ lệ sai số nằm giữa các đơn vị (G*), phần CV và tập kiểm tra cuối. Chung cư: tin không có dự án tính mỗi tin một đơn vị, nên số CV (56,7%) khác số 55,6% ở Phụ lục C.

**Giới hạn.** Tập khóa chỉ mở một lần, nên không có ước lượng thứ hai. Tập khóa chia theo đơn vị chứ không theo thời gian; kịch bản thời gian ở mục 7.4.

### 7.3. Sai số trên thang giá gốc và khoảng dự đoán

**Đã làm gì.** R² trên thang log khó đọc với người dùng và khó so giữa các thị trường có phương sai giá khác nhau. Mục này báo sai số bằng triệu đồng/m² và phần trăm, tính từ dự đoán ngoài fold đã lưu (không học lại), và đo khoảng dự đoán. Khoảng dự đoán được dựng bằng phân vị của sai số log ngoài fold: lấy phân vị 5% và 95% của sai số trên những tin mô hình chưa thấy, rồi áp cho dự đoán của mọi tin. Với Đà Nẵng có hai cách lấy sai số: T0 từ một vòng chia ngẫu nhiên bên trong tập học, U0 từ một vòng chia theo nhóm đơn vị, khớp với kịch bản đơn vị chưa thấy. Với TP. HCM và Hà Nội, sai số lấy thẳng từ lần chạy CV chính.

**Kết quả.** Trên phần CV, v8 sai trung vị 10,4 triệu/m², tức 12,8% giá rao; 68,5% số tin sai dưới 20% (Bảng 27). Văn bản cải thiện cả tin điển hình ở v8, TP. HCM và Hà Nội, trong khi v7 chỉ giảm các sai số lớn (MAE, RMSE giảm, MdAE và MdAPE không đổi).

| | MAE | MdAE | RMSE (triệu/m²) | MdAPE | MdPE | < 10% | < 20% |
|---|---|---|---|---|---|---|---|
| nhà đất v6 | 21,50 | 10,80 | 43,68 | 13,38% | −0,63% | 39,4% | 66,0% |
| nhà đất v7 | 21,24 | 10,83 | 42,91 | 13,45% | −0,37% | 39,1% | 66,2% |
| **v7 − v6** | **−0,27 [−0,48; −0,10]** | +0,03 [−0,12; +0,19] | **−0,76 [−1,20; −0,40]** | +0,07 [−0,08; +0,23] | +0,27 [+0,04; +0,49] | −0,33 [−0,79; +0,12] | +0,26 [−0,17; +0,67] |
| nhà đất v8 | 19,83 | 10,36 | 40,11 | 12,84% | −0,33% | 40,7% | 68,5% |
| **v8 − v7** | **−1,41 [−1,82; −1,03]** | **−0,47 [−0,64; −0,29]** | **−2,81 [−3,97; −1,78]** | **−0,61 [−0,82; −0,42]** | +0,04 | **+1,60 [+1,05; +2,13]** | **+2,24 [+1,65; +2,78]** |
| TP. HCM h2p | 38,73 | 19,91 | 74,81 | 16,80% | −1,36% | 32,0% | 57,0% |
| TP. HCM h7 | 37,60 | 19,62 | 72,58 | 16,54% | −1,21% | 32,4% | 57,8% |
| **h7 − h2p** | **−1,13 [−1,31; −0,95]** | **−0,30 [−0,40; −0,19]** | **−2,23 [−2,71; −1,81]** | **−0,26 [−0,35; −0,17]** | +0,16 [−0,01; +0,34] | **+0,36 [+0,17; +0,54]** | **+0,79 [+0,60; +0,98]** |
| TP. HCM h8s | 33,78 | 17,59 | 66,15 | 15,04% | −0,56% | 35,4% | 61,9% |
| Hà Nội hn_nen | 63,14 | 39,39 | 100,54 | 17,72% | +0,64% | 30,2% | 55,1% |
| Hà Nội hn_7e | 52,05 | 32,72 | 83,47 | 14,82% | +0,33% | 35,6% | 62,9% |
| chung cư c3 | 20,77 | 12,25 | 36,47 | 18,59% | −1,67% | 29,4% | 53,0% |

Bảng 27. Sai số trên thang giá gốc, phần CV (triệu đồng/m²). Hàng hiệu: KTC 95% theo cặp; in đậm là KTC không chứa 0; MdPE của v8 − v7 không có KTC trong kết quả đã lưu. TP. HCM và Hà Nội: bậc cuối h8s, hn_7e kèm bậc so sánh.

Xét theo mức giá, nhà đất Đà Nẵng có xu hướng bị đoán thấp ở nhóm giá cao: MdPE đi từ +1,4% ở nhóm rẻ nhất xuống −5,1% ở nhóm đắt nhất với v6, từ +1,3% xuống −4,3% với v7, và v8 thu hẹp khoảng này còn +0,2% đến −3,1% (Hình 14). TP. HCM lệch ít hơn và đều hơn (h2p từ −2,8% đến −1,3%; h7 từ −3,0% đến −0,9%). Chung cư ngược lại: bị đoán quá cao mạnh ở hai nhóm giá dự đoán cao nhất (+20,7% và +34,5%), khớp với việc khó đoán mức giá của dự án mới.

⟦HÌNH: fig_w4_mdpe_nhom_gia.png⟧

Hình 14. MdPE theo 10 nhóm giá/m² dự đoán: (a) Đà Nẵng nhà đất v6, v7, v8; (b) TP. HCM h7; (c) chung cư c3. Trục dọc riêng cho từng ô; vạch là KTC 95%.

Khoảng dự đoán phủ đúng mức khi sai số được lấy đúng kịch bản. Trên phần CV, U0 phủ 90,7% ở mức 90%, còn T0 chỉ phủ 85,5%, vì sai số của vòng chia ngẫu nhiên nhỏ hơn sai số thật ở đoạn đường chưa thấy (Bảng 28). Trên tập khóa, U0 phủ dư (93,2%) và T0 gần đủ (89,0%); TP. HCM và Hà Nội phủ đúng 90,0% và 90,4% (Bảng 29). Phương pháp không được đổi sau khi xem số, và cả hai cách của Đà Nẵng đều được báo.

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

Bảng 28. Khoảng dự đoán T0, U0 của v6 và v8 trên phần CV. Winkler càng nhỏ càng tốt (phạt cả độ rộng lẫn việc trượt khỏi khoảng).

| Mô hình | Cách | Mức | Độ phủ CV | Độ phủ tập khóa [KTC 95%] | Độ rộng trung vị CV / tập khóa (% giá đoán) |
|---|---|---|---|---|---|
| v6 | T0 | 90% | 83,7% | 87,0% [84,5; 88,9] | 67,7 / 67,6 |
| v6 | U0 | 90% | 90,9% | 92,3% [90,5; 93,7] | 92,8 / 90,0 |
| v8 | T0 | 90% | 85,5% | 89,0% [87,3; 90,3] | 65,8 / 65,3 |
| v8 | U0 | 90% | 90,7% | 93,2% [91,8; 94,2] | 82,7 / 80,7 |
| v8 | T0 | 80% | 73,0% | 78,3% [76,2; 80,1] | 45,6 / 45,6 |
| v8 | U0 | 80% | 81,4% | 84,7% [82,8; 86,2] | 57,9 / 56,3 |
| v6 | T0 | 80% | 70,7% | 75,3% [72,7; 77,5] | 45,9 / 46,1 |
| v6 | U0 | 80% | 81,2% | 84,0% [81,3; 86,1] | 63,2 / 61,3 |
| TP. HCM h8s | sai số ngoài fold | 90% | 90,0% | 90,0% [89,2; 90,7] | 94,1 / 94,1 |
| TP. HCM h8s | sai số ngoài fold | 80% | 80,0% | 80,1% [79,0; 81,1] | 65,7 / 65,7 |
| Hà Nội hn_7e | sai số ngoài fold | 90% | 90,0% | 90,4% [89,7; 91,1] | 86,9 / 86,9 |
| Hà Nội hn_7e | sai số ngoài fold | 80% | 80,0% | 80,7% [79,7; 81,5] | 62,1 / 62,1 |

Bảng 29. Khoảng dự đoán trên tập kiểm tra cuối, ba thành phố. TP. HCM và Hà Nội dùng một cặp phân vị chung cho mỗi thành phố, lấy từ sai số ngoài fold của lần chạy CV chính (phép đo làm sau khi mở tập khóa, 27/11); độ phủ CV của hai thành phố là độ phủ chéo fold.

**Ý nghĩa.** Khoảng dự đoán trung thực nhưng rộng: ở mức 90%, độ rộng là 65–94% giá đoán tùy thành phố và cách lập. Với một tin đoán 50 triệu/m², khoảng 90% có thể trải từ khoảng 33 đến 76 triệu. Như vậy đủ để sàng lọc tin rao lệch xa mặt bằng, chưa đủ để định giá từng căn. Độ rộng phản ánh phần chênh lệch giữa các căn mà tin rao không mô tả được, cộng với nhiễu của chính giá rao.

**Giới hạn.** Độ lệch khi đổi từ thang log về thang gốc không được hiệu chỉnh, nên MdPE âm nhẹ một phần là do cách đổi. Khoảng dự đoán có cùng độ rộng tương đối cho mọi tin, nên không cho biết tin nào khó đoán hơn tin nào. Độ phủ chỉ được bảo đảm cho tin cùng giai đoạn và cùng nguồn với dữ liệu học; với tin mới hơn, khoảng cần được hiệu chỉnh lại định kỳ (mục 7.4).

### 7.4. Đoán tin của các tháng sau

**Đã làm gì.** Tập kiểm tra cuối được chọn theo nhóm đơn vị, nên nó không trả lời được câu hỏi gần với cách dùng thật nhất: học đến hôm nay, đoán tin tháng sau thì sai bao nhiêu. Mô hình học trên tin đăng đến 31/12/2025 và đoán 11.273 tin từ 01/01/2026, sau khi bỏ 272 tin có bản sao ở phần học (mục 8). v6, v7 và v8 chạy cùng cấu hình.

**Kết quả.** Kịch bản này dễ hơn kịch bản chính: v8 đạt R² 0,890 và MdAPE 11,6% (Bảng 30). Văn bản vẫn giúp, nhưng ít hơn: v8 − v7 là +0,0087 [+0,0060; +0,0121], so với +0,0179 ở kịch bản chính; v8 − v6 là +0,0077 [+0,0040; +0,0124], còn v7 − v6 không phân biệt được với 0 (−0,0010 [−0,0031; +0,0013]). Trên tin điển hình, v8 không hơn v6. Vấn đề chính nằm ở chiều thời gian: cả ba mô hình đều đoán thấp, và thấp dần theo tháng; với v8, MdPE là −2,8% ở tháng 1, −3,4% ở tháng 2 và −5,2% ở tháng 3/2026 (Hình 15).

| Mô hình | R² | MdAPE | Tỉ lệ < 10% | Tỉ lệ < 20% |
|---|---|---|---|---|
| v6 | 0,8818 | 11,41% | 45,4% | 73,1% |
| v7 | 0,8807 | 11,93% | 43,1% | 71,9% |
| v8 | 0,8895 | 11,55% | 44,7% | 73,2% |

Bảng 30. Kịch bản tin tương lai (11.273 tin kiểm tra, từ 01/2026).

⟦HÌNH: H5_tin_tuong_lai.png⟧

Hình 15. MdPE theo tháng kiểm tra của v6, v7, v8 (kịch bản tin tương lai).

**Ý nghĩa.** Kịch bản dễ hơn có thể vì mô hình thường đã thấy giá của chính đoạn đường đó; tỉ lệ này chưa được đo. Mức tăng của văn bản nhỏ hơn khớp với kịch bản chia ngẫu nhiên (mục 5.4.3): khi vị trí đã biết, văn bản chủ yếu còn đóng góp phần mô tả tài sản. Độ lệch theo tháng phù hợp với xu hướng giá rao tăng trong mẫu, vốn cũng hiện ra ở việc tháng đăng tin là đặc trưng quan trọng thứ hai của v8. Khi dùng thật, mô hình cần được học lại định kỳ, hoặc cộng thêm một chỉ số xu hướng giá.

**Giới hạn.** Chỉ có 3 tháng kiểm tra, và KTC của tháng 1 và tháng 2 chồng nhau; nguyên nhân của độ lệch chưa được kiểm trực tiếp. Ước đoán ghi trước cho phép này (+0,005 đến +0,012) được đặt sau khi đã thấy kết quả ở kịch bản chia ngẫu nhiên (+0,0097), nên việc kết quả nằm trong khoảng ước đoán mang ít thông tin. MAE và RMSE chưa được đo ở kịch bản này. Xu hướng là của giá rao, chưa chắc là của giá giao dịch.

### 7.5. Trả lời câu hỏi 4

Trên dữ liệu chưa từng thấy, mọi kết luận chính giữ được, và mức tăng nhờ văn bản lặp lại gần như y hệt ở cả ba thành phố. Mô hình đủ tốt để tham khảo nhanh mặt bằng giá/m²: sai số trung vị 11–15%, với khoảng 90% phủ 89–93% giá rao trên tập kiểm tra cuối. Nó chưa đủ để định giá từng căn: khoảng dự đoán rộng, mục tiêu là giá rao chứ không phải giá giao dịch, và mô hình trôi theo thời gian nếu không học lại.

### 7.6. Bản thử nghiệm khái niệm

Để trình bày kết quả, đề tài đóng gói ba mô hình cuối (v8, h8s, hn_7e) thành một ứng dụng web đơn giản chạy trên máy cá nhân, không cần mạng. Người dùng chọn quận, phường, đường, nhập diện tích, loại hình và dán mô tả; ứng dụng trả về giá/m² đoán, khoảng 90%, các yếu tố đẩy giá lên hoặc xuống, và sai số thường gặp của phường đó. Ứng dụng chỉ là bản thử nghiệm: nó chỉ đoán cho đoạn đường đã có trong dữ liệu, đoán giá rao, và không tự cập nhật. Phép kiểm cho thấy ứng dụng cho đúng số đã chấm: dựng lại dự đoán cho toàn bộ tập kiểm tra cuối qua đường nhập một tin của ứng dụng thì khớp, lệch không quá 1e-6 trên thang log.

## 8. Đính chính so với báo cáo tuần 3

**Kịch bản tin tương lai có rò rỉ nhỏ.** Có 259 nhóm tài sản có tin ở cả phần học (đăng đến 31/12/2025) và phần kiểm tra (từ 01/01/2026); ở kịch bản chính, con số tương ứng chỉ là 19 nhóm (38 tin). Bỏ 272/11.545 tin (2,36%) thuộc các nhóm này khỏi phần kiểm tra, không học lại mô hình, R² của mọi bậc giảm khoảng 0,002, còn mức tăng của tọa độ và OSM không đổi (Bảng 31).

| | Phần kiểm tra cũ (n = 11.545) | Bỏ tin có bản sao (n = 11.273) | Hiệu |
|---|---|---|---|
| R² v2 | 0,8697 | 0,8680 | −0,0017 |
| R² v3 | 0,8714 | 0,8697 | −0,0017 |
| R² v4 | 0,8738 | 0,8721 | −0,0017 |
| R² v6 | 0,8836 | 0,8818 | −0,0018 |
| ΔR² tọa độ (v3 − v2) | +0,0017 [−0,0005; +0,0041] | +0,0017 [−0,0006; +0,0040] | 0,0000 |
| ΔR² OSM (v4 − v3) | +0,0024 [+0,0008; +0,0040] | +0,0024 [+0,0007; +0,0040] | 0,0000 |

Bảng 31. Kịch bản tin tương lai trước và sau khi bỏ tin có bản sao ở phần học.

Rò rỉ làm R² của kịch bản tin tương lai cao hơn **ít nhất** 0,002: phép đo chỉ bỏ bản sao đã biết, còn bản gần trùng chưa bắt được có thể làm phần rò rỉ lớn hơn. Kết luận về tọa độ và OSM (mục 3.3 tuần 3) không đổi. Mô hình vẫn đã học trên các bản sao, vì không học lại. Lượt rà soát trước khi mở tập kiểm tra cuối (mục 7.1) không tìm thấy lỗi nào khác làm đổi số hay kết luận của báo cáo tuần 3.

**Đính chính trong tuần.** Cách đọc "mức tăng của 7e chủ yếu là mức giá theo tên đường, xuyên qua ranh phường" đã được ghi lại rồi bác bỏ bằng phép phân tích (mục 5.4.3, Bảng 15): một cột mức giá theo tên đường chỉ lấy lại khoảng 7% mức tăng.

## 9. Vướng mắc và giới hạn

Các giới hạn ở mục 5 của báo cáo tuần 2 và tuần 3 vẫn giữ nguyên. Dưới đây chỉ gồm điểm mới của tuần 4.

- **Dữ liệu là giá rao, không phải giá giao dịch.** Mọi kết luận về độ chính xác là so với giá rao.
- **Các dạng vị trí trùng nhau gần hết.** Mức tăng của một dạng phụ thuộc thứ tự thêm; giá trị Shapley chia lại công bằng hơn nhưng chỉ là mô tả, không phải nhân quả (mục 4).
- **Văn bản.** Bộ kiểm chỉ loại được những kiểu rò rỉ đã nêu, không chứng minh không có rò rỉ. Tiếng lóng chỉ giá ở TP. HCM (906 tin) và Hà Nội (306 tin) đã được bỏ khỏi từ vựng, nhưng vector câu của TP. HCM vẫn nhúng từ văn bản còn tiếng lóng. Vai trò "bù thông tin vị trí" của văn bản mới được suy ra gián tiếp (mục 5.4).
- **Gần trần trên dữ liệu hiện có.** Các cách tinh chỉnh và mọi ý khai phá không phải văn bản đều không qua; chồng thêm ý văn bản lên v8 chỉ được +0,0028 (mục 5.3, 5.5).
- **Chung cư.** Mức giá riêng của dự án mới gần như không đoán được từ dữ liệu hiện có; chỉ khoảng 140 đơn vị nên KTC rất rộng, kể cả trên tập kiểm tra cuối; phép giả không đủ nhạy để kết luận về văn bản (mục 6.4).
- **TP. HCM, Hà Nội.** Không có tọa độ, OSM, ảnh; Hà Nội chưa đo độ chính xác regex, và khóa địa chỉ chỉ được kiểm trên 30 tin (mục 6.2, 6.3).
- **Khoảng dự đoán.** Ở mức 90%, khoảng rộng 65–94% giá đoán tùy thành phố và cách lập; cùng độ rộng tương đối cho mọi tin; độ phủ chỉ bảo đảm cho tin cùng giai đoạn với dữ liệu học (mục 7.3).
- **Theo thời gian.** Mô hình học đến một thời điểm đoán thấp dần; tập kiểm tra cuối chia theo đơn vị nên không đo được điều này (mục 7.4).
- **Tập kiểm tra cuối Đà Nẵng dễ hơn phần CV** một phần do cách chọn (ít nhóm đơn vị lớn). Số CV là ước lượng thận trọng hơn (mục 7.2).
- **Rà soát** do một phiên AI riêng làm, không phải người thứ hai (mục 7.1).
- **Các phần bổ sung 28–29/11** (mục 4.5, 5.7, 6.6) làm sau khi mở tập kiểm tra cuối chính. Bộ đọc vị trí trong đoạn đường chưa đạt ngưỡng; căn hộ chủ đầu tư V có ít phân khu và ba lần sửa mã sau khi thấy số; bộ dữ liệu thứ hai chỉ một tháng, và thiết kế phép đo đổi ba lần sau khi thấy số.

## 10. Kế hoạch tuần tiếp theo

Từ tuần 3, trong chín phép quyết định nhắm cải thiện mô hình cuối nhà đất Đà Nẵng, chỉ hai phép dùng văn bản được giữ (Hình 16). Đổi thuật toán, thêm hoặc bớt cột trên cùng dữ liệu, và chồng thêm ý văn bản lên v8 đều không qua quy tắc. Kế hoạch vì vậy không thêm phép thử mô hình nào, mà chuyển sang tổng hợp và đưa mô hình vào dùng thử.

⟦HÌNH: fig_w4_tong_hop_phep_thu.png⟧

Hình 16. Chín phép quyết định nhắm cải thiện mô hình cuối nhà đất Đà Nẵng từ tuần 3: mỗi dòng là ΔR² so với nền của phép đó, vạch là KTC 95%; đường dọc ở 0 và ở ngưỡng giữ 0,005; ký hiệu theo kết luận. Hai dòng trên cùng là phép của tuần 3.

**Kế hoạch tuần 3 → trạng thái.**

| Việc trong kế hoạch tuần 3 (mục 6) | Trạng thái ở tuần 4 |
|---|---|
| 1. Sửa và kiểm từng cột OSM, ảnh (Phụ lục A tuần 3) | OSM: làm ở 7a (sửa định nghĩa chợ/siêu thị, khử trùng lặp đối tượng, tổng tiện ích 10 nhóm; kiểm bằng mắt 6 đơn vị): không giữ (mục 5.3). Phần cần tải thêm dữ liệu OSM không làm. Ảnh: không sửa riêng từng cột, vì giá trị của ảnh đã đo ở 2a, đường cong độ thưa và Shapley (mục 4.1, 4.3, 4.2) |
| 2. Đo trực tiếp đóng góp của vị trí | Đã làm: 2a (mục 4.1) |
| 3. Xin ý kiến mentor về hướng tiếp theo (vị trí nhỏ hơn đơn vị; OSM/ảnh khi dữ liệu thưa) | ⟦ĐIỀN: người dùng tự viết phần ý kiến mentor⟧. Vị trí nhỏ hơn đơn vị: làm gián tiếp qua văn bản (mục 5.4); OSM, ảnh khi dữ liệu thưa: mục 4.3 |
| 4. Google Open Buildings | Không làm: cần tải dữ liệu; là đặc trưng cấp đơn vị nên bị trần chặn; các sửa OSM ở 7a đã không qua |
| 5. Xác nhận quyền dùng bộ ảnh 0,6 m | Đã được cho phép |
| 6. Xem lại đặc trưng bảng (giá trị hợp nhất, hướng nhà) | Gộp cách viết hướng nhà: làm ở 7a, không vào mô hình cuối vì 7a không giữ (mục 5.3). Giá trị hợp nhất so với regex: đã phân tích, chênh lệch chủ yếu do cách đo, không đổi thứ tự ưu tiên (mục 7.1) |
| 7. Tập kiểm tra cuối giữ nguyên | Giữ đến khi đóng băng; mở và chấm một lần ngày 26/11 (mục 7.2) |
| (Báo cáo tóm tắt tuần 3) Mở rộng sang chung cư, TP. HCM, Hà Nội | Đã làm (mục 6.2–6.4) |

Bảng 32. Trạng thái các việc trong kế hoạch tuần 3.

**Kế hoạch đến báo cáo cuối (1/12/2026).**

1. **Báo cáo cuối:** tổng hợp các tuần; đánh giá mô hình dùng được hay chưa theo từng mục đích (tham khảo, sàng lọc, định giá từng căn); giới hạn và hướng tiếp theo.
2. **Bản thử nghiệm khái niệm chạy cục bộ (đã xong, mục 7.6):** định giá một tin ở cả ba thành phố (giá đoán, khoảng 90%, các yếu tố chính theo SHAP); tra tin của tập kiểm tra cuối; độ tin cậy theo phường. Không đưa lên mạng, không dùng ảnh vệ tinh, không hiện văn bản gốc của tin.
3. Không đổi mô hình nào sau khi đã mở tập kiểm tra cuối. Các phép đo bổ sung 28–29/11 (mục 4.5, 5.7, 6.6) đã xong và được đưa vào báo cáo cuối.

## 11. Tài liệu tham khảo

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
| (d) | Trợ lý AI đọc 50 tin đã che (seed 42); người dùng đọc lại 10 tin | 0 tin lộ; người dùng xác nhận sạch |

**Ví dụ** (câu dựng để minh họa, không phải tin thật; đầu ra chạy bằng hàm `che` của `src/w4/w4_2b_che.py`):

- Trước: "Bán nhà 3 tầng kiệt ô tô, diện tích 85 m2, giá 4,2 tỷ, cách biển sáu mươi mét."
- Sau: "Bán nhà `<số>` tầng kiệt ô tô, diện tích `<số>` `<số>` giá `<số>` `<đv>`, cách biển `<số>` `<đv>`."
- Bước 1 thay cả token dính liền chữ số và dấu câu (ví dụ "m2," thành `<số>`), nên một số dấu phẩy cũng mất; không ảnh hưởng mục đích che.

## Phụ lục B. Danh sách phép thử

Tính từ tuần 3 có 96 phép thử: 12 phép của tuần 3; 31 phép của tuần 4 làm trước lượt rà soát (12 phép phân tích về tổng đóng góp của vị trí, 2 phép vector mô tả, 6 phép chung cư c1–c6 và 3 phép d1–d3, 4 phép TP. HCM, 4 phép tinh chỉnh 7a–7d); và 53 phép làm sau rà soát (7e 3, mức giá theo tên đường 2, phép gộp v9 4, đường cong độ thưa 35, h8 và h8s 2, 7e ở kịch bản chia ngẫu nhiên 1, Hà Nội 1, chung cư c3_7e 1, kịch bản tin tương lai 1, giá trị Shapley 1, bậc vector câu Hà Nội 2). Theo quyết định của người dùng (nhật ký quyết định, điểm 338), các phép của tuần 2 và của thế hệ 2 không được đếm. Các phép đo (đổi giá, đính chính, chẩn đoán, chỉ số sai số, độ bền, tin chỉ biết phường, kiểm trung thực và học thuộc, SHAP, khoảng dự đoán) và lượt khai phá rộng không tính.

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
| hn_pca | Vector câu (Hà Nội) | PT | hn_nen | +0,0247 [+0,0198; +0,0321] | có đóng góp; phép giả không đạt (lệch âm) |
| hn_pca_7e | Vector câu + 7e (Hà Nội) | PT | hn_pca | +0,0437 [+0,0362; +0,0525] | có đóng góp |
| Tin tương lai: v8 − v7 | Văn bản khi đoán tin các tháng sau | PT | v7 | +0,0087 [+0,0060; +0,0121] | có đóng góp |
| Giá trị Shapley | Chia giá trị vị trí cho 4 dạng | PT (mô tả) | L0 | Tọa độ, OSM, ảnh, mức giá khu vực: 23–27% mỗi dạng (kịch bản chính) | mô tả |

Bảng 33. 84 phép thử trong báo cáo này: 31 của tuần 4 trước rà soát độc lập (12 + 2 + 4 + 6 + 3 + 4) và 53 sau đó (7e 3, mức giá theo tên đường 2, phép gộp 4, đường cong độ thưa 35, h8 và h8s 2, chia ngẫu nhiên 1, Hà Nội 1, chung cư 1, tin tương lai 1, Shapley 1, bậc vector câu Hà Nội 2). Cộng 12 phép của tuần 3, tổng 96.

## Phụ lục C. Dữ liệu và các luật riêng của chung cư, TP. HCM, Hà Nội

**Chung cư Đà Nẵng: phễu.** Từ 185.973 tin Đà Nẵng, bỏ tin cho thuê còn 185.968; chỉ giữ căn hộ chung cư còn 30.729; giá và diện tích dương còn 22.999; có phường và có tên đường hoặc tên dự án còn 19.707; giá/m² trong [0,5; 1.500] triệu còn 19.690; khử trùng lặp theo luật C còn 9.449 tin. Tin quảng cáo mở bán của chủ đầu tư (30,7%) được gắn cờ, không loại.

**Chung cư: khử trùng lặp.** Luật A của nhà đất loại 48,6% số tin và gộp nhầm có hệ thống, vì tin không có tên đường bị nối với nhau chỉ theo phường, giá và diện tích. Luật B′ nối hai tin khi cùng tiêu đề, giá, diện tích, hoặc cùng mô tả và diện tích lệch dưới 1 m²; luật C thêm điều kiện "cùng dự án, cùng giá, cùng diện tích". Ba mẫu đọc tay, nhãn do trợ lý AI gán: ở 30 nhóm mà B′ tách ra, 14 nhóm cùng căn, 3 khác căn, 13 không rõ (phần lớn là quảng cáo mở bán), và tỉ lệ 3/30 không vượt ngưỡng ghi trước nên chọn luật C; ở 30 nhóm của B′, 29 nhóm cùng căn; ở 20 nhóm của B′ có từ hai tên dự án trở lên, cả 20 cùng căn.

**Chung cư: gán dự án và tọa độ.** Luật gán dự án bản 1 chỉ chọn đúng 15/28 tin, dưới ngưỡng 80%, nên được viết lại; bản 2 đúng 27/28 trên một mẫu mới, và người dùng đã đọc chéo. Kết quả có 85 dự án, 93,7% số tin có dự án; phần còn lại gồm 157 đơn vị đường × phường với 599 tin. Tọa độ dự án: bậc 1, tên dự án có trong OSM, 18 dự án, 29,7% số tin; bậc 2, giao lộ nhắc trong tin, 28 dự án, 46,6%; bậc 3, giữ vị trí cấp đường/phường, 23,7%. Tập kiểm tra cuối gồm 1.585 tin (16,8%), 102 nhóm dự án, trong đó 28 dự án có tên, chọn theo nhóm dự án và phân tầng theo quận.

**Chung cư: đặc trưng.** Độ đầy của cột gốc (trên 13.655 tin sau luật B′): phòng ngủ 91,2%, phòng tắm 84,8%, hướng nhà 53,2%, hướng ban công 50,4%, số tầng 0,3%. Regex riêng (tầng của căn, hướng nhìn, pháp lý, nội thất, căn góc…) được đo trên 50 tin gán tay: bản 1 đạt 8/16 đặc trưng; bản 2, trên 50 tin mới, chỉ thêm "nội thất đầy đủ" (precision 0,88); bộ cuối gồm 9 đặc trưng. OSM và ảnh được tính lại tại điểm dự án; mức giá khu vực tính trong fold theo phường và quận.

**Chung cư: chẩn đoán c0.** Ba mô hình đơn giản trên các cột của c0 (tuyến tính chỉ với ln diện tích, tuyến tính đủ cột, LightGBM nông) đều ngang mốc trung bình, hiệu từ −0,005 đến −0,026, KTC chứa 0; c0 với tham số của tuần 2 kém mốc 0,090. 22 tin (0,28%) có giá/m² ngoài [15; 400] triệu, chiếm khoảng 11% tổng bình phương sai số; bỏ ra không đổi kết luận. Bỏ tin quảng cáo (còn 5.284 tin), c3 đạt R² 0,191, cũng không đổi kết luận. Phần sai số giữa các đơn vị là 56,2% [42,3; 68,1] ở c0 và 55,6% [41,4; 68,0] ở c3.

**TP. HCM.** Phễu: 1.357.526 tin → 633.543 (đủ đường, phường, quận) → 632.922 (giá/m² trong [0,5; 1.500] triệu) → khử trùng lặp → 306.567 tin. Bước 6 (tin nhà nghi ghi diện tích sàn) chỉ gắn cờ, không loại (0,72% số tin nhà). Trợ lý AI đọc 30 nhóm trùng lặp (0 nhóm khác tài sản) và 30 cặp tên đường sang khóa vị trí (30/30 đúng). Regex trên 50 tin, nhãn gán mù: số tầng 0,90, bốn số đo còn lại 1,00; cờ mặt tiền 0,67 và cờ khu đô thị 0/5, sau một lần sửa vẫn 0,68 và 0,33 trên 50 tin mới, nên bỏ.

**Hà Nội.** Phễu: 1.140.542 tin → 268.739 tin nhà đất (226.528 tin nhà, 42.211 tin đất), không chạm điểm dừng nào (289 tin sai thành phố, 0,056%; 457 tin chạm trần giá/m², 0,089%). Tập kiểm tra cuối 41.458 tin (15,4%), 3.233 nhóm đơn vị; phần CV 227.281 tin.

## Phụ lục D. Khai phá rộng

**Quy trình.** Kho ý gồm 50 ý thuộc bốn nhóm: văn bản đã che (T), đặc trưng từ cột có sẵn (F), mô hình (M), nhiễu nhãn và mẫu học (N); mỗi ý ghi trước phần sai số nó nhắm tới và cách kiểm cơ chế. Sau lọc thô còn 41 ý. Cấu hình rẻ (400 cây, tốc độ học 0,05) được hiệu chuẩn trước: v7 − v6 đạt +0,0052, trong khoảng ghi trước [+0,003; +0,009], đúng dấu ở cả ba phép mốc. Một ý qua sàng lọc khi ΔR² ≥ +0,001 và dương ở ít nhất 3/5 fold. Ý qua sàng lọc được chạy đủ chuẩn (tham số v6, s42, bootstrap 1.000 lần, KTC hiệu chỉnh Holm) và được đề xuất giữ khi KTC Holm nằm trên 0, đạt ΔR² ≥ 0,005 nếu ý tốn kém, và dương ở cả bốn lần chia s43–s46. Phép gộp v9 được ghi trước khi chạy (nhật ký quyết định, điểm 354); mã của ba ý chuyển nguyên văn từ mã khai phá và khớp dự đoán của khai phá, lệch 0.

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

Bảng 34. Mười ý đủ chuẩn của khai phá, trên nền v7 (phần CV, s42; R² v7 0,8469). F06, F07, N07 tính thống kê của cột không có giá trên mọi tin phần CV, kể cả tin kiểm tra của fold; không cột nào dùng giá.

Kiểm cơ chế: T07 khớp với phần ghi trước (giảm phần trong đơn vị −0,0075 trên tổng −0,0076); T08 và T06 không khớp, vì T08 giảm chủ yếu phần giữa các đơn vị (−0,0086).

| Phép | Loại | R² | ΔR² so với v8 [KTC 95%] | ΔMdAPE (điểm %) | ΔMAE (triệu/m²) | Δ phần giữa [KTC] | Δ phần trong [KTC] | Kết luận |
|---|---|---|---|---|---|---|---|---|
| **v9 = v8 + T06 + T07 + T08** | QĐ | 0,8648 → 0,8677 | +0,0028 [+0,0014; +0,0043] | −0,08 [−0,19; +0,05] | −0,28 [−0,44; −0,13] | −0,0003 [−0,0012; +0,0006] | −0,0026 [−0,0036; −0,0016] | **không giữ** (< 0,005) |
| v8 + T06 | PT | 0,8665 | +0,0017 [+0,0008; +0,0026] | −0,04 [−0,14; +0,08] | −0,12 [−0,21; −0,03] | −0,0007 [−0,0013; −0,0002] | −0,0010 [−0,0016; −0,0003] | có đóng góp |
| v8 + T07 | PT | 0,8653 | +0,0005 [−0,0005; +0,0015] | −0,03 [−0,13; +0,08] | −0,02 [−0,13; +0,11] | +0,0010 [+0,0004; +0,0017] | −0,0015 [−0,0023; −0,0008] | không phân biệt được với 0 |
| v8 + T08 | PT | 0,8656 | +0,0008 [−0,0001; +0,0018] | +0,01 [−0,08; +0,12] | −0,09 [−0,18; −0,00] | −0,0003 [−0,0009; +0,0003] | −0,0005 [−0,0011; +0,0001] | không phân biệt được với 0 |

Bảng 35. Phép gộp ba ý khai phá vào v8 (phần CV, s42; KTC 95% theo cặp). ΔPPE10 và ΔPPE20 của v9: +0,13 [−0,25; +0,49] và +0,20 [−0,18; +0,59] điểm %.

Ước đoán ghi trước "+0,002 đến +0,005" là đúng; ước đoán "chủ yếu từ T07" là sai, vì T06 đóng góp nhiều nhất. Các phép kiểm chỉ chạy khi giữ (quét giá trong tiêu đề, phép giả, độ bền) vì vậy không chạy. KTC Holm dùng hai cách xấp xỉ (theo phân phối chuẩn và theo phân vị); hai cách cho cùng kết luận ở cả 10 ý.

## Phụ lục E. Kiểm rò rỉ và rà soát: chi tiết

**Đà Nẵng: bộ kiểm của 7e.**

| Phép kiểm | Loại | n tin | ΔR² [KTC 95%] | Quy tắc ghi trước | Kết quả |
|---|---|---|---|---|---|
| 7e − v7, toàn bộ (để so) | QĐ | 43.187 | +0,0179 [+0,0134; +0,0233] | — | — |
| 7e − v7, bỏ tin có bản gần trùng ở tin học | Đo | 42.898 | +0,0178 [+0,0133; +0,0235] | còn ≥ 0,01 thì loại khả năng học thuộc | loại; 289 tin gần trùng chỉ chiếm 1,3% phần giảm SSE |
| 7e − v7, bỏ tin mẫu | Đo | 43.181 | +0,0179 [+0,0134; +0,0235] | như trên | loại; 6 tin mẫu chiếm 0,1% |
| 7e-txt − v7, học lại sau khi bỏ mọi cụm từ có thể chứa giá | Đo | 43.187 | +0,0172 [+0,0128; +0,0226] | thấp hơn 7e-txt (+0,0173) không quá 0,003 | không thấy rò rỉ giá |
| Phép giả: xáo văn bản giữa các tin, cùng đường ống 7e-txt | Đo | 43.187 | +0,0004 [−0,0001; +0,0010] | \|ΔR²\| ≤ 0,002 | đạt |

Bảng 36. Kiểm trung thực và kiểm học thuộc của 7e. Hai dòng "bỏ tin" chấm lại dự đoán ngoài fold đã lưu, không học lại. Gần trùng: có tin học với cos vector văn bản đã che ≥ 0,97 và diện tích lệch ≤ 1%. Tin mẫu: văn bản đã che (≥ 50 ký tự) trùng nguyên văn một tin học ở đơn vị khác.

Lượt quét giá lọt qua chữ duyệt toàn bộ 49.598 cụm của từ vựng. Không cụm nào chứa tỷ, tỉ, triệu, tr, nghìn hay ngàn; "củ" xuất hiện ở 1 cụm. Các cụm có chữ "giá" nặng nhất là lời quảng cáo không kèm độ lớn ("giá chỉ", "giá siêu", "giá cực tốt"), vì con số đã bị che. Tổng cộng 2.339 cụm bị đánh dấu, chiếm 4,1% tổng |hệ số|; đây là các cụm bị bỏ ở dòng thứ tư của Bảng 36.

**Đà Nẵng: độ bền của 7e theo lần chia.**

| Lần chia | R² v7 → v8 | ΔR² [KTC 95%] | ΔMdAPE (điểm %) |
|---|---|---|---|
| s42 (phép chính) | 0,8469 → 0,8648 | +0,0179 [+0,0134; +0,0233] | −0,61 |
| s43 | 0,8441 → 0,8627 | +0,0186 [+0,0146; +0,0231] | −0,68 |
| s44 | 0,8444 → 0,8647 | +0,0203 [+0,0158; +0,0258] | −0,78 |
| s45 | 0,8451 → 0,8617 | +0,0166 [+0,0130; +0,0207] | −0,66 |
| s46 | 0,8468 → 0,8627 | +0,0159 [+0,0126; +0,0195] | −0,69 |

Bảng 37. Độ bền của 7e − v7 (phép đo, v7 chạy lại ở từng lần chia). Kết quả giữ nguyên chiều ở 4 cách chia fold khác.

**Đà Nẵng: SHAP của các cờ cụm từ.** SHAP trung bình khi cờ bằng 1, quy ra phần trăm: thang máy +1,71% (1.235 tin); lô góc hoặc hai mặt tiền +1,03% (10.209 tin); kinh doanh +0,29%; hẻm xe hơi −2,01% (4.621 tin); cần bán gấp −0,45%; nhà nát hoặc đất trống −0,43%; các cờ khác dưới 0,35%. Tám đặc trưng có |SHAP| trung bình lớn nhất: điểm Ridge 0,273; tháng đăng tin 0,071; mức giá phường 0,059; độ rộng đường 0,056; khoảng cách tới trung tâm 0,056; diện tích 0,038; số điểm du lịch trong 500 m 0,034; số tầng 0,030; 32 thành phần PCA văn bản cộng lại 0,086.

**Kiểm toán mã của 7e.** Một phiên riêng chỉ đọc mã và log xác nhận: TF-IDF và Ridge của mỗi fold ngoài chỉ khớp trên tin học của fold đó; điểm của tin học lấy từ fold trong theo nhóm đơn vị; văn bản đưa vào là bản đã che, cả tiêu đề lẫn mô tả; 15 cột điều chế không dùng giá; bootstrap dùng chung một bộ trọng số cho các mô hình so cặp; không chỗ nào đọc tập kiểm tra cuối. Các điểm nhỏ được nêu (tiếng lóng chưa che, thiếu vài câu lệnh kiểm ở phần phân rã, chưa có KTC cho hiệu phần giữa) đã được xử lý hoặc ghi vào giới hạn.

**Rà soát trước khi mở tập kiểm tra cuối.** Lượt rà soát xếp các điểm theo ba loại: [A] đổi kết luận, [B] đổi số, [C] câu chữ hoặc kiểm thêm; có 0 điểm [A], 0 điểm [B], 8 điểm [C]. Ba chỗ câu chữ được sửa: rò rỉ của kịch bản tin tương lai viết là "ít nhất" 0,002; phép độ nhạy thứ hai của phép đo đổi giá đọc là độ lệch so với trung bình đơn vị; số phép thử đếm từ tuần 3. Tin gần trùng giữa phần học và phần kiểm tra: nhà đất 0,67% số tin, bỏ ra R² của v7 từ 0,8469 xuống 0,8466 và v7 − v6 không đổi; TP. HCM 0,75%, h7 không đổi.

**Giá trị hợp nhất so với regex.** Việc hứa ở tuần 3, làm bằng phép đếm, không chạy mô hình. Trong 37 ca giá trị hợp nhất lệch nhãn mà regex không lệch, 29 ca là cột gốc có giá trị mà mô tả không nhắc tới. Nhãn tay chỉ đọc mô tả, nên các ca này bị tính là "đọc thừa" dù có thể đúng; đây là lỗi đo của nhãn. Mâu thuẫn thật giữa cột gốc và mô tả chỉ có 5 ca, ở 3/50 tin. Trên toàn phần CV, tối đa 9,73% số tin có ít nhất một đặc trưng mà hai nguồn khác nhau. Thứ tự ưu tiên cột gốc trước, regex sau được giữ; ý "thêm cờ khi hai nguồn lệch nhau" đã được thử trong khai phá (F13) và không qua.

## Phụ lục F. Bảng số đi kèm các hình

| Dạng vị trí thêm vào L0 | Đơn vị chưa thấy (s42) | Tỉ lệ so với K5 | Phường chưa thấy | Tỉ lệ so với K5 |
|---|---|---|---|---|
| K1 mức giá khu vực | +0,3434 [+0,3220; +0,3652] | 88% | −0,0526 [−0,2945; +0,2577] | — |
| K2 tọa độ | +0,3766 [+0,3570; +0,3980] | 97% | +0,3450 [+0,2563; +0,4283] | 83% |
| K3 OSM | +0,3834 [+0,3602; +0,4071] | 98% | +0,3978 [+0,3190; +0,4723] | 96% |
| K4 ảnh (55 cột) | +0,3727 [+0,3527; +0,3944] | 96% | +0,3282 [+0,1836; +0,4268] | 79% |
| K6 vị trí đọc từ mô tả | +0,0576 [+0,0475; +0,0671] | 15% | +0,0641 [+0,0340; +0,0896] | 15% |
| K5 cả năm dạng (= v5) | +0,3894 [+0,3684; +0,4118] | 100% | +0,4137 [+0,3577; +0,4821] | 100% |

Bảng 38. ΔR² (thang log) so với L0 [KTC 95%], tham số cố định của tuần 2. Theo quy tắc, 11/12 phép "có đóng góp khi đứng riêng"; riêng K1 ở kịch bản phường chưa thấy "không phân biệt được với 0". Cùng chiều trên thang giá gốc: ΔMAE của K5 là −16,8 triệu/m² (kịch bản chính) và −16,5 triệu/m² (phường chưa thấy).

| Dạng | Kịch bản chính: Shapley [KTC 95%] | Tỉ lệ | Phường chưa thấy: Shapley [KTC 95%] | Tỉ lệ |
|---|---|---|---|---|
| K1 mức giá khu vực | +0,088 [+0,083; +0,095] | 22,9% | −0,004 [−0,085; +0,098] | −0,8% |
| K2 tọa độ | +0,097 [+0,092; +0,103] | 25,2% | +0,127 [+0,087; +0,167] | 30,8% |
| K3 OSM | +0,105 [+0,096; +0,113] | 27,2% | +0,176 [+0,111; +0,239] | 42,8% |
| K4 ảnh | +0,095 [+0,089; +0,102] | 24,7% | +0,112 [+0,049; +0,156] | 27,3% |
| Tổng (cả bốn dạng so với L0) | +0,385 | 100% | +0,411 | 100% |
| Phần trùng (tổng đứng riêng − tổng) | +1,084 [+1,025; +1,148] | | +0,611 [+0,425; +0,912] | |

Bảng 39. Giá trị Shapley của bốn dạng vị trí (ΔR² so với L0, cấu hình rẻ).

| Mức | Tin học mỗi fold | Tin kiểm tra ở phường không còn tin học | R² L0 | R² K1 | R² K5 |
|---|---|---|---|---|---|
| 100% | 34,5–34,6 nghìn | 0 | 0,4452 | 0,7886 | 0,8345 |
| 50% | 15,7–17,0 nghìn | 14 | 0,4167 | 0,7694 | 0,8141 |
| 25% | 7,8–9,0 nghìn | 154 | 0,3530 | 0,7496 | 0,7935 |
| 10% | 3,2–4,4 nghìn | 1.367 | 0,2945 | 0,6874 | 0,7572 |
| 5% | 1,9–3,0 nghìn | 2.075 | 0,2395 | 0,6168 | 0,6931 |
| 2% | 0,9–1,9 nghìn | 8.012 | 0,1197 | 0,4182 | 0,6196 |

Bảng 40. R² của L0, K1, K5 ở từng mức dữ liệu giá (seed rút 42).
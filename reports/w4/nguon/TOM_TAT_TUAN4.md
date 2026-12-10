# Định giá bất động sản Đà Nẵng từ đặc trưng nhà đất, ảnh vệ tinh và bản đồ OSM: tóm tắt tuần 4

Báo cáo tóm tắt tuần 4 (27/11/2026, bổ sung 30/11/2026) · Lê Việt Hoàng

## 1. Tóm tắt

Câu hỏi của tuần 4: tuần 3 cho thấy phần lớn sai số còn lại nằm giữa các tin trên cùng một đơn vị (một con đường trong một phường). Tuần 4 đo xem vị trí đóng góp bao nhiêu, phần sai số còn lại giảm được bằng thông tin gì, kết quả có đứng vững không, và căn hộ khác nhà đất ra sao. Mốc so sánh là v6, mô hình cuối của tuần 3: R² 0,841, MdAPE 13,4%; sai số còn lại 15,9% phương sai của ln(giá/m²), trong đó 12,3 điểm % nằm trong đơn vị.

**Vị trí giải thích thêm 39 điểm % phương sai của ln(giá/m²), nhưng các nguồn vị trí thay được cho nhau:** thêm mọi dạng vị trí vào mô hình chỉ có đặc trưng của căn nhà đưa R² từ 0,445 lên 0,835; ở kịch bản chính, mỗi dạng đứng riêng đã lấy 88–98% phần đó.

**Vị trí cấp đơn vị chủ yếu sửa sai số giữa các đơn vị:** đưa tọa độ và OSM từ cấp phường lên cấp đơn vị giảm phần giữa 2,9 điểm %, phần trong chỉ 0,8 điểm. Sau v8, 84% sai số còn lại nằm trong đơn vị.

**Phần sai số trong đơn vị chỉ giảm nhờ thông tin riêng của từng tin:** văn bản mô tả đưa R² lên 0,865, MdAPE 12,8% (v8), giảm phần trong đơn vị 0,9 điểm; trên một bộ tin rao khác có tọa độ từng tin (bổ sung 28–29/11), gắn đúng tọa độ giảm phần này 1,7 điểm. Tin trong kiệt rẻ hơn mặt tiền cùng đơn vị khoảng 37%, nhưng 33% số tin không cho biết vị trí này.

**Khai thác thêm dữ liệu đang có không giúp:** bốn cách tinh chỉnh và một lượt khai phá 50 ý đều không qua quy tắc giữ, trừ các ý đọc văn bản.

**Kết quả đứng vững, ngoại trừ theo thời gian:** mức tăng nhờ văn bản lặp lại ở TP. HCM và Hà Nội, và trên tập kiểm tra cuối gần y hệt phần CV (+0,019, +0,043, +0,062 R²); nhưng khi đoán tin các tháng sau, mô hình đoán thấp dần đến −5,2% sau 3 tháng.

**Với căn hộ, giá do dự án quyết định (bổ sung 29–30/11):** 68% phương sai ln(giá/m²) của chung cư Đà Nẵng nằm giữa các dự án, 71% của căn hộ chủ đầu tư V nằm giữa các đại đô thị. Phân khu mới của V được đoán với MdAPE 13,3% trên tập kiểm tra cuối; khi đại đô thị đã có tin, giá trung bình của đại đô thị tốt ngang mô hình.

**Kết luận:** mô hình cuối là v8 (Đà Nẵng), h8s (TP. HCM), hn_7e (Hà Nội), c3 (chung cư). Trên tin rao hiện có, nút thắt là thông tin riêng của từng căn, không phải cách xử lý dữ liệu đang có.

## 2. Kết quả

Mục 2 đi theo một mạch: vị trí đóng góp bao nhiêu (2.2); sau khi có vị trí, phần sai số còn lại nằm ở đâu (2.3); phần đó giảm được bằng gì (2.4); kết quả có đứng vững ở thành phố khác, trên dữ liệu chưa từng thấy và theo thời gian không (2.5); và căn hộ khác nhà đất ra sao (2.6). Danh sách đủ các phép thử ở Phụ lục B của báo cáo chi tiết.

### 2.1. Dữ liệu và cách đánh giá

#### 2.1.1. Dữ liệu

Mục tiêu là y = ln(giá/m²). Bảng 1 liệt kê bốn phần chính và hai phần bổ sung.

| Phần | Tin dùng kiểm tra chéo (CV) | Tập kiểm tra cuối | Giá/m² CV | Giá/m² tập kiểm tra cuối | Vị trí trong mô hình cuối | Thông tin khác trong mô hình cuối |
|---|---|---|---|---|---|---|
| Nhà đất Đà Nẵng (gồm shophouse) | 43.187 | 8.324 | 86,0 / 108,2 | 84,0 / 104,2 | mức giá khu vực, tọa độ, OSM | đặc trưng đọc từ mô tả, văn bản |
| Chung cư Đà Nẵng | 7.848 | 1.585 | 69,2 / 76,0 | 64,1 / 76,4 | tọa độ dự án | — |
| Nhà đất TP. HCM | 256.354 | 50.213 | 127,3 / 159,8 | 129,6 / 161,6 | mức giá khu vực | đặc trưng đọc từ mô tả, văn bản |
| Nhà đất Hà Nội | 227.281 | 41.458 | 239,1 / 269,6 | 250,0 / 285,1 | mức giá khu vực | đặc trưng đọc từ mô tả, văn bản |
| Căn hộ chủ đầu tư V (bổ sung) | 9.549 | 1.865 | 71,7 / 79,9 | 88,6 / 97,2 | OSM tại điểm phân khu | đặc trưng căn hộ đọc từ mô tả |
| Nhà đất TP. HCM, bộ tin rao thứ hai (bổ sung) | 8.553 | 1.920 | 47,5 / 68,6 | 51,0 / 73,6 | tọa độ từng tin, đặc trưng vi mô từ bản đồ (mô hình đầy đủ nhất) | cột của bộ dữ liệu |

Bảng 1. Các phần dữ liệu. Hai cột giá/m² ghi trung vị / trung bình của giá rao, triệu đồng/m²; trung bình cao hơn trung vị vì phân bố giá lệch phải, nên MdAPE nên đọc theo trung vị (ví dụ MdAPE 11,2% của v8 trên tập kiểm tra cuối ứng với khoảng 9 triệu/m² ở tin giá trung vị của Đà Nẵng). Ảnh vệ tinh đã thử ở Đà Nẵng nhưng không vào mô hình cuối. Tin rao TP. HCM và Hà Nội không có tọa độ và đơn vị chưa được gắn lên bản đồ, nên h8s và hn_7e không có tọa độ hay OSM; OSM của hai thành phố chỉ được tải cho hai phần bổ sung.

#### 2.1.2. Thuật ngữ

| Khái niệm | Nghĩa |
|---|---|
| Đơn vị; nhóm đơn vị | Một con đường trong một phường; với chung cư là một dự án. Mọi tin cùng đơn vị có cùng tọa độ và cùng OSM. Nhóm đơn vị gộp các đơn vị có cùng một bất động sản đăng lại (3.060 đơn vị thành 2.973 nhóm ở phần CV) |
| Kịch bản | Cách chia fold. **Đơn vị chưa thấy** (chính): mọi tin của một nhóm đơn vị nằm chung một fold, nên khi đoán, mô hình chưa thấy giá của đơn vị đó. **Phường chưa thấy:** cả phường nằm chung một fold. **Chia ngẫu nhiên:** đơn vị của tin cần đoán thường đã có trong dữ liệu học |
| Dự đoán ngoài fold (out-of-fold) | Mỗi tin được đoán bởi mô hình học trên 4 fold còn lại; mọi chỉ số tính trên các dự đoán này |
| Mức giá khu vực (target encoding) | Giá trung bình lồng nhau quận → phường → đơn vị (căn hộ V: quận → đại đô thị → phân khu), tính từ tin học, mỗi cấp co về cấp trên khi ít tin; cấp nào chưa có tin thì dùng cấp trên. Ở kịch bản chính, nó thực chất là mức giá phường. Tin học nhận mức giá từ một vòng chia lồng bên trong phần học, để giống tin cần đoán |
| Đặc trưng đọc từ mô tả | Cột lấy từ tiêu đề và mô tả bằng luật so mẫu (regex): số tầng, mặt tiền, cờ mặt tiền, cờ trong kiệt… |
| OSM | 53 cột từ OpenStreetMap quanh đơn vị: số cửa hàng, trường, tiện ích; khoảng cách tới biển, trung tâm, đường lớn; tỉ lệ các loại đất |
| Ảnh vệ tinh | 55 cột từ ảnh Sentinel-2 độ phân giải 10 m, cửa sổ 2,24 km quanh đơn vị: chỉ số phổ (cây xanh, bê tông, mặt nước, địa hình) và đặc trưng nén từ một mô hình học sẵn trên ảnh vệ tinh |
| Tập kiểm tra cuối (lockbox) | Tin được giữ riêng từ tuần 2, chỉ chấm một lần sau khi đóng băng mô hình |
| MdAPE; MdPE | Trung vị sai số phần trăm tuyệt đối; trung vị sai số phần trăm có dấu (âm là đoán thấp hơn giá rao) |
| Khoảng dự đoán 90% (prediction interval) | Khoảng giá mà 90% giá rao được kỳ vọng rơi vào |

Bảng 2. Thuật ngữ dùng xuyên suốt. Khái niệm chỉ dùng ở một mục được định nghĩa tại mục đó.

#### 2.1.3. Chỉ số và quy tắc

**R² và sai số còn lại:** R² = 1 − MSE/Var(y), tính trên dự đoán ngoài fold. Var(y) là sai số của cách đoán mọi tin bằng giá trung bình, nên R² 0,841 nghĩa là mô hình "giải thích 84,1% phương sai của ln(giá/m²)", và sai số còn lại là 1 − R² = 15,9%. ΔR² +0,01 là giải thích thêm 1 điểm % phương sai. MdAPE tính trên giá gốc.

**Khoảng tin cậy 95% (KTC):** giữ cố định dự đoán ngoài fold, bốc có hoàn lại các nhóm đơn vị rồi tính lại chỉ số, lặp 1.000 lần, lấy vị trí 2,5% và 97,5%. Bốc theo nhóm vì các tin cùng đơn vị có sai số giống nhau; so hai mô hình thì dùng cùng mẫu bốc.

**Quy tắc ghi trước:** mỗi phép thử được ghi vào nhật ký trước khi chạy, kèm ngưỡng và ước đoán. Giữ một thành phần khi KTC của ΔR² nằm hẳn trên 0, và ΔR² ≥ 0,005 nếu thành phần đó tốn kém; phép văn bản có ΔR² > 0,02 phải qua bộ kiểm rò rỉ trước. Ngưỡng đặt trước để không kéo kết quả cho đẹp sau khi thấy số, và vì với 96 phép, vài phép sẽ "qua" do may.

**Tập kiểm tra cuối:** khóa từ 12/11, mở và chấm một lần ngày 26/11. Các phép bổ sung 28–30/11 làm sau đó, chỉ để mô tả, không đổi mô hình cuối nào.

### 2.2. Vị trí đóng góp bao nhiêu?

#### 2.2.1. Tổng đóng góp và phần của từng nguồn

**Câu hỏi:** tuần 3 chưa đo được tổng đóng góp của vị trí, vì mức giá khu vực vào mô hình ngay từ v1. Vị trí đóng góp tổng cộng bao nhiêu, và mỗi nguồn chiếm bao nhiêu?

**Cách làm:** dựng L0, mô hình chỉ có đặc trưng của chính căn nhà (22 cột, R² 0,445), rồi thêm lại từng dạng vị trí và mọi tổ hợp của chúng. Vì bốn dạng chứa phần lớn thông tin giống nhau, dạng nào thêm vào trước sẽ nhận gần hết công; phần tăng được chia bằng giá trị Shapley. Ví dụ bằng số thật với hai dạng: mức giá khu vực đứng riêng thêm +0,342, tọa độ đứng riêng +0,376, có cả hai thêm +0,375. Thêm mức giá trước thì nó được ghi +0,342 và tọa độ chỉ thêm được 0,375 − 0,342 = +0,033; thêm tọa độ trước thì tọa độ được ghi +0,376 và mức giá thêm được 0,375 − 0,376 = −0,001. Shapley lấy trung bình hai thứ tự: mức giá (0,342 − 0,001)/2 = 0,171, tọa độ (0,033 + 0,376)/2 = 0,204; tổng đúng bằng 0,375. Với bốn dạng có 24 thứ tự, tính từ R² của 16 tổ hợp.

| Dạng vị trí | Đứng riêng: ΔR² so với L0 | Phần chia theo Shapley, đơn vị chưa thấy (kịch bản chính) | Phần chia theo Shapley, phường chưa thấy | Kết luận |
|---|---|---|---|---|
| Mức giá khu vực | +0,342 | +0,088 (23%) | −0,004 (−1%) | Mất tác dụng khi phường chưa có tin nào |
| Tọa độ | +0,376 | +0,097 (25%) | +0,127 (31%) | Dùng được ở cả hai kịch bản |
| OSM | +0,380 | +0,105 (27%) | +0,176 (43%) | Dùng được ở cả hai; quan trọng nhất khi phường chưa có giá |
| Ảnh vệ tinh | +0,371 | +0,095 (25%) | +0,112 (27%) | Dùng được ở cả hai kịch bản |
| Cả bốn dạng | +0,385 | +0,385 | +0,411 | Vị trí giải thích thêm khoảng 39 điểm % phương sai |

Bảng 3. Đóng góp của bốn dạng vị trí vào R², nhà đất Đà Nẵng, phần CV. Cột "đứng riêng" ở kịch bản chính; trong ngoặc là tỉ lệ trên tổng.

**Kết quả:** mỗi dạng đứng riêng đã lấy 88–98% phần đóng góp chung, và ở kịch bản chính bốn dạng gần ngang nhau. Khi cả phường chưa có tin học, mức giá khu vực là mức trung bình của quận, quá thô vì trong một quận có phường đắt gấp nhiều lần phường khác (đứng riêng: ΔR² −0,050 [−0,29; +0,26]); OSM và tọa độ thay vai trò đó.

**Vì sao OSM và ảnh mang thông tin giá:** chúng không chứa giá mà mô tả nơi đó trông như thế nào (gần biển, đông tiện ích, mật độ xây dựng), điều tương quan với giá ở bất cứ đâu. Ngoài ra, các đơn vị gần nhau có vector OSM và ảnh gần giống nhau, nên mô hình cũng dùng chúng để nhận ra vị trí như tọa độ: ảnh đứng riêng thêm ngang tọa độ, nhưng thêm sau tọa độ và OSM thì gần như không thêm gì. Đề tài chưa tách hai cơ chế này.

**Ý nghĩa:** ở thang v1–v6 của tuần 2–3, tọa độ và OSM trông như đóng góp ít chỉ vì mức giá khu vực đã vào trước.

#### 2.2.2. Khi dữ liệu giá thưa

**Câu hỏi:** mức giá khu vực chỉ tốt khi khu vực có nhiều tin rao. Ở một khu vực mới hay một thành phố ít tin rao thì tọa độ, OSM và ảnh, vốn có sẵn cho mọi nơi, bù được bao nhiêu?

**Cách làm:** giả lập một thị trường ít tin rao bằng cách bỏ bớt dữ liệu học.

Bước 1, chọn những nơi "còn tin rao": xáo ngẫu nhiên một lần 2.973 nhóm đơn vị của phần CV; ở mức p, chỉ giữ p% nhóm đứng đầu danh sách cùng toàn bộ tin của chúng, các nhóm còn lại coi như chưa từng có tin rao (mức 2% chỉ giữ 60 nhóm). Sáu mức 100%, 50%, 25%, 10%, 5%, 2% lồng nhau.

Bước 2, học trên dữ liệu đã bỏ bớt: trong mỗi fold của kịch bản chính, mọi thứ học từ giá (mô hình, mức giá khu vực, điểm văn bản) chỉ dùng tin học thuộc nhóm được giữ. Tọa độ, OSM và ảnh giữ nguyên cho mọi tin.

Bước 3, đoán trên cùng một tập tin: phần cần đoán giữ đủ 43.187 tin ở mọi mức, nên mọi hiệu số là so theo cặp.

Bước 4, so hai mô hình học trên cùng dữ liệu: K1 = L0 + mức giá khu vực; K5 = K1 + tọa độ, OSM, ảnh và hai cờ vị trí đọc từ mô tả. Văn bản (cấu hình v8, không có vector câu) cũng được thêm vào K1 để so.

| Phần nhóm đơn vị còn tin rao trong dữ liệu học | 100% | 50% | 25% | 10% | 5% | 2% |
|---|---|---|---|---|---|---|
| R² của nền L0 (chỉ đặc trưng căn nhà) | 0,445 | 0,417 | 0,353 | 0,294 | 0,240 | 0,120 |
| R² của K1 = L0 + mức giá khu vực | 0,789 | 0,769 | 0,750 | 0,687 | 0,617 | 0,418 |
| R² của K5 = K1 + tọa độ, OSM, ảnh, hai cờ vị trí | 0,835 | 0,814 | 0,793 | 0,757 | 0,693 | 0,620 |
| Tọa độ, OSM, ảnh và hai cờ vị trí thêm vào mức giá khu vực (K5 − K1) [KTC 95%] | +0,046 [0,036; 0,057] | +0,045 [0,032; 0,059] | +0,044 [0,033; 0,056] | +0,070 [0,052; 0,091] | +0,076 [0,055; 0,100] | +0,201 [0,152; 0,248] |
| Văn bản (cấu hình v8) thêm vào mức giá khu vực | +0,047 | — | +0,036 | +0,048 | +0,048 | +0,043 |

Bảng 4. Mức R² của ba mô hình và phần dữ liệu vị trí ngoài, văn bản thêm vào mô hình chỉ có mức giá khu vực (ΔR²), khi dữ liệu giá thưa dần; phần CV, seed rút 42. Hai seed rút khác cho K5 − K1 = +0,028 và +0,035 ở mức 10%, +0,180 và +0,188 ở mức 2%.

**Kết quả:** khi còn từ 25% số nhóm đơn vị có tin rao trở lên, dữ liệu vị trí ngoài chỉ thêm khoảng +0,044; khi còn 2%, phần thêm lên khoảng +0,20, đến từ tọa độ và OSM (phần của ảnh không phân biệt được với 0). Lý do: ở mức 2%, 19% số tin cần đoán nằm ở phường không còn tin học nào, nên mức giá khu vực của chúng chỉ còn mức quận. Văn bản thêm khoảng +0,04 đến +0,05 ở mọi mức, nên ở mức 2% chỉ bù được 21% [16; 28] phần của dữ liệu vị trí ngoài: hồi quy Ridge của văn bản học quan hệ "chữ → giá" từ tin học, nên yếu đi khi tin học ít (R² riêng của điểm Ridge giảm từ 0,73 xuống 0,35). Đây không phải rò rỉ: giá của tin cần đoán không đi vào đặc trưng của chính nó.

**Tự đánh giá phương pháp:** hai mô hình học trên cùng dữ liệu và đoán cùng một tập tin, nên hiệu số công bằng. Nhưng bỏ ngẫu nhiên khác thiếu dữ liệu thật: ngoài thực tế cả một vùng thường cùng trống, còn ở đây 60 nhóm còn lại rải khắp thành phố (kịch bản phường chưa thấy ở 2.2.1 mô phỏng kiểu thiếu theo vùng tốt hơn). Bỏ bớt tin cũng làm mô hình có ít dữ liệu để học tác động của diện tích, số tầng…, nên mức tăng có thể lẫn phần "tọa độ, OSM giúp học khi ít dữ liệu". KTC không tính việc nhóm nào được giữ, nên đã chạy thêm hai seed rút: mức 2% bền, mức 10% không. Tham số mô hình chỉnh ở dữ liệu đầy đủ, dùng nguyên ở mọi mức. Vì vậy chiều của kết quả đáng tin; độ lớn chỉ là ước lượng cho tình huống "ít tin rao, rải đều".

**Ý nghĩa:** dữ liệu vị trí ngoài đáng giá nhất khi mở rộng sang khu vực ít giao dịch, và văn bản không thay được chúng ở đó.

### 2.3. Sai số còn lại nằm ở đâu?

Mục này tách phần sai số còn lại thành hai loại để biết phải tìm thông tin gì tiếp: sai số chung của cả đơn vị (mô hình đoán lệch mức giá của con đường đó) và chênh lệch giữa các tin trên cùng đơn vị.

#### 2.3.1. Cách tách hai phần sai số

Cách tách giống trần v6 của tuần 3. Ký hiệu và số của v6:

1. Lấy dự đoán ngoài fold ŷ~i~ của v6 cho N = 43.187 tin phần CV. Phần dư của tin i là r~i~ = y~i~ − ŷ~i~, với y~i~ = ln(giá rao/diện tích).
2. Gom các tin theo J = 3.060 đơn vị; đơn vị j có n~j~ tin và phần dư trung bình r̄~j~. Tổng bình phương phần dư tách đúng thành hai phần: Σ~i~ r~i~² = Σ~j~ n~j~·r̄~j~² + Σ~j~ Σ~i∈j~ (r~i~ − r̄~j~)² = G + T. G là sai số chung của từng đơn vị, T là độ lệch của từng tin quanh trung bình đơn vị nó. Với v6: G = 1.011,5; T = 2.583,6; G + T = 3.595,0. Đây là đẳng thức chính xác, hai phần không chồng nhau.
3. Hiệu chỉnh: kể cả khi mô hình đoán đúng hoàn toàn mức giá mọi đơn vị, r̄~j~ vẫn khác 0 do nhiễu của từng tin (phương sai khoảng s²/n~j~), nên G bị thổi phồng trung bình Σ~j~ n~j~·s²/n~j~ = J·s². Độ nhiễu trong đơn vị ước bằng s² = T/(N − J) = 2.583,6/40.127 = 0,0644, nên J·s² = 197,0. Chuyển phần này từ G sang T: G\* = G − J·s² = 814,4; T\* = T + J·s² = 2.780,6.
4. Chia cho N·Var(y) = 43.187 × 0,5235 = 22.607: phần giữa = G\*/(N·Var y) = 0,036; phần trong = T\*/(N·Var y) = 0,123; tổng = Σ~i~ r~i~²/(N·Var y) = MSE/Var(y) = 1 − R² = 0,159.

Phần giữa cũng là số điểm R² tối đa mà một đặc trưng cấp đơn vị hoàn hảo có thể thêm. Bước 2 chính xác; bước 3 là ước lượng (giả định độ nhiễu như nhau ở mọi đơn vị), nên ranh giới hai phần là ước lượng còn tổng luôn đúng.

#### 2.3.2. Hai phần sai số qua các bậc mô hình

| Bậc | Thông tin | Sai số còn lại | Phần giữa đơn vị | Phần trong đơn vị | Kết luận |
|---|---|---|---|---|---|
| A_P | đặc trưng căn nhà, mức giá khu vực, tọa độ và OSM tính cho cả phường | 20,1% | 6,6 | 13,5 | mốc cấp phường |
| v4 | tọa độ và OSM tính cho từng đơn vị | 16,4% | 3,7 | 12,7 | giảm chủ yếu phần giữa |
| v6 | + tinh chỉnh tham số | 15,9% | 3,6 | 12,3 | mốc của tuần 4 |
| v7 | + vector câu của mô tả | 15,3% | 3,3 | 12,0 | giảm cả hai phần, ít |
| **v8** | + điểm Ridge trên toàn bộ từ vựng | **13,5%** | **2,1** | **11,4** | **giảm cả hai phần; mô hình cuối** |

Bảng 5. Sai số còn lại (% phương sai ln(giá/m²)) của các bậc mô hình nhà đất Đà Nẵng và hai phần của nó (điểm %), phần CV, kịch bản chính. A_P là v4 với tọa độ và OSM thay bằng giá trị của cả phường (phép đo bổ sung 28/11).

⟦HÌNH: H8_sai_so_giua_trong.png⟧

Hình 1. Sai số còn lại của các bậc mô hình nhà đất Đà Nẵng, chia phần giữa các đơn vị (xanh) và phần trong đơn vị (cam); số là điểm % phương sai ln(giá/m²).

**Kết quả:** từ cấp phường lên cấp đơn vị, tọa độ và OSM giảm phần giữa 2,9 điểm, phần trong chỉ 0,8 điểm. Phần trong vẫn giảm một ít vì mô hình cây cho cùng một giá trị OSM tác động khác nhau lên các loại nhà đất, nên "phần giữa là trần của đặc trưng cấp đơn vị" chỉ là xấp xỉ.

**Ý nghĩa:** sau v8, phần trong đơn vị còn 11,4 điểm, tức 84% sai số còn lại; thêm một nguồn vị trí cấp đơn vị nữa sẽ không chạm được phần này.

### 2.4. Giảm phần sai số trong đơn vị bằng gì?

Mục này thử ba hướng: đọc văn bản mô tả của từng tin (2.4.1), lấy vị trí chi tiết hơn đơn vị (2.4.2), và khai thác thêm dữ liệu đang có (2.4.3); mục 2.4.4 gom mức giảm của mọi hướng.

#### 2.4.1. Văn bản mô tả

**Câu hỏi:** nguồn rẻ nhất mô tả khác biệt giữa các căn là đoạn mô tả của tin. Nó thêm được bao nhiêu?

**Cách làm, v7:** mọi con số và đơn vị giá, diện tích trong mô tả được che trước khi dùng. Mô tả đã che → mô hình ngôn ngữ PhoBERT (`vietnamese-embedding`) biến mỗi mô tả thành vector 768 chiều → PCA nén còn 32 chiều (khớp trên tin học của từng fold) → thêm 32 cột vào v6.

**Cách làm, v8:** cùng mô tả đã che → TF-IDF: mỗi tin thành một vector thưa khoảng 50.000 chiều, mỗi chiều là trọng số của một cụm 1–3 âm tiết có ở ít nhất 20 tin; không dùng mô hình ngôn ngữ → hồi quy Ridge học ln(giá/m²) trên tin học của fold → một cột "giá ước từ lời rao", cộng 15 cột cờ cụm từ ghi trước (hẻm xe hơi, nở hậu, lô góc…). v8 vẫn giữ 32 cột vector câu của v7. Tin học nhận điểm từ một vòng chia lồng 5 fold, nên không tin nào được chấm bởi mô hình đã học giá của chính nó.

| Bậc | Thêm gì | R² | ΔR² so với bậc trước [KTC 95%] | MdAPE | Kết luận |
|---|---|---|---|---|---|
| v6 | mức giá khu vực, tọa độ, OSM, tham số chỉnh (tuần 2–3) | 0,841 | — | 13,4% | mốc |
| v7 | + 32 cột vector câu | 0,847 | +0,0059 [+0,0036; +0,0089] | 13,5% | Giữ |
| **v8** | + điểm Ridge trên TF-IDF và 15 cột cờ cụm từ | **0,865** | **+0,0179 [+0,0134; +0,0233]** | **12,8%** | **Giữ: mô hình cuối** |

Bảng 6. Hai bậc văn bản của nhà đất Đà Nẵng, phần CV.

**Kiểm rò rỉ:** ước đoán ghi trước cho v8 là +0,002 đến +0,006, dựa trên việc v7 đã có vector câu và từng cụm từ riêng lẻ tương quan rất yếu với phần dư của v7. Mức tăng thật +0,0179 ngay dưới ngưỡng 0,02, nhưng đầu trên KTC vượt 0,02 và gấp 3 ước đoán, nên bộ kiểm rò rỉ vẫn được chạy đủ. Mỗi phép nhắm một đường giá có thể lọt vào văn bản:

Quét từ vựng: dò cả 50.000 cụm tìm chữ số, đơn vị giá (tỷ, triệu, nghìn) và tiếng lóng chỉ giá ("tỏi", "củ", "k"). Không cụm nào chứa đơn vị giá; 2.339 cụm bị đánh dấu "có thể liên quan giá", chiếm 4,1% tổng độ lớn hệ số. Bỏ cả 2.339 cụm rồi học lại, mức tăng còn +0,0172.

Tin gần trùng: một bất động sản đăng lại với mô tả gần như giống hệt có thể để mô hình "nhớ" giá từ bản ở phần học. Có 289 tin cần đoán như vậy, chỉ đóng góp 1,3% phần giảm sai số; bỏ chúng đi mức tăng vẫn còn +0,018. Tin mẫu (mô tả soạn sẵn dùng cho nhiều tin) chỉ có 6 tin, đóng góp 0,1%.

Phép thử giả (placebo): chạy lại đúng pipeline nhưng xáo văn bản giữa các tin. Nếu mức tăng đến từ cách dựng pipeline chứ không từ nội dung văn bản, nó sẽ còn nguyên; kết quả về +0,0004 (ngưỡng đạt: dưới 0,002).

Độ ổn định và kiểm toán mã: mức tăng cùng chiều ở cả 5 cách chia fold (+0,0159 đến +0,0203); một phiên AI riêng chỉ đọc mã và log xác nhận từ vựng và Ridge chỉ khớp trên tin học, văn bản đưa vào là bản đã che, 15 cột cờ không dùng giá, và không chỗ nào đọc tập kiểm tra cuối.

**Kết quả:** gần như toàn bộ mức tăng của v8 đến từ điểm Ridge; 15 cột cờ cho mức tăng không phân biệt được với 0. v8 chính xác hơn cả trên tin điển hình: MdAPE giảm 0,6 điểm, tỉ lệ tin sai dưới 20% tăng 2,2 điểm, MAE giảm 1,4 triệu/m², nhóm giá cao bớt bị đoán thấp (−4,3% còn −3,1%).

**Văn bản giúp ở đâu:** khớp Ridge một lần trên toàn phần CV để đọc hệ số (mô tả, không phải phép kiểm), các cụm có hệ số lớn nhất phần lớn là địa danh và mô tả vị trí ("biển", tên khu, "thôn", "xã"), phần còn lại là đặc điểm căn (tầng, mặt tiền, kinh doanh làm tăng giá; kiệt, vườn, trọ làm giảm giá). Vì nhiều cụm là tên đường, có thể nghi điểm Ridge chỉ học "giá theo tên đường" (một con đường đi qua nhiều phường: đơn vị cần đoán chưa có tin, nhưng cùng tên đường ở phường khác có thể đã có). Kiểm bằng cách dựng thẳng một cột "mức giá theo tên đường" rồi thêm vào v7: nó chỉ thêm +0,0012, khoảng 7% mức tăng của điểm Ridge; tin có tên đường chưa từng xuất hiện trong tin học vẫn được lợi +0,0076. Khi đơn vị đã có trong dữ liệu học (chia ngẫu nhiên), bước v7 → v8 thêm +0,0097, và 86% phần giảm nằm trong đơn vị.

**Ý nghĩa:** văn bản vừa bù thông tin vị trí khi đơn vị chưa có giá, vừa mô tả khác biệt giữa các căn; phần lợi không chủ yếu đến từ tên đường.

#### 2.4.2. Vị trí chi tiết hơn đơn vị

**Câu hỏi:** biết vị trí riêng của từng tin thì giảm được phần trong đơn vị bao nhiêu? Tin rao Đà Nẵng không có tọa độ từng tin, nên câu hỏi được trả lời bằng hai phép đo riêng, đều làm sau khi mở tập kiểm tra cuối.

**Cách làm, phép 1 (tọa độ từng tin, trên một bộ tin rao khác):** bộ tin rao nhà đất TP. HCM công khai trên Kaggle, tin đăng 8–9/2025, có tọa độ từng tin. Đơn vị dựng bằng con đường có tên gần nhất (không phải hẻm) trong 300 m, ghép với phường. Mốc so sánh là cùng các tọa độ thật nhưng xáo giữa các tin trong cùng đơn vị: hai bên có đúng cùng tập điểm, chỉ khác điểm nào gắn cho tin nào, nên hiệu số đo đúng giá trị của việc biết vị trí từng tin. Đặc trưng vi mô: đường có tên gần nhất là hẻm hay không, khoảng cách tới đường chính và tới đường lớn.

| Mô hình | R² CV | MdAPE CV | R² tập kiểm tra riêng | MdAPE tập kiểm tra riêng | Kết luận |
|---|---|---|---|---|---|
| Tọa độ thật nhưng xáo giữa các tin trong đơn vị | 0,845 | 24,3% | 0,847 | 23,8% | mốc so sánh |
| Tọa độ thật của từng tin | 0,860 | 23,3% | 0,865 | 23,2% | Có cải thiện: +0,018 [+0,008; +0,028] trên tập kiểm tra riêng |
| Tọa độ thật + đặc trưng vi mô từ bản đồ | 0,876 | 21,7% | 0,879 | 21,7% | Có cải thiện thêm: +0,014 [+0,007; +0,024] |

Bảng 7. Bộ tin rao thứ hai (TP. HCM): 8.553 tin ở phần CV, 1.920 tin ở tập kiểm tra riêng (505 đơn vị, giữ từ trước mọi mô hình, mở một lần). Các mô hình không dùng ô khai báo "trong hẻm" của bộ dữ liệu.

**Kết quả phép 1:** tọa độ thật hơn mốc +0,015 [+0,009; +0,021] trên phần CV và +0,018 trên tập kiểm tra riêng, toàn bộ ở phần trong đơn vị (Bảng 9).

**Cách làm, phép 2 (mặt tiền hay trong kiệt, ở Đà Nẵng):** hồi quy so các tin trên cùng một đơn vị, dựa vào việc người đăng tự ghi "mặt tiền" hay "kiệt" trong mô tả; đây là phép mô tả, không phải mô hình dự đoán.

| Nhóm vị trí (mốc: tin mặt tiền cùng đơn vị) | Đất: chênh giá/m² [KTC 95%] | Nhà: chênh giá/m² [KTC 95%] |
|---|---|---|
| Trong kiệt, mọi tin | −36,9% [−40,1; −33,6] | −37,3% [−39,5; −35,0] |
| Kiệt hẹp nhất (đất dưới 4,5 m; nhà dưới 3 m) | −45,2% [−48,9; −41,2] | −44,1% [−46,8; −41,1] |
| Kiệt từ 4,5 m | −30,1% [−33,5; −26,4] | −31,7% [−34,4; −28,9] |
| Không rõ vị trí | −12,5% [−15,2; −9,8] | −15,4% [−18,1; −12,6] |
| Số đơn vị có cả hai loại / số tin | 206 / 8.589 | 238 / 8.970 |

Bảng 8. Giá/m² của từng nhóm cao hay thấp hơn tin mặt tiền trên cùng một đơn vị bao nhiêu phần trăm (số âm là rẻ hơn), nhà đất Đà Nẵng. Chỉ so các tin trên cùng đơn vị với nhau, sau khi đã tính đến diện tích, chiều ngang, lô góc, sổ và tháng đăng (với nhà thêm số tầng, số phòng ngủ, loại nhà). Số mô tả, vì bộ đọc vị trí chưa đạt ngưỡng.

**Kết quả phép 2:** gộp đất và nhà, kiệt dưới 3 m rẻ hơn kiệt từ 4,5 m thêm 22,4% [18,9; 25,8]; vào sâu từ 50 m không rẻ hơn rõ (−1,3% [−9,6; +7,6]). Thông tin vị trí này giải thích 17–22% phương sai ln(giá/m²) trong đơn vị còn lại sau biến kiểm soát.

**Giới hạn:** phép 1 đổi thiết kế ba lần sau khi thấy số (đều ghi nhật ký trước bước tiếp theo), dữ liệu chỉ khoảng một tháng, và bộ này nghèo cột hơn bộ chính nên MdAPE chung cao hơn. Ở phép 2, 32,9% số tin không cho biết mặt tiền hay trong kiệt; bộ đọc vị trí từ mô tả chỉ đúng 86% (mặt tiền) và 72% (trong kiệt), dưới ngưỡng 90%, và sai số phân loại kéo các mức chênh về phía 0. Vì vậy thông tin này chưa được đưa vào mô hình.

**Ý nghĩa:** vị trí chi tiết hơn đơn vị giúp đúng phần sai số mà đặc trưng cấp đơn vị không với tới; muốn dùng thật cần địa chỉ hoặc tọa độ chính xác của từng căn. Từ các phép đo này, đề tài viết một giao thức 7 bước để đo giá trị của OSM và ảnh khi có tọa độ từng căn (tài liệu kèm).

#### 2.4.3. Khai thác thêm dữ liệu đang có

**Câu hỏi:** trước khi đi tìm dữ liệu mới, sắp xếp lại dữ liệu đang có (tạo hoặc sửa đặc trưng, đổi mô hình, đổi mẫu học) còn giảm được sai số không?

**Cách làm, tinh chỉnh:** bốn cách trên nền v7: sửa định nghĩa OSM và gộp cách viết hướng nhà; lọc bớt đặc trưng; ghép LightGBM, XGBoost và Ridge; thêm giá của 10 đơn vị lân cận.

**Cách làm, khai phá:** 50 ý thuộc bốn nhóm (văn bản, đặc trưng từ cột có sẵn, mô hình, mẫu học), chạy theo ba bước. Bước 1: chạy nhanh bằng cấu hình rẻ (400 cây, tốc độ học 0,05), còn 41 ý chạy được. Bước 2: lọc theo luật ghi trước (ΔR² ≥ +0,001 và dương ở ít nhất 3/5 fold), còn 10 ý. Bước 3: chạy đủ quy trình chuẩn cho 10 ý; ý qua thì gộp vào v8 thành phép quyết định v9. Để tránh "qua do may": cấu hình rẻ được hiệu chuẩn trước trên phép v6 → v7 đã biết (cho +0,0052, đúng khoảng); ở bước 3, KTC được nới theo phương pháp Holm–Bonferroni (khi so 10 ý cùng lúc, ý chắc nhất phải qua ngưỡng chặt gấp 10 lần bình thường, ý thứ hai gấp 9 lần, và cứ thế); ý được đề xuất phải dương ở cả 4 lần chia dự phòng. Danh sách 50 ý: `experiments/khai_pha/KHO_Y_TUONG.md`; kết quả cả 41 ý, kể cả ý trượt: `experiments/khai_pha/BAO_CAO_KHAI_PHA.md`.

⟦HÌNH: H2b_tong_hop_phep_quyet_dinh.png⟧

Hình 2. Chín phép quyết định nhắm cải thiện mô hình cuối nhà đất Đà Nẵng: 2 phép tuần 3 (hai dòng trên), v7, bốn cách tinh chỉnh, v8, và v9 là phép gộp 3 ý qua vòng khai phá. Mỗi thanh là R² tăng (dương) hay giảm (âm) so với mô hình nền ghi trong ngoặc; vạch đen là KTC 95%. Phép được giữ khi vạch nằm hẳn bên phải 0 và, với thành phần tốn kém, thanh vượt đường đứt 0,005; làm kém đi là khi vạch nằm hẳn bên trái 0.

**Kết quả (Hình 2):** không cách tinh chỉnh nào qua; lọc đặc trưng còn làm kém đi. Trong lượt khai phá, chỉ ba ý qua và cả ba đều đọc văn bản; gộp cả ba vào v8 chỉ thêm +0,0028 [+0,0014; +0,0043], dưới ngưỡng 0,005.

**Giới hạn:** lọc và xác nhận cùng dùng phần CV, nên ý thắng có xu hướng trông tốt hơn thực tế, và Holm–Bonferroni chỉ hiệu chỉnh cho 10 ý ở bước 3. Điểm yếu này chỉ làm đẹp một kết luận dương; kết luận ở đây là âm.

**Ý nghĩa:** nút thắt là thông tin mới, không phải cách xử lý dữ liệu đang có.

#### 2.4.4. Tổng kết: mức giảm theo từng loại thông tin

| Thay đổi | Dữ liệu | Giảm phần giữa đơn vị [KTC 95%] | Giảm phần trong đơn vị [KTC 95%] | Kết luận |
|---|---|---|---|---|
| Tọa độ, OSM: cấp phường → cấp đơn vị (A_P → v4) | Đà Nẵng | −2,9 [−3,7; −2,2] | −0,8 [−0,9; −0,6] | 79% phần giảm nằm giữa các đơn vị |
| Vector câu (v6 → v7) | Đà Nẵng | −0,3 [−0,6; −0,1] | −0,3 [−0,4; −0,2] | giảm ít, chia đều hai phần |
| Điểm Ridge (v7 → v8) | Đà Nẵng | −1,2 [−1,6; −0,8] | −0,6 [−0,8; −0,4] | 66% phần giảm nằm giữa các đơn vị |
| Điểm Ridge (h7 → h8s) | TP. HCM | −0,8 [−1,0; −0,7] | −3,3 [−3,5; −3,0] | 79% phần giảm nằm trong đơn vị |
| Văn bản (hn_nen → hn_7e) | Hà Nội | −2,2 [−2,9; −1,6] | −4,2 [−4,5; −3,8] | 66% phần giảm nằm trong đơn vị |
| Tọa độ thật của từng tin so với tọa độ xáo trong đơn vị | Bộ tin rao thứ hai (TP. HCM) | +0,2 [−0,1; +0,5] | −1,7 [−2,3; −1,2] | toàn bộ phần giảm nằm trong đơn vị |
| Tọa độ thật + đặc trưng vi mô từ bản đồ, so với tọa độ xáo | Bộ tin rao thứ hai (TP. HCM) | −0,4 | −2,8 [−3,4; −2,2] | 88% phần giảm nằm trong đơn vị |

Bảng 9. Mức giảm sai số còn lại theo hai phần (điểm %), phần CV, kịch bản chính của từng bộ dữ liệu. Các bộ dữ liệu có phương sai và cách dựng đơn vị khác nhau, nên chỉ so chiều và tỉ lệ, không so thẳng độ lớn giữa các dòng.

**Kết quả và ý nghĩa:** vị trí cấp đơn vị chủ yếu giảm phần giữa; phần trong đơn vị chỉ giảm rõ khi có thông tin riêng của từng tin, là văn bản hoặc tọa độ thật của từng tin. Vậy "vị trí chính xác hơn có giúp không" có câu trả lời là có, nhưng chỉ khi vị trí đó khác nhau giữa các tin cùng đơn vị.

### 2.5. Kết quả có đứng vững không?

Các mục trên đều làm trên phần CV nhà đất Đà Nẵng. Mục này kiểm kết quả ở thành phố khác (2.5.1), trên dữ liệu chưa từng thấy (2.5.2), và khi đoán tin của các tháng sau (2.5.3).

#### 2.5.1. Ở TP. HCM và Hà Nội

**Câu hỏi:** kết quả của văn bản có phải đặc thù của Đà Nẵng?

**Cách làm:** áp đúng cấu hình văn bản của v8 cho nhà đất TP. HCM và Hà Nội, cùng quy tắc giữ và bộ kiểm rò rỉ.

**Kết quả:** bước văn bản qua quy tắc giữ và bộ kiểm rò rỉ ở cả hai thành phố: +0,0410 [+0,0373; +0,0450] ở TP. HCM (h7 → h8s) và +0,0634 [+0,0532; +0,0764] ở Hà Nội (hn_nen → hn_7e), so với +0,0179 ở Đà Nẵng. Mức tăng lớn hơn ở hai thành phố mà mô hình nền không có tọa độ và OSM, và phần lớn nằm trong đơn vị (Bảng 9). Có tin dùng tiếng lóng cho giá ("tỏi" = tỷ) mà bước che số không bắt; các cụm này được bỏ khỏi từ vựng, và kết quả của TP. HCM không đổi.

#### 2.5.2. Trên tập kiểm tra cuối

**Câu hỏi:** các lựa chọn mô hình làm trên phần CV có đứng được trên dữ liệu chưa từng thấy?

**Cách làm:** chấm mô hình cuối của mỗi phần một lần trên tập kiểm tra cuối (Bảng 10).

| Phần | Mô hình cuối | R² CV | R² tập kiểm tra cuối [KTC 95%] | MdAPE CV | MdAPE tập kiểm tra cuối | Mức tăng nhờ văn bản: CV / tập kiểm tra cuối |
|---|---|---|---|---|---|---|
| Nhà đất Đà Nẵng | v8 | 0,865 | 0,898 [0,885; 0,909] | 12,8% | 11,2% | +0,018 / +0,019 |
| Nhà đất TP. HCM | h8s | 0,841 | 0,849 [0,837; 0,859] | 15,0% | 14,9% | +0,041 / +0,043 |
| Nhà đất Hà Nội | hn_7e | 0,814 | 0,828 [0,808; 0,846] | 14,8% | 14,5% | +0,063 / +0,062 |
| Chung cư Đà Nẵng | c3 | 0,198 | 0,506 [−0,042; 0,668] | 18,6% | 19,1% | — |
| Căn hộ chủ đầu tư V (bổ sung) | c3 | 0,602 | 0,02 [−0,56; 0,39] | 10,8% | 13,3% | — |

Bảng 10. Mô hình cuối trên phần CV và tập kiểm tra cuối (chấm một lần). Căn hộ chủ đầu tư V có tập kiểm tra cuối riêng, mở ngày 29/11.

**Kết quả:** mức tăng nhờ văn bản lặp lại gần như y hệt ở cả ba thành phố; đây là kết quả vững nhất. Đà Nẵng trên tập kiểm tra cuối cao hơn CV khoảng 0,03 R² ở mọi bậc (Hình 3). Đã kiểm: không đơn vị nào của tập kiểm tra cuối nằm trong dữ liệu học; một phần do tập kiểm tra cuối ít đơn vị lớn vốn khó đoán, phần còn lại do mô hình học trên nhiều dữ liệu hơn và biến động mẫu. Với hai bộ căn hộ, KTC quá rộng để kết luận (mục 2.6). Khoảng dự đoán 90% của v8 phủ 89–93% giá rao (tùy cách lập) nhưng rộng khoảng 67–80% giá đoán; ở TP. HCM và Hà Nội phủ 90,0% và 90,4%, rộng 94% và 87% giá đoán.

⟦HÌNH: H1b_bac_thang_cot.png⟧

Hình 3. Các bậc mô hình nhà đất Đà Nẵng: R² (a) và MdAPE (b) trên phần CV (xanh) và tập kiểm tra cuối (cam); vạch đen là KTC 95%.

**Ý nghĩa:** nên đọc kết quả Đà Nẵng theo khoảng R² 0,865–0,898, MdAPE 11–13%. Mô hình đủ để tham khảo nhanh mặt bằng giá/m² (sai số trung vị 11–15%), chưa đủ để định giá từng căn.

#### 2.5.3. Khi đoán tin các tháng sau

**Câu hỏi:** tập kiểm tra cuối chia theo đơn vị, nên không cho biết mô hình có trôi theo thời gian không. Khi học trên tin cũ để đoán tin mới, sai số ra sao?

**Cách làm:** học trên tin đến hết 12/2025, đoán tin của 1–3/2026 (Hình 4).

⟦HÌNH: H5b_tin_tuong_lai.png⟧

Hình 4. Sai số có dấu trung vị (MdPE) theo tháng của tin cần đoán; âm là đoán thấp hơn giá rao. Phần kiểm tra đã bỏ 272 tin có bản đăng lại của cùng bất động sản ở phần học.

**Kết quả:** v8 đạt R² 0,890, MdAPE 11,6%; kịch bản này dễ hơn kịch bản chính vì mô hình thường đã thấy giá của chính đơn vị. Nhưng cả ba bậc đều đoán thấp dần: v8 −2,8% ở tháng 1, −3,4% ở tháng 2, −5,2% ở tháng 3, vì giá rao tăng đều trong mẫu; văn bản không sửa được độ lệch này.

**Ý nghĩa:** dùng thật cần học lại hằng tháng, hoặc cộng một chỉ số xu hướng giá.

### 2.6. Căn hộ: giá do dự án quyết định

Với nhà đất, vị trí là con đường; với căn hộ, vị trí là một điểm (tòa nhà, dự án), nên câu hỏi chính là đoán được giá của một dự án chưa có tin đến đâu. Hai bộ dữ liệu được làm riêng: chung cư Đà Nẵng (2.6.1, tuần 4) và căn hộ của chủ đầu tư V (2.6.2, bổ sung 29–30/11, tập kiểm tra cuối riêng); mục 2.6.3 đặt hai bộ cạnh nhau, với các số chính ở Bảng 13.

#### 2.6.1. Chung cư Đà Nẵng

**Cách làm:** chung cư bị loại khỏi phễu nhà đất từ tuần 1, nên có pipeline riêng: luật khử trùng riêng (luật của nhà đất gộp nhầm các căn giống hệt nhau trong một dự án), gán 93,7% số tin vào 85 dự án, dò tọa độ dự án, rồi thang c0–c6 như nhà đất, kịch bản chính là dự án chưa thấy. Mô hình chỉ có cột gốc (c0) cho R² âm, nên một loạt phép chẩn đoán được chạy trước khi tin vào thang: pipeline không lỗi, và giá cực đoan là thật (đọc tay 20 tin của 5 dự án sai nhiều nhất: không tin nào sai số liệu).

**Kết quả:** cái khó nằm ở dự án, không ở căn hộ: 68% phương sai ln(giá/m²) nằm giữa các dự án, trung vị giá/m² giữa các dự án lớn chênh khoảng 6 lần, còn trong từng dự án thì hẹp. Dự án đã có tin được đoán tốt gấp đôi dự án mới (Bảng 13). Chỉ tọa độ dự án được giữ (c3); nhưng thay tọa độ dự án bằng vị trí cấp đường/phường cho kết quả gần như nhau (ΔR² khoảng 0), tức cái giúp là có thông tin vị trí, chưa phải vị trí chính xác. OSM và ảnh không giúp; văn bản thêm +0,074 nhưng không được giữ vì phép giả không đạt (với 58 dự án, phép giả không đủ nhạy).

**Giới hạn:** cách giải thích "OSM làm kém vì mô hình học thuộc vector OSM của từng dự án" chưa kiểm.

#### 2.6.2. Căn hộ chủ đầu tư V

**Câu hỏi:** đặt từ góc nhìn chủ đầu tư: khi mở bán một phân khu mới trong một đại đô thị đã có tin rao thứ cấp, tin rao của các phân khu khác giúp ước giá/m² chính xác đến đâu? Đại đô thị là một khu đô thị quy mô lớn do chủ đầu tư V phát triển, gồm nhiều cụm tòa căn hộ và tiện ích chung; phân khu là một cụm tòa nhà hay một đợt mở bán mang tên riêng bên trong đại đô thị. Tên thật được thay bằng mã.

**Dữ liệu:** từ 762.800 tin căn hộ toàn quốc, giữ 18.243 tin của chủ đầu tư V ở Hà Nội (11.519), TP. HCM (6.055) và Hưng Yên (669), thuộc 23 đại đô thị. 37,8% tin chỉ ghi tên đại đô thị, nên kịch bản chính chỉ dùng tin ghi rõ phân khu: 38 phân khu, 26 ở phần CV và 12 ở tập kiểm tra cuối (giữ từ trước mọi mô hình). Vì vậy Hưng Yên gần như vắng mặt (667/669 tin chỉ ghi đại đô thị).

⟦HÌNH: fig_vin_phuong_sai.png⟧

Hình 5. Phần phương sai ln(giá/m²) căn hộ chủ đầu tư V: giữa đại đô thị, giữa phân khu trong cùng đại đô thị, trong phân khu.

**Kết quả:** giá do đại đô thị quyết định: 71% phương sai nằm giữa các đại đô thị, chỉ 1–2% giữa các phân khu trong cùng đại đô thị (ước đoán ghi trước là 10–25%), 28% trong từng phân khu (Hình 5). Trên thang c0–c5, chỉ 39 cột OSM tại điểm phân khu qua quy tắc giữ (c3; Bảng 13); mức giá khu vực (c1), tọa độ phân khu (c2), tinh chỉnh tham số (c4: +0,021 [−0,034; +0,081]) và văn bản (c5: −0,008 [−0,040; +0,013]) đều không qua. Độ chính xác của c3 phụ thuộc mạnh vào việc mô hình đã thấy gì (Bảng 11). Trên tập kiểm tra cuối, c3 đoán thấp có hệ thống khoảng 9%, R² chỉ 0,02 vì vài phân khu đắt bị đoán thấp, và khoảng dự đoán 90% chỉ phủ 84% giá rao; 8 phân khu thuộc đại đô thị chưa thấy chiếm 71% tổng bình phương sai số.

| Tình huống | Mô hình chưa thấy gì | MdAPE | R² |
|---|---|---|---|
| Căn mới trong phân khu đã có tin | căn đó | 6,4% | 0,79 |
| Phân khu mới, phần CV | cả phân khu | 10,8% | 0,60 |
| Phân khu mới, tập kiểm tra cuối (12 phân khu) | cả phân khu | 13,3% [9,9; 18,7] | 0,02 [−0,56; 0,39] |
| trong đó: đại đô thị đã có tin (4 phân khu, tách sau khi mở) | cả phân khu | 11,2% [8,1; 16,5] | — |
| trong đó: đại đô thị chưa thấy (8 phân khu, tách sau khi mở) | cả phân khu và đại đô thị | 17,2% | — |
| Đại đô thị mới, phần CV | cả đại đô thị | 24,9% | 0,24 |

Bảng 11. Độ chính xác của bậc cuối c3 theo tình huống.

**Vì sao OSM giúp (kiểm 30/11, mô tả sau khi mở tập kiểm tra cuối):** giả thuyết ban đầu là các phân khu cùng đại đô thị nằm sát nhau nên có OSM gần giống nhau, và OSM chỉ giúp nhận ra phân khu mới thuộc đại đô thị nào. Để kiểm, 26 phân khu cần đoán ở phần CV được chia theo việc đại đô thị của chúng đã có phân khu khác trong dữ liệu học hay chưa (Bảng 12).

| Nhóm phân khu cần đoán | Tin / phân khu | c0 | c1 (+ mức giá khu vực) | c2 (+ tọa độ) | c3 (+ OSM) | Đoán bằng giá trung bình của đại đô thị | Phần giảm sai số của c3 so với c0 |
|---|---|---|---|---|---|---|---|
| Đại đô thị đã có tin | 7.435 / 14 | 14,3% | 15,4% | 7,6% | 9,6% | 9,7% | 59%; KTC của mức giảm chạm 0 |
| Đại đô thị chưa có tin | 2.114 / 12 | 22,7% | 22,9% | 26,1% | 16,2% | — | 41%; KTC nằm hẳn dưới 0 |

Bảng 12. MdAPE theo nhóm, phần CV, kịch bản chính. "Phần giảm sai số" là tỉ lệ của tổng mức giảm bình phương sai số (thang log) của c3 so với c0 nằm ở mỗi nhóm.

**Kết quả kiểm:** khi đại đô thị đã có tin, OSM chỉ tốt ngang cách đoán thô bằng giá trung bình của đại đô thị, và tọa độ có giúp tốt hơn: ở nhóm này OSM chủ yếu cho biết phân khu thuộc đại đô thị nào (phân khu học giống nhất theo OSM cùng đại đô thị ở 11/14 phân khu). Khi đại đô thị chưa có tin, OSM vẫn giảm sai số rõ còn tọa độ thì không: OSM còn mang thông tin về khu xung quanh, áp được sang đại đô thị khác. Mức giá khu vực làm kém chủ yếu ở ba phân khu của một đại đô thị (MdAPE 46–58%), trong khi giá trung bình đại đô thị thì tốt; tức thông tin này có ích nhưng cách đưa vào mô hình cây chưa khai thác được, nguyên nhân chưa rõ. Theo luật ghi trước, kết luận là "chưa rõ" (59% nằm giữa ngưỡng bác 50% và ngưỡng ủng hộ 70%): giả thuyết đúng ở nhóm đại đô thị đã có tin, nhưng không giải thích được mức giảm ở nhóm chưa có tin.

**Ý nghĩa:** khi mở bán phân khu mới trong một đại đô thị đã có tin rao, giá trung bình của đại đô thị là điểm xuất phát đơn giản và tốt ngang mô hình; với đại đô thị mới, sai số gần gấp đôi.

**Giới hạn:** ít phân khu nên KTC rất rộng; ba lần sửa mã sau khi thấy số (đều ghi nhật ký); năm phân khu chỉ có tọa độ thô; giá là giá rao.

#### 2.6.3. Điểm chung và khác biệt

| | Chung cư Đà Nẵng | Căn hộ chủ đầu tư V |
|---|---|---|
| Tin ở phần CV | 7.848 (gán vào 85 dự án) | 9.549 (26 phân khu, kịch bản chính) |
| Phương sai ln(giá/m²) nằm giữa các dự án / đại đô thị | 68% giữa dự án | 71% giữa đại đô thị; 1–2% giữa phân khu cùng đại đô thị |
| Đoán dự án / phân khu mới, phần CV | MdAPE 18,6%, R² 0,198 | MdAPE 10,8%, R² 0,602 |
| Dự án / phân khu đã có tin | MdAPE 8,7%, R² 0,683 | MdAPE 6,4%, R² 0,79 |
| Tọa độ | giữ (c3, +0,307 [+0,075; +0,506]) | không qua (c2, +0,188 [−0,033; +0,482]) |
| OSM | không giúp (điểm ước lượng −0,130) | giữ (c3, +0,252 [+0,096; +0,529]) |
| Mức giá khu vực | không qua (+0,140 [−0,056; +0,350]) | làm kém (c1, −0,166 [−0,577; +0,100]) |
| Văn bản | +0,074 [+0,013; +0,170], không giữ vì phép giả không đạt | không thêm (−0,008) |
| Mô hình cuối | c3 = cột gốc + tọa độ dự án | c3 = đặc trưng căn hộ + 39 cột OSM tại điểm phân khu |

Bảng 13. So sánh hai bộ dữ liệu căn hộ, kịch bản dự án / phân khu chưa thấy. ΔR² so với bậc liền trước được giữ của từng thang.

**Điểm chung:** ở cả hai bộ, khoảng 70% phương sai nằm ở cấp dự án hay đại đô thị; khi dự án đã có tin, sai số chỉ 6–9%; khi dự án mới, sai số tăng gấp đôi hoặc hơn.

**Khác biệt:** OSM giúp ở căn hộ V nhưng không giúp ở chung cư Đà Nẵng; tọa độ thì ngược lại. Một cách giải thích, chưa kiểm: các phân khu của V nằm sát nhau trong cùng đại đô thị, nên OSM và tọa độ giúp nhận ra "thuộc khu nào"; các dự án chung cư Đà Nẵng nằm rải rác, nên mỗi vector OSM gần như riêng một dự án và mô hình dễ học thuộc.

**Ý nghĩa:** muốn đoán được dự án hay đại đô thị mới cần dữ liệu cấp dự án (chủ đầu tư, năm bàn giao, phân khúc, giá mở bán), không phải thêm đặc trưng vị trí.

## 3. Đính chính

| Mục | Đã viết | Đúng là |
|---|---|---|
| Báo cáo tuần 3, kịch bản tin tương lai | R² tính trên phần kiểm tra gồm cả 272 tin thuộc 259 nhóm bất động sản có bản sao ở phần học | Bỏ các tin này, R² mọi bậc giảm khoảng 0,002; mức tăng của tọa độ và OSM không đổi, kết luận tuần 3 không đổi |
| Khai báo phép thử TP. HCM | Sót điều khoản kiểm rò rỉ | Lỗi được ghi lại; điều khoản vẫn được áp trước khi giữ kết quả |

Bảng 14. Các điểm đính chính trong tuần 4.

## 4. Vướng mắc

**Giá rao, không phải giá giao dịch:** mọi độ chính xác là so với giá rao.

**Thiếu thông tin riêng từng căn:** 84% sai số còn lại của v8 nằm trong đơn vị, nhưng khoảng một phần ba số tin không cho biết mặt tiền hay trong kiệt, không tin nào có tọa độ; với căn hộ, chưa có dữ liệu cấp căn (tầng, view, nội thất) hay cấp dự án (năm bàn giao, phân khúc).

**Khoảng dự đoán còn rộng,** và nhóm giá cao nhất vẫn bị đoán thấp khoảng 3%.

**TP. HCM và Hà Nội** không có tọa độ, OSM, ảnh trong mô hình chính; Hà Nội chưa đo độ chính xác của regex.

**Giới hạn của các phép kiểm:** bộ kiểm rò rỉ chỉ loại được những kiểu đã nêu, không chứng minh không có rò rỉ. Các phép bổ sung 28–30/11 làm sau khi mở tập kiểm tra cuối chính; bộ đọc vị trí trong đơn vị chưa đạt ngưỡng, và một số phép có sửa mã hoặc đổi thiết kế sau khi thấy số (đã ghi nhật ký).

## 5. Kế hoạch đến báo cáo cuối (1/12/2026)

**Đối chiếu kế hoạch tuần 3:** đã đo tổng đóng góp của vị trí, OSM và ảnh khi dữ liệu thưa, mở rộng sang chung cư, TP. HCM, Hà Nội; đã sửa định nghĩa OSM (không giữ); vị trí nhỏ hơn đơn vị được đo gián tiếp qua văn bản và trực tiếp ở phần bổ sung. Google Open Buildings không làm, vì là đặc trưng cấp đơn vị nên không chạm được phần sai số trong đơn vị.

**Báo cáo cuối:** tổng hợp các tuần; đánh giá mô hình dùng được hay chưa theo từng mục đích (tham khảo, sàng lọc, định giá từng căn); giới hạn và hướng tiếp theo.

**Bản thử nghiệm khái niệm (đã xong):** một ứng dụng web đơn giản chạy trên máy, đóng gói ba mô hình cuối để định giá một tin (giá đoán, khoảng 90%, các yếu tố chính). Dự đoán của ứng dụng khớp đúng mô hình đã chấm trên toàn bộ tập kiểm tra cuối.

**Không đổi mô hình nào** sau khi đã mở tập kiểm tra cuối.

## 6. Tài liệu tham khảo

1. Law, S., Paige, B., & Russell, C. (2019). Take a look around: Using street view and satellite images to estimate house prices. *ACM Transactions on Intelligent Systems and Technology*, *10*(5), 1–19.
2. TiniX AI. (2026). *Tinix Vietnam Real Estate Listings 2025-2026* [Bộ dữ liệu]. Hugging Face. <https://huggingface.co/datasets/tinixai/vietnam-real-estates>
3. Shen, L., & Ross, S. (2021). Information value of property description: A machine learning approach. *Journal of Urban Economics*, *121*, 103299.
4. Baur, K., Rosenfelder, M., & Lutz, B. (2023). Automated real estate valuation with machine learning models using property descriptions. *Expert Systems with Applications*, *213*, 119147.
5. Shapley, L. S. (1953). A value for n-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the Theory of Games II* (pp. 307–317). Princeton University Press.
6. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, *6*(2), 65–70.

Nguồn dữ liệu và công cụ khác: OpenStreetMap (qua Overpass và bản trích Việt Nam của Geofabrik); bộ tin rao thứ hai trên Kaggle (qmanhbeo, 2025); Sentinel-2 L2A (AWS Open Data); `vietnamese-embedding` (PhoBERT-base); LightGBM. Chi tiết phương pháp và mọi phép thử ở báo cáo chi tiết tuần 4; phép kiểm OSM của chủ đầu tư V ở `results/vin/KIEM_OSM_DT.md`.

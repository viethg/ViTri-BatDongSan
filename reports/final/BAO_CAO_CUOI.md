# Định giá bất động sản từ tin rao: Đà Nẵng, TP. HCM và Hà Nội. Báo cáo cuối

Báo cáo cuối (⟦ĐIỀN: ngày nộp⟧) · Lê Việt Hoàng

## 1. Tóm tắt

**Câu hỏi.** Từ một tin rao bán nhà đất (không có tọa độ, chỉ có tên đường, phường, vài thông số và đoạn mô tả), đoán được giá/m² chính xác đến đâu? Thông tin nào quyết định độ chính xác đó: đặc trưng của chính căn nhà, vị trí (tọa độ, bản đồ OpenStreetMap, ảnh vệ tinh) hay nội dung mô tả?

**Cách làm.**

- Dùng 51.511 tin nhà đất Đà Nẵng (6/2025–3/2026) từ một bộ tin rao công khai; mục tiêu là ln(giá/m²); mô hình chính là LightGBM.
- Đánh giá ở kịch bản khó: mô hình phải đoán cho đoạn đường mà nó chưa thấy giá nào.
- Mọi phép thử ghi trước khi chạy, có khoảng tin cậy 95%. Khoảng 16% dữ liệu được giữ riêng làm tập kiểm tra cuối, chỉ mở một lần khi mọi quyết định đã đóng.
- Sau đó lặp lại các bước chính ở TP. HCM, Hà Nội và căn hộ chung cư Đà Nẵng.

**Kết quả chính.**

- **Độ chính xác.** Trên tập kiểm tra cuối: Đà Nẵng R² 0,898, sai số phần trăm trung vị (MdAPE) 11,2%; TP. HCM 0,849 và 14,9%; Hà Nội 0,828 và 14,5%. Với Đà Nẵng nên đọc theo khoảng: R² 0,865–0,898, MdAPE 11–13%.
- **Vị trí quyết định khoảng một nửa phương sai giá**, nhưng các nguồn thông tin vị trí trùng nhau khoảng 3/4. Nơi đã có giá xung quanh thì chỉ cần mức giá khu vực; nơi chưa có thì tọa độ và OpenStreetMap thay được.
- **Ảnh vệ tinh không thêm gì** khi đã có tọa độ và OpenStreetMap, kể cả ảnh 0,6 m và bộ mã hóa ảnh mạnh.
- **Văn bản mô tả**, trong các nguồn đã thử, là nguồn duy nhất còn thêm được đáng kể: +0,024 R² ở Đà Nẵng, +0,056 ở TP. HCM, +0,068 ở Hà Nội. Mức tăng lặp lại gần như y hệt trên tập kiểm tra cuối.
- **Các cách cải thiện thuật toán đã thử** (đổi mô hình, ghép mô hình, lọc đặc trưng, 41 ý khai phá) chỉ thêm tối đa +0,003 R², dưới ngưỡng giữ.
- **Theo thời gian,** mô hình đoán thấp dần (độ lệch từ −2,8% lên −5,2% trong 3 tháng), nên khi dùng thật cần học lại định kỳ.

**Đánh giá.** Mô hình đủ tốt để tham khảo nhanh mặt bằng giá/m² của một tin hay một đoạn đường. Chưa đủ để định giá từng căn thay cho thẩm định: khoảng dự đoán 90% còn rộng 65–94% giá đoán, mục tiêu là giá rao chứ không phải giá giao dịch, và mô hình trôi theo thời gian. Bằng chứng hiện có gợi ý bước tiếp theo nên là dữ liệu tốt hơn (giá giao dịch, địa chỉ chính xác, thông tin cấp căn) hơn là thuật toán tốt hơn.

## 2. Bài toán

**Thông điệp:** đề tài kế thừa một nghiên cứu dùng ảnh để định giá nhà, nhưng đo ở điều kiện khó và chặt hơn.

- **Chọn đề tài.** Từ năm hướng ứng dụng thị giác máy tính trong bất động sản, đề tài chọn dự đoán giá/m². Lý do: có dữ liệu công khai lớn, có nghiên cứu gốc để đối chiếu, có ảnh vệ tinh miễn phí. Bốn hướng còn lại (phân loại ảnh nhà, phát hiện vi phạm xây dựng, trích xuất giấy tờ, tour ảo 3D) thiếu dữ liệu hợp pháp hoặc quá nặng so với thời gian.
- **Nghiên cứu gốc.** Law và cộng sự (2019) dự đoán giá nhà ở London từ thuộc tính căn nhà, ảnh mặt đường và ảnh hàng không.
- **Điều chỉnh của đề tài:**
  - bỏ ảnh mặt đường, vì không có nguồn hợp pháp và tin rao không có địa chỉ chính xác;
  - giữ ảnh vệ tinh, thêm bản đồ OpenStreetMap (OSM) và nội dung mô tả;
  - đánh giá ở kịch bản "đoạn đường chưa thấy" kèm khoảng tin cậy, thay vì chia dữ liệu ngẫu nhiên.

## 3. Dữ liệu

**Thông điệp:** dữ liệu tin rao nhiều nhưng bẩn; sau khi lọc và khử tin đăng lại, Đà Nẵng còn khoảng 51 nghìn tin, và tin chỉ định vị được tới đoạn đường.

### 3.1. Nguồn và phễu lọc

- **Nguồn:** bộ tin rao công khai trên Hugging Face (TiniX AI, 2026), khoảng 3,5 triệu tin toàn quốc, 6/2025–3/2026.
  - Mỗi tin có tiêu đề, mô tả, loại hình, quận, phường, tên đường, giá, diện tích và một số thông số.
  - **Không có tọa độ.** Giá là **giá rao**, không phải giá giao dịch.
- **Phễu Đà Nẵng nhà đất** (Hình 1): 185.973 tin còn 51.511 tin sau 7 bước.
  - Ba bước bỏ nhiều nhất: bỏ căn hộ chung cư (30.729 tin, xử lý riêng ở mục 7.6), thiếu tên đường hoặc phường (43.942 tin), khử tin đăng lại (49.153 tin, 48,8%).
  - Gần một nửa số tin trước bước cuối là tin đăng lại. Không khử thì một căn bị tính nhiều lần, làm sai cả thống kê lẫn đánh giá.

⟦HÌNH: H0_pheu_du_lieu.png⟧

Hình 1. Phễu dữ liệu nhà đất Đà Nẵng: số tin còn lại sau mỗi bước.

### 3.2. Đơn vị vị trí và định vị

- **Đơn vị vị trí là đường × phường**, tức phần của một con đường nằm trong một phường, vì tin chỉ có tên đường và phường.
  - Sau khi trừ diện tích và loại hình, quận giải thích 42% phương sai còn lại của ln(giá/m²), phường 20%, đường × phường thêm 14%, phần còn lại 24%.
  - Như vậy ba cấp vị trí giải thích khoảng 76% phần còn lại, và chia tới đường × phường vẫn có thêm thông tin.
- **Định vị:**
  - Dựng ranh 47 phường (theo đơn vị hành chính mới) từ dữ liệu ranh giới mở.
  - Ghép mỗi đơn vị với đoạn đường cùng tên trên OSM, trong hoặc sát phường đó.
  - Khoảng 85% số tin định vị được tới đoạn đường; khi chấm tay 80 đoạn đường, 99,0% số tin được gán đúng. Số còn lại chỉ biết tới phường.

### 3.3. Bốn phần dữ liệu

| Phần | Tin gốc | Tin dùng kiểm tra chéo (CV) | Tập kiểm tra cuối | Thông tin vị trí dùng được |
|---|---|---|---|---|
| Nhà đất Đà Nẵng | 185.973 | 43.187 | 8.324 | mức giá khu vực, tọa độ, OSM, ảnh vệ tinh |
| Chung cư Đà Nẵng | 30.729 | 7.848 | 1.585 | mức giá khu vực, tọa độ dự án |
| Nhà đất TP. HCM | khoảng 1,36 triệu | 256.354 | 50.213 | mức giá khu vực |
| Nhà đất Hà Nội | khoảng 1,14 triệu | 227.281 | 41.458 | mức giá khu vực |

Bảng 1. Bốn phần dữ liệu. TP. HCM và Hà Nội chỉ dùng thông tin có trong tin, không có tọa độ, OSM hay ảnh.

- TP. HCM và Hà Nội được đưa vào để kiểm tra kết quả có lặp lại ở thị trường lớn hơn không. Hai thành phố dùng cùng cách làm như Đà Nẵng (lọc, regex, mô hình), có điều chỉnh cho từng thành phố.
- Với chung cư, tọa độ dự án được dò tự động: khoảng 30% số tin khớp tên dự án trên OSM, 47% lấy theo giao lộ nhắc trong tin, còn lại lấy vị trí cấp đường/phường.

## 4. Đặc trưng

**Thông điệp:** mỗi nhóm đặc trưng trả lời một câu hỏi riêng, và được thêm vào mô hình lần lượt từng nhóm để đo đúng phần đóng góp.

| Nhóm | Nguồn | Nội dung | Ghi chú |
|---|---|---|---|
| Thông tin của tin | Cột có sẵn | Diện tích, loại hình, mặt tiền, số phòng, hướng, tháng đăng | Tháng đăng để kiểm soát xu hướng giá |
| Đọc từ mô tả (regex) | Mô tả | Mặt tiền, độ rộng đường trước nhà, số tầng, phòng ngủ, phòng vệ sinh và các cờ đọc từ mô tả | Đúng 93–100% trên 50 tin gán nhãn tay. Chọn regex thay cho mô hình ngôn ngữ lớn vì miễn phí và độ phủ gần bằng |
| Mức giá khu vực | Giá của các tin khác | Giá/m² trung bình của quận, phường | Tính lại trong từng fold, chỉ từ tin học, để không lộ giá tin kiểm tra |
| Tọa độ | OSM | Tọa độ đơn vị: trung bình các điểm dọc đoạn đường đã khớp; tin chỉ biết phường lấy tâm phường | |
| OSM | OSM | 53 cột: khoảng cách tới các điểm quan trọng, mật độ tiện ích, công trình, sử dụng đất, mạng đường | |
| Ảnh vệ tinh | Sentinel-2 (10 m), độ cao | 55 cột: 23 chỉ số tính tại điểm và 32 thành phần nén (PCA) từ bộ mã hóa ảnh huấn luyện sẵn | Thử thêm DINOv3, ResNet50, ảnh 0,6 m |
| Văn bản (v7) | Mô tả, đã che mọi con số | 32 chiều vector câu từ mô hình nhúng tiếng Việt có sẵn (`vietnamese-embedding`), nén bằng PCA | |
| Văn bản (v8) | Mô tả, đã che mọi con số | Một cột "giá ước từ mô tả": hồi quy Ridge trên TF-IDF khoảng 50.000 cụm 1–3 âm tiết; thêm 15 cột từ khóa | Ridge học lồng trong từng fold để không học thuộc giá |

Bảng 2. Các nhóm đặc trưng.

## 5. Thiết kế đánh giá

**Thông điệp:** đánh giá được thiết kế để khó tự lừa mình: kịch bản khó, quy tắc ghi trước, kiểm rò rỉ và một tập kiểm tra chỉ mở một lần.

- **Kịch bản chính, "đoạn đường chưa thấy":** chia dữ liệu theo nhóm đơn vị, nên khi đoán một tin, mô hình chưa thấy giá nào trên đoạn đường đó.
  - Kịch bản này đo đúng khả năng định giá ở nơi chưa có lịch sử giá.
  - Chia ngẫu nhiên sẽ cho kết quả lạc quan, vì tin cùng đoạn đường nằm ở cả hai phía.
  - Các kịch bản phụ: chia ngẫu nhiên, phường chưa thấy, tin tương lai (học trên tin cũ, đoán tin mới).
- **Chỉ số:** R² trên thang log; MdAPE, MdAE và tỉ lệ tin sai dưới 10%, 20% trên giá gốc.
  - Hiệu của mỗi phép thử có khoảng tin cậy (KTC) 95%, bootstrap 1.000 lần theo nhóm đơn vị.
  - Các số cộng gộp nhiều bước (như +0,024 / +0,056 / +0,068) không có KTC.
- **Quy tắc giữ (ghi trước khi chạy):** KTC của mức tăng R² nằm hẳn trên 0; với thành phần tốn kém (ảnh, mô hình văn bản) cần thêm mức tăng ≥ 0,005.
- **Ghi trước:**
  - Mọi phép thử ghi vào sổ quyết định trước khi chạy, phân biệt phép quyết định (đổi mô hình cuối) với phép phân tích (để hiểu).
  - Có 96 phép thử tính từ tuần 3, không gồm các bậc v0–v6 của tuần 2, 41 ý khai phá và các phép đo.
  - Các ước đoán ghi trước được báo cả khi sai.
- **Kiểm rò rỉ:** mọi phép văn bản có mức tăng > 0,02 phải qua bộ kiểm trước khi áp quy tắc. Bộ kiểm gồm quét từ vựng tìm giá lọt qua chữ, bỏ tin gần trùng, và xáo văn bản giữa các tin.
- **Tập kiểm tra cuối:**
  - Khoảng 16% dữ liệu (15,4–16,8% tùy phần), chọn theo nhóm đơn vị, khóa từ 12/11.
  - Mở một lần ngày 26/11, sau khi đóng băng mô hình, danh sách chấm và mã. Sau khi mở không đổi mô hình nào.
- **Rà soát:** một lượt rà soát độc lập mã, số và câu chữ trước khi mở tập kiểm tra cuối; một lượt kiểm toán riêng cho mã của bước văn bản; một lượt đối chiếu từng con số của báo cáo với file kết quả.

## 6. Quá trình xây mô hình

**Thông điệp:** mỗi bậc thêm đúng một nhóm thông tin; regex, tọa độ, OSM và văn bản được giữ, ảnh vệ tinh bị bỏ.

| Bậc | Thêm gì | R² (CV) | Mức tăng [KTC 95%] | MdAPE | Kết luận |
|---|---|---|---|---|---|
| v0 | hồi quy tuyến tính: ln diện tích, loại hình | 0,052 | — | 41,4% | mốc sàn |
| v1 | LightGBM: cột gốc, tháng đăng, mức giá quận và phường | 0,726 | +0,674 [+0,645; +0,702] | 20,6% | giữ |
| v2 | + đặc trưng đọc từ mô tả bằng regex | 0,791 | +0,065 [+0,057; +0,075] | 17,2% | giữ |
| v3 | + tọa độ đơn vị | 0,823 | +0,032 [+0,026; +0,040] | 14,9% | giữ |
| v4 | + 53 cột OSM | 0,836 | +0,012 [+0,008; +0,017] | 14,0% | giữ |
| v5 | + 55 cột ảnh Sentinel-2 | 0,835 | −0,001 [−0,005; +0,001] | 13,9% | bỏ |
| v6 | v4 + tinh chỉnh tham số | 0,841 | +0,005 [+0,003; +0,007] | 13,4% | giữ |
| v7 | + 32 chiều vector câu của mô tả | 0,847 | +0,006 [+0,004; +0,009] | 13,5% | giữ |
| **v8** | + giá ước từ mô tả (Ridge trên TF-IDF) và 15 cột từ khóa | **0,865** | **+0,018 [+0,013; +0,023]** | **12,8%** | **giữ: mô hình cuối** |

Bảng 3. Bậc thang mô hình nhà đất Đà Nẵng, kịch bản đoạn đường chưa thấy (phần CV).

| Tuần | Việc chính | Kết luận của tuần |
|---|---|---|
| 1 | Chọn đề tài và dữ liệu; phễu lọc; chọn đơn vị vị trí; khảo sát đặc trưng | Giá/m² chủ yếu do vị trí; dữ liệu có rất nhiều tin đăng lại |
| 2 | Ranh phường, định vị, regex, OSM, ảnh Sentinel-2; khung đánh giá; bậc v0–v6; dựng tập kiểm tra cuối | Regex, tọa độ, OSM có ích; ảnh 10 m không thêm gì khi đã có OSM |
| 3 | Thử ảnh theo bảy cách khác; đo giới hạn của đặc trưng cấp đoạn đường; XGBoost, OSM nhiều bán kính; kiểm độ chính xác của định vị và regex | Ảnh trùng thông tin với tọa độ, OSM; 77% sai số nằm trong từng đoạn đường; v6 ổn định |
| 4 | Đo tổng giá trị vị trí; đưa văn bản vào (v7, v8); khai phá 41 ý; mở rộng sang chung cư, TP. HCM, Hà Nội; chấm tập kiểm tra cuối; bản thử nghiệm khái niệm | Văn bản là nguồn còn mở; kết quả giữ được trên dữ liệu chưa thấy và ở thành phố khác |

Bảng 4. Tiến trình theo tuần.

## 7. Các phát hiện chính

### 7.1. Vị trí: quan trọng, nhưng các nguồn thay được cho nhau

**Thông điệp:** bản đồ và tọa độ đáng giá nhất ở nơi chưa có dữ liệu giá; ở nơi đã có, chúng gần như thừa.

- Mô hình chỉ có đặc trưng của chính căn nhà đạt R² 0,445; thêm mọi dạng vị trí lên khoảng 0,83.
- Mỗi dạng vị trí đứng riêng (mức giá khu vực, tọa độ, OSM, ảnh) đã lấy được 88–98% giá trị của cả nhóm.
  - Chia công bằng bằng giá trị Shapley thì bốn dạng gần ngang nhau, 23–27% mỗi dạng (Hình 2).
- Khi phường chưa có dữ liệu giá, mức giá khu vực mất hết giá trị: OSM chiếm 43%, tọa độ 31%, ảnh 27%.
- Khi dữ liệu giá thưa dần (chỉ còn 2% số đoạn đường có giá), phần tọa độ, OSM và ảnh thêm vào tăng từ khoảng 0,045 lên khoảng 0,20 R², chủ yếu nhờ tọa độ và OSM.

⟦HÌNH: H3_shapley_vi_tri.png⟧

Hình 2. Chia giá trị vị trí cho bốn dạng (giá trị Shapley) ở kịch bản đoạn đường chưa thấy và phường chưa thấy.

### 7.2. Ảnh vệ tinh không thêm thông tin mới

**Thông điệp:** ảnh vệ tinh có mang thông tin vị trí, nhưng là thông tin tọa độ và OSM đã có.

- 55 cột ảnh Sentinel-2 thêm +0,036 R² trên nền v2 (chưa có tọa độ, OSM), nhưng gần 0 khi đã có tọa độ và OSM.
- Bảy phép thử ảnh khác (DINOv3, ResNet50, ảnh 0,6 m, chỉ số phổ, địa hình) đều không thêm được trên nền có OSM.
- Vector ảnh tương quan mạnh với tỉ lệ nước, cây xanh, xây dựng, đúng loại thông tin OSM đã mô tả trực tiếp.
- Điều kiện đo khác nghiên cứu gốc: ở đây ảnh được đo khi mô hình đã có tọa độ và OSM, và ở kịch bản đoạn đường chưa thấy, nên hai kết quả không so thẳng được.

### 7.3. Nút thắt nằm trong từng đoạn đường

**Thông điệp:** phần lớn sai số là chênh lệch giữa các căn trên cùng một đoạn đường, nên thêm đặc trưng chung cho cả đoạn đường không còn giúp được nhiều.

- Tách sai số còn lại của v6 (phần CV): 22,7% nằm giữa các đoạn đường, 77,3% nằm giữa các tin trên cùng một đoạn đường.
- Vì vậy mọi đặc trưng chung cho cả đoạn đường (tọa độ, OSM, ảnh, dữ liệu công trình) chỉ còn thêm được tối đa khoảng 0,036 R².
- Muốn cải thiện nhiều hơn phải có thông tin **khác nhau giữa các tin**: hình dạng lô, vị trí trong kiệt, hiện trạng nhà, pháp lý.

### 7.4. Văn bản mô tả: nguồn thông tin còn mở

**Thông điệp:** mô tả của người đăng chứa cả thông tin vị trí lẫn thông tin về căn nhà mà các cột số không có.

- **Cách làm của v8:** một hồi quy Ridge đọc khoảng 50.000 cụm từ của mô tả (đã che mọi con số) và cho ra một con số "giá ước từ mô tả". Con số này thành một cột đầu vào của LightGBM.
- **Mức tăng:** +0,018 R², MdAPE −0,6 điểm, tỉ lệ tin sai dưới 20% +2,2 điểm; bớt đoán thấp ở nhóm giá cao. Cùng chiều ở cả 5 cách chia dữ liệu.
- **Kiểm trung thực** (vì mức tăng gấp 3 lần ước đoán ghi trước):
  - bỏ mọi cụm từ có thể chứa giá: vẫn còn +0,017;
  - xáo văn bản giữa các tin: mức tăng về 0;
  - bỏ tin gần trùng: không đổi;
  - kiểm toán mã độc lập: không thấy rò rỉ.
- **Văn bản giúp ở hai mức** (Hình 3):
  - Ở đoạn đường chưa có dữ liệu giá, văn bản thay một phần thông tin vị trí: 2/3 phần giảm sai số nằm ở mức giá chung của đoạn đường. Các cụm nặng nhất là địa danh và mô tả vị trí ("biển", tên khu, "thôn", "xã", "khu công nghiệp").
  - Khoảng 1/3 còn lại nằm trong từng đoạn đường, nhờ mô tả tài sản (tầng, mặt tiền, kinh doanh, kiệt, vườn, trọ). Đây là phần mà đặc trưng cấp đoạn đường không với tới. Khi đoạn đường đã thấy, mức tăng còn +0,010 và chủ yếu là phần này.
- Kết quả cùng chiều với các nghiên cứu cho thấy mô tả tin rao mang thông tin mà cột số không có (Shen & Ross, 2021; Baur và cộng sự, 2023).

⟦HÌNH: H4_van_ban_giam_sai_so.png⟧

Hình 3. Phần giảm sai số của v8 so với v7, tách phần giữa các đoạn đường và phần trong cùng đoạn đường, ở hai kịch bản.

### 7.5. Các cách cải thiện thuật toán không qua quy tắc giữ

**Thông điệp:** trên cùng dữ liệu, đổi hay ghép thuật toán chỉ thêm tối đa +0,003 R².

| Cách | ΔR² [KTC 95%] | Kết luận |
|---|---|---|
| XGBoost thay LightGBM | −0,0014 [−0,0028; −0,0002] | kém hơn |
| OSM thêm nhiều bán kính | −0,0001 [−0,0021; +0,0018] | không khác |
| Sửa định nghĩa OSM | −0,0007 [−0,0016; +0,0001] | không giữ |
| Lọc bớt đặc trưng | −0,0029 [−0,0061; −0,0010] | làm kém |
| Ghép LightGBM + XGBoost + Ridge | +0,0001 [−0,0007; +0,0007] | không giữ |
| Giá trung bình của các đoạn đường lân cận | +0,0008 [−0,0016; +0,0035] | không giữ |
| Khai phá 41 ý (đặc trưng, mô hình, mẫu học, văn bản) | 10 ý đủ chuẩn; 3 ý văn bản qua đủ quy tắc ghi trước | — |
| Gộp 3 ý văn bản đó vào v8 | +0,0028 [+0,0014; +0,0043] | không giữ (< 0,005) |

Bảng 5. Các cách cải thiện không qua quy tắc giữ (phần CV).

- Khai phá có hiệu chuẩn trước (kiểm rằng cấu hình rút gọn tái tạo đúng các mức tăng đã biết) và hiệu chỉnh cho việc so nhiều ý (Holm, 1979). Vì vậy đây là kết quả âm đáng tin trong phạm vi 41 ý và cấu hình đã thử.
- Bằng chứng hiện có gợi ý cải thiện tiếp nhiều khả năng đến từ thông tin mới hơn là từ thuật toán. Điều này chưa kiểm trực tiếp, vì chưa có dữ liệu mới để thử.

### 7.6. Ba thành phố và căn hộ chung cư

**Thông điệp:** bước văn bản lặp lại ở cả ba thành phố; chung cư khó vì mức giá nằm ở từng dự án.

- **Bước TF-IDF lặp lại ở cả ba thành phố:** +0,018 (Đà Nẵng), +0,041 (TP. HCM), +0,063 (Hà Nội), đều qua bộ kiểm rò rỉ (Hình 4).
  - Tính đủ hai bậc văn bản (vector câu, rồi TF-IDF), phần văn bản thêm +0,024, +0,056 và +0,068.
  - Mức tăng lớn hơn ở hai thành phố không có tọa độ và OSM. Tuy vậy, phần lớn mức giảm sai số ở TP. HCM (79%) và Hà Nội (khoảng 2/3) nằm trong từng đoạn đường, khác Đà Nẵng. Chưa tách được mức tăng lớn hơn là do thiếu thông tin vị trí hay do dữ liệu, cỡ mẫu khác nhau.
  - Bậc vector câu của Hà Nội chạy sau khi đã mở tập kiểm tra cuối, chỉ để mô tả. Phép xáo vector câu giữa các tin lệch −0,003, vượt ngưỡng ±0,002 nhưng về phía âm (không phải dấu hiệu rò rỉ); vẫn ghi là không đạt.
- **Cấu trúc sai số lặp lại:** ở cả ba thành phố, phần lớn sai số nằm trong từng đoạn đường (Đà Nẵng 77–85%, TP. HCM 87–90%, Hà Nội 82–87%, tùy bậc mô hình).
- **Chung cư Đà Nẵng** (85 dự án; mô hình gồm thông tin cơ bản của tin và tọa độ dự án):
  - Dự án đã có trong dữ liệu học: MdAPE 8,7%, R² 0,68. Con số R² này xấp xỉ đúng phần chênh lệch giữa các dự án (68% phương sai): mô hình nắm được mức giá của dự án, chưa phân biệt được các căn trong cùng dự án vì thiếu tầng, view, nội thất.
  - Dự án mới: MdAPE 18,6%, R² 0,20. R² thấp vì mô hình chưa đoán được mức giá của dự án mới: chỉ đoán mọi căn bằng giá trung bình đã có MdAPE khoảng 20%.
  - Giá/m² trung vị giữa các dự án lớn chênh khoảng 6 lần; trong một dự án thì sát nhau.
  - Mức giá khu vực, OSM, ảnh và văn bản đều không qua quy tắc giữ. Văn bản thêm +0,074 nhưng không giữ, vì với 58 dự án, phép kiểm xáo văn bản không đủ nhạy để loại rò rỉ.

⟦HÌNH: H2_ba_thanh_pho.png⟧

Hình 4. Mô hình nền và mô hình cuối có văn bản ở ba thành phố, trên phần CV và tập kiểm tra cuối. Đà Nẵng tính từ v6 (cả hai bậc văn bản, +0,024). Trong hình, "tập khóa" là tập kiểm tra cuối, "kiểm định chéo" là CV.

### 7.7. Độ trôi theo thời gian

**Thông điệp:** mô hình đoán tốt tin tương lai gần, nhưng lệch dần vì giá rao tăng.

- Học trên tin đến hết 12/2025 rồi đoán tin 1–3/2026: v8 đạt R² 0,890, MdAPE 11,6%.
- Mô hình đoán thấp dần: −2,8% ở tháng 1, −3,4% ở tháng 2, −5,2% ở tháng 3 (Hình 5), phù hợp với xu hướng giá rao tăng.
  - Chỉ có 3 tháng, KTC của tháng 1 và tháng 2 chồng nhau, và nguyên nhân chưa kiểm trực tiếp.
  - Văn bản không sửa được độ lệch này.
- **Hệ quả:** dùng thật cần học lại định kỳ, hoặc cộng một chỉ số xu hướng giá.

⟦HÌNH: H5_tin_tuong_lai.png⟧

Hình 5. Sai số có dấu trung vị theo tháng của tin cần đoán; âm là đoán thấp hơn giá rao.

## 8. Kết quả trên tập kiểm tra cuối

**Thông điệp:** trên dữ liệu chưa từng thấy, độ chính xác giữ được và mức tăng nhờ văn bản lặp lại gần như y hệt.

| Phần | Mô hình cuối | R² CV | R² tập kiểm tra cuối [KTC 95%] | MdAPE CV | MdAPE tập kiểm tra cuối | MdAE tập kiểm tra cuối (giá trung vị), triệu/m² | Mức tăng nhờ bước TF-IDF: CV / tập kiểm tra cuối |
|---|---|---|---|---|---|---|---|
| Nhà đất Đà Nẵng | v8 | 0,865 | 0,898 [0,885; 0,909] | 12,8% | 11,2% | 8,9 (84) | +0,018 / +0,019 |
| Nhà đất TP. HCM | h8s | 0,841 | 0,849 [0,837; 0,859] | 15,0% | 14,9% | 17,5 (130) | +0,041 / +0,043 |
| Nhà đất Hà Nội | hn_7e | 0,814 | 0,828 [0,808; 0,846] | 14,8% | 14,5% | 33,4 (250) | +0,063 / +0,062 |
| Chung cư Đà Nẵng | mô hình chung cư | 0,198 | 0,506 [−0,042; 0,668] | 18,6% | 19,1% | 13,4 (64) | — |

Bảng 6. Mô hình cuối trên phần CV và tập kiểm tra cuối (chấm một lần). h8s và hn_7e là cấu hình v8 áp cho TP. HCM và Hà Nội, có bỏ thêm tiếng lóng chỉ giá ("tỏi", "lít", "củ").

- **Mức tăng nhờ văn bản lặp lại** trên dữ liệu chưa từng thấy ở cả ba thành phố: đây là kết quả vững nhất của đề tài.
- **Đà Nẵng trên tập kiểm tra cuối cao hơn CV khoảng 0,03 R²** ở mọi mô hình (Hình 6).
  - Đã kiểm: không đoạn đường nào của tập kiểm tra cuối nằm trong dữ liệu học.
  - Một phần do tập kiểm tra cuối ít đoạn đường lớn (vốn khó đoán); phần còn lại do mô hình học trên nhiều dữ liệu hơn và biến động mẫu.
  - Nên đọc theo khoảng: R² 0,865–0,898, MdAPE 11–13%.
- **Số xấu trên tập kiểm tra cuối Đà Nẵng:** phần sai số nằm giữa các đoạn đường cao hơn CV (v8: 24% so với 16%); sai số có dấu trung vị dương (+0,6%, đoán hơi cao), trái dấu với CV.
- **Khoảng dự đoán 90%:** Đà Nẵng phủ 89,0% đến 93,2% giá rao tùy cách lập, rộng 65–81% giá đoán; TP. HCM và Hà Nội phủ 90,0% và 90,4%, rộng 94% và 87%.
- **Chung cư:** chỉ có 28 dự án trong tập kiểm tra cuối, KTC quá rộng để kết luận về R²; MdAPE ổn định quanh 19%.

⟦HÌNH: H1_bac_thang_da_nang.png⟧

Hình 6. Bậc thang mô hình nhà đất Đà Nẵng trên phần CV và tập kiểm tra cuối.

## 9. Dùng được đến đâu

### 9.1. Theo mục đích sử dụng

**Thông điệp:** dùng được để tham khảo nhanh; chưa dùng được để định giá từng căn.

| Mục đích | Đánh giá | Lý do |
|---|---|---|
| Tham khảo nhanh mặt bằng giá/m² của một tin hay một đoạn đường | **Dùng được**, kèm khoảng giá | MdAPE 11–15%; khoảng 90% phủ 90–93% giá rao; biết trước phường nào mô hình hay sai |
| Căn hộ ở dự án đã có tin rao trong dữ liệu học | **Dùng được để tham khảo** | MdAPE khoảng 9% (phần CV) |
| Gợi ý giá cho người đăng tin, hỗ trợ môi giới | **Chưa**, cần thử nghiệm có người kiểm | Khoảng giá còn rộng; mục tiêu là giá rao, có thể học theo thói quen rao cao |
| Phát hiện tin rao lệch giá | **Chưa** | Phép kiểm "người bán tự sửa giá về phía dự đoán" cho kết quả âm |
| Mở rộng sang khu vực ít dữ liệu | **Chưa**, có hướng | OSM và tọa độ chỉ bù một phần (khi còn 2% đoạn đường có giá, R² 0,62 so với 0,835 khi đủ dữ liệu); văn bản chưa đo ở kịch bản này |
| Định giá từng căn thay thẩm định (thế chấp, giao dịch) | **Không** | Sai số và khoảng giá quá lớn; không có giá giao dịch; độ trôi theo thời gian |
| Căn hộ ở dự án mới | **Không** | MdAPE khoảng 19%; thiếu dữ liệu cấp dự án và cấp căn |

Bảng 7. Đánh giá mô hình theo mục đích sử dụng.

### 9.2. Muốn tốt hơn cần gì

**Thông điệp:** những gì còn thiếu chủ yếu là dữ liệu.

| Thứ còn thiếu | Ảnh hưởng | Bằng chứng từ đề tài |
|---|---|---|
| Giá giao dịch thay cho giá rao | Mục tiêu đúng; bớt nhiễu do rao cao, rao ảo | Giá rao tăng theo tháng đăng trong 10 tháng dữ liệu; nhiều tin đăng lại với giá khác |
| Địa chỉ chính xác từng căn | Phân biệt mặt tiền, kiệt, vị trí trong đoạn đường | 77% sai số của v6 nằm trong từng đoạn đường; 14% tin chỉ biết tới phường sai thêm khoảng 4 điểm MdAPE |
| Lịch sử giao dịch của chính căn đó | Thông tin mạnh về giá của chính căn nhà | Chưa có trong dữ liệu tin rao |
| Thông tin cấp dự án và cấp căn (chung cư) | Đoán được dự án mới, phân biệt căn trong dự án | 68% phương sai chung cư nằm giữa dự án; regex tầng, nội thất không đạt |
| Cập nhật liên tục | Không trôi theo thời gian | Độ lệch tăng từ −2,8% lên −5,2% trong 3 tháng |

Bảng 8. Dữ liệu còn thiếu và bằng chứng.

## 10. Giới hạn

- **Giá rao, không phải giá giao dịch:** mọi độ chính xác là so với giá rao.
- **Văn bản:** các phép kiểm chỉ loại được những kiểu rò rỉ đã nêu, không chứng minh 0 rò rỉ.
  - Tiếng lóng chỉ giá ("tỏi" = tỷ) lọt qua bước che số ở TP. HCM, Hà Nội và đã được loại khỏi từ vựng TF-IDF; ở TP. HCM kết quả không đổi.
  - Vector câu của TP. HCM vẫn nhúng từ văn bản còn tiếng lóng (906 tin); Hà Nội loại từ đầu nên không đo được mức ảnh hưởng.
- **TP. HCM và Hà Nội** không có tọa độ, OSM, ảnh. Hà Nội chưa đo độ chính xác regex, và khóa địa chỉ chỉ được kiểm trên 30 tin.
- **Chung cư:** ít dự án nên KTC rất rộng, kể cả trên tập kiểm tra cuối; tọa độ dự án dò tự động không tốt hơn vị trí cấp đường/phường.
- **Tập kiểm tra cuối** chia theo đoạn đường, không theo thời gian, nên độ trôi theo thời gian chỉ đo trên phần CV. Tập kiểm tra cuối Đà Nẵng dễ hơn phần CV một phần do cách chọn.
- **Nhãn tay ít:** độ chính xác regex, định vị và khử trùng lặp đo trên mẫu 30–80 tin; một số mẫu chỉ có một lượt gán nhãn (do trợ lý AI), không có người đọc chéo.
- **Trình tự dựng dữ liệu:** các quyết định của tuần 1 (phễu, ngưỡng lọc, đơn vị) có trước khi dựng tập kiểm tra cuối. PCA của ảnh khớp trên mọi điểm, kể cả đơn vị thuộc tập kiểm tra cuối (không dùng giá).
- **Nguồn đặc trưng:** khi cột gốc và regex khác nhau, đề tài ưu tiên cột gốc. Tối đa 9,73% số tin có ít nhất một đặc trưng mà hai nguồn khác nhau, phần lớn là lỗi đo của nhãn.
- **Tham số mô hình** chỉnh một lần ở tuần 2; các phép sau giữ nguyên để so được với nhau, nên kết quả có thể thấp hơn mức tốt nhất.

## 11. Hướng tiếp theo

1. **Dữ liệu trước thuật toán:** giá giao dịch hoặc giá chào bán đã xác minh; địa chỉ chính xác từng căn; thông tin cấp dự án và cấp căn cho chung cư. Đây là nơi có khả năng cải thiện lớn nhất.
2. **Văn bản sâu hơn:** mô hình hiểu ngữ cảnh (tinh chỉnh PhoBERT) để phân biệt "gần khu công nghiệp" với "đất khu công nghiệp"; tách riêng phần vị trí và phần tài sản trong văn bản.
3. **Quy trình dùng thật:** học lại định kỳ; theo dõi sai số theo phường; cảnh báo khi đoạn đường hoặc phường ít dữ liệu.
4. **Từ thử nghiệm khái niệm tới sản phẩm:** xử lý địa chỉ bất kỳ, cập nhật dữ liệu, học lại tự động, giám sát sai số, và các vấn đề pháp lý về dữ liệu cá nhân trong tin rao.

## 12. Bản thử nghiệm khái niệm

**Thông điệp:** mô hình chạy được như một công cụ định giá cục bộ, và cho đúng số như lúc chấm.

Một ứng dụng web chạy trên máy cá nhân (Streamlit), không cần mạng, dùng đúng ba mô hình đã chấm: v8 (Đà Nẵng), h8s (TP. HCM), hn_7e (Hà Nội).

**Ứng dụng làm gì.**

- **Định giá một tin:** chọn quận, phường, đường từ danh sách; nhập loại hình, diện tích, tháng đăng; dán tiêu đề và mô tả. App trả về:
  - giá/m² và tổng giá đoán;
  - khoảng 90%;
  - giải thích bằng SHAP: các nhóm đặc trưng đẩy giá lên hoặc kéo xuống, cùng các cụm từ trong mô tả ảnh hưởng nhiều nhất;
  - sai số trung vị của phường đó trên tập kiểm tra cuối;
  - cảnh báo khi đầu vào hiếm gặp, mô tả quá ngắn, hoặc tin giống chung cư hay cho thuê.
- **Tra tin tập kiểm tra cuối (Đà Nẵng):** so giá rao với giá đoán và khoảng, không hiện văn bản của tin.
- **Độ tin cậy theo phường:** bảng sai số của từng phường; Đà Nẵng có thêm bản đồ.
- **Giới hạn:** in ngay trong app.

**Kiểm rằng app cho đúng số của mô hình đã chấm.**

- Dựng lại dự đoán cho toàn bộ tập kiểm tra cuối qua đúng đường nhập một tin của app (8.324 tin Đà Nẵng, 50.213 tin TP. HCM, 41.458 tin Hà Nội): khớp dự đoán đã chấm, lệch không quá 1e-6 trên thang log.
- Nhúng lại mô tả từ đầu cho 1.000 tin Đà Nẵng: 999 tin lệch ≤ 0,001; lệch lớn nhất 0,0015.
- 900 đầu vào biên: không lỗi nào làm app dừng. Mọi màn chạy được ở cả ba thành phố.
- Còn lại: ở TP. HCM, phép kiểm đặc trưng một tin còn 1 ô không đạt (hướng nhà), đã xem và chấp nhận; khớp tuyệt đối chỉ bảo đảm trên máy đã kiểm.

**Giới hạn.**

- Chỉ đoán cho đoạn đường đã có trong dữ liệu; không xử lý địa chỉ bất kỳ.
- Đoán giá rao, không phải giá giao dịch.
- Mô hình học tin đến 03/2026, không tự cập nhật, nên đoán thấp dần theo thời gian.
- Không dùng cho chung cư, tin cho thuê, thẩm định, cho vay hay thuế.

⟦ĐIỀN: 2–3 ảnh chụp màn hình app⟧

## 13. Quy trình và bài học

- **Ghi trước và tập kiểm tra cuối** giữ cho kết quả không bị "chọn theo số đẹp": 96 phép thử tính từ tuần 3 đều ghi trước; tập kiểm tra cuối mở một lần; các ước đoán sai vẫn được báo.
- **Kết quả âm có giá trị:** ảnh vệ tinh, tinh chỉnh thuật toán, khai phá rộng đều cho kết quả âm, và chính chúng chỉ ra nút thắt nằm ở dữ liệu.
- **Kiểm khi kết quả bất ngờ:** mức tăng của văn bản gấp 3 lần ước đoán, nên được kiểm theo năm cách trước khi giữ. Ở TP. HCM, phép kiểm phát hiện tiếng lóng chỉ giá lọt qua bước che số.
- **Đính chính công khai:** mỗi báo cáo tuần có mục đính chính. Ví dụ: cách đọc "văn bản giúp nhờ tên đường" bị bác bỏ bằng phép thử ngay trong tuần.

## Tài liệu tham khảo

1. Law, S., Paige, B., & Russell, C. (2019). Take a look around: Using street view and satellite images to estimate house prices. *ACM Transactions on Intelligent Systems and Technology*, *10*(5), 1–19.
2. TiniX AI. (2026). *Tinix Vietnam Real Estate Listings 2025-2026* [Bộ dữ liệu]. Hugging Face. <https://huggingface.co/datasets/tinixai/vietnam-real-estates>
3. Shen, L., & Ross, S. (2021). Information value of property description: A machine learning approach. *Journal of Urban Economics*, *121*, 103299.
4. Baur, K., Rosenfelder, M., & Lutz, B. (2023). Automated real estate valuation with machine learning models using property descriptions. *Expert Systems with Applications*, *213*, 119147.
5. Shapley, L. S. (1953). A value for n-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the Theory of Games II* (pp. 307–317). Princeton University Press.
6. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, *6*(2), 65–70.

Nguồn dữ liệu và công cụ khác: OpenStreetMap; Kontur Boundaries for Vietnam (2023); Sentinel-2 L2A và Copernicus DEM (AWS Open Data); `vietnamese-embedding` (PhoBERT-base); LightGBM; XGBoost; Streamlit. Chi tiết phương pháp và mọi phép thử ở các báo cáo tuần 1–4.

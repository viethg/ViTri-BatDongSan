# Nghiên cứu tuần 5 — bản 2, 04/12/2026: phân tích nghiệp vụ chung cư

Trạng thái: định hướng và các quyết định đã chốt với người dùng ngày 04/12 (mục 0). Còn mở: chọn đường chạy LLM (mục 7). Chưa chạy phép đo hiệu ứng nào. Hạn: xong 80–90% vào tối chủ nhật 06/12 hoặc sáng thứ hai 07/12 (lộ trình mục 6).

Bản 1 (02/12, khoảng 30 hướng, gồm cả nhà đất) lưu ở `archive/old/NGHIEN_CUU_W5_ban1_0412.md`. Các hướng của bản 1 không có trong bản này vẫn giữ, làm sau (mục 8). Tư liệu nền: `docs/w5/BUOC_A_TU_LIEU.md`.

---

## 0. Đã chốt với người dùng (04/12)
- Trục tuần 5: phân tích nghiệp vụ có kiểm định trước. Các hướng sửa điểm yếu của mô hình (trôi theo tháng, dự án mới, nơi ít tin) làm sau.
- Phân khúc: chung cư trước, nhà đất sau.
- Sân chính: chung cư Hà Nội và TP. HCM, gộp cả căn hộ chủ đầu tư V. Phân tích V riêng ở cuối; nếu V khác hẳn phần còn lại thì tách V thành luồng riêng (luật tách ở mục 5, nhóm D). Chung cư Đà Nẵng dùng để lặp lại kết quả.
- Được gửi văn bản tin rao ra API LLM (dữ liệu là nguồn mở), với điều kiện kiểm soát chi phí và thời gian (mục 4).
- Không có giả thuyết từ công ty. Ngân hàng giả thuyết ở mục 5 do điều phối tự lập từ hiểu biết thị trường và tài liệu; chỗ nào dựa vào nguồn cụ thể thì ghi nguồn.

Chốt thêm chiều 04/12:
- **Ưu tiên vị trí** (theo tên đề tài): các giả thuyết vị trí làm thành đợt 1, chạy trước; các nhóm khác vào đợt 2. Vẫn làm đủ.
- **Thêm nhóm P: loại hình và quy định** (nhà ở xã hội, tái định cư, tập thể cũ, chung cư mini, căn hộ 50 năm, căn hộ đang xây).
- **Chia dữ liệu 45 / 40 / 15** theo dự án (mục 3.2).
- **LLM:** ưu tiên đường miễn phí; khi đã miễn phí thì chỉ tối ưu thời gian. Đường cụ thể chờ chốt (mục 7).
- **Gán tay mẫu kiểm:** người dùng gán 50 tin, điều phối gán 100 tin còn lại. Điều phối cũng gán lại 50 tin của người dùng để đo độ khớp giữa người và máy.
- **Bảng tra chủ đầu tư:** điều phối làm (trực tiếp hoặc viết công cụ); ca khó ghi riêng để người dùng kiểm.
- **Open Buildings 2.5D:** được tải. Chỉ phục vụ B6 (giả thuyết phụ), nên không chặn lộ trình.

## 1. Câu hỏi và sản phẩm
**Câu hỏi.** Trong cùng một dự án, đặc điểm nào của căn làm giá/m² cao hơn hay thấp hơn, và bao nhiêu %? Giữa các dự án, đặc điểm nào của dự án làm giá nền khác nhau?

**Sản phẩm: bảng hiệu ứng nghiệp vụ.** Mỗi dòng là một giả thuyết, gồm: mức dự kiến ghi trước; kết quả trên nửa kiểm chứng (% kèm khoảng tin cậy 95%, viết tắt KTC); kết luận (xác nhận, không thấy hiệu ứng, ngược chiều, hoặc không đủ dữ liệu); và ai dùng được kết quả đó.

Ví dụ một dòng: "Ban công hướng Tây. Dự kiến rẻ hơn 1–3%. Kết quả: rẻ hơn x% [a; b]. Dùng: người mua biết mức giảm hợp lý khi thương lượng; chủ đầu tư đặt bảng giá theo hướng."

## 2. Dữ liệu

| Tập | Số tin | Số dự án | Ghi chú |
|---|---|---|---|
| Chung cư Hà Nội, trừ V | 91.485 | 813 tên dự án (2.376 nhóm) | Chưa từng dùng làm mô hình |
| Căn hộ V, Hà Nội | 11.024 | 17 đại đô thị, 33 phân khu | Đã dùng ở luồng `vin` (mô hình c3) |
| Chung cư TP. HCM (cả V) | 70.300 | chưa đếm | V: 6.056 tin, 4 đại đô thị, 11 phân khu |
| Chung cư Đà Nẵng | 9.449 | 85 | Đã dùng ở tuần 4; tập kiểm tra cuối đã mở |

Nguồn: `decision_log.md` dòng 1322–1333; `results/vin/BAO_CAO_VIN.md` mục 1; `results_summary.md` AC8. Số tin Hà Nội và TP. HCM là sau phễu nới (có phường và có đường hoặc tên dự án) và khử trùng lặp luật C. Phễu chặt (đủ đường và phường) cho 75.099 và 45.576 tin (AC1). Tab code sẽ đếm lại ở Bước 0. Số tên dự án là tên như ghi trong tin, chưa gộp các cách viết khác nhau của cùng một dự án.

**Cột có sẵn:** giá, diện tích, số phòng ngủ, số phòng tắm, hướng ban công, hướng nhà, tên dự án, phường, đường, ngày đăng, tiêu đề, mô tả. **Không có:** tầng của căn, năm xây, tọa độ, ảnh.

**Mức sẵn có ở Hà Nội** (`decision_log.md` dòng 1334–1336; V / chung cư còn lại):
- phòng ngủ 91% / 94%;
- hướng 71% / 56%;
- tầng hoặc mã căn trong mô tả (regex gần đúng) chỉ 8% / 10%, trong khi Đà Nẵng là 31%;
- cờ quảng cáo mở bán 10% / 9%.

**Độ dài mô tả** (đo 04/12): trung vị 113 từ (V) và 188 từ (chung cư Đà Nẵng); 10% tin dài nhất có trên 271 và 382 từ.

**Nguồn ngoài đã có trên máy:** OSM toàn Việt Nam (Geofabrik, dữ liệu 28/11/2026, `data/external/osm_vin/`), có lớp metro. **Chưa có:** Open Buildings 2.5D (tuổi và chiều cao tòa); đã được duyệt tải (nêu nguồn và dung lượng trước khi tải).

**Giới hạn chung:**
- giá rao, không phải giá giao dịch;
- trộn giá chủ đầu tư mở bán (sơ cấp) với giá bán lại (thứ cấp);
- một căn đăng nhiều lần (42–48% nhóm bất động sản ở chung cư Đà Nẵng và V có từ 2 bản trở lên);
- giấy phép phi thương mại (CC BY-NC 4.0).

### 2b. Độ phân giải vị trí ở chung cư, và trần R² có cần quan tâm không
- **Ở nhà đất**, đơn vị vị trí là một tên đường trong một phường. Hai tin cùng đơn vị có thể cách nhau vài km, và vị trí thật của căn (mặt tiền hay trong kiệt, gần ngã tư hay không) không biết. Vì vậy độ chính xác dự đoán có trần.
- **Ở chung cư**, đơn vị vị trí tự nhiên là **dự án**. Một dự án nằm gọn trong vài trăm mét, mọi căn chung một vị trí trên bản đồ. Biết tên dự án gần như là biết vị trí chính xác. Phần vị trí còn lại nằm bên trong dự án (tầng, hướng, view, căn góc, tòa nào), và tọa độ cũng không phân biệt được các căn cùng tòa.
- **Nhóm A** (so trong cùng dự án) không bị giới hạn bởi độ phân giải: so trong cùng dự án đã giữ cố định toàn bộ vị trí trên bản đồ.
- **Nhóm B** (vị trí của dự án) phụ thuộc độ chính xác của tọa độ dự án:
  - khớp tên với OSM thì sai số khoảng vài chục đến vài trăm mét;
  - lấy tâm phường thì có thể lệch 1–2 km, và khi đó hiệu ứng khoảng cách bị đo nhỏ hơn thật.
  - Quy tắc: các giả thuyết có bán kính ngắn (B2, B8, B9, B10; 500–800 m) chỉ dùng dự án có tọa độ khớp OSM. B1 (khoảng cách tới trung tâm, tính bằng km) dùng được cả tâm phường. Báo tỉ lệ dự án và tỉ lệ tin dùng được.
  - Bước 0b (04/12): khớp OSM phủ 74,3% số tin Hà Nội và 70,0% TP. HCM. Điều phối soát 150 dự án nhiều tin nhất, không thấy ca sai chỗ rõ ràng. Nhưng khoảng 25 ca chỉ lấy được tâm của cả khu đô thị (phân khu của đại đô thị, các tòa của Linh Đàm, Nam Trung Yên), hoặc tọa độ của dự án cùng phường.
  - **Luật bổ sung (ghi trước khi đo):** các giả thuyết bán kính ngắn chỉ dùng dự án mà đối tượng OSM khớp là tòa nhà, điểm, hoặc vùng có diện tích ≤ 0,5 km². Dự án khớp với vùng khu đô thị lớn hơn, hoặc lấy tọa độ dự phòng, thì chỉ dùng cho B1 và L0. Tab code tính diện tích vùng khớp ở Bước 1.
- **Trần R² của tuần 3** là giới hạn độ chính xác dự đoán nhà đất khi chỉ biết vị trí đến cấp đơn vị. Trần này không áp vào việc ước hiệu ứng. Với ước hiệu ứng, điều cần lo là biến được đo đúng và yếu tố gây nhiễu được kiểm soát.
- **Bộ Kaggle** không giúp được chung cư: chỉ 195 trong 28.387 tin căn hộ có tọa độ (`docs/w5/BUOC_A_TU_LIEU.md` mục 1.3). Kết quả Kaggle trên slide là nhà đất TP. HCM (10.473 tin đất và nhà riêng). Bộ này sẽ hữu ích khi quay lại nhà đất, để kiểm giả thuyết vị trí vi mô (trong hẻm, cách đường lớn) bằng tọa độ thật.

## 3. Cách kiểm

### 3.1 Ý tưởng: so trong cùng dự án, cùng thời điểm
Hai căn cùng dự án, đăng cùng tháng, giống nhau về diện tích và số phòng, chỉ khác tầng: phần giá khác nhau giữa hai căn phần lớn là do tầng. Vị trí, thương hiệu, tiện ích và mặt bằng giá chung của tháng đã bị trừ đi vì hai căn chung những thứ đó. Đây là cách đã dùng cho phép kiệt (−37%), gọi là hiệu ứng cố định theo dự án.

Viết thành một phương trình hồi quy:

ln(giá/m²) = mức của dự án + mức của tháng + diện tích, số phòng + (đặc điểm cần kiểm) + sai số

Hệ số β của đặc điểm cần kiểm đổi ra % bằng e^β − 1. KTC tính bằng bootstrap theo dự án, 1.000 lần (lấy mẫu lại cả dự án, không lấy mẫu từng tin, vì các tin cùng dự án không độc lập với nhau).

Giả thuyết cấp dự án (nhóm B) làm hai bước. Bước 1 ước "mức giá riêng" của từng dự án sau khi đã trừ phần do đặc điểm căn và tháng. Bước 2 so mức đó với đặc điểm của dự án. Chỉ dùng dự án có đủ tin (dự kiến ≥ 20 tin; chốt ở Bước 3).

### 3.2 Chia dữ liệu
- Chia **theo dự án** (mọi tin của một dự án nằm cùng một phần), seed 2026, phân tầng theo thành phố và theo V / không V.
- Ba phần (đã chốt 04/12): khám phá 45% dự án, kiểm chứng 40%, giữ lại 15%. Phần giữ lại không đụng tới trong tuần 5; để dành chấm mô hình dự đoán chung cư sau này (mục 6, Bước 6).
- Đóng băng danh sách, ghi md5, commit trước mọi phép đo hiệu ứng.
- Tin không gán được dự án không dùng cho nhóm A và B.

### 3.3 Trình tự
1. Ghi ngân hàng giả thuyết (mục 5), kèm mức dự kiến, vào `decision_log.md` trước khi đo bất cứ hiệu ứng nào.
2. Trên nửa khám phá: đo tự do; được sửa cách đo; bỏ giả thuyết không đo được; được thêm giả thuyết mới nhưng phải ghi rõ "sinh ra từ khám phá".
3. Chốt danh sách cuối, cách đo chính xác và luật đọc, ghi vào `decision_log.md`.
4. Trên nửa kiểm chứng: chạy đúng một lần.
5. So mức dự kiến với kết quả; thêm vào bảng lịch sử ước đoán (`docs/w5/BUOC_A_TU_LIEU.md` mục 3).

Các bước 2–4 chạy theo **hai đợt**. Đợt 1 là các giả thuyết vị trí, đợt 2 là phần còn lại (cột "Đợt" ở bảng mục 5). Mỗi đợt khóa danh sách riêng trước khi chạy kiểm chứng và hiệu chỉnh Holm riêng. Cách này kém chặt hơn một chút so với áp Holm chung cho tất cả; đổi lại báo được kết quả vị trí mà không phải chờ đợt 2.

**Luật đọc** (áp cho các giả thuyết đánh dấu "quyết định" ở bảng mục 5; hiệu chỉnh Holm cho danh sách của từng đợt, để nhiều phép thử không sinh ra kết quả "có ý nghĩa" do may):
- **Xác nhận:** cùng chiều dự kiến, KTC 95% sau hiệu chỉnh không chứa 0.
- **Không thấy hiệu ứng:** KTC nằm gọn trong [−1%; +1%].
- **Ngược chiều:** KTC nằm hẳn ở phía ngược với dự kiến. Đây cũng là kết quả đáng báo, giống ca nở hậu ở nhà đất.
- **Không đủ dữ liệu:** các trường hợp còn lại.

SHAP chỉ dùng để xem mô hình có dùng đặc điểm đúng như cơ chế giả thuyết không, không dùng làm bằng chứng. ΔR² là chỉ số phụ.

### 3.4 Bẫy chung (áp cho mọi đặc điểm đọc từ mô tả)
- **"Không nhắc" chưa chắc là "không có".** Tin không ghi "căn góc" vẫn có thể là căn góc. Vì vậy hiệu ứng đo được thường nhỏ hơn thật, giống bộ đọc kiệt chỉ đúng 72–86% nên con số −37% là mức thấp.
- **Người bán khoe điều tốt.** Tin nhắc nhiều ưu điểm thường do môi giới chuyên nghiệp viết, nên giá rao có thể cao hơn vì cách rao chứ không vì căn. Kiểm soát bằng độ dài mô tả, số ưu điểm được nhắc và cờ mở bán.
- **Sơ cấp lẫn thứ cấp.** Đưa cờ mở bán vào mọi phép đo.
- **Đặc điểm đi cùng nhau.** Tầng cao thường kèm view; căn góc thường rộng hơn; hướng có khi gắn với view. Đo từng đặc điểm riêng, rồi đo chung.
- **Đăng lại.** Đã khử trùng lặp bằng luật C; KTC tính theo dự án.

## 4. Đọc mô tả: regex trước, LLM sau
Nguyên tắc (04/12): ưu tiên đường miễn phí; khi đã miễn phí thì chỉ tối ưu thời gian.

**Cần đọc từ mô tả:** tầng (hoặc mã căn), view, căn góc, loại căn, nội thất, sổ hồng, sơ cấp hay thứ cấp, chính sách bán hàng, và các loại hình ở nhóm P. **Không cần đọc:** hướng, số phòng, diện tích (đã có cột).

**Đợt 1 (vị trí) hầu như không cần LLM.** L0, A3, B1, B2, B8, B9, B10 chỉ dùng cột có sẵn, tọa độ dự án và OSM. Chỉ A1, A4, A5 phải đọc mô tả.

**Cách làm:**
1. **Regex trước** cho mọi đặc điểm, mở rộng từ bộ regex của luồng `vin` (`src/vin/vin_regex.py`; tám đặc điểm đã đạt, `results/vin/vin_regex_giu.json`).
2. **Đo trên 150 tin gán tay mù.** Người dùng gán 50 tin, điều phối gán 100 tin. Điều phối gán lại 50 tin của người dùng để đo độ khớp giữa người và máy; nếu khớp cao thì 100 tin của điều phối được tin. Mẫu rút ngẫu nhiên, phân tầng theo thành phố, V / không V, và có / không có từ khóa. Nhãn lưu ở `data/labels/w5/`; bộ đọc không được xem nhãn trước khi chạy. Đặc điểm nào regex đạt precision ≥ 0,9 thì dùng regex, không gửi LLM.
3. **LLM chỉ cho đặc điểm regex không đạt**, và chỉ gửi những tin có từ khóa liên quan (vd. tin không có chữ "tầng" và không có mã căn thì không gửi để hỏi tầng). Mỗi nhóm bất động sản chỉ gửi một bản; che số điện thoại và tên người trước khi gửi.
4. **Thử 2.000 tin trước** để đo tốc độ và độ đúng, rồi mới chạy toàn bộ.
5. **Chạy tiếp được khi đứt:** ghi kết quả từng phần ra file; tin đã có kết quả thì không gọi lại. Có trần thời gian (và trần chi phí nếu đường chạy tốn tiền).

**Ba đường chạy LLM** (chờ chốt, mục 7):
- (a) **API có khóa sẵn** (nếu người dùng hoặc công ty có): nhanh nhất; gửi theo lô, chạy nền.
- (b) **Bậc miễn phí của một API:** không tốn tiền nhưng giới hạn số lượt mỗi ngày, nên chỉ hợp khi khối lượng sau lọc nhỏ. Bên cung cấp có thể dùng dữ liệu gửi lên để huấn luyện (chấp nhận được vì là tin rao công khai, đã che số điện thoại).
- (c) **Mô hình mở trên GPU miễn phí của Kaggle:** cần tài khoản Kaggle của người dùng; tab code viết notebook. Không giới hạn lượt, nhưng chậm hơn và tốn thời gian dựng.

**Đường (b) cụ thể: OpenRouter, mô hình miễn phí** (người dùng có tài khoản; kiểm trên trang tài liệu giới hạn và FAQ của OpenRouter ngày 04/12):
- tài khoản đã nạp tổng cộng ≥ 10 USD: 1.000 lượt/ngày; dưới 10 USD: chỉ 50 lượt/ngày;
- giới hạn 20 lượt/phút; bộ đếm ngày đặt lại lúc 00:00 UTC (7:00 giờ Việt Nam); vượt giới hạn thì trả lỗi 429;
- tài liệu không nói rõ nhà cung cấp mô hình miễn phí có lưu hay dùng văn bản để huấn luyện không, nên vẫn che số điện thoại và tên người trước khi gửi;
- khóa API do người dùng tự đặt vào biến môi trường `OPENROUTER_API_KEY`; không dán vào chat hay file trong kho;
- sức chứa: gộp 20–30 tin mỗi lượt thì 1.000 lượt đọc được khoảng 20.000–30.000 tin mỗi ngày. Chỉ đọc tin của phần khám phá và kiểm chứng (bỏ 15% giữ lại), chỉ các đặc điểm regex không đạt, chỉ tin có từ khóa.

**Khối lượng (đo 04/12 trên căn hộ V và chung cư Đà Nẵng, chỉ đếm từ khóa, không xem giá):**
- Lọc từ khóa gần như không giảm được khối lượng: 94% (V) và 99% (Đà Nẵng) số tin có ít nhất một từ khóa. Riêng ba đặc điểm của đợt 1 (tầng, view, căn góc): 78% và 93%. Từ khóa "tầng" có ở 59–82% số tin, vì gồm cả "tòa 30 tầng", "tầng hầm".
- Số tin cần đọc vì vậy gần bằng phần khám phá + kiểm chứng: khoảng 172.800 × 85% ≈ 147.000 tin, trừ tin không gán được dự án. Ước **135.000–147.000 tin**; số thật có sau Bước 0b.
- Gửi cả mô tả, mỗi lượt 20–30 tin: cần 4.500–7.300 lượt, tức 4,5–7 ngày quota. **Không kịp hạn.**
- **Cách để kịp:**
  - regex đọc các đặc điểm dễ (nội thất, sổ hồng, loại hình, cờ mở bán, ưu đãi, loại căn, căn góc), kiểm trên 150 tin;
  - LLM chỉ đọc 2–4 đặc điểm khó (tầng, loại view, người đăng là chủ đầu tư hay bán lại);
  - chỉ gửi các câu chứa từ khóa thay vì cả mô tả, kết quả trả về dạng rút gọn, mỗi lượt gộp 60–100 tin. Khi đó còn 1.400–2.500 lượt, tức 1,5–2,5 ngày quota;
  - đọc nửa kiểm chứng đủ 100%; nửa khám phá nếu thiếu quota thì đọc mẫu ngẫu nhiên theo dự án;
  - nếu thử ngày thứ 7 thấy vẫn chậm, chạy thêm mô hình mở trên GPU Kaggle song song.
- Độ đúng khi chỉ gửi câu chứa từ khóa và gộp nhiều tin mỗi lượt phải đo trên 150 tin gán tay trước khi chạy toàn bộ.

**Ngân sách trả phí (người dùng cho phép 04/12):** DeepSeek khoảng 1 USD (số dư còn lại) và OpenRouter tối đa 1 USD (trong 9 USD hiện có).
- Giá DeepSeek (trang giá của DeepSeek, đọc 04/12): mô hình `deepseek-flash`, ngữ cảnh 1 triệu token. Giờ thấp điểm: đầu vào 0,15 USD/triệu token (phần lặp lại được cache thì 0,003), đầu ra 0,6 USD/triệu. Giờ cao điểm giá gấp đôi. Thấp điểm gồm **cả thứ 7 và chủ nhật**, và các ngày thường ngoài 01:00–04:00 và 06:00–10:00 UTC (8–11 giờ và 13–17 giờ giờ Việt Nam). Giới hạn 2.500 lượt gọi đồng thời.
- Phải tắt chế độ suy nghĩ (thinking): mô hình mặc định bật chế độ này, sẽ sinh thêm nhiều token đầu ra.
- Ước (số token mỗi tin tiếng Việt là ước, sai số có thể ±50%): 1 USD đọc được khoảng 16.000 tin nếu gửi cả mô tả, hoặc khoảng 37.000 tin nếu chỉ gửi câu chứa từ khóa.
- Phân vai:
  - OpenRouter miễn phí là đường chính (1.000 lượt/ngày × 60–100 tin);
  - DeepSeek dùng để thử so mô hình và đọc bù phần thiếu, nhất là nửa kiểm chứng vào chủ nhật;
  - 1 USD OpenRouter để dự phòng.
- Chặn ngân sách: số dư DeepSeek tự chặn ở khoảng 1 USD. Với OpenRouter, người dùng tạo một khóa riêng có giới hạn tín dụng 1 USD (nếu trang tạo khóa có ô này). Script cũng tự cộng chi phí trả về và dừng khi tới 1 USD.

## 5. Ngân hàng giả thuyết

Mỗi giả thuyết ghi: **Trực giác** (vì sao có thể đúng), **Dự kiến** (chiều, cỡ tính theo % giá/m², mức tự tin), **Đo bằng gì**, **Bẫy** (cái có thể làm kết quả sai), **Dùng vào đâu** nếu đúng.

Cỡ dự kiến dựa trên hiểu biết chung về thị trường, chưa nhìn dữ liệu. Lịch sử cho thấy các ước đoán trước đây hay lệch (`docs/w5/BUOC_A_TU_LIEU.md` mục 3), nên phần lớn ghi tự tin thấp. Với V (21 đại đô thị) không ước điểm chặt.

**Hai đợt.** Đợt 1 là các giả thuyết **vị trí**, gồm vị trí của dự án trong thành phố (L0, B1, B2, B8, B9, B10) và vị trí của căn trong dự án (A1 tầng, A3 hướng, A4 view, A5 căn góc). Đợt 2 là phần còn lại. Cột "Đợt" ở bảng tóm tắt.

### Mở đầu đợt 1

**L0. Vị trí chiếm bao nhiêu phần giá chung cư** (mô tả, làm đầu tiên)
- Trực giác: như ở nhà đất, phần lớn khác biệt giá chung cư đến từ vị trí. Nhưng ở chung cư, "dự án" gói cả vị trí lẫn thương hiệu và tiện ích, nên cần tách theo từng cấp.
- Cách làm: tách phương sai của ln(giá/m²) theo các cấp lồng nhau: quận → phường → dự án → căn trong dự án. Trừ phần ảo do nhóm ít tin (như cách G*); KTC bootstrap theo dự án. Làm riêng Hà Nội và TP. HCM.
- Dự kiến: giữa các dự án (gồm cả phần của quận, phường) chiếm 55–75% phương sai; trong dự án 25–45%. Căn cứ: chung cư Đà Nẵng 68% giữa dự án, V 71% giữa đại đô thị, chung cư Hà Nội 54% giữa nhóm (`results_summary.md` AC8; `results/vin/BAO_CAO_VIN.md`; `decision_log.md` dòng 1333). Tự tin vừa.
- Dùng: câu mở đầu cho phần chung cư, nối thẳng với tên đề tài. Phần trong dự án là phần nhóm A có thể giải thích; phần giữa dự án là phần nhóm B và P cố giải thích.

### Nhóm A — đặc điểm căn, so trong cùng dự án

**A1. Tầng cao đắt hơn, nhưng không đều**
- Trực giác: tầng cao thoáng, ít bụi, ít ồn, nhìn xa, nên đắt hơn. Mức tăng không đều theo tầng. Tầng 1–3 rẻ hẳn (ồn, thiếu riêng tư, gần bãi xe). Tầng sát mái có thể rẻ hơn vì nóng và dễ thấm, trừ khi là penthouse. Chủ đầu tư thường đặt bảng giá tăng dần theo tầng.
- Dự kiến: ở các tầng giữa, mỗi tầng lên đắt thêm 0,3–1%; tầng ≤ 3 rẻ hơn tầng giữa 3–8%. Tự tin thấp–vừa.
- Đo: tầng đọc từ mô tả hoặc từ mã căn (vd. "A-1205" là tầng 12) bằng LLM; tin chỉ ghi chữ thì xếp nhóm thấp / trung / cao.
- Bẫy: chỉ khoảng 8–10% tin ở Hà Nội có thông tin tầng, và tin ghi tầng có thể nghiêng về căn tầng đẹp (người bán khoe). Kết quả chỉ đúng cho nhóm tin có ghi tầng. Tầng cao đi kèm view, nên phải đo chung với A4.
- Dùng: người mua biết mức trả thêm hợp lý cho tầng cao; so được với bảng giá theo tầng của chủ đầu tư nếu có công khai.

**A2. Tầng "xấu" rẻ hơn**
- Trực giác: nhiều người Việt và người Hoa tránh số 4 (đọc gần "tử") và số 13, thích 8 và 9. Nhiều tòa bỏ tầng 13, đổi thành 12A. Nghiên cứu ở Trung Quốc và Hồng Kông thấy căn tầng 4 rẻ hơn, tầng 8 đắt hơn (cần tra lại nguồn cụ thể trước khi trích).
- Dự kiến: tầng 4, 13, 14 rẻ hơn hai tầng kề bên 1–3%; tầng 8 không khác hoặc đắt hơn chút ít. Tự tin thấp.
- Đo: như A1, so với hai tầng kề bên (3 và 5; 12 và 15).
- Bẫy: rất ít tin (chỉ phần có ghi tầng, rồi chỉ vài tầng). Nhiều khả năng kết luận là "không đủ dữ liệu"; ghi trước điều này.
- Dùng: chi tiết thú vị khi trình bày; nếu đúng, người mua không tin phong thủy có thể mua rẻ hơn.

**A3. Ban công hướng Tây rẻ hơn**
- Trực giác: ban công hướng Tây, Tây Nam nhận nắng chiều gắt, căn nóng và tốn điện điều hòa, nên rẻ hơn. Hướng Đông Nam, Nam đón gió mát, nên đắt hơn. Phong thủy (hướng hợp tuổi) làm sở thích mỗi người một khác, nên mức trung bình nhỏ.
- Dự kiến: Tây/Tây Nam rẻ hơn Đông Nam/Nam 1–3%. TP. HCM nóng quanh năm, nên mức giảm của hướng Tây ở TP. HCM lớn hơn hoặc bằng Hà Nội. Tự tin thấp–vừa.
- Đo: cột hướng ban công (có sẵn), so trong cùng dự án. Phép so hai thành phố là phép kiểm cơ chế: nếu đúng do nắng thì TP. HCM phải mạnh hơn.
- Bẫy: một số tin ghi hướng cửa thay vì hướng ban công. Trong cùng tòa, hướng có khi gắn với view (mặt nhìn ra sông có thể đúng là hướng Tây), nên phải đo chung với A4. Tin bỏ trống hướng có thể là hướng xấu bị giấu, nên so thêm nhóm "không ghi hướng".
- Dùng: mức giảm hợp lý khi mua căn hướng Tây; chủ đầu tư đặt bảng giá theo hướng.

**A4. View mặt nước, công viên đắt hơn**
- Trực giác: căn nhìn ra sông, hồ, biển hay công viên đắt hơn; "view nội khu" hay "nhìn sang tòa đối diện" thì không. Gần như tin nào cũng khoe "view đẹp", nên chỉ tính khi tin ghi view cụ thể.
- Dự kiến: view mặt nước hoặc công viên cụ thể đắt hơn căn cùng dự án không nhắc view 3–8%. Tự tin thấp.
- Đo: LLM xếp loại view (mặt nước, công viên, thành phố, nội khu, không nhắc). Kiểm chéo bằng OSM: tin khoe view sông ở dự án cách sông 3 km là đáng ngờ.
- Bẫy: người bán khoe điều tốt; view đi cùng tầng cao.
- Dùng: mức trả thêm cho view, cho người mua và môi giới.

**A5. Căn góc đắt hơn**
- Trực giác: căn góc có hai mặt thoáng, nhiều cửa sổ, sáng hơn, nên đắt hơn. Nhưng căn góc thường rộng hơn, nên phải so cùng diện tích.
- Dự kiến: đắt hơn 2–5%. Tự tin thấp–vừa.
- Đo: LLM ("căn góc", "hai mặt thoáng").
- Bẫy: tin không nhắc vẫn có thể là căn góc, nên mức đo được thấp hơn thật.
- Dùng: mức trả thêm hợp lý cho căn góc.

**A6. Căn nhỏ có giá/m² cao hơn**
- Trực giác: phần tốn tiền nhất của căn (bếp, phòng tắm, cửa, hành lang) gần như cố định, chia cho ít m² thì giá/m² cao. Căn nhỏ cũng vừa túi tiền và hợp cho thuê, nên nhiều người mua. Căn rất lớn như penthouse có thể đảo chiều.
- Dự kiến: trong cùng dự án, diện tích gấp đôi thì giá/m² thấp hơn 5–15%. Tự tin vừa (quy luật phổ biến ở nhiều thị trường).
- Đo: cột diện tích và số phòng ngủ; để dạng đường cong, không ép thành đường thẳng.
- Bẫy: ít; căn lớn thường ở tầng cao hơn (đo chung với A1 nếu có tầng).
- Dùng: không so thẳng giá/m² của căn 45 m² với căn 120 m²; app nên điều chỉnh theo diện tích.

**A7. Loại căn đặc biệt**
- Trực giác: duplex và penthouse hiếm, sang, nên giá/m² cao. Studio có giá/m² cao chủ yếu vì nhỏ (A6 đã tính phần này). Shophouse khối đế kinh doanh được, nên giá theo logic khác hẳn.
- Dự kiến: duplex/penthouse đắt hơn căn thường cùng dự án 10–25%; studio không khác sau khi đã tính diện tích; shophouse chỉ mô tả, không ước. Tự tin thấp.
- Đo: LLM.
- Bẫy: ít tin duplex/penthouse; dễ ra "không đủ dữ liệu".
- Dùng: tách các loại căn này khỏi phép so giá căn thường.

**A8. Nội thất đầy đủ đắt hơn**
- Trực giác: căn có sẵn nội thất đầy đủ đắt hơn căn thô hoặc cơ bản. Phần đắt hơn nên xấp xỉ chi phí tự làm nội thất. Nếu cao hơn nhiều, người bán đang tính giá nội thất quá cao; nếu thấp hơn nhiều, nội thất đã cũ và mất giá.
- Dự kiến: đắt hơn 3–10%. Tự tin thấp.
- Đo: LLM xếp bốn mức: thô, cơ bản, đầy đủ, cao cấp.
- Bẫy: nội thất đầy đủ hay gặp ở căn bán lại đã có người ở, nên lẫn với sơ cấp / thứ cấp. Kiểm soát bằng cờ mở bán.
- Dùng: người mua so phần trả thêm cho nội thất với chi phí tự làm.

**A9. Đã có sổ hồng đắt hơn**
- Trực giác: căn đã có sổ hồng thì bán và vay ngân hàng dễ hơn căn chỉ có hợp đồng mua bán hoặc đang chờ sổ. Ở dự án chậm cấp sổ nhiều năm, mức giảm lớn hơn.
- Dự kiến: đã có sổ đắt hơn căn chờ sổ cùng dự án 3–8%. Tự tin thấp.
- Đo: LLM (có sổ / hợp đồng mua bán / chờ sổ / không nhắc).
- Bẫy: trong một dự án, sổ thường cấp cùng đợt, nên ít dự án có cả hai loại tin. Chỉ đo được ở những dự án có cả hai; nhiều khả năng ít dữ liệu.
- Dùng: mức giảm hợp lý cho căn chưa có sổ.

**A10. Giá chủ đầu tư mở bán so với giá bán lại cùng dự án**
- Trực giác: có hai lực ngược nhau. Căn chủ đầu tư mới mở bán có thể đắt hơn căn bán lại, vì mới tinh và có chính sách thanh toán giãn, hỗ trợ lãi suất (người mua trả thêm cho điều kiện thanh toán). Ngược lại, khi thị trường đang lên, người mua đợt đầu bán lại có thể cao hơn giá mở bán.
- Dự kiến: không đoán chiều chung. Dự kiến chiều đổi theo giai đoạn dự án: ở dự án đang mở bán, giá chủ đầu tư rao ≥ giá bán lại. Cỡ trong khoảng ±15%. Tự tin thấp. Kiểm hai phía.
- Đo: cờ quảng cáo mở bán (regex có sẵn) cộng LLM xếp người đăng (chủ đầu tư hoặc đại lý / chủ nhà hoặc môi giới bán lại).
- Bẫy: giá rao của chủ đầu tư thường là giá trước ưu đãi (xem A11).
- Dùng: trực tiếp cho use case người mua ở dự án mới (câu 1 của người dùng): giá chủ đầu tư rao cao hơn giá bán lại cùng dự án bao nhiêu %.

**A11. Tin có ưu đãi rao giá cao hơn**
- Trực giác: tin nhắc chiết khấu, hỗ trợ lãi suất hay thanh toán giãn thường rao giá niêm yết cao hơn, vì giá người mua thật sự trả thấp hơn sau ưu đãi.
- Dự kiến: đắt hơn tin sơ cấp cùng dự án không nhắc ưu đãi 2–8%. Tự tin thấp.
- Đo: LLM đọc % chiết khấu nếu có, rồi tính "giá sau ưu đãi".
- Bẫy: % chiết khấu hay được ghi mập mờ ("lên tới 15%").
- Dùng: khi so giá chủ đầu tư với giá bán lại (A10), phải dùng giá sau ưu đãi.

### Nhóm B — giá nền dự án, so giữa các dự án
Cách làm hai bước ở mục 3.1. Mỗi giả thuyết cấp dự án đều bị lẫn với vị trí, nên luôn so với dự án cùng quận hoặc cùng khoảng cách tới trung tâm.

**B1. Xa trung tâm thì rẻ dần**
- Trực giác: xa trung tâm thì rẻ dần, nhưng không đều. Hà Nội có một lõi (quanh Hoàn Kiếm). TP. HCM có lõi Quận 1 và khu Thủ Thiêm đang lên.
- Dự kiến: trong 15 km đầu, mỗi km xa thêm thì rẻ đi khoảng 2–4%; xa hơn thì phẳng dần. Tự tin thấp.
- Đo: tọa độ dự án (khớp tên dự án với OSM trên máy; không khớp thì dùng tâm phường).
- Bẫy: tọa độ dự án ở Hà Nội và TP. HCM phải dựng mới; tâm phường kém chính xác ở phường lớn.
- Dùng: mặt bằng giá theo khoảng cách, nền cho các giả thuyết B khác.

**B2. Gần ga metro đắt hơn**
- Trực giác: các tuyến metro đang chạy ở hai thành phố giúp đi lại, nên dự án gần ga đắt hơn.
- Dự kiến: dự án trong vòng 800 m quanh ga đắt hơn dự án cùng khoảng cách tới trung tâm 3–8%. Tự tin thấp.
- Đo: lớp metro trong OSM trên máy (`data/external/osm_vin/metro.json`); chỉ tính ga của tuyến đã chạy trước 06/2025.
- Bẫy: tuyến có thể đi qua vùng vốn đã đắt hoặc rẻ, nên phải so với dự án cùng quận.
- Dùng: giá trị của hạ tầng giao thông, cho chủ đầu tư chọn quỹ đất.

**B3. Thương hiệu chủ đầu tư lớn đắt hơn**
- Trực giác: chủ đầu tư lớn, có tiếng thường giao nhà đúng hạn, quản lý tòa tốt, căn dễ bán lại, nên người mua trả thêm.
- Dự kiến: dự án của nhóm chủ đầu tư lớn đắt hơn dự án cùng khu 5–15% sau khi trừ vị trí. Tự tin thấp.
- Đo: bảng tra tay chủ đầu tư cho khoảng 150–200 dự án nhiều tin nhất, từ thông tin công khai (mục 7). Báo cáo chỉ dùng mã.
- Bẫy: thương hiệu lớn thường chọn vị trí tốt và làm khu lớn có tiện ích, nên lẫn với B1 và B5. Phải đo chung.
- Dùng: định vị thương hiệu; trả lời "trả thêm cho tên tuổi bao nhiêu".

**B4.** Chuyển sang nhóm P (P1 nhà ở xã hội, P4 chung cư mini).

**B5. Khu lớn có tiện ích nội khu đắt hơn**
- Trực giác: khu đô thị lớn có công viên, hồ bơi, trường, siêu thị ngay trong khu thì sống tiện, nên đắt hơn tòa đứng riêng.
- Dự kiến: đắt hơn 5–15%. Tự tin thấp.
- Đo: diện tích khu (đa giác trong OSM nếu có); số tiện ích OSM trong khu; tỉ lệ tin của dự án nhắc tiện ích.
- Bẫy: lẫn với thương hiệu (B3) và vị trí ven đô (khu lớn cần đất rộng, thường xa trung tâm).
- Dùng: phần giá trả cho tiện ích, cho chủ đầu tư quyết định quy mô.

**B6. Tòa cũ rẻ hơn, trừ ở lõi trung tâm**
- Trực giác: tòa cũ xuống cấp, thiết kế lạc hậu, nên rẻ hơn. Ngoại lệ: khu tập thể cũ ở lõi Hà Nội có thể không rẻ như tuổi gợi ý, vì người mua đặt cược vào việc cải tạo, xây lại.
- Dự kiến: mỗi 10 năm tuổi rẻ đi 5–15%; mức giảm theo tuổi nhỏ hơn ở lõi trung tâm. Tự tin thấp.
- Đo: năm bàn giao trong mô tả (LLM); nhãn "tập thể"; Open Buildings 2.5D nếu được duyệt tải.
- Bẫy: năm bàn giao ít tin ghi.
- Dùng: mức giảm theo tuổi tòa khi định giá căn cũ.

**B7.** Chuyển sang nhóm P (P5).

**B8. Gần mặt nước, công viên lớn thì đắt hơn**
- Trực giác: sống gần hồ, sông hay công viên lớn có không khí trong lành, cảnh đẹp và chỗ đi dạo, nên đắt hơn.
- Dự kiến: dự án trong vòng 500 m quanh hồ, sông hoặc công viên lớn đắt hơn dự án cùng quận, cùng khoảng cách tới trung tâm 3–8%. Tự tin thấp.
- Đo: lớp mặt nước và công viên trong OSM trên máy (`data/external/osm_vin/`); chỉ dùng dự án có tọa độ khớp OSM (mục 2b). Ngưỡng "lớn" chốt ở Bước 3.
- Bẫy: ven sông ở TP. HCM có thể gắn với ngập; đường ven sông, ven hồ có thể ồn; hồ có thể ô nhiễm. A4 (view) đo cùng chủ đề ở cấp căn.
- Dùng: giá trị của cảnh quan; chủ đầu tư chọn quỹ đất.

**B9. Gần tiện ích lớn thì đắt hơn**
- Trực giác: gần trung tâm thương mại hay trường học tốt thì sống tiện, nên đắt hơn. Bệnh viện lớn có hai lực: tiện khi cần, nhưng ồn, đông và có xe cứu thương.
- Dự kiến: trong vòng 500–1.000 m quanh trung tâm thương mại hoặc trường học, đắt hơn 2–6%. Bệnh viện: không đoán chiều. Tự tin thấp.
- Đo: điểm tiện ích trong OSM; chỉ dùng dự án có tọa độ khớp OSM.
- Bẫy: tiện ích thường mọc ở khu đã đắt sẵn (chiều ngược), nên so với dự án cùng quận; OSM có thể thiếu điểm.
- Dùng: giá trị của tiện ích ngoài dự án.

**B10. Gần nơi gây khó chịu thì rẻ hơn**
- Trực giác: người mua tránh nhìn ra nghĩa trang (cả lý do tâm linh), tránh mùi của bãi rác, khói bụi của khu công nghiệp, tiếng ồn của đường sắt hay đường trên cao.
- Dự kiến: trong vòng 500 m quanh nghĩa trang, bãi rác hoặc khu công nghiệp, rẻ hơn 3–10%. Đường sắt và đường trên cao vừa ồn vừa tiện đi lại, nên hiệu ứng có thể nhỏ. Tự tin thấp.
- Đo: lớp sử dụng đất và đường trong OSM; chỉ dùng dự án có tọa độ khớp OSM.
- Bẫy: OSM thiếu sót; ít dự án ở gần các nơi này, nên dễ "không đủ dữ liệu".
- Dùng: cảnh báo cho người mua; mức giảm hợp lý.

### Nhóm C — thời gian và thị trường (chủ yếu mô tả)

**C1. Giá rao trong cùng dự án tăng theo tháng, Hà Nội nhanh hơn TP. HCM**
- Trực giác: giai đoạn 06/2025–03/2026 giá chung cư rao bán tăng; ở Hà Nội nóng hơn TP. HCM. Nhà đất Đà Nẵng cũng tăng trong cùng giai đoạn (nguyên nhân của việc mô hình đoán thấp dần).
- Dự kiến: Hà Nội tăng 5–15% trong 9 tháng; TP. HCM tăng ít hơn. Tự tin thấp.
- Đo: chỉ số giá theo tháng trong cùng dự án.
- Bẫy: thành phần tin thay đổi theo tháng (tháng có nhiều tin sơ cấp hơn); đã so trong cùng dự án và có cờ mở bán.
- Dùng: chỉ số giá theo dự án hoặc theo khu cho chủ đầu tư, ngân hàng; nền để sau này sửa lỗi trôi giá của mô hình.

**C2. Tháng nhiều tin rao cạnh tranh thì giá rao thấp hơn**
- Trực giác: khi bàn giao hàng loạt, nhiều nhà đầu tư cùng bán, nên giá rao bị ép xuống.
- Dự kiến: số tin trong tháng của dự án gấp đôi bình thường thì giá thấp hơn 1–3%. Tự tin thấp.
- Bẫy: số tin cũng là hệ quả của giá (giá lên thì nhiều người muốn bán), nên chiều có thể ngược. Chỉ là phép mô tả, không kết luận nhân quả.
- Dùng: chỉ báo áp lực cung cho bộ phận kinh doanh.

**C3. Đăng lại thì hạ giá**
- Trực giác: căn đăng nhiều lần chưa bán được thì người bán hạ giá dần.
- Dự kiến: giá lần đăng cuối thấp hơn lần đầu, trung vị 0–3%. Tự tin thấp.
- Đo: cần dữ liệu trước khử trùng lặp (Bước 0 giữ lại bản này).
- Bẫy: một số người bán lại nâng giá khi đăng lại (đã thấy dấu hiệu ở nhà đất), nên có thể ra hai chiều.
- Dùng: mô tả thanh khoản; ước khoảng thương lượng.

### Nhóm D — chủ đầu tư V so với phần còn lại

**D1. V đắt hơn dự án cùng khu sau khi trừ vị trí**
- Trực giác: ở Hà Nội, trung vị giá/m² của V gần bằng phần còn lại (80,2 so với 79,7 triệu đồng/m², `decision_log.md` dòng 1331). Nhưng nhiều đại đô thị của V nằm xa lõi trung tâm (cần kiểm bằng tọa độ). Nếu vậy, cùng mức giá ở vị trí xa hơn nghĩa là V có phần trả thêm.
- Dự kiến: đắt hơn dự án cùng khu 5–20%. Tự tin thấp; V chỉ có 21 đại đô thị, nên KTC sẽ rộng.
- Đo: như B3, với V là một nhóm chủ đầu tư.
- Bẫy: đại đô thị của V có quy mô và tiện ích lớn (lẫn với B5).
- Dùng: phần trả thêm cho thương hiệu V, cho bộ phận kinh doanh.

**D2. Hiệu ứng đặc điểm căn ở V đều hơn**
- Trực giác: V bán theo bảng giá chuẩn hóa (tầng, hướng, view theo chính sách chung), nên hiệu ứng nhóm A ở V rõ và ít tản mát hơn ở dự án khác.
- Dự kiến: cùng chiều với phần còn lại, KTC hẹp hơn. Tự tin thấp.
- Đo: ước nhóm A riêng cho V và cho phần còn lại, rồi so.
- Bẫy: tin V có thể ghi đặc điểm đầy đủ hơn (đại lý chuyên), nên khác do cách rao.
- Dùng: kiểm bảng giá theo tầng, hướng của V có khớp thị trường bán lại không.

**Luật tách V thành luồng riêng.** Tách nếu có một trong ba điều:
- (a) D1 cho V đắt hơn ≥ 10% với KTC không chứa 0;
- (b) ít nhất 3 giả thuyết nhóm A cho hiệu ứng ở V khác phần còn lại (KTC của phần khác nhau không chứa 0);
- (c) người dùng muốn đào sâu use case V dù V không khác.

### Nhóm P — loại hình và quy định (so giữa các dự án, cùng quận)
Các loại hình này khác chung cư thương mại không chỉ ở chất lượng mà còn ở quy định của nhà nước: ai được mua, khi nào được bán lại, có được cấp sổ không, sở hữu bao lâu. Các điều khoản luật ghi dưới đây là theo hiểu biết chung; cần đối chiếu văn bản trước khi đưa vào báo cáo.

**P1. Nhà ở xã hội rẻ hẳn**
- Trực giác: giá bán lần đầu do nhà nước duyệt (theo chi phí cộng lợi nhuận định mức). Người mua phải đủ điều kiện (thu nhập, chưa có nhà). Trong thời gian đầu (khoảng 5 năm), người mua chỉ được bán lại có điều kiện. Vì vậy giá rẻ hẳn so với chung cư thương mại.
- Dự kiến: rẻ hơn chung cư thương mại cùng quận 25–45%. Tự tin vừa về chiều, thấp về cỡ. Phụ: tin ghi đã đủ thời hạn được bán tự do đắt hơn tin chưa đủ.
- Đo: từ khóa trong tên dự án và mô tả ("nhà ở xã hội", "NOXH"); regex trước.
- Bẫy: tin bán lại khi chưa đủ thời hạn có thể là giao dịch không chính thức, giá rao không phản ánh giá thật.
- Dùng: tách nhà ở xã hội khỏi phép so giá; cho chính sách: giá thị trường của nhà ở xã hội so với giá bán ban đầu.

**P2. Nhà tái định cư rẻ hơn** (phụ)
- Trực giác: xây để bố trí cho người bị thu hồi đất; chất lượng xây dựng và quản lý thường thấp hơn chung cư thương mại.
- Dự kiến: rẻ hơn 10–25%. Tự tin thấp.
- Đo: từ khóa "tái định cư".
- Bẫy: ít tin.

**P3. Tập thể cũ: hai lực ngược nhau**
- Trực giác: khu tập thể cũ ở Hà Nội đã xuống cấp và không có thang máy, nên rẻ. Nhưng chúng nằm ở lõi trung tâm, người mua đặt cược vào cải tạo hoặc xây lại, và diện tích dùng thực tế thường lớn hơn diện tích trên sổ (do cơi nới). Vì vậy giá/m² tính theo sổ có thể cao.
- Dự kiến: không đoán chiều. So với chung cư thương mại cùng phường, trong khoảng ±25%. Tự tin thấp. Kiểm hai phía.
- Đo: từ khóa "tập thể", "khu tập thể", "KTT".
- Bẫy: diện tích ghi không thống nhất (theo sổ hay theo sử dụng). Liên quan B6.
- Dùng: định giá căn tập thể; mô tả kỳ vọng cải tạo.

**P4. Chung cư mini rẻ hơn**
- Trực giác: chung cư mini là nhà nhiều tầng, nhiều căn do cá nhân xây (nhiều ở Hà Nội); pháp lý yếu và khó vay ngân hàng. Sau vụ cháy chung cư mini ở Hà Nội năm 2023, quy định phòng cháy chặt hơn. Luật Nhà ở 2023 đặt điều kiện để loại nhà này được bán và cấp sổ từng căn.
- Dự kiến: rẻ hơn chung cư thương mại cùng quận 10–30%. Tự tin vừa về chiều, thấp về cỡ. Phụ: chung cư mini có sổ từng căn đắt hơn loại không có sổ.
- Đo: từ khóa "chung cư mini", "CCMN"; xem thêm cột loại bất động sản.
- Bẫy: nhiều tin chung cư mini có thể nằm ở loại "nhà riêng" hoặc "căn hộ dịch vụ"; phễu chỉ lấy loại căn hộ chung cư.
- Dùng: tách khỏi phép so giá; cảnh báo pháp lý cho người mua.

**P5. Căn hộ 50 năm rẻ hơn căn sở hữu lâu dài**
- Trực giác: căn hộ xây trên đất thương mại dịch vụ (condotel, officetel, căn hộ 50 năm) không được sở hữu lâu dài và khó cấp sổ, nên rẻ hơn.
- Dự kiến: rẻ hơn 10–25%. Tự tin thấp–vừa.
- Đo: từ khóa và LLM; gom theo dự án.
- Bẫy: nhiều tin không nhắc thời hạn sở hữu.
- Dùng: cảnh báo cho người mua; tách nhóm khi so giá.

**P6. Căn hộ đang xây rẻ hơn căn đã bàn giao** (phụ)
- Trực giác: mua căn khi dự án chưa bàn giao (chỉ có hợp đồng mua bán) thì phải chờ, chịu rủi ro chậm tiến độ, chưa ở hay cho thuê được, nên rẻ hơn.
- Dự kiến: rẻ hơn căn đã bàn giao 3–10%. Tự tin thấp.
- Đo: LLM ("đang xây", "dự kiến bàn giao", "đã bàn giao").
- Bẫy: lẫn với sơ cấp (A10), ưu đãi (A11), sổ hồng (A9). Trong một dự án ít khi có cả hai loại cùng lúc, nên chủ yếu là so giữa các dự án.

### Bảng tóm tắt

| Đợt | Mã | Giả thuyết | Chiều dự kiến | Cỡ dự kiến | Tự tin | Đọc mô tả | Loại |
|---|---|---|---|---|---|---|---|
| 1 | L0 | Vị trí chiếm bao nhiêu phần giá | — | giữa dự án 55–75%, trong dự án 25–45% | vừa | không | mô tả |
| 1 | B1 | Xa trung tâm rẻ dần | − | −2 đến −4%/km trong 15 km đầu | thấp | không | quyết định |
| 1 | B2 | Gần ga metro | + | +3 đến +8% | thấp | không | quyết định |
| 1 | B8 | Gần mặt nước, công viên lớn | + | +3 đến +8% | thấp | không | quyết định |
| 1 | B9 | Gần trung tâm thương mại, trường học | + | +2 đến +6% | thấp | không | quyết định |
| 1 | B10 | Gần nghĩa trang, bãi rác, khu công nghiệp | − | −3 đến −10% | thấp | không | quyết định |
| 1 | A1 | Tầng cao đắt hơn | + | +0,3–1%/tầng; tầng ≤ 3: −3 đến −8% | thấp–vừa | có | quyết định |
| 1 | A3 | Ban công hướng Tây rẻ hơn | − | −1 đến −3%; TP. HCM ≥ Hà Nội | thấp–vừa | không | quyết định |
| 1 | A4 | View mặt nước, công viên | + | +3 đến +8% | thấp | có | quyết định |
| 1 | A5 | Căn góc | + | +2 đến +5% | thấp–vừa | có | quyết định |
| 1 | A2 | Tầng 4, 13, 14 rẻ hơn | − | −1 đến −3% | thấp | có | phụ |
| 2 | A6 | Căn nhỏ giá/m² cao hơn | − theo diện tích | gấp đôi diện tích: −5 đến −15% | vừa | không | quyết định |
| 2 | A8 | Nội thất đầy đủ | + | +3 đến +10% | thấp | có | quyết định |
| 2 | A9 | Đã có sổ hồng | + | +3 đến +8% | thấp | có | quyết định |
| 2 | A10 | Giá chủ đầu tư rao so với giá bán lại | hai phía | ±15% | thấp | có | quyết định |
| 2 | B3 | Thương hiệu chủ đầu tư lớn | + | +5 đến +15% | thấp | không (bảng tra tay) | quyết định |
| 2 | B5 | Khu lớn, tiện ích nội khu | + | +5 đến +15% | thấp | một phần | quyết định |
| 2 | P1 | Nhà ở xã hội | − | −25 đến −45% | vừa (chiều) | có | quyết định |
| 2 | P3 | Tập thể cũ | hai phía | ±25% | thấp | có | quyết định |
| 2 | P4 | Chung cư mini (chỉ 64 tin trong tập chung cư; hạ xuống phụ 04/12) | − | −10 đến −30% | vừa (chiều) | có | phụ |
| 2 | P5 | Căn hộ 50 năm | − | −10 đến −25% | thấp–vừa | có | quyết định |
| 2 | D1 | V đắt hơn dự án cùng khu | + | +5 đến +20% | thấp | không | quyết định |
| 2 | A7 | Duplex, penthouse | + | +10 đến +25% | thấp | có | phụ |
| 2 | A11 | Tin có ưu đãi rao giá cao hơn | + | +2 đến +8% | thấp | có | phụ |
| 2 | B6 | Tòa cũ rẻ hơn | − | −5 đến −15%/10 năm | thấp | có | phụ |
| 2 | P2 | Nhà tái định cư | − | −10 đến −25% | thấp | có | phụ |
| 2 | P6 | Căn hộ đang xây | − | −3 đến −10% | thấp | có | phụ |
| 2 | D2 | Hiệu ứng căn ở V đều hơn | — | KTC hẹp hơn | thấp | có | phụ |
| 2 | C1 | Giá tăng theo tháng, Hà Nội nhanh hơn | + | Hà Nội +5 đến +15%/9 tháng | thấp | không | mô tả |
| 2 | C2 | Nhiều tin cạnh tranh thì rẻ hơn | − | −1 đến −3% | thấp | không | mô tả |
| 2 | C3 | Đăng lại thì hạ giá | − | 0 đến −3% | thấp | không | mô tả |

Có 19 giả thuyết "quyết định": 9 ở đợt 1, 10 ở đợt 2 (P4 hạ xuống phụ ngày 04/12: tập chung cư sau luật C chỉ có 64 tin chung cư mini; phần lớn nằm ở loại "Nhà", để lại cho phần nhà đất; `decision_log.md` điểm 427). Holm áp riêng cho từng đợt. Các giả thuyết "phụ" và "mô tả" báo kèm KTC nhưng không dùng để kết luận chính. Nếu A1, A4, A5 chưa có dữ liệu đọc từ mô tả kịp lúc chốt đợt 1, thì chuyển chúng sang đợt 2 và ghi lại việc chuyển.

## 6. Lộ trình và điểm dừng (hạn: tối chủ nhật 06/12 hoặc sáng thứ hai 07/12)

| Khi | Tab code | Điều phối, người dùng |
|---|---|---|
| T6 04/12 chiều–tối | **Bước 0a:** phễu chung cư Hà Nội và TP. HCM (bám `src/vin/vin_pham_vi.py`), giữ thêm bản trước khử trùng lặp, đếm; xuất bảng tên dự án thô (tên, số tin, phường). **Dừng.** | Khai báo vào `decision_log.md`. Duyệt bảng gộp tên dự án (ưu tiên các tên nhiều tin); làm bảng tra chủ đầu tư, ghi ca khó. |
| T6 tối – T7 sáng | **Bước 0b:** gán dự án theo bảng đã duyệt; tọa độ dự án (khớp OSM, không khớp thì tâm phường); chia 45/40/15, md5, commit; rút 150 tin mẫu gán tay. **Dừng.** | Gán tay 150 tin (người dùng 50, điều phối 100 và gán lại 50 của người dùng). |
| T7 05/12 | **Bước 1:** regex cho mọi đặc điểm, đo trên 150 tin; đặc trưng OSM của dự án. **Đợt 1 khám phá**, phần không cần LLM (L0, A3, B1, B2, B8–B10). Nếu đường chạy LLM đã chốt: thử 2.000 tin, rồi chạy nền qua đêm. | Kiểm kết quả khám phá đợt 1; chốt danh sách và luật đọc đợt 1 vào `decision_log.md`. |
| CN 06/12 sáng | **Đợt 1 kiểm chứng** (một lần). Đợt 2 khám phá khi đã có đặc điểm đọc từ mô tả. | Kiểm độc lập đợt 1; chốt đợt 2. |
| CN 06/12 chiều–tối | **Đợt 2 kiểm chứng** (một lần); bảng hiệu ứng nghiệp vụ bản nháp. | Kiểm độc lập. |
| T2 07/12 sáng | Phân tích V riêng; lặp lại trên chung cư Đà Nẵng nếu kịp. | Viết tóm tắt kết quả; cập nhật `docs/STATE.md`, `HANDOFF.md`. |

- **Cắt nếu trễ** (theo thứ tự): C2, C3, A2, A7, A11, B6, D2, P2, P6, lặp lại trên Đà Nẵng.
- Mọi bước không đọc `data/lockbox/` hay `W2/eval/lockbox_ids.csv`.
- **Bước 6 (sau tuần này):** mô hình dự đoán chung cư Hà Nội và TP. HCM dùng các đặc điểm mới, chấm trên phần giữ lại 15%. Đây là vòng lặp "thêm đặc trưng, so phiên bản trước" như trên slide tổng kết.

## 7. Còn chờ người dùng quyết
1. **Đường chạy LLM** (mục 4): có sẵn khóa API nào không (của anh hay của công ty, nhà cung cấp nào)? Nếu không có, dùng bậc miễn phí của một API, hay mô hình mở trên GPU Kaggle (cần tài khoản Kaggle của anh)? Đề xuất: regex trước; có khóa API thì dùng (a), không có thì dùng (c).
2. **Ngân hàng giả thuyết:** thêm, bớt hay sửa giả thuyết nào không? Khi ghi vào `decision_log.md`, nội dung mục 5 được chốt kèm md5 của file tại thời điểm đó.

## 8. Các hướng của bản 1 để sau
- **Nhà đất:** tập kiểm tra tuần 5 cho Đà Nẵng (E1, E4); giả thuyết hướng nhà, nở hậu, lô góc, sổ riêng; bảng giá đất nhà nước theo tuyến đường (7.1); tách điểm văn bản theo chủ đề (6.1); các hướng văn bản T-a đến T-g; chỉ số giá theo tháng cho nhà đất (2-idx).
- **Mô hình:** GPBoost, CatBoost, TabM, TabPFN-3; tinh chỉnh bộ mã hóa tiếng Việt (T-b).
- **Tập ngoài:** Quảng Nam cũ (E2).

Chi tiết từng hướng ở bản 1: `archive/old/NGHIEN_CUU_W5_ban1_0412.md`.

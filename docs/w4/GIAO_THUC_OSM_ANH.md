# Giao thức kiểm giá trị của OSM và ảnh vệ tinh khi có tọa độ chính xác

Lê Việt Hoàng · 28/11/2026 · Tài liệu kèm báo cáo cuối

## 1. Tài liệu này dùng để làm gì

Đề tài dùng dữ liệu tin rao, nơi vị trí chỉ biết tới **đơn vị** (một tên đường trong một phường). Ở độ phân giải đó, OSM thêm được một phần nhỏ và ảnh vệ tinh không thêm gì. Câu hỏi còn mở là: với dữ liệu có tọa độ của từng căn, như dữ liệu giao dịch hay hồ sơ thẩm định của công ty, kết luận này còn đúng không.

Tài liệu không trả lời câu hỏi đó, vì chưa có dữ liệu để trả lời. Nó ghi lại **cách kiểm** sao cho trong khoảng một đến hai tuần có câu trả lời đáng tin, theo cả hai chiều: OSM và ảnh giúp được, hoặc chứng minh được là không giúp. Mỗi bước có lý do lấy từ một kết quả đã đo của đề tài. Nếu bỏ bước đó, có thể kết luận sai theo đúng cách đã quan sát được trên dữ liệu tin rao.

## 2. Những gì đã biết từ dữ liệu tin rao

Mọi số dưới đây là của nhà đất Đà Nẵng, phần kiểm tra chéo (43.187 tin), kịch bản đơn vị chưa thấy, trừ khi ghi khác.

| Điều đã biết | Số | Mức chắc chắn |
|---|---|---|
| Tọa độ đơn vị thêm vào mô hình đã có mức giá khu vực | ΔR² +0,032 [+0,026; +0,040] | đã đo |
| OSM thêm tiếp sau tọa độ | ΔR² +0,012 [+0,008; +0,017], khoảng 7% sai số còn lại | đã đo |
| Ảnh Sentinel-2 thêm tiếp sau OSM | ΔR² −0,001 [−0,005; +0,001]; 7 cách khác (DINOv3, ảnh 0,6 m, chỉ số phổ) đều quanh 0 | đã đo |
| Ảnh khi mô hình mới có mức giá khu vực, chưa có tọa độ và OSM | ΔR² +0,036 [+0,026; +0,046], ngang tọa độ: ảnh mang thông tin vị trí | đã đo |
| Các nguồn vị trí trùng thông tin | Mỗi dạng đứng riêng lấy 79–98% mức tăng của cả năm dạng | đã đo |
| Phần sai số mà mọi đặc trưng cấp đơn vị còn sửa được (trên v6) | tối đa khoảng 0,036 R²; 77% sai số nằm trong đơn vị | tính bằng phân rã phương sai; gần đúng (mục 4, bước 2) |
| Giá trị của tọa độ + OSM + ảnh khi dữ liệu giá thưa | +0,046 R² khi đủ dữ liệu; +0,20 khi chỉ 2% đơn vị có giá | đã đo; kiểu thưa mô phỏng |
| Tin chỉ định vị được tới phường sai nhiều hơn | MdAPE 17,2% so với 12,9%, hiệu +4,3 điểm [+2,3; +6,3] | đã đo; có thể bị nhiễu bởi chất lượng tin |
| Nâng tọa độ + OSM từ cấp phường lên cấp đơn vị | ΔR² +0,037 [+0,028; +0,046], tức 82% giá trị của tọa độ + OSM; 79% phần giảm nằm ở phần giữa đơn vị, phần trong đơn vị chỉ giảm 0,008 | đã đo (phép A) |
| Cùng một đơn vị, tin tự khai trong kiệt so với tin mặt tiền | Đất −36,9% [−40,1; −33,6], Nhà −37,3% [−39,5; −35,0]; kiệt dưới 3 m rẻ hơn kiệt từ 4,5 m thêm 22,4% [18,9; 25,8]; vào sâu từ 50 m không phân biệt được (−1,3% [−9,6; +7,6]); khối vị trí vi mô giải thích 17–22% phương sai trong đơn vị còn lại sau biến kiểm soát | mô tả (phép B): bộ phân loại từ văn bản chưa đạt ngưỡng (đúng 86% ở lớp mặt tiền, 72% ở lớp kiệt), sai phân loại kéo mức chênh về 0 |
| Thông tin vị trí vi mô trong tin rao | khoảng 32% tin không rõ mặt tiền hay trong kiệt (gần một nửa số này thật ra là mặt tiền); trong tin ở kiệt, khoảng 1/3 không ghi độ rộng, 94% không ghi độ sâu | đếm từ bộ phân loại (15/11) |
| Văn bản thay được vị trí khi dữ liệu giá thưa | khi chỉ 2% đơn vị có giá, văn bản bù 21% [16; 28] phần của tọa độ + OSM + ảnh (19–44% tùy cách rút); khi đủ dữ liệu bù gần hết | đã đo (phép C) |
| Tọa độ từng tin, bộ dữ liệu thứ hai (TP. HCM, 8–9/2025) | so với cùng tọa độ xáo trong đoạn đường: +0,015 R² (CV), +0,018 (tập kiểm tra riêng), toàn bộ phần giảm nằm trong đoạn đường; đặc trưng vi mô từ bản đồ thêm khoảng +0,015 | đã đo; mẫu một tháng, thiết kế sửa ba lần sau khi thấy số, tập kiểm tra riêng xác nhận |
| Sai số do người bán rao lệch rồi tự sửa | không phát hiện được (768 nhóm tài sản đăng lại) | đã đo; kết quả âm |

**Điều suy ra, và là giả định.** Ở độ phân giải đơn vị, OSM và ảnh chủ yếu mô tả lại thứ mà giá các tin xung quanh đã phản ánh: tiện ích, cây xanh, biển đã được tính vào giá của khu vực. Khi đã biết giá xung quanh, các nguồn này gần như thừa. Chúng có giá trị ở hai chỗ: nơi chưa có giá xung quanh (đã đo), và có thể ở **khác biệt giữa các căn trong cùng một đơn vị** (chưa đo được, vì mọi căn trong đơn vị nhận cùng một giá trị OSM). Tọa độ từng căn mở ra đúng chỗ thứ hai. Ba phép đo ngày 28/11 cùng chỉ về hướng này. Độ phân giải đã có giá trị ở bậc đo được (phường → đơn vị), nhưng bậc đó chỉ sửa sai số giữa các đơn vị. Trong một đơn vị, vị trí vi mô gắn với chênh giá lớn (khoảng 37% giữa kiệt và mặt tiền), nhưng tin rao chỉ cho biết điều này khi người đăng tự viết ra. Và khi dữ liệu giá thưa, văn bản không thay được thông tin vị trí đo từ bản đồ.

## 3. Ba cách kiểm sai mà giao thức tránh

**Thêm OSM sau mức giá khu vực rồi kết luận "OSM vô dụng".** Mức thêm của một nguồn phụ thuộc vào thứ tự thêm. Trên dữ liệu tin rao, khi chia giá trị công bằng qua mọi thứ tự (giá trị Shapley), bốn dạng vị trí gần ngang nhau, mỗi dạng 23–27%. Ở phường chưa có tin, OSM chiếm 43%. Thêm OSM vào cuối sẽ chỉ thấy phần nhỏ còn sót lại.

**Chấm bằng cách chia ngẫu nhiên.** Khi chia ngẫu nhiên, khu vực của tin kiểm tra hầu như đã có trong dữ liệu học, nên mức giá khu vực làm thay việc của OSM. Phần OSM thêm ngoài tọa độ giảm MdAPE 0,45 điểm khi chia ngẫu nhiên, 0,78 điểm khi đường chưa thấy, và 4,2 điểm khi phường chưa thấy (đo ở tuần 1). Chấm một kiểu duy nhất sẽ cho một kết luận sai, theo chiều nào là tùy kiểu.

**Thử nhiều nguồn mà không biết còn bao nhiêu chỗ để thêm.** Một đặc trưng có cùng giá trị cho cả nhóm thì chỉ sửa được phần sai số chung của nhóm. Tính phần đó trước tiên, trong vài phút, cho biết trước nên kỳ vọng bao nhiêu và khi nào nên dừng.

## 4. Các bước

**Bước 1. Chuẩn bị dữ liệu.**

- Khử trùng lặp: gộp các bản ghi của cùng một tài sản. Tin rao Đà Nẵng có khoảng một nửa số tin là bản đăng lại; dữ liệu giao dịch cũng có thể có tài sản bán nhiều lần.
- Gán ba cấp nhóm cho mỗi bản ghi: phường, đơn vị (đường × phường), và **căn** (tọa độ chính xác, hoặc thửa đất).
- Mức giá khu vực (giá trung bình của quận, phường, đơn vị) luôn tính lại trong từng fold, chỉ từ phần học.
- Giữ riêng một tập kiểm tra cuối, chọn theo nhóm đơn vị, khóa lại, chỉ mở một lần khi mọi quyết định đã xong.

**Bước 2. Tính trần trước khi thêm bất cứ thứ gì.**

- Từ dự đoán ngoài fold của mô hình nền (mô hình bảng hiện có của công ty), tách tổng bình phương sai số thành phần giữa các nhóm và phần trong nhóm, ở hai cấp: đơn vị và căn. Trừ phần ảo do nhóm ít bản ghi, như đã làm ở báo cáo tuần 3 (đại lượng G*).
- Phần giữa đơn vị là mức tối đa mà OSM, ảnh cấp đơn vị còn thêm được. Phần trong đơn vị là chỗ mà chỉ thông tin cấp căn chạm tới.
- Giới hạn: trần này chặt với hiệu ứng cộng. Mô hình cây có tương tác nên đặc trưng cấp nhóm vẫn chạm được một ít vào phần trong; trên dữ liệu tin rao, khoảng 28% mức tăng của OSM nằm ở phần trong.
- **Dừng sớm:** nếu phần giữa đơn vị đã dưới khoảng 0,01 R² và không định mở rộng sang khu vực ít dữ liệu, thì không cần OSM cấp đơn vị.

**Bước 3. Đo đóng góp bằng thang từ mô hình nội tại.**

- L0: mô hình chỉ có đặc trưng của chính tài sản, không có vị trí.
- Thêm riêng từng dạng vào L0 (mức giá khu vực, tọa độ, OSM, ảnh), rồi thêm tất cả; tính giá trị Shapley qua mọi tổ hợp.
- Làm hai lần: OSM tính tại tọa độ từng căn, và OSM tính tại **tọa độ của các căn bị xáo ngẫu nhiên trong cùng đơn vị**. **Hiệu giữa hai lần là giá trị của tọa độ chính xác**, câu hỏi chính của giao thức.
- Không dùng tâm hình học của đơn vị làm mốc. Trên bộ dữ liệu thứ hai, tâm đơn vị thua cả tọa độ đã xáo (khoảng 0,011 R²), vì tâm có thể rơi vào chỗ không có nhà. Mốc xáo có cùng tập điểm thật, chỉ khác ở chỗ điểm có gắn đúng căn hay không.

**Bước 4. Đặc trưng vi mô từ tọa độ từng căn.** Đây là phần mà dữ liệu tin rao không có, và là lý do chính để kỳ vọng kết quả khác:

- Từ mạng đường OSM: căn nằm trên đường có tên hay trong lối nhỏ; khoảng cách theo đường đi tới đường chính gần nhất (độ sâu kiệt); cấp của con đường trước nhà; lô góc.
- Từ hình học: khoảng cách tới biển, sông, chợ, trường **tính theo từng căn**, không theo tâm đơn vị.
- Đối chiếu với nhãn đọc tay trên một mẫu nhỏ (khoảng 150 bản ghi), để biết đặc trưng tính từ bản đồ đúng tới đâu trước khi đưa vào mô hình. Bộ phân loại từ văn bản của đề tài chỉ đúng 72–86%; đặc trưng từ bản đồ cần đạt cao hơn mới đáng thay.
- Chia nhóm độ rộng kiệt theo mốc của bảng giá đất Đà Nẵng (1,7 m; 3 m; 4,5 m) để so được với hệ số nhà nước.
- Chạy lại hồi quy hiệu ứng cố định đơn vị của phép B với lớp vị trí tính từ bản đồ: nếu mức chênh khoảng 37% giữ nguyên hoặc lớn hơn khi đo cho mọi căn, đó là bằng chứng thông tin vi mô có thật và đo được.
- Chỉ số cần báo: phần giảm sai số **trong đơn vị**, không chỉ ΔR² tổng.

**Bước 5. Ảnh vệ tinh: chỉ thử sau bước 4, và chỉ ở cấp căn.** Trên dữ liệu tin rao, ảnh đã thua ở mọi cách thử khi gắn ở cấp đơn vị. Chỉ đáng thử lại khi cắt được đúng ô ảnh quanh từng căn: mái nhà, độ phủ cây trên thửa, chiều rộng lối vào. Còn một câu hỏi chưa tách được: ở phép ảnh 0,6 m, độ phân giải và vùng nhìn đổi cùng lúc. Nếu thử lại, đổi từng thứ một.

**Bước 6. Chấm theo kịch bản và theo độ thưa.**

- Ba kịch bản: đơn vị chưa thấy (chính), phường chưa thấy, tin tương lai (học trước một mốc thời gian, chấm sau mốc).
- Đường cong độ thưa: chỉ giữ 50%, 25%, 10%, 5%, 2% số đơn vị có giá ở phần học; phần kiểm tra giữ đủ.
- KTC 95% bằng bootstrap theo nhóm đơn vị.

**Bước 7. Quy tắc giữ, ghi trước khi chạy.** Mỗi phép thử ghi vào nhật ký trước khi chạy, kèm ước đoán. Giữ một thành phần khi KTC của mức tăng R² nằm hẳn trên 0 và mức tăng từ 0,005 trở lên (thành phần tốn kém). Kết quả âm vẫn báo.

## 5. Kết quả nào thì kết luận gì

| Kết quả | Kết luận | Việc tiếp theo |
|---|---|---|
| Bước 3: OSM tại tọa độ từng căn hơn OSM tại tâm đơn vị, KTC trên 0, phần giảm chủ yếu trong đơn vị | Tọa độ chính xác mở ra giá trị mới cho OSM | Giữ các đặc trưng vi mô (bước 4); thử ảnh cấp căn (bước 5) |
| Bước 3: hai lần như nhau | Vị trí vi mô không nằm ở các biến OSM đã thử | Dừng ảnh; xét đặc điểm của chính tài sản (chất lượng, pháp lý, nội thất) |
| Bước 6: OSM vô ích khi đủ dữ liệu, nhưng tăng mạnh khi thưa | OSM là công cụ cho khu vực ít giao dịch, như trên dữ liệu tin rao | Dùng OSM cho định giá ở khu vực mới, không cho khu vực đã dày dữ liệu |
| Bước 2: phần trong đơn vị nhỏ ngay từ đầu | Dữ liệu công ty đã tốt ở cấp căn; chỗ cho dữ liệu ngoài là ít | Tập trung vào cập nhật theo thời gian và khoảng dự đoán |

## 6. Cần gì, mất bao lâu

- **Dữ liệu:** bản ghi có tọa độ từng căn (hoặc địa chỉ đủ để định vị), giá, thời điểm, đặc trưng bảng hiện có; nếu có, mã tài sản để khử trùng lặp.
- **Nguồn ngoài:** OSM (miễn phí, đã có quy trình tải và tính 53 cột cho Đà Nẵng); ảnh Sentinel-2 (miễn phí); ảnh độ phân giải cao chỉ dùng nội bộ nếu công ty có.
- **Thời gian ước tính:** bước 1–3 khoảng 3–5 ngày làm việc khi dữ liệu đã sạch, vì mã của đề tài dùng lại được (khung đánh giá, tính OSM, phân rã sai số, bootstrap, Shapley). Bước 4 thêm 3–5 ngày, phần lâu nhất là tính đặc trưng từ mạng đường và kiểm bằng nhãn tay. Đây là ước tính, chưa kiểm trên dữ liệu thật.

## 7. Giả định và giới hạn

- Giả định chính: phần sai số trong đơn vị có một phần đáng kể là **vị trí vi mô**. Đề tài mới có bằng chứng mô tả, chưa chứng minh. Bằng chứng hiện có: khối vị trí vi mô tự khai giải thích 17–22% phương sai trong đơn vị còn lại; tin định vị kém sai nhiều hơn; phép kiểm "người bán rao lệch giá" ra âm tính. Giới hạn: lớp vị trí là tự khai và phân loại chưa đạt ngưỡng; nhà mặt tiền thường cao tầng hơn, hay kinh doanh hơn, nên trên Nhà mức chênh lẫn giá trị công trình (trên Đất sạch hơn).
- Phép đo độ phân giải chỉ đo được bậc phường → đơn vị. Không có gì bảo đảm bậc đơn vị → từng căn cũng có lợi tương tự.
- Kết luận về OSM và ảnh trên dữ liệu tin rao có thể không mang sang dữ liệu giao dịch, vì mục tiêu khác (giá rao có thể lệch theo thói quen rao).
- Các ngưỡng (0,005; ±0,002 cho phép giả) là quy ước thực hành của đề tài, không phải ngưỡng thống kê chuẩn.

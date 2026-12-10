# Thiết kế thế hệ 2: dữ liệu không gian thay được bao nhiêu dữ liệu giá, và khi nào nên tin mô hình

Ngày 14/11/2026. **Trạng thái: hướng A và B đã được duyệt làm trọng tâm (14/11/2026), kèm các sửa đổi của người duyệt; bản này đã cập nhật theo các sửa đổi đó.** Chưa chạy A/B, chưa đụng tập kiểm tra cuối. Phép đo rẻ ở mục 4 chạy trước; A/B chỉ chạy sau khi kết quả phép đo rẻ được duyệt.

**Cập nhật 15/11/2026** (sau phép đo rẻ và hai vòng phản biện; chi tiết ở mục 6 và `decision_log.md` mục 15/11/2026): B chạy trước A; B2 bỏ; DINOv3 hoãn đến khi B xong; thêm hướng C (phần sai số trong đơn vị: sàn nhiễu và vị trí vi mô). Việc code làm theo các đặc tả ở `docs/w2/specs/`; chỗ nào đặc tả khác tài liệu này thì theo đặc tả.

**Thay đổi so với bản đề xuất** (chi tiết ở từng mục; quyết định ghi ở `decision_log.md` mục 14/11/2026 và `PROTOCOL.md` mục 7):
- Chỉ dùng lần chia s42; bỏ mọi điều kiện "cùng dấu ở 4/5 seed hoặc lần chia"; giữ luật "hai mức liền nhau" ở A.
- A: thêm biên tương đương ±0,005 R² cho câu "ảnh thay được tọa độ"; thêm kiểm độ nhạy bằng cấu hình nhỏ ở chế độ thưa; thêm đúng một đường ảnh thứ hai (DINOv3 bản vệ tinh).
- B: khoảng không đối xứng; loại mọi đầu vào tính từ giá; mô tả cách cắm giá giao dịch khi giá giao dịch lệch hệ thống so với giá rao.
- Nhánh ảnh không dừng hẳn: đúng một lượt DINOv3, khai báo trước (mục 3.6).
- Tên bộ dữ liệu công khai ghi bình thường.

Mọi con số dưới đây lấy từ file kết quả đã có và có ghi nguồn. Chỗ nào là ước lượng thô hoặc phỏng đoán của tôi đều ghi rõ "ước" hoặc "đoán". Các ô `[X]` là số chưa có, sẽ điền sau khi chạy.

Đã đọc: `PROTOCOL.md`, `docs/STATE.md`, `docs/CONTEXT.md`, `results/w2/bang_chung_tuan2.md`, báo cáo tuần 2, `decision_log.md` (giai đoạn 3–4), `results_summary.md` mục X, `src/lib/features.py`, `src/w2/p1_unit_xy.py`, và các bảng `p1_ladder_r2.csv`, `p1_v6_ket_qua.csv`, `p1_loi_theo_nhom.csv`, `p1_ladder_phu.csv`, `log_p1_v6.txt`, `log_p1_groups_folds.txt`.

---

## 0. Tóm tắt

- **Điểm nghẽn.** Câu hỏi "thêm X thì R² tăng bao nhiêu" đã chạm trần. Mọi đặc trưng cấp đơn vị (OSM, ảnh, ảnh mặt đường) cùng tranh nhau một phần sai số mà tôi ước chỉ khoảng 0,05 R². Câu hỏi đó cũng đang được đo ở đúng hoàn cảnh mà dữ liệu không gian ít giá trị nhất: dữ liệu giá dày đặc.
- **Đổi câu hỏi.** Từ "dữ liệu không gian thêm bao nhiêu" sang hai câu:
  - **A. Dữ liệu không gian thay được bao nhiêu dữ liệu giá, và ở đâu?** Đo đóng góp của tọa độ, OSM, ảnh theo lượng dữ liệu giá và theo khoảng cách tới dữ liệu giá gần nhất.
  - **B. Khi nào nên tin giá mô hình đoán?** Khoảng dự đoán có kiểm chứng cho từng tin, và kiểm tra xem dữ liệu không gian có báo trước được chỗ mô hình sai hay không.
- **Hai phần mở rộng có cổng** (chỉ làm nếu phép đo rẻ ở mục 4 cho phép, và tối đa một trong hai): A2, hình thái công trình trích từ ảnh độ phân giải cao; B2, dùng các tin đăng lại có đổi giá để kiểm chứng mô hình mà không cần giá giao dịch.
- **Nhánh ảnh:** không thử thêm bộ mã hóa ngoài đúng một lượt DINOv3 bản vệ tinh đã khai báo trước (mục 3.6). Lý do hạn chế ở mục 2, hướng 11.
- **Chi phí:** A và B không tải dữ liệu mới; khoảng 1,5–2 giờ máy; dưới 100 MB ổ cứng. Riêng lượt DINOv3 cần tải trọng số khoảng 1,2 GB (ổ C còn khoảng 1,5 GB), phải hỏi trước khi tải.
- **Đã quyết (14/11/2026):** 5 điểm ở mục 3.5.

---

## 1. Chẩn đoán

### 1.1 Điểm nghẽn thật

**(1) Trần của mọi đặc trưng cấp đơn vị thấp, và đã bị chia ba.**

Cách ước: so v6 ở hai kịch bản (`p1_v6_ket_qua.csv`).

| Kịch bản | Mô hình biết gì về đơn vị cần đoán | R² v6 | MdAPE |
|---|---|---:|---:|
| Đơn vị chưa thấy (chính, s42) | Chỉ vị trí, OSM, đặc điểm tin | 0,8410 | 13,4% |
| Ngẫu nhiên | Thêm giá của các tin khác trên chính đoạn đường đó | 0,8890 | 10,1% |

Biết giá thật của các tin cùng đoạn đường là thông tin cấp đơn vị mạnh nhất có thể có. Nó chỉ thêm 0,048. Từ đó, ngân sách sai số của v6 (ước thô):

| Phần của 0,159 chưa giải thích | Ước | Ai giải quyết được |
|---|---:|---|
| Khác biệt giữa các đơn vị mà mô hình chưa bắt được | tối đa khoảng 0,048 (30%) | OSM, ảnh, ảnh mặt đường, mọi đặc trưng cấp đơn vị |
| Khác biệt giữa các tin trên cùng đoạn đường, cộng nhiễu của giá rao | khoảng 0,111 (70%) | Chỉ đặc điểm từng tin hoặc vị trí chính xác hơn đoạn đường |
| Trong đó: lỗi nhập giá của 0,2% số tin | tối đa khoảng 0,02 | Lọc lỗi (PROTOCOL 5: bỏ các tin này thì R² lên 0,862) |

Hai lưu ý về ước lượng này: đơn vị ít tin có mức giá trung bình nhiễu, và kịch bản ngẫu nhiên có thể còn tin đăng lại viết lại mô tả. Vì vậy con số 30% phải đo lại cho chính xác (mục 4).

Hệ quả: nội dung OSM (+0,012) đã lấy khoảng một phần năm phần còn lấy được ở thời điểm v3 (0,8784 − 0,8232 = 0,055). Một bộ mã hóa ảnh khác trên cùng ảnh 10 m không đổi được trần này.

**(2) Kết quả đang được đo ở một điểm duy nhất của một đường cong.**

Bảng 14 của báo cáo tuần 2 đã chứa phát hiện lớn nhất, nhưng đang được trình bày như một phép kiểm độ ổn định:

| Mức tăng R² | Ngẫu nhiên | Tin tương lai | Đơn vị chưa thấy | Phường chưa thấy |
|---|---:|---:|---:|---:|
| Tọa độ (v3 − v2) | +0,0045 | +0,0017 | +0,032 | +0,372 [+0,111; +0,601] |
| Nội dung OSM (v4 − v3) | +0,0048 | +0,0024 | +0,0124 | +0,075 [+0,023; +0,146] |

Giá trị của tọa độ chênh nhau hơn 80 lần, của OSM hơn 15 lần, tùy việc dữ liệu giá gần nhất nằm cách bao xa. Như vậy "tọa độ +0,032, OSM +0,012" không phải hằng số của dữ liệu không gian. Đó là đặc điểm của một thị trường có hơn 43.000 tin rao trên khoảng 3.000 đoạn đường.

**(3) Vì sao điều này quyết định yêu cầu "cắm giá giao dịch vào là chạy".**

Dữ liệu giao dịch thật khác tin rao ở hai điểm, và cả hai đều đẩy bài toán ra khỏi điểm đang đo:
- Ít hơn nhiều, nên khoảng cách tới giao dịch gần nhất lớn hơn nhiều so với tới tin rao gần nhất.
- Thường có địa chỉ hoặc thửa đất, nên vị trí chính xác hơn đoạn đường.

Kết luận hiện tại ("OSM thêm ít, ảnh không thêm gì") là kết luận ở chế độ dữ liệu dày và vị trí thô. Nó chưa nói gì về chế độ mà dữ liệu giao dịch sẽ rơi vào.

### 1.2 Chỗ tôi không tin, hoặc thấy đang được đọc quá hẹp

| # | Kết luận hiện tại | Vấn đề | Cách kiểm |
|---|---|---|---|
| a | "Ảnh Sentinel-2 không thêm gì" | Chỉ đúng khi ảnh đứng sau tọa độ và OSM. Ở lần chạy cũ (dữ liệu trước PROTOCOL, `STATE.md` 4.1), kịch bản phường chưa thấy: mốc 0,259; thêm tọa độ 0,707; thêm ảnh (không có tọa độ) 0,734; thêm OSM 0,778. Ảnh 10 m mang lượng thông tin vị trí ngang tọa độ. Câu đúng hơn: "ảnh 10 m là một cách khác để biết vị trí, và không thêm gì ngoài vị trí" | Hướng A, bộ đặc trưng "bảng + ảnh, không tọa độ" |
| b | "Sai số không tạo cụm không gian" (Moran's I = 0,010) | Chỉ số tính trên sai số trung bình của đơn vị có từ 5 tin; trung bình của 5 tin còn nhiều nhiễu, kéo chỉ số về 0. Và mới kiểm chiều của sai số, chưa kiểm độ lớn. Độ lớn rõ ràng khác nhau theo nơi: MdAPE Cẩm Lệ 10,1%, Hòa Vang 20,5% | Hướng B |
| c | "Nội dung OSM +0,012" | Có thể là cận dưới. 15,1% số tin chỉ có tọa độ trung bình phường; đường dài chỉ có một tâm. Đặc trưng không gian gắn sai chỗ thì đóng góp bị kéo xuống | Mục 4, lát cắt theo độ dài đơn vị |
| d | R² là thước đo chính | 0,2% số tin lỗi nhập làm R² lệch khoảng 0,02, lớn hơn toàn bộ phần OSM. Phép so theo cặp không bị ảnh hưởng, nhưng các câu kiểu "giảm 7% phần chưa giải thích" thì có | Báo thêm mức giảm sai số bình phương và MdAPE ở mọi phép so mới |
| e | "Thêm riêng từng nhóm OSM không nhóm nào có ích, cả 53 cột thì có" | Chưa giải thích được. Nhóm công trình gần bằng 0, nhưng lớp công trình OSM ở Đà Nẵng thiếu nặng, nên kết quả này không nói gì về hình thái công trình thật | Phần mở rộng A2 |
| f | Đặc trưng từ mô tả (+0,065) lớn hơn tọa độ và OSM cộng lại (+0,044) | Đòn bẩy lớn nhất về độ chính xác nằm ở cấp tin, không ở cấp không gian. Điều này khớp với ngân sách sai số ở 1.1. Nên nói thẳng với mentor, dù không phải trọng tâm đề tài | Chỉ nêu trong báo cáo |

---

## 2. Các hướng và tự phản biện

Mỗi hướng: ý tưởng, lập luận, phản biện (rủi ro, rò rỉ nhãn, kỳ vọng thực tế, người đọc có thấy giá trị không), kết luận.

**Hướng 1. Đường cong quy đổi giữa dữ liệu không gian và dữ liệu giá.**
- Ý tưởng: cố ý làm dữ liệu giá thưa dần, và đẩy dữ liệu giá gần nhất ra xa dần; ở mỗi mức đo lại đóng góp của tọa độ, OSM, ảnh.
- Lập luận: Bảng 14 đã cho thấy hiệu ứng tồn tại. Kết quả đổi thành ngôn ngữ ra quyết định: "có OSM thì cần ít hơn bao nhiêu dữ liệu giá", "ở khu cách dữ liệu giá bao xa thì OSM bắt đầu đáng tiền".
- Phản biện: chiều của kết quả dễ đoán (thưa hơn thì không gian có ích hơn), nên người đọc có thể thấy hiển nhiên. Phần không hiển nhiên là độ lớn, điểm chuyển, và khả năng ảnh không có giá trị ở mọi mức. Cũng có thể đường cong hình chữ U ngược: quá ít dữ liệu giá thì mô hình không học nổi quan hệ OSM–giá. Không có rò rỉ mới, vì chỉ bỏ bớt dữ liệu học. Rủi ro chính là khu vườn nhiều lối rẽ (nhiều mức, nhiều bộ đặc trưng); xử lý bằng khai báo trước toàn bộ lưới.
- Kết luận: **chọn, làm xương sống (A).**

**Hướng 2. Lớp tin cậy: khoảng dự đoán và quyết định "tự định giá hay chuyển người thẩm định".**
- Ý tưởng: mỗi tin có một khoảng giá kèm mức tin cậy được kiểm chứng trên đơn vị chưa thấy; đo xem dữ liệu không gian có giúp đoán độ lớn sai số không.
- Lập luận: mô hình định giá tự động chỉ dùng được khi biết lúc nào không nên tin nó. Sai số hiện khác nhau rõ theo nhóm (shophouse 23,1%, tin chỉ biết phường 17,7%, tin đăng lại từ 11 lần 10,3%), nên có cơ sở để đoán được. Đây là trục thứ hai để đo đóng góp của dữ liệu không gian, hiện chưa có phép đo nào.
- Phản biện: rủi ro rò rỉ cao nếu dùng sai số trên chính dữ liệu đã học (khoảng sẽ quá hẹp); phải dùng sai số từ fold trong. Lỗi nhập giá làm méo mô hình sai số. Có thể dữ liệu không gian không giúp gì thêm ngoài mật độ dữ liệu giá; khi đó vẫn còn sản phẩm là khoảng dự đoán. Cần thêm chỉ số mới, tức phải bổ sung PROTOCOL.
- Kết luận: **chọn (B).**

**Hướng 3. Tin đăng lại có đổi giá làm phép kiểm chứng không cần giá giao dịch.**
- Ý tưởng: bước khử trùng lặp bỏ 49.153 bản đăng lại. Một phần là cùng tài sản được rao lại với giá khác. Hỏi: tin rao cao hơn giá mô hình đoán có hay phải hạ giá về sau không, và giá mới có tiến về phía giá đoán không?
- Lập luận: đây là cách duy nhất với dữ liệu hiện có để chạm vào giới hạn "giá rao không phải giá giao dịch". Nếu đúng, mô hình mang thông tin về giá thị trường chứ không chỉ lặp lại giá rao.
- Phản biện: hồi quy về trung bình tạo hiệu ứng giả (giá đầu có nhiễu thì giá sau tự lùi lại); phải so với một ước lượng ngây thơ (trung vị phường). Chỉ quan sát được tài sản được nối thành nhóm; không biết tin biến mất vì bán được hay rút. Số tài sản đổi giá chưa đếm trên dữ liệu mới: rà soát 11/11 đếm được 1.141 nhóm cùng tiêu đề, diện tích, đơn vị mà khác giá trên dữ liệu cũ (`bao_cao_ra_soat_1111.txt`); số trong các nhóm trùng theo quy tắc A chưa biết. Lệch trọng tâm "dữ liệu không gian".
- Kết luận: **phần mở rộng có cổng (B2).**

**Hướng 4. Hình thái công trình từ sản phẩm thị giác máy tính độ phân giải cao.**
- Ý tưởng: thay vì tự chạy mạng trên ảnh 10 m, dùng lớp đường viền công trình mà mô hình học sâu đã trích sẵn từ ảnh dưới 1 m, phát hành với giấy phép mở. Tính cho mỗi đơn vị: mật độ xây dựng, cỡ công trình trung vị, độ đều của lô.
- Lập luận: đây là cách hợp pháp và rẻ để dùng thông tin của ảnh độ phân giải cao. Nó trả lời đúng chỗ hổng ở 1.2(e).
- Phản biện: vẫn là đặc trưng cấp đơn vị, vẫn dưới trần 0,05. Đoán của tôi: ở mật độ đầy đủ không qua nổi điều kiện (c) của luật 2.2 (+0,005). Cần tải dữ liệu mới trong khi ổ cứng còn khoảng 1,5 GB. Phải kiểm độ phủ ở Đà Nẵng và năm chụp ảnh.
- Kết luận: **phần mở rộng có cổng (A2)**, đánh giá trên cả đường cong của A chứ không chỉ ở một điểm.

**Hướng 5. Ảnh mặt đường nguồn mở (tương ứng Street View của nghiên cứu gốc).**
- Lập luận: đúng thang mà phần sai số giữa các đơn vị còn lại có vẻ nằm (đặc điểm riêng của từng con đường).
- Phản biện: độ phủ ở Đà Nẵng chưa biết; hàng chục nghìn ảnh không vừa ổ cứng nếu không xử lý kiểu tải–trích–xóa; riêng dựng đường ống đã mất khoảng 2 tuần; trần 0,05; nghiên cứu gốc thu lợi từ ảnh khi mô hình so sánh không có tọa độ. Đoán: dưới +0,01.
- Kết luận: **không chọn.** Chỉ xét lại nếu mục 4 cho thấy phần giữa các đơn vị trên 30% và A2 có tín hiệu.

**Hướng 6. Sentinel-2 theo thời gian: phát hiện vùng mới đô thị hóa.**
- Lập luận: phát hiện thay đổi là việc ảnh 10 m làm tốt, và là thứ tọa độ lẫn OSM không có.
- Phản biện: chỉ có 10 tháng giá, không kiểm chứng được dự báo tăng giá; với mức giá hiện tại thì nhiều khả năng lại bằng 0; tốn thêm một đợt tải ảnh.
- Kết luận: **không chọn**, ghi vào hướng mở khi có chuỗi giá dài hơn.

**Hướng 7. Chuyển mô hình sang vùng chưa có giá (vùng giáp ranh vừa sáp nhập, hoặc thành phố khác).**
- Lập luận: đây là phép thử triệt để nhất. Ở thành phố mới, tọa độ và mức giá khu vực vô nghĩa; chỉ nội dung OSM và ảnh mang sang được.
- Phản biện: phải dựng lại toàn bộ khâu vị trí cho vùng mới (ranh giới phường, khớp tên đường, OSM). Đó chính là loại việc kỹ thuật dữ liệu mentor bảo đừng dồn công.
- Kết luận: **không chọn trong 4 tuần.** Trục "khoảng cách tới dữ liệu giá" của A, kể cả kịch bản "quận chưa thấy", là bản thay thế rẻ ngay trong Đà Nẵng.

**Hướng 8. Đối chiếu với bảng giá đất nhà nước theo đoạn đường.**
- Lập luận: giá trị thực tiễn rất cao ở Việt Nam (thẩm định thế chấp, thuế, bồi thường): bản đồ tỉ số giá thị trường trên giá bảng theo từng đường, và so hệ số vị trí kiệt/hẻm của bảng với mức giảm giá mà mô hình đo được.
- Phản biện: bảng thường là PDF, có thể là bản quét; khớp "đoạn từ… đến…" tốn công; văn bản pháp luật theo tôi hiểu không thuộc diện bảo hộ quyền tác giả, nhưng phải kiểm lại. Lệch khỏi câu hỏi "dữ liệu không gian đóng góp gì".
- Kết luận: **để sau.** Đáng làm nếu tìm được bản dạng bảng tính trong vòng 2 giờ.

**Hướng 9. Nhúng văn bản mô tả bằng mô hình ngôn ngữ.**
- Lập luận: theo ngân sách sai số, đây có lẽ là cách tăng R² nhiều nhất.
- Phản biện: mô tả thường ghi luôn giá ("giá 5 tỷ 2"), nên rò rỉ nhãn trực tiếp nếu không che số; lệch trọng tâm mentor nêu.
- Kết luận: **không chọn.**

**Hướng 10. Định vị dưới mức đoạn đường từ mô tả (tên đường cắt, địa danh).**
- Lập luận: mở khóa phần 70% sai số nằm trong đơn vị cho dữ liệu không gian.
- Phản biện: rà soát đã thử tìm tên đường trong mô tả, đọc 20 ca chỉ 5 đúng (PROTOCOL 1.1, bước 4). Rủi ro cao, nặng kỹ thuật dữ liệu.
- Kết luận: **không chọn.** Dữ liệu giao dịch có địa chỉ sẽ giải quyết việc này tốt hơn.

**Hướng 11. Thêm bộ mã hóa hoặc tinh chỉnh bộ mã hóa trên Sentinel-2 (kế hoạch hiện tại của tuần 3).**
- Phản biện: cùng ảnh, cùng trần. Lần chạy thử đã so hai bộ mã hóa và hai cỡ cửa sổ, mọi khoảng tin cậy đều chứa 0. Tinh chỉnh bộ mã hóa theo giá với khoảng 2.500 đơn vị là học quá khớp, và là đường rò rỉ nếu không lồng fold. Mỗi lần thử thêm làm tăng tổng số phép thử phải khai theo PROTOCOL 2.4.
- Kết luận ban đầu: đề nghị dừng. **Quyết định của người duyệt (14/11/2026): không dừng hẳn.** Chạy đúng một lượt DINOv3 bản vệ tinh, khai báo trước, làm đường ảnh thứ hai trên các trục của A (mục 3.6). Không tinh chỉnh bộ mã hóa, không thử biến thể khác.

---

## 3. Thiết kế chi tiết

Quy ước chung cho A và B:
- Chỉ dùng phần CV (43.187 tin). Không đọc, không dự đoán tập kiểm tra cuối cho đến lần chấm duy nhất ở tuần 6.
- Chỉ dùng lần chia s42 (`PROTOCOL.md` 7.1). Khoảng tin cậy 95% lấy từ bootstrap 1.000 lần theo nhóm đơn vị.
- v6 vẫn là mô hình cuối. A và B là phép thử mô tả và năng lực mới; không thứ nào thay đổi v6.
- Khai báo đầy đủ vào `decision_log.md` và commit trước khi chạy (PROTOCOL 2.4, 4.1). Mỗi lượt chạy ghi một dòng `registry.csv`.
- Dùng lại hạ tầng có sẵn: `p1_model_lib.Data.run_gbm(cols, col, params, drop_train=…)`, `eval_lib.location_features_p1`, `bootstrap_p1`, `record_registry`, danh sách cột trong `features.py`.
- Nhãn hình bằng tiếng Việt dễ hiểu, không dùng tên biến.

### 3.1 Hướng A: đường cong quy đổi

**Câu hỏi.** Ở mỗi mức khan hiếm dữ liệu giá, tọa độ, nội dung OSM và ảnh thêm được bao nhiêu? Mỗi nguồn tương đương bao nhiêu lần dữ liệu giá?

**Đầu vào.** Toàn bộ đã có: `df_scope_p1`, `folds_p1`, `tab_features_p1`, `unit_xy_p1`, `listing_osm_features_p1`, `sat/listing_sat_p1`. Không tải gì.

**Bảy bộ đặc trưng** (tên trên hình ở trong ngoặc):

| Bộ | Cột | Vai trò |
|---|---|---|
| S0 | V2 ("đặc điểm tin + mức giá khu vực") | Nền |
| S1 | V3 ("+ tọa độ") | Biết vị trí |
| S2 | V4 ("+ nội dung OSM") | |
| S3 | V5 = V4 + 55 cột ảnh ("+ ảnh vệ tinh, bộ mã hóa SSL4EO") | Đường ảnh thứ nhất |
| S4 | V2 + 55 cột ảnh ("ảnh thay cho tọa độ, SSL4EO") | Kiểm 1.2(a): ảnh có thay được tọa độ không |
| S3d | V4 + 23 chỉ số + 32 thành phần DINOv3 ("+ ảnh vệ tinh, bộ mã hóa DINOv3") | Đường ảnh thứ hai (mục 3.6) |
| S4d | V2 + 23 chỉ số + 32 thành phần DINOv3 ("ảnh thay cho tọa độ, DINOv3") | Như S4, đường ảnh thứ hai |

S3d và S4d chỉ khác S3 và S4 ở 32 cột của bộ mã hóa; 23 chỉ số phổ và địa hình giữ nguyên.

**Tham số.**
- Chính: cấu hình của thang v1–v5 (400 cây, 31 lá, mỗi lá ít nhất 30 tin; `decision_log.md` giai đoạn 3 mục 7). Lý do: ở mức 100% đường cong phải ra đúng số của thang đã công bố, dùng làm phép kiểm (assert khớp OOF trong registry).
- Kiểm độ nhạy 1, tham số v6 (2.000 cây, 63 lá): S1 và S2, mọi mức của trục 1 (một seed rút, 42) và 4 cỡ ô của trục 2.
- Kiểm độ nhạy 2, **cấu hình nhỏ cho chế độ thưa** (`num_leaves` 7, `min_child_samples` 50; các tham số khác như cấu hình chính): S0, S1, S2, S3, S3d ở p ≤ 10%, cùng các seed rút như lượt chính. Lý do: ở 1% chỉ còn khoảng 345 tin học mỗi fold; cây 31 lá có thể học quá khớp, khi đó mức tăng của một nhóm đặc trưng lẫn với việc mô hình thiếu dữ liệu. Nếu dấu hoặc cỡ của mức tăng đổi giữa cấu hình chính và cấu hình nhỏ thì kết luận ở các mức đó ghi "phụ thuộc cấu hình", không dùng làm bằng chứng.

**Trục 1, dữ liệu giá thưa đều** (mô phỏng: ít giao dịch rải khắp thành phố).
- Kịch bản chính, lần chia s42. Fold kiểm tra giữ nguyên.
- Trong phần học của mỗi fold, giữ lại p% số **nhóm tài sản**, p ∈ {100, 50, 25, 10, 5, 2, 1}. Ở 1% còn khoảng 345 tin học mỗi fold.
- Seed rút mẫu: **ba seed (42, 43, 44) ở p ≤ 5%; một seed (42) ở p ≥ 10%.** Ở mức thưa, kết quả phụ thuộc nhiều vào việc rút trúng tin nào, nên cần lặp; ở mức dày thì không.
- Cách rút: với mỗi seed, xáo một lần toàn bộ nhóm tài sản; mức p giữ các nhóm đứng đầu danh sách. Như vậy tập 1% nằm trong tập 2%, và cứ thế, nên đường cong ít nhiễu.
- Mức giá khu vực tính lại trên phần học đã rút (tham số `drop_train` đã làm đúng việc này).
- Không lặp trên s43–s46.

**Trục 2, khoảng trống liền khối** (mô phỏng: khu vực mới, dữ liệu giá gần nhất ở xa).
- Chia fold theo ô lưới vuông cạnh b ∈ {0,5; 1; 2; 4} km trên hệ UTM 49N; **một gốc lưới** (lệch ngẫu nhiên, seed 42).
- Mỗi nhóm đơn vị thuộc ô chứa tâm của nó. Các ô được xáo rồi xếp lần lượt vào fold đang ít tin nhất (cùng luật với PROTOCOL 1.9). Nhóm đơn vị và nhóm tài sản vẫn nằm gọn trong một fold (assert).
- Lưu vào file mới `results/w2/folds_p1_khoi.parquet`. **Không tạo lại, không sửa `folds_p1.parquet`.**
- Thêm một kịch bản mô tả "quận chưa thấy" (7 fold, mỗi quận một fold). Chỉ có 7 cụm nên không tính khoảng tin cậy, chỉ in số từng quận.
- Kịch bản "phường chưa thấy" đã có trong `folds_p1.parquet`: S0–S3 lấy từ sổ kết quả; S4, S3d, S4d chạy thêm (3 lượt).
- Với mỗi cách chia, đo **khoảng cách trung vị từ một đơn vị kiểm tra tới đơn vị gần nhất có trong tập học**. Đây là trục ngang của hình, nên kịch bản chính, các cỡ ô, phường chưa thấy và quận chưa thấy nằm trên cùng một thang.

**Chỉ số.**
- R² và MdAPE như PROTOCOL 1.10. Mức tăng so theo cặp giữa hai bộ liền nhau tại cùng mức, cùng seed.
- Khoảng tin cậy 95%: bootstrap 1.000 lần theo nhóm đơn vị (s42, seed 42). Ở p ≤ 5%, chỉ số tính riêng cho từng seed rút rồi lấy trung bình ba seed (không trung bình dự đoán, vì như vậy là gộp mô hình và làm R² cao giả); mỗi lần lấy mẫu lại của bootstrap dùng chung cho cả ba seed. In kèm giá trị nhỏ nhất và lớn nhất qua ba seed.
- **Tỉ giá quy đổi** của một nguồn tại mức n: gọi a là bộ không có nguồn đó, b là bộ có. Tìm n' sao cho R² của a ở n' tin học bằng R² của b ở n tin học (nội suy tuyến tính theo log n trên đường cong của a). Tỉ giá = n'/n. Nếu a dùng hết 100% vẫn không đạt thì ghi "lớn hơn N/n".
- Hiệu của hiệu: mức tăng của OSM ở mức thưa trừ mức tăng ở 100%, kèm khoảng tin cậy bootstrap.

**Cách đọc, đặt trước khi chạy.**
- "Giá trị của OSM phụ thuộc lượng dữ liệu giá" được coi là có bằng chứng khi hiệu của hiệu có khoảng tin cậy không chứa 0 ở ít nhất hai mức liền nhau.
- "Ảnh có giá trị ở chế độ thưa" cần S3 − S2 (hoặc S3d − S2 với đường ảnh thứ hai) có khoảng tin cậy nằm trên 0 ở ít nhất hai mức liền nhau. Một mức đơn lẻ không tính, vì có 11 mức.
- **"Ảnh thay được tọa độ": phép kiểm tương đương với biên đặt trước ±0,005 R².** Xét khoảng tin cậy 95% của S4 − S1 (và S4d − S1) ở từng điểm của trục 2 và ở kịch bản chính:

  | Khoảng tin cậy của S4 − S1 | Ghi |
  |---|---|
  | Nằm trọn trong [−0,005; +0,005] | "tương đương" |
  | Nằm trọn dưới −0,005 | "ảnh kém tọa độ" |
  | Nằm trọn trên +0,005 | "ảnh hơn tọa độ" |
  | Các trường hợp còn lại | "chưa xác định" |

  Khoảng tin cậy chứa 0 mà rộng hơn biên **không** được đọc là tương đương. Ở kịch bản phường chưa thấy khoảng tin cậy rất rộng, nên nhiều khả năng ghi "chưa xác định"; điều này báo đúng như vậy.

**Đầu ra.**
- Hình A1: trục ngang là số tin học (thang log), trục đứng là R²; các đường S0–S3 và S3d; khung phụ là MdAPE.
- Hình A2: trục ngang là khoảng cách trung vị tới dữ liệu giá gần nhất (km, thang log); trục đứng là mức tăng R² của tọa độ, OSM, ảnh.
- Bảng A3: tỉ giá quy đổi của tọa độ, OSM, ảnh ở từng mức.

**Tiêu chí dừng sớm.** Sau trục 1 trên s42 (khoảng 30 phút máy):
- Nếu mức tăng của OSM ở p = 5% nhỏ hơn hai lần mức ở 100% **và** tỉ giá ở 100% dưới 1,3: đường cong phẳng. Vẫn chạy trục 2 (rẻ), nhưng không làm A2, và A chỉ còn là một mục ngắn trong báo cáo.
- Nếu ở p = 100% không tái lập được số của thang: dừng, tìm lỗi.

**Dự đoán của tôi, ghi trước để đối chiếu (đoán, chưa đo).** Mức tăng của OSM lớn dần khi thưa hoặc xa, có thể giảm lại ở 1–2%. Ảnh xấp xỉ 0 ở mọi mức khi đã có tọa độ. Ảnh thay được phần lớn tọa độ ở trục 2.

**Rò rỉ.** Không có đường rò mới: chỉ bớt dữ liệu học; PCA của ảnh không dùng giá. Rủi ro là chọn mức đẹp sau khi xem; đã chặn bằng lưới khai báo trước và luật "hai mức liền nhau".

**Chi phí: 201 lượt chạy** (mỗi lượt 5 fold; riêng quận chưa thấy 7 fold). Bản đề xuất là khoảng 360.

| Phần | Cách đếm | Số lượt |
|---|---|---:|
| Trục 1, cấu hình chính | 7 bộ × (1 lượt ở 100% + 3 mức 50, 25, 10% × 1 seed + 3 mức 5, 2, 1% × 3 seed) = 7 × 13 | 91 |
| Trục 2, cấu hình chính | 7 bộ × (4 cỡ ô × 1 gốc lưới + quận chưa thấy) = 35; cộng phường chưa thấy cho S4, S3d, S4d = 3 | 38 |
| Độ nhạy 1, tham số v6 | 2 bộ × (7 mức của trục 1 + 4 cỡ ô) | 22 |
| Độ nhạy 2, cấu hình nhỏ, p ≤ 10% | 5 bộ × (1 mức 10% × 1 seed + 3 mức × 3 seed) = 5 × 10 | 50 |
| **Tổng** | | **201** |

Một lượt cấu hình chính ở 100% mất khoảng 8–23 giây (`log_p1_v6.txt`), ít hơn khi thưa; một lượt tham số v6 ở 100% khoảng 2 phút. Ước 1–1,5 giờ máy. Lưu dự đoán gộp theo bộ đặc trưng, kiểu số thực 32 bit: ước dưới 40 MB. Chưa tính lượt trích đặc trưng DINOv3 (mục 3.6).

**Khi có dữ liệu giao dịch thật.**
- Chạy lại nguyên phương pháp với giao dịch làm biến mục tiêu; không cần sửa gì ngoài bảng đầu vào.
- Mật độ giao dịch thật xác định ngay điểm đứng trên đường cong, tức trả lời được "với lượng giao dịch đang có, OSM đáng giá bao nhiêu".
- Tỉ giá quy đổi thành phép tính chi phí: thu thêm giao dịch hay đầu tư thêm nguồn không gian.
- Hình A2 chỉ ra khu vực nào cần mua hoặc thu thập giao dịch trước.

### 3.2 Hướng B: lớp tin cậy

**Câu hỏi.** (1) Có đưa ra được cho mỗi tin một khoảng giá mà tỉ lệ chứa giá thật đúng như cam kết, kể cả ở đơn vị chưa thấy không? (2) Dữ liệu không gian có giúp biết trước chỗ nào mô hình sai nhiều không?

**Thuật ngữ.**
- *Khoảng dự đoán 90%:* khoảng giá mà giá thật rơi vào ở khoảng 90% số trường hợp.
- *Độ phủ:* tỉ lệ thực tế giá thật nằm trong khoảng.
- *Hiệu chuẩn kiểu conformal:* lấy độ rộng khoảng từ phân vị của sai số đo trên dữ liệu mà mô hình chưa thấy, thay vì từ giả định về phân phối.
- *Điểm Winkler:* điểm cho một khoảng dự đoán, bằng độ rộng cộng mức phạt khi giá thật nằm ngoài; thấp hơn là tốt hơn.

**Đầu vào.** Như A, cộng các cờ chất lượng không tính từ giá (bảng dưới) và số lần đăng theo mô tả.

**Phương pháp** (mọi tính toán trên thang ln; sai số có dấu r = ln giá thật − ln giá đoán). Với mỗi fold ngoài k của kịch bản chính:
1. *Sai số sạch trên phần học.* Phần học gồm 4 fold. Lần lượt để ra 1 fold, học v6 trên 3 fold còn lại, dự đoán fold để ra. Mỗi tin học có một sai số r từ mô hình chưa thấy đơn vị của nó. Mức giá khu vực tính lại trong từng lượt.
2. *Mô hình độ lớn sai số.* LightGBM nhỏ (300 cây, 15 lá) dự đoán |r| từ nhóm đặc trưng Z. |r| được chặn ở phân vị 99% của phần học, để vài tin lỗi nhập không chi phối. Dự đoán của nó, ký hiệu s, là "độ khó" của tin.
3. *Hiệu chuẩn, riêng từng phía.* Tính điểm có dấu r/s cho mọi tin học, trong đó s của mỗi tin lấy từ mô hình độ lớn không học trên fold trong của tin đó. Với mức cam kết 1 − α (80% hoặc 90%), lấy **hai phân vị riêng**: q_dưới ở mức α/2 và q_trên ở mức 1 − α/2 của r/s, có hiệu chỉnh mẫu hữu hạn (thứ hạng ⌈(n + 1)(1 − α/2)⌉ cho phía trên, đối xứng cho phía dưới).
4. *Áp cho fold k.* Khoảng của tin kiểm tra = [giá đoán + q_dưới × s; giá đoán + q_trên × s] trên thang ln, với giá đoán của v6 học trên 4 fold. Đổi về thang giá thành khoảng theo tỉ lệ.

Vì sao hiệu chuẩn riêng từng phía: sai số của giá rao không đối xứng (tin lỗi nhập, tin rao "ảo" lệch về một phía), và khi cắm giá giao dịch thì toàn bộ phân phối sai số còn lệch hẳn về một phía (xem cuối mục). Khoảng đối xứng ± q × s khi đó sai độ phủ ở từng phía dù độ phủ chung vẫn đúng. Báo thêm độ phủ riêng từng phía (kỳ vọng mỗi phía α/2).

**Năm biến thể của Z**, mỗi biến thể thêm đúng một nhóm:

| Biến thể | Z | Câu hỏi |
|---|---|---|
| U0 | Không có (s = 1, độ rộng như nhau cho mọi tin; hai phân vị vẫn riêng) | Mốc |
| U1 | Đặc điểm tin: loại hình, ln diện tích, giá đoán, số ô trống, số lần đăng theo mô tả, cờ chất lượng không tính từ giá (bảng dưới) | Sai số có đoán được không |
| U2 | U1 + hình học của dữ liệu giá, tính chỉ từ phần học: số tin trong 300 m và 1 km, khoảng cách tới đơn vị có giá gần nhất, số tin của phường, độ phân tán giá trong 1 km, tin chỉ biết phường, độ dài đơn vị | Thiếu dữ liệu giá ở gần có làm sai nhiều hơn không |
| U3 | U2 + 53 cột OSM | Nội dung OSM có báo trước chỗ sai không |
| U4 | U3 + 55 cột ảnh | Ảnh có báo trước chỗ sai không |

**Từng đầu vào của Z và nguồn tính** (quy tắc: không đầu vào nào được tính từ giá hoặc giá/m² của chính tin đó):

| Đầu vào | Nguồn tính | Phụ thuộc giá của chính tin? | Dùng |
|---|---|---|---|
| Loại hình, ln diện tích | Cột gốc | Không | Có |
| Giá đoán của v6 | Dự đoán của mô hình giá; với tin học là dự đoán từ fold trong | Không (là hàm của đặc trưng) | Có |
| Số ô trống | Đếm ô trống trong mặt tiền, độ rộng đường, số tầng, phòng ngủ, phòng tắm, hướng | Không | Có |
| `nhieu_so_m2` | Mô tả có từ 2 con số m² (≥ 10) lệch nhau trên 2% (`p1_build_scope.py`) | Không | Có |
| `nghi_duong_rong` | Độ rộng đường ≥ 20 m mà mô tả có kiệt/hẻm/ngõ (`p1_tab_features.py`) | Không | Có |
| `mat_tien_goc_sau_lt3` | Cột gốc mặt tiền làm chiều sâu = diện tích / mặt tiền < 3 m (`p1_tab_features.py`) | Không (dùng diện tích, vốn đã là đầu vào của mô hình giá) | Có |
| Số lần đăng theo mô tả | Số tin gốc trong nhóm trùng có **cùng mô tả chuẩn hóa** với tin được giữ (vế thứ nhất của quy tắc A; khóa không chứa giá) | Không | Có |
| `gia_m2_bien` | Giá/m² trong [0,5; 1) hoặc (1.000; 1.500] triệu | **Có** | **Loại** |
| Số lần đăng theo quy tắc A đầy đủ (`n_nhom`) | Vế thứ hai của quy tắc A dùng khóa (đường, phường, giá, diện tích) | **Có** (khóa chứa giá) | **Loại**; thay bằng dòng "theo mô tả" ở trên |
| "Giá trong mô tả lệch cột giá" | Chưa dựng (đề xuất X8) | **Có** | **Loại**; không dựng cho B |
| "Nhiều lô", "tin dự án" | Chưa dựng | Không | Không dùng ở B (chưa có; không dựng thêm để giữ phạm vi) |

Các đặc trưng "hình học của dữ liệu giá" ở U2 dùng giá của **tin khác** trong phần học (ví dụ độ phân tán giá trong 1 km), không dùng giá của chính tin đó; cách chặn rò rỉ ở cuối mục.

**Chỉ số (mới, phụ; không thay R² và MdAPE).**
- Độ phủ ở mức 80% và 90%: chung, riêng từng phía, theo loại hình, quận, mức vị trí. In nhóm lệch nhiều nhất.
- Độ rộng trung vị của khoảng, tính bằng ± % giá.
- Điểm Winkler trung bình. Đây là chỉ số để so hai biến thể theo cặp, bootstrap theo nhóm đơn vị.
- Đường "tự định giá": xếp tin theo s tăng dần; MdAPE của 25%, 50%, 75%, 100% số tin dễ nhất.
- Tương quan hạng (Spearman) giữa s và |sai số|.

**Luật đặt trước.**
- Một biến thể "có ích" so với biến thể trước khi mức giảm điểm Winkler ở mức 90% có khoảng tin cậy 95% không chứa 0 ở s42. Mức 80% chỉ báo cáo.
- Khoảng dự đoán "đạt" khi độ phủ chung ở s42 lệch không quá 3 điểm % so với cam kết, ở cả hai mức 80% và 90%. Lệch theo nhóm và theo từng phía chỉ báo cáo, không là điều kiện.
- **Biến thể được chọn** (để vẽ bản đồ, lập bảng hạng tin cậy và chấm trên tập kiểm tra cuối): đi lần lượt U0 → U1 → U2 → U3 → U4, dừng ở bước đầu tiên không "có ích"; biến thể được chọn là biến thể ngay trước bước đó.

**Đầu ra.**
- Hình B1: độ phủ thực tế so với cam kết, chung và theo nhóm.
- Hình B2: đường tự định giá (MdAPE theo tỉ lệ tin được tự định giá), năm biến thể.
- Hình B3: bản đồ độ khó trung bình theo đơn vị.
- Bảng B4: ba hạng tin cậy (dễ, vừa, khó), mỗi hạng có số tin, MdAPE, độ rộng khoảng 90%.
- Phụ: đọc tay 30 tin có giá rao nằm ngoài khoảng 99% để đo tỉ lệ lỗi nhập, luật đặt trước như các lần đọc tay trước. Chỉ gắn cờ, không xóa tin.

**Tiêu chí dừng sớm.** Sau U0–U2 trên s42 (dưới 1 giờ máy):
- Độ phủ của U0 lệch quá 5 điểm %: phương pháp hiệu chuẩn có lỗi; dừng và sửa trước.
- Spearman của U2 dưới 0,15: sai số gần như không đoán được. Báo khoảng rộng cố định; U3 và U4 mỗi cái chạy đúng một lần để ghi kết quả âm.

**Rò rỉ, và cách chặn.**
- Sai số trên dữ liệu đã học: chặn bằng bước 1 (fold trong theo nhóm đơn vị).
- Đặc trưng hình học của dữ liệu giá: tin kiểm tra chỉ đếm tin của phần học; tin học chỉ đếm tin của 3 fold đã dùng để đoán nó, và không đếm đơn vị của chính nó.
- Mô hình fold trong học trên 3/5 dữ liệu, nên sai số hơi lớn hơn thực tế; khoảng sẽ hơi rộng (thận trọng). Ghi vào giới hạn.
- Cờ chất lượng là đầu vào của mô hình sai số, không phải của mô hình giá (`PROTOCOL.md` 7.6). Mọi đầu vào tính từ giá của chính tin đã loại (bảng ở trên); code có assert danh sách cột của Z không chứa các cột bị loại.

**Chi phí.** Chỉ s42: 20 lượt học v6 (5 fold ngoài × 4 fold trong), mỗi lượt khoảng 20 giây, tổng khoảng 7 phút. Dự đoán của v6 cho fold ngoài lấy từ OOF đã lưu (assert khớp). Mô hình độ lớn sai số: 5 biến thể × 5 fold ngoài × 5 lần học nhỏ = 125 lần, vài phút. Tổng dưới 30 phút máy, dưới 20 MB.

**Khi có dữ liệu giao dịch thật.**
- Bước 3 là chỗ cắm: thay sai số so với giá rao bằng sai số so với giá giao dịch. Mô hình giá vẫn học trên tin rao (nhiều), khoảng được hiệu chuẩn trên giao dịch (ít).
- **Giá giao dịch lệch hệ thống so với giá rao** (thường thấp hơn, vì có thương lượng). Khi đó sai số r_gd = ln giá giao dịch − ln giá đoán có trung vị khác 0. Cách cắm, theo thứ tự cần thêm dữ liệu:
  1. *Dịch chung.* Ước độ lệch δ = trung vị của r_gd trên tập giao dịch hiệu chuẩn. Đây chính là khoảng cách rao–bán. Khoảng mới = [giá đoán + δ + q_dưới × s; giá đoán + δ + q_trên × s], với hai phân vị tính lại trên (r_gd − δ)/s. Vì hai phía đã hiệu chuẩn riêng, bước này tương đương lấy thẳng hai phân vị của r_gd/s; tách δ ra để báo được khoảng cách rao–bán và để điểm giữa của khoảng là giá giao dịch kỳ vọng chứ không phải giá rao.
  2. *Dịch theo nhóm.* Nếu khoảng cách rao–bán khác nhau theo loại hình hoặc quận, ước δ riêng cho nhóm có từ 100 giao dịch trở lên; nhóm ít hơn dùng δ chung. Ngưỡng 100 là đề xuất: sai số chuẩn của một trung vị từ 100 quan sát vào khoảng 1/8 độ lệch chuẩn của r_gd.
  3. *Độ khó có còn đúng không.* Mô hình độ khó s học trên giá rao. Phải kiểm tương quan hạng giữa s và |r_gd − δ| trên giao dịch; nếu thấp hơn hẳn so với trên giá rao thì học lại bước 2 trên giao dịch khi đủ dữ liệu, còn trước đó dùng khoảng rộng cố định.
- Điều không làm được nếu chỉ có giá giao dịch: phân biệt "người rao hét cao" với "mô hình đoán cao". Cả hai gộp trong δ.
- Số giao dịch cần cho hiệu chuẩn nhỏ: độ phủ 90% ước từ n giao dịch dao động khoảng √(0,9 × 0,1 / n), tức khoảng 2 điểm % với n = 200 và 1,3 điểm % với n = 500 (xấp xỉ). Mỗi phía hiệu chuẩn riêng nên phân vị ở từng đuôi nhiễu hơn; với n dưới khoảng 200 nên dùng mức 80%.
- Bản đồ độ khó chỉ ra nơi nên thu giao dịch trước, bổ sung cho hình A2.

### 3.3 Phần mở rộng có cổng (tối đa một, làm ở tuần 5)

**A2. Hình thái công trình từ lớp đường viền công trình mở.**
- Cổng: phần sai số giữa các đơn vị của v6 từ 30% trở lên (mục 4), và đường cong của A không phẳng.
- Đầu vào: lớp đường viền công trình mở toàn cầu, trích bằng học sâu từ ảnh dưới 1 m. Ba ứng viên: Google Open Buildings v3, Microsoft Global ML Building Footprints, Overture Maps (lớp buildings). Giấy phép theo trí nhớ của tôi lần lượt là CC BY 4.0 hoặc ODbL, ODbL, và hỗn hợp ODbL/CDLA; **chưa kiểm lại trên trang nguồn**, phải kiểm trước khi tải. Cũng phải kiểm: độ phủ ở Đà Nẵng, năm ảnh, dung lượng khung Đà Nẵng (ước vài chục đến vài trăm MB, phải đo; ổ cứng còn khoảng 1,5 GB).
- Đặc trưng, khai báo trước, khoảng 10 cột cho mỗi đơn vị, trong vùng đệm 50 m và 250 m quanh đoạn đường: số công trình, tỉ lệ diện tích phủ, diện tích công trình trung vị và phân vị 90%, độ lệch chuẩn của diện tích, tỉ lệ công trình trên 500 m².
- Đánh giá: một lượt theo PROTOCOL 2.4 so với v6 (đủ hai điều kiện (a) và (c) của luật ở `PROTOCOL.md` 7.2, vì là dữ liệu mới), cộng một lượt trên hai trục của A.
- Dừng: không qua luật ở mật độ đầy đủ **và** không có tín hiệu ở chế độ thưa thì ghi kết quả âm; không thử biến thể khác.

**B2. Tin đăng lại có đổi giá.**
- Cổng: đếm được ít nhất 1.000 tài sản thuộc phần CV có từ hai mức giá, cách nhau ít nhất 14 ngày. Dưới 500 thì bỏ.
- Đầu vào: `dup_groups_p1.parquet`, `groups_p1.parquet` (liên kết loại iii), giá và ngày đăng từ `data/raw/danang_raw.parquet`. Loại mọi nhóm có tin thuộc đơn vị của tập kiểm tra cuối.
- Phương pháp: với mỗi tài sản, lấy giá rao đầu P1 và giá rao cuối P2. Giá đoán lấy từ dự đoán ngoài fold của v6 cho tin được giữ, cùng khoảng của B. Hai phép đo:
  - tỉ lệ tài sản hạ giá, theo 5 nhóm vị trí của P1 so với giá đoán;
  - hồi quy ln(P2/P1) theo (giá đoán − ln P1), kiểm soát loại hình, tháng, số ngày giữa hai lần đăng.
- Đối chứng: thay giá đoán của v6 bằng trung vị giá/m² của phường. Hồi quy về trung bình tạo hệ số dương ở cả hai; kết quả chỉ có nghĩa nếu v6 cho hệ số và độ khớp cao hơn đối chứng (so theo cặp, bootstrap theo nhóm đơn vị).
- Loại trước các thay đổi quá 50% (nghi sửa lỗi nhập); báo thêm kết quả khi không loại.
- Giới hạn phải ghi: chỉ thấy tài sản được nối thành nhóm; không biết tin biến mất vì bán hay rút; đây là bằng chứng về hướng điều chỉnh của người bán, không phải giá giao dịch.

### 3.4 Lịch 4 tuần và chi phí

| Tuần | Việc | Máy | Ổ cứng |
|---|---|---|---|
| 3 | Phép đo rẻ (mục 4). Sau khi được duyệt: hướng A trọn vẹn, kể cả lượt DINOv3 nếu được phép tải. Gán nhãn tay 50 tin (việc nợ, làm song song) | A: 1–1,5 giờ; DINOv3: ước 0,5–1 giờ | A: < 40 MB; DINOv3: khoảng 1,2 GB trọng số + 55 MB vector |
| 4 | Hướng B trọn vẹn, bản đồ độ khó | < 30 phút | < 20 MB |
| 5 | Một phần mở rộng (A2 hoặc B2) nếu qua cổng. Nếu không: làm kỹ A và B, đọc tay các mẫu kiểm | < 1 giờ | A2: phải đo trước khi tải |
| 6 | Chấm tập kiểm tra cuối một lần, theo danh sách đã ghi ở `decision_log.md` mục 14/11/2026. Viết báo cáo | < 30 phút | — |

**Tổng số lượt chạy dự kiến** (sau các sửa đổi 14/11/2026):

| Phần | Số lượt |
|---|---:|
| A (bảng ở 3.1) | 201 lượt 5 fold |
| B | 20 lần học v6 + 125 lần học mô hình độ lớn sai số |
| DINOv3 | 1 lượt trích đặc trưng (không học theo giá) |
| Phép đo rẻ (mục 4) | 0 lượt học |
| A2, B2 (có cổng, tối đa một) | A2: 1 lượt so với v6 + 1 lượt trên trục của A; B2: 0 lượt học |

**Tổng số phép thử phải khai trong báo cáo (PROTOCOL 2.4): 11 phép đọc chính thức, cộng tối đa 1 của phần mở rộng.**

| Nhóm | Phép đọc đặt trước | Số |
|---|---|---:|
| A | Một họ 201 lượt, khai báo một lần. Năm phép đọc: (1) đóng góp của OSM phụ thuộc lượng dữ liệu giá; (2) ảnh SSL4EO có giá trị ở chế độ thưa; (3) ảnh DINOv3 có giá trị ở chế độ thưa; (4) ảnh SSL4EO tương đương tọa độ; (5) ảnh DINOv3 tương đương tọa độ | 5 |
| A | DINOv3 ở mật độ đầy đủ: S3d − S2 ở p = 100% (tương ứng phép v5 − v4 của tuần 2). Mô tả; không dùng để đổi mô hình cuối | 1 |
| B | Bốn phép so điểm Winkler: U1 − U0, U2 − U1, U3 − U2, U4 − U3 | 4 |
| B | Độ phủ "đạt" hay không ở s42 | 1 |
| A2 hoặc B2 | Một phép so với v6 (A2), hoặc một phép so với đối chứng (B2) | tối đa 1 |

Các phép thử của tuần 2 (thang v0–v6, 40 cấu hình tinh chỉnh, phép thử mô tả) đã khai ở báo cáo tuần 2 và không tính lại ở đây. Phép đo rẻ ở mục 4 có bảng luật riêng (6 dòng), dùng để định hướng chứ không phải phép thử về mô hình.

### 3.5 Các điểm đã quyết (14/11/2026)

Năm đề nghị dưới đây đã được người duyệt trả lời; kết quả ghi sau từng điểm. Phần bổ sung PROTOCOL nằm ở `PROTOCOL.md` mục 7.

- Điểm 1: **đồng ý** (`PROTOCOL.md` 7.3).
- Điểm 2: **đồng ý** (7.4).
- Điểm 3: **đồng ý, với điều kiện** danh sách mục chấm được ghi và commit trước khi chạy A/B (7.5). Danh sách: `decision_log.md` mục 14/11/2026.
- Điểm 4: **đồng ý, có sửa**: chỉ dùng cờ không tính từ giá hoặc giá/m² (7.6; bảng ở mục 3.2).
- Điểm 5: **không dừng hẳn**: thêm đúng một lượt DINOv3 bản vệ tinh (mục 3.6).

Nguyên văn đề nghị ban đầu:

Ba điểm đầu là đề nghị bổ sung PROTOCOL. Cả ba không đổi số dòng, biến mục tiêu, fold đã lưu hay cách tính R² và MdAPE, nên tôi đề nghị ghi thành mục bổ sung (như mục 2.4 đã thêm ngày 12/11), không nâng lên bản 2. Tôi không tự sửa.

1. **Thêm kịch bản mô tả** "thưa dần", "khối không gian", "quận chưa thấy" vào 1.9, lưu ở file fold riêng. Lý do: kịch bản chính chỉ đo một điểm của đường cong; các kịch bản mới không dùng để giữ hay bỏ thành phần nào.
2. **Thêm chỉ số phụ** cho khoảng dự đoán vào 1.10: độ phủ, độ rộng, điểm Winkler, MdAPE theo hạng tin cậy. Lý do: R² và MdAPE không đo được việc mô hình có biết lúc nào mình sai.
3. **Mở rộng 1.8:** trong lần chấm duy nhất tập kiểm tra cuối, ngoài v1, v3, v6, chấm thêm các mục đã đóng băng và ghi trước: khoảng dự đoán của một biến thể B đã chọn; và S1, S2 của A ở p ∈ {100, 10, 1}, học trên phần CV, kiểm trên tập kiểm tra cuối. Lý do: vẫn là một lần mở, cấu hình cố định trước, và đây là cách duy nhất để A và B có con số trung thực. Nếu bạn không đồng ý, A và B chỉ báo trên phần CV và ghi rõ điều đó.
4. **Cho phép cờ chất lượng làm đầu vào của mô hình sai số** (không phải mô hình giá) ở B.
5. **Dừng nhánh thử thêm bộ mã hóa ảnh Sentinel-2**, và ghi lý do vào `decision_log.md`.

### 3.6 Đường ảnh thứ hai: DINOv3 bản vệ tinh (đúng một lượt, khai báo trước)

**Mục đích.** Kiểm xem kết luận "ảnh 10 m không thêm gì ngoài vị trí" có phụ thuộc bộ mã hóa không, bằng một bộ mã hóa mạnh hơn nhiều so với ResNet50 của SSL4EO. Kết quả chỉ để mô tả trên các trục của A; không dùng để đổi mô hình cuối.

**Mô hình.** `facebook/dinov3-vitl16-pretrain-sat493m` trên Hugging Face: ViT-L, ô 16 điểm ảnh, khoảng 0,3 tỉ tham số, vector 1.024 chiều; huấn luyện trước trên 493 triệu ảnh vệ tinh RGB độ phân giải 0,6 m.

**Giấy phép** (đã đọc trang nguồn ngày 14/11/2026; ghi ở `decision_log.md`):
- Giấy phép riêng "DINOv3 License" (bản 14/08/2025), không phải giấy phép nguồn mở chuẩn. Cho phép dùng, sao chép, sửa, không thu phí.
- Điều kiện liên quan tới dự án: phải ghi nhận việc dùng DINOv3 trong mọi công bố nghiên cứu; nếu phân phối lại trọng số thì kèm bản giấy phép và dòng "Built with DINOv3". Dự án chỉ tính vector trên máy, không phân phối lại trọng số; báo cáo phải có dòng ghi nhận.
- Cấm dùng cho mục đích quân sự, hạt nhân, gián điệp, vũ khí; phải tuân thủ quy định kiểm soát thương mại. Không liên quan tới dự án.
- **Kho có cổng:** muốn tải phải đăng nhập Hugging Face và đồng ý chia sẻ thông tin tài khoản với bên phát hành. Đây là thao tác của chính người dùng trên tài khoản của mình; tôi không làm thay.

**Dung lượng và thời gian.** Trọng số ước khoảng 1,2 GB (0,3 tỉ tham số × 4 byte; trang nguồn không ghi dung lượng file). Ổ C còn khoảng 1,5 GB, nên phải dọn chỗ trước và **hỏi người dùng trước khi tải**. Vector 1.024 chiều cho khoảng 6.300 điểm lấy mẫu: ước 26 MB, cộng bảng đặc trưng khoảng 5 MB. Chạy trên CPU ước 30–60 phút (chưa đo).

**Cách tính, giữ giống đường ảnh thứ nhất ở mọi chỗ có thể.**
- Ảnh: cùng ảnh tổng hợp Sentinel-2 năm 2025 (`s2_median_2025.tif`), ba kênh đỏ, lục, lam.
- Cửa sổ: 224 × 224 điểm ảnh = 2,24 km quanh mỗi điểm lấy mẫu của đơn vị, như SSL4EO.
- Chuẩn hóa đầu vào: kéo giãn từng kênh theo phân vị 1–99% về [0; 1] (như biến thể ImageNet đã dùng), rồi trừ trung bình và chia độ lệch chuẩn theo cấu hình tiền xử lý đi kèm mô hình (đọc từ file cấu hình của mô hình khi viết code, không gõ tay từ trí nhớ).
- Vector: đầu ra của token lớp (CLS). PCA 32 chiều, whiten, seed 42, khớp trên toàn bộ điểm lấy mẫu (không dùng giá). Gộp theo đơn vị bằng trung bình.
- Không tinh chỉnh bộ mã hóa. Không thử cỡ cửa sổ, lớp đầu ra hay số chiều khác.

**Giới hạn phải ghi trước.** Mô hình học trên ảnh 0,6 m; ảnh đưa vào là 10 m, thô hơn khoảng 17 lần. Một cửa sổ 224 điểm ảnh của ta phủ 2,24 km, còn lúc huấn luyện phủ khoảng 134 m. Vì vậy kết quả âm ở đây **không** nói gì về DINOv3 trên ảnh độ phân giải cao; nó chỉ nói về ảnh 10 m.

**Hai hình kiểm tra vector (làm trước khi đưa vào mô hình giá).**
- *Láng giềng gần nhất:* 6 đơn vị mẫu × 5 láng giềng gần nhất theo khoảng cách cosin của vector đơn vị (32 chiều), ảnh RGB đặt cạnh nhau. Cách chọn đặt trước: rút ngẫu nhiên (seed 42) 6 đơn vị thuộc phần CV có từ 10 tin, mỗi đơn vị một quận khác nhau; láng giềng chỉ lấy trong các đơn vị phần CV nằm cách xa hơn 2,24 km, để hai cửa sổ không chồng lên nhau (nếu không, láng giềng gần nhất luôn là con đường bên cạnh). Làm cùng hình cho SSL4EO trên cùng 6 đơn vị để so.
- *Tương quan với chỉ số phổ:* tương quan hạng giữa 8 thành phần chính đầu và các chỉ số phổ đã có (cây xanh NDVI, xây dựng NDBI, nước MNDWI, độ sáng, độ cao, độ dốc), ở cấp điểm lấy mẫu. Cho biết vector mã hóa thứ gì ngoài những chỉ số đơn giản.

**Cách đọc.** Như S3 và S4 ở mục 3.1: "có giá trị ở chế độ thưa" cần hai mức liền nhau; "tương đương tọa độ" theo biên ±0,005. Ở mật độ đầy đủ, S3d − S2 báo kèm khoảng tin cậy và đối chiếu với luật ở `PROTOCOL.md` 7.2, nhưng chỉ để mô tả.

---

## 4. Phép đo rẻ làm trước

**Phân rã sai số của v6 thành phần giữa các đơn vị và phần trong đơn vị, kèm hai lát cắt.** Không học mô hình nào; chỉ đọc dự đoán ngoài fold đã lưu của v3, v4, v6 (s42) và `unit_xy_p1.parquet`. Ước nửa buổi viết code, chạy dưới 1 phút.

1. **Tỉ lệ sai số nằm giữa các đơn vị.** Trên sai số ln của v6, kịch bản chính: phân rã phương sai một nhân tố theo đơn vị, có hiệu chỉnh cho đơn vị ít tin (như cách đã làm ở phân rã phương sai tuần 1). Tính hai lần: mọi tin, và bỏ các tin lệch quá 5 lần.
2. **Lát cắt theo mật độ dữ liệu giá.** Chia tin kiểm tra thành ba nhóm theo số tin học nằm trong 500 m quanh tâm đơn vị (tính trong fold). Đo mức giảm sai số bình phương của v4 so với v3 ở từng nhóm, bootstrap theo nhóm đơn vị.
3. **Lát cắt theo độ dài đơn vị.** Như trên, chia theo `chieu_dai_don_vi_m`, kèm nhóm tin chỉ biết phường.
4. **Đếm** số tài sản phần CV có từ hai mức giá (cổng của B2).

**Định nghĩa chính xác, ghi trước khi chạy** (script `src/w2/g2_do_re.py`; ghi cả ở `decision_log.md`):
- *Phép 1.* Sai số r = ln giá thật − ln giá đoán, từ dự đoán ngoài fold đã lưu của v6 ở s42. Đơn vị = đường × phường (`unit_cv`). Tỉ lệ giữa các đơn vị = (tổng bình phương giữa các đơn vị − (số đơn vị − 1) × phương sai trong đơn vị) / tổng bình phương toàn phần. **Con số dùng cho bảng luật là bản tính trên mọi tin** (thước đo của PROTOCOL không lọc theo sai số); bản bỏ tin lệch quá 5 lần là phép kiểm độ nhạy. Kèm khoảng tin cậy bootstrap theo nhóm đơn vị, và cùng phép tính cho v3, v4 để đối chiếu.
- *Phép 2.* Chỉ xét tin có tọa độ mức đường × phường (43.716 trên 51.511 tin của `df_scope_p1`); tin chỉ biết phường báo riêng thành nhóm thứ tư, vì tọa độ của chúng là tâm phường nên đếm "trong 500 m" vô nghĩa. Mật độ của một tin kiểm tra = số tin thuộc phần học của fold đó, có tọa độ mức đường × phường, nằm trong 500 m quanh tọa độ đơn vị của nó. Ba nhóm chia theo hai điểm phân vị 1/3 và 2/3 của mật độ. Mức giảm sai số = trung bình bình phương sai số của v3 trừ của v4 (cấu hình thang, s42). "Từ 2 lần trở lên" tính trên mức giảm tuyệt đối; khoảng tin cậy là của hiệu (nhóm thưa nhất − nhóm dày nhất).
- *Phép 3.* Cũng chỉ trên tin có tọa độ mức đường × phường; ba nhóm theo độ dài đơn vị. "OSM giúp nhiều hơn ở đơn vị ngắn" khi hiệu (nhóm ngắn nhất − nhóm dài nhất) có khoảng tin cậy nằm trên 0. In kèm bảng chéo mật độ × độ dài, vì đường ngắn thường nằm ở khu dày tin nên hai lát cắt có thể lẫn vào nhau.
- *Phép 4.* Tài sản = nhóm tài sản có mọi tin được giữ thuộc phần CV. Thành viên = mọi tin gốc trong các nhóm trùng của những tin đó. Xếp theo ngày đăng; P1 là giá tin đầu, P2 là giá tin cuối. Tài sản được đếm khi |ln(P2/P1)| > 0,005 và hai tin cách nhau ít nhất 14 ngày. Báo thêm: số còn lại sau khi bỏ thay đổi quá 50%, và số tài sản có từ hai mức giá bất kể khoảng cách ngày. Không đọc tin nào của tập kiểm tra cuối.

**Luật quyết định, đặt trước:**

| Kết quả | Quyết định |
|---|---|
| Phần giữa các đơn vị dưới 15% | Bỏ A2 và mọi nguồn ảnh mới. Trần của đặc trưng cấp đơn vị dưới khoảng 0,025 R² |
| 15–30% | A2 chỉ làm nếu A cho thấy đường cong không phẳng |
| Trên 30% | A2 đáng làm ở tuần 5 |
| Mức giảm sai số của OSM ở nhóm thưa nhất từ 2 lần nhóm dày nhất trở lên, khoảng tin cậy của hiệu không chứa 0 | A là kết quả chính của báo cáo |
| Không khác nhau giữa ba nhóm | Vẫn chạy A (rẻ) nhưng hạ kỳ vọng; B thành kết quả chính |
| OSM giúp nhiều hơn ở đơn vị ngắn (vị trí chính xác) so với đơn vị dài | Có bằng chứng cho 1.2(c): đóng góp hiện tại là cận dưới, sẽ tăng khi có địa chỉ chính xác |

Ước thô của tôi từ số đã có (mục 1.1) là phần giữa các đơn vị khoảng 30%, tức nằm ngay ngưỡng. Vì vậy phải đo chính xác rồi mới quyết.

**Kết quả đo (14/11/2026; chi tiết ở `results_summary.md` mục Y, nhật ký `results/w2/log_g2_do_re.txt`):**

| Dòng luật | Kết quả đo | Quyết định theo luật |
|---|---|---|
| Phần giữa các đơn vị 15–30% | 22,6% [19,1; 26,1] (bỏ tin lệch quá 5 lần: 27,1%) | A2 chỉ làm nếu A cho thấy đường cong không phẳng |
| Không khác nhau giữa ba nhóm mật độ | Mức giảm của OSM: thưa nhất 0,0083, dày nhất 0,0065; tỉ số 1,28; hiệu +0,0018 [−0,0039; +0,0082] | Vẫn chạy A nhưng hạ kỳ vọng; B thành kết quả chính |
| OSM giúp nhiều hơn ở đơn vị ngắn | Hiệu (ngắn nhất − dài nhất) −0,0027 [−0,0081; +0,0028] | Không đạt |
| Cổng B2 (mục 3.3): từ 1.000 tài sản | 773 | Không qua cổng |

Ước thô 30% ở mục 1.1 là cao: con số đo được là 22,6%, nên trần của đặc trưng cấp đơn vị vào khoảng 0,036 R² (22,6% của 0,159) chứ không phải 0,048. Các bảng ở mục 1.1 giữ nguyên như lúc đề xuất để đối chiếu.

---

## 5. Người đọc sẽ thấy gì

**Nếu thành công.** Một biểu đồ và một bản đồ. Biểu đồ: có OSM, mô hình chỉ cần `[X]`% số tin để đạt cùng sai số; ở nơi cách dữ liệu giá gần nhất trên `[Y]` km, OSM giảm sai số trung vị từ `[a]`% xuống `[b]`%; ảnh 10 m không thêm gì ở mọi mức. Bản đồ: mô hình tự định giá được `[Z]`% số tin với sai số trung vị `[c]`%, khoảng dự đoán 90% đúng như cam kết; phần còn lại chuyển người thẩm định.

**Nếu thất bại.** Đóng góp của OSM không đổi theo lượng dữ liệu giá, và dữ liệu không gian không báo trước được chỗ mô hình sai. Kết luận khi đó: OSM có giá trị nhỏ nhưng ổn định, khoảng dự đoán dùng độ rộng cố định, và nên đầu tư vào dữ liệu giá thay vì nguồn không gian mới.

---

## 6. Cập nhật 15/11/2026: hướng C và dàn ý báo cáo tuần 6

### 6.1 Vì sao thêm hướng C

Phép đo rẻ cho thấy 77% sai số bình phương của v6 nằm giữa các tin trên cùng một đoạn đường. A và B không nhắm vào phần này. Hướng C đọc phần đó như một bài toán **vị trí vi mô**: mặt tiền hay trong kiệt/hẻm, hẻm rộng bao nhiêu, vào sâu bao nhiêu. Đây vẫn là dữ liệu không gian, nhưng ở thang dưới con đường, và lấy được từ chính mô tả của tin.

| Phần | Nội dung | Đặc tả |
|---|---|---|
| C1 | Kẹp sàn nhiễu của giá rao giữa một cận dưới (tin đăng lại của cùng tài sản) và một cận trên (cặp sinh đôi khác tài sản trên cùng đường) | `docs/w2/specs/C_trong_don_vi.md` |
| C2 | Vị trí vi mô: phân loại từ mô tả, kiểm bằng đọc tay, ước lượng chênh giá hẻm so với mặt tiền trên cùng đoạn đường (hồi quy có hiệu ứng cố định đơn vị), và một lượt thử dự đoán so với v6 | Cùng file |
| C3 | Nhúng văn bản đã che mọi con số: đúng một lượt đo, sau C2 | Viết sau |

### 6.2 Thay đổi ở B

- Kết luận chính của B chuyển thành: khoảng dự đoán hiệu chuẩn kiểu thông thường (chia ngẫu nhiên) phủ thiếu ở đường chưa có dữ liệu giá. Thêm biến thể T0 để đo trực tiếp (`docs/w2/specs/B1_khoang_du_doan.md`).
- U3 (OSM) và U4 (ảnh) thành phần phụ, làm sau B1.
- Tách "tin đáng ngờ" với "tài sản khó" (hai điểm độ khó, kiểm trên tập sạch, đọc tay 60 tin): làm sau B1.

### 6.3 Trạng thái các phần khác

- A: đã duyệt, chạy sau B1; thành phần hỗ trợ trong báo cáo.
- B2 (tin đăng lại đổi giá): **bỏ**. 773 tài sản, dưới cổng 1.000.
- A2 (đường viền công trình): chờ kết quả A; trần của mọi đặc trưng cấp đơn vị là khoảng 0,036 R².
- DINOv3: hoãn đến khi B xong.

### 6.4 Dàn ý báo cáo tuần 6 (viết trước khi có số)

1. Câu hỏi, dữ liệu, cách đo.
2. Sai số nằm ở đâu (H1).
3. Khi nào tin được khoảng giá của mô hình (H2).
4. Vị trí dưới thang con đường (H3).
5. Dữ liệu không gian cấp đường đáng giá ở đâu (đường cong của A; OSM).
6. Ảnh vệ tinh: kết quả âm có cơ chế.
7. Cắm giá giao dịch: cái gì chạy lại nguyên vẹn, cái gì phải hiệu chuẩn lại.
8. Giới hạn.

| Hình | Câu kết luận nhắm tới | Xác suất tôi đoán |
|---|---|---|
| H1 | "77% sai số còn lại nằm giữa các tin trên cùng một đoạn đường; mọi dữ liệu không gian cấp đường chỉ còn tranh nhau 0,036 R²; nhiễu giá rao chiếm từ [L]% đến [U]% phần trong đường." | Phần đầu đã có số. Hai cận đủ gần để có ý nghĩa: 50% |
| H2 | "Khoảng 90% hiệu chuẩn kiểu thông thường chỉ phủ [p]% ở đường chưa có dữ liệu giá; hiệu chuẩn theo nhóm đường phủ đúng [q]%, đổi lại khoảng rộng hơn [w]%." | Phủ thiếu từ 3 điểm trở lên: 65%. Khung phụ "tự định giá" đạt ngưỡng: 60% |
| H3 | "Trên cùng một đoạn đường, hẻm rộng [w] m rẻ hơn mặt tiền [x]% (đất) và [y]% (nhà)." Hai vế tùy kết quả: "vào sâu [d] m rẻ thêm [z]%"; "khác nhau theo quận". | Chênh hẻm – mặt tiền rõ ở cả đất và nhà: 80%. Theo độ rộng: 60%. Theo quận: 40%. Theo độ sâu: 25% |

Các xác suất là phỏng đoán ghi trước để đối chiếu, không phải kết quả.

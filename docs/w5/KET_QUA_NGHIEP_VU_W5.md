# Kết quả nghiệp vụ tuần 5 — chung cư Hà Nội và TP. HCM (bản nháp 05/12/2026)

Nguồn số: `results/w5/c1d_ket_luan_kiem_chung.csv` (đợt 1), `results/w5/c2b_ket_luan_kiem_chung_sua_loi.csv` (đợt 2), `decision_log.md` điểm 431–440. Mọi con số là **giá rao/m²**, đo trên **phần kiểm chứng** (40% số khu dự án, 61.974 tin, 645 dự án, 536 khu), chạy đúng một lần sau khi đã chốt cách đo trên phần khám phá.

## 1. Cách đọc
- **So trong cùng dự án** (đặc điểm của căn: tầng, hướng, căn góc, diện tích, nội thất, sổ hồng, người đăng): hai căn cùng dự án, cùng tháng, cùng diện tích và số phòng ngủ thì căn có đặc điểm rao đắt hơn bao nhiêu %.
- **So giữa các dự án** (vị trí, chủ đầu tư, loại hình): dự án có đặc điểm đắt hơn bao nhiêu % so với dự án cùng quận, cùng khoảng cách tới trung tâm.
- **Kết luận** theo luật đặt trước: *xác nhận* (cùng chiều dự kiến, khoảng tin cậy 95% sau hiệu chỉnh nhiều phép thử không chứa 0); *ngược chiều*; *không đủ dữ liệu* (khoảng tin cậy quá rộng để nói có hay không). Hiệu chỉnh Holm riêng cho mỗi đợt (8 giả thuyết mỗi đợt).
- Giá rao không phải giá giao dịch. Đặc điểm đọc từ mô tả: tin không nhắc chưa chắc là không có, nên hiệu ứng đo được thường **nhỏ hơn thật**.

## 2. Vị trí chiếm phần lớn giá
Phần phương sai của ln(giá/m²) nằm **giữa các dự án** (gồm quận, phường): **Hà Nội 62,7%, TP. HCM 80,7%**. Phần **trong cùng dự án** (căn này so với căn kia): Hà Nội 37,3%, TP. HCM 19,3%.

## 3. Bảng hiệu ứng

| Nhóm | Giả thuyết | Đo được | Khoảng tin cậy sau hiệu chỉnh | Kết luận | Ghi chú |
|---|---|---|---|---|---|
| Vị trí dự án | Xa trung tâm rẻ dần (15 km đầu) | **−6,8% mỗi km** | [−8,5; −5,1] | xác nhận | mạnh gấp đôi ước đoán |
| | Ga metro trong 800 m | **+22%** | [+2; +44] | xác nhận | gần như chỉ do 16 dự án TP. HCM (+74%); Hà Nội ~0 — không dùng làm con số định giá |
| | Nơi khó chịu trong 500 m (nghĩa trang, bãi rác, khu công nghiệp) | −9,1% | [−16,4; +1,2] | không đủ dữ liệu | TP. HCM −24% (20 dự án) |
| | Trung tâm thương mại trong 1 km | +6,5% | [−2,7; +20,0] | không đủ dữ liệu | |
| | Mặt nước, công viên lớn trong 500 m | +4,4% | [−6,8; +14,4] | không đủ dữ liệu | |
| Chủ đầu tư, loại dự án | Dự án của chủ đầu tư V | **+43%** | [+22; +142] | xác nhận | 14 dự án V; Hà Nội (12 dự án) +26% [+14; +54]; TP. HCM chỉ 2 dự án |
| | Nhà ở xã hội | **−27%** | [−48; −6] | xác nhận | 12 dự án; Hà Nội −25% |
| | Chủ đầu tư lớn (không tính V) | +22% | [−37; +100] | không đủ dữ liệu | 66 dự án có bảng chủ đầu tư; đo trên mọi dự án (phụ): +21,5% [+7; +40] |
| | Khu đại đô thị (≥ 3 dự án) | +11% | [−10; +28] | không đủ dữ liệu | |
| | Tập thể cũ (phụ, so trong phường) | −16,7% | [−19,8; −10,5] | (phụ) | 97 phường, chủ yếu Hà Nội |
| Đặc điểm căn | Hướng ban công Tây, Tây Nam | **+1,9%** | [+0,5; +3,2] | **ngược chiều** | đắt hơn chứ không rẻ hơn, ở cả hai thành phố; không đổi khi kiểm soát view, căn góc |
| | Căn góc | **+1,2%** | [+0,1; +2,3] | xác nhận | TP. HCM +5,2%; Hà Nội ~0 |
| | Diện tích gấp đôi | **−3,2% giá/m²** | [−5,9; −0,4] | xác nhận | dốc ở căn < 60 m² (căn 30 m² ~+17%), phẳng từ 70 m² |
| | Tầng | +1,3% mỗi 10 tầng | [−0,8; +3,0] | không đủ dữ liệu | chỉ ~6% tin ghi tầng |
| | View mặt nước, công viên (phụ) | +4,6% | [+3,2; +5,9] | (phụ) | đọc bằng LLM, chỉ ở tin có từ khóa |
| | Chủ đầu tư rao so với bán lại | +1,3% | [−1,0; +3,8] | không đủ dữ liệu | |
| | Đã có sổ hồng | −1,6% | [−4,4; +1,8] | không đủ dữ liệu | |
| | Nội thất đầy đủ, cao cấp | −0,2% | [−1,1; +0,6] | không đủ dữ liệu | gần như chắc không lớn hơn ±1% |

## 4. Ý nghĩa nghiệp vụ
1. **Giá chung cư do dự án quyết định trước hết**: vị trí dự án (khoảng cách tới trung tâm), chủ đầu tư và loại dự án. Trong cùng dự án, khác biệt giữa các căn nhỏ.
2. **Các điểm môi giới hay nhấn mạnh trong tin rao** (nội thất, sổ hồng, "chủ đầu tư bán") gần như không làm giá rao khác đi khi đã so trong cùng dự án.
3. **Thương hiệu V có mức giá rao cao hơn rõ** so với dự án cùng quận, cùng khoảng cách tới trung tâm (Hà Nội khoảng +26%). Đây là so sánh giá rao, chưa tách được phần do tiện ích nội khu hay quy mô.
4. **Hướng Tây không bị hạ giá rao**, trái với quan niệm phổ biến.
5. **Căn nhỏ đắt hơn tính theo m²**, nhưng chỉ ở căn dưới khoảng 60 m².

## 5. Giới hạn
- Giá rao, không phải giá giao dịch; tin rao 06/2025–03/2026.
- Đặc điểm đọc từ mô tả bằng regex (độ đúng ≥ 0,9 trên 150 tin gán tay) hoặc LLM (DeepSeek flash, chỉ đọc tin có từ khóa tầng, căn góc). Nhãn chuẩn do một người gán theo bảng quy ước; kiểm chéo 14 tin với người thứ hai, 5 cột chính khớp hoàn toàn.
- Giả thuyết dựa vào ít dự án (metro TP. HCM 16, V 14, nhà ở xã hội 12) có khoảng tin cậy rộng.
- Đợt 2: lỗi cài đặt bootstrap ở phép so giữa dự án được sửa **sau khi** đã thấy kết quả bản khóa (`decision_log.md` điểm 439–440); ước lượng điểm và kết luận không đổi, chỉ đầu dưới khoảng tin cậy của V đổi từ 0 thành +22%.
- Bỏ khỏi phân tích: duplex/penthouse, tòa cũ (không nguồn đọc nào đủ độ đúng), chung cư mini, các phép mô tả theo thời gian.

## 6. Ước đoán so với kết quả
Ước đoán theo trực giác về **căn** (tầng, hướng, căn góc, nội thất, sổ hồng) đoán **cao** hoặc **sai dấu**; ước đoán về **vị trí và loại dự án** (khoảng cách, metro, V) đoán **thấp**. Bảng đầy đủ: `docs/w5/BUOC_A_TU_LIEU.md` mục 3.

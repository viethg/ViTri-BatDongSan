# Spec 7d (giá láng giềng) và phép đo tin chưa định vị tới đoạn đường (nhà đất Đà Nẵng)

**Bản 1, 25/11/2026.** Người dùng giao ngày 25/11/2026: ghi spec trước, chạy 26/11, xong trước tối 27/11. Khai báo ở decision_log điểm 328–330, commit trước khi chạy.

## 1. 7d, phép quyết định: v7 + giá láng giềng theo khoảng cách

**Câu hỏi:** mức giá của các đơn vị gần nhất về khoảng cách (không theo ranh hành chính) có thêm thông tin cho v7 không?

### Định nghĩa đặc trưng
Tính lại trong từng fold ngoài của `fold_don_vi_s42`, **chỉ từ tin học của fold**.

1. **Bảng đơn vị học:**
   - Lấy tin học có tọa độ cấp đơn vị (`xy_muc_phuong == 0`), gộp theo `unit_cv`.
   - Mỗi đơn vị có: tọa độ (x, y_utm, UTM 49N), tổng ln(giá/m²), số tin.
   - Tin chỉ biết phường không vào bảng, vì tọa độ của chúng là tâm phường.
2. **Với mỗi tin cần đặc trưng** (tin học và tin kiểm tra của fold):
   - Tìm **k = 10** đơn vị gần nhất trong bảng, theo khoảng cách đường thẳng từ tọa độ của tin (`x`, `y_utm`; tin chỉ biết phường dùng tâm phường).
   - **Loại mọi đơn vị thuộc cùng `nhom_don_vi` với tin.** Cách này chặt hơn "loại chính đơn vị". Với tin kiểm tra, cả nhóm vốn đã vắng khỏi phần học; loại cả nhóm cho tin học để tin học và tin kiểm tra được tính cùng một cách.
3. **Hai cột:**
   - `gia_lang_gieng_k10` = trung bình ln(giá/m²) của mọi tin học trong 10 đơn vị đó (tổng ln giá chia tổng số tin);
   - `kc_lang_gieng_k10_m` = khoảng cách trung bình tới 10 đơn vị đó (m), cho biết độ tin cậy.
4. **k = 10 cố định, ghi trước.** Không thử k khác, không chọn theo phần kiểm tra.
5. Không dùng y của tin đang được tính đặc trưng, và không dùng y của tin kiểm tra.

### Mô hình và phép so
- **7d** = cột v7 (`V6` + mức giá khu vực + 32 PCA văn bản) + 2 cột trên, `V6_PARAMS`, PCA trong fold như v7.
- So theo cặp với v7 (dự đoán ngoài fold đã lưu `w4_2b_D_txt`). Kịch bản chính s42; bootstrap 1.000 lần theo nhóm đơn vị, seed 42.
- **Quy tắc giữ (a):** KTC 95% của ΔR² nằm hẳn trên 0.
- **Báo kèm (mô tả):**
  - phân rã giữa/trong đơn vị (G*, như T11b), hiệu 7d − v7 có KTC theo cặp, như `w4_2b_phan_ra_hieu.py`;
  - các chỉ số sai số của AC13 (MAE, MdAE, MdAPE, MdPE, tỉ lệ < 10% / < 20%), hiệu theo cặp.
- **Kiểm:** đặc trưng không có NaN ở phần CV. In 3 tin ví dụ: tọa độ, 10 đơn vị láng giềng, khoảng cách.
- **Số phép thử: 42 → 43.**
- **Nếu được giữ:**
  - bậc cuối là **v8** = 7d, thêm vào danh sách chấm;
  - khi chấm tập khóa, bảng đơn vị lấy từ toàn phần CV, và tin tập khóa loại đơn vị cùng nhóm của chính nó.
- Script `src/w4/w4_7d_lang_gieng.py` → `results/w4/w4_7d.csv`, `w4_7d_phan_ra.csv`, `w4_7d_sai_so.csv`, `log_w4_7d.txt`; OOF `w4_7d_lang_gieng` cộng thêm dòng registry.
- **Chi phí:** viết code 1–1,5 giờ. Máy: tính đặc trưng dưới 1 phút; học 5 fold khoảng 2,5 phút; bootstrap, phân rã và chỉ số khoảng 2–3 phút.

## 2. Phép đo: 6.185 tin (14,3% phần CV) chưa định vị tới đoạn đường

Không sửa gì, không tính phép thử. Chỉ phần CV.

**Câu hỏi:** vì sao các tin này chỉ định vị được tới phường? Bao nhiêu tin có thể cứu được?

**Lý do đã ghi trong `listing_location_p1`** (từ `src/w2/p1_location.py`):
- `lech_xa` (3.684 tin): OSM có đường cùng tên (khớp chính xác hoặc theo số hiệu), nhưng cách ranh phường ≥ 300 m;
- `khong_khop` (2.497 tin): không có tên OSM nào khớp chính xác, cũng không khớp số hiệu;
- `so_trung_ten` (4 tin).

**Chia nhỏ theo đơn vị (`unit_cv`) và theo số tin:**
1. `lech_xa`, theo khoảng cách tới phường:
   - 300 m – 1 km: có thể OSM vẽ thiếu đoạn, hoặc ranh phường lệch. Có thể cứu bằng nới vùng đệm, nhưng có rủi ro gán sai.
   - 1 – 3 km.
   - > 3 km: đường cùng tên ở nơi khác, hoặc tin ghi sai phường. Khó cứu.
2. `khong_khop`, theo luật ghi trước, xét theo thứ tự, mỗi đơn vị vào nhóm đầu tiên thỏa:
   - (i) **Kiệt/hẻm:** tên có "kiệt", "hẻm", "k" + số, hoặc dạng "số/số", và phần tên sau khi bỏ tiền tố khớp chính xác (`norm_key`) một đường OSM. Sửa được bằng gán vào đường chính.
   - (ii) **Tên viết khác:** có tên OSM với `difflib` ratio ≥ 0,90 trên `norm_key`, hoặc một tên chứa trọn tên kia (≥ 2 từ). Sửa được, nhưng phải kiểm tay.
   - (iii) **Đường số hoặc tên dự án:** "đường số N", tên khu đô thị hoặc khu dân cư. Không sửa được bằng OSM.
   - (iv) **Không có ứng viên:** OSM không có đường này. Không sửa được khi không tải thêm dữ liệu.
   - Mỗi nhóm in 5 ví dụ: tên tin, tên OSM ứng viên, ratio. Đây là tên đường công khai, không phải nội dung tin.
3. **Ước số tin có thể cứu:**
   - (i) + (ii) của `khong_khop`, cộng `lech_xa` 300 m – 1 km;
   - báo riêng phần "cứu chắc" (i) và phần "cần kiểm tay" (ii, `lech_xa` gần).
4. **Đặt cạnh (mô tả, không học mô hình):** MdAPE của v7 trên nhóm tin chỉ biết phường so với nhóm biết đường, từ OOF đã lưu, KTC theo nhóm đơn vị. Con số này cho biết cứu được thì có thể lợi bao nhiêu.

Script `src/w4/do_tin_muc_phuong.py` → `results/w4/tin_muc_phuong.csv`, `log_tin_muc_phuong.txt`.

**Chi phí:** viết code khoảng 1 giờ; máy dưới 5 phút.

## 3. Lịch

| Khi | Việc | Ước thời gian |
|---|---|---|
| 26/11 sáng | Viết `w4_7d_lang_gieng.py`, chạy 7d; ghi kết quả | 1,5–2 giờ công; máy khoảng 6 phút |
| 26/11 sáng | Viết `do_tin_muc_phuong.py`, chạy; ghi kết quả | khoảng 1 giờ công; máy dưới 5 phút |
| 26/11 trưa | Nếu 7d được giữ: ghi cấu hình v8, cập nhật danh sách chấm (phần v8), dừng chờ người dùng duyệt | 30 phút |
| 26/11 chiều | Viết `src/w6/cham_tap_khoa.py` (gồm T0/U0); chạy thử trên phần CV cho khớp số đã báo; commit | 2–3 giờ công; máy khoảng 15 phút |
| 27/11 tối | Che và nhúng tập khóa TP. HCM, qua đêm | 2,5–3 giờ máy |
| Khi người dùng nói "mở" | Kiểm md5; che và nhúng tập khóa Đà Nẵng; chấm | khoảng 30 phút nhúng + dưới 1 giờ chấm |

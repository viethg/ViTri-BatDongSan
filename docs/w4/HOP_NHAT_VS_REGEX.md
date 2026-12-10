# Vì sao giá trị hợp nhất khớp nhãn T7 kém hơn regex đứng riêng

26/11/2026. Trả lời lời hứa tuần 3 (mục #11 ở cuối `decision_log.md`). **Chỉ đọc, chỉ đếm**: không chạy mô hình, không sửa dữ liệu, không commit. Phiên chính sẽ ghi `decision_log.md`.

## Tóm tắt

- Có **37 ca** (theo từng tin × từng đặc trưng) mà giá trị hợp nhất lệch nhãn còn regex thì không. Chia ra: **loại 2 có 29 ca (78%)**, loại 1 có 5 ca (14%, chỉ nằm ở 3 tin), loại 3 có 3 ca (8%).
- **Kết luận: phần lớn là lỗi đo, không phải do cột gốc bẩn.** Nhãn T7 chỉ dựa vào mô tả, ô trống nghĩa là "mô tả không ghi" (`decision_log.md` điểm 151). Vì vậy khi cột gốc có giá trị mà mô tả không nhắc, phép chấm tính là "đọc thừa". Đây chính là chỗ hợp nhất thua regex trong `results/w3/t7_regex.csv`: tỷ lệ đọc thừa của mặt tiền là 12/16, của phòng ngủ 9/11, của phòng vệ sinh 10/15. Ở tiêu chí đọc đúng, hợp nhất chỉ kém regex 0–2 tin mỗi đặc trưng.
- Cột gốc có mâu thuẫn với mô tả, nhưng ít. Trên toàn phần CV (43.187 tin), lấy regex làm đại diện cho mô tả: **9,73% số tin (4.202 tin) có ít nhất một đặc trưng mà cột gốc lệch regex**. Tính riêng từng đặc trưng, tỷ lệ này từ 1,6% đến 4,8% số tin. Con số này là **cận trên**, vì trong đó có cả lỗi của regex và chỗ khác quy ước đếm (xem mục 4).

## 1. Dữ liệu và cách làm

- Nhãn: `data/labels/w3/t7_nhan.csv` (50 tin: 25 nhà, 25 đất, gán mù). Khóa đáp án: `data/labels/w3/t7_khoa.csv`, có các cột `<trường>_regex`, `<trường>_goc` (cột gốc đã làm sạch) và `<trường>_hop_nhat` (cột gốc trước, regex sau), lấy lúc rút mẫu ngày 17/11/2026.
- Tập tin được chấm và quy tắc khớp giống hệt `src/w3/t7_regex.py` chế độ `cham`:
  - bỏ ô "?" (người gán thấy tin mâu thuẫn hoặc không rõ);
  - với số tầng, bỏ thêm tin có tầng lửng;
  - mặt tiền và độ rộng đường tính là khớp khi lệch nhau ≤ 0,1 m; các đặc trưng đếm phải bằng nhau đúng;
  - số tầng, phòng ngủ, phòng vệ sinh chỉ xét nhóm nhà.
- Một ca được đưa vào phân tích khi giá trị hợp nhất **sai** so với nhãn (đọc sai, bỏ sót hoặc đọc thừa) và regex **đúng** (khớp nhãn, hoặc cả nhãn lẫn regex đều trống). Vì hợp nhất lấy cột gốc trước, mọi ca như vậy đều là ca có cột gốc.
- Định nghĩa ba loại:
  - **Loại 1, mâu thuẫn**: mô tả có ghi (có nhãn), cột gốc khác nhãn.
  - **Loại 2, đọc thừa**: nhãn trống, cột gốc có giá trị, và mô tả không nhắc gì tới đặc trưng đó.
  - **Loại 3, khác**: mô tả có nhắc nhưng mơ hồ, người gán để trống, còn cột gốc khớp với một cách hiểu khác của câu đó.
- Kiểm tra tay: đã đọc toàn văn các tin của loại 1 và loại 3. Với 29 ca loại 2, đã tìm trong tiêu đề và mô tả bằng mẫu từ khóa rộng (ví dụ "ngang", "mặt tiền + số", "PN", "WC", "vệ sinh", "tầng/lầu/mê"). Không có ca nào ghi giá trị của đặc trưng đó; cũng không có ca nào người gán bỏ sót.
- Script (chỉ đọc, chỉ đếm; chuyển nguyên văn từ scratchpad của phiên phụ, decision_log điểm 394): `src/w6/hop_nhat_vs_regex_ca.py` (bản cũ `hn_vs_re.py`; tham số: đường dẫn csv ra), `src/w6/hop_nhat_vs_regex_mau.py` (`mau.py`), `src/w6/hop_nhat_vs_regex_cv.py` (`cv.py`).

## 2. Bảng đếm theo đặc trưng

| Đặc trưng | Số tin chấm | Hợp nhất sai, regex đúng | Loại 1 (mâu thuẫn) | Loại 2 (đọc thừa) | Loại 3 (khác) | Để so sánh: regex sai, hợp nhất đúng | Cả hai cùng sai |
|---|---|---|---|---|---|---|---|
| Mặt tiền | 49 | 13 | 1 | 11 | 1 | 1 | 2 |
| Độ rộng đường | 47 | 2 | 0 | 2 | 0 | 2 | 4 |
| Số tầng (không có lửng) | 22 | 2 | 1 | 1 | 0 | 0 | 4 |
| Phòng ngủ | 23 | 9 | 1 | 6 | 2 | 0 | 1 |
| Phòng vệ sinh | 24 | 11 | 2 | 9 | 0 | 0 | 1 |
| **Tổng** | | **37** | **5** (3 tin) | **29** | **3** | 3 | 12 |

Cách đọc:
- Hợp nhất chỉ thắng regex ở 3 ca. Cả 3 là chỗ regex bỏ sót và cột gốc điền đúng (mặt tiền 1, độ rộng đường 2).
- Ở cột "Cả hai cùng sai", hai nguồn sai cùng một kiểu nên không phân biệt được nguồn nào tốt hơn; không xếp loại các ca này.
- Ngoài phạm vi 37 ca, trên mẫu T7 cột gốc khác nhãn ở: mặt tiền 2/26 tin có cả hai (khoảng tin cậy Wilson 95%: 2,1–24,1%), độ rộng đường 0/12 (0–24,2%), số tầng 2/8 (7,1–59,1%), phòng ngủ 1/9 (2,0–43,5%), phòng vệ sinh 2/6 (9,7–70,0%). Các khoảng này rất rộng vì n nhỏ.

## 3. Ví dụ

### Loại 1: cột gốc mâu thuẫn với mô tả (đủ 5 ca, nằm ở 3 tin)

| Tin | Đặc trưng | Nhãn | Cột gốc | Regex | Đoạn mô tả |
|---|---|---|---|---|---|
| tin_22 (r77514, nhà) | Mặt tiền | 4,7 | 4,0 | 4,7 | "Diện tích: 85m2 ngang 4.7m." |
| tin_31 (r18835, nhà) | Số tầng | 3 | 2 | 3 | "…150M, 3 TẦNG GẦN BIỂN MỸ KHÊ…", "Kết cấu 3 tầng hiện đại" |
| tin_31 | Phòng ngủ | 8 | 4 | 8 | "Gồm: 8 phòng ngủ, 8 WC riêng biệt" |
| tin_31 | Phòng vệ sinh | 8 | 4 | 8 | như trên |
| tin_03 (r147648, nhà) | Phòng vệ sinh | 3 | 4 | 3 | "Công năng: 4PN (có 1PN dưới), 3WC" |

Ở tin_31, cột gốc lệch cả ba trường theo cùng một chiều (2 tầng/4 PN/4 WC so với 3/8/8). Có thể ô nhập liệu điền cho một căn khác hoặc chưa cập nhật. Đây là một tin bẩn, không phải lỗi rải rác.

### Loại 2: cột gốc có giá trị, mô tả không nhắc (5 trong 29 ca)

| Tin | Đặc trưng | Cột gốc | Mô tả nói gì |
|---|---|---|---|
| tin_33 (r31489, đất) | Mặt tiền | 31,0 | "Hai mặt tiền Hoàng Bích Sơn & Lê Thước góc ngã 4": không có bề ngang |
| tin_47 (r60940, đất) | Mặt tiền | 9,7 | "mặt tiền rộng thoáng", "Đường trước nhà: 33m": không có số bề ngang |
| tin_22 (r77514, nhà) | Độ rộng đường | 5,5 | "Gần đường võ văn kiệt": không có bề rộng đường trước nhà |
| tin_43 (r127193, nhà) | Số tầng | 3 | Ghi diện tích, "Mặt tiền: 6m", "Đường trước nhà: 27m", hướng; không có số tầng |
| tin_48 (r12677, nhà) | Phòng vệ sinh | 8 | Tòa căn hộ mini "7 căn hộ khép kín"; không có WC/vệ sinh |

Giá trị cột gốc ở cả 5 tin đều hợp lý. Rất có thể chúng đến từ ô nhập liệu có cấu trúc của trang đăng tin chứ không phải đoán bừa. Nhãn T7 không thể xác nhận các giá trị này vì người gán chỉ đọc mô tả. Không có bằng chứng nào cho thấy chúng sai.

### Loại 3: khác (đủ 3 ca)

| Tin | Đặc trưng | Nhãn | Cột gốc | Đoạn mô tả | Vì sao không xếp vào loại 1 hay 2 |
|---|---|---|---|---|---|
| tin_39 (r146564, nhà) | Mặt tiền | trống | 4,5 | "Mặt tiền đường 5m5" | Câu này có thể hiểu là đường rộng 5,5 m (người gán hiểu như vậy) hoặc mặt tiền 5,5 m. Hiểu theo cách thứ hai thì cột gốc mâu thuẫn |
| tin_30 (r131821, nhà) | Phòng ngủ | trống | 3 | "Nhà hiện giờ cấp 4 có 3 phòng có gác đang cho thuê" | Mô tả ghi "phòng" chứ không ghi "phòng ngủ"; cột gốc khớp với cách hiểu rộng |
| tin_48 (r12677, nhà) | Phòng ngủ | trống | 7 | "7 căn hộ khép kín và 1 phòng tầng trệt để xe" | Cột gốc đếm căn hộ thành phòng ngủ, khớp với số trong mô tả |

## 4. Ước lượng trên toàn phần CV

Phần CV lấy từ `results/w2/folds_p1.parquet` với điều kiện `tap == "cv"`, gồm 43.187 tin (nhà 19.306). Không mở file tập khóa. Đặc trưng lấy từ `data/interim/tab_features_p1.parquet` hiện tại. Kiểm tra quy tắc: giá trị hợp nhất trùng với "cột gốc nếu có, ngược lại lấy regex" ở 100% số tin, trừ mặt tiền (99,91%; phần lệch là do luật coi cột gốc mặt tiền là trống khi chiều sâu suy ra < 3 m).

Nhãn chỉ có ở 50 tin, nên trên toàn phần CV dùng **cột gốc lệch regex** làm đại diện cho loại 1:

| Đặc trưng | n (CV) | Có cột gốc | Có cột gốc, không có regex | Có cả hai | Lệch (gốc ≠ regex) | Lệch / có cả hai | Lệch / n |
|---|---|---|---|---|---|---|---|
| Mặt tiền | 43.187 | 32.905 | 7.827 (18,1%) | 25.078 | 1.877 | 7,5% | 4,35% |
| Độ rộng đường | 43.187 | 12.769 | 4.658 (10,8%) | 8.111 | 699 | 8,6% | 1,62% |
| Số tầng (nhà) | 19.306 | 6.201 | 963 (5,0%) | 5.238 | 597 | 11,4% | 3,09% |
| Phòng ngủ (nhà) | 19.306 | 12.711 | 4.384 (22,7%) | 8.327 | 923 | 11,1% | 4,78% |
| Phòng vệ sinh (nhà) | 19.306 | 12.004 | 6.365 (33,0%) | 5.639 | 637 | 11,3% | 3,30% |

- **Số tin CV có ít nhất một đặc trưng mà cột gốc lệch regex: 4.202/43.187 = 9,73%.** Đây là ước lượng tỷ lệ tin bị loại 1 ảnh hưởng, và là **cận trên**, vì phần lệch còn gồm:
  - lỗi của chính regex: theo T7, regex đọc sai mặt tiền 1/31 tin và độ rộng đường 2/29 tin;
  - chỗ khác quy ước đếm: tầng lửng, "1 trệt 2 lầu", WC chung hay riêng.
- Trên mẫu T7, tỷ lệ lệch gốc–regex cùng cỡ với tỷ lệ cột gốc khác nhãn: mặt tiền 1/24 so với 2/26; số tầng 1/7 so với 2/8; phòng ngủ 1/9 so với 1/9; phòng vệ sinh 2/6 so với 2/6. n quá nhỏ để hiệu chỉnh con số 9,73%.
- Cột "Có cột gốc, không có regex" là vùng mà loại 2 có thể xảy ra: 5–33% số tin tùy đặc trưng. Trên mẫu T7 không có ca nào trong vùng này bị nhãn bác bỏ. Vì vậy, nếu bỏ cột gốc để dùng regex trước, mô hình sẽ mất thông tin ở vùng này (nhiều nhất là phòng vệ sinh 33% và phòng ngủ 22,7%), đổi lại chỉ tránh được tối đa 1,6–4,8% giá trị lệch mỗi đặc trưng.

## 5. Kết luận (dùng cho báo cáo)

Giá trị hợp nhất trông như khớp nhãn T7 kém hơn regex, nhưng chủ yếu là do cách đo. 29/37 ca lệch là cột gốc có giá trị mà mô tả không nhắc tới. Nhãn được gán chỉ từ mô tả nên các ca này bị tính là "đọc thừa", dù không có bằng chứng giá trị đó sai. Mâu thuẫn thật giữa cột gốc và mô tả chỉ có 5/37 ca, tập trung ở 3/50 tin. Trên toàn phần CV, cận trên của tỷ lệ tin có ít nhất một đặc trưng cột gốc lệch regex là 9,73%. Vì vậy chưa có cơ sở để đảo thứ tự ưu tiên (regex trước, cột gốc sau). Nếu muốn xử lý phần mâu thuẫn, cách rẻ hơn là thêm cờ "cột gốc lệch regex" thay vì bỏ cột gốc. Việc quyết định thuộc về phiên chính.

## Giới hạn

- Mẫu nhỏ (22–49 tin chấm mỗi đặc trưng), một người gán và không có người gán thứ hai.
- Ước lượng 9,73% dựa trên regex làm đại diện, chưa trừ phần lệch do lỗi regex và do khác quy ước đếm.
- Khóa T7 lấy giá trị lúc rút mẫu (17/11/2026), còn bảng ở mục 4 dùng `tab_features_p1` hiện tại. Đã đối chiếu: ở 50 tin này, 750/750 ô (regex, cột gốc, hợp nhất × 5 đặc trưng) trùng nhau, nên hai phần dùng cùng một bộ giá trị.

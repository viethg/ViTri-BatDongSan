# Thế hệ 2: bàn giao và đóng băng (13/11 → 16/11/2026)

Viết ngày 16/11/2026. **Đóng băng từ 16/11/2026**, tag `dong_bang_gen2_20261116`.

Người đọc được giả định chỉ nắm báo cáo tuần 2 (`archive/bao_cao_ban_cu/VSF_12-11-2026-Week02_LeVietHoang_5.docx`) và chưa đọc tài liệu nào viết sau đó. Mọi thuật ngữ mới được giải thích ở mục 9; lần đầu xuất hiện có kèm một câu giải thích.

Mọi con số dưới đây đã được đối chiếu lại ngày 16/11/2026 với file nhật ký hoặc bảng số ghi ở cột "Nguồn". Chỗ nào không kiểm được thì ghi rõ "chưa chắc".

Hai tài liệu đi kèm: `BAN_DO_FILE.md` (mọi file tạo hoặc sửa từ 13/11) và `KHOI_DONG_LAI.md` (hướng dẫn cho phiên làm việc kế tiếp).

---

## 1. Tóm tắt một trang

### Vì sao đổi hướng sau tuần 2

Báo cáo tuần 2 kết luận: tọa độ thêm +0,032 R², nội dung OSM thêm +0,012, ảnh vệ tinh Sentinel-2 không thêm gì. Kế hoạch tuần 3 lúc đó là thử thêm nguồn ảnh và bộ mã hóa ảnh.

Một phép đo rẻ làm ngày 14/11 cho thấy hướng đó gần như hết chỗ:

- **77% sai số còn lại của mô hình v6 nằm giữa các tin trên cùng một đoạn đường**; chỉ 22,6% nằm giữa các đoạn đường.
- OSM, ảnh vệ tinh, đường viền công trình… đều là đặc trưng của cả đoạn đường, nên dù tốt đến đâu chúng chỉ còn tranh nhau khoảng 0,036 R².

Vì vậy câu hỏi "thêm nguồn không gian X thì R² tăng bao nhiêu" được thay bằng ba câu hỏi khác.

### Ba câu hỏi mới và ba kết luận chủ lực

| | Câu hỏi | Kết luận nhắm tới | Trạng thái 16/11 |
|---|---|---|---|
| **H1** | Sai số còn lại nằm ở đâu? | "77% sai số nằm giữa các tin trên cùng một đoạn đường; mọi dữ liệu không gian cấp đường chỉ còn tranh nhau 0,036 R²." | **Đã có số, chắc.** Vế phụ về "nhiễu giá rao chiếm bao nhiêu" không kẹp được và đã hạ thành một câu thận trọng (mục 4.5). |
| **H2** | Khi nào tin được khoảng giá mà mô hình đưa ra? | "Khoảng 90% hiệu chuẩn theo cách thông thường chỉ phủ 83,7% ở đường chưa có dữ liệu giá; hiệu chuẩn theo nhóm đường phủ đúng 90,7%, đổi lại khoảng rộng hơn 37%." | **Đã có số, đạt luật đặt trước.** Vế phụ "tự định giá" không qua ngưỡng. |
| **H3** | Vị trí ở thang dưới con đường (mặt tiền hay trong hẻm) quyết định giá đến mức nào? | "Trên cùng một đoạn đường, hẻm rộng [w] m rẻ hơn mặt tiền [x]%." | **Chưa có số.** Bộ phân loại vị trí đã dựng; 195 tin đã có nhãn đọc tay nhưng **chưa chấm**; hồi quy chưa chạy. |

Thuật ngữ dùng ở bảng trên:
- *Khoảng dự đoán 90%:* thay vì một con số giá, mô hình đưa ra một khoảng mà giá thật được cam kết rơi vào ở 90% số trường hợp. *Độ phủ* là tỉ lệ thực tế.
- *Hiệu chuẩn:* bước chọn độ rộng của khoảng sao cho độ phủ đúng như cam kết.
- *Đường chưa có dữ liệu giá:* đoạn đường mà mô hình chưa thấy giá của tin nào trên đó; đây là kịch bản chính "đơn vị chưa thấy" của tuần 2.

### Việc cần bạn làm khi quay lại

Đọc mục 7 (câu hỏi mở) và mục 8 (đề xuất chờ chốt). Đường ngắn nhất tới H3 chỉ còn ba bước và dưới 10 phút máy.

---

## 2. Dòng thời gian

"Kiến trúc sư" là phiên LLM ra quyết định và viết đặc tả. "Người viết code" là một phiên mô hình khác, làm theo đặc tả. "Người phản biện" chất vấn qua bạn. Cột commit là mã rút gọn trong git.

| Ngày giờ | Việc | Ai đề xuất | Kết quả | Commit |
|---|---|---|---|---|
| 13/11 | Báo cáo tuần 2 hoàn tất | — | Mốc xuất phát | `260adf1` |
| 14/11 | Viết bản thiết kế thế hệ 2: chẩn đoán, 11 hướng, chọn A và B | Bạn giao; kiến trúc sư đề xuất | `docs/w2/design_gen2.md` | — |
| 14/11 | Bạn duyệt A và B kèm sửa đổi; bổ sung PROTOCOL mục 7 | Bạn | Chỉ dùng một cách chia fold; luật giữ/bỏ mới | `cad8b90` |
| 14/11 23:40 | Phép đo rẻ: sai số nằm giữa hay trong đoạn đường | Kiến trúc sư | 22,6% giữa các đoạn đường; không thấy OSM giúp nhiều hơn ở nơi thưa tin; B2 cũ không qua cổng | `9922e33` |
| 15/11 sáng | Phản biện vòng 1–3 | Người phản biện | Thêm hướng C; đổi kết luận chính của H2; H3 chuyển sang vị trí vi mô; lấy mốc độ rộng hẻm từ bảng giá đất nhà nước | `9bdd887`, `c50d4e0` |
| 15/11 12:32–13:32 | B1: khoảng dự đoán | Kiến trúc sư đặc tả; người viết code làm | H2 đạt; "tự định giá" không đạt | `8f8b365` → `9c6d5e6` |
| 15/11 16:53–16:54 | C đợt 1: bộ phân loại vị trí; rút 150 tin đọc tay | Như trên | 53% mặt tiền, 15% hẻm, 32% không rõ; chưa có số đo độ đúng | `bd997cf`, `57c0324` |
| 15/11 17:43 | Bạn quyết giữ 5 ngoại lệ của bộ phân loại; thêm phép kiểm R8 | Bạn | Bộ phân loại đóng băng | `8ed8657` |
| 15/11 17:47 | C đợt 1: sàn nhiễu của giá rao | Như trên | Không kẹp được; một câu diễn giải bị rút lại | `10daa44` → `ac39f27` |
| 15/11 18:04 | Đọc kết quả; viết đặc tả B2 và prompt đọc mù | Kiến trúc sư | — | `e91031b` |
| 16/11 09:39 | Rút thêm 45 tin "mặt tiền + số"; mẫu đọc tay thành 195 tin | Kiến trúc sư | — | `e3ae8c9`, `e6752bc` |
| 16/11 khoảng 09:48 | 195 tin được gán nhãn | **Chưa chắc ai gán** (theo giờ sửa file) | Nhãn đủ 195 dòng; chưa chấm | commit đóng băng |
| 16/11 09:49 | B2 phần 1: thêm OSM và ảnh vào mô hình độ khó | Kiến trúc sư đặc tả; người viết code làm | OSM giúp nhỏ (2,2%), dưới ngưỡng "phát hiện" 3%; ảnh không giúp | `9ffaede`, `96b2ae7` |
| 16/11 | Đóng băng | Bạn | Tài liệu này | tag `dong_bang_gen2_20261116` |

---

## 3. Quyết định đã chốt

Nơi ghi đầy đủ: `decision_log.md`, các mục đề ngày 14/11 và 15/11/2026 (đánh số điểm 1–79), và `PROTOCOL.md` mục 7.

### 3.1 Bổ sung quy ước đánh giá (PROTOCOL mục 7)

Chỉ áp dụng cho phép chạy từ 14/11/2026. Mọi kết quả tuần 2 giữ nguyên.

| Quyết định | Lý do | Ngày, ai chốt | Nơi ghi |
|---|---|---|---|
| **Bỏ lặp 5 cách chia fold; chỉ dùng cách chia chính (s42)** | Tuần 2 đo được R² của v6 chỉ dao động 0,838–0,842 và mức tăng của OSM 0,011–0,014 qua 5 cách chia, nhỏ hơn độ rộng khoảng tin cậy | 14/11, bạn | PROTOCOL 7.1 |
| **Luật giữ/bỏ mới:** (a) khoảng tin cậy 95% của mức tăng R² không chứa 0; (c) thành phần tốn kém cần tăng ít nhất 0,005. Bỏ điều kiện "dương ở 4/5 cách chia" | Hệ quả của dòng trên | 14/11, bạn | PROTOCOL 7.2 |
| Thêm kịch bản mô tả (dữ liệu giá thưa dần; khối không gian; quận chưa thấy) | Kịch bản chính chỉ đo một điểm của một đường cong | 14/11, bạn | PROTOCOL 7.3 |
| Thêm chỉ số cho khoảng dự đoán (độ phủ, độ rộng, điểm Winkler) | R² và MdAPE không đo được việc mô hình có biết lúc nào mình sai | 14/11, bạn | PROTOCOL 7.4 |
| Cờ chất lượng được làm đầu vào của mô hình "độ khó", trừ mọi cờ tính từ giá | Tránh rò rỉ nhãn | 14/11, bạn | PROTOCOL 7.6 |

### 3.2 Danh sách chấm trên tập kiểm tra cuối: ĐÃ ĐÓNG

Tập kiểm tra cuối (8.324 tin) vẫn chưa ai đụng tới. Lần mở duy nhất ở tuần 6 sẽ chấm đúng các mục sau, không thêm:

1. v1, v3, v6 (như PROTOCOL bản gốc).
2. Hướng A: 5 mô hình (bộ có tọa độ và bộ có OSM, học trên 100%, 10%, 1% dữ liệu giá).
3. Hướng B: ba bộ khoảng dự đoán: hiệu chuẩn thông thường (T0), theo nhóm đường độ rộng cố định (U0), và biến thể được chọn theo luật.
4. "v6 + vị trí vi mô", chỉ khi lượt thử dự đoán của hướng C qua luật.

Chốt: bạn, 15/11. Nơi ghi: `decision_log.md` điểm 16–19, 27–29, 39.

### 3.3 Hướng đã bỏ hoặc hoãn

| Hướng | Trạng thái | Lý do | Nơi ghi |
|---|---|---|---|
| Tin đăng lại có đổi giá làm phép kiểm chứng (tên cũ "B2" trong bản thiết kế) | **Bỏ** | Chỉ 773 tài sản, dưới cổng 1.000; 69,7% là tăng giá nên câu hỏi "tin rao cao có phải hạ giá" bị xu hướng thị trường che lấp | điểm 3, mục 15/11 |
| Thử thêm bộ mã hóa ảnh Sentinel-2 không giới hạn | **Bỏ**, trừ đúng một lượt DINOv3 | Cùng ảnh 10 m thì cùng trần 0,036 R²; mỗi lần thử làm tăng số phép thử phải khai | điểm 7, 24–29 |
| DINOv3 bản vệ tinh | **Hoãn** đến khi B2 xong | Ưu tiên; giấy phép đã kiểm, dùng được; bạn phải tự chấp nhận điều khoản trên Hugging Face | điểm 4, 78 |
| Đường viền công trình (A2) | **Chờ** kết quả A | Phần sai số giữa các đoạn đường là 22,6%, rơi vào dòng "chỉ làm nếu đường cong của A không phẳng" | `results_summary.md` Y5 |
| Hiệu chuẩn riêng theo nhóm (Shophouse, Hòa Vang…) | **Không làm** | Mô hình độ khó đã kéo mọi nhóm về trong ±3,1 điểm | điểm 57 |
| Sửa và chạy lại biến thể U2 | **Không làm** | Con số vẫn đúng; chạy lại sau khi đã thấy kết quả là một phép thử mới | điểm 56 |
| So "thị trường chiết khấu hẻm" với hệ số nhà nước theo **độ rộng** | **Bỏ** | Văn bản không có hệ số chung; giá từng vị trí ghi theo từng tuyến đường trong phụ lục, không lấy được từ nguồn mở | điểm 42 |
| Ảnh mặt đường, Sentinel-2 theo thời gian, chuyển sang thành phố khác, bảng giá đất làm đầu vào | Không chọn từ bản thiết kế | Xem `docs/w2/design_gen2.md` mục 2 | — |

### 3.4 Các quyết định khác

- **B chạy trước A** (bạn, 15/11). Phép đo rẻ không thấy OSM giúp nhiều hơn ở nơi thưa tin, nên theo luật đặt trước B là kết quả chính, A hạ kỳ vọng.
- **Thêm hướng C** (phần sai số trong đoạn đường), với vị trí vi mô làm trụ cột và là H3 (người phản biện đề nghị, bạn duyệt, 15/11).
- **Kết luận chính của H2** là "hiệu chuẩn thông thường phủ thiếu", đo trực tiếp (người phản biện đề nghị, bạn duyệt, 15/11).
- **Mốc độ rộng hẻm lấy từ bảng giá đất nhà nước** (1,7 m; 3 m; 4,5 m), để không chọn mốc theo dữ liệu (người phản biện, 15/11). Nguồn: Quy định kèm Quyết định 09/2020/QĐ-UBND Đà Nẵng, Điều 3; **đọc trên bản sao ở trang tổng hợp pháp luật, chưa đối chiếu Công báo**; ba tháng 01–03/2026 thuộc Nghị quyết 32/2025/NQ-HĐND mà kiến trúc sư không đọc được toàn văn.
- **Giữ 5 ngoại lệ tên riêng của bộ phân loại vị trí** (ví dụ đường "Võ Văn Kiệt" không phải kiệt) và đóng băng bộ phân loại (bạn, 15/11 chiều).
- **Tổng số phép thử phải khai trong báo cáo cuối: 22**, cộng 1 nếu chạy lượt nhúng văn bản. Gồm A 6, B 9, C 7. Con số này tồn tại để người đọc biết đã thử bao nhiêu lần mới ra một kết quả dương (PROTOCOL 2.4).

---

## 4. Kết quả đã có

Mọi kết quả chỉ tính trên phần CV (43.187 tin), cách chia s42. Khoảng trong ngoặc vuông là khoảng tin cậy 95%, bootstrap 1.000 lần theo nhóm đoạn đường.

### 4.1 Sai số nằm ở đâu (phép đo rẻ, 14/11) — nền của H1

Nguồn: `results/w2/log_g2_do_re.txt`; `results_summary.md` mục Y.

| Con số | Giá trị | Mức chắc chắn |
|---|---|---|
| Phần sai số bình phương của v6 nằm giữa các đoạn đường | 22,6% [19,1; 26,1] | Chắc |
| … khi bỏ 87 tin lệch quá 5 lần (nghi lỗi nhập) | 27,1% [23,1; 31,0] | Chắc |
| Trần của mọi đặc trưng cấp đoạn đường | khoảng 0,036 R² (22,6% của phần chưa giải thích 0,159) | Suy ra từ hai số chắc |
| OSM giảm sai số ở nhóm thưa tin nhất so với nhóm dày nhất | 0,0083 so với 0,0065; tỉ số 1,28; hiệu +0,0018 [−0,0039; +0,0082] | Không khác nhau có ý nghĩa |
| OSM ở 6.185 tin chỉ biết phường | −0,0037 [−0,0124; +0,0037] | Không giúp; khoảng chứa 0 |

**Câu được viết:** "Khoảng 77% sai số còn lại của mô hình nằm giữa các tin trên cùng một đoạn đường. Mọi nguồn dữ liệu mô tả cả đoạn đường (OSM, ảnh vệ tinh, đường viền công trình) cùng tranh nhau phần còn lại, tương đương khoảng 0,036 R²."

**Câu không được viết:** "OSM có giá trị hơn ở nơi thưa dữ liệu giá." Trong dải mật độ hiện có thì không thấy. Lưu ý nhóm "thưa nhất" vẫn có tới 166 tin trong 500 m, nên phép đo chưa chạm tới chế độ thật sự thưa; đó là việc của hướng A.

Ước lượng trước khi đo của kiến trúc sư (khoảng 30%, trần 0,048) là cao; con số đúng là 22,6% và 0,036.

### 4.2 Khoảng dự đoán (B1, 15/11) — H2

Nguồn: `results/w2/log_g2_b1_khoang.txt`, `results/w2/g2_b1_luat.csv`; hình `figures/fig_g2_b_do_phu.png`; `results_summary.md` mục Z.

Bốn cách dựng khoảng (giải thích ở mục 9):

| Cách | Độ phủ ở mức cam kết 90% | Độ rộng trung vị (% giá) | Điểm Winkler (thấp là tốt) |
|---|---:|---:|---:|
| T0: hiệu chuẩn thông thường | **83,7%** [82,3; 85,0] | 67,7% | 1,3697 |
| U0: theo nhóm đường, độ rộng như nhau cho mọi tin | **90,7%** [89,6; 91,6] | 93,0% | 1,3174 |
| U1: độ rộng theo đặc điểm tin | 90,7% [89,7; 91,7] | 82,6% | 1,2182 |
| U2: thêm mật độ dữ liệu giá xung quanh | 90,5% [89,6; 91,3] | 79,7% | 1,1786 |

- Ở mức cam kết 80%: T0 phủ 70,7%; U0 phủ 81,0%.
- T0 thấp hơn U0 7,0 điểm [6,5; 7,5]. Khoảng của T0 hẹp hơn 27,2%, tức khoảng của U0 rộng hơn 37%.
- Chiều ngược lại: đem khoảng của U0 áp cho đường **đã** có dữ liệu giá thì phủ thừa, 94,6%.

**Câu được viết (kết luận chính của H2):** "Khoảng dự đoán 90% hiệu chuẩn bằng cách chia dữ liệu ngẫu nhiên chỉ phủ 83,7% ở những con đường chưa có dữ liệu giá. Hiệu chuẩn theo nhóm đường phủ đúng (90,7%), đổi lại khoảng rộng hơn 37%. Một bộ khoảng duy nhất không đúng cho cả đường đã có và chưa có dữ liệu giá." Mức chắc chắn: cao; đạt luật đặt trước (ngưỡng: từ 87,0% trở xuống).

**Vế phụ "tự định giá" — không đạt ngưỡng, chỉ báo con số:** xếp tin theo độ khó của U2, nửa số tin dễ nhất có sai số trung vị 10,18% [9,74; 10,64] (cả tập: 13,38%); một phần tư dễ nhất 8,59%. Ngưỡng đặt trước là 10,0%; **ngưỡng không dời**.

**Câu phụ được viết:** "Khoảng có độ rộng như nhau phủ thiếu ở các nhóm khó (Shophouse 76,6%, Hòa Vang 78,7%, tin chỉ biết phường 84,2%); khi độ rộng thay đổi theo độ khó, mọi nhóm về trong khoảng ±3,1 điểm quanh 90%."

Giới hạn phải ghi kèm: khoảng hơi thận trọng (sai số dùng để hiệu chuẩn rộng hơn sai số thật một chút: 0,2953 so với 0,2883); một đầu vào của U2 lệch thang giữa tin học và tin kiểm tra, không làm sai con số nhưng có thể làm U2 kém hơn mức tốt nhất.

### 4.3 Dữ liệu không gian có báo trước chỗ mô hình sai không (B2 phần 1, 16/11)

Nguồn: `results/w2/log_g2_b2_khoang.txt`, `results/w2/g2_b2_luat.csv`.

| So sánh | Điểm Winkler 90% thay đổi | Theo luật |
|---|---|---|
| U3 (thêm 53 cột OSM) so với U2 | giảm 0,0262 [0,0128; 0,0457], tức 2,22% [1,12; 3,74] | "Có ích" (khoảng không chứa 0), nhưng **dưới ngưỡng 3%** để gọi là phát hiện |
| U4 (thêm 55 cột ảnh vệ tinh) so với U3 | giảm 0,0007 [−0,0033; +0,0051], tức 0,06% | Không có ích |

- Biến thể được chọn theo luật chuyển từ U2 sang **U3** (độ phủ 90,7%; nửa số tin dễ nhất có sai số trung vị 10,01%).
- Trong mô hình độ khó U3, cột quan trọng nhất là cấp đường (19,1% tổng mức đóng góp), ngang với diện tích (18,6%).

**Câu được viết:** "Nội dung OSM giúp đoán chỗ mô hình sai, nhưng ít: điểm khoảng dự đoán tốt lên 2,2%. Ảnh vệ tinh 10 m không giúp thêm." **Không được viết** như một phát hiện ("dữ liệu không gian báo trước độ bất định"): không qua ngưỡng 3% đặt trước.

B2 mới chạy phần 1. Phần 2–5 chưa chạy (mục 5).

### 4.4 Bộ phân loại vị trí vi mô (C đợt 1, 15/11) — chuẩn bị cho H3

Nguồn: `results/w2/log_g2_c_vi_tri.txt`. **Chưa có số đo độ đúng**; mọi con số dưới đây là độ phủ.

| Lớp | Số tin (phần CV) | % |
|---|---:|---:|
| Mặt tiền đường | 22.871 | 53,0 |
| Trong kiệt/hẻm | 6.475 | 15,0 |
| Không rõ | 13.841 | 32,0 |

- Trong lớp hẻm: 65,5% có ghi độ rộng hẻm (trung vị 4,5 m); chỉ 6,3% (405 tin) có ghi khoảng cách vào sâu.
- Theo mốc của bảng giá đất: dưới 1,7 m: 12 tin; 1,7 đến dưới 3 m: 490; 3 đến dưới 4,5 m: 1.563; từ 4,5 m: 2.177; không ghi độ rộng: 2.233.
- 395/3.060 đoạn đường có từ 2 tin mặt tiền và từ 2 tin hẻm (đủ để so sánh trong cùng đoạn đường); chúng chứa 88,6% số tin hẻm. Năm quận có từ 51 đoạn đường như vậy; Cẩm Lệ 28, Hòa Vang 21.
- 4.474 tin lớp mặt tiền (19,6%) có chữ "mặt tiền" viết liền một con số, có thể chỉ bề ngang lô đất chứ không phải vị trí. Đây là "nhóm A", được kiểm riêng.

**Hệ quả đã thấy trước khi chạy hồi quy:** vế "vào sâu [d] m" của H3 gần như chắc không đủ dữ liệu (405 tin; đặc tả đòi 300 tin nằm trong các đoạn đường so sánh được). Nhóm hẻm dưới 1,7 m sẽ bị gộp với nhóm kế bên theo luật đã ghi.

**Mẫu đọc tay:** 195 tin (50 mặt tiền, 50 hẻm, 50 không rõ theo bộ phân loại, cộng 45 tin nhóm A). File nhãn `results/w2/audit/g2_vi_tri_nhan.csv` đã có đủ 195 nhãn (100 mặt tiền, 41 hẻm, 54 không rõ; 22 tin ghi độ rộng, 8 tin ghi độ sâu). **Chưa chấm so với bộ phân loại. Chưa chắc ai gán và bạn đã kiểm 30 tin chưa** (mục 7).

### 4.5 Sàn nhiễu của giá rao (C đợt 1, 15/11) — một câu bị rút lại

Nguồn: `results/w2/log_g2_c_san_nhieu.txt`; `results_summary.md` mục AA3.

Mục đích: trong 77% sai số nằm trong đoạn đường, bao nhiêu là "nhiễu" của giá rao (cùng một tài sản mà rao giá khác nhau), tức phần không mô hình nào học được. Cách làm: kẹp giữa một cận dưới và một cận trên.

| Đại lượng | Giá trị | Ghi chú |
|---|---:|---|
| W: sai số (phương sai) trong đoạn đường của v6, mọi tin | 0,0644 [0,0582; 0,0707] | |
| L: cận dưới, từ tin đăng lại của cùng tài sản | 0,0044 [0,0034; 0,0058] | 7.246/8.021 tài sản rao lại không đổi giá; phần lớn L đến từ phép khử xu hướng, không phải từ giá khác nhau |
| U: cận trên, từ cặp tài sản rất giống nhau trên cùng đường | 0,0172 [0,0090; 0,0288] | 2.691 cặp; bỏ 9 cặp lệch quá 5 lần thì còn 0,0053 |
| W tính riêng trên các tin có cặp | 0,0277 [0,0208; 0,0367] | |

**Câu bị rút lại:** "Ít nhất 73% sai số trong đoạn đường không phải nhiễu giá rao." Con số 73% có trong nhật ký và trong thông điệp commit `ac39f27`, nhưng **không dùng**, vì ba lý do:
1. Nó so U (tính trên 5.382 tin có cặp) với W của mọi tin. Hai mẫu khác nhau: ở các tin có cặp, W chỉ là 0,0277. Trên cùng các tin đó, U bằng 62% của W. Lỗi nằm ở cách kiến trúc sư viết luật, không phải ở code.
2. U do 9 cặp lệch rất lớn quyết định.
3. Cặp giống nhau chỉ có ở 922 đoạn đường, chủ yếu khu phân lô đều, không đại diện cho mọi đường.

**Câu được viết:** "Dữ liệu giá rao không kẹp được sàn nhiễu đủ chặt. Ở các đường có lô tương tự nhau, nhiễu giá rao nhiều nhất bằng khoảng 62% sai số trong đường của mô hình; con số chính xác cần giá giao dịch." Mức chắc chắn: thấp; số 62% dùng lớp vị trí chưa kiểm.

### 4.6 Xu hướng giá theo tháng (phụ phẩm của 4.5)

Nguồn: `results/w2/g2_c_san_nhieu_tau.csv`.

So các tin trên cùng đoạn đường, giá rao/m² tháng 03/2026 cao hơn tháng 06/2025 là 0,3113 trên thang logarit, tức **+36,5%** (nhà +31,9%; đất +38,4%).

**Chưa được viết vào báo cáo.** Phải kiểm trước (đã khai báo, chưa làm): ước lại theo ngày của tin đầu tiên của mỗi tài sản; thêm biến kiểm soát; chỉ lấy đoạn đường có tin ở ít nhất 8/10 tháng; bảng thành phần tin theo tháng. Điều đã thấy: người rao cũ hầu như không nâng giá; mức tăng đến từ tin mới.

### 4.7 Các câu khác đã bị rút hoặc chưa được phép viết

| Câu | Tình trạng | Vì sao |
|---|---|---|
| "Khoảng 30% sai số nằm giữa các đoạn đường; trần 0,048 R²" | Thay bằng 22,6% và 0,036 | Ước thô trước khi đo |
| "Ảnh vệ tinh thay được tọa độ" | Chưa kiểm | Thuộc hướng A, chưa chạy |
| "Mô hình tự định giá được nửa số tin ở sai số dưới 10%" | Không được viết | 10,18%, không qua ngưỡng |
| "Hẻm rẻ hơn mặt tiền x%… khác nhau theo quận… theo độ sâu" | Chưa có số | H3 chưa chạy |
| "Nhiễu giá rao chiếm từ L% đến U% sai số trong đường" | Hạ thành câu ở 4.5 | Hai cận không cùng mẫu |

---

## 5. Trạng thái từng nhánh

| Nhánh | Trạng thái | Bước kế tiếp chính xác | Đặc tả; prompt | Máy |
|---|---|---|---|---|
| **Phép đo rẻ** | Xong | — | `docs/w2/design_gen2.md` mục 4 | — |
| **B1** (khoảng dự đoán) | Xong | — | `docs/w2/specs/B1_khoang_du_doan.md`; `prompt_B1.md` | — |
| **B2** (độ khó đo cái gì) | **Dang dở:** phần 1 xong, đang ở điểm dừng 1 | Trả lời người viết code để chạy phần 2 (tách "về tin rao" và "về tài sản"), phần 3 (tập sạch), phần 5 (bảng hạng tin cậy, bản đồ), và rút 60 tin đọc tay | `docs/w2/specs/B2_do_kho.md`; `prompt_B2.md` | dưới 15 phút |
| **C đợt 1** (bộ phân loại, mẫu đọc tay, sàn nhiễu) | Xong; bộ phân loại đóng băng | — | `docs/w2/specs/C_trong_don_vi.md`; `prompt_C_dot1.md`, `prompt_C_mau_nhom_A.md` | — |
| **Đọc mù 195 tin** | **Nhãn đã có, chưa chấm, chưa chắc về nguồn gốc** | Xác nhận ai gán và việc bạn kiểm 30 tin (mục 7), rồi mới chấm | `prompt_doc_mu_vi_tri.md` | — |
| **C đợt 2** (chấm nhãn → hồi quy H3 → một lượt thử dự đoán) | **Chưa bắt đầu.** Nội dung đã có trong đặc tả C (phần C2.2 bước 4–6, C2.3, C2.4); **chưa viết prompt giao việc** | Viết prompt C đợt 2; chấm nhãn (dưới 1 phút); nếu đạt ngưỡng 90% thì chạy hồi quy (dưới 2 phút) và một lượt v6 + vị trí vi mô (khoảng 2 phút) | `docs/w2/specs/C_trong_don_vi.md` | dưới 10 phút |
| **Kiểm xu hướng tháng (τ) và phép tính thêm cho sàn nhiễu** | Chưa bắt đầu; đã khai báo, chưa có đặc tả riêng | Viết thành một phần của C đợt 2 hoặc đặc tả nhỏ | `decision_log.md` điểm 74, 76 | vài phút |
| **C3** (nhúng văn bản che số) | Chưa bắt đầu; chưa có đặc tả | Chỉ viết sau C2 | — | khoảng 1 giờ |
| **A** (đường cong quy đổi) | Chưa bắt đầu; đã duyệt; **chưa có đặc tả cho người viết code** | Viết đặc tả A từ `docs/w2/design_gen2.md` mục 3.1 | — | 1–1,5 giờ |
| **DINOv3** | Hoãn; giấy phép đã kiểm; chưa tải | Bạn chấp nhận điều khoản kho mô hình; tải khoảng 1,2 GB (ổ C còn 23 GB); viết đặc tả | `docs/w2/design_gen2.md` mục 3.6 | 0,5–1 giờ, chưa đo |
| **Đọc tay 60 tin về độ khó** | Chưa rút mẫu (thuộc B2 phần 4) | Sau B2 phần 2 | `docs/w2/specs/B2_do_kho.md` mục 6 | — |
| **Chấm tập kiểm tra cuối** | Chưa; tuần 6 | Danh sách đã đóng (mục 3.2) | chưa có đặc tả | dưới 30 phút |

---

## 6. Sai lệch và rủi ro cần biết

- **Nhãn 195 tin chưa rõ nguồn gốc.** Nếu người gán đã thấy kết quả của bộ phân loại, mẫu mất giá trị làm thước đo và phải rút mẫu mới.
- **Bộ phân loại đã đóng băng.** Sửa nó trước khi chấm làm mẫu 195 tin mất tính độc lập.
- **Thông điệp commit `ac39f27` và nhật ký sàn nhiễu còn con số 73%.** Đã đính chính ở `decision_log.md` điểm 70 và trong đặc tả C; nhật ký không sửa vì là bản ghi lượt chạy.
- **Bốn "bất thường" số 1, 2, 3, 6 trong báo cáo B1 của người viết code chưa tới tay kiến trúc sư.** Báo cáo đó không nằm trong kho.
- **Biến thể B được chọn hiện là U3**, không còn là U2. Mục "biến thể được chọn" trong danh sách chấm tập kiểm tra cuối đi theo luật, nên sẽ là U3 trừ khi các phần sau của B2 đổi.
- **Nguồn pháp lý của mốc độ rộng hẻm chưa đối chiếu Công báo**, và chưa kiểm cho 01–03/2026.

---

## 7. Câu hỏi mở cần bạn quyết

1. **Ai đã gán 195 nhãn trong `results/w2/audit/g2_vi_tri_nhan.csv`, và bạn đã kiểm lại 30 tin chưa?** Đây là điều kiện để chấm.
2. **Chốt thứ tự ưu tiên** (mục 8).
3. **B2 đang dừng giữa chừng:** chạy nốt phần 2–5 ngay, hay hoãn?
4. **Bốn dòng "bất thường" 1, 2, 3, 6 của báo cáo B1:** cần dán lại để ghi vào giới hạn của báo cáo.
5. **DINOv3:** bạn có chấp nhận điều khoản của kho mô hình trên Hugging Face không (phải đăng nhập và chia sẻ thông tin tài khoản với bên phát hành)?
6. **Bảng giá đất:** bạn có file phụ lục chính thức (giá vị trí 1–5 theo tuyến đường) không? Có thì làm lại được phép so "thị trường so với nhà nước" theo độ rộng hẻm.
7. **Hai bản docx báo cáo tuần 2** (ở thư mục gốc và trong `reports/`) chưa nằm trong git. Để nguyên hay đưa vào?
8. **Xu hướng giá +36,5% trong 9 tháng:** có muốn đưa vào báo cáo không? Nếu có thì phải làm các phép kiểm ở 4.6.

---

## 8. Đề xuất đang chờ bạn chốt (chưa phải quyết định)

**Ưu tiên đường ngắn nhất tới H3**, vì đó là kết luận chủ lực duy nhất chưa có số, và mọi nguyên liệu đã sẵn:

1. Xác nhận nhãn 195 tin (câu hỏi 1 ở trên). Nếu nhãn không dùng được: rút mẫu mới và đọc lại.
2. Viết prompt C đợt 2, chấm nhãn. Luật đã ghi: độ đúng của lớp mặt tiền và lớp hẻm mỗi lớp từ 90%; riêng nhóm A dưới 80% thì chuyển nhóm A sang lớp "không rõ".
3. Chạy hồi quy H3 và một lượt thử dự đoán.

Tổng dưới 10 phút máy. **Hoãn:** B2 phần 2–5, hướng A, DINOv3, kiểm xu hướng tháng, C3.

Lý do hoãn từng thứ: B2 phần còn lại và A chỉ thêm kết luận phụ; DINOv3 chỉ để chặn câu hỏi "bộ mã hóa yếu", kỳ vọng xấp xỉ 0; kiểm xu hướng tháng chỉ cần nếu bạn muốn đưa con số +36,5% vào báo cáo.

Xác suất kiến trúc sư đoán cho H3, ghi từ 15/11 trước khi có số: chênh lệch hẻm – mặt tiền rõ ở cả đất và nhà 80%; theo độ rộng 60%; theo quận 40%; theo độ sâu 25% (nay thấp hơn, xem 4.4).

---

## 9. Thuật ngữ mới

| Thuật ngữ | Nghĩa |
|---|---|
| **Đơn vị, đoạn đường** | Một cặp đường × phường, đơn vị vị trí của dự án từ tuần 1. "Nhóm đơn vị" là vài đơn vị được nối lại để luôn nằm chung một fold. |
| **Phần CV; tập kiểm tra cuối** | 43.187 tin được phép dùng; 8.324 tin để dành, chỉ chấm một lần ở tuần 6. |
| **Khoảng dự đoán; độ phủ** | Khoảng giá mà mô hình cam kết chứa giá thật ở một tỉ lệ cho trước (80% hoặc 90%); độ phủ là tỉ lệ thực tế đo được. |
| **Hiệu chuẩn conformal** | Cách chọn độ rộng khoảng dựa trên sai số đo được ở dữ liệu mô hình chưa thấy, không cần giả định sai số có phân phối chuẩn. |
| **T0** | Hiệu chuẩn "thông thường": sai số đo trên cách chia ngẫu nhiên, khi mô hình đã thấy giá của tin khác trên cùng đường. |
| **U0** | Hiệu chuẩn theo nhóm đường: sai số đo khi mô hình chưa thấy tin nào trên con đường đó. Mọi tin có khoảng rộng như nhau. |
| **Độ khó; U1, U2, U3, U4** | Một mô hình nhỏ đoán tin nào dễ bị sai nhiều; khoảng rộng hơn cho tin khó. U1 dùng đặc điểm của tin; U2 thêm mật độ dữ liệu giá xung quanh; U3 thêm 53 cột OSM; U4 thêm 55 cột ảnh vệ tinh. |
| **Điểm Winkler** | Điểm chấm một khoảng dự đoán: bằng độ rộng, cộng tiền phạt khi giá thật nằm ngoài. Thấp hơn là tốt hơn. Dùng để so hai cách dựng khoảng. |
| **Tự định giá** | Chỉ để mô hình định giá các tin nó cho là dễ, phần còn lại chuyển người thẩm định; đo bằng sai số trung vị của phần được giữ. |
| **Vị trí vi mô** | Vị trí ở thang nhỏ hơn con đường: mặt tiền hay trong hẻm, hẻm rộng bao nhiêu, vào sâu bao nhiêu. |
| **MT, KIET, KHONG_RO** | Ba lớp của bộ phân loại vị trí: mặt tiền đường; trong kiệt/hẻm/ngõ; không đủ thông tin. |
| **Nhóm A** | Tin lớp MT mà "mặt tiền" viết liền một con số ("mặt tiền 5m"), có thể chỉ bề ngang lô đất. |
| **R8** | Phép kiểm độ vững: chạy lại hồi quy H3 với nhóm A xếp vào KHONG_RO. |
| **Đơn vị nhận dạng** | Đoạn đường có cả tin mặt tiền lẫn tin hẻm; chỉ ở đó mới so được hai loại trên cùng đường. |
| **Hồi quy hedonic có hiệu ứng cố định đơn vị** | Hồi quy giá theo đặc điểm tài sản, trong đó mỗi đoạn đường có một mức giá riêng, nên hệ số "hẻm" chỉ được ước từ so sánh trong cùng đoạn đường. |
| **W, L, U** | W: sai số (phương sai) trong đoạn đường của v6. L và U: cận dưới và cận trên của nhiễu giá rao. |
| **Cặp sinh đôi** | Hai tài sản khác nhau trên cùng đoạn đường, cùng loại, diện tích gần bằng nhau, dùng để ước cận trên U. |
| **τ (tau)** | Mức giá chung của từng tháng sau khi đã trừ khác biệt giữa các đoạn đường. |
| **Luật đặt trước; khai báo trước** | Ngưỡng và cách đọc kết quả ghi vào `decision_log.md` và commit **trước** khi chạy, để không chọn cách đọc có lợi sau khi thấy số. Ký hiệu trong tài liệu: L1–L5 (B1), K1–K4, P, S, D (B2), N1–N3 (sàn nhiễu), V1–V6 (H3). |
| **Hướng A, B, C** | A: đo đóng góp của dữ liệu không gian khi dữ liệu giá thưa dần. B: khoảng dự đoán. C: phần sai số trong đoạn đường. |
| **Đặc tả; prompt giao việc** | Tài liệu mô tả chính xác việc cần code (`docs/w2/specs/*.md`); và lời giao việc ngắn cho phiên viết code (`docs/w2/specs/prompt_*.md`). |
| **Điểm dừng bắt buộc** | Chỗ người viết code phải dừng, báo số và chờ trả lời. |

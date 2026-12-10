# Spec chung cư Đà Nẵng: bản 2 (22/11/2026), ĐÃ DUYỆT kèm sửa đổi

- **Bản 1:** nháp. **Bản 2 (bản này):** người dùng duyệt kèm sửa đổi, chép vào `decision_log.md` (điểm 228–236) và commit TRƯỚC khi chạy.
- **Sửa đổi của người dùng ở bản 2:**
  - (a) Tập khóa ở `data/lockbox/chung_cu_lockbox_ids.csv`, dựng và khóa ngay, trước mọi mô hình.
  - (b) File tọa độ dự án sau khi điền lưu ở `data/labels/w4/` và **đưa vào git**. Tên dự án bất động sản là thông tin công khai, không thuộc ràng buộc "dự án nội bộ".
  - (c) Chỉ kịch bản chính (dự án chưa thấy), 6 phép thử. Bỏ kịch bản ngẫu nhiên, vì luật B′ giữ bản sao nên kịch bản này bị rò.
  - (d) Thêm phép thử chính của hướng chung cư: vị trí chính xác hơn có giúp không (mục 6b).
  - (e) Phần dữ liệu (mục 1–5.2, kể cả mẫu đọc tay) làm ngay. Phần mô hình c0–c6 và mục 6b chờ file tọa độ của người dùng.
- **Trạng thái (23/11/2026, decision_log điểm 237–253):**
  - Đã gán nhãn mẫu 1–4. Khử trùng lặp chọn luật C; B′ không phải siết.
  - Luật gán dự án bản 1 không đạt (54%). Luật bản 2 (điểm 242) đạt 27/28 = 96% trên mẫu 5; người dùng đã đọc chéo và xác nhận.
  - Người dùng quyết gộp tên: Mia Plaza = Mia Center Point; FPT Plaza 1, 3, 4 là một dự án (điểm 250).
  - Bước tiếp theo: dựng `df_scope_cc`, fold, tập khóa. Chưa học mô hình nào.
- **Đã chạy:** một phép đo để viết spec, `src/w4/cc_chuan_bi.py` → `results/w4/log_cc_chuan_bi.txt`. Mọi số dưới đây lấy từ log đó.
  - Phép đo này chỉ đếm, không tính sai số hay dự đoán.
  - Nó đọc giá và diện tích của mọi tin chung cư để lọc phễu và so luật khử trùng lặp, vì tập kiểm tra cuối chưa có. Việc 1 của tuần 4 đã làm giống vậy.
- **Tên dự án không ghi vào kho.** File có tên dự án hoặc nội dung tin nằm ở `cache/w4/chung_cu/` (không vào git); log chỉ có số đếm.
- **Ràng buộc như nhà đất:**
  - seed 42;
  - không tải, không cài gì; không tự tra web (định vị dự án do người dùng làm tay trên bản đồ OpenStreetMap);
  - bộ ảnh 0,6 m chỉ dùng cục bộ;
  - không đụng tập kiểm tra cuối của nhà đất; không mở lại thế hệ 2.

## 0. Thứ tự và các điểm dừng

1. **Duyệt spec**: xong (bản 2).
2. LLM gán nhãn mẫu 1–4 (mục 2, 3) và xuất 10 nhóm ngẫu nhiên của mỗi mẫu để người dùng đọc lại.
   - Bản 2 **không dừng** ở bước này, vì người dùng yêu cầu làm ngay phần dữ liệu.
   - Nếu người dùng đọc lại thấy nhãn sai làm đổi luật được chọn, thì dựng lại bước 3–4 **trước khi học mô hình nào**, và ghi vào decision_log.
3. Chốt luật đối chiếu tên dự án và luật khử trùng lặp theo quy tắc ghi trước ở mục 2, 3. Lưu `data/processed/df_scope_cc.parquet`.
4. Dựng nhóm, **dựng và khóa tập kiểm tra cuối** (mục 4), ghi md5 vào `decision_log.md`, commit. **Từ bước này mới được học mô hình.**
5. Regex chung cư và nhãn tay 50 tin của phần CV để đo độ chính xác (mục 5.2), là phép đo.
6. **Dừng: chờ file tọa độ của người dùng** (mục 5.3, mục 7).
7. Đặc trưng vị trí (tọa độ, OSM, ảnh) theo hai nguồn tọa độ (mục 6b).
8. Chạy thang c0 → c6 (mục 6) và phép so nguồn tọa độ (mục 6b), chỉ trên phần CV.

## 1. Phễu (bước 4 nới)

| Bước | Quy tắc | Còn lại |
|---|---|---|
| 0 | Toàn bộ Đà Nẵng | 185.973 |
| 1 | Loại tin cho thuê (`is_rent`, như nhà đất) | 185.968 |
| 2 | Chỉ "Căn hộ chung cư" | 30.729 |
| 3 | Giá > 0, diện tích > 0 | 22.999 |
| 4 | **Có phường và (có tên đường hoặc có tên dự án)** | 19.707 |
| 5 | Giá/m² trong [0,5; 1.500] triệu (như nhà đất) | 19.690 |
| 6 | Diện tích sàn (chỉ áp cho nhà) | không áp |
| 7 | Đối chiếu tên dự án (mục 2) | không loại tin |
| 8 | Khử trùng lặp, luật mới (mục 3) | B′: 13.655; C: 9.510 |

- Bước 4 nới cứu được 5.006 tin chỉ có tên dự án mà không có tên đường. Có 407 tin có phường nhưng thiếu cả đường lẫn dự án, nên bị loại.
- Sau bước 5: 86,4% số tin có tên dự án.
- Giữ condotel/officetel (0,8%), nhưng có cờ riêng (mục 5.2).

## 2. Đối chiếu tên dự án (bước mới)

**Vì sao cần.** Cột `project_name` hay sai.
- Trong các tin có tên dự án, so văn bản với cột này (khớp chuỗi, xấp xỉ):
  - văn bản có nhắc đúng dự án của cột: 49,1%;
  - văn bản không nhắc dự án nào trong số các dự án ≥ 10 tin: 38,2%;
  - **văn bản chỉ nhắc một dự án khác: 12,8%.**
- Ví dụ trong mẫu đọc nhanh: cùng một tin, tiêu đề ghi một dự án ở Hòa Cường Nam, còn cột dự án (cùng đường và phường) lại ghi một dự án khác ở Thạch Thang.
- Nếu không sửa, đơn vị "dự án" bị nhiễu và vị trí gán cho tin bị sai.

**Chuẩn hóa tên.**
- Khóa = bỏ dấu, chữ thường.
- Bỏ các từ: khu đô thị, khu dân cư, căn hộ, chung cư, dự án, tòa nhà, tòa, block, the, khu, đà nẵng/danang. Bỏ ký tự không phải chữ hoặc số.
- Kết quả: 90 khóa dự án.
- Các khóa gần giống nhau (ví dụ tên có và không có tiền tố) **không tự gộp**. Người dùng quyết qua cột `ghi_chu` của file định vị (ghi "gộp với DAxxx").
- Các tòa đánh số riêng (ví dụ "… 1", "… 2", "… 4") giữ riêng, trừ khi người dùng ghi gộp.

**Luật gán dự án bản 2 (đang dùng; decision_log điểm 242, 250):**
1. Văn bản (tiêu đề + mô tả) chứa đúng **một** dự án đã biết → gán dự án đó, kể cả khi cột ghi dự án khác.
   - Dự án đã biết: 60 dự án ≥ 10 tin.
   - Chỉ tìm bằng khóa ≥ 2 từ hoặc ≥ 7 ký tự, bỏ "downtown"; thêm khóa "mia plaza".
   - Nhiều khóa trỏ về cùng một dự án đã gộp thì tính là một.
2. Nếu không (0 hoặc ≥ 2 dự án) → giữ cột `project_name`. Cột trống → đơn vị (đường × phường).
3. Gộp: `mia center point` gồm Mia Plaza; `fpt plaza 1 3 4` gồm FPT Plaza 1, 3, 4.
4. Sau khử trùng lặp, mỗi nhóm lấy dự án xuất hiện nhiều nhất trong các tin của nhóm.

Kiểm trên mẫu 5 (30 tin mới, seed 45): đúng 27/28 = 96%.

**Luật gán dự án bản 1 (đã bỏ; giữ để đối chiếu, đúng 54% trên mẫu 4):**
1. Tiêu đề nhắc đúng **một** dự án đã biết (≥ 10 tin) → gán dự án đó, kể cả khi cột ghi dự án khác.
2. Nếu không, cột `project_name` có giá trị → giữ cột.
   - Mô tả hay nhắc dự án lân cận ("gần …", "đối diện …"), nên mô tả không được ghi đè cột.
3. Nếu không, mô tả nhắc đúng một dự án đã biết → gán dự án đó.
   - Áp cho 679 trong 1.745 tin không có tên dự án; 203 tin nhắc ≥ 2 dự án thì không gán.
4. Còn lại → đơn vị = (đường × phường), như nhà đất.
5. Sau khử trùng lặp, mỗi nhóm lấy dự án xuất hiện nhiều nhất trong các tin của nhóm, tính sau bước 1–4.

**Kiểm tay** (mẫu 4, file `cache/w4/chung_cu/cc_doc_du_an.txt`):
- 30 tin "văn bản chỉ nhắc dự án khác", seed 44.
- Nhãn: "cột sai", "cột đúng, văn bản nhắc dự án lân cận", "không rõ".
- **Quy tắc ghi trước:**
  - Luật gán ở trên chọn đúng (so với nhãn tay, bỏ "không rõ") ở ≥ 80% số tin → dùng luật.
  - Dưới 80% → sửa luật (chỉ đổi thứ tự ưu tiên giữa tiêu đề và cột) rồi đọc thêm 30 tin mới. Dừng báo người dùng nếu vẫn không đạt.

## 3. Khử trùng lặp, luật mới cho chung cư

**Luật A cũ** (như nhà đất: mô tả chuẩn hóa giống hệt ≥ 50 ký tự, hoặc cùng (đường, phường, giá, diện tích)) loại 48,6% số tin (19.690 → 10.116).
- **Gộp nhầm có hệ thống:** 5.006 tin không có tên đường được nối với nhau chỉ theo (phường, giá, diện tích). Hai căn ở hai dự án khác nhau trong cùng phường, cùng giá và cùng diện tích bị gộp làm một.
- 30,2% số nhóm A (≥ 2 tin) có ≥ 2 tên dự án khác nhau; 6,1% có ≥ 2 số phòng ngủ khác nhau.
- Nhóm lớn nhất có 114 tin.

**Hai luật ứng viên:**
- **B′ (ít gộp):** nối hai tin khi
  - (B1) cùng tiêu đề chuẩn hóa (khác rỗng), cùng giá, cùng diện tích; hoặc
  - (B2) cùng mô tả chuẩn hóa giữ chữ số (≥ 50 ký tự) và diện tích lệch dưới 1 m².
  - Không đòi cùng đơn vị, để bắt được bản sao ghi hai tên dự án khác nhau.
- **C (gộp nhiều hơn):** B′ cộng (C3) cùng đơn vị dự án, cùng giá, cùng diện tích. Tức luật A, nhưng thay "tên đường" bằng "đơn vị dự án" và bỏ khóa nối theo tên đường trống.

| | Còn lại | Loại | Nhóm có ≥ 2 tên dự án | Nhóm có ≥ 2 số phòng ngủ | Nhóm lớn nhất |
|---|---|---|---|---|---|
| A (cũ) | 10.116 | 48,6% | 1.173 | 239 | 114 |
| B′ | 13.655 | 30,7% | 991 | 24 | 25 |
| C | 9.510 | 51,7% | 711 | 193 | 114 |

- Các nhóm B′ có ≥ 2 tên dự án đa số là một tin bị gắn sai dự án, không phải gộp nhầm (mục 2; mẫu 3 sẽ kiểm).
- **Vì sao nghiêng về B′:** fold và tập kiểm tra cuối chia theo nhóm dự án (mục 4). Bản sao chưa gộp vẫn nằm cùng phía, không rò rỉ giữa phần học và phần kiểm tra; cái giá chỉ là trọng số lệch. Gộp nhầm thì làm mất tin thật.

**Kiểm tay** (`cache/w4/chung_cu/cc_doc_khu_trung.txt`; nhãn cả nhóm: "cùng căn", "khác căn", "không rõ"):
- **Mẫu 1:** 30 nhóm C bị B′ tách, tức chỉ nối qua (đơn vị, giá, diện tích); seed 42.
  - Quy tắc: "khác căn" ≤ 3/30 → dùng C. Ngược lại → dùng B′.
- **Mẫu 2:** 30 nhóm B′ (≥ 2 tin), seed 42.
  - Quy tắc: "khác căn" > 3/30 → B1 phải thêm điều kiện cùng số phòng ngủ (khi cả hai tin có), rồi đọc lại 30 nhóm mới.
- **Mẫu 3:** 20 nhóm B′ có ≥ 2 tên dự án, seed 43. Ghi thêm "tên biến thể của cùng dự án" hay "hai dự án khác nhau".
  - Quy tắc: "khác căn" > 4/20 → B1 và B2 phải thêm điều kiện cùng phường.
- Mỗi nhóm giữ tin mới nhất (như nhà đất).
- Chỉ đọc tiêu đề, mô tả, giá, diện tích, ngày, dự án, đường, phường, số phòng ngủ.

## 4. Đơn vị, nhóm, fold, tập kiểm tra cuối

**Đơn vị** = dự án sau đối chiếu (mục 2); tin không gán được dự án thì đơn vị = (đường × phường).
- Theo B′: 60 dự án ≥ 10 tin, chứa 99,3% số tin có tên dự án.
- Dự án lớn nhất chiếm 6,2% số tin; 10 dự án lớn nhất chiếm 53,3%.
- Phần không có dự án gồm 168 đơn vị (đường × phường), 10 đơn vị có ≥ 10 tin.

**Nhóm tài sản** (trên dữ liệu sau khử trùng lặp, như khóa (i)–(iii) của nhà đất):
- Nối hai tin khi (tiêu đề, giá, diện tích) trùng, hoặc (tiêu đề, diện tích, đơn vị) trùng.

**Nhóm dự án** (như nhóm đơn vị của nhà đất) = thành phần liên thông nối các đơn vị qua nhóm tài sản. Tin nối với nhau không thể nằm ở hai fold khác nhau.

**Fold** (trên phần CV; dùng `greedy_folds` của `src/lib/p1_lib.py`):

| Cột | Gom theo | Vai trò |
|---|---|---|
| `fold_du_an_s42` | nhóm dự án | **chính và duy nhất cho phép so**: dự án chưa thấy |
| `fold_du_an_s43`…`s46` | nhóm dự án | dự phòng, không dùng cho phép so (như PROTOCOL 7.1) |

Bản 2 bỏ kịch bản ngẫu nhiên: luật B′ giữ lại bản sao, nên khi chia ngẫu nhiên thì bản sao của cùng một căn rơi vào cả phần học lẫn phần kiểm tra, tức bị rò. Không dựng fold phường hay fold thời gian.

**Tập kiểm tra cuối** (dựng và khóa TRƯỚC KHI học bất kỳ mô hình nào; ghi vào decision_log):
- **Chọn theo nhóm dự án**, phân tầng theo quận.
  - Mỗi quận: mục tiêu 15% số tin, trần 20%.
  - Duyệt nhóm dự án theo thứ tự ngẫu nhiên (seed 42), giống thuật toán của `src/w2/p1_groups_folds.py`, nhưng tầng là quận thay vì phường. Ở cấp phường mỗi phường chỉ có vài dự án.
- Số tin theo quận (B′): Sơn Trà 4.087, Hải Châu 3.322, Ngũ Hành Sơn 2.772, Cẩm Lệ 2.223, Liên Chiểu 1.077, Thanh Khê 174.
  - Thanh Khê nhỏ, nên có thể không chọn được nhóm nào; ghi rõ nếu vậy.
- **Tin đã đọc tay** (mẫu 1–4, khoảng 250 tin) không được vào tập khóa.
  - Không loại cả dự án chứa tin đó, vì làm vậy sẽ loại gần hết các dự án lớn.
  - Thay vào đó: tin đã đọc tay thuộc nhóm dự án được chọn vào tập khóa thì **bỏ hẳn** (không vào tập khóa, không vào phần CV). Báo số tin bị bỏ.
- **Đường dẫn (đã duyệt):** `data/lockbox/chung_cu_lockbox_ids.csv` (cột: dòng trong `df_scope_cc`, `raw_row`, nhóm dự án, quận).
  - Quy tắc như tập khóa nhà đất: sau khi dựng thì không mở, không đọc nội dung, không chuyển; chỉ đọc cột id để loại khỏi phần CV.
  - Ghi md5 của file vào decision_log và commit ngay sau khi dựng.
- **Báo:** số tin và số nhóm của tập khóa; tỉ lệ theo quận và theo tháng; số dự án ≥ 10 tin nằm trong tập khóa.
- Assert: không tin nào vừa ở tập khóa vừa ở phần CV; không nhóm dự án nào trải hai phía.

## 5. Đặc trưng

### 5.1 Cột gốc
ln(diện tích), số phòng ngủ (91,2% có), số phòng tắm (84,8%), hướng nhà (53,2%), hướng ban công (50,4%), tháng đăng.
- Bỏ số tầng của tòa (0,3%), mặt tiền, độ rộng đường (gần như trống ở chung cư).

### 5.2 Regex riêng cho chung cư

| Đặc trưng | Độ phủ (B′, 13.655 tin) |
|---|---|
| Tầng của căn: số ("tầng 12") | 26,6% |
| Tầng của căn: chữ ("tầng cao/trung/thấp") | 23,7% |
| View biển | 21,4% |
| View sông | 28,3% |
| View thành phố/pháo hoa/núi/cầu | 14,6% |
| Pháp lý: sổ hồng/sổ đỏ | 27,7% |
| Pháp lý: sở hữu lâu dài | 44,0% |
| Pháp lý: 50 năm | 3,1% |
| Pháp lý: HĐMB | 5,1% |
| Nội thất đầy đủ/cao cấp | 25,2% |
| Bàn giao thô/cơ bản | 4,8% |
| Căn góc | 10,8% |
| Studio | 12,5% |
| Duplex/penthouse/thông tầng | 11,3% |
| Condotel/officetel | 0,8% |
| Đang cho thuê/dòng tiền | 15,1% |
| Bán từ chủ đầu tư (chiết khấu/trả góp/thanh toán theo tiến độ) | 35,4% |

- Tầng của căn: số tầng (1–60) và nhóm (thấp ≤ 5 / trung / cao ≥ 15, hoặc theo chữ); thiếu thì để NaN.
- **Đo độ chính xác trước khi dùng** (phép đo, như T7): LLM gán nhãn tay 50 tin (seed 42, phần CV) cho tầng, view, pháp lý, nội thất; báo precision/recall.
  - Đặc trưng có precision < 0,8 thì sửa regex một lần, rồi bỏ nếu vẫn không đạt.
- Không có cột LLM cho chung cư (bộ 1.000 tin bóc tách cũ không gồm chung cư).

### 5.3 Vị trí (ở cấp dự án)
Có hai nguồn tọa độ; mục 6b so hai nguồn này với nhau.
- **Nguồn (a), cấp đường/phường, như nhà đất:**
  - Tin có tên đường và (đường × phường) có trong `data/interim/units_geom_p1.gpkg` → điểm của đơn vị đó, tức trung bình các điểm cách 250 m dọc đường trong phường (như `src/w2/p1_unit_xy.py`).
  - Không có → trung bình phường (như tin mức phường của nhà đất), kèm cờ `xy_muc_phuong`.
  - OSM và ảnh của nguồn (a) lấy đúng bảng cấp đơn vị và cấp phường đã có của nhà đất (`osm_features_unit_p1`, `osm_features_ward_p1`, ảnh theo điểm đơn vị). Không tính mới.
- **Nguồn (b), dự án định vị tay:**
  - Dự án có trong file tọa độ của người dùng → điểm dự án.
  - Còn lại → nguồn (a).
  - OSM (53 cột như `OSM_P1`) **tính lại tại điểm dự án**, cùng mã và tham số của `src/w2/p1_osm_features.py`, chỉ đổi điểm đầu vào. Mỗi dự án là một điểm, không lấy nhiều điểm dọc đường.
  - Ảnh Sentinel-2 (như `SAT_P1`) **tính lại tại điểm dự án**, cùng encoder, cửa sổ 2,24 km và PCA đã khớp của `src/w2/p1_sat_features.py` (chiếu bằng PCA cũ, không khớp lại).
  - Ảnh 0,6 m chỉ dùng cục bộ; không nằm trong spec này.
- **Cập nhật 24/11/2026 (decision_log điểm 265–280): nguồn (b) là tọa độ TỰ ĐỘNG, không định vị tay.**
  - Ba bậc: (1) tên dự án có trong OSM trên máy; (2) giao lộ nhắc trong tin; (3) không qua hai bậc trên → giữ nguồn (a).
  - Cách tính OSM và ảnh tại điểm (b): decision_log điểm 275. Bậc cuối và quy tắc: điểm 276. Độ nhạy chỉ bậc 1: điểm 277. Bỏ dự án có tin ghi nhầm đường/phường: điểm 278.
  - **Giới hạn (ghi vào báo cáo):** tọa độ dự án là tự động, gần đúng. Bậc 2 lệch tòa thật khoảng vài chục đến vài trăm mét. Nếu d1–d3 không cải thiện, chưa loại được khả năng tọa độ chính xác sẽ giúp.
- **Thang c3–c6 (mục 6) dùng nguồn (b)**, tức tọa độ tốt nhất có được. Nguồn (a) chỉ dùng cho phép so ở mục 6b.
- **Mức giá khu vực trong fold:** mã hóa mục tiêu theo phường và quận (như `location_features_p1`). Ở kịch bản dự án chưa thấy, cấp dự án không có cho tin kiểm tra; đó đúng là bản chất bài toán.

## 6. Mô hình cần chạy (so với chuỗi v0 → v6 của nhà đất)

Tham số `PARAMS_V4` cho c0–c5; c6 dùng `V6_PARAMS` cố định, **không tìm tham số lại**.

| Bậc | Cột | Tương ứng nhà đất | Loại phép so |
|---|---|---|---|
| c0 | cột gốc (5.1) | v0 | mốc |
| c1 | c0 + regex chung cư (5.2) | v1/v2 (regex) | QĐ: c1 − c0 |
| c2 | c1 + mức giá khu vực trong fold | v2 | QĐ: c2 − c1 |
| c3 | c2 + tọa độ dự án | v3 | QĐ: c3 − c2 |
| c4 | c3 + OSM quanh dự án | v4 | QĐ: c4 − c3 |
| c5 | c4 + ảnh Sentinel-2 | v5 | PT: c5 − c4 |
| c6 | c4 với `V6_PARAMS` | v6 | QĐ: c6 − c4 |

- **Kịch bản chính:** `fold_du_an_s42`; bootstrap 1.000 lần theo nhóm dự án.
  - Chỉ có khoảng 90 dự án và 168 đơn vị đường × phường, nên KTC sẽ rộng hơn nhà đất. Phải ghi rõ khi báo.
- **Luật giữ/bỏ:** như PROTOCOL 7.2. KTC 95% của ΔR² ở s42 không chứa 0; thành phần tốn kém (tọa độ định vị tay, OSM, ảnh) cần thêm ΔR² ≥ 0,005.
- **Chỉ kịch bản chính** (bản 2): 5 phép quyết định + 1 phép phân tích = 6 phép.
- **So với nhà đất:** đặt cạnh nhau R², ΔR² từng bậc, MdAPE và RMSE thang log.
  - R² không so trực tiếp được vì phương sai của y ở chung cư nhỏ hơn: độ lệch thang log của chung cư là −0,74, khoảng giá/m² p5–p95 là 37,5–118,9 triệu so với 28,1–263,2 của nhà đất (việc 1).
  - Báo kèm phân rã sai số giữa/trong đơn vị (G*, như T11b) với đơn vị = dự án.
- **Ngoài phạm vi spec này:** mô hình chung cho nhà đất và chung cư; tinh chỉnh tham số; LLM bóc tách cho chung cư; kịch bản ngẫu nhiên.

## 6b. Phép thử chính của hướng chung cư: vị trí chính xác hơn có giúp không (thêm ở bản 2)

**Câu hỏi.** Nhà đất chỉ có vị trí cấp đường/phường. Với chung cư, tọa độ dự án định vị tay có làm dự đoán tốt hơn rõ rệt không?

**Cách đo.** Cùng mô hình, cùng cột, cùng tham số `PARAMS_V4`, cùng fold `fold_du_an_s42`. Hai bản chỉ khác nguồn tọa độ: (a) cấp đường/phường, (b) dự án định vị tay (mục 5.3).
- Mỗi bản học trên toàn phần CV. Với tin không thuộc dự án đã định vị, hai bản có đầu vào giống hệt nhau.
- **Tập so E:** các tin phần CV thuộc dự án đã định vị (dự kiến khoảng 87% số tin).
- **Bootstrap:** 1.000 lần, theo nhóm dự án, chỉ trên E, theo cặp (cùng mẫu rút cho hai bản).

| Mã | So | Loại |
|---|---|---|
| d1 | c3(b) − c3(a): chỉ tọa độ | QĐ |
| d2 | c4(b) − c4(a): tọa độ + OSM tính lại tại điểm dự án | QĐ |
| d3 | c5(b) − c5(a): thêm ảnh Sentinel-2 tính lại tại điểm dự án | PT |

**Quy tắc kết luận** (ghi trước, cho từng phép, trên E):
- KTC 95% của ΔR² nằm hẳn trên 0 **và** ΔR² ≥ 0,005 → "vị trí dự án chính xác hơn giúp dự đoán". Định vị tay là thành phần tốn kém, nên cần ngưỡng 0,005 như PROTOCOL 7.2.
- KTC nằm hẳn trên 0 nhưng ΔR² < 0,005 → "có giúp nhưng dưới ngưỡng đáng công".
- KTC chứa 0 → "không phân biệt được với vị trí cấp đường/phường".
- KTC nằm hẳn dưới 0 → "làm kém".
- Kết luận chung của hướng chung cư dựa trên d2. Nếu d1 và d2 ngược chiều, ghi rõ.

**Độ nhạy theo mức chắc chắn của tọa độ** (decision_log điểm 253):
- Cột `ghi_chu` của file tọa độ ghi "chắc" hoặc "tương đối".
- d1–d3 chạy trên **toàn bộ** dự án đã định vị.
- Một phép độ nhạy chạy lại d1–d3 chỉ trên tin thuộc dự án "chắc" (cùng mô hình đã học, chỉ thu hẹp tập so). Báo kèm; không đổi quy tắc kết luận; không tính thêm phép thử.

**Báo kèm** (mô tả, không kiểm định):
- ΔR² trên toàn phần CV và ΔMdAPE.
- Khoảng cách giữa điểm (a) và điểm (b) của từng dự án: trung vị và p90 (m); số dự án mà (a) chỉ ở mức phường.
- ΔR² trên E tách theo hai nhóm: (a) cấp đường so với (a) chỉ ở mức phường.

**Giới hạn.**
- Ở kịch bản dự án chưa thấy, tọa độ chỉ giúp được qua các dự án lân cận đã có ở phần học. Với khoảng 60 dự án, mỗi fold học trên khoảng 48 dự án.
- Nguồn (a) lấy trung bình nhiều điểm dọc đường, còn nguồn (b) chỉ có một điểm. Phép so đo cả độ chính xác lẫn cách lấy mẫu điểm. Đây đúng là câu hỏi thực tế: có nên bỏ công định vị tay hay không.

**Số phép thử** của toàn hướng chung cư: 6 (mục 6) + 3 (mục 6b: 2 QĐ, 1 PT) = **9**, đưa tổng từ 26 lên **35**.

## 6c. Hạn chế: tin quảng cáo mở bán của chủ đầu tư (decision_log điểm 245)

- Nhiều tin là quảng cáo mở bán hoặc giỏ hàng của chủ đầu tư. Giá và diện tích ghi trong đó chỉ là mức đại diện ("giá chỉ từ …"), không phải của một căn cụ thể. Mẫu 1 cho thấy nhiều nhóm "không rõ" thuộc loại này.
- **Không loại:** chỉ gắn cờ `co_quang_cao` và đếm tỉ lệ.
  - Regex ghi trước: "mở bán", "booking", "giỏ hàng", "ra mắt", "nhận đặt chỗ", "giá (chỉ) từ", "quỹ căn", "suất ngoại giao".
- **Hệ quả:** phần sai số do tin quảng cáo không tách được khỏi sai số của mô hình. R² của chung cư nên đọc cùng tỉ lệ này.
- Cờ không là đầu vào của c0–c6 (như cờ chất lượng của nhà đất).

## 7. File để người dùng định vị tay

**Bản 2 (decision_log điểm 252):** `data/labels/w4/cc_du_an_can_dinh_vi.csv` (vào git), theo dự án đã gán lại.
- Gồm mọi dự án ≥ 10 tin, kể cả dự án thuộc tập khóa (để chấm ở tuần 6).
- Không có giá, sai số hay dấu hiệu dự án nào thuộc tập khóa.
- Thêm cột `thay_doi` so với bản đầu.
- Điền xong lưu thành `data/labels/w4/cc_du_an_toa_do.csv`. Cột `ghi_chu` ghi mức chắc chắn "chắc" / "tương đối".

**Bản đầu** (giữ ở `cache/w4/chung_cu/cc_du_an_dinh_vi_ban1.csv`):

`cache/w4/chung_cu/cc_du_an_dinh_vi.csv`: 60 dự án ≥ 10 tin (theo B′), chứa 11.824 tin (86,6%).
- **Cột có sẵn:** mã dự án (DA001…), tên chuẩn hóa, tên phổ biến, các biến thể tên kèm số tin, số tin theo B′ và theo C, phường/quận/đường phổ biến nhất, tên gần giống (13 dự án có).
- **Cột trống:** `vi_do`, `kinh_do`, `nguon`, `ghi_chu`.
- Ngưỡng 10 tin tính theo B′, luật gộp ít hơn, nên danh sách là tập lớn nhất có thể cần.
- Đếm theo cột `project_name` trước đối chiếu (mục 2); số tin mỗi dự án sẽ đổi chút sau đối chiếu.
- File trống đang nằm trong `cache/`. **Khi điền xong, lưu ở `data/labels/w4/cc_du_an_toa_do.csv` và đưa vào git** (bản 2). Tên dự án bất động sản là thông tin công khai, không thuộc ràng buộc "dự án nội bộ".
- Từ bản 2, file nhãn và bảng kết quả của chung cư được ghi tên dự án bất động sản. Mẫu đọc tay có nội dung tin vẫn để ở `cache/`, như nhà đất.

## 8. Chi phí ước tính
- Gán nhãn mẫu 1–4 khoảng 110 nhóm/tin: 1–1,5 giờ đọc.
- Phễu, nhóm, fold, tập khóa: vài phút.
- Regex và nhãn tay 50 tin: khoảng 1 giờ.
- OSM quanh 60–90 điểm: vài phút.
- Ảnh Sentinel-2 quanh dự án: khoảng 30 phút (dùng lại pipeline).
- 12 lượt LightGBM trên khoảng 11 nghìn tin: dưới 15 phút.

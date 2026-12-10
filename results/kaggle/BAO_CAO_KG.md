# Tọa độ từng căn có giúp đoán giá hơn tọa độ cấp đơn vị không: tin rao TP. HCM (dữ liệu Kaggle)

Ngày 29/11/2026. Prompt gốc: `docs/kaggle/PROMPT_PHIEN_BA.md`. Bản 2 (bỏ cổng Phần 1, thêm phép tự kiểm): `docs/kaggle/PROMPT_PHIEN_BA_V2.md`. Mọi bước có mô hình đều được ghi trong nhật ký `docs/kaggle/NHAT_KY_KG.md` (mục NK1–NK8) **trước khi chạy**.

Thiết kế đã đổi ba lần sau khi thấy số, mỗi lần đều ghi trước khi chạy bước tiếp theo:

| Lần | Thấy số gì | Đổi thiết kế thế nào |
|---|---|---|
| 1 (NK6) | Phần 1 | Bỏ cổng AUC |
| 2 (NK7) | K6 không đạt | Thêm phép kiểm độ ổn định theo seed |
| 3 (NK8) | Kết quả kiểm theo seed | Đổi mốc chính của K2 từ (B,U) sang (B,E_xáo) |

Mục 5 tách rõ kết luận nào theo luật ban đầu và kết luận nào theo luật đổi sau.

Khoảng tin cậy 95% (KTC) lấy bằng bootstrap 1.000 lần theo đơn vị (seed 42), trừ khi ghi khác. Kịch bản chấm là "đơn vị chưa thấy": GroupKFold 5 fold theo đơn vị.

## 1. Dữ liệu

**Câu hỏi.** Bộ dữ liệu Kaggle có bao nhiêu tin nhà đất TP. HCM có tọa độ dùng được?

**Đã làm.**
- File `VN-real-estate-Apr-Sept-2025.csv` (236.226 dòng) được chuyển vào `data/external/kaggle_vn/`, không đưa vào git.
- Không đọc cột mô tả và bốn cột về người đăng. Tiêu đề chỉ dùng để lọc tin cho thuê và kiểm đơn vị giá, không in ra.
- "TP. HCM cũ" là đa giác ranh giới năm 2023 (Kontur, trước sáp nhập 01/07/2025). Không dùng hình chữ nhật bao, vì hình đó chứa cả phần lớn Bình Dương cũ.
- Script `src/kaggle/kg0_pheu.py`.

**Kết quả.**

| Bước | Còn lại | Bị loại |
|---|---|---|
| Toàn bộ file | 236.226 | |
| TP. HCM (mới) | 72.442 | 163.784 |
| Có tọa độ | 21.698 | 50.744 |
| Tọa độ nằm trong TP. HCM cũ | 11.198 | 10.500 |
| Đất hoặc Nhà riêng | 10.979 | 219 |
| Tin bán | 10.943 | 36 |
| Giá/m² trong [0,5; 1.500] triệu đồng | 10.878 | 65 |
| Khử trùng lặp (mã tin, rồi tọa độ + diện tích + giá) | 10.473 | 405 |

Phạm vi cuối gồm 10.473 tin (5.632 Đất, 4.841 Nhà riêng) ở 113 phường/xã, cập nhật từ 14/08 đến 13/09/2025. Người đăng tự khai vị trí ở 7.125 tin: 4.438 tin "Đường chính" (mặt đường) và 2.687 tin "Trong hẻm".

Giá tính bằng triệu đồng. Kiểm trên 6.532 tiêu đề có ghi "x tỷ": giá chia 1.000 rồi chia x có trung vị đúng 1,000. Giá/m² trung vị là 48,5 triệu đồng.

## 2. Phần 1: tọa độ có phải của từng căn không (thiết kế gốc)

**Câu hỏi.** Nếu tọa độ là vị trí thật của từng căn, nhà mặt đường phải nằm sát đường có tên, còn nhà trong hẻm nằm xa hơn. Khoảng cách tới đường có tên gần nhất có tách được hai nhóm này không?

**Đã làm.**
- Tải lớp đường của OSM qua Overpass: 12 truy vấn, lưu ở `data/external/osm_kaggle/`.
- Đo khoảng cách từ mỗi tin tới đường có tên gần nhất.
- AUC đo khả năng tách hai nhóm: xác suất một tin trong hẻm nằm xa đường có tên hơn một tin mặt đường. 0,5 nghĩa là không tách được gì.
- Luật đặt trước: AUC gộp ≥ 0,70 thì đi tiếp; 0,60–0,70 thì dừng và hỏi; dưới 0,60 thì dừng hẳn.
- Script `src/kaggle/kg2_phan1.py`; hình `figures/fig_kg_p1_khoang_cach.png`.

**Kết quả.**

| Nhóm | AUC, khoảng cách tới đường có tên [KTC theo tin] | Trung vị khoảng cách: Đường chính / Trong hẻm |
|---|---|---|
| Gộp (4.438 / 2.687 tin) | **0,436** [0,422; 0,451] | 18,7 m / 13,4 m |
| Đất | 0,545 [0,524; 0,565] | 46,3 m / 65,0 m |
| Nhà riêng | 0,491 [0,472; 0,509] | 9,3 m / 8,7 m |

Theo luật, phép đo dừng ở đây. Nguyên nhân nằm ở mục 3.

**Đúng hay sai so với ước đoán.**
- AUC ước 0,65–0,85: sai.
- Trung vị khoảng cách của nhóm Đường chính ước 5–25 m: đúng (18,7 m).
- Trung vị của nhóm Trong hẻm ước 30–120 m: sai (13,4 m).

## 3. Thiết kế Phần 1 sai giả định

**Giả định sai.** Phần 1 coi "đường có tên" là đường mà nhà mặt đường nằm trên đó. Ở TP. HCM điều này không đúng: OSM đặt tên cho rất nhiều hẻm (dạng "Hẻm 123 …"). Trong 67.079 đoạn đường có tên, có 30.754 đoạn là hẻm (tên bắt đầu bằng Hẻm/Kiệt/Ngõ/Ngách/HXH). Vì vậy một tin nằm sát hẻm cũng bị tính là "sát đường có tên", và AUC 0,436 phản ánh lỗi thiết kế chứ không cho biết tọa độ chính xác đến đâu.

**Số đo thêm.** Có ba nguồn số:
- Bản nhạy bỏ hẻm đã khai báo trước (NK3).
- Đếm tên đường gần nhất, làm sau khi thấy AUC (NK4), nên chỉ là số mô tả.
- Hai số đo của bản 2 (NK6, `src/kaggle/kg3_don_vi.py`).

| Chỉ số | Gộp | Đất | Nhà riêng |
|---|---|---|---|
| AUC, khoảng cách tới mọi đường có tên (phép đã khai báo) | 0,436 | 0,545 | 0,491 |
| AUC, khoảng cách tới đường có tên **không phải hẻm** | 0,582 [0,568; 0,596] | 0,608 | 0,672 |
| AUC của `gan_hem` (đường có tên gần nhất là hẻm, 0/1) | **0,692** [0,682; 0,703] | 0,614 | 0,683 |
| Tỉ lệ `gan_hem` = 1: Trong hẻm / Đường chính | 55,3% / 16,9% | 32,2% / 9,4% | 66,0% / 29,5% |

Số đo thêm thứ hai: với 2.559 tin có tên đường trong cột `Location` và có đường OSM cùng tên, khoảng cách từ tọa độ tới đường đó có trung vị 67,9 m. 44,5% tin nằm trong vòng 50 m. Tách theo nhóm: Đường chính trung vị 48,5 m (50,4% dưới 50 m), Trong hẻm trung vị 89,2 m (32,3% dưới 50 m).

Ước đoán của bản 2 cho `gan_hem` là AUC 0,65–0,75: **đúng** (0,692).

**Kết luận của Phần 1.** Chưa xác nhận được tọa độ là tọa độ từng căn. Phép thử đã khai báo không đo đúng điều cần đo. Bản đo thêm cho thấy tọa độ có thông tin dưới cấp tên đường: tin tự khai trong hẻm nằm sát một hẻm có tên nhiều gấp 2,2 (Nhà riêng) đến 3,4 lần (Đất) tin tự khai mặt đường. Bản 2 vì vậy bỏ cổng Phần 1 và chạy Phần 2 với phép tự kiểm (mục 4).

## 4. Thiết kế lại sau Phần 1

**Câu hỏi.** Khi biết tọa độ của từng tin, đặc trưng bản đồ có giúp đoán giá hơn tọa độ cấp đơn vị không?

**Đã làm (NK6, ghi trước khi dựng đơn vị).**

*Đơn vị.* Đơn vị = đường có tên **không phải hẻm** gần nhất (trong 300 m) × phường lấy từ `Location`. Tin cách đường hơn 300 m thì đơn vị là cả phường. Chỉ dùng tọa độ, không dùng giá. Kết quả: 2.522 đơn vị; trung vị 2 tin/đơn vị, lớn nhất 133; 9,1% tin thuộc đơn vị mức phường.

*Tập khóa.* Giữ riêng 20% đơn vị, phân tầng theo số tin, seed 42: 505 đơn vị, 1.920 tin. Tập này được commit kèm md5 `2d4a0c0b…` trước mọi mô hình. Phần CV còn 8.553 tin, 2.017 đơn vị.

*OSM.* 28 cột cùng mã và bán kính với Đà Nẵng: đếm POI theo 9 nhóm trong 500 m và 1.000 m; khoảng cách tới trường, bệnh viện, chợ, sông, mặt nước, chợ Bến Thành và sân bay Tân Sơn Nhất; tổng độ dài đường trong 250 m và 500 m. Không có biển, bãi tắm, công trình, sử dụng đất. Nguồn: POI và nước trích từ PBF Geofabrik 28/11/2026, chỉ đọc file đó; đường lấy từ Overpass.

*Bốn cấp vị trí.* Mỗi cấp gồm tọa độ x, y cộng 28 cột OSM tính tại điểm tương ứng:
- **P:** tâm phường.
- **U:** tâm đơn vị (trung bình tọa độ các tin trong đơn vị).
- **E:** tọa độ của chính tin.
- **E+:** như E, thêm 4 đặc trưng vi mô tính từ bản đồ:
  - `gan_hem`: đường có tên gần nhất là hẻm;
  - khoảng cách tới đường có tên không phải hẻm;
  - khoảng cách tới đường lớn;
  - cấp của đường không phải hẻm gần nhất.
- **E_xáo (phép giả):** tọa độ được hoán vị ngẫu nhiên giữa các tin trong cùng đơn vị.

*Hai họ cột nền.* Mô hình là LightGBM với tham số `PARAMS_V4`. Mức giá phường được mã hóa mục tiêu trong fold, theo kiểu `location_features_p1`.
- **B:** diện tích, loại hình, `Width`, `Length`, `Bedrooms`, `Floors`, `Direction`, mức giá phường.
- **B+D:** B cộng ba cột vị trí do người đăng khai: `Position`, `Alley Width`, `Road Type`.

**Hai lần sửa thiết kế sau khi thấy số.**

*NK7, sau khi K6 không đạt.* Luật NK6 yêu cầu |(B,E_xáo) − (B,U)| ≤ 0,005, nhưng ở họ B đo được +0,0107 [+0,0020; +0,0185]. Kiểm thêm qua 5 seed (42–46; mỗi seed đổi cả cách chia fold, seed mô hình và cách xáo):
- K6 họ B dương ở 5/5 seed, trung bình +0,0112; họ B+D trung bình +0,0059. Kết quả này không phải dao động do seed.
- Giải thích 1 (U thua vì cây "học thuộc" danh tính đơn vị) được kiểm bằng (B,U_nhiễu): tâm đơn vị cộng nhiễu đều trong bán kính bằng độ tản thực (trung vị 228 m). Kết quả (B,U_nhiễu) − (B,U) trung bình chỉ −0,0018. Theo luật NK7, giải thích 1 **không được chấp nhận**.

*NK8, quyết định của người dùng.*
- K2 chính đổi thành (B,E) − (B,E_xáo) và (B+D,E) − (B+D,E_xáo).
- (B,E) − (B,U) chỉ còn là số phụ. K1 và K5 (so với U) đọc thận trọng.
- Phép mô tả U_medoid: thay tâm đơn vị bằng tọa độ của **tin có thật** gần tâm nhất.

| Phép (trung bình 5 seed) | ΔR² |
|---|---|
| (B,E_xáo) − (B,U) (K6) | +0,0112 |
| (B,U_nhiễu) − (B,U) | −0,0018 |
| (B,U_medoid) − (B,U) | +0,0090 |
| (B,E_xáo) − (B,U_medoid) | +0,0022 |

Đọc: tâm đơn vị là chỗ đặt OSM kém, vì có thể rơi vào nơi không có nhà. Chỉ cần thay bằng vị trí một tin thật là lấy lại khoảng 80% mức K6. Như vậy E_xáo mang thông tin **cấp đơn vị** tốt hơn U, không mang thông tin cấp căn. Vì thế mốc đúng để đo giá trị của việc gắn đúng tọa độ cho từng căn là E_xáo: hai mô hình có cùng tập điểm thật, chỉ khác điểm có gắn đúng căn hay không.

Script: `src/kaggle/kg3_don_vi.py`, `kg4_osm_pbf.py`, `kg5_osm_diem.py`, `kg6_mo_hinh.py`, `kg8_on_dinh.py`, `kg8b_medoid.py`, `kg9_k1_k6.py`, `kg7_tap_khoa.py`.

## 5. Phần 2: kết quả

**Kết quả trên phần CV (8.553 tin, seed 42).** R² từng mô hình:

| Họ | P | U | E_xáo | E | E+ |
|---|---|---|---|---|---|
| B | 0,8216 | 0,8343 | 0,8450 | 0,8601 | 0,8764 |
| B+D | 0,8494 | 0,8599 | 0,8632 | 0,8755 | 0,8850 |

Các phép so trên CV và trên tập khóa:

| Phép so | CV: ΔR² [KTC] | CV: ΔMdAPE (điểm %) | Tập khóa: ΔR² [KTC] |
|---|---|---|---|
| **K2 chính, họ B**: (B,E) − (B,E_xáo) | **+0,0152** [+0,0090; +0,0208] | −1,05 [−1,82; −0,29] | **+0,0179** [+0,0082; +0,0278] |
| **K2 chính, họ B+D**: (B+D,E) − (B+D,E_xáo) | **+0,0123** [+0,0068; +0,0177] | −0,84 [−1,44; −0,23] | **+0,0149** [+0,0064; +0,0233] |
| K2 chính, họ B, đơn vị ≥ 2 tin | +0,0168 [+0,0096; +0,0234] | −1,13 | +0,0194 [+0,0084; +0,0299] |
| K2 chính, họ B+D, đơn vị ≥ 2 tin | +0,0137 [+0,0074; +0,0201] | −0,73 | +0,0157 [+0,0066; +0,0248] |
| K2 phụ: (B,E) − (B,U) | +0,0259 [+0,0137; +0,0366] | −1,10 | +0,0156 [+0,0051; +0,0265] |
| K1*: (B,U) − (B,P) | +0,0127 [+0,0031; +0,0236] | −1,04 | (không chấm) |
| K3: (B,E+) − (B,E) | +0,0162 [+0,0118; +0,0214] | −1,60 [−2,40; −0,81] | +0,0145 [+0,0066; +0,0245] |
| K4: (B,E+) − (B+D,U) | +0,0165 [+0,0073; +0,0242] | +0,06 | +0,0129 [+0,0033; +0,0229] |
| K4 tỉ lệ: [(B,E+) − (B,U)] ÷ [(B+D,U) − (B,U)] | 164% [131; 200] | | 176% [117; 264] |
| K5*: (B+D,E+) − (B+D,U) | +0,0251 [+0,0171; +0,0327] | −1,52 | +0,0239 [+0,0148; +0,0329] |
| K5 phụ: (B+D,E+) − (B+D,E_xáo) | +0,0218 [+0,0157; +0,0275] | −1,57 | +0,0281 [+0,0192; +0,0382] |
| K6 họ B: (B,E_xáo) − (B,U) | +0,0107 [+0,0020; +0,0185] | −0,05 | (−0,0023, suy từ R²) |
| K6 họ B+D | +0,0033 [−0,0016; +0,0080] | +0,05 | (−0,0042, suy từ R²) |

\* so với U, đọc thận trọng: U không phải mốc trung tính (mục 4). Hình `figures/fig_kg_k_dr2.png`.

Ghi chú về tập khóa (505 đơn vị, 1.920 tin, mở một lần lúc 18:06 ngày 29/11): R² họ B: (B,U) 0,8493, (B,E_xáo) 0,8470, (B,E) 0,8649, (B,E+) 0,8793. R² họ B+D: (B+D,U) 0,8664, (B+D,E_xáo) 0,8622, (B+D,E) 0,8771, (B+D,E+) 0,8903. Trên tập khóa, E_xáo không hơn U ở cả hai họ, khác với phần CV.

**Tách sai số giữa/trong đơn vị (G\*)** trên phần CV. Đơn vị là phần phương sai của ln(giá/m²); số âm là sai số giảm. Hình `figures/fig_kg_k2_phan_ra.png`.

| Phép so | Phần giữa đơn vị | Phần trong đơn vị | Phần trong / tổng phần giảm |
|---|---|---|---|
| (B,E) − (B,E_xáo) | +0,0023 [−0,0009; +0,0052] | **−0,0175** [−0,0231; −0,0118] | 115% |
| (B+D,E) − (B+D,E_xáo) | +0,0021 [−0,0005; +0,0045] | **−0,0143** [−0,0199; −0,0092] | 117% |
| (B,E+) − (B,E_xáo) | −0,0038 | −0,0276 | 88% |
| (B,E) − (B,U) | −0,0164 [−0,0267; −0,0074] | −0,0094 [−0,0156; −0,0036] | 37% |
| (B,E_xáo) − (B,U) | −0,0187 | +0,0080 | (sai số trong đơn vị tăng) |

**Mô tả kèm: hồi quy hiệu ứng cố định đơn vị** (phần CV; sai số chuẩn theo cụm đơn vị). Mức chênh giá/m² của tin Trong hẻm so với tin Đường chính trên cùng đơn vị:
- Đất: **−20,8%** [−27,0; −14,0], với 182 đơn vị có cả hai nhóm (1.682 tin).
- Nhà riêng: **−14,5%** [−18,1; −10,8], với 281 đơn vị (1.607 tin).

Ở Đà Nẵng (phép B) mức chênh là −37%.

**Kết luận.**

- **Theo luật NK8:** cả hai phép K2 chính đều có KTC trên 0, trên phần CV lẫn tập khóa, nên tọa độ của từng tin mang thông tin vị trí dưới cấp đơn vị. Cả mức tăng nằm ở phần sai số **trong** đơn vị. Đây đúng là phần mà mọi đặc trưng cấp đơn vị không chạm tới được.
- Đặc trưng vi mô tính từ bản đồ thêm được +0,016 R² (K3).
- Trong mô hình này, đặc trưng vi mô từ bản đồ còn hơn cả ba cột vị trí do người đăng khai (K4 trên 100%).
- **Theo luật ban đầu (NK6):** phép tự kiểm K6 không đạt, và luật đó yêu cầu dừng. Kết luận trên chỉ có được sau khi đổi mốc so sánh (NK8).

**Đúng hay sai so với ước đoán** (ước đoán mục 6 của bản 1 chép ở đầu nhật ký; ước đoán được ghi khi mốc của K2 còn là U):

| Phép | Ước đoán | Kết quả CV | Đúng/sai |
|---|---|---|---|
| K1 | +0,01 đến +0,05 | +0,0127 | Đúng |
| K2 (mốc U, như khi ước) | 0 đến +0,03; ≥ 50% giảm ở phần trong | +0,0259; 37% ở phần trong | ΔR² đúng; tỉ lệ phần trong **sai** |
| K2 (mốc E_xáo, luật NK8) | như trên | +0,0152; 115% ở phần trong | Đúng (nhưng mốc đổi sau khi ước) |
| K3 | 0 đến +0,02 | +0,0162 | Đúng |
| K4 | 30–80% | 164% | **Sai** (cao hơn nhiều) |
| K5 | 0 đến +0,015 | +0,0251 | **Sai** (cao hơn) |
| K6 | trong ±0,005 | B +0,0107; B+D +0,0033 | **Sai** ở họ B, đúng ở họ B+D |
| Chênh hẻm so với mặt đường, cùng đơn vị | −20% đến −45% | Đất −20,8%; Nhà riêng −14,5% | Đất đúng (sát đầu chênh nhỏ của khoảng); Nhà riêng **sai** (chênh nhỏ hơn ước) |
| `gan_hem` (bản 2) | AUC 0,65–0,75 | 0,692 | Đúng |

**Giới hạn.**
- **Dữ liệu ngắn và hẹp:** chỉ khoảng một tháng (14/08–13/09/2025) và một thành phố. Mẫu nhỏ: 8.553 tin CV, 1.920 tin khóa.
- **Mẫu không ngẫu nhiên:** chỉ có tin đăng sau sáp nhập; tin có tọa độ là tập con không ngẫu nhiên (khoảng 26% số tin TP. HCM).
- **Giá rao,** không phải giá giao dịch.
- **Đơn vị dựng bằng đường gần nhất,** có thể sai với tin trong hẻm vì hẻm có thể thuộc một đường khác với đường lớn gần nhất. 9,1% tin thuộc đơn vị mức phường.
- **Lối rẽ sau khi thấy số:** thiết kế đổi ba lần sau khi thấy kết quả (Phần 1, K6, kiểm theo seed). Mốc chính của K2 được chọn sau khi biết U không trung tính, theo luật ban đầu phép đo đã phải dừng ở K6, và ước đoán K2 được ghi khi mốc còn là U. Tập khóa giảm nhẹ rủi ro này vì nó được giữ riêng từ trước mọi mô hình, chỉ mở một lần, và xác nhận K2 chính ở cả hai họ.
- **Một lần chia fold, một seed mô hình** cho K1–K5 trên CV. Độ ổn định theo seed mới chỉ kiểm cho K6 và U_medoid.
- **Nguồn OSM trộn:** đường lấy từ Overpass, POI và nước lấy từ PBF. Bộ cột ít hơn Đà Nẵng (không có công trình, sử dụng đất).
- **Nhãn "Đường chính / Trong hẻm"** do người đăng tự khai, chưa kiểm tay; 32% tin không khai. Hồi quy hiệu ứng cố định có cùng giới hạn như phép B Đà Nẵng: nhà mặt đường khác nhà trong hẻm ở nhiều mặt không quan sát được.

## 6. Điều này nói gì cho dữ liệu có tọa độ của công ty

**Đã đo.** Trên tin rao TP. HCM, khi so với một mốc có cùng tập vị trí thật của đơn vị, việc gắn đúng tọa độ cho từng tin tăng R² thêm khoảng +0,012 đến +0,018. Mức tăng này đúng trên phần CV và trên tập khóa, ở cả mô hình có và không có khai báo vị trí vi mô. Toàn bộ phần giảm sai số nằm trong đơn vị. Đặc trưng vi mô tính từ bản đồ (gần hẻm, khoảng cách tới đường chính và đường lớn) thêm khoảng +0,015 R² nữa, và vượt cả ba cột vị trí do người đăng khai.

Đo được thêm một điều: tâm hình học của một nhóm tin là chỗ đặt đặc trưng OSM kém. Một điểm có tin thật lấy lại khoảng 80% khoảng cách giữa hai cách.

**Suy luận (chưa đo).** Nếu tọa độ của công ty là tọa độ thửa thật, giá trị có lẽ ít nhất bằng mức đo ở đây, vì tọa độ tin rao còn nhiễu: chưa xác nhận được là tọa độ từng căn. Nhưng điều này chưa kiểm trên dữ liệu giao dịch. Ở đô thị nhiều hẻm như TP. HCM, nên tính đặc trưng vi mô theo mạng đường, có phân biệt hẻm và đường chính. Khi cần một điểm đại diện cho cả nhóm tin, nên dùng vị trí một tin thật chứ không dùng tâm hình học.

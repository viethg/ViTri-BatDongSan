# Spec 7a–7c: điều chế OSM, lọc đặc trưng, ghép mô hình (nhà đất Đà Nẵng, nền v7)

**Bản 2, ĐÃ DUYỆT 25/11/2026** (decision_log điểm 310–316). Các thay đổi so với bản nháp 1 theo quyết định của người dùng:
- chỉ làm 7a-L, 7a-T chuyển sang mục hạn chế;
- thêm việc gộp cách viết của cột hướng nhà vào 7a;
- quy tắc của 7c là (a) và (c);
- đồng ý thứ tự bỏ khi trễ và việc thêm v8 vào danh sách chấm.

Nguồn yêu cầu: các việc đã hứa ở báo cáo tuần 3; người dùng giao ngày 25/11/2026. Hạn: mọi việc phải xong trước 28/11/2026, ngày mở tập khóa.

## 0. Phần chung

### Nền và cách so
- **Nền là v7:** cột `V6` (79 cột) + mức giá khu vực trong fold + 32 cột PCA của vector văn bản đã che; tham số `V6_PARAMS`.
  - Phần CV, `fold_don_vi_s42`: R² 0,8469, MdAPE 13,45%.
  - Code nền: `src/w4/w4_2b_phep_thu.py`; vector ở `cache/w4/2b_vec_che.npy`.
- **Bước 0, trước mọi phép:** chạy lại v7 bằng đường code mới. Dự đoán phải khớp file `results/w2/oof_p1/w4_2b_D_txt__fold_don_vi_s42.parquet` với lệch ≤ 1e-9. Nếu không khớp thì dừng.
- **Chỉ dùng phần CV.** Không đọc gì của tập khóa ngoài cột `tap`.
  - Ngoại lệ: đặc trưng OSM mới ở 7a được tính cho mọi đơn vị và phường, kể cả đơn vị của tập khóa. Các đặc trưng này không dùng y, giống cách đã làm với OSM và ảnh trước đây.
- **So theo cặp với bậc nền ngay trước**, ở kịch bản chính, lần chia s42. Bootstrap 1.000 lần theo nhóm đơn vị, seed 42 (`bootstrap_p1`).
  - Báo R², MdAPE, RMSE thang log, ΔR² kèm KTC 95%.
  - Dự đoán ngoài fold lưu ở `results/w2/oof_p1/w4_7x_…__fold_don_vi_s42.parquet`; ghi thêm dòng vào `results/w2/registry.csv`.

### Thứ tự và số phép thử
- Ba phép quyết định chạy nối nhau. Mỗi phép xây trên bậc cuối cùng được giữ:
  1. 7a (OSM điều chế) so với v7;
  2. 7b (lọc đặc trưng) so với bậc được giữ sau 7a;
  3. 7c (ghép mô hình) so với bậc được giữ sau 7b.
- **Số phép thử: 39 → 42.** Không có phép mô tả nào tính thêm.
- **Thứ tự bỏ khi trễ hạn (ghi trước):** bỏ 7c trước, rồi đến 7b. Phép sau không ảnh hưởng phép trước, nên bỏ bớt không làm hỏng kết quả đã có.

### Hệ quả cho tuần 6
- Nếu có phép nào được giữ, bậc cuối nhà đất đổi từ v7 sang **v8** (ghi rõ cấu hình).
  - Danh sách chấm nhà đất thành v1, v3, v6, v7, v8, tức **thêm 1 mục** so với bản nháp. Cần người dùng duyệt.
  - v6 và v7 giữ nguyên đặc trưng OSM cũ, đúng như lúc chốt.
- Nếu không phép nào được giữ, danh sách không đổi.

## 1. 7a: điều chế đặc trưng (OSM theo Phụ lục A, và cột hướng nhà)

**Câu hỏi:** sửa các chỗ định nghĩa OSM mà Phụ lục A đã chỉ ra (`docs/w3/phu_luc_A_doi_chieu.md`, mục "Chỗ code khác Phụ lục A", điểm 1–4), cộng gộp các cách viết của cột hướng nhà (đã hứa ở báo cáo tuần 3), có làm v7 tốt hơn không? **Đây là MỘT phép thử.**

### Kiểm kê dữ liệu trên máy (đếm ngày 25/11, chỉ đọc)

| Nhóm | node | way | relation | way có hình học trên máy (trùng id trong buildings/landuse) |
|---|---|---|---|---|
| chợ (amenity = marketplace) | 11 | 43 | 0 | 13 |
| siêu thị/TTTM (shop ∈ supermarket, mall, department_store) | 40 | 15 | 0 | 14 |
| cửa hàng tiện lợi (shop = convenience) | 399 | 10 | 0 | 10 |
| giáo dục | 36 | 232 | 0 | 2 |
| y tế | 110 | 28 | 0 | 3 |
| bãi tắm | 4 | 31 | 1 | 0 |

- Các file `water.json`, `landuse.json`, `buildings.json` chỉ có `way`, **không có relation nào**.
- Hệ quả: hai trong bốn việc **không làm được khi không tải thêm dữ liệu**:
  - khoảng cách tới điểm gần nhất của vùng (trường học: 2/232 vùng có hình học);
  - vùng multipolygon.

### 7a-L: làm ngay, không tải (người dùng chọn)
1. **Định nghĩa lại "chợ"** (Phụ lục A, điểm 2):
   - Bỏ 4 cột cũ: `n_cho_sieu_thi_500m`, `n_cho_sieu_thi_1000m`, `kc_cho_m`, `kc_cho_m_min`.
   - Thay bằng 8 cột:
     - `n_cho_*`, `kc_cho_m`, `kc_cho_m_min`: chỉ amenity = marketplace (54 đối tượng);
     - `n_sieu_thi_*`, `kc_sieu_thi_m`, `kc_sieu_thi_m_min`: shop ∈ {supermarket, mall, department_store} (55 đối tượng).
   - Cửa hàng tiện lợi ra khỏi hai nhóm này, nhưng vẫn nằm trong `n_cua_hang_*` như cũ.
2. **Khử trùng lặp tiện ích** (Phụ lục A, điểm 4):
   - Một node và một way cùng tên (chuẩn hóa NFC, chữ thường, bỏ khoảng trắng thừa), cách nhau ≤ 50 m, thì tính là một đối tượng, giữ bản way.
   - Đối tượng không tên thì không gộp.
   - Áp cho mọi cột đếm và cột khoảng cách tiện ích.
   - In số cặp bị gộp theo nhóm và 20 cặp ví dụ để đọc.
3. **Tổng tiện ích** (Phụ lục A, điểm 3):
   - `n_poi_500m` mới = số đối tượng (sau khử trùng) thuộc ít nhất một trong 10 nhóm: giáo dục, y tế, chợ, siêu thị/TTTM, ăn uống, tài chính, du lịch, giải trí, tôn giáo, cửa hàng. Mỗi đối tượng đếm một lần, dù thuộc nhiều nhóm.
   - Không còn tính parking, fuel, nhà ga, bãi tắm, sân bay.
   - `n_poi_500m_dolech` tính lại theo định nghĩa mới.
4. **Các cột khác giữ nguyên.** Giữ nguyên điểm lấy mẫu, cách gộp điểm → đơn vị → phường và cờ mức phường.
   - Chép hàm từ `src/w2/p1_osm_features.py`, không sửa bản gốc.
   - Script `src/w4/w4_7a_osm_dieu_che.py` → `data/interim/osm_7a_p1.parquet`.
5. **Kiểm trước khi học mô hình** (chưa xem R²):
   - (i) Các cột không đổi định nghĩa tính lại bằng đường mới phải khớp bản cũ, lệch 0.
   - (ii) **Kiểm bằng mắt 6 điểm** (seed 42): 3 đơn vị ngẫu nhiên, và 3 đơn vị có chênh `n_cho_500m` mới so với `n_cho_sieu_thi_500m` cũ lớn nhất.
     - Mỗi điểm vẽ vòng 500 m, các đối tượng chợ, siêu thị và tiện lợi (màu khác nhau), các cặp bị gộp trùng, ghi số đếm cũ và mới.
     - Hình `figures/fig_w4_7a_kiem_osm.png`, chỉ lưu cục bộ. LLM xem và ghi nhận xét.
   - (iii) Thấy lỗi thì sửa một lần và ghi vào decision_log trước khi học mô hình.
6. **Gộp cách viết của cột hướng nhà** (`huong`; tuần 3, mục "Để tuần 4"; decision_log điểm 147):
   - Luật: bỏ " - " giữa hai hướng, ví dụ "Đông - Nam" → "Đông Nam". Ở phần CV, cột có 13 giá trị (kể cả "thieu"), dự kiến còn 9.
   - Luật áp cho toàn `df_scope_p1`, không dùng y.
   - **In bảng ánh xạ cũ → mới, kèm số tin, trước khi học mô hình** (`results/w4/w4_7a_huong_anh_xa.csv`).
7. **Mô hình v7a:** như v7, nhưng cột `huong` đã gộp, và thay cột OSM cũ bằng cột mới (4 cột "chợ" cũ → 8 cột mới; `n_poi_500m`, `n_poi_500m_dolech` và các cột tiện ích tính lại sau khử trùng). Cùng `V6_PARAMS`, cùng PCA văn bản trong fold.

### 7a-T: phần cần tải (KHÔNG LÀM; người dùng chọn 25/11/2026; ghi vào mục hạn chế)
- **Nội dung:**
  - khoảng cách tới điểm gần nhất trên viền vùng (thay tâm khung bao) cho trường, bệnh viện, chợ, siêu thị, bãi tắm;
  - thêm relation multipolygon cho mặt nước, sử dụng đất, công trình.
- **Nguồn:** Overpass API, giấy phép ODbL. Truy vấn `out geom` cho các way/relation thuộc các nhóm trên, trong đúng khung tọa độ cũ.
- **Dung lượng:** chưa biết. Ước vài MB đến vài chục MB; sẽ đo bằng truy vấn `out count` trước, rồi hỏi lại.
- **Hạn chế:** ảnh chụp OSM mới (11/2026) khác ngày với bản đang dùng (08/11/2026).
- **Hạn chế ghi vào báo cáo:** khoảng cách tới trường, bệnh viện, chợ, siêu thị, bãi tắm vẫn đo tới tâm khung bao của vùng (hoặc node). Mặt nước, sử dụng đất, công trình vẫn thiếu các vùng vẽ dạng multipolygon.

### Quy tắc, số phép thử, chi phí
- **So với:** v7.
- **Quy tắc giữ:**
  - (a): KTC 95% của ΔR² nằm hẳn trên 0. Dữ liệu sẵn có, không tốn.
- **Số phép thử:** 1 (OSM và hướng nhà là **một** phép: v7a so với v7).
- **Chi phí:**
  - viết code 2–3 giờ;
  - tính đặc trưng ước 15–30 phút máy (đo khi chạy);
  - học 5 fold khoảng 3 phút; bootstrap khoảng 1 phút.
- **Lưu ý (không phải lý do quyết):** OSM là đặc trưng cấp đơn vị, nên chịu trần cấp đơn vị của v7 là 0,033 (AC7). Nhóm tiện ích từng đóng góp nhỏ (v4 bỏ nhóm tiện ích: −0,006). Mức tăng có thể nhỏ.

## 2. 7b: lọc đặc trưng theo luật ghi trước

**Câu hỏi:** bỏ các cột gần như hằng, các cột trùng thông tin và các cột gần như vô dụng, theo luật cố định tính chỉ trên tin học của từng fold, có làm bậc nền tốt hơn không?

### Cách làm
Trong mỗi fold ngoài, chỉ dùng tin học, áp lần lượt ba luật:
1. **L1, gần như hằng:** bỏ cột có giá trị phổ biến nhất chiếm ≥ 99% số tin học. NaN tính như một giá trị.
2. **L2, tương quan rất cao:**
   - Với mọi cặp cột số còn lại, trừ 32 cột PCA văn bản (đã trực giao): nếu |Spearman| ≥ 0,95 trên tin học (bỏ dòng có NaN ở một trong hai cột) thì bỏ một cột.
   - Cột bị bỏ là cột thiếu nhiều hơn. Nếu bằng nhau, bỏ cột đứng sau trong thứ tự cột cố định của v7.
   - Duyệt tham lam theo thứ tự cột. Cột phân loại không xét.
3. **L3, tầm quan trọng gần 0:**
   - Học bậc nền (`V6_PARAMS`) trên tin học với các cột còn lại, lấy tầm quan trọng kiểu gain.
   - Bỏ cột có gain < 0,1% tổng gain.

Sau đó học lại `V6_PARAMS` trên các cột còn giữ và dự đoán fold kiểm tra. Mức giá khu vực và PCA văn bản tính như bậc nền; chúng cũng chịu ba luật trên.

- **Báo kèm (mô tả):** số cột bị bỏ theo từng luật ở từng fold; danh sách cột bị bỏ ở ≥ 3/5 fold.
- **Khi chấm tập khóa** (nếu được giữ): áp ba luật trên toàn phần CV.
- Script `src/w4/w4_7b_loc.py`.

### Quy tắc, số phép thử, chi phí
- **So với:** bậc được giữ sau 7a (v7 hoặc v7a).
- **Quy tắc giữ:** (a). Lọc không tốn thêm dữ liệu hay công chạy.
- **Số phép thử:** 1.
- **Chi phí:** viết code khoảng 1 giờ; máy khoảng 5 phút (hai lần học mỗi fold).

## 3. 7c: ghép mô hình (ensemble)

**Câu hỏi:** ghép LightGBM với XGBoost (và hồi quy tuyến tính có điều chuẩn), trọng số chọn trong fold học, có làm bậc nền tốt hơn không?

### Cách làm
- **Ba mô hình thành phần**, cùng cột của bậc nền:
  - (1) LightGBM của bậc nền (`V6_PARAMS`);
  - (2) XGBoost, cấu hình song sinh của `v6_thu_24` qua `xgb_params` của `src/w3/t3_xgboost.py` (lr 0,01; 2.000 cây; 63 lá; biến phân loại bằng `enable_categorical`);
  - (3) Ridge, alpha = 1:
    - cột số điền trung vị của tin học, kèm cờ thiếu, rồi chuẩn hóa theo tin học;
    - cột phân loại mã hóa one-hot;
    - rẻ, vài giây mỗi lần học.
- **Chọn trọng số, chỉ trong fold học:**
  - Trong mỗi fold ngoài, chia tin học thành 5 fold trong (`GroupKFold` theo `nhom_don_vi`, seed 42). Mức giá khu vực và PCA văn bản được tính lại lồng nhau, chỉ từ tin học của fold trong.
  - Lấy dự đoán ngoài fold trong của 3 mô hình. Chọn w ≥ 0, Σw = 1 trên lưới bước 0,05 (231 bộ), sao cho MSE ngoài fold trong nhỏ nhất. Hòa thì chọn bộ có trọng số LightGBM lớn nhất.
  - Học lại 3 mô hình trên toàn tin học của fold ngoài, ghép bằng w, dự đoán fold kiểm tra.
  - Phần kiểm tra không tham gia chọn trọng số.
- **Báo kèm (mô tả):** w của từng fold; R² của từng thành phần khi đứng một mình.
- Script `src/w4/w4_7c_ghep.py`.

### Quy tắc, số phép thử, chi phí
- **So với:** bậc được giữ sau 7b.
- **Quy tắc giữ (người dùng chọn):** (a) và (c), ΔR² ≥ 0,005.
  - Lý do: mô hình cuối sẽ cần thêm thư viện XGBoost và học gấp khoảng 5 lần thời gian. Đó là tốn công lớn khi chạy và bảo trì.
- **Số phép thử:** 1.
- **Chi phí:**
  - viết code 2–3 giờ;
  - máy ước 45–50 phút: mỗi fold ngoài có 6 lần học × (LightGBM khoảng 20 giây + XGBoost khoảng 70 giây + Ridge vài giây). Ước từ T3: v6 mất 73 giây và XGBoost 306 giây cho 5 fold, cộng 32 cột văn bản.
  - Khi chấm tập khóa (nếu được giữ): thêm khoảng 15 phút.

## 4. Không làm trong spec này

Ghi để khỏi sót:
- Google Open Buildings (cần tải).
- Phần 7a-T (cần tải; người dùng chọn không làm).

## 5. Lịch (hạn 28/11)

| Ngày | Việc | Ước thời gian |
|---|---|---|
| 25/11 tối | Người dùng duyệt spec; chép vào decision_log; commit | |
| 26/11 sáng | 7a: viết code, tính đặc trưng, kiểm khớp, kiểm bằng mắt | 3–4 giờ |
| 26/11 trưa | Bước 0 (v7 chạy lại khớp); chạy phép 7a | 15 phút |
| 26/11 chiều | 7b: viết code, chạy | 1,5 giờ |
| 26/11 tối | 7c: viết code, chạy | 3–4 giờ (máy 45–50 phút) |
| 27/11 sáng | Ghi kết quả (decision_log, results_summary, chỉ mục); cập nhật danh sách chấm nếu bậc cuối đổi; người dùng duyệt danh sách | 1 giờ + thời gian duyệt |
| 27/11 chiều | Viết và chạy thử script chấm trên phần CV; che và nhúng tập khóa Đà Nẵng | 2–3 giờ |
| 27/11 tối → 28/11 | Che và nhúng tập khóa TP. HCM (h7 là bậc cuối), qua đêm | 2,5–3 giờ máy |
| 28/11 | Mở tập khóa, chấm | dưới 1 giờ máy |

- **Tổng cho 7a–7c:** khoảng 8–10 giờ công, trong đó khoảng 1,5 giờ máy. Hai đầu việc dài nhất là viết code cho 7a và 7c.
- **Rủi ro:**
  - Lịch chỉ còn khoảng nửa ngày dự phòng. Nếu trễ quá 26/11 tối thì bỏ 7c, theo thứ tự bỏ đã ghi ở mục 0.
  - Ba phép quyết định mới chạy trên cùng phần CV, sát ngày mở, làm tăng rủi ro chọn theo nhiễu. Luật giữ và thứ tự đã ghi trước giới hạn rủi ro này, và tập khóa vẫn là phép kiểm độc lập.

## 6. Quyết định của người dùng khi duyệt (25/11/2026)

1. Chỉ làm 7a-L; 7a-T ghi vào hạn chế.
2. Thêm vào 7a việc gộp cách viết của cột hướng nhà; vẫn là một phép thử, quy tắc (a).
3. 7c: quy tắc (a) và (c).
4. Thứ tự bỏ khi trễ: 7c trước, rồi 7b.
5. Nếu có phép được giữ, bậc cuối là v8 và v8 vào danh sách chấm. Cấu hình v8 ghi đầy đủ ngay sau 7c.

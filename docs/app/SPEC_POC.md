# Đặc tả PoC định giá nhà đất Đà Nẵng chạy cục bộ (chưa code)

Ngày viết: 26/11/2026. Trạng thái: **đặc tả**, chưa có dòng code nào; chưa chạy gì.

Phạm vi: chỉ nhà đất Đà Nẵng (Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse). Mô hình là **v8 đúng như bản đã chấm tập khóa**, tức là LightGBM học trên toàn phần CV, file `cache/w6/tap_khoa/nd_v8_lightgbm.txt`. Không học lại, không đổi mô hình. Không dùng tin tập khóa để chỉnh gì, kể cả ngưỡng cảnh báo và cách trình bày. Tập khóa chỉ dùng cho phép kiểm khớp (so sánh cơ học) và cho trang tra cứu.

Thuật ngữ dùng trong tài liệu:
- **Thang ln:** mô hình dự đoán y = ln(giá/m², triệu đồng). Giá/m² = exp(y).
- **Đoạn đường (đơn vị):** cặp đường × phường. Đây là đơn vị gắn tọa độ, OSM và mức giá khu vực.
- **PCA:** phép chiếu vector câu 768 chiều xuống 32 thành phần chính.
- **TF-IDF + Ridge:** đếm cụm từ có trọng số, rồi hồi quy tuyến tính có phạt. Kết quả là một điểm văn bản, cột `txt_ridge`.
- **SHAP:** tách dự đoán thành tổng đóng góp của từng cột, cộng một hằng số. LightGBM tự tính được bằng `predict(pred_contrib=True)`, không cần thư viện `shap`.

---

## 0. Môi trường (đã kiểm bằng import, không cài gì)

| Trình thông dịch | Có | Không có |
|---|---|---|
| `C:\Users\ADMIN\miniconda3\python.exe` (Python 3.13.12; cũng là trình đang chạy `hn_nhung_cv.py`) | streamlit 1.64.0, lightgbm 4.7.0, scikit-learn 1.8.0, sentence_transformers 5.5.0, transformers 5.8.1, torch 2.12.0+cpu, pyvi, geopandas 1.2.0, plotly 6.6.0, folium 0.20.0, pydeck 0.9.3, altair 6.3.0 | shap |
| `python` trên PATH (3.11.9) | scikit-learn 1.9.1, lightgbm 4.7.0 | streamlit, geopandas, sentence_transformers, pyvi |

- **Kết luận:** dùng Streamlit, chạy bằng miniconda3. Không cần cài gì. SHAP lấy từ LightGBM, như `src/w6/w6_shap_v8.py` đã làm.
- **Phải dùng miniconda3 cho cả xuất dữ liệu, kiểm khớp và app.** PCA và LightGBM phải chạy cùng phiên bản thư viện với lúc chấm. Cần xác nhận lần chấm tập khóa chạy bằng miniconda3; có dấu hiệu là thư mục `__pycache__` của `src/w6` có file `cpython-313`.
- Mô hình nhúng `dangvantuan/vietnamese-embedding` có sẵn trong bộ nhớ đệm Hugging Face của máy (`~/.cache/huggingface/hub`). Chạy ở chế độ ngoại tuyến (`HF_HUB_OFFLINE=1`).
- Ranh phường có sẵn ở `data/interim/wards_danang_47.gpkg`, nên làm được bản đồ. **Không dùng nền bản đồ folium/pydeck**, vì nền tải ô bản đồ từ mạng. Vẽ đa giác phường bằng plotly, không bật nền (`basemap_visible=False`).

---

## 1. Kiểm kê

### 1a. Đã lưu lúc chấm (`cache/w6/tap_khoa/`, ngoài git, md5 trong `MANIFEST.md`)

| File | Nội dung | Dùng trong PoC |
|---|---|---|
| `nd_v8_lightgbm.txt` (md5 `2c671ff7…`) | LightGBM v8 (`V6_PARAMS`), 131 cột vào. File có danh mục của hai biến phân loại `loai`, `huong` (`pandas_categorical`) | Mô hình duy nhất của PoC |
| `nd_v8_ridge.parquet` (md5 `19d937f4…`) | 49.598 cụm từ, `idf`, `he_so_ridge`, `he_so_chan` | Tính `txt_ridge` và cụm từ ảnh hưởng nhiều nhất |
| `nd_v8_dac_trung.parquet` (md5 `9e3af30d…`) | Ma trận 8.324 × 131 của tin tập khóa (+ `id`), cùng thứ tự cột với mô hình | **Đáp án từng cột** cho phép kiểm khớp; SHAP cho trang tra cứu |
| `nd_du_doan.parquet` (md5 `8bec86ec…`) | `du_doan_v8` và cận T0/U0 80%/90% của từng tin tập khóa | Đáp án dự đoán cho kiểm khớp; trang tra cứu |
| `manifest_nd.csv`, `MANIFEST.md` | md5, cột, đơn vị | Kiểm toàn vẹn (K0) |

Bảng tổng hợp trong git, `results/w6/tap_khoa/`:
- `theo_phuong.csv`: v8 theo phường gồm n, MdAPE, MdPE. Có 47 phường, 38 phường có n ≥ 30. MdAPE của các phường đủ tin nằm trong 7,2–24,1%.
- `khoang_T0_U0.csv`: hằng số khoảng `q_khoa`, độ phủ CV và tập khóa.
- `v8_loai_hinh.csv`.
- `results/w6/mo/cham_nd.csv`: v8 theo cách định vị. Tới đoạn đường: n 6.714, MdAPE 10,72%. Chỉ biết phường: n 1.610, MdAPE 13,73%.

### 1b. Có sẵn trên máy, cần để dựng đặc trưng cho một tin (không thuộc mô hình)

- **Dữ liệu tin:** `data/processed/df_scope_p1.parquet` (dữ liệu thô của tin trong phạm vi), `results/w2/groups_p1.parquet` (`unit_cv`, `phuong`, nhóm).
- **Định vị:**
  - `data/interim/units_match_p1.csv`: khóa đường × phường → `unit_id`, `muc_vi_tri`.
  - `listing_location_p1.parquet`, `unit_xy_p1.parquet`, `listing_osm_features_p1.parquet`: một dòng mỗi tin.
  - `osm_features_unit_p1.parquet`, `osm_features_ward_p1.parquet`.
- **Đặc trưng bảng:** `data/interim/tab_features_p1.parquet` dùng làm đáp án khi kiểm.
- **Văn bản và vector:**
  - Văn bản đã che: `cache/w4/2b_van_ban_che.parquet` (phần CV), `cache/w6/dn/van_ban_che.parquet` (tập khóa).
  - Vector câu: `cache/w4/2b_vec_che.npy` (43.187 × 768, phần CV), `cache/w6/dn/vec_che.npy` (8.324 × 768, tập khóa).
- **Mã nguồn dùng lại:**
  - Thư viện, import được: `src/lib/regex_extract.py`, `src/lib/street_norm.py`, `src/lib/eval_lib.py` (`LocationEncoder`, `load_p1`), `src/lib/features.py`, `src/w6/w6_7e_lib.py` (`dieu_che`, `kiem_trung`, `DC_COLS`), `src/w6/w6_tfidf_nhanh.py` (`dem`).
  - Script, **không được import:** `src/w4/w4_2b_che.py` (hàm `che`), `src/w2/p1_tab_features.py` (`RANGE`, `x10`, `merge`), `src/w6/w6_shap_v8.py` (bảng nhãn `NHAN`).

### 1c. Chưa lưu nhưng cần: cách dựng lại tất định và cách kiểm

Mọi thứ dưới đây do **một** script xuất `poc/xuat_du_lieu.py` dựng, chạy một lần, ghi vào `poc/data/` kèm `poc/data/MANIFEST_POC.csv` (file, md5, nguồn, số dòng). Chỉ học hoặc gộp trên **phần CV** (`tap == "cv"`). Không có bước nào đọc y của tập khóa.

| # | Thứ cần | Dựng lại thế nào (tất định) | Kiểm khớp |
|---|---|---|---|
| C1 | **PCA văn bản** (32 thành phần) | `PCA(32, random_state=42).fit(V_cv)`, đúng như `cham_tap_khoa.pca_txt`. `V_cv` là `2b_vec_che.npy` đặt theo thứ tự dòng `tap == "cv"` của `load_p1`; phải assert `scope_row` của `2b_van_ban_che.parquet` trùng. Lưu `mean_`, `components_` (32 × 768) và tên bộ giải thực dùng (`pca._fit_svd_solver`). Với sklearn ≥ 1.5, chế độ "auto" chọn `covariance_eigh` khi số cột < 1.000 và số dòng ≥ 10 × số cột (ở đây 768 cột, 43.187 dòng), nên kết quả tất định. Vẫn in tên bộ giải thực dùng để xác nhận. | Chiếu `cache/w6/dn/vec_che.npy` rồi so `txt_00`…`txt_31` với `nd_v8_dac_trung` trên 8.324 tin, kể cả dấu: lệch ≤ 1e-6 |
| C2 | **Mức giá khu vực** (`te_quan`, `te_phuong`, `te_unit`, `n_unit_train`) | `eval_lib.LocationEncoder().fit(b_cv, y_cv)`, đúng dòng `location_features_p1(..., tr=toàn CV, te=...)` trong lúc chấm. Không có bước ngẫu nhiên. Lưu `mu`, ba bảng tra (quận / phường / `unit_cv` → hiệu ứng đã co) và `counts`. Khi dùng: tạo đối tượng `LocationEncoder`, gán `mu`, `maps`, `counts` đã lưu, rồi gọi **đúng** `transform` của `eval_lib`. | (i) 8.324 tin tập khóa so với 4 cột trong `nd_v8_dac_trung`: lệch ≤ 1e-9. (ii) Cả 926 đơn vị tập khóa đều không có trong CV (điểm 399), nên (i) không kiểm phần bảng tra đơn vị. Vì vậy thêm K4: học lại bộ mã hóa trong script kiểm và so `transform` của 2.000 tin CV ngẫu nhiên (seed 42) giữa bản học lại và bản đã lưu: lệch 0 |
| C3 | **Bảng tra đoạn đường** cho tọa độ (2 cột) và OSM (53 cột, gồm `dac_trung_muc_phuong`) | **Không tính lại hình học.** Lấy các bảng mỗi tin đã dùng lúc chấm (`listing_location_p1` + `unit_xy_p1` + `listing_osm_features_p1`), gộp theo `unit_id` (tin tới đoạn đường) và theo `phuong` (tin chỉ biết phường), assert mỗi nhóm chỉ có một giá trị cho từng cột. Thêm cột tra cứu: `(quan, phuong, key)` → `unit_id`, `muc_vi_tri`, `unit_cv`, tên đường hiển thị (tên gốc hay gặp nhất của khóa trong phường), số tin CV của đơn vị và của phường | Tra lại cho **toàn bộ 51.511 tin** từ tên đường và phường thô, rồi so với ba bảng mỗi tin: phải bằng nhau tuyệt đối (NaN = NaN) |
| C4 | **Mô hình nhúng** | Không lưu được vì dự án không sở hữu mô hình. Ghi tên snapshot (thư mục băm trong `models--dangvantuan--vietnamese-embedding/snapshots/`) và md5 các file trọng số vào `MANIFEST_POC.csv`. App kiểm md5 lúc khởi động, sai thì dừng. Cấu hình như `w4_2b_nhung.py`: pyvi `ViTokenizer.tokenize`, `max_seq_length = 256`, CPU, `HF_HUB_OFFLINE=1` | K3 (mục 3): nhúng lại 50 tin, so với `vec_che.npy` (lệch lớn nhất của vector), rồi so dự đoán |
| C5 | **Luật che** (`che`) | Lấy đoạn mã nguyên văn từ `src/w4/w4_2b_che.py` rồi chạy `exec`, đúng cách `che_nhung_tap_khoa.py` đang làm. Ghi md5 của đoạn mã. **Không import** `w4_2b_che.py`, vì import sẽ chạy cả script và ghi đè file trong `cache/w4/` | `che(tên + " . " + mô tả)` của 8.324 tin tập khóa phải trùng từng chuỗi với `cache/w6/dn/van_ban_che.parquet` |
| C6 | **Hợp nhất đặc trưng bảng** (cột gốc → regex, khoảng hợp lệ, quy tắc ×10, chiều sâu ≥ 3 m) | Lấy đoạn mã `RANGE` … `def merge` nguyên văn từ `src/w2/p1_tab_features.py` rồi `exec` với biến toàn cục `d` và `area` của một tin. Ghi md5 đoạn mã. **Không import** `p1_tab_features.py`, vì import sẽ ghi đè `tab_features_p1.parquet`. Đặt `rex.RULE_M2 = rex.RULE_DIST = True` trước khi gọi `rex.extract` | 31 cột đặc trưng bảng của **toàn bộ 51.511 tin** so với `tab_features_p1.parquet` và các công thức của `load_p1` (`mt_tren_can_dt`, `ln_road`): bằng nhau tuyệt đối |
| C7 | **Khoảng 90%** | Không cần học. Cận = dự đoán + hằng số `q_khoa` trong `khoang_T0_U0.csv`. v8 U0 90%: −0,3748 / +0,4019. v8 T0 90%: −0,3202 / +0,3217 | `nd_du_doan`: (cận − `du_doan_v8`) phải bằng hằng số, lệch ≤ 1e-12 |
| C8 | **Phân phối cho cảnh báo** | Phân vị 0,5% và 99,5% theo loại hình, **chỉ trên phần CV**: diện tích, mặt tiền, độ rộng đường, số tầng, phòng ngủ, phòng tắm, y. Cộng số tin CV theo phường | Không cần kiểm khớp. In bảng ra log |
| C9 | **Nhãn tiếng Việt** | Lấy `NHAN` nguyên văn từ `w6_shap_v8.py` bằng `exec`, như C5 | Mỗi cột trong 131 cột có nhãn, hoặc thuộc một nhóm có nhãn |
| C10 | **Bảng tra tập khóa** cho trang (b) | Chỉ từ file đã lưu: `id`, loại hình, quận, phường, tên đường, diện tích, mặt tiền, tháng, giá rao (từ `df_scope_p1`); `du_doan_v8`, cận U0/T0 90% (từ `nd_du_doan`); SHAP theo nhóm (`pred_contrib` trên `nd_v8_dac_trung`); 5 cụm từ đẩy lên và 5 cụm từ đẩy xuống (từ văn bản **đã che**, đã lọc theo mục 6). **Không có cột tiêu đề, mô tả hay văn bản đã che** | Không có cột `name`/`description`/`van_ban` (assert theo tên cột). Mọi cụm từ hiển thị phải có trong từ vựng Ridge |
| C11 | **Ranh phường** | Từ `wards_danang_47.gpkg` (cột `ten_moi_2025`), chuyển sang GeoJSON WGS84 và đơn giản hóa hình học. geopandas chỉ cần ở bước xuất | 47 phường; tên khớp `theo_phuong.csv` |

---

## 2. Đường tính đặc trưng cho MỘT tin

Đầu vào là một bản ghi cùng lược đồ với dòng thô của `df_scope_p1`: `name` (tiêu đề), `description`, `property_type_name`, `district_name`, `ward_name`, `street_name`, `area`, `frontage_width`, `road_width`, `floor_count`, `bedroom_count`, `bathroom_count`, `house_direction`, `published_at`. Không có giá.

App và phép kiểm khớp gọi **cùng một hàm** `poc/lib_poc.py::du_doan_mot_tin(ban_ghi) → (y_hat, X_1×131, chi_tiet)`.

**Ba dạng văn bản, không được lẫn:**
- **T_tho** = `rex.norm_text(name, description)`. Dùng cho regex của đặc trưng bảng.
- **T_che** = `che(NFC(name or "") + " . " + (description or ""))`, không đổi chữ thường. Dùng cho nhúng, như `2b_van_ban_che` và `vec_che` đã làm.
- **T_che_thuong** = `NFC(T_che).lower()`. Dùng cho TF-IDF + Ridge và 15 cột điều chế, như `cham_tap_khoa.py` dòng 225.

| Nhóm (số cột) | Cột | Nguồn | Hàm dùng lại |
|---|---|---|---|
| Bảng cốt lõi (7) | `ln_area`, `la_dat`, `mt_tren_can_dt`, `ln_road`, `floor_count`, `bedroom_count`, `bathroom_count` | Người dùng nhập. Ô để trống thì lấy regex từ T_tho; không có thì để trống (NaN) | `rex.extract` + `RANGE`/`x10`/`merge` (C6); công thức `load_p1` dòng 226–229 (`mt_tren_can_dt` = mặt tiền đã hợp nhất / √diện tích, `ln_road` = ln độ rộng đường đã hợp nhất) |
| Cờ mô tả (14) | 13 cờ `rex.FLAGS` + `co_toa_can_ho` | T_tho. `co_toa_can_ho` chỉ đọc tiêu đề, chỉ tính cho nhóm nhà | `rex.extract`, `rex.toa_can_ho(name) × (loại ≠ Đất)` |
| Phân loại, thời gian (3) | `loai`, `huong`, `thang_idx` | Người dùng nhập. Hướng trống → `"thieu"`, chuẩn NFC. `thang_idx = (năm − 2025) × 12 + tháng − 6` | Công thức `load_p1` dòng 209, 212–213. Kiểu category với **danh mục lấy từ `booster.pandas_categorical`**, không suy từ dữ liệu |
| Tọa độ (2) | `x`, `y_utm` | Tra theo đoạn đường; tin chỉ biết phường thì tra theo phường | Bảng tra C3 |
| OSM (53) | 52 cột `OSM_P1` + `dac_trung_muc_phuong` | Tra theo đoạn đường hoặc phường | Bảng tra C3 |
| Mức giá khu vực (4) | `te_quan`, `te_phuong`, `te_unit`, `n_unit_train` | Tra theo `quan` = NFC(district), `phuong` = NFC(ward), `unit_cv` = `norm_key(NFC(street)) + "|" + phuong` | `LocationEncoder.transform` với trạng thái C2 |
| PCA văn bản (32) | `txt_00`…`txt_31` | T_che → pyvi → nhúng → PCA | C4 + C1 (`(v − mean_) @ components_.T`, giữ cùng kiểu số với lúc chấm) |
| Điểm văn bản (1) | `txt_ridge` | T_che_thuong | Đếm bằng `w6_tfidf_nhanh.dem([t], vocab=cum_tu)` (cùng bộ tách cụm với lúc chấm), rồi tf = 1 + ln(số lần), nhân `idf`, chuẩn hóa l2, nhân hệ số, cộng hệ số chặn. Giữ **float32** như cấu hình `E7.tfidf()` |
| Điều chế (15) | `dc_*` | T_che_thuong + `ln_area`, `mt_tren_can_dt`, `floor_count` | `E7.kiem_trung()`; `E7.dieu_che(B_1dòng, [T_che_thuong])` |

Tổng: 7 + 14 + 3 + 2 + 53 + 4 + 32 + 1 + 15 = **131**. Ráp các cột theo **đúng** `booster.feature_name()` rồi assert. Kiểu số của từng cột phải trùng kiểu của cột tương ứng trong `nd_v8_dac_trung.parquet`.

Đầu ra phụ (`chi_tiet`):
- `pred_contrib` (131 + hằng số).
- Đóng góp từng cụm từ vào `txt_ridge` (tf-idf × hệ số).
- Cột nào lấy từ người dùng, cột nào lấy từ regex.
- Cách định vị: tới đoạn đường hay chỉ biết phường.
- Các cảnh báo (mục 5).

---

## 3. Phép kiểm khớp (bắt buộc trước giao diện)

Script `poc/kiem_khop.py`, ghi log `results/w6/poc/log_kiem_khop.txt` và bảng `results/w6/poc/kiem_khop_cot.csv`. Hai file chỉ chứa **số tổng hợp**: lệch lớn nhất theo cột và số tin khớp. Không ghi dự đoán từng tin vào git.

| Mức | Nội dung | n | Ngưỡng |
|---|---|---|---|
| K0 | md5 bốn file `nd_*` so với MANIFEST; md5 các đoạn mã lấy bằng `exec` (C5, C6, C9); md5 trọng số mô hình nhúng | — | Trùng |
| K1 | Nạp `nd_v8_lightgbm.txt` → dự đoán trên `nd_v8_dac_trung` (gán danh mục từ `pandas_categorical`) → so `du_doan_v8` | 8.324 | ≤ 1e-6 (kỳ vọng ~1e-12) |
| K2 | Từng khối cột C1–C3, C5, C6, `txt_ridge`, `dc_*` của tập khóa, tính từ dữ liệu thô bằng các hàm của mục 2. Riêng PCA đi từ vector **đã lưu** | 8.324 (C3, C6: 51.511) | Cột bảng, OSM, tọa độ, cờ, `dc_*`: bằng nhau; `te_*`, `txt_ridge`: ≤ 1e-9; PCA: ≤ 1e-6 |
| K3 | **Đầu-cuối từ dữ liệu thô, đúng hàm app gọi**, gồm nhúng lại từ đầu | **50** | `|y_hat − du_doan_v8| ≤ 1e-6` cho **50/50** |
| K4 | Bảng tra đơn vị của bộ mã hóa (C2 ii) | 2.000 tin CV | Lệch 0 |

**Chọn 50 tin cho K3** (seed 42, chỉ dùng các cột loại hình, cách định vị và mặt tiền; không đọc y hay dự đoán):
- 18 Nhà, 18 Đất, 9 Biệt thự/Nhà liền kề, 5 Shophouse (tập khóa chỉ có 9 shophouse).
- Trong 50 tin: ≥ 10 tin chỉ biết phường và ≥ 5 tin không có mặt tiền.

K3 in thêm, để chẩn đoán:
- Lệch lớn nhất của vector nhúng so với `vec_che.npy`.
- Lệch lớn nhất của từng nhóm cột so với `nd_v8_dac_trung`.

**Luật:**
- K0–K4 qua hết thì mới làm giao diện.
- Có mức nào không qua: dừng, báo người dùng số lệch theo nhóm cột. Chỉ sửa lỗi cơ học của **đường tính một tin** (sai thứ tự cột, sai kiểu, sai dạng văn bản…), không sửa mô hình, không đổi ngưỡng.
- **Trường hợp dễ xảy ra:** K2 qua (vector đã lưu cho kết quả khớp) nhưng K3 lệch nhẹ do nhúng từng tin khác nhúng theo lô 32 tin (phần đệm làm sai số dấu phẩy động khác đi). Khi đó **không tự nới ngưỡng**. Báo người dùng mức lệch vector, mức lệch dự đoán và số tin vượt 1e-6, rồi để người dùng quyết.

---

## 4. Màn hình (Streamlit, tiếng Việt, 4 trang)

Chạy từ thư mục gốc: `C:\Users\ADMIN\miniconda3\python.exe -m streamlit run poc/app.py`.

Mô hình, bộ nhúng và bảng tra được nạp một lần (`st.cache_resource`). Đối tượng dùng chung không được bị sửa trong lúc chạy; ví dụ công tắc `rex.RULE_*` chỉ đặt một lần lúc nạp.

### 4a. Nhập tin

**Ô nhập:**
- **Vị trí:** chọn quận → phường → đường, chỉ từ danh sách có sẵn (C3; danh sách lấy từ các cặp quận × phường × đường đã gặp trong `df_scope_p1`). Ô đường có tìm kiếm. Mỗi đường ghi kèm nhãn "(chỉ biết phường)" nếu `muc_vi_tri == "phuong"`, và "(chưa có tin học)" nếu `n_unit_train == 0`.
- **Tin:** loại hình (4 loại); diện tích (m², bắt buộc); mặt tiền (m); số tầng; tháng đăng (06/2025–03/2026).
- **Mô tả:** dán mô tả; tiêu đề (tùy chọn).
- **Đề xuất thêm 4 ô tùy chọn**, vì đây là cột vào của mô hình và dữ liệu gốc cũng có: độ rộng đường trước nhà (m), số phòng ngủ, số phòng tắm, hướng nhà. Ô trống thì lấy từ mô tả bằng regex, giống dữ liệu học.

**Kết quả:**
- **Giá/m² đoán** = exp(y_hat) triệu đồng/m². **Tổng giá đoán** = giá/m² × diện tích, ghi bằng tỷ đồng. Đây là giá trung vị, không hiệu chỉnh độ lệch khi đổi từ thang ln, cùng cách đo MdAPE.
- **Khoảng 90%: đề xuất U0.** Cận = exp(y_hat − 0,3748) đến exp(y_hat + 0,4019), tức khoảng 0,69 đến 1,49 lần giá đoán. Lý do:

  | v8, 90% | Độ phủ CV | Độ phủ tập khóa [KTC] | Độ rộng trung vị CV / khóa |
  |---|---|---|---|
  | T0 | 85,5% | 89,0% [87,3; 90,3] | 65,8% / 65,3% giá |
  | U0 | 90,7% | 93,2% [91,8; 94,2] | 82,7% / 80,7% giá |

  - U0 là biến thể duy nhất đạt mức 90% đã ghi ở cả CV và tập khóa. T0 hẹp hơn nhưng phủ thiếu ở CV (85,5%). Ghi "90%" cho T0 là không trung thực.
  - Cả CV lẫn tập khóa đều đo trên đoạn đường chưa thấy khi học. Với đoạn đường đã có tin học, U0 có lẽ rộng hơn mức cần, nhưng **chưa đo**. App ghi rõ điều này.
  - Không chỉnh khoảng theo số liệu tập khóa.
- **3–5 lý do chính (SHAP):** gom 131 đóng góp thành khoảng 12 nhóm có nhãn tiếng Việt. Ví dụ: diện tích, mặt tiền, đường trước nhà, số tầng/phòng, loại hình, mức giá khu vực, tọa độ, tiện ích xung quanh (OSM), nội dung mô tả (vector câu + điểm văn bản), từng cờ điều chế (nở hậu, hẻm xe hơi…), tháng đăng.
  - Đóng góp cộng được trên thang ln. Hiển thị "≈ +x%" với x = exp(φ) − 1 và ghi chú rằng phần trăm không cộng thẳng được.
  - Mốc so sánh là hằng số của mô hình (giá/m² trung bình của tập học trên thang ln).
  - Không dùng tên biến nội bộ trên giao diện.
- **Cụm từ ảnh hưởng nhiều nhất:** 5 cụm đẩy lên và 5 cụm đẩy xuống theo tf-idf × hệ số Ridge, kèm ghi chú: cụm từ làm thay đổi **điểm văn bản**; điểm này tác động lên giá qua đóng góp SHAP của `txt_ridge`.
- **Mức tin cậy của phường:** MdAPE tập khóa và n của phường (`theo_phuong.csv`). n < 30 thì ghi "ít dữ liệu". Kèm số tin CV của phường.

### 4b. Tra một tin của tập khóa

- Chọn theo `id`, hoặc lọc quận/phường/loại rồi bấm "lấy ngẫu nhiên".
- Hiển thị:
  - Loại hình, vị trí, diện tích, mặt tiền, tháng.
  - Giá rao so với giá đoán (triệu/m² và tổng), % lệch, có nằm trong khoảng U0 90% không.
  - Lý do SHAP và cụm từ đã lọc.
- Ô tóm tắt: R² tập khóa 0,8984, MdAPE 11,17% (n = 8.324), độ phủ U0 90% là 93,2%; trạng thái kiểm khớp (ví dụ "50/50 tin khớp, lệch lớn nhất …", đọc từ log K3).
- Dữ liệu chỉ lấy từ C10. Trang này không tính lại gì. Tùy chọn có thể thêm sau: nút "tính lại từ dữ liệu thô" chạy `du_doan_mot_tin` trong bộ nhớ, không hiện văn bản.

### 4c. Độ tin cậy theo phường

- **Bảng 47 phường:** quận, phường, n tập khóa, MdAPE, MdPE (dấu + là đoán cao), số tin CV, nhãn "ít dữ liệu".
- **Bản đồ:** tô màu theo MdAPE bằng plotly, không bật nền bản đồ, dùng GeoJSON từ C11. Phường n < 30 tô xám.
- **Thêm một dòng:** sai số theo cách định vị. Tới đoạn đường: MdAPE 10,72%; chỉ biết phường: 13,73% (`cham_nd.csv`).

### 4d. Giới hạn

- **Giá rao, không phải giá giao dịch.** Mô hình học giá người bán đăng; giá chốt thường thấp hơn, và chưa đo được thấp hơn bao nhiêu.
- **Chỉ đoạn đường có trong dữ liệu.** Đường hoặc phường chưa gặp thì app từ chối. Tin chỉ biết phường dùng tọa độ, OSM và mức giá của cả phường, nên sai số lớn hơn.
- **Thời gian:** mô hình học tin đăng 06/2025–03/2026 và không biết giá sau 03/2026.
  - Ở kịch bản tin tương lai (học đến 12/2025), v8 đoán thấp dần: MdPE −2,8% (tháng 1), −3,4% (tháng 2), −5,2% (tháng 3/2026) (AD11).
  - Dùng cho tháng sau 03/2026 thì có khả năng đoán thấp nhiều hơn.
- **Phạm vi:** không áp dụng cho chung cư, tin cho thuê, Quảng Nam cũ (sáp nhập 01/07/2025), hay tên phường trước NQ 1251.
- **Không phải sản phẩm, không phải thẩm định giá.** Không dùng cho vay, thuế hay giao dịch.
- **Số tập khóa hơi lạc quan:** tập khóa thiếu nhóm đơn vị lớn và shophouse (điểm 399). Số CV (R² 0,8648, MdAPE 12,84%) là ước lượng thận trọng hơn.
- **Muốn thành sản phẩm (MVP) cần:**
  1. Dữ liệu giá giao dịch, hoặc ít nhất ước lượng chênh lệch giữa giá rao và giá chốt.
  2. Nguồn tin cập nhật hằng tháng; học lại định kỳ; theo dõi trôi giá (MdPE theo tháng); điều chỉnh theo thời gian.
  3. Định vị bằng tọa độ hoặc địa chỉ (geocoding nội bộ) để đoán được đường mới.
  4. Khoảng dự đoán hiệu chỉnh riêng cho đoạn đường đã thấy và chưa thấy (đo T0 trên kịch bản đã thấy).
  5. Kiểm tra điều khoản dữ liệu nguồn (bộ HF) và giấy phép mô hình nhúng.
  6. Kiểm thử tự động cho đường tính một tin (mở rộng phép kiểm khớp thành bộ kiểm hồi quy); đóng gói (môi trường cố định, Docker); API riêng tách khỏi giao diện.
  7. Nhật ký sử dụng, bảo mật, chính sách dữ liệu người dùng.
  8. Đánh giá với người dùng thật (môi giới, người mua); trang giải thích dễ hiểu.
  9. Mô hình chung cư riêng (c3 hiện yếu: R² tập khóa 0,51) và mở rộng sang Quảng Nam.

---

## 5. Cảnh báo tự động

| Điều kiện | Hành động | Nội dung (ý chính) |
|---|---|---|
| (khóa đường, phường) không có trong `units_match_p1` (người dùng chọn "đường khác") | **Từ chối dự đoán** | Đoạn đường chưa có trong dữ liệu; mô hình không đoán được tin cậy |
| Phường không thuộc 47 phường, hoặc cặp quận × phường chưa từng gặp | **Từ chối** | — |
| `muc_vi_tri == "phuong"` (chỉ biết phường) | Cảnh báo vàng | Vị trí chỉ ở mức phường; trên tập khóa MdAPE 13,73% so với 10,72% khi định vị tới đoạn đường |
| `n_unit_train == 0` | Thông tin | Đoạn đường không có tin trong dữ liệu học; mức giá lấy theo phường |
| Phường có n tập khóa < 30 | Cảnh báo vàng | "Ít dữ liệu" để đánh giá độ tin cậy của phường |
| Giá trị nhập ngoài khoảng hợp lệ `RANGE` (mặt tiền 1–100 m, đường 1–60 m, tầng 1–15, phòng 1–30), hoặc mặt tiền cho chiều sâu < 3 m | Cảnh báo vàng | Giá trị bị bỏ qua, giống luật làm sạch dữ liệu học; mô hình dùng giá trị từ mô tả hoặc để trống |
| Giá trị ngoài phân vị 0,5–99,5% của phần CV cùng loại hình (C8) | Cảnh báo vàng | Giá trị hiếm trong dữ liệu; dự đoán kém tin cậy |
| Giá trị nhập khác giá trị regex đọc từ mô tả (ví dụ mặt tiền) | Thông tin | Mô hình dùng giá trị nhập (cột gốc trước, như lúc học) |
| Mô tả trống hoặc ngắn hơn 50 ký tự | Cảnh báo vàng | Mô hình dựa nhiều vào mô tả; thiếu mô tả thì sai số lớn hơn (chưa đo riêng) |
| Tiêu đề hoặc mô tả có dấu hiệu chung cư ("chung cư", "căn hộ") hoặc cho thuê | Cảnh báo vàng | Ngoài phạm vi mô hình |
| Giá/m² đoán ngoài phân vị 0,5–99,5% của y phần CV cùng loại hình | Cảnh báo vàng | Dự đoán ở vùng ít dữ liệu |
| Tháng đăng sau 03/2026 | Không cho chọn | Giải thích trên trang Giới hạn |

Ngưỡng 50 ký tự và các phân vị lấy từ phần CV hoặc chọn trước. Không chỉnh theo tập khóa.

---

## 6. Ràng buộc

- **Không mạng, không dịch vụ ngoài:**
  - Đặt `HF_HUB_OFFLINE=1` và `TRANSFORMERS_OFFLINE=1` trước khi import.
  - Cấu hình `poc/.streamlit/config.toml`: `server.address = "localhost"`, `browser.gatherUsageStats = false`, `server.headless = true`.
  - Không dùng nền bản đồ, CDN hay phông chữ tải ngoài.
  - Kiểm bằng tay một lần khi tắt mạng.
- **Không ảnh vệ tinh.** v8 không dùng cột ảnh (`load_p1(with_sat=False)`). App không đọc thư mục ảnh.
- **Tin tập khóa:**
  - Giao diện không hiện tiêu đề, mô tả, văn bản đã che hay tên môi giới.
  - Chỉ hiện cụm từ đã che, có trong từ vựng Ridge, và qua bộ lọc:
    - (a) số văn bản CV chứa cụm ≥ 50, suy ra từ `idf` theo công thức idf trơn: df = (1 + n) / e^(idf − 1) − 1 với n = 43.187;
    - (b) bỏ cụm có từ liên hệ hoặc xưng hô (anh, chị, em, mr, ms, lh, liên hệ, zalo, sđt, hotline, gặp, chính chủ…).
  - Trước khi làm giao diện, người dùng đọc một lần danh sách 300 cụm có |hệ số| lớn nhất **của phần CV** để bổ sung danh sách chặn.
  - Văn bản thô của tập khóa chỉ được đọc trong bộ nhớ ở `xuat_du_lieu.py` và `kiem_khop.py`, không ghi ra file.
- **Thư mục:**
  - `poc/`: `app.py`, `lib_poc.py`, `xuat_du_lieu.py`, `kiem_khop.py`, `.streamlit/config.toml`.
  - `poc/data/`: mọi dữ liệu xuất, ngoài git. Thêm dòng `poc/data/` vào `.gitignore` (hiện `.parquet` đã bị bỏ qua, nhưng `.json`/`.npz`/`.csv` thì chưa).
  - Log kiểm ở `results/w6/poc/`.
  - Ghi `poc/` vào `CAU_TRUC.md`.
- **Thủ tục dự án** (khi bắt đầu làm, không phải bây giờ):
  - Khai báo trong `decision_log.md` (điểm mới) trước khi chạy `xuat_du_lieu.py`/`kiem_khop.py`.
  - Thêm dòng kiểm khớp vào `results/CHI_MUC_PHEP_THU.md`; ghi số K1–K4 vào `results_summary.md`.
- **Thời điểm chạy:** đợi `hn_nhung_cv.py` xong. Việc tranh CPU không làm sai kết quả nhưng làm chậm cả hai.

---

## 7. Ước công sức và rủi ro

### 7a. Chặng (giờ làm; chưa tính thời gian chờ người dùng duyệt)

| Chặng | Việc | Ước |
|---|---|---|
| 0 | Khai báo decision_log, chỉ mục, `.gitignore`, `CAU_TRUC.md` | 0,5 giờ |
| 1 | `xuat_du_lieu.py` (C1–C11). Chạy: PCA trên 43.187 × 768 dưới 1 phút; SHAP 8.324 tin vài phút | 4 giờ |
| 2 | `lib_poc.py`: đường tính một tin, ba dạng văn bản, ráp 131 cột, SHAP và cụm từ | 5 giờ |
| 3 | `kiem_khop.py` K0–K4 (51.511 tin regex khoảng vài phút; nhúng 50 tin dưới 1 phút) và sửa lỗi cơ học nếu có | 3 giờ |
| **Cổng** | **K0–K4 qua và người dùng duyệt danh sách chặn cụm từ** | — |
| 4 | Giao diện 4 trang | 7 giờ |
| 5 | Cảnh báo, trang Giới hạn, bản đồ | 3 giờ |
| 6 | Kiểm cuối: tắt mạng, rà soát không lộ văn bản (grep tên cột và nội dung `poc/data/`), nhập tay 5 tin CV | 1,5 giờ |
| | **Tổng** | **khoảng 24 giờ (3 ngày công)** |

### 7b. Rủi ro: chỗ dễ lệch giữa tính một tin và tính theo lô

1. **Ba dạng văn bản.**
   - Regex đọc văn bản thô; nhúng đọc văn bản đã che, giữ hoa thường; Ridge và cờ điều chế đọc văn bản đã che, chữ thường.
   - Dùng nhầm một dạng thì vẫn chạy nhưng lệch số. K2 bắt được lỗi này từng khối.
2. **Nhúng từng tin khác nhúng theo lô.**
   - Lúc chấm: sắp theo độ dài, lô 32 tin, có phần đệm. App: một tin, không đệm.
   - Sai số dấu phẩy động khoảng 1e-7 đi qua PCA có thể làm một điểm chia của cây đổi phía, và dự đoán lệch hơn 1e-6. K3 đo điều này; nếu xảy ra thì người dùng quyết (mục 3).
3. **Biến phân loại.**
   - Lúc chấm, `astype("category")` trên cả CV lẫn tập khóa: danh mục xếp theo chữ cái trên toàn bộ.
   - Một tin thì chỉ có một mức. Nếu không gán danh mục từ `booster.pandas_categorical`, mã số sẽ sai mà không báo lỗi.
   - Đặc biệt: `huong` trống phải là `"thieu"` (chuẩn NFC).
4. **Kiểu số và thứ tự cột.**
   - TF-IDF chạy float32: tính lại bằng float64 sẽ lệch khoảng 1e-7.
   - PCA phải giữ đúng kiểu vào/ra như lúc chấm.
   - Thứ tự 131 cột phải đúng `feature_name()`.
5. **Script có tác dụng phụ.** `w4_2b_che.py`, `p1_tab_features.py`, `w6_shap_v8.py` không được import, vì import sẽ chạy cả script và ghi đè file. Phải lấy đoạn mã bằng `exec` và chốt md5 đoạn mã.
6. **Trạng thái toàn cục của `regex_extract`.** Hai công tắc `RULE_M2` và `RULE_DIST` phải bằng `True`, như lần tính cuối của `p1_tab_features.py`.
7. **Chuẩn hóa tên.**
   - Khóa đường là `norm_key(NFC(tên))`. Một khóa có thể ứng với nhiều tên gốc (ví dụ "2/9" và "2 Tháng 9").
   - Phường, quận cần NFC.
   - `te_quan` lấy theo quận người dùng chọn. Nếu cùng một phường xuất hiện dưới hai quận trong dữ liệu, danh sách chọn hiện cả hai.
8. **Tập khóa chỉ kiểm được đường đi của đoạn đường chưa thấy.**
   - Cả 926 đơn vị tập khóa đều không có trong CV, nên `te_unit = te_phuong` và `n_unit_train = 0` ở mọi tin kiểm.
   - Đường đi của đoạn đường đã thấy (trường hợp phổ biến nhất trong app) phải nhờ K4 (bảng tra đơn vị) và kiểm C3 trên 51.511 tin.
9. **Luật làm sạch âm thầm.** Quy tắc ×10, chiều sâu < 3 m và khoảng hợp lệ biến giá trị nhập thành trống. Phải báo người dùng (mục 5), nếu không họ tưởng mô hình đã dùng giá trị họ nhập.
10. **Mô hình nhúng ngoài dự án.** Bộ nhớ đệm Hugging Face có thể bị cập nhật hoặc xóa. Phải chốt snapshot và md5, kiểm khi khởi động.
11. **Mô hình đọc từ file khác đối tượng trong bộ nhớ lúc chấm.** File văn bản LightGBM có thể làm tròn ngưỡng chia. K1 kiểm điều này trên 8.324 tin.
12. **Lộ văn bản tập khóa qua cụm từ.** Từ vựng Ridge lấy cụm có ≥ 20 văn bản CV, nên có thể chứa tên môi giới hay gặp. Cần bộ lọc ở mục 6 và người dùng đọc danh sách một lần.
13. **Ngoài phạm vi thời gian.** LightGBM coi mọi `thang_idx > 9` như tháng 3/2026, nên không báo lỗi mà chỉ âm thầm đoán thấp. Vì vậy app không cho chọn tháng sau 03/2026.

---

## Quyết định khi duyệt (người dùng, 26/11/2026)

1. **Khoảng 90%: U0** (cận = dự đoán −0,3748 / +0,4019 trên thang ln; hằng số `q_khoa` của v8 U0 90%).
2. **Thêm 4 ô nhập không bắt buộc:** độ rộng đường, phòng ngủ, phòng tắm, hướng nhà. Để trống thì lấy từ mô tả, đúng thứ tự hợp nhất của dữ liệu học: giá trị nhập (cột gốc, qua khoảng hợp lệ và quy tắc ×10) trước, regex sau. Hướng trống = `"thieu"`.
3. **Kiểm khớp tách hai lớp, thay K3 của mục 3:**
   - **K0a (đường ống):** dữ liệu thô của khoảng 50 tin tập khóa đi qua đường tính một tin, nhưng dùng **vector câu đã lưu** của tập khóa (`cache/w6/dn/vec_che.npy`). Dự đoán phải trùng `du_doan_v8`, lệch ≤ 1e-6 ở mọi tin.
   - **K0b (nhúng từng tin):** như K0a nhưng nhúng lại từng tin một. Ngưỡng chốt trước: |Δ dự đoán thang ln| ≤ 0,001 ở ≥ 99% số tin **và** ≤ 0,01 ở mọi tin. Không đạt thì báo mức lệch, không tự nới.
   - K1, K2, K4 như mục 3. Kiểm md5 (K0 cũ) gộp vào bước đầu của K1.
4. **Cụm từ:**
   - Chỉ hiện cụm từ ảnh hưởng tính từ mô tả **người dùng tự nhập** (màn a).
   - Tin tập khóa (màn b): không hiện cụm từ hay văn bản, chỉ hiện đóng góp theo nhóm đặc trưng (vị trí, diện tích, văn bản, thời gian…).
   - Bỏ việc đọc tay 300 cụm. Bỏ bộ lọc cụm từ cho tập khóa ở C10 và mục 6.
5. **Máy đang nhúng Hà Nội:** viết code ngay; chạy kiểm nhẹ (chỉ Đà Nẵng) khi RAM trống ≥ 3 GB; bước nặng chờ `hn_nhung_cv.py` xong (kiểm bằng log `results/w6/hn/log_hn_nhung_cv.txt`).
6. **Thứ tự:** lõi dự đoán + K0a/K0b/K1/K2/K4 → báo người dùng kết quả kiểm → rồi mới làm giao diện.
7. Không commit (phiên chính commit sau).

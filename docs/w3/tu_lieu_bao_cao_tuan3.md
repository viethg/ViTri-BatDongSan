# Tư liệu báo cáo tuần 3

Chép nguyên từ `docs/w3/SO_VIEC_TUAN3.md`, `results_summary.md` (mục AB đến hết) và `decision_log.md` (mục 17/11/2026 đến hết); không diễn giải. Tạo bởi `src/w3/tu_lieu_tuan3.py`.

Hình: `figures/fig_w3_anh_tong.png` (các biến thể ảnh), `figures/fig_w3_t4_dinh_vi.png` (định vị đơn vị).

---

# Phần 1. Sổ việc: bảng tổng

| # | Việc | Nguồn | Loại | Ưu tiên | Trạng thái |
|---|---|---|---|---|---|
| T0 | Kiểm mốc v6 | Quy trình | Kiểm | Trước tiên | **Xong** (17/11): v6 s42 tái lập đúng, OOF lệch 0 |
| T1 | Tách đóng góp của ảnh: vector ResNet, chỉ số phổ, địa hình | Mentor | Phép mô tả (điểm 90) | Trước mắt | **Xong** (17/11): M1–M3, M5 không khác 0 / chưa xác định; M6 +0,0359; hiệu M4 − (v5 − v4) > 0 |
| T2 | DINOv3 so với ResNet50 làm bộ mã hóa ảnh | Mentor | Phép mô tả (2) + 1 có điều kiện | Trước mắt | **Xong** (17/11): D1 −0,0022 [−0,0060; +0,0004], D2 −0,0013 [−0,0035; +0,0008], không phân biệt được |
| T3 | XGBoost so với LightGBM | Người dùng | So theo cặp | Trước mắt | **Xong** (17/11): XGBoost − v6 = −0,0014 [−0,0028; −0,0002], kém v6 |
| T4 | Ranh giới phường và định vị đơn vị: giải thích, mức ảnh hưởng, chấm tay một mẫu đơn vị | Mentor | Giải thích + đếm mô tả + chấm tay | Trước mắt | **Xong** (17/11): đoạn đường gán đúng tên, đúng phường ở 99,0% [96,9; 100,0] số tin đã định vị (85,7% tin phần CV); một người chấm |
| T5 | Trần của đặc trưng cấp đơn vị | Kế hoạch tuần 2 | Đã có số | — | **Xong** (trích từ phần đóng băng; người dùng duyệt dùng, điểm 97) |
| T6 | Đặc trưng OSM ở nhiều bán kính | Mentor | So theo cặp | Sau | **Xong** (17/11): (v6 + 39 cột) − v6 = −0,0001 [−0,0021; +0,0018], không phân biệt được với 0 |
| T7 | Gán nhãn tay 50 tin để đo độ chính xác regex | Kế hoạch tuần 2 | Đo (không tính phép thử) | Sau | **Xong** (17/11): cả 5 trường "đạt" (đọc đúng 93,1–100%) |
| T8 | Khảo sát Google Open Buildings, Mapillary | Kế hoạch tuần 2 | Khảo sát | Sau | **Xong** (17/11): Open Buildings để tuần 4; Mapillary không làm |
| T9 | Bộ ảnh vệ tinh độ phân giải cao hơn | Người dùng | So theo cặp | Sau cùng (sau T1–T8) | **Xong** (17/11): E1 −0,0026 [−0,0060; +0,0003], E2 −0,0003 [−0,0023; +0,0017], không phân biệt được |
| T10 | Chỉ số trên giá/m² không log (MAE, MdAE, RMSE, R² thang gốc) | Mentor (buổi báo cáo tuần 2) | Chỉ số phụ (không tính phép thử) | Sau T9 | **Xong** (17/11): v6 MAE 21,50 [19,48; 23,59] triệu đồng/m², R² thang gốc 0,6993 |

**Số phép thử của tuần 3** (PROTOCOL 2.4; decision_log điểm 87): ghi thành danh sách riêng trong decision_log. Báo cáo cuối ghi riêng từng phần (tuần 2; thế hệ 2 đã chạy; tuần 3) và tổng. Chỉ đếm phép đã chạy; phép so theo cặp và phép mô tả đều tính, ghi rõ loại; T0 và chấm tay T4 là phép đo, không tính. Không cập nhật con số 22 của phần đóng băng. Hiện tại (đã chạy): **12** (T1: 6 phép mô tả; T6: 1 phép so theo cặp; T3: 1 phép so theo cặp; T2: 2 phép mô tả; T9: 2 phép mô tả).

**Quy tắc đổi bậc cuối** (decision_log điểm 143–144): chỉ quyết sau khi cả T3 và T6 xong; nếu cả hai cùng qua luật 7.2(a) thì mô hình ghép phải có phép so riêng với v6, khai báo trước. **Tình trạng 17/11:** T3 và T6 đều xong và đều không qua luật 7.2(a), nên không có ứng viên đổi bậc cuối; chờ người dùng xác nhận bậc cuối giữ v6.

---

# Phần 2. Sổ việc: các mục T0–T10

### T0. Kiểm mốc v6
- Câu hỏi: pipeline tuần 2 có còn ra đúng số đã báo cáo không.
- Cách kiểm:
  - `git status` sạch; `git describe --tags` để biết đã có commit nào sau tag đóng băng.
  - md5 của `data/processed/df_scope_p1.parquet` và `results/w2/folds_p1.parquet` phải khớp `docs/w2/gen2/BAN_DO_FILE.md` mục 4.
  - Chạy lại v6 (cấu hình `v6_thu_24`, s42): R² phải ra 0,8410 và OOF khớp file đã lưu.
  - Lệch thì dừng và báo.
- Trạng thái: **xong** (17/11/2026). Script `src/w3/t0_kiem_moc.py` (commit `fc1c567`, trước khi chạy); không ghi `registry.csv`, không ghi đè OOF của W2.
- Kết quả (`results/w3/t0_kiem_moc.csv`, `results/w3/log_t0_kiem_moc.txt`): 21 phép kiểm, 20 khớp, 1 lệch.
  - md5 `data/processed/df_scope_p1.parquet` = `0028bac9…`, `results/w2/folds_p1.parquet` = `c81f8c0c…`: khớp `docs/w2/gen2/BAN_DO_FILE.md` mục 4.
  - Thêm ngoài sổ: md5 của 6 file đầu vào còn lại (groups, tab_features, listing_location, unit_xy, OSM, ảnh) khớp md5 ghi kèm OOF v6 s42; `flags_p1.parquet` và file OOF v6 s42 khớp `results/w2/manifest_p1.csv`.
  - `V6_PARAMS` trong `src/lib/features.py` khớp `results/w2/p1_v6_chon.json` (`v6_thu_24`, có cờ tòa căn hộ, 79 cột).
  - Chạy lại v6 s42 (72 giây): R² 0,8409741560 (= `registry.csv` run `20261112_165638_06385b`), MdAPE 13,3818%; 43.187 tin; OOF lệch tuyệt đối lớn nhất 0.
  - Lệch duy nhất: `git status` thấy `?? results/w3/`, là thư mục đầu ra do chính script tạo trước khi kiểm git status. Ngay trước lượt chạy, cây làm việc sạch (chỉ docx và `reports/`). `git describe --tags`: `dong_bang_gen2_20261116-2-gfc1c567` (2 commit của tuần 3 sau tag: sổ việc và script T0).

### T1. Tách đóng góp của ảnh
- Nguồn: mentor.
- Câu hỏi: trong 55 cột ảnh của v5, phần nào đóng góp bao nhiêu (danh sách theo `src/lib/features.py`):
  - 32 cột PCA của vector ResNet50 (`SAT_PCA`);
  - 19 cột phổ Sentinel-2: 6 chỉ số (NDVI, NDBI, MNDWI, độ sáng, tỉ lệ xây dựng, tỉ lệ nước) × 3 cỡ ô, cộng 1 cột độ lệch NDVI ô 1 km. Hậu tố `_150m/_500m/_1500m` là nửa cạnh ô, tức ô cạnh 300 m, 1 km, 3 km (decision_log điểm 92);
  - 4 cột địa hình từ Copernicus DEM 30 m (không lấy từ ảnh Sentinel-2).
- Loại: **phép mô tả** (decision_log điểm 90). Mốc: v4 với tham số bậc thang, như lúc đo v5. Không dùng để đổi mô hình cuối; muốn đưa một nhóm vào mô hình cuối thì làm phép so riêng với v6, luật 7.2 (a) và (c). Cần trả lời được hai ý:
  - đóng góp riêng của từng nhóm khi mô hình đã có OSM;
  - ảnh có trùng thông tin với OSM và tọa độ không. Bản chạy thử tuần 2 từng thấy ảnh chỉ giúp khi chưa có tọa độ. Phần "trùng với tọa độ" dùng đúng định nghĩa và biên ±0,005 của decision_log điểm 8 (S4 − S1), chỉ ở p = 100% (điểm 91).
- Bối cảnh để đọc kết quả (T5): mọi đặc trưng cấp đơn vị cộng lại thêm được tối đa khoảng 0,036 R².
- Ràng buộc:
  - Bộ mã hóa là ResNet50 MoCo của SSL4EO-S12, **3 kênh RGB**.
  - Danh sách cột lấy từ `src/lib/features.py` và `results/w2/log_p1_sat_cols.txt`.
- Khai báo trước: decision_log điểm 109–115, commit `ac52505`; script `src/w3/t1_anh.py` (commit `f1bbb05`).
- Trạng thái: **xong** (17/11/2026). Bước 0 đạt: v4 chạy lại R² 0,8356528419, v5 0,8345464835, lệch 0 so với OOF tuần 2.
- Kết quả (`results/w3/t1_anh.csv`, `results/w3/log_t1_anh.txt`, `figures/fig_w3_t1_anh.png`; bảng đủ ở `results_summary.md` mục AB2). ΔR² [KTC 95%], đọc theo điểm 112:
  - M1 (v4 + PCA ResNet) −0,0010 [−0,0034; +0,0010]; M2 (v4 + phổ) −0,0013 [−0,0037; +0,0006]; M3 (v4 + địa hình) −0,0010 [−0,0027; +0,0006]: cả ba "không phân biệt được với 0".
  - M4 (v3 + ảnh) +0,0035 [−0,0011; +0,0080]; v5 − v4 (tuần 2) −0,0011 [−0,0046; +0,0014]; hiệu M4 − (v5 − v4) +0,0046 [+0,0002; +0,0091], nằm trên 0 → "phần ảnh thêm được trên nền tọa độ đã nằm trong OSM".
  - M5 (S4 − S1) +0,0035 [−0,0014; +0,0082] → "chưa xác định".
  - M6 (v2 + ảnh) − v2 +0,0359 [+0,0264; +0,0460] → "có đóng góp riêng".
- OOF: `results/w2/oof_p1/w3_t1_*__fold_don_vi_s42.parquet`; 5 dòng mới trong `registry.csv`.
- Người dùng chấp nhận kết quả (17/11). **Ghi chú cách viết (không đổi luật):** câu của M4 phải kèm đủ ba số: M4 +0,0035 [−0,0011; +0,0080] (KTC chứa 0); v5 − v4 −0,0011 [−0,0046; +0,0014]; hiệu +0,0046 [+0,0002; +0,0091]. Quan sát R²(v3 + ảnh) ≈ R²(v2 + ảnh) chỉ ghi như phép trừ trên các lượt đã chạy, không phải phép thử.
- Vào báo cáo tuần 3 ở: phần kết quả ảnh vệ tinh.

### T2. DINOv3 so với ResNet50
- Nguồn: mentor. Đây là phép so thực nghiệm; ResNet vẫn giữ để so.
- Câu hỏi: thay vector ResNet50 bằng vector DINOv3 ở đúng vị trí đó trong mô hình thì R² đổi bao nhiêu.
- Đã có sẵn, dùng lại: giấy phép đã kiểm và cấu hình một lượt đã khai ngày 14/11 (decision_log điểm 24–29).
  - Mô hình: `facebook/dinov3-vitl16-pretrain-sat493m`.
  - Cấu hình: RGB, cửa sổ 2,24 km, token CLS, PCA 32 chiều.
- Đã chốt (decision_log điểm 88): T2 là "đúng một lượt DINOv3" theo cấu hình điểm 27; bỏ điều kiện "hoãn đến khi B xong"; hai phép đọc DINOv3 của hướng A đóng băng cùng A.
- Phải chốt lại trong khai báo tuần 3: so với mốc nào (đặt cạnh các biến thể của T1).
- Trước khi tải:
  - người dùng tự chấp nhận điều khoản trên Hugging Face;
  - tải khoảng 1,2 GB; phải hỏi người dùng trước.
- Giới hạn ghi trước: mô hình học trên ảnh 0,6 m, còn ảnh đưa vào là 10 m.
- Báo cáo phải có dòng ghi nhận DINOv3 theo giấy phép.
- Trạng thái: chờ duyệt khai báo. Người dùng đã được cấp quyền trên Hugging Face (17/11). Đã tải trọng số `facebook/dinov3-vitl16-pretrain-sat493m`, phiên bản `f692fa42da72c6797b67cd73494a168d1120d3ee`, 1,213 GB (vào bộ nhớ đệm Hugging Face của máy, không vào git). Nạp bằng transformers 5.8.1: `DINOv3ViTModel`, 303 triệu tham số, 201 token (1 token lớp, 4 token đệm, 196 ô ảnh); `pooler_output` = token lớp.
- Khai báo trước: decision_log điểm 156–166 (commit `b9ece30`); script `src/w3/t2_dinov3.py` (commit `b965b88`). Số phép thử: 2 mô tả (D1, D2) + tối đa 1 so theo cặp có điều kiện.
- **Bước 0 đạt** (`results/w3/log_t2_dinov3.txt`, `results/w3/t2_buoc0.json`): (a) tái lập PCA + gộp SSL4EO, 32 cột × 51.511 tin, lệch 0; (b) DINOv3 0,71 giây mỗi ảnh (64 điểm), ước tổng 1,3 giờ. Đạt điều kiện điểm 159 → trích toàn bộ đã khởi động lúc 17:37 ngày 17/11, tiến trình độc lập (nhật ký `results/w3/log_t2_trich.txt`).
- **Trích xong** (17/11, 17:37 → 19:37; máy ngủ 18:28–19:00, tiến trình tạm dừng rồi chạy tiếp; nhật ký `results/w3/log_t2_trich.txt`): 25 khối, đủ 6.357 điểm × 1.024 chiều, hữu hạn; `cache/w3/emb_dinov3_224.npy` md5 `155fd4c63dd8e62a4101926871da2f2d` (không vào git). 492 hàng vector trùng nhau = đúng 492 điểm nằm cùng ô ảnh 10 m với một điểm khác (479 ô, mỗi ô thuộc các đơn vị khác nhau, ví dụ cùng con đường ở hai phường giáp nhau).
- PCA DINOv3 32 chiều khớp trên 6.357 điểm; trên điểm phần CV giữ 80,5% phương sai (8 chiều đầu 57,4%). Mức tin: `data/interim/sat_dinov3_p1.parquet` (51.511 × 32 cột `dv3_pcXX_tb`).
- Hai hình kiểm vector: `figures/fig_w3_t2_lang_gieng.png` (6 quận Cẩm Lệ, Hải Châu, Liên Chiểu, Ngũ Hành Sơn, Sơn Trà, Thanh Khê; DINOv3 và SSL4EO), `figures/fig_w3_t2_tuong_quan.png` (1.925 đơn vị phần CV).
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t2_dinov3.csv`, `results/w3/log_t2_mota.txt`; `results_summary.md` mục AB7), kịch bản chính, s42, nền v4, tham số bậc thang, bộ lấy mẫu lại chung với T1:
  - Tỉ lệ phương sai PCA 32 chiều giữ lại (điểm phần CV): DINOv3 80,5%; ResNet50 SSL4EO 92,0%.
  - M1 (T1, đặt cạnh): −0,0010 [−0,0034; +0,0010].
  - D1 = (v4 + 32 PCA DINOv3) − v4: −0,0022 [−0,0060; +0,0004] → "không phân biệt được với 0".
  - D2 = (v4 + DINOv3) − (v4 + ResNet50): −0,0013 [−0,0035; +0,0008] → "không phân biệt được".
  - Điểm 163: D1 không nằm trên 0 → không chạy phép so với v6.
  - Số phép thử T2: 2 (mô tả).
- Vào báo cáo tuần 3 ở: phần ảnh vệ tinh, cạnh T1. Báo cáo phải có dòng ghi nhận dùng DINOv3 theo giấy phép.

### T3. XGBoost
- Nguồn: người dùng.
- Câu hỏi: với cùng thông tin, XGBoost có tốt hơn LightGBM không.
- Ràng buộc để so công bằng:
  - cùng bộ đặc trưng của v6, cùng cách chia s42;
  - cùng ngân sách tinh chỉnh với v6: một vùng tìm kiếm và 40 cấu hình rút ngẫu nhiên, ghi trước khi chạy;
  - ô trống để mô hình tự xử lý.
- Đọc theo luật 7.2(a). Đây là thay mô hình, không phải thêm thành phần, nên không áp (c).
- Nếu XGBoost qua luật so với v6, người dùng quyết có đổi bậc cuối không. Quyết định đó phải ghi trước khi mở tập kiểm tra cuối. "v6" trong danh sách chấm = bậc cuối lúc mở; số mục chấm không tăng (decision_log điểm 89).
- `xgboost` 3.4.1 đã cài bằng pip (17/11).
- Khai báo trước: decision_log điểm 132–139 (commit `7a9f93e`); quy tắc bậc cuối 143–144. Script `src/w3/t3_xgboost.py` (commit `b3d3932`).
- Trạng thái: đang chạy. **Bước 0 đạt** (`results/w3/log_t3_xgboost.txt`):
  - (a) v6 đưa `loai` (4 giá trị) và `huong` (13 giá trị, gồm "thieu") vào LightGBM dưới dạng category của pandas → XGBoost nhận category (`enable_categorical=True`, `max_cat_to_onehot=4`).
  - (b) 40 cấu hình rút trùng đúng 40 cấu hình của v6, cùng thứ tự (`results/w3/t3_cauhinh.csv`).
  - (c) v6 chạy lại qua lớp con: R² 0,8409741560, OOF lệch 0.
  - (d) Một cấu hình XGBoost (song sinh `v6_thu_24`): 306 giây; ước 40 cấu hình khoảng 99 phút (thô). R² của lượt này lộ ra trước lượt chính; không dùng cho quyết định (decision_log điểm 146).
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t3_xgboost.csv`, `results/w3/t3_tim.csv`; `results_summary.md` mục AB5):
  - Cấu hình được chọn: `w3_t3_thu_24` (song sinh `v6_thu_24`), chạy lại khớp OOF lúc tìm (lệch 0).
  - w3_t3: R² 0,8396, MdAPE 13,46%; v6: R² 0,8410, MdAPE 13,38%.
  - ΔR² (w3_t3 − v6) −0,0014 [−0,0028; −0,0002] → theo điểm 136: "kém v6".
  - Mô tả (điểm 137): XGBoost hơn LightGBM ở 2/40 cặp song sinh; trung vị hiệu R² −0,0015.
  - Giới hạn: vùng tìm kiếm thiết kế cho LightGBM rồi dịch sang XGBoost; kết luận chỉ cho vùng này.
  - Số phép thử T3: 1.
- Vào báo cáo tuần 3 ở: phần mô hình.

### T4. Ranh giới phường và định vị đơn vị: giải thích, mức ảnh hưởng, chấm tay một mẫu
- Nguồn: mentor hỏi về độ chính xác. Người dùng hiểu rằng mentor chưa rõ phương pháp. Báo cáo tuần 2 (mục 6) đã ghi góp ý là "kiểm định độ chính xác của bước định vị đơn vị, bằng cách chấm tay một mẫu đơn vị trên bản đồ".
- Loại: **giải thích phương pháp + một phép đếm mô tả + chấm tay một mẫu đơn vị** (phần 3 bên dưới).
  - Ranh giới không do mô hình dự đoán. Nó được dựng bằng quy tắc tường minh: lấy đa giác Kontur 2023 (đóng gói từ OSM), rồi gộp 56 → 47 phường theo bảng quy đổi. Vì vậy không có lỗi kiểu "bịa" như LLM.
  - Nhưng đầu vào có thể lệch:
    - đa giác do cộng đồng OSM vẽ, chưa đối chiếu nguồn chính thức;
    - bảng quy đổi lấy từ báo chí;
    - hai điều chỉnh một phần (Hòa Minh, Thuận Phước) không thể hiện được.
- Câu hỏi:
  - ranh giới được dùng ở bước nào của việc định vị đơn vị;
  - nếu ranh giới lệch thì kết quả nào đổi;
  - bao nhiêu tin và đơn vị thực sự phụ thuộc vào ranh giới.
- Nguồn đọc (bản `_p1`, decision_log điểm 94):
  - decision_log mục 08/11 (điểm 1–6) và 09/11 (điểm 1–5);
  - `results_summary.md` mục F (số của bản cũ, chỉ để hiểu quy tắc);
  - code quy tắc: `src/w2/p1_location.py`;
  - `data/interim/units_match_p1.csv`, `data/interim/ward_mismatch_p1.csv`;
  - cột `co_giap_ranh`, `muc_vi_tri`, `ly_do` trong `data/interim/listing_location_p1.parquet`.
- Phép đếm: số tin và số đơn vị theo đủ các nhánh thật của quy tắc (`src/w2/p1_location.py`):
  - `exact`: khớp đúng tên, đoạn đường nằm trong phường nới 30 m, dài ≥ 30 m;
  - `giap_ranh`: khớp đúng tên, cách phường dưới 300 m;
  - `ref`: khớp theo số hiệu (ĐT, QL), trong phường hoặc giáp ranh;
  - `lech_xa`: cách phường từ 300 m, chuyển về mức phường; tách 300 m – 1 km và trên 1 km;
  - `khong_khop`: không có đường cùng tên hay số hiệu trên OSM, mức phường;
  - `so_trung_ten`: đường đánh số trùng tên ở nhiều nơi trong phường, mức phường.
- **Chấm tay một mẫu đơn vị** (bổ sung 17/11, người dùng quyết):
  - Câu hỏi: trong các đơn vị đã định vị ở mức đường × phường, bao nhiêu phần trăm được gán đúng đoạn đường trên bản đồ.
  - Lý do cần chấm: ranh giới phường là quy tắc tường minh, nhưng bước khớp tên đường trong tin với đường OSM (khớp tên, khớp số hiệu đường, đường tên dạng số) có thể chọn sai.
  - Ràng buộc:
    - phải nhanh, và thiết kế sao cho người dùng chấm tiện nhất có thể; người dùng là người chấm;
    - chỉ rút từ phần CV, không lấy đơn vị thuộc tập kiểm tra cuối;
    - tiêu chí đúng/sai, cỡ mẫu, cách rút và cách đọc kết quả ghi vào decision_log và commit **trước khi chấm**;
    - đây là phép đo, không phải phép thử mô hình: không sửa bước định vị trong tuần 3 theo kết quả chấm. Nếu tỉ lệ sai đáng kể thì ghi vào giới hạn và để người dùng quyết hướng sửa.
  - Kiến trúc sư đề xuất thiết kế (cỡ mẫu, cách rút, cách hiển thị, tiêu chí) để người dùng duyệt.
- Kết quả cần ra: một sơ đồ các bước, kèm bảng đếm, kèm tỉ lệ đúng của mẫu chấm tay (có khoảng tin cậy). Phần giải thích và phép đếm chỉ đọc file, không học mô hình.
- Khai báo trước: decision_log điểm 100–108, commit `ac52505`; script `src/w3/t4_dinh_vi.py` (commit `e4f503e`, nhãn hình sửa ở `a04d023`).
- Trạng thái: đang chạy.
  - Phần 1–2 xong: `figures/fig_w3_t4_dinh_vi.png`, `results/w3/t4_dem.csv`, `results/w3/log_t4_dinh_vi.txt`.
  - Bảng đếm chính (`results_summary.md` mục AB3): mức đường × phường 1.925 đơn vị / 37.002 tin (85,7% phần CV; 84,9% của báo cáo tuần 2 tính trên 51.511 tin). Phụ thuộc chặt vào ranh giới: (a) 655 tin (1,5%), (b) 620 tin (1,4%), (c) 4.421 tin (10,2%, cận trên).
  - Tầng mẫu sửa theo decision_log điểm 116–121 (commit `a37bbf3`): tầng B = đơn vị exact có mảnh cách nhau > 500 m. Mẫu 80 đơn vị: A 48, B 7, C 15, D 10 (`data/labels/w3/t4_khoa.csv`).
  - File chấm `src/w3/t4_cham_tay.html`. Người dùng chấm xong 80 thẻ; nhãn `data/labels/w3/t4_nhan.csv` (commit nguyên trạng `b81dbe1`, kiểm đủ 80 thẻ, mỗi thẻ một nhãn, khớp khóa).
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t4_cham.csv`, `results/w3/t4_cham_sai_mot_phan.csv`; bảng đủ ở `results_summary.md` mục AB3):
  - Nhãn: Đúng 75, Một phần 4, Sai 1, Không chấm được 0 (không chạm ngưỡng 15%).
  - Chỉ số chính (tỉ lệ tin đúng, chỉ "Đúng"): **99,0% [96,9; 100,0]**; chỉ số phụ ("Đúng" hoặc "Một phần"): 100,0% [100,0; 100,0].
  - Theo tầng, tỉ lệ đơn vị "Đúng" [Wilson 95%]: A 47/48 = 97,9% [89,1; 99,6]; B 5/7 = 71,4% [35,9; 91,8]; C 14/15 = 93,3% [70,2; 98,8]; D 9/10 = 90,0% [59,6; 98,2].
  - Đọc theo luật (điểm 107): tỉ lệ sai 1,0% (< 10%), cận trên 3,1% (< 15%) → không "đáng kể". Người dùng chấp nhận kết quả (17/11).
  - **Câu chính:** "đoạn đường gán đúng là con đường mang tên đó, trong phường đó, ở khoảng 99,0% [96,9; 100,0] số tin đã định vị (85,7% tin phần CV)".
  - **Giới hạn:** một người chấm; không đo mức đồng ý giữa hai người chấm.
  - Thẻ "Sai": the_23 (D, Quốc lộ 1A, Hòa Hiệp Bắc, 1 tin). Thẻ "Một phần": the_38 (A, Ông Ích Khiêm, Phước Ninh, 10 tin); the_49 (B, Đà Sơn, Hòa Khánh Nam, 58 tin); the_59 (B, Trường Chinh, Hòa Thọ Đông, 4 tin); the_51 (C, Cách Mạng Tháng Tám, Hòa Xuân, 1 tin). Không sửa bước định vị.
- Vào báo cáo tuần 3 ở: phần vị trí (trả lời câu hỏi của mentor về độ chính xác định vị).
  - Sửa trước khi có kết quả: khóa đơn vị đổi sang `unit_cv` của `groups_p1` (`unit_id` của `listing_location_p1` trống ở tin mức phường).

### T5. Trần của đặc trưng cấp đơn vị (đã có)
- Kết quả, trích nguyên từ phần đóng băng:
  - 22,6% [19,1; 26,1] sai số bình phương của v6 nằm giữa các đơn vị;
  - suy ra trần khoảng 0,036 R² (= 22,6% × (1 − 0,841));
  - bản bỏ 87 tin lệch quá 5 lần: 27,1% [23,1; 31,0].
- Nguồn:
  - `results/w2/log_g2_do_re.txt`;
  - `results_summary.md` mục Y;
  - decision_log điểm 34 (cách tính) và 40 (kết quả).
- Người dùng duyệt dùng làm khung đọc cho T1, T2 (decision_log điểm 97).
- Vào báo cáo tuần 3 ở: phần kết quả, làm khung đọc cho T1 và T2.

### T6. Đặc trưng OSM ở nhiều bán kính
- Nguồn: mentor (người dùng làm rõ ngày 17/11).
- Câu hỏi: tính đặc trưng OSM (ví dụ số tiện ích trong bán kính x km) ở nhiều bán kính, lớn hơn và nhỏ hơn hiện nay, thì R² đổi bao nhiêu.
- Ý của mentor: hiện mới dùng một cỡ vùng; thử vài mốc x khác nhau để tạo thành đặc trưng mới.
- Hiện trạng: cửa sổ ảnh là 2,24 km (224 điểm ảnh × 10 m, khớp đầu vào 224 × 224 của ResNet); chỉ số phổ ở ô cạnh 300 m, 1 km, 3 km; OSM có bán kính riêng (tên cột trong `src/lib/features.py` có 250 m, 500 m, 1.000 m). Kiến trúc sư đối chiếu các bán kính OSM đang có trong code trước khi thiết kế.
- Cỡ cửa sổ ảnh (góp ý mentor ở báo cáo tuần 2 mục 6) không thuộc T6; không làm trong tuần 3, xét lại ở T9 (decision_log điểm 98).
- Loại: so theo cặp, luật 7.2(a), không áp (c). Mốc: v6 (tham số v6_thu_24, không tinh chỉnh lại).
- Khai báo trước: decision_log điểm 123–131, đính chính 140 (commit `7a9f93e`, `17507ef`). 39 cột mới ở bán kính {250; 500; 1.000; 2.000} m; 1 phép so (v6 + 39 cột) − v6; 2 phép mô tả chỉ chạy nếu phép so qua luật. Không tải dữ liệu mới.
- Trạng thái: đang chạy. **Bước 0 đạt** (`results/w3/log_t6_osm.txt`): tính lại 29 cột cũ khớp W2 ở mức đơn vị (2.467 đơn vị) và mức tin (51.511 tin), sai lệch tuyệt đối lớn nhất 0, NaN lệch 0. 39 cột mới lưu ở `data/interim/osm_ban_kinh_p1.parquet` (md5 `3bcf554e1cc427add703a9a0d249e40c`, không nằm trong git), tỉ lệ thiếu 0.
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t6_osm.csv`; `results_summary.md` mục AB4):
  - v6 + 39 cột (118 cột): R² 0,8409, MdAPE 13,30%; v6: R² 0,8410, MdAPE 13,38%.
  - ΔR² −0,0001 [−0,0021; +0,0018] → theo điểm 126: "không phân biệt được với 0".
  - Điểm 128: không qua luật → không chạy hai phép mô tả.
  - Số phép thử T6: 1.
- **Giới hạn:**
  - Tham số v6_thu_24 dùng nguyên, không tinh chỉnh lại cho 118 cột.
  - Bảng tóm tắt 39 cột mới trong log bước 0 tính trên cả 8.324 tin của tập kiểm tra cuối (chỉ giá trị đặc trưng OSM, không có giá hay y). Chấp nhận, không làm lại (decision_log điểm 141). Cùng loại với tiền lệ PCA ảnh khớp trên mọi điểm lấy mẫu, kể cả tập kiểm tra cuối (decision_log 12/11, giai đoạn 2 điểm 9, giai đoạn 3 điểm 3). Từ nay mọi thống kê in ra chỉ tính trên phần CV (điểm 142).
- Vào báo cáo tuần 3 ở: phần OSM.

### T7. Nhãn tay 50 tin cho regex
- Nguồn: kế hoạch tuần 2.
- Gán mù 50 tin, không xem gợi ý, theo tiêu chí PROTOCOL 3.4.
- Mẫu mới 50 tin (decision_log điểm 95): ngoài vùng phát triển regex, ngoài mẫu 150 tin, ngoài tập kiểm tra cuối. Không dùng 50 tin đầu của mẫu 150 tin vì mẫu đó đã dùng để sửa regex.
- Khai báo trước: decision_log điểm 149–155 (commit `593b6e8`). Phép đo, không tính vào số phép thử. Quy ước lửng: nhập số tầng không kể lửng + ô "có lửng"; chỉ số chính số tầng chỉ trên tin không có lửng. Ngưỡng: "đạt" ≥ 90%; "kém rõ rệt" khi < 85% và cận trên Wilson < 90%; còn lại "chưa rõ". Không tự kích hoạt LLM.
- Trạng thái: đang chạy. Mẫu 50 tin (25 nhà, 25 đất) rút từ khung 33.795 tin phần CV (`results/w3/log_t7_regex.txt`). File gán `src/w3/t7_gan_nhan.html`; khóa `data/labels/w3/t7_khoa.csv` (người gán không mở). Người dùng gán xong 50 tin; nhãn `data/labels/w3/t7_nhan.csv` (commit nguyên trạng `36ea59c`; kiểm đủ 50 tin, khớp khóa, giá trị hợp lệ).
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t7_regex.csv`; bảng đủ ở `results_summary.md` mục AB6). Độ đọc đúng của regex [Wilson 95%], đọc theo điểm 154:
  - Mặt tiền 30/31 = 96,8% [83,8; 99,4] → đạt; độ rộng đường 27/29 = 93,1% [78,0; 98,1] → đạt; số tầng (tin không có lửng) 17/17 = 100% [81,6; 100] → đạt; phòng ngủ 12/12 = 100% [75,8; 100] → đạt; phòng vệ sinh 9/9 = 100% [70,1; 100] → đạt.
  - Bỏ sót và đọc thừa báo kèm ở results_summary; ô "?": mặt tiền 1, độ rộng đường 3, số tầng 1, phòng ngủ 2, phòng vệ sinh 1.
  - Số tầng có lửng (2 tin, mô tả): 1 tin khớp quy ước lửng = 0,5; 1 tin không khớp quy ước nào.
  - 15 dòng regex khác nhãn liệt kê ở `results/w3/t7_regex_sai.csv`; không sửa regex. Kết quả không tự kích hoạt LLM; người dùng quyết.
- Giới hạn: một người gán; mẫu nhỏ.

### T8. Khảo sát nguồn ảnh khác
- Nguồn: kế hoạch tuần 2.
- Nguồn cần khảo sát:
  - Google Open Buildings (đường viền công trình);
  - Mapillary (ảnh mặt đường).
- Với mỗi nguồn: kiểm độ phủ ở Đà Nẵng và **đọc điều khoản gốc** trước khi tải bất cứ gì. Không cào dữ liệu.
- **Trạng thái: xong** (17/11/2026). Khảo sát do LLM làm ngày 17/11, người dùng chuyển kết quả vào đây; không tải gì.
- **Google Open Buildings v3:**
  - Có Việt Nam.
  - Giấy phép kép CC BY 4.0 hoặc ODbL v1.0, người dùng chọn; đề nghị trích arXiv:2107.12283.
  - Suy luận tháng 5/2023 trên ảnh 50 cm; ảnh có nơi cũ vài năm; khó ở khu nhà san sát và nhà cao tầng.
  - Bản 2.5D Temporal: 2016–2023, cùng giấy phép, độ phân giải hiệu dụng khoảng 4 m.
  - Chưa đo dung lượng ô chứa Đà Nẵng.
- **Mapillary:**
  - Ảnh CC BY-SA 4.0.
  - Terms of Use (hiệu lực 15/02/2024): §5 cấm data mining/robot nếu không được phép; §11 phải đăng ký client_id; §3(c) mục không được phép cụ thể cần phép bằng văn bản.
  - Độ phủ Đà Nẵng chưa kiểm.
- **Đề xuất:** Open Buildings vào mục "Để tuần 4" (so theo cặp với v6, luật (a) và (c); là đặc trưng cấp đơn vị nên chịu trần 0,036). Mapillary không làm.

### T9. Bộ ảnh vệ tinh độ phân giải cao hơn
- Nguồn: người dùng (17/11).
- Câu hỏi: thay ảnh Sentinel-2 10 m bằng một bộ ảnh độ phân giải tốt hơn mà người dùng đã thu thập thì R² đổi bao nhiêu.
- Thứ tự: chỉ làm sau khi T1–T8 xong. Người dùng lưu ý rằng độ phân giải có thể không phải điểm nghẽn chính. Khung đọc là trần ở T5.
- Chưa thiết kế, chưa khai báo. Khi tới lượt:
  - kiểm nguồn và điều khoản sử dụng của bộ ảnh trước khi dùng (như T8);
  - đây là thành phần ảnh, nên phải qua cả (a) và (c) của luật 7.2.
- **Nguồn và ràng buộc (người dùng, 17/11):** bộ ảnh khoảng 0,6 m do mentor cung cấp, nằm ở `D:\Download\anh-ve-tinh-da-nang`; điều khoản do bên cung cấp quy định. Chỉ dùng trên máy này; không đưa lên nền tảng ngoài; không commit ảnh vào git; không ghi tên tổ chức cung cấp trong code, commit hay tài liệu.
- **Kiểm kê lần 1 (17/11, chiều):** thư mục lúc đó là bản giải nén dở (12.233/82.064 file), phủ 8/6.357 điểm. Người dùng đã thay bằng bản đủ ở cùng đường dẫn.
- **Kiểm kê lần 2 (17/11, tối; `src/w3/t9_kiem_ke.py`, `results/w3/log_t9_kiem_ke.txt`, `results/w3/t9_o_loi.csv`):**
  - 82.064 file JPEG, đúng 82.064 dòng manifest; không file ngoài manifest, không dòng thiếu file, không tên trùng.
  - Mở được cả 82.064 file; đều 256 × 256 điểm ảnh, RGB. Ô trắng toàn phần 5, ô đen toàn phần 0, ô gần như một màu 6 (danh sách tên file ở `t9_o_loi.csv`).
  - Tọa độ: tâm và khung ô trong manifest khớp tâm và khung tính từ chỉ số ô (z18, Web Mercator), sai lệch lớn nhất 0,000 m.
  - Độ phân giải: 0,574 m/điểm ảnh ở vĩ độ 16,04°; mỗi ô khoảng 147 m.
  - Dung lượng 0,86 GB (0,7–34,2 KB mỗi file, trung vị 10,3 KB). Không có ngày chụp (EXIF trống; manifest không có cột ngày).
  - Độ phủ (chỉ thống kê phần CV): ô chứa điểm có ảnh ở 5.087/5.087 điểm phần CV; 1.925/1.925 đơn vị phần CV; 43.187/43.187 tin phần CV (100%) có đặc trưng ảnh. Với 3×3 và 5×5 ô quanh điểm: vẫn 100%; với 7×7 ô: 5.086/5.087 điểm.
  - Số ảnh phải trích (đếm từ tọa độ): 5.936 vị trí điểm ảnh 0,6 m khác nhau; 7.869 ô z18 khác nhau trong 3×3 ô quanh các điểm; 11.155 trong 5×5.
- Khai báo trước: decision_log điểm 167–181 (ràng buộc dữ liệu 167–168). DINOv3 bản vệ tinh; cỡ vùng B (trung bình 3×3 ô quanh điểm, khoảng 440 m; 7.869 ô); E1, E2 đặt cạnh M1, D1; phép so với v6 chỉ khi KTC của E1 nằm trên 0. Giới hạn: E2 khác Sentinel-2 ở cả độ phân giải lẫn cỡ vùng.
- Bước 0 đạt (`results/w3/log_t9_anh06.txt`): tái lập gộp lệch 0; 5/5 điểm đúng ô, đủ 9 file; 0,70 giây mỗi ảnh, ước 1,53 giờ.
- Trích 7.869 ô (`results/w3/log_t9_trich.txt`, 20:48–22:46): tiến trình bị ngắt sau khối 9/31 bởi tín hiệu Ctrl+C (dòng `^C` trong `log_t9_trich_stdout.txt`); khởi động lại với nhóm tiến trình riêng, tiếp từ khối 10, không mất khối nào. Kiểm tự động (điểm 176) đạt. 0/5.087 điểm phần CV có ô trắng hoặc một màu trong 3×3 ô.
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t9_anh06.csv`; `results_summary.md` mục AB8):
  - Tỉ lệ phương sai PCA 32 chiều giữ lại (điểm phần CV): ảnh 0,6 m 91,5%; DINOv3 Sentinel-2 80,5%.
  - Đặt cạnh: M1 −0,0010 [−0,0034; +0,0010]; D1 −0,0022 [−0,0060; +0,0004].
  - E1 = (v4 + 32 PCA ảnh 0,6 m) − v4: −0,0026 [−0,0060; +0,0003] → "không phân biệt được với 0".
  - E2 = (v4 + ảnh 0,6 m) − (v4 + DINOv3 Sentinel-2): −0,0003 [−0,0023; +0,0017] → "không phân biệt được". E2 khác Sentinel-2 ở cả độ phân giải lẫn cỡ vùng.
  - Điểm 178: E1 không nằm trên 0 → không chạy phép so với v6.
  - Số phép thử T9: 2 (mô tả).
- Vào báo cáo tuần 3 ở: phần ảnh vệ tinh, cạnh T1, T2.

### T10. Chỉ số trên giá/m² không log
- Nguồn: mentor, buổi báo cáo tuần 2.
- Câu hỏi: trên thang giá/m² gốc (triệu đồng/m²), các mô hình sai bao nhiêu (MAE, MdAE, RMSE, R² thang gốc, MdAPE).
- Loại: chỉ số phụ để báo cáo (như PROTOCOL 7.4); không thay R² thang log, không dùng để giữ/bỏ, không tính phép thử.
- Khai báo trước: decision_log điểm 182–186. Tính từ OOF đã lưu, giá/m² dự đoán = exp(OOF), không hiệu chỉnh độ lệch; KTC bootstrap 1.000 lần theo nhóm đơn vị, seed 42; chung và riêng nhà / đất / Shophouse. Phạm vi: v0–v6 (s42) và mọi mô hình của T1, T2, T3, T6, T9; ΔMAE theo cặp.
- Thứ tự: sau T9.
- **Trạng thái: xong** (17/11/2026). Kết quả (`results/w3/t10_thang_goc.csv`; bảng đủ, chung và theo nhà / đất / Shophouse, ở `results_summary.md` mục AB9). Đơn vị triệu đồng/m², nhóm chung, n = 43.187:
  - v1: MAE 30,64 [28,05; 33,53]; R² thang gốc 0,5212. v4: MAE 22,12 [20,16; 24,15]; R² thang gốc 0,6919. v6: MAE 21,50 [19,48; 23,59]; MdAE 10,80; RMSE 43,68; R² thang gốc 0,6993 [0,6601; 0,7377]; MdAPE 13,38%.
  - ΔMAE theo cặp: v1 − v0 −21,413; v2 − v1 −4,461; v3 − v2 −2,952; v4 − v3 −1,106; v5 − v4 +0,037 [−0,126; +0,226]; v6 − v4 −0,616 [−0,767; −0,449]. Các phép so tuần 3: xem results_summary.
  - Kiểm: MdAPE thang gốc của v4, v6 trùng registry. Không thiếu file OOF.
  - Giới hạn: exp(dự đoán log) gần trung vị nên RMSE thang gốc hơi bất lợi.
- Vào báo cáo tuần 3 ở: phần kết quả mô hình (bảng thang gốc).
---

## 5. Để tuần 4 (ghi lại, không làm trong tuần 3)

- **Gộp các cách viết khác nhau của cùng một hướng trong `huong`** (ví dụ "Tây - Bắc" / "Tây Bắc", "Đông - Nam" / "Đông Nam"; 13 giá trị ở phần CV gồm "thieu"). v6 và T3 dùng nguyên như nhau, nên không sửa trong tuần 3 (decision_log điểm 147). Nguồn: phát hiện khi làm bước 0 của T3, 17/11.
- **Google Open Buildings v3 làm đặc trưng cấp đơn vị** (từ T8, 17/11): so theo cặp với v6, luật 7.2 (a) và (c) (dữ liệu mới). Là đặc trưng cấp đơn vị nên chịu trần khoảng 0,036 R² (T5). Trước khi tải: đo dung lượng ô chứa Đà Nẵng, chọn giấy phép (CC BY 4.0 hoặc ODbL v1.0), hỏi người dùng.

---

# Phần 3. Số phép thử tuần 3 theo từng việc

| Việc | Nội dung | Loại | Số phép thử |
|---|---|---|---:|
| T0 | Kiểm mốc v6 | phép đo | 0 |
| T1 | Tách đóng góp của ảnh (M1–M6) | mô tả | 6 |
| T2 | DINOv3 so với ResNet50 (D1, D2) | mô tả | 2 |
| T3 | XGBoost so với v6 | so theo cặp | 1 |
| T4 | Ranh giới phường, định vị đơn vị, chấm tay | phép đo | 0 |
| T6 | OSM nhiều bán kính so với v6 | so theo cặp | 1 |
| T7 | Nhãn tay 50 tin cho regex | phép đo | 0 |
| T9 | Ảnh 0,6 m (E1, E2) | mô tả | 2 |
| T10 | Chỉ số thang gốc | chỉ số phụ | 0 |
| **Tổng tuần 3** | | 10 mô tả, 2 so theo cặp | **12** |

Phép đo (T0, T4, T7) và chỉ số phụ (T10) không tính (decision_log điểm 87, 155, 182). Phép so có điều kiện của T2 không chạy; của T9: không chạy.

---

# Phần 4. results_summary.md, mục AB đến hết

## AB. Tuần 3 (từ 17/11/2026; sổ việc `docs/w3/SO_VIEC_TUAN3.md`; chỉ phần CV, 43.187 tin)

### AB1. T0: kiểm mốc v6 (`results/w3/t0_kiem_moc.csv`, `results/w3/log_t0_kiem_moc.txt`)
- md5 `data/processed/df_scope_p1.parquet`, `results/w2/folds_p1.parquet` và 8 file đầu vào khác khớp số đã ghi.
- Chạy lại v6 s42: R² 0,8409741560 (= `registry.csv` run `20261112_165638_06385b`), MdAPE 13,3818%; OOF lệch tuyệt đối lớn nhất 0.

### AB2. T1: tách đóng góp của ảnh (phép mô tả; khai báo decision_log điểm 109–115; `results/w3/t1_anh.csv`, `results/w3/log_t1_anh.txt`, `figures/fig_w3_t1_anh.png`)
Kịch bản chính, lần chia s42, tham số bậc thang (400 cây, 31 lá). KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị, seed 42, một bộ lấy mẫu lại chung cho mọi phép.
- Bước 0: v4 và v5 chạy lại khớp OOF tuần 2 (R² 0,8356528419 và 0,8345464835; lệch tuyệt đối lớn nhất 0).

| Phép | So sánh | R² mô hình | R² mốc | ΔR² [KTC 95%] | % của 0,036 | Đọc theo luật (điểm 112) |
|---|---|---:|---:|---|---:|---|
| M1 | (v4 + PCA ResNet, 32 cột) − v4 | 0,8347 | 0,8357 | −0,0010 [−0,0034; +0,0010] | −2,7 | không phân biệt được với 0 |
| M2 | (v4 + chỉ số phổ, 19 cột) − v4 | 0,8343 | 0,8357 | −0,0013 [−0,0037; +0,0006] | −3,7 | không phân biệt được với 0 |
| M3 | (v4 + địa hình, 4 cột) − v4 | 0,8347 | 0,8357 | −0,0010 [−0,0027; +0,0006] | −2,8 | không phân biệt được với 0 |
| — | v5 − v4 (OOF tuần 2) | 0,8345 | 0,8357 | −0,0011 [−0,0046; +0,0014] | −3,1 | chỉ báo số |
| M4 | (v3 + ảnh đủ, 55 cột) − v3 | 0,8267 | 0,8232 | +0,0035 [−0,0011; +0,0080] | +9,7 | xem dòng hiệu |
| M4 − (v5 − v4) | hiệu hai mức tăng của ảnh | — | — | +0,0046 [+0,0002; +0,0091] | +12,8 | "phần ảnh thêm được trên nền tọa độ đã nằm trong OSM" |
| M5 | S4 − S1 = (v2 + ảnh đủ) − v3 | 0,8267 | 0,8232 | +0,0035 [−0,0014; +0,0082] | +9,7 | chưa xác định |
| M6 | (v2 + ảnh đủ) − v2 | 0,8267 | 0,7908 | +0,0359 [+0,0264; +0,0460] | +99,7 | có đóng góp riêng |

- MdAPE (%): M1 13,88; M2 13,95; M3 13,95; v3 + ảnh 14,54; v2 + ảnh 14,67 (mốc v4 tuần 2: 13,99).
- M4 và M5 cùng +0,0035 không phải lỗi chọn cột: R² 0,826726 và 0,826742; dự đoán của hai mô hình lệch nhau trung bình 0,034 trên thang ln.
- Ghi chú khi đọc (điểm 112): trần 0,036 tính từ sai số của v6; T1 chạy trên nền v4 với tham số bậc thang, nên trần chỉ là khung tham chiếu.
- **Ghi chú cách viết (người dùng, 17/11; không đổi luật):** khi viết câu của M4 phải kèm đủ ba số: M4 +0,0035 [−0,0011; +0,0080] (KTC chứa 0); v5 − v4 −0,0011 [−0,0046; +0,0014]; hiệu +0,0046 [+0,0002; +0,0091]. Quan sát R²(v3 + ảnh) ≈ R²(v2 + ảnh) (0,826726 và 0,826742) chỉ ghi như phép trừ trên các lượt đã chạy, không phải một phép thử.
- Số phép thử tuần 3 đã chạy: 6 (phép mô tả).

### AB3. T4: ranh giới phường và định vị đơn vị, phần 1–2 (phép đo; khai báo decision_log điểm 100–108, sửa 116–121; `results/w3/t4_dem.csv`, `figures/fig_w3_t4_dinh_vi.png`)
**Bảng 1. Nhánh của quy tắc định vị (phần CV).** Ghi chú: 85,7% dưới đây tính trên phần CV (43.187 tin); con số 84,9% của báo cáo tuần 2 (Bảng 7) tính trên toàn bộ 51.511 tin của `df_scope_p1`.

| Nhánh | Đơn vị | Tin | % tin | Mức vị trí |
|---|---:|---:|---:|---|
| Khớp đúng tên, trong phường | 1.570 | 35.076 | 81,2 | đường × phường |
| Khớp đúng tên, giáp ranh (< 300 m) | 340 | 1.545 | 3,6 | đường × phường |
| Khớp số hiệu, trong phường | 15 | 381 | 0,9 | đường × phường |
| Khớp số hiệu, giáp ranh | 0 | 0 | 0,0 | đường × phường |
| Lệch xa, 300 m – 1 km | 359 | 1.352 | 3,1 | phường |
| Lệch xa, > 1 km | 507 | 2.332 | 5,4 | phường |
| Không tìm thấy trên OSM | 268 | 2.497 | 5,8 | phường |
| Đường số trùng tên | 1 | 4 | 0,0 | phường |
| Tổng mức đường × phường | 1.925 | 37.002 | 85,7 | |
| Tổng mức phường | 1.135 | 6.185 | 14,3 | |

**Bảng 2. Phụ thuộc chặt vào ranh giới (phần CV).**

| Mục | Đơn vị | Tin | % tin |
|---|---:|---:|---:|
| (a) Cách phường trong [200; 400) m (giáp ranh 106 đv / 411 tin; lệch xa 60 đv / 244 tin) | 166 | 655 | 1,5 |
| (b) Khớp đúng tên, đoạn trong phường < 100 m | 105 | 620 | 1,4 |
| (c) Tin ghi 4 phường có điều chỉnh một phần chưa thể hiện (Hòa Minh 3.184; Thanh Khê Tây 611; Thanh Bình 332; Thuận Phước 294) | 307 | 4.421 | 10,2 |

- Mục (c) là **cận trên**: bảng quy đổi có đúng 4 dòng `dieu_chinh_mot_phan`, tức hai điều chỉnh (Hòa Minh → Thanh Khê Tây; Thuận Phước → Thanh Bình), mỗi điều chỉnh gồm phường chuyển và phường nhận; chỉ tin ở gần phần điều chỉnh mới có thể bị ảnh hưởng.
**Phần 3. Chấm tay** (người dùng chấm 80 đơn vị, `data/labels/w3/t4_nhan.csv`, commit `b81dbe1`; chỉ số `results/w3/t4_cham.csv`, danh sách `results/w3/t4_cham_sai_mot_phan.csv`). Mẫu: A 48, B 7, C 15, D 10; khung A 1.563 đv / 34.728 tin, B 7 / 348, C 340 / 1.545, D 15 / 381 (A = khớp đúng tên trong phường, một cụm; B = khớp đúng tên, có mảnh cách nhau > 500 m; C = giáp ranh; D = khớp số hiệu).

| Tầng | Đúng | Một phần | Sai | Không chấm được | Tỉ lệ đơn vị "Đúng" [Wilson 95%] |
|---|---:|---:|---:|---:|---|
| A | 47 | 1 | 0 | 0 | 97,9% [89,1; 99,6] |
| B | 5 | 2 | 0 | 0 | 71,4% [35,9; 91,8] |
| C | 14 | 1 | 0 | 0 | 93,3% [70,2; 98,8] |
| D | 9 | 0 | 1 | 0 | 90,0% [59,6; 98,2] |
| Tổng | 75 | 4 | 1 | 0 | |

- **Chỉ số chính** (tỉ lệ tin đúng, chỉ "Đúng", trọng số theo tầng và số tin; KTC bootstrap 1.000 lần trong tầng, seed 42): **99,0% [96,9; 100,0]**; tỉ lệ sai 1,0% [0,0; 3,1].
- Chỉ số phụ ("Đúng" hoặc "Một phần"): 100,0% [100,0; 100,0].
- Không chấm được: 0/80; không chạm ngưỡng 15%.
- **Đọc theo luật (điểm 107):** tỉ lệ sai 1,0% < 10% và cận trên 3,1% < 15% → không "đáng kể".
- **Câu chính (người dùng chấp nhận 17/11, viết đúng phạm vi):** "đoạn đường gán đúng là con đường mang tên đó, trong phường đó, ở khoảng 99,0% [96,9; 100,0] số tin đã định vị (85,7% tin phần CV)".
- **Giới hạn:** một người chấm; không đo mức đồng ý giữa hai người chấm.
- Thẻ "Sai" và "Một phần" (chỉ để xem; không sửa bước định vị):

| Thẻ | Nhãn | Tầng | Đường | Phường | Nhánh | Tin phần CV | Ghi chú của người chấm |
|---|---|---|---|---|---|---:|---|
| the_23 | Sai | D | Quốc lộ 1A | Hòa Hiệp Bắc | khớp số hiệu, trong phường | 1 | tên đúng là "Đèo Hải Vân" |
| the_38 | Một phần | A | Ông Ích Khiêm | Phước Ninh | khớp đúng tên | 10 | điểm 2 là Nguyễn Văn Linh |
| the_49 | Một phần | B | Đà Sơn | Hòa Khánh Nam | khớp đúng tên | 58 | điểm 2 không thấy ghi tên, đường gần nhất ghi Nam Cao |
| the_59 | Một phần | B | Trường Chinh | Hòa Thọ Đông | khớp đúng tên | 4 | điểm 3 sai |
| the_51 | Một phần | C | Cách Mạng Tháng Tám | Hòa Xuân | giáp ranh | 1 | điểm 1 và 2 không thuộc Cách Mạng Tháng Tám, chỉ điểm 3 đúng |

### AB4. T6: đặc trưng OSM ở nhiều bán kính (so theo cặp, luật 7.2(a); khai báo decision_log điểm 123–131, đính chính 140; `results/w3/t6_osm.csv`, `results/w3/log_t6_osm.txt`)
Kịch bản chính, lần chia s42, phần CV 43.187 tin. Tham số v6_thu_24, không tinh chỉnh lại.
- Bước 0: tính lại 29 cột OSM cũ có bán kính khớp W2 ở mức đơn vị (2.467 đơn vị) và mức tin, sai lệch tuyệt đối lớn nhất 0. 39 cột mới ở bán kính {250; 500; 1.000; 2.000} m (`data/interim/osm_ban_kinh_p1.parquet`, md5 `3bcf554e1cc427add703a9a0d249e40c`).

| Phép | Số cột | R² | MdAPE | ΔR² so với v6 [KTC 95%] | Đọc theo luật (điểm 126) |
|---|---:|---:|---:|---|---|
| v6 (OOF đã lưu) | 79 | 0,8410 | 13,38% | — | — |
| v6 + 39 cột OSM bán kính mới | 118 | 0,8409 | 13,30% | −0,0001 [−0,0021; +0,0018] | không phân biệt được với 0 |

- Điểm 128: phép chính không qua luật → **không chạy** hai phép mô tả (250 m; 1.000 m và 2.000 m).
- Số phép thử T6 đã chạy: 1 (so theo cặp). Tuần 3 tổng: 7.
- Giới hạn: tham số v6_thu_24 không tinh chỉnh lại cho 118 cột; lớp công trình OSM thiếu nhiều.
- Giới hạn (decision_log điểm 141): bảng tóm tắt 39 cột mới trong log bước 0 tính trên cả 8.324 tin của tập kiểm tra cuối (chỉ giá trị đặc trưng OSM, không có giá hay y); chấp nhận, không làm lại. Cùng loại với tiền lệ PCA ảnh khớp trên mọi điểm lấy mẫu (12/11).

### AB5. T3: XGBoost so với LightGBM (so theo cặp với v6, luật 7.2(a); khai báo decision_log điểm 132–139, 146; `results/w3/t3_xgboost.csv`, `results/w3/t3_tim.csv`, `results/w3/log_t3_xgboost.txt`)
Kịch bản chính, lần chia s42, phần CV 43.187 tin. `xgboost` 3.4.1. 40 cấu hình trùng 40 cấu hình của v6 (vùng tìm kiếm dịch từ LightGBM).
- Bước 0: `loai`, `huong` trong v6 là category của pandas → XGBoost nhận category (`enable_categorical=True`, `max_cat_to_onehot=4`); v6 tái lập qua lớp con, OOF lệch 0.
- Cấu hình được chọn (R² s42 cao nhất): `w3_t3_thu_24`, song sinh của `v6_thu_24` (lr 0,01; 2.000 cây; 63 lá; min_child_weight 30; subsample 0,7; colsample 0,8; λ 1; có cờ tòa căn hộ). Chạy lại khớp OOF lúc tìm (lệch 0).

| Phép | R² | MdAPE | ΔR² so với v6 [KTC 95%] | Đọc theo luật (điểm 136) |
|---|---:|---:|---|---|
| v6 (LightGBM, v6_thu_24) | 0,8410 | 13,38% | — | — |
| w3_t3 (XGBoost, w3_t3_thu_24) | 0,8396 | 13,46% | −0,0014 [−0,0028; −0,0002] | kém v6 |

- Mô tả (điểm 137, không phải phép thử): trong 40 cặp song sinh, XGBoost có R² s42 cao hơn LightGBM ở **2/40** cặp; trung vị hiệu R² (XGBoost − LightGBM) **−0,0015** (nhỏ nhất −0,0038, lớn nhất +0,0006).
- Giới hạn (điểm 138): vùng tìm kiếm thiết kế cho LightGBM rồi dịch sang XGBoost; kết luận chỉ cho vùng này. R² 0,8396 của cấu hình `w3_t3_thu_24` đã lộ ở lượt đo thời gian trước lượt chính (điểm 146); không dùng cho quyết định.
- Số phép thử T3: 1. Tuần 3 tổng: 8 (6 mô tả, 2 so theo cặp).
- **T3 và T6 đều không qua luật 7.2(a)** → không có ứng viên đổi bậc cuối; không phát sinh phép so mô hình ghép (điểm 144). Quyết định bậc cuối thuộc người dùng (điểm 143).

### AB6. T7: độ chính xác của regex trên 50 tin gán mù (phép đo, không tính phép thử; khai báo decision_log điểm 149–155; `results/w3/t7_regex.csv`, `results/w3/t7_regex_sai.csv`, `results/w3/t7_regex_lung.csv`, `results/w3/log_t7_regex.txt`)
Mẫu 50 tin phần CV (25 nhà, 25 đất), ngoài vùng phát triển regex, ngoài mọi tin đã đọc tay; người dùng gán mù (`data/labels/w3/t7_nhan.csv`, commit nguyên trạng `36ea59c`; kiểm đủ 50 tin, khớp khóa, giá trị hợp lệ). Khớp: mét lệch ≤ 0,1 m; số tầng, số phòng khớp đúng. Ô "?" loại khỏi mẫu số. Wilson 95%.

| Trường | Tin chấm (ô ?) | Đọc đúng | Bỏ sót | Đọc thừa | Đọc theo luật (điểm 154) |
|---|---|---|---|---|---|
| Mặt tiền | 49 (1) | 30/31 = 96,8% [83,8; 99,4] | 2/33 = 6,1% [1,7; 19,6] | 0/16 = 0,0% [0,0; 19,4] | đạt |
| Độ rộng đường | 47 (3) | 27/29 = 93,1% [78,0; 98,1] | 3/32 = 9,4% [3,2; 24,2] | 1/15 = 6,7% [1,2; 29,8] | đạt |
| Số tầng (tin không có lửng) | 22 (1; có lửng 2) | 17/17 = 100,0% [81,6; 100,0] | 2/19 = 10,5% [2,9; 31,4] | 2/3 = 66,7% [20,8; 93,9] | đạt |
| Phòng ngủ | 23 (2) | 12/12 = 100,0% [75,8; 100,0] | 0/12 = 0,0% [0,0; 24,2] | 1/11 = 9,1% [1,6; 37,7] | đạt |
| Phòng vệ sinh | 24 (1) | 9/9 = 100,0% [70,1; 100,0] | 0/9 = 0,0% [0,0; 29,9] | 1/15 = 6,7% [1,2; 29,8] | đạt |

- Giá trị hợp nhất (cột gốc → regex; chỉ mô tả), đọc đúng / bỏ sót / đọc thừa: mặt tiền 30/33 = 90,9% / 0/33 / 12/16 = 75,0%; độ rộng đường 29/31 = 93,5% / 1/32 / 3/15 = 20,0%; số tầng 16/18 = 88,9% / 1/19 / 3/3; phòng ngủ 11/12 = 91,7% / 0/12 / 9/11 = 81,8%; phòng vệ sinh 7/9 = 77,8% / 0/9 / 10/15 = 66,7%.
- Số tầng có lửng (2 tin, chỉ mô tả): tin_27 nhãn 1 + lửng, regex 1,5 (khớp quy ước lửng = 0,5, không khớp lửng = 1); tin_30 nhãn 1 + lửng, regex 1,0 (không khớp cả hai quy ước).
- 15 dòng regex khác nhãn (đọc sai 3, bỏ sót 7, đọc thừa 5) liệt kê ở `results/w3/t7_regex_sai.csv` kèm đoạn mô tả; không sửa regex.
- Kết quả không tự kích hoạt LLM; người dùng quyết (điểm 154). Giới hạn: một người gán; mẫu nhỏ nên khoảng Wilson rộng.

### AB7. T2: DINOv3 so với ResNet50 (phép mô tả; khai báo decision_log điểm 156–166; `results/w3/t2_dinov3.csv`, `results/w3/log_t2_dinov3.txt`, `results/w3/log_t2_trich.txt`, `results/w3/log_t2_mota.txt`)
Mô hình `facebook/dinov3-vitl16-pretrain-sat493m` (phiên bản `f692fa42`), token lớp 1.024 chiều, ảnh Sentinel-2 RGB 10 m, cửa sổ 2,24 km; PCA 32 chiều (whiten, seed 42) khớp trên 6.357 điểm; gộp như ResNet50 của tuần 2.
- Bước 0: tái lập PCA + gộp SSL4EO lệch 0; 0,71 giây mỗi ảnh. Trích đủ 6.357 vector (md5 `155fd4c6…`); 492 vector trùng = đúng 492 điểm cùng ô ảnh 10 m với điểm khác.
- Tỉ lệ phương sai PCA 32 chiều giữ lại, trên 5.087 điểm phần CV: **DINOv3 80,5%** (8 chiều đầu 57,4%); **ResNet50 SSL4EO 92,0%** (8 chiều đầu 76,5%).
- Kịch bản chính, s42, nền v4, tham số bậc thang; một bộ lấy mẫu lại chung với T1 (M1 tính lại khớp `t1_anh.csv`).

| Phép | So sánh | R² | MdAPE | ΔR² [KTC 95%] | % của 0,036 | Đọc theo luật (điểm 162) |
|---|---|---:|---:|---|---:|---|
| M1 (T1, đặt cạnh) | (v4 + 32 PCA ResNet50) − v4 | 0,8347 | 13,88% | −0,0010 [−0,0034; +0,0010] | −2,7 | không phân biệt được với 0 |
| D1 | (v4 + 32 PCA DINOv3) − v4 | 0,8334 | 13,90% | −0,0022 [−0,0060; +0,0004] | −6,2 | không phân biệt được với 0 |
| D2 | (v4 + 32 PCA DINOv3) − (v4 + 32 PCA ResNet50) | 0,8334 | 13,90% | −0,0013 [−0,0035; +0,0008] | −3,5 | không phân biệt được |

- Điểm 163: KTC của D1 không nằm trên 0 → **không chạy** phép so (v6 + DINOv3) − v6.
- Số phép thử T2: 2 (mô tả). Tuần 3 tổng: 10 (8 mô tả, 2 so theo cặp).
- Giới hạn (điểm 165): mô hình học trên ảnh 0,6 m, ảnh đưa vào là 10 m; kết quả chỉ nói về ảnh 10 m. PCA khớp trên mọi điểm lấy mẫu kể cả tập kiểm tra cuối (tiền lệ). Báo cáo ghi nhận dùng DINOv3 theo giấy phép.

### AB8. T9: ảnh 0,6 m (được cung cấp, dùng cục bộ) (phép mô tả; khai báo decision_log điểm 167–181; `results/w3/t9_anh06.csv`, `results/w3/log_t9_anh06.txt`, `results/w3/log_t9_trich.txt`, `results/w3/log_t9_mota.txt`, `results/w3/log_t9_kiem_ke.txt`)
Bộ ảnh: 82.064 ô JPEG 256 × 256, z18, 0,574 m/điểm ảnh, không có ngày chụp; phủ 100% tin phần CV. DINOv3 bản vệ tinh (`f692fa42`); mỗi ô nhúng một lần (256 → 224); vector điểm = trung bình 3×3 ô quanh điểm (khoảng 440 m); PCA 32 chiều (whiten, seed 42) khớp trên 6.357 điểm; gộp như T2.
- Bước 0: tái lập gộp trên vector DINOv3 Sentinel-2 lệch 0; 5/5 điểm đúng ô và đủ 9 file; 0,70 giây mỗi ảnh, ước 1,53 giờ. Trích 7.869 ô (20:48–22:46; tiến trình bị ngắt sau khối 9/31 bởi tín hiệu Ctrl+C, khởi động lại và tiếp từ khối 10). Kiểm tự động (điểm 176) đạt: đủ 7.869 ô, không trùng, hữu hạn; vector điểm đủ 6.357. Không điểm phần CV nào có ô trắng hoặc ô gần như một màu trong 3×3 ô.
- Tỉ lệ phương sai PCA 32 chiều giữ lại (điểm phần CV): **ảnh 0,6 m 91,5%** (8 chiều đầu 78,9%); DINOv3 Sentinel-2 80,5% (57,4%); ResNet50 SSL4EO 92,0% (76,5%).
- Kịch bản chính, s42, nền v4, tham số bậc thang; một bộ lấy mẫu lại chung với T1, T2 (M1 tính lại khớp `t1_anh.csv`).

| Phép | So sánh | R² | MdAPE | ΔR² [KTC 95%] | % của 0,036 | Đọc theo luật (điểm 177) |
|---|---|---:|---:|---|---:|---|
| M1 (T1, đặt cạnh) | (v4 + 32 PCA ResNet50, Sentinel-2) − v4 | 0,8347 | 13,88% | −0,0010 [−0,0034; +0,0010] | −2,7 | không phân biệt được với 0 |
| D1 (T2, đặt cạnh) | (v4 + 32 PCA DINOv3, Sentinel-2) − v4 | 0,8334 | 13,90% | −0,0022 [−0,0060; +0,0004] | −6,2 | không phân biệt được với 0 |
| E1 | (v4 + 32 PCA DINOv3, ảnh 0,6 m) − v4 | 0,8331 | 14,02% | −0,0026 [−0,0060; +0,0003] | −7,1 | không phân biệt được với 0 |
| E2 | (v4 + DINOv3 ảnh 0,6 m) − (v4 + DINOv3 Sentinel-2) | 0,8331 | 14,02% | −0,0003 [−0,0023; +0,0017] | −0,9 | không phân biệt được |

- Điểm 178: KTC của E1 không nằm trên 0 → **không chạy** phép so (v6 + ảnh 0,6 m) − v6.
- Số phép thử T9: 2 (mô tả). Tuần 3 tổng: 12 (10 mô tả, 2 so theo cặp).
- Giới hạn (điểm 180): ảnh không có ngày chụp; JPEG nén; đặc trưng chỉ ở cấp đơn vị nên chịu trần khoảng 0,036; PCA khớp trên mọi điểm kể cả tập kiểm tra cuối. **E2 khác Sentinel-2 ở cả độ phân giải (0,6 m so với 10 m) lẫn cỡ vùng (khoảng 440 m so với 2,24 km), nên không tách riêng được tác động của độ phân giải.**
- Ràng buộc dữ liệu (điểm 167–168): ảnh và ô ảnh không vào git hay dịch vụ ngoài; hình láng giềng chứa ảnh chỉ lưu cục bộ `cache/w3/t9_lang_gieng.png`; hình tương quan không chứa ảnh: `figures/fig_w3_t9_tuong_quan.png`.

### AB9. T10: chỉ số trên giá/m² không log (chỉ số phụ, không tính phép thử; khai báo decision_log điểm 182–186; `results/w3/t10_thang_goc.csv`, `results/w3/log_t10_thang_goc.txt`)
Tính từ OOF đã lưu (không học lại mô hình), phần CV, lần chia s42. Giá/m² dự đoán = exp(OOF), không hiệu chỉnh độ lệch; đơn vị triệu đồng/m². KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị, seed 42, một bộ lấy mẫu lại cho mọi mô hình và mọi nhóm. Kiểm: MdAPE thang gốc của v4 (13,99%) và v6 (13,38%) trùng MdAPE đã ghi ở `registry.csv`. Không thiếu file OOF nào. Phép so có điều kiện của T2, T6, T9 không chạy nên không có mô hình tương ứng.

**Chung** (n = 43.187 tin phần CV)

| Mô hình | MAE | MdAE | RMSE | R² thang gốc | MdAPE (%) |
|---|---|---|---|---|---|
| v0 | 52,05 [47,48; 56,88] | 33,81 [31,87; 35,76] | 81,00 [72,87; 89,24] | −0,0340 [−0,0755; 0,0000] | 41,40 [38,88; 44,00] |
| v1 | 30,64 [28,05; 33,53] | 16,56 [15,40; 17,84] | 55,12 [49,57; 60,67] | 0,5212 [0,4827; 0,5579] | 20,59 [19,81; 21,39] |
| v2 | 26,18 [23,94; 28,49] | 13,49 [12,58; 14,46] | 49,26 [44,32; 54,07] | 0,6175 [0,5771; 0,6548] | 17,16 [16,54; 17,84] |
| v3 | 23,22 [21,22; 25,32] | 12,08 [11,23; 12,95] | 45,68 [40,76; 50,08] | 0,6711 [0,6299; 0,7085] | 14,90 [14,39; 15,42] |
| v4 | 22,12 [20,16; 24,15] | 11,26 [10,54; 12,13] | 44,21 [39,30; 48,57] | 0,6919 [0,6541; 0,7300] | 13,99 [13,49; 14,50] |
| v5 | 22,16 [20,11; 24,26] | 11,23 [10,43; 12,14] | 44,50 [39,59; 48,91] | 0,6879 [0,6471; 0,7277] | 13,90 [13,36; 14,43] |
| v6 | 21,50 [19,48; 23,59] | 10,80 [10,05; 11,62] | 43,68 [38,68; 47,99] | 0,6993 [0,6601; 0,7377] | 13,38 [12,89; 13,90] |
| T1: v4 + PCA ResNet50 | 22,03 [20,05; 24,08] | 11,20 [10,42; 12,09] | 44,31 [39,47; 48,70] | 0,6905 [0,6496; 0,7298] | 13,88 [13,41; 14,36] |
| T1: v4 + chỉ số phổ | 22,15 [20,17; 24,23] | 11,22 [10,50; 12,13] | 44,38 [39,49; 48,73] | 0,6896 [0,6494; 0,7296] | 13,95 [13,42; 14,48] |
| T1: v4 + địa hình | 22,10 [20,11; 24,14] | 11,23 [10,47; 12,11] | 44,26 [39,37; 48,63] | 0,6913 [0,6501; 0,7314] | 13,95 [13,45; 14,49] |
| T1: v3 + ảnh đủ | 22,91 [20,89; 25,06] | 11,74 [10,93; 12,65] | 45,46 [40,46; 49,91] | 0,6744 [0,6341; 0,7138] | 14,54 [13,99; 15,08] |
| T1: v2 + ảnh đủ | 22,86 [20,86; 24,98] | 11,70 [10,92; 12,59] | 45,24 [40,35; 49,52] | 0,6775 [0,6376; 0,7170] | 14,67 [14,12; 15,22] |
| T2: v4 + DINOv3 Sentinel-2 | 22,21 [20,14; 24,29] | 11,26 [10,44; 12,12] | 44,56 [39,56; 48,93] | 0,6870 [0,6465; 0,7268] | 13,90 [13,41; 14,40] |
| T3: XGBoost | 21,55 [19,55; 23,61] | 10,85 [10,10; 11,67] | 43,75 [38,78; 47,97] | 0,6984 [0,6592; 0,7362] | 13,46 [12,90; 13,92] |
| T6: v6 + 39 cột OSM | 21,41 [19,44; 23,45] | 10,83 [10,03; 11,63] | 43,64 [38,70; 48,05] | 0,6999 [0,6573; 0,7398] | 13,30 [12,84; 13,76] |
| T9: v4 + DINOv3 ảnh 0,6 m | 22,27 [20,24; 24,38] | 11,34 [10,58; 12,22] | 44,46 [39,53; 48,69] | 0,6885 [0,6462; 0,7277] | 14,02 [13,50; 14,48] |

**Nhà (Nhà + Biệt thự/Nhà liền kề)** (n = 18.476 tin phần CV)

| Mô hình | MAE | MdAE | RMSE | R² thang gốc | MdAPE (%) |
|---|---|---|---|---|---|
| v0 | 55,35 [50,56; 60,15] | 37,03 [35,05; 39,35] | 87,45 [77,87; 96,62] | −0,0466 [−0,0774; −0,0226] | 36,96 [35,11; 38,86] |
| v1 | 35,26 [32,45; 38,22] | 20,25 [19,01; 21,50] | 63,15 [56,38; 70,16] | 0,4543 [0,4107; 0,4977] | 20,47 [19,73; 21,22] |
| v2 | 28,31 [25,95; 30,64] | 15,37 [14,31; 16,45] | 54,43 [48,16; 60,72] | 0,5945 [0,5465; 0,6392] | 15,81 [15,24; 16,36] |
| v3 | 26,13 [23,92; 28,34] | 14,22 [13,32; 15,23] | 51,77 [45,43; 57,76] | 0,6332 [0,5806; 0,6857] | 14,51 [13,91; 15,02] |
| v4 | 25,20 [22,96; 27,56] | 13,50 [12,62; 14,40] | 50,72 [44,22; 56,58] | 0,6480 [0,5980; 0,7018] | 13,78 [13,27; 14,34] |
| v5 | 25,26 [22,91; 27,68] | 13,47 [12,58; 14,40] | 51,12 [44,48; 57,05] | 0,6424 [0,5924; 0,6935] | 13,75 [13,18; 14,33] |
| v6 | 24,46 [22,23; 26,80] | 12,80 [11,97; 13,72] | 50,09 [43,53; 56,04] | 0,6567 [0,6073; 0,7102] | 13,18 [12,67; 13,71] |
| T1: v4 + PCA ResNet50 | 25,17 [22,99; 27,45] | 13,45 [12,59; 14,48] | 50,88 [44,30; 56,78] | 0,6457 [0,5948; 0,6998] | 13,77 [13,25; 14,34] |
| T1: v4 + chỉ số phổ | 25,21 [22,97; 27,58] | 13,45 [12,60; 14,43] | 50,95 [44,36; 56,98] | 0,6448 [0,5954; 0,6976] | 13,74 [13,18; 14,27] |
| T1: v4 + địa hình | 25,17 [22,94; 27,51] | 13,40 [12,53; 14,36] | 50,80 [44,33; 56,63] | 0,6469 [0,5959; 0,6998] | 13,75 [13,23; 14,38] |
| T1: v3 + ảnh đủ | 26,07 [23,69; 28,56] | 14,17 [13,22; 15,30] | 51,96 [45,20; 57,99] | 0,6305 [0,5798; 0,6836] | 14,47 [13,93; 15,13] |
| T1: v2 + ảnh đủ | 25,98 [23,63; 28,39] | 14,07 [13,15; 15,12] | 51,70 [44,98; 57,68] | 0,6343 [0,5830; 0,6861] | 14,54 [14,00; 15,10] |
| T2: v4 + DINOv3 Sentinel-2 | 25,32 [23,06; 27,67] | 13,50 [12,61; 14,46] | 51,01 [44,43; 57,00] | 0,6439 [0,5950; 0,6957] | 13,76 [13,23; 14,34] |
| T3: XGBoost | 24,50 [22,28; 26,86] | 12,77 [11,97; 13,78] | 50,17 [43,65; 56,05] | 0,6556 [0,6064; 0,7080] | 13,22 [12,73; 13,79] |
| T6: v6 + 39 cột OSM | 24,38 [22,17; 26,65] | 12,67 [11,96; 13,59] | 50,08 [43,39; 56,07] | 0,6567 [0,6059; 0,7104] | 13,15 [12,67; 13,62] |
| T9: v4 + DINOv3 ảnh 0,6 m | 25,34 [23,04; 27,75] | 13,52 [12,63; 14,56] | 51,04 [44,50; 56,94] | 0,6435 [0,5927; 0,6961] | 13,90 [13,34; 14,40] |

**Đất** (n = 23.881 tin phần CV)

| Mô hình | MAE | MdAE | RMSE | R² thang gốc | MdAPE (%) |
|---|---|---|---|---|---|
| v0 | 49,40 [44,58; 54,71] | 31,39 [29,10; 33,63] | 75,63 [67,23; 83,90] | −0,0844 [−0,1339; −0,0459] | 44,49 [41,56; 47,61] |
| v1 | 26,66 [23,98; 29,68] | 13,99 [12,76; 15,45] | 47,32 [42,32; 52,36] | 0,5755 [0,5294; 0,6163] | 20,54 [19,59; 21,61] |
| v2 | 23,99 [21,64; 26,47] | 12,05 [10,97; 13,17] | 43,99 [39,28; 48,74] | 0,6331 [0,5833; 0,6766] | 18,04 [17,16; 18,81] |
| v3 | 20,52 [18,48; 22,83] | 10,36 [9,47; 11,29] | 39,51 [35,05; 43,69] | 0,7040 [0,6603; 0,7427] | 15,06 [14,41; 15,77] |
| v4 | 19,21 [17,35; 21,26] | 9,65 [8,86; 10,50] | 37,64 [33,23; 41,78] | 0,7314 [0,6856; 0,7723] | 13,89 [13,27; 14,60] |
| v5 | 19,17 [17,23; 21,18] | 9,45 [8,67; 10,38] | 37,74 [33,16; 41,80] | 0,7300 [0,6804; 0,7718] | 13,79 [13,13; 14,40] |
| v6 | 18,71 [16,82; 20,75] | 9,22 [8,44; 10,03] | 37,23 [32,59; 41,43] | 0,7372 [0,6917; 0,7802] | 13,29 [12,74; 13,93] |
| T1: v4 + PCA ResNet50 | 19,10 [17,24; 21,13] | 9,47 [8,67; 10,35] | 37,69 [33,24; 41,88] | 0,7306 [0,6833; 0,7719] | 13,77 [13,17; 14,30] |
| T1: v4 + chỉ số phổ | 19,18 [17,32; 21,23] | 9,61 [8,80; 10,44] | 37,64 [33,28; 41,70] | 0,7314 [0,6837; 0,7745] | 13,85 [13,25; 14,54] |
| T1: v4 + địa hình | 19,16 [17,29; 21,16] | 9,62 [8,81; 10,48] | 37,60 [33,13; 41,66] | 0,7320 [0,6830; 0,7756] | 13,87 [13,25; 14,54] |
| T1: v3 + ảnh đủ | 20,00 [18,03; 22,14] | 9,92 [9,09; 10,88] | 38,98 [34,42; 43,04] | 0,7119 [0,6635; 0,7527] | 14,35 [13,71; 15,03] |
| T1: v2 + ảnh đủ | 19,98 [18,05; 22,07] | 10,03 [9,21; 10,90] | 38,80 [34,34; 42,78] | 0,7145 [0,6656; 0,7556] | 14,57 [13,82; 15,22] |
| T2: v4 + DINOv3 Sentinel-2 | 19,27 [17,36; 21,37] | 9,53 [8,74; 10,38] | 38,02 [33,41; 42,23] | 0,7259 [0,6751; 0,7705] | 13,78 [13,17; 14,37] |
| T3: XGBoost | 18,76 [16,81; 20,78] | 9,22 [8,41; 10,07] | 37,30 [32,88; 41,48] | 0,7362 [0,6899; 0,7781] | 13,40 [12,73; 13,98] |
| T6: v6 + 39 cột OSM | 18,64 [16,72; 20,64] | 9,18 [8,41; 10,06] | 37,18 [32,54; 41,39] | 0,7379 [0,6874; 0,7826] | 13,16 [12,62; 13,80] |
| T9: v4 + DINOv3 ảnh 0,6 m | 19,30 [17,35; 21,34] | 9,64 [8,81; 10,53] | 37,73 [33,27; 41,79] | 0,7301 [0,6802; 0,7727] | 13,87 [13,28; 14,51] |

**Shophouse** (n = 830 tin phần CV)

| Mô hình | MAE | MdAE | RMSE | R² thang gốc | MdAPE (%) |
|---|---|---|---|---|---|
| v0 | 54,89 [35,50; 72,06] | 41,18 [24,67; 58,98] | 80,98 [50,31; 108,35] | −0,2471 [−0,6876; −0,1104] | 41,43 [24,43; 75,63] |
| v1 | 42,15 [24,75; 63,19] | 24,55 [13,97; 44,42] | 69,88 [40,10; 99,13] | 0,0712 [−0,3015; 0,4008] | 26,29 [17,13; 40,19] |
| v2 | 41,70 [24,28; 61,56] | 25,67 [13,92; 49,20] | 68,05 [38,61; 95,40] | 0,1193 [−0,2596; 0,4585] | 26,10 [19,20; 42,12] |
| v3 | 36,18 [20,10; 55,79] | 18,96 [11,78; 36,90] | 63,30 [32,90; 91,38] | 0,2379 [−0,0900; 0,5452] | 21,76 [16,19; 29,33] |
| v4 | 37,12 [22,80; 52,43] | 24,37 [12,62; 39,84] | 60,71 [35,39; 83,63] | 0,2991 [−0,0110; 0,4940] | 24,14 [17,84; 36,02] |
| v5 | 39,07 [23,88; 54,37] | 27,02 [11,78; 43,20] | 62,47 [37,09; 84,28] | 0,2578 [−0,2115; 0,4698] | 24,92 [16,97; 38,66] |
| v6 | 36,14 [21,97; 51,54] | 23,96 [12,17; 39,73] | 59,45 [33,97; 82,32] | 0,3278 [0,0228; 0,5274] | 23,10 [16,76; 35,31] |
| T1: v4 + PCA ResNet50 | 36,39 [21,86; 52,18] | 24,21 [12,77; 36,76] | 60,58 [34,51; 84,55] | 0,3019 [0,0319; 0,5093] | 23,84 [17,46; 33,62] |
| T1: v4 + chỉ số phổ | 39,42 [23,82; 55,26] | 26,40 [12,31; 49,22] | 62,64 [37,96; 84,98] | 0,2538 [−0,2273; 0,4674] | 24,91 [18,06; 41,06] |
| T1: v4 + địa hình | 38,30 [23,31; 53,66] | 25,84 [12,67; 44,26] | 61,77 [36,30; 84,15] | 0,2744 [−0,1162; 0,4773] | 24,63 [17,37; 37,84] |
| T1: v3 + ảnh đủ | 36,20 [21,83; 52,52] | 21,98 [12,50; 36,32] | 60,73 [35,17; 85,00] | 0,2985 [0,0321; 0,4988] | 24,23 [17,36; 31,09] |
| T1: v2 + ảnh đủ | 36,36 [22,42; 52,26] | 23,65 [12,30; 36,62] | 60,54 [35,56; 84,61] | 0,3030 [0,0323; 0,4872] | 24,94 [17,05; 33,58] |
| T2: v4 + DINOv3 Sentinel-2 | 37,41 [22,23; 53,75] | 24,83 [12,54; 39,74] | 61,71 [34,99; 85,87] | 0,2758 [−0,0097; 0,5001] | 24,16 [16,76; 34,57] |
| T3: XGBoost | 36,12 [22,01; 51,37] | 23,93 [12,18; 38,89] | 59,37 [34,08; 82,44] | 0,3296 [0,0482; 0,5338] | 22,75 [16,40; 36,23] |
| T6: v6 + 39 cột OSM | 34,78 [20,96; 51,22] | 21,27 [13,83; 35,90] | 58,83 [32,68; 83,17] | 0,3418 [0,0937; 0,5407] | 23,01 [18,65; 30,82] |
| T9: v4 + DINOv3 ảnh 0,6 m | 39,21 [24,10; 54,47] | 26,44 [13,77; 44,02] | 62,42 [37,18; 84,53] | 0,2589 [−0,1319; 0,4644] | 26,12 [19,57; 38,81] |

**ΔMAE theo cặp** (nhóm chung, n = 43.187; cùng một bộ lấy mẫu lại; âm = sai số nhỏ hơn)

| Phép | ΔMAE (triệu đồng/m²) [KTC 95%] |
|---|---|
| v1 − v0: v1 − v0 | −21,413 [−24,072; −18,746] |
| v2 − v1: v2 − v1 | −4,461 [−5,062; −3,913] |
| v3 − v2: v3 − v2 | −2,952 [−3,681; −2,301] |
| v4 − v3: v4 − v3 | −1,106 [−1,457; −0,718] |
| v5 − v4: v5 − v4 | 0,037 [−0,126; 0,226] |
| v6 − v4: v6 − v4 | −0,616 [−0,767; −0,449] |
| T1 M1: T1: v4 + PCA ResNet50 − v4 | −0,086 [−0,252; 0,078] |
| T1 M2: T1: v4 + chỉ số phổ − v4 | 0,028 [−0,132; 0,193] |
| T1 M3: T1: v4 + địa hình − v4 | −0,021 [−0,159; 0,124] |
| T1 M4: T1: v3 + ảnh đủ − v3 | −0,318 [−0,683; 0,088] |
| T1 M5: T1: v2 + ảnh đủ − v3 | −0,362 [−0,739; 0,056] |
| T1 M6: T1: v2 + ảnh đủ − v2 | −3,314 [−4,213; −2,441] |
| T2 D1: T2: v4 + DINOv3 Sentinel-2 − v4 | 0,091 [−0,076; 0,272] |
| T2 D2: T2: v4 + DINOv3 Sentinel-2 − T1: v4 + PCA ResNet50 | 0,177 [0,040; 0,316] |
| T3: T3: XGBoost − v6 | 0,049 [−0,050; 0,150] |
| T6: T6: v6 + 39 cột OSM − v6 | −0,094 [−0,242; 0,039] |
| T9 E1: T9: v4 + DINOv3 ảnh 0,6 m − v4 | 0,149 [−0,052; 0,362] |
| T9 E2: T9: v4 + DINOv3 ảnh 0,6 m − T2: v4 + DINOv3 Sentinel-2 | 0,058 [−0,123; 0,236] |

- Giới hạn (điểm 183): exp(dự đoán log) gần với trung vị, nên RMSE thang gốc hơi bất lợi. Chỉ số phụ để báo cáo; không thay R² thang log, không dùng để giữ/bỏ.

---

# Phần 5. decision_log.md, mục 17/11/2026 đến hết

## 17/11/2026: quyết định đầu tuần 3
Căn cứ: sổ việc `docs/w3/SO_VIEC_TUAN3.md`; kết quả T0 (`results/w3/t0_kiem_moc.csv`, commit `cbf4a26`); danh sách 13 điểm mâu thuẫn/chưa rõ do kiến trúc sư nêu sau T0. Người quyết: người dùng, 17/11/2026. Ghi và commit **trước mọi khai báo T1–T9**. Phần đóng băng (mục 14/11–16/11) giữ nguyên, trừ chỗ ghi rõ dưới đây.

84. **T0 được chấp nhận.** v6 s42 tái lập đúng (R² 0,8409741560, OOF lệch 0); md5 hai file tầng 1 khớp.
85. **(1) Nơi ghi OOF tuần 3:** qua `p1_model_lib.Data.save_run` như cũ, vào `results/w2/oof_p1/`, kèm một dòng `results/w2/registry.csv`. Tên bậc có tiền tố `w3_`. Không sửa thư viện W2.
86. **(2) T0 không ghi `registry.csv`.** Thêm vào `results/w3/log_t0_kiem_moc.txt` một dòng giải thích dòng 1 (thư mục `results/w3/` do chính script tạo trước khi kiểm git status). Không chạy lại T0.
87. **(3) Đếm số phép thử (PROTOCOL 2.4):**
    - Báo cáo cuối ghi riêng từng phần (tuần 2; thế hệ 2 đã chạy; tuần 3) và tổng.
    - Chỉ đếm phép đã chạy. Phép so theo cặp và phép mô tả đều tính, ghi rõ loại.
    - T0 và phần chấm tay của T4 là phép đo, không tính.
    - Không cập nhật con số 22 của thế hệ 2 (điểm 65); con số đó là số phép đã khai, không phải số đã chạy.
88. **(4) T2 = "đúng một lượt DINOv3"** theo cấu hình điểm 27. **Bỏ điều kiện "hoãn đến khi B xong"** (sửa điểm 4 và 78). Hai phép đọc DINOv3 của hướng A (điểm 33) đóng băng cùng A; lượt T2 không phải lượt của A.
89. **(5) "v6" trong danh sách chấm tập kiểm tra cuối** (điểm 16, 39) = **bậc cuối tại thời điểm mở**. Bậc cuối chỉ đổi khi một thử nghiệm tuần 3 qua luật 7.2 khi so theo cặp với v6 **và** người dùng quyết đổi. Số mục chấm không tăng.
90. **(6) T1 là phép mô tả** (PROTOCOL 2.2 câu cuối, 2.4 dòng cuối). Mốc: v4 với tham số bậc thang (400 cây, 31 lá), như lúc đo v5. Muốn đưa một nhóm cột ảnh vào mô hình cuối thì làm một phép so riêng với v6, đọc theo luật 7.2 (a) và (c).
91. **(7) Ý "ảnh trùng thông tin với tọa độ" của T1** dùng đúng định nghĩa và biên ±0,005 R² của điểm 8 (S4 − S1, bảng bốn ô của `docs/w2/design_gen2.md` mục 3.1), **chỉ ở p = 100%**, kịch bản chính, s42.
92. **(8) Mô tả 23 cột chỉ số trong sổ sửa theo code.** Hậu tố `_150m`, `_500m`, `_1500m` là **nửa cạnh** ô vuông (ô cạnh 300 m, 1 km, 3 km); kiến trúc sư đã kiểm: `src/w2/step_s2_features.py` dòng 39 ("ô vuông cạnh 2r") và dòng 51 (r ∈ {150, 500, 1500}).
93. **(9) Cỡ cửa sổ ảnh** (góp ý mentor ghi ở báo cáo tuần 2 mục 6, hiện 2,24 km): **chưa quyết**; không thuộc T6 (T6 chỉ làm bán kính OSM).
94. **(10) T4 dùng file `_p1`** (`data/interim/listing_location_p1.parquet`, `data/interim/units_match_p1.csv`, `data/interim/ward_mismatch_p1.csv`) và đếm theo đủ các nhánh thật của quy tắc định vị trong `src/w2/p1_location.py` (`exact`, `giap_ranh`, `ref`, `lech_xa`, `khong_khop`, `so_trung_ten`).
95. **(11) T7 rút mẫu mới 50 tin:** ngoài vùng phát triển regex, ngoài mẫu 150 tin, ngoài tập kiểm tra cuối. Không dùng 50 tin đầu của mẫu 150 tin (mẫu đó đã dùng để sửa regex).
96. **(12) Cài `xgboost`: chưa quyết** (bản ghi của người dùng còn để trống lựa chọn). Chưa cài. Trước khi cài phải nêu nguồn và dung lượng và hỏi lại.
97. **(13) Duyệt dùng kết quả phép đo rẻ** (điểm 40: 22,6% [19,1; 26,1] sai số bình phương của v6 nằm giữa các đơn vị; trần khoảng 0,036 R²) **làm khung đọc cho T1, T2.** Gỡ trạng thái "chờ duyệt" của mục H (14/11) cho riêng điểm 40.

## 17/11/2026 (2): khai báo trước T4 và T1 (ghi TRƯỚC KHI CHẠY)
Căn cứ: đề xuất của kiến trúc sư ngày 17/11 và sửa đổi của người dùng; sổ `docs/w3/SO_VIEC_TUAN3.md` mục T1, T4. Người quyết: người dùng, 17/11/2026.

**Hai điểm treo của mục trước:**
98. **(9) Cỡ cửa sổ ảnh: không làm trong tuần 3**; xét lại ở T9 (thay điểm 93).
99. **(12) Cài `xgboost`: vẫn chưa quyết** (bản ghi của người dùng còn để trống lựa chọn). Chưa cài.

**T4. Ranh giới phường và định vị đơn vị** (giải thích + đếm mô tả + chấm tay; là phép đo, không tính vào số phép thử, điểm 87). Chỉ đọc file `_p1`; chỉ phần CV (43.187 tin); không đếm, không in gì của tập kiểm tra cuối. Không học mô hình.
100. **Phần 1, giải thích:** sơ đồ các bước của `src/w2/p1_location.py`, ghi rõ chỗ dùng đa giác phường (lọc OSM trong 47 phường; cắt đoạn theo phường nới 30 m, dài ≥ 30 m; phân nhánh theo khoảng cách 300 m; điểm lấy mẫu và tọa độ trên đoạn đã cắt; đặc trưng OSM mức phường) và chỗ không dùng (mức giá khu vực, fold, tâm phường của tin mức phường: theo tên phường trong tin). Hình `figures/fig_w3_t4_dinh_vi.png`, có số tin phần CV ở từng nhánh.
101. **Phần 2, bảng đếm** (`results/w3/t4_dem.csv`), phần CV:
    - Bảng 1: số đơn vị, số tin, % tin theo nhánh `exact`; `giap_ranh`; `ref` (tách `co_giap_ranh` 0/1); `lech_xa` (tách 300 m – 1 km và > 1 km theo `dist_m`); `khong_khop`; `so_trung_ten`.
    - Bảng 2, phụ thuộc chặt vào ranh giới: (a) đơn vị `giap_ranh`, `ref` hoặc `lech_xa` có `dist_m` trong [200; 400) m; (b) đơn vị `exact` có `chieu_dai_m` < 100 m; (c) số tin ghi phường Hòa Minh, Thanh Khê Tây, Thuận Phước, Thanh Bình (bốn phường `dieu_chinh_mot_phan` trong `data/reference/ward_crosswalk_2020_to_2025.csv`).
102. **Phần 3, chấm tay. Câu hỏi:** trong các đơn vị đã định vị ở mức đường × phường, bao nhiêu phần trăm tin thuộc đơn vị mà đoạn đường được gán đúng là con đường mang tên đó, trong phường đó. Không khẳng định tin nằm trên đoạn đó (tin không có số nhà). Người chấm: người dùng.
103. **Khung và mẫu:** đơn vị có `muc_vi_tri == "duong_phuong"` (nhánh `exact`, `giap_ranh`, `ref`) và có tin phần CV. Bốn tầng, tổng 80: A `exact` và `so_cum` = 1: 40; B `exact` và `so_cum` ≥ 2: 15; C `giap_ranh`: 15; D `ref`: 10. Tầng có ít hơn số cần thì lấy hết. Trong tầng rút ngẫu nhiên đơn giản, `numpy.random.default_rng(42)`, khung xếp theo `unit_id` trước khi rút. Không thêm tầng `lech_xa`.
104. **File chấm** `src/w3/t4_cham_tay.html`, một file, mở offline:
    - Nền bản đồ vẽ từ dữ liệu trên máy: đường có tên của OSM (`data/external/osm/osm_named_highways_danang.json`) và mặt nước (`data/external/osm/features/water.json`), **không hiện tên**, không tải ô bản đồ hay thư viện từ mạng.
    - Mỗi thẻ: tên đường và phường như trong tin; đoạn đường được gán tô đậm; viền phường ghi trong tin (hệ NQ 1251, bản dựng từ Kontur) và viền các phường lân cận; tiêu đề tối đa 3 tin phần CV của đơn vị; ba điểm đánh số 1–2–3 trên đoạn (đầu, giữa, cuối theo chiều dài), mỗi điểm một liên kết mở Google Maps tại đó (thu phóng 18), cộng một liên kết tìm "tên đường, Đà Nẵng".
    - Ẩn nhánh, tầng, số tin. Thứ tự thẻ xáo bằng seed 42. Phím 1–4; tự lưu trong trình duyệt; nút tải `t4_nhan.csv`, người dùng chép vào `data/labels/w3/`. Bảng tầng ở `data/labels/w3/t4_khoa.csv`.
105. **Tiêu chí** (Google Maps chỉ dùng để xác nhận tên đường; "trong hoặc sát phường" chấm trên viền phường vẽ trong thẻ, vì Google hiển thị địa giới sau 07/2025, khác hệ NQ 1251 của tin):
    - **Đúng:** theo Google Maps, đoạn tô (khoảng 80% chiều dài trở lên) là đường mang tên đó; **và** theo viền trong thẻ, đoạn tô nằm trong phường hoặc sát viền (phần ngoài viền không xa hơn khoảng 300 m).
    - **Một phần:** đoạn tô có đường mang tên đó nhưng lẫn từ khoảng 20% chiều dài trở lên của đường mang tên khác; hoặc từ khoảng 20% chiều dài nằm ngoài viền và xa hơn khoảng 300 m.
    - **Sai:** theo Google Maps, đoạn tô không phải đường mang tên đó (mang tên khác, hoặc đường mang tên đó nằm ở chỗ khác).
    - **Không chấm được:** Google Maps không hiện tên đường ở các điểm 1–3.
106. **Chỉ số:**
    - Chính: tỉ lệ tin đúng, chỉ tính "Đúng"; mỗi đơn vị trong mẫu mang trọng số = số tin phần CV × (số đơn vị của tầng trong khung / số đơn vị đã chấm được của tầng). Khoảng tin cậy 95%: bootstrap 1.000 lần, lấy mẫu lại đơn vị trong từng tầng, seed 42.
    - Phụ: như trên nhưng coi "Một phần" là đúng; tỉ lệ đơn vị "Đúng" theo từng tầng, khoảng tin cậy Wilson 95%.
    - "Không chấm được" loại khỏi mẫu số, báo số lượng; nếu quá 15% mẫu (> 12 đơn vị) thì ghi kết quả là "không đủ tin cậy".
107. **Cách đọc:** tỉ lệ sai (1 − chỉ số chính) ≥ 10%, hoặc cận trên khoảng tin cậy của tỉ lệ sai ≥ 15% → "đáng kể": ghi vào giới hạn và đề xuất hướng sửa để người dùng quyết; tuần 3 không sửa bước định vị. Thấp hơn → ghi "đoạn đường gán đúng ở khoảng x% [lo; hi] số tin đã định vị".
108. **Điểm dừng:** (1) sau khi dựng xong file chấm và bảng đếm (phần 1–2), dừng để người dùng chấm; (2) sau khi người dùng chấm xong mới tính chỉ số.

**T1. Tách đóng góp của ảnh** (phép mô tả, điểm 90; không dùng để đổi mô hình cuối). Kịch bản chính, lần chia s42, seed mô hình 42, chỉ phần CV, tham số bậc thang `PARAMS_V4` (400 cây, lr 0,04, 31 lá, min_child_samples 30, subsample 0,8, colsample 0,8). OOF qua `save_run`, bậc tiền tố `w3_t1_` (điểm 85). Khoảng tin cậy: `bootstrap_p1` theo nhóm đơn vị, 1.000 lần, seed 42. Script ở `W3/`; lớp con của `p1_model_lib.Data` chỉ đổi việc nạp thêm cột ảnh; không sửa file W2.
109. **Bước 0, tái lập:** chạy lại v4 (`V4`) và v5 (`V5`) với `PARAMS_V4`, so với `results/w2/oof_p1/v4__fold_don_vi_s42.parquet` và `v5__fold_don_vi_s42.parquet`; lệch tuyệt đối lớn nhất > 1e-9 thì dừng. Hai lượt này không ghi registry. **Điểm dừng 1.**
110. **Ba nhóm cột ảnh** (`src/lib/features.py`): PCA = `SAT_PCA` (32); phổ = 19 cột đầu của `SAT_IDX` (6 chỉ số × 3 cỡ ô cạnh 300 m, 1 km, 3 km, cộng `s2_ndvi_dolech_500m`); địa hình = 4 cột cuối của `SAT_IDX` (DEM). Ảnh đủ = `SAT_P1` (55).
111. **Sáu phép mô tả** (lượt mới: `w3_t1_v4_pca`, `w3_t1_v4_pho`, `w3_t1_v4_dh`, `w3_t1_v3_anh`, `w3_t1_v2_anh`; v2, v3, v4, v5 dùng OOF đã lưu của tuần 2):
    - M1 = (v4 + PCA) − v4; M2 = (v4 + phổ) − v4; M3 = (v4 + địa hình) − v4.
    - M4 = (v3 + ảnh đủ) − v3, đặt cạnh v5 − v4 của tuần 2; kèm hiệu M4 − (v5 − v4), cùng một bộ lấy mẫu lại.
    - M5 = S4 − S1 = (v2 + ảnh đủ) − v3.
    - M6 = (v2 + ảnh đủ) − v2, dùng lại lượt chạy của M5.
112. **Cách đọc:**
    - M1–M3, M6: khoảng tin cậy nằm trên 0 → "có đóng góp riêng"; chứa 0 → "không phân biệt được với 0"; nằm dưới 0 → "làm kém". Báo kèm ΔR² theo tỉ lệ của 0,036.
    - M4: **chỉ viết** "phần ảnh thêm được trên nền tọa độ đã nằm trong OSM" khi khoảng tin cậy của hiệu M4 − (v5 − v4) nằm trên 0. Các trường hợp khác chỉ báo số, không kết luận.
    - M5: bảng bốn ô của điểm 8 (biên ±0,005): trọn trong biên → "tương đương"; trọn dưới −0,005 → "ảnh kém tọa độ"; trọn trên +0,005 → "ảnh hơn tọa độ"; còn lại → "chưa xác định". Khoảng chứa 0 mà rộng hơn biên không đọc là tương đương.
    - Ghi chú khi đọc: trần 0,036 tính từ sai số của v6 (điểm 40); T1 chạy trên nền v4, nên trần chỉ là khung tham chiếu, không phải giới hạn chính xác của T1.
113. **Số phép thử T1: 6** (phép mô tả). Tuần 3 sau T1: 6.
114. **Đầu ra:** `results/w3/log_t1_anh.txt`, `results/w3/t1_anh.csv`, hình `figures/fig_w3_t1_anh.png` (ΔR² và khoảng tin cậy của M1–M6, vạch ±0,005, nhãn tiếng Việt). **Điểm dừng 2:** sau khi xong.
115. **Ước đoán ghi trước** (kiến trúc sư, để đối chiếu): M1–M3 mỗi phép trong ±0,003, khoảng tin cậy chứa 0; M4 khoảng +0,002, có thể chứa 0; M5 nhiều khả năng "chưa xác định"; M6 dương rõ (khoảng +0,03, theo số cũ "ảnh so với v2 tăng 0,035" ở PROTOCOL 2.1).

## 17/11/2026 (3): sửa điểm 103 (tầng của mẫu chấm tay T4), ghi TRƯỚC KHI RÚT MẪU
Căn cứ: T4 dừng ở bước rút mẫu (`results/w3/log_t4_dinh_vi.txt`, commit `4061997`); người dùng chọn "cách 1" (định nghĩa lại cột tầng) kèm điều kiện, 17/11/2026. Chưa rút mẫu, chưa dựng file chấm, chưa có nhãn nào.
116. **Vì sao sửa:** cột `so_cum` của `data/interim/units_match_p1.csv` chỉ được tính cho đường tên dạng số khớp exact (`src/w2/p1_location.py` dòng 150–153); mọi đơn vị khác mặc định 0. Tầng A/B của điểm 103 vì vậy không dùng được.
117. **Ngưỡng thật trong code W2** (`src/w2/p1_location.py`, hàm `far_clusters` dòng 146–149, hằng `NUM_GAP` dòng 115): mỗi mảnh được đệm 15 m, tức hai mảnh cách nhau ≤ 30 m nối thành một cụm; đơn vị bị chuyển về mức phường khi khoảng cách lớn nhất giữa hai cụm > 500 m. Khớp decision_log 08/11 (lần 2) điểm 3 ("gộp các đoạn cách nhau ≤ 30 m", "cách nhau > 500 m"). Chỉ áp cho đường tên dạng số.
118. **Định nghĩa mới cho tầng B ("nhiều cụm xa"):** `n_cum_xa` = số thành phần liên thông sau khi nối mọi mảnh hình học của đơn vị (`data/interim/units_geom_p1.gpkg`, UTM 49N) cách nhau ≤ 500 m (đệm 250 m mỗi bên). Đơn vị có `n_cum_xa` ≥ 2 có ít nhất một nhóm mảnh cách mọi mảnh còn lại hơn 500 m, tức có thể dính một đường trùng tên ở chỗ khác; các khoảng hở nhỏ ở ngã tư (dưới 500 m) không tính. Lý do chọn 500 m: đúng ngưỡng tách của W2. Không dùng mức nối ≤ 30 m: theo mức này có 162 đơn vị exact "nhiều cụm" (9.080 tin phần CV), phần lớn là khoảng hở nhỏ, không đúng mục đích của tầng B.
119. **Tầng mới và cỡ khung** (phần CV, đếm ngày 17/11 trước khi rút): A = exact, `n_cum_xa` = 1: 1.563 đơn vị / 34.728 tin; B = exact, `n_cum_xa` ≥ 2: 7 / 348; C = `giap_ranh`: 340 / 1.545; D = `ref`: 15 / 381. Tổng 1.925 đơn vị / 37.002 tin.
120. **Phân bổ 80 đơn vị:** B lấy hết 7; 8 suất còn lại của B chuyển sang A. **A 48, B 7, C 15, D 10.** Cách rút (`numpy.random.default_rng(42)`, khung xếp theo `unit_id`, lần lượt A, B, C, D), xáo thẻ, trọng số và mọi phần khác của điểm 103–108 giữ nguyên.
121. **Bảng 2 mục (c):** `data/reference/ward_crosswalk_2020_to_2025.csv` có đúng 4 dòng `dieu_chinh_mot_phan` = hai điều chỉnh một phần, mỗi điều chỉnh có một phường chuyển đi và một phường nhận (Hòa Minh → Thanh Khê Tây; Thuận Phước → Thanh Bình). Số tin ở mục (c) (4.421 tin phần CV) là **cận trên**: chỉ tin ở gần phần ranh giới được điều chỉnh mới có thể bị ảnh hưởng.

## 17/11/2026 (4): T4 chấp nhận; khai báo trước T6 và T3 (ghi TRƯỚC KHI CHẠY)
Căn cứ: kết quả T4 (`results/w3/t4_cham.csv`, commit `4d3688b`); đề xuất khai báo T3, T6 của kiến trúc sư ngày 17/11 và sửa đổi của người dùng. Người quyết: người dùng, 17/11/2026. **Thứ tự: T6 chạy trước, T3 sau, lần lượt.**

**T4:**
122. Người dùng chấp nhận kết quả T4. Câu chính viết đúng phạm vi: "đoạn đường gán đúng là con đường mang tên đó, trong phường đó, ở khoảng 99,0% [96,9; 100,0] số tin đã định vị (85,7% tin phần CV)". Giới hạn: một người chấm; không đo mức đồng ý giữa hai người chấm.

**T6. Đặc trưng OSM ở nhiều bán kính** (so theo cặp, luật 7.2(a); không áp (c)). Chỉ phần CV, kịch bản chính, lần chia s42.
123. **Bán kính hiện có** (`src/w2/p1_osm_features.py`): POI 9 nhóm 500 m, 1.000 m; tổng POI 500 m; chiều dài đường 250 m, 500 m; công trình (số, tỉ lệ phủ) 250 m, 500 m; sử dụng đất 4 loại 500 m. Khoảng cách, cấp đường, độ dài đơn vị, số điểm, đặc trưng phường không có bán kính.
124. **Bộ bán kính {250; 500; 1.000; 2.000} m**, chỉ thêm ô còn thiếu, **39 cột mới**: POI 9 nhóm ở 250 m và 2.000 m (18); tổng POI ở 250 m, 1.000 m, 2.000 m (3); chiều dài đường ở 1.000 m, 2.000 m (2); công trình (số, tỉ lệ phủ) ở 1.000 m, 2.000 m (4); sử dụng đất 4 loại ở 250 m, 1.000 m, 2.000 m (12). Định nghĩa nhóm, cách đếm, gộp điểm → đơn vị (trung bình), mức phường (trung bình có trọng số số tin, ô thiếu điền bằng trung bình của phường) và tin chỉ biết phường: **như `src/w2/p1_osm_features.py`**. Không tải dữ liệu mới: mọi lớp nằm trong khung đã tải; 1/6.357 điểm lấy mẫu cách mép khung dưới 2 km.
125. **Bước 0 (điểm dừng 1):** script `src/w3/t6_osm_ban_kinh.py` tính lại 33 cột hiện có ở bán kính cũ bằng code chép từ `src/w2/p1_osm_features.py` và kiểm khớp (sai lệch tuyệt đối ≤ 1e-9) với `data/interim/osm_features_unit_p1.parquet` (mức đơn vị) và `data/interim/listing_osm_features_p1.parquet` (mức tin). Lệch thì dừng. Đầu ra 39 cột mới mức tin: `data/interim/osm_ban_kinh_p1.parquet`.
126. **Phép so (phép thử, 1):** (v6 + 39 cột) − v6. Tham số v6_thu_24 (`src/lib/features.py` `V6_PARAMS`), **không tinh chỉnh lại**; v6 dùng OOF đã lưu (đã tái lập ở T0). Bậc `w3_t6_v6_39`. KTC bootstrap 1.000 lần theo nhóm đơn vị, seed 42. Đọc: KTC nằm trên 0 → "qua luật 7.2(a)", người dùng quyết có đưa vào bậc cuối (điểm 89); nằm dưới 0 → "kém v6"; chứa 0 → "không phân biệt được với 0".
127. **Không áp (c):** không có dữ liệu mới, không tốn tiền, máy dưới khoảng 5 phút; 7.2(c) dành cho LLM, ảnh, dữ liệu mới.
128. **Hai phép mô tả có điều kiện, CHỈ chạy khi điểm 126 qua luật 7.2(a):** (i) v6 + các cột mới ở 250 m (14 cột: POI 9 nhóm, tổng POI, sử dụng đất 4 loại) − v6; (ii) v6 + các cột mới ở 1.000 m và 2.000 m (25 cột) − v6. Bậc `w3_t6_v6_250`, `w3_t6_v6_1000_2000`. Không qua thì không chạy.
129. **Số phép thử T6:** 1 (so theo cặp), cộng tối đa 2 (mô tả) nếu điểm 128 được chạy.
130. **Giới hạn ghi trước:** bản v6 + 39 cột dùng nguyên tham số v6_thu_24, không tinh chỉnh lại; lớp công trình OSM thiếu nhiều (đã biết từ tuần 2).
131. **Điểm dừng:** (1) sau bước 0; (2) sau khi xong.

**T3. XGBoost so với LightGBM** (so theo cặp với v6, luật 7.2(a); không áp (c) vì là thay mô hình). Chỉ phần CV, kịch bản chính, lần chia s42. `xgboost` 3.4.1 (pip, 17/11).
132. **Vùng tìm kiếm** (2.592 tổ hợp, ánh xạ từ vùng của v6, điểm 7 mục 12/11): (learning_rate, n_estimators) ∈ {(0,04; 400), (0,02; 1.000), (0,01; 2.000)}; `max_leaves` ∈ {15, 31, 63, 127} với `grow_policy="lossguide"`, `max_depth=0`; `min_child_weight` ∈ {10, 30, 100, 300} (sai số bình phương: mỗi tin góp 1 vào tổng trọng số, nên tương đương `min_child_samples`); `subsample` ∈ {0,7; 0,8; 1,0} (mỗi cây); `colsample_bytree` ∈ {0,5; 0,8; 1,0}; `reg_lambda` ∈ {0, 1, 10}; cờ tòa căn hộ ∈ {có, không}. Cố định: `tree_method="hist"`, `max_bin=255`, `gamma=0`, `reg_alpha=0`, `max_cat_to_onehot=4`, `random_state=42`, `n_jobs=8`.
133. **40 cấu hình:** `numpy.random.default_rng(42).choice(2592, 40, replace=False)` trên tích Descartes theo đúng thứ tự của v6, nên ra đúng 40 chỉ số của `results/w2/p1_v6_cauhinh.csv`; mỗi cấu hình XGBoost có một cấu hình LightGBM "song sinh". Chọn cấu hình có R² s42 cao nhất. Mỗi cấu hình một dòng registry (`w3_t3_thu_XX`); cấu hình được chọn chạy lại, kiểm khớp OOF, lưu bậc `w3_t3`.
134. **Thông tin vào mô hình như v6:** cùng cột (79, hoặc 78 nếu không có cờ), cùng tin, cùng fold, mức giá khu vực tính trong fold bằng cùng hàm; ô trống để mô hình tự xử lý. `loai`, `huong`: **dùng đúng dạng mà v6 đưa vào LightGBM** (bước 0 xác nhận). Nếu v6 dùng kiểu category của pandas thì XGBoost nhận category (`enable_categorical=True`); nếu v6 dùng mã số nguyên thì XGBoost dùng y như vậy.
135. **Bước 0 (điểm dừng 1):** (a) in kiểu dữ liệu của `loai`, `huong` trong lượt v6 và báo cách đưa vào XGBoost **trước khi chạy 40 cấu hình**; (b) lớp con chạy mô hình bất kỳ; chạy lại v6 qua lớp con, OOF lệch ≤ 1e-9 so với `results/w2/oof_p1/v6__fold_don_vi_s42.parquet`; (c) chạy một cấu hình XGBoost (song sinh của `v6_thu_24`) để đo thời gian, không ghi registry.
136. **Phép so (phép thử, 1):** w3_t3 − v6, KTC bootstrap 1.000 lần theo nhóm đơn vị, seed 42. Đọc: KTC nằm trên 0 → "qua luật 7.2(a)", người dùng quyết đổi bậc cuối (điểm 89); nằm dưới 0 → "kém v6"; chứa 0 → "không phân biệt được với 0". Báo kèm MdAPE.
137. **Mô tả thêm (không phải phép thử):** trong 40 cặp song sinh, số cặp XGBoost có R² s42 cao hơn LightGBM, và trung vị của hiệu R² (XGBoost − LightGBM).
138. **Giới hạn ghi trước:** vùng tìm kiếm thiết kế cho LightGBM rồi dịch sang XGBoost; kết luận chỉ cho vùng này. Cấu hình chọn trên s42 nên R² của cả hai đều hơi lạc quan như nhau.
139. **Số phép thử T3:** 1. **Điểm dừng:** (1) sau bước 0; (2) sau khi xong.
140. **Đính chính điểm 125 (17/11, trước khi có số nào của bước 0):** số cột cũ có bán kính được tính lại để kiểm là **29**, không phải 33 (POI 9 nhóm × 2 = 18; tổng POI 500 m 1; chiều dài đường 2; công trình số và tỉ lệ phủ 4; sử dụng đất 4). `dt_cong_trinh_tv_500m` và hai cột độ lệch giữa các điểm (`n_poi_500m_dolech`, `ti_le_phu_cong_trinh_250m_dolech`) không nằm trong phép kiểm vì không thuộc bộ bán kính mở rộng. Lượt chạy đầu dừng ở phép assert đếm cột, trước khi tính bất kỳ đặc trưng nào. Ngưỡng và cách kiểm không đổi.

## 17/11/2026 (5): sau bước 0 của T6; quy tắc đổi bậc cuối (ghi TRƯỚC KHI CHẠY phép so của T6)
Người quyết: người dùng, 17/11/2026.
141. **Lỗi in thống kê có tập kiểm tra cuối** (bảng tóm tắt 39 cột OSM mới trong `results/w3/log_t6_osm.txt`, tính trên 51.511 tin gồm 8.324 tin của tập kiểm tra cuối; chỉ giá trị đặc trưng OSM, không có giá hay y): chấp nhận, không làm lại. Ghi vào giới hạn, cạnh tiền lệ PCA ảnh khớp trên mọi điểm lấy mẫu kể cả tập kiểm tra cuối (mục 12/11, giai đoạn 2 điểm 9 và giai đoạn 3 điểm 3).
142. **Từ nay mọi thống kê in ra chỉ tính trên phần CV.**
143. **Đổi bậc cuối chỉ quyết sau khi cả T3 và T6 xong** (bổ sung điểm 89).
144. **Nếu cả T3 và T6 cùng qua luật 7.2(a):** mô hình ghép (XGBoost + 39 cột OSM) phải có **một phép so theo cặp riêng với v6, khai báo trước**. Không ghép hai kết quả riêng lẻ để suy ra kết quả của mô hình ghép.

## 17/11/2026 (6): sau bước 0 của T3 (ghi TRƯỚC KHI CHẠY 40 cấu hình)
Người quyết: người dùng, 17/11/2026.
145. Người dùng chấp nhận kết quả T6: (v6 + 39 cột) − v6 = −0,0001 [−0,0021; +0,0018], không phân biệt được với 0.
146. **Lượt đo thời gian ở bước 0 của T3 đã in R² 0,8396** của cấu hình XGBoost tương ứng `v6_thu_24` (`results/w3/log_t3_xgboost.txt`). Con số này không dùng cho quyết định nào; cách chọn cấu hình giữ nguyên như điểm 133 (R² s42 cao nhất trong 40 cấu hình, mọi cấu hình chạy lại trong lượt chính thức).
147. `huong` có nhiều cách viết cho cùng một hướng (ví dụ "Tây - Bắc" và "Tây Bắc"). Không sửa trong tuần 3 (v6 và T3 dùng nguyên như nhau); ghi vào sổ, mục "để tuần 4".

## 17/11/2026 (7): bậc cuối sau T3, T6; khai báo trước T7 (ghi TRƯỚC KHI RÚT MẪU)
Người quyết: người dùng, 17/11/2026.

**Bậc cuối:**
148. T3 (XGBoost − v6 = −0,0014 [−0,0028; −0,0002], "kém v6") và T6 ((v6 + 39 cột OSM) − v6 = −0,0001 [−0,0021; +0,0018], "không phân biệt được với 0") đều không qua luật 7.2(a). **Người dùng xác nhận giữ v6 làm bậc cuối** (cấu hình `v6_thu_24`, `src/lib/features.py` `V6`, `V6_PARAMS`). Không phát sinh phép so mô hình ghép (điểm 144). "v6" trong danh sách chấm tập kiểm tra cuối vẫn là cấu hình này (điểm 89).

**T7. Nhãn tay 50 tin để đo độ chính xác của regex** (phép đo; **không tính vào số phép thử**). Người gán: người dùng, gán mù.
149. **Khung rút** (điểm 95): phần CV; ngoài vùng phát triển regex (`scope_row % 5 == 0`, như decision_log điểm 48d); ngoài 1.016 id của `results/w2/protected_ids.csv` (gồm mẫu 150 tin, 40 tin kiểm regex, mọi tin đã đọc tay trong `results/w2/audit/`); ngoài 195 tin đọc tay vị trí của thế hệ 2 (id lấy từ `results/w2/audit/g2_vi_tri_doc.txt`); ngoài các tin có tiêu đề đã hiện trong thẻ chấm T4 (3 tin phần CV đầu tiên theo `scope_row` của mỗi đơn vị trong `data/labels/w3/t4_khoa.csv`).
150. **Mẫu:** 25 tin nhóm nhà (Nhà, Biệt thự/Nhà liền kề, Shophouse) và 25 tin Đất; khung xếp theo `scope_row`, rút ngẫu nhiên đơn giản bằng một `numpy.random.default_rng(42)`, nhóm nhà trước, đất sau. Thứ tự thẻ xáo bằng `default_rng(42).permutation`.
151. **File gán** `src/w3/t7_gan_nhan.html` (offline). Hiện: loại hình, tiêu đề, mô tả đầy đủ. **Không hiện** giá trị regex, cột gốc, giá, diện tích. Ô nhập: nhà có mặt tiền (m), độ rộng đường (m), **số tầng không kể lửng (số nguyên) + ô đánh dấu "có lửng"**, phòng ngủ, phòng vệ sinh; đất chỉ có mặt tiền và độ rộng đường. Để trống = tin không ghi. Mỗi ô có nút "?" (tin ghi mâu thuẫn hoặc không rõ). Tô nền mọi con số trong mô tả (bật tắt được), không tô từ khóa. Khóa đáp án ở `data/labels/w3/t7_khoa.csv` (người gán không mở). Nhãn tải về `t7_nhan.csv`, người dùng chép vào `data/labels/w3/`.
152. **Quy ước trên trang:** mặt tiền = bề ngang lô (lô nở hậu lấy bề ngang phía trước; dạng "5x20" lấy số đầu); độ rộng đường = đường hoặc kiệt ngay trước lô, không lấy đường lớn ở xa; số tầng = số tầng hiện có, không kể lửng, không lấy số tầng "được phép xây" ("1 trệt 2 lầu" = 3; nhà cấp 4 = 1; "1 trệt 1 lửng 2 lầu" = 3 và đánh dấu "có lửng"); phòng vệ sinh gồm WC, toilet, phòng tắm.
153. **Chỉ số, cho từng trường, kèm n và Wilson 95%:**
    - **Đọc đúng** = số tin regex khớp nhãn / số tin cả nhãn và regex có giá trị. Khớp: mét lệch ≤ 0,1 m; số tầng và số phòng khớp đúng (PROTOCOL 3.4).
    - **Bỏ sót** = số tin nhãn có giá trị mà regex trống / số tin nhãn có giá trị.
    - **Đọc thừa** = số tin nhãn trống mà regex có giá trị / số tin nhãn trống.
    - Ô đánh dấu "?" loại khỏi mọi mẫu số, báo số lượng.
    - **Số tầng:** chỉ số chính chỉ tính trên tin **không có lửng**. Tin có lửng báo riêng, chấm theo hai quy ước (giá trị đúng = số tầng không kể lửng + 0,5; và + 1), chỉ mô tả.
    - Phụ, chỉ mô tả: cùng ba tỉ lệ cho giá trị hợp nhất (cột gốc → regex, giá trị mô hình dùng).
154. **Cách đọc** (cho độ đọc đúng của từng trường): **"đạt"** khi ≥ 90%; **"kém rõ rệt"** chỉ khi < 85% **và** cận trên Wilson < 90%; còn lại **"chưa rõ"**. Kết quả không tự kích hoạt LLM; người dùng quyết. Tuần 3 không sửa regex theo kết quả này.
155. **Điểm dừng:** (1) sau khi dựng file gán, dừng để người dùng gán; (2) sau khi có nhãn mới tính chỉ số.

## 17/11/2026 (8): khai báo trước T2 (DINOv3), ghi TRƯỚC KHI CHẠY
Căn cứ: đề xuất của kiến trúc sư ngày 17/11, người dùng duyệt như đề xuất (giữ D1 và D2) kèm bổ sung về trích vector và điểm dừng. Người quyết: người dùng, 17/11/2026. T2 là "đúng một lượt DINOv3" (điểm 88).
156. **Mô hình:** `facebook/dinov3-vitl16-pretrain-sat493m`, phiên bản `f692fa42da72c6797b67cd73494a168d1120d3ee` (đã tải 17/11, 1,213 GB, bộ nhớ đệm Hugging Face của máy; không vào git; không phân phối lại). transformers 5.8.1, `DINOv3ViTModel`; vector = token lớp (`pooler_output`), 1.024 chiều.
157. **Tiền xử lý (điểm 27):** ảnh `data/external/sentinel2/s2_median_2025.tif`, kênh đỏ, lục, lam; cửa sổ 224 × 224 điểm ảnh (2,24 km) quanh mỗi điểm của `data/interim/unit_points_p1.gpkg`, cắt như `chips` của W2 (đệm 0 ngoài biên); kéo giãn phân vị 1–99% của từng kênh (tính trên điểm ảnh hợp lệ `red > 0` của toàn ảnh, như `src/w2/step_s2_features.py` dòng 89–90) về [0; 1]; chuẩn hóa theo `preprocessor_config.json` (trung bình 0,430; 0,411; 0,296; độ lệch chuẩn 0,213; 0,156; 0,143); không đổi cỡ.
158. **PCA và gộp:** PCA 32 chiều, whiten, seed 42, khớp trên toàn bộ 6.357 điểm (điểm 27; cùng cách PCA của ResNet, tiền lệ 12/11); gộp theo đơn vị bằng trung bình; mức phường và mức tin như `src/w2/p1_sat_features.py` dòng 126–147. Chỉ số in ra (tỉ lệ phương sai giữ lại…) tính trên điểm của đơn vị phần CV (điểm 142). Đầu ra mức tin: `data/interim/sat_dinov3_p1.parquet` (cột `dv3_pcXX_tb`).
159. **Bước 0 (điểm dừng 1, có điều kiện):** (a) từ vector SSL4EO đã lưu (`cache/w2/emb_ssl4eo_224_p1.npz`) chạy lại PCA và gộp; 32 cột `pcXX_tb` phải khớp `data/interim/sat/listing_sat_p1.parquet`, lệch ≤ 1e-9. (b) Trích vector DINOv3 cho 64 điểm (rút `default_rng(42)`), báo thời gian mỗi ảnh và ước tổng cho 6.357 điểm. **Nếu (a) khớp VÀ ước tổng ≤ 6 giờ: chạy tiếp phần trích toàn bộ, không chờ người dùng. Nếu lệch, hoặc ước trên 6 giờ: dừng báo người dùng.**
160. **Trích toàn bộ, chống gián đoạn:** thứ tự điểm cố định = thứ tự dòng của `data/interim/unit_points_p1.gpkg`; ghi ra đĩa sau mỗi khối 256 điểm (`cache/w3/dinov3_parts/`); chạy lại thì bỏ qua khối đã có, tiếp từ chỗ dừng; cuối cùng kiểm đủ 6.357 điểm, không trùng, không thiếu, không có giá trị không hữu hạn. Chạy thành tiến trình độc lập với phiên LLM; nhật ký tiến độ ở `results/w3/log_t2_trich.txt`.
161. **Hai hình kiểm vector (điểm 28), sau khi trích xong:** (i) láng giềng gần nhất: 6 đơn vị phần CV có từ 10 tin phần CV, mỗi đơn vị một quận (chọn 6 quận rồi 1 đơn vị mỗi quận bằng `default_rng(42)`); 5 láng giềng theo cosin trên vector trung bình của đơn vị, chỉ trong các đơn vị phần CV cách xa hơn 2,24 km; làm cho DINOv3 và SSL4EO; (ii) tương quan hạng (Spearman) của 8 thành phần đầu với 19 chỉ số phổ, trên đơn vị phần CV, cho DINOv3 và SSL4EO. Hình `figures/fig_w3_t2_lang_gieng.png`, `figures/fig_w3_t2_tuong_quan.png`. **Điểm dừng 2:** trích xong và có hai hình; chưa chạy D1, D2.
162. **Hai phép mô tả, đặt cạnh T1** (cùng nền v4, `PARAMS_V4`, s42, seed 42, một bộ lấy mẫu lại chung với T1): D1 = (v4 + 32 PCA DINOv3) − v4, đặt cạnh M1 = −0,0010 [−0,0034; +0,0010]; D2 = (v4 + 32 PCA DINOv3) − (v4 + 32 PCA ResNet) (lượt `w3_t1_v4_pca` của T1). Đọc: D1 như M1–M3 ("có đóng góp riêng" / "không phân biệt được với 0" / "làm kém"); D2: KTC trên 0 → "DINOv3 hơn ResNet", dưới 0 → "kém ResNet", chứa 0 → "không phân biệt được". Báo kèm ΔR² theo tỉ lệ của 0,036. Bậc `w3_t2_v4_dv3`. Không dùng để đổi mô hình cuối.
163. **Vào mô hình cuối, khai trước, có điều kiện:** CHỈ khi KTC của D1 nằm trên 0, chạy (v6 + 32 PCA DINOv3) − v6, tham số v6_thu_24, đọc theo luật 7.2 (a) và (c) (ΔR² ≥ 0,005). Không qua điều kiện thì không chạy.
164. **Số phép thử T2:** 2 (mô tả), cộng tối đa 1 (so theo cặp, điểm 163). Tuần 3: từ 8 lên 10, nhiều nhất 11.
165. **Giới hạn ghi trước:** mô hình học trên ảnh 0,6 m, ảnh đưa vào là 10 m; kết quả âm chỉ nói về ảnh 10 m. PCA khớp trên mọi điểm lấy mẫu, kể cả điểm của tập kiểm tra cuối (tiền lệ). Báo cáo có dòng ghi nhận dùng DINOv3 theo giấy phép.
166. **Điểm dừng:** (1) bước 0, theo điều kiện ở điểm 159; (2) sau khi trích xong và có hai hình; (3) sau khi xong D1, D2 (và phép ở điểm 163 nếu chạy).

## 17/11/2026 (9): khai báo trước T9 (ảnh 0,6 m) và T10 (chỉ số thang gốc), ghi TRƯỚC KHI CHẠY
Người quyết: người dùng, 17/11/2026. Thứ tự: T9 trước, T10 sau, không song song.

**Ràng buộc dữ liệu của bộ ảnh 0,6 m** (`D:\Download\anh-ve-tinh-da-nang`; được cung cấp, dùng cục bộ):
167. Không đưa ảnh, ô ảnh cắt ra hay bất kỳ phần nào của bộ ảnh lên mạng, lên git hay dịch vụ ngoài. `cache/w3/` thêm vào `.gitignore`. Chỉ vector và đặc trưng đã gộp được lưu trong kho (dạng npy/parquet, không vào git). Không ghi ô ảnh đã cắt hay đã ghép ra đĩa. Hình có chứa ô ảnh chỉ lưu cục bộ trong `cache/w3/`.
168. Không ghi tên bên cung cấp ở bất kỳ đâu (code, commit, tài liệu); chỉ ghi "được cung cấp, dùng cục bộ".

**T9. Ảnh 0,6 m** (kiểm kê: `results/w3/log_t9_kiem_ke.txt`, commit `ae0da0b`; 82.064 ô JPEG 256 × 256, z18, 0,574 m/điểm ảnh; phủ 100% tin phần CV).
169. **Câu hỏi:** ảnh 0,6 m có thêm thông tin ngoài v6 không, và có hơn ảnh Sentinel-2 10 m ở cùng vị trí trong mô hình không.
170. **Bộ mã hóa:** chỉ DINOv3 bản vệ tinh, cùng phiên bản `f692fa42` như T2 (học trên ảnh khoảng 0,6 m). Không thêm bộ mã hóa khác.
171. **Tiền xử lý:** JPEG RGB, chia 255, đổi cỡ 256 → 224 (song tuyến), chuẩn hóa theo `preprocessor_config.json` (trung bình 0,430; 0,411; 0,296; độ lệch chuẩn 0,213; 0,156; 0,143). Vector = token lớp, 1.024 chiều.
172. **Cỡ vùng B:** nhúng từng ô z18 một lần; vector điểm = trung bình vector của 3×3 ô quanh ô chứa điểm (khoảng 440 m). Số ô phải nhúng: 7.869 (mọi ô trong 3×3 ô quanh 6.357 điểm). Không chạy cỡ vùng khác.
173. **PCA và gộp:** PCA 32 chiều, whiten, seed 42, khớp trên vector của 6.357 điểm; gộp đơn vị → phường → tin bằng đúng hàm của T2 (`gop` trong `src/w3/t2_dinov3.py`). Đầu ra mức tin `data/interim/sat_anh06_p1.parquet` (cột `a06_pcXX_tb`). Chỉ số in ra tính trên phần CV.
174. **Bước 0 (điểm dừng 1, có điều kiện):** (a) chạy lại PCA + gộp trên vector DINOv3 Sentinel-2 đã lưu, khớp `data/interim/sat_dinov3_p1.parquet` (lệch ≤ 1e-9); (b) với 5 điểm rút seed 42: tâm ô chứa điểm cách điểm ≤ nửa đường chéo ô (khoảng 104 m) và đủ 9 file quanh điểm; (c) nhúng 64 ô, báo thời gian mỗi ảnh, ước tổng cho 7.869 ô. **Đi tiếp không chờ người dùng nếu (a), (b) khớp và ước tổng ≤ 3 giờ;** ngược lại dừng báo.
175. **Trích chống gián đoạn:** thứ tự ô cố định = 7.869 ô xếp theo (x, y); ghi khối 256 ô vào `cache/w3/t9_parts/`; chạy lại bỏ qua khối đã có; tiến trình độc lập; nhật ký `results/w3/log_t9_trich.txt`.
176. **Điểm dừng 2 (tự động):** đi tiếp sang E1, E2 không chờ người dùng nếu các kiểm tự động đạt: đủ 7.869 ô, không trùng, không thiếu, mọi giá trị hữu hạn; vector điểm đủ 6.357; bước gộp chạy được. Vẫn vẽ hai hình kiểm vector: tương quan hạng 8 thành phần đầu với 19 chỉ số phổ (`figures/fig_w3_t9_tuong_quan.png`, không chứa ảnh); láng giềng gần nhất (chứa ô ảnh, **chỉ lưu cục bộ** `cache/w3/t9_lang_gieng.png`). Có gì bất thường thì dừng báo.
177. **Hai phép mô tả,** cùng nền v4, `PARAMS_V4`, s42, seed 42, một bộ lấy mẫu lại chung với T1 và T2 (kiểm M1 tính lại khớp T1): E1 = (v4 + 32 PCA ảnh 0,6 m) − v4; E2 = (v4 + 32 PCA ảnh 0,6 m) − (v4 + 32 PCA DINOv3 Sentinel-2) (lượt `w3_t2_v4_dv3`). Đọc: E1 như D1 ("có đóng góp riêng" / "không phân biệt được với 0" / "làm kém"); E2: KTC trên 0 → "ảnh 0,6 m hơn Sentinel-2", dưới 0 → "kém", chứa 0 → "không phân biệt được". Báo kèm ΔR² theo tỉ lệ của 0,036 và tỉ lệ phương sai PCA giữ lại (cạnh 80,5% của DINOv3 Sentinel-2). Bậc `w3_t9_v4_a06`.
178. **Vào mô hình cuối, có điều kiện như T2:** CHỈ khi KTC của E1 nằm trên 0, chạy (v6 + 32 PCA ảnh 0,6 m) − v6, tham số v6_thu_24, luật 7.2 (a) và (c) (ΔR² ≥ 0,005). Bậc `w3_t9_v6_a06`.
179. **Số phép thử T9:** 2 (mô tả), cộng tối đa 1 (so theo cặp). Tuần 3: từ 10 lên 12, nhiều nhất 13.
180. **Giới hạn ghi trước:** ảnh không có ngày chụp; ảnh JPEG nén; mọi đặc trưng chỉ gắn ở cấp đơn vị nên chịu trần khoảng 0,036 R²; 11 ô trắng hoặc gần như một màu giữ nguyên, báo số điểm bị ảnh hưởng; PCA khớp trên mọi điểm kể cả tập kiểm tra cuối (tiền lệ). **E2 khác Sentinel-2 ở cả độ phân giải (0,6 m so với 10 m) lẫn cỡ vùng (khoảng 440 m so với 2,24 km), nên E2 không tách riêng được tác động của độ phân giải; câu báo cáo phải nêu cả hai khác biệt.**
181. **Điểm dừng 3:** sau E1, E2 (và phép ở điểm 178 nếu chạy); cập nhật sổ, bảng tổng, results_summary.

**T10. Chỉ số trên giá/m² không log** (góp ý mentor buổi báo cáo tuần 2). Làm sau khi T9 xong.
182. Chỉ số phụ để báo cáo, như PROTOCOL 7.4: không thay R² thang log, không dùng để giữ/bỏ thành phần nào, **không tính vào số phép thử**.
183. **Không học lại mô hình:** tính từ OOF đã lưu; giá/m² dự đoán = exp(OOF), so với giá/m² thật (triệu đồng/m²). Không hiệu chỉnh độ lệch khi lấy mũ. Giới hạn: exp(dự đoán log) gần với trung vị, nên RMSE thang gốc hơi bất lợi.
184. **Chỉ số:** MAE, MdAE (sai số tuyệt đối trung vị), RMSE, R² thang gốc, MdAPE. KTC 95% bootstrap 1.000 lần theo nhóm đơn vị, seed 42. Báo chung và riêng nhà (Nhà + Biệt thự/Nhà liền kề) / đất / Shophouse, kèm n.
185. **Phạm vi:** v0–v6 (s42) và mọi mô hình của các phép so tuần 3 (T1, T2, T3, T6, T9). Kèm ΔMAE theo cặp cho từng bước v0 → v6 và từng phép so tuần 3, cùng một bộ lấy mẫu lại. Chỉ phần CV, cách chia s42. Thiếu file OOF nào thì dừng báo, không chạy lại mô hình để bù.
186. **Đầu ra:** `results/w3/t10_thang_goc.csv`, ghi bảng vào `results_summary.md`.

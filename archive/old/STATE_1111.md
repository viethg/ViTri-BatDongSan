# Trạng thái dự án sau báo cáo tuần 1 (bàn giao)

> **Mục 0 (thêm 16/11/2026). Tài liệu này dừng ở trạng thái trước PROTOCOL.** Công việc sau báo cáo tuần 2 (13/11 → 16/11/2026, "thế hệ 2") được bàn giao ở **`docs/w2/gen2/README_gen2.md`**; bản đồ file ở `docs/w2/gen2/BAN_DO_FILE.md`; hướng dẫn làm tiếp ở `docs/w2/gen2/KHOI_DONG_LAI.md`. **Đóng băng từ 16/11/2026**, tag git `dong_bang_gen2_20261116`.

Viết ngày 11/11/2026, chỉ đọc file, không chạy lại gì. Người đọc được giả định đã nắm `archive/trung_lap/VSF_08-11-2026-Week01_LeVietHoang_v2.docx`.

**Nguồn của mọi thông tin dưới đây:**
- `results_summary.md` (mục A–S của phần "Tuần 2"), `decision_log.md`, `PROGRESS.md`.
- `docs/w2/README_pipeline.md`, `docs/w2/README_location.md`.
- Các file kết quả trong `results/w2/`, phần đầu chú thích và lệnh đọc/ghi của từng script.
- Thời gian sửa đổi của file (mtime).

Chỗ nào ghi "chưa rõ" là không kiểm chứng được từ file.

**Quy ước trạng thái:**
- **Đã kiểm chứng:** có test, có assert, khớp chéo với số khác, hoặc đã đọc ví dụ.
- **Chạy thử:** đã chạy nhưng thiếu đối chứng quan trọng (ví dụ chưa có nhãn người, mẫu nhỏ).
- **Số cũ cần chạy lại:** đầu vào đã đổi sau lần chạy.
- **Bỏ dở / chờ:** chưa xong hoặc đang chờ quyết định.

**Mốc "sửa mặt tiền":** `data/interim/tab_features.parquet` được tạo lại lúc 10/11/2026 14:11. Mọi kết quả mô hình có mtime trước mốc này dùng bảng đặc trưng cũ (bản sao lưu: `archive/backup_truoc_sua_ngay/tab_features_truoc_sua_dau_phay.parquet`).

**Lưu ý về báo cáo tuần 1 v2:** file `.docx` có mtime 10/11 17:38 và đã chứa một số kết quả làm ở tuần 2. Cụ thể:
- Diện tích sàn: 136 tin, 0,6%.
- Bảng 1 (mặt tiền/√diện tích).
- Hình tương quan gộp.
- Độ rộng đường theo nhóm.
- Tỉ lệ 2,2% tin trên 8 phòng ngủ.

Những mục này được đánh dấu "(đã có trong báo cáo v2)" ở bảng dưới. Phần còn lại người đọc báo cáo chưa biết.

---

## 1. Việc đã làm sau báo cáo tuần 1, theo thứ tự thời gian

### 08/11/2026, đợt 1: gỡ vướng ranh giới phường, gắn vị trí

| # | Việc, mục đích | File / script | Kết quả số chính | Trạng thái |
|---|---|---|---|---|
| 1 | Dựng ranh giới 47 phường để cắt đường theo phường (vướng mắc số 1 của báo cáo) | `src/w2/build_wards.py` → `data/interim/wards_danang_56_old.gpkg`, `data/interim/wards_danang_47.gpkg`, `figures/fig_wards47_map.png`; đầu vào: Kontur 2023, `data/reference/ward_crosswalk_2020_to_2025.csv` | 56 phường/xã cũ gộp thành 47; tổng diện tích 985,4 km² (bằng tổng 7 quận/huyện, tỉ lệ 1,0000); chồng lấn 0; 47/47 tên khớp dữ liệu; 50.537/50.537 tin gắn được phường | Đã kiểm chứng về hình học và tên. **Chưa đối chiếu** với nguồn chính thức. Bảng quy đổi lấy từ bài báo, chưa đối chiếu văn bản NQ 1251 |
| 2 | Chuẩn hóa tên đường (29/3, Số 5, dạng Unicode…) | `src/lib/street_norm.py` (thư viện, có test), `src/w2/step_a_e.py` → `data/interim/street_keys.csv`, `data/interim/scope_ids.csv`, `data/labels/label_sample.csv` | Khóa tên đường 1.938 → 1.924; đơn vị 3.967 → 3.962; đơn vị ≥ 10 tin 1.168 → 1.166. Sửa lỗi cắt nhầm họ "Dương", "Phó" | Đã kiểm chứng (PROGRESS ghi 35 test) |
| 3 | Khớp đơn vị với đường OSM, bản đầu | `archive/w2_archive/step_c_d.py` | Exact 93,0% tin, fuzzy 1,5%, không khớp 5,5%; 48/93 đơn vị fuzzy lệch chữ số | **Lỗi thời**, bị thay bởi #4 (mục C, D của `results_summary.md` là số của bản này) |
| 4 | Gắn vị trí từng tin theo quyết định 08/11 (bỏ fuzzy, khớp theo `ref`, giáp ranh < 300 m, đường số trùng tên, gộp đường hai chiều) | `src/w2/step_location.py` → `data/interim/listing_location.parquet`, `data/interim/units_match.csv`, `data/interim/units_geom.gpkg`, `data/interim/unit_points.gpkg`, `data/interim/ward_mismatch.csv`, `figures/fig_anhai_check.png` | Mức đường × phường: **43.067 tin (85,2%)**; mức phường: 7.470 (14,8%). Theo lý do: exact 40.660; lech_xa 4.241; khong_khop 3.225; giap_ranh 2.089; ref 318; so_trung_ten 4. Có 2.463 đơn vị có hình học và **6.349 điểm** lấy mẫu cách nhau 250 m | Đã kiểm chứng: assert, kiểm tay cụm An Hải, điểm nằm trên đường. Thay số 89,93% của tuần 1, vì số cũ không kiểm tra đường có nằm trong phường hay không |
| 5 | Mẫu gán nhãn tay | `data/labels/label_sample.csv` (150 tin: 75 nhà, 75 đất, seed 42), `src/w2/label_tool.html` | `id` nối ngược được về `data/raw/danang_raw.parquet` | **Chờ:** chưa có nhãn người nào |

### 08/11/2026, đợt 2: sửa dữ liệu, đặc trưng, đánh giá

| # | Việc, mục đích | File / script | Kết quả số chính | Trạng thái |
|---|---|---|---|---|
| 6 | Sửa lỗi đọc ngày đăng (196 tin trong `df_scope` mất ngày) | `src/w1/build_nb.py` (`format="ISO8601"`), tạo lại `df_scope.parquet`; bản cũ ở `archive/backup_truoc_sua_ngay/` | Vẫn 50.537 tin; 89 tin được thay bằng bản mới hơn trong nhóm trùng; nhà/đất 22.514/28.023. R² điều chỉnh 0,7727 → 0,7728; phân rã phương sai đổi < 0,01 điểm % | Đã kiểm chứng. Mục R1–R5 ở đầu `results_summary.md` **vẫn giữ số trước khi sửa**; số mới ở mục H |
| 7 | Bóc đặc trưng từ mô tả bằng regex, thay LLM | `src/lib/regex_extract.py` (có test), `src/w2/step_tab_features.py` → `data/interim/tab_features.parquet` | Độ rộng đường của nhà 18,5% → 56,9%, đất 37,9% → 74,8%; số tầng nhà 32,0% → 86,3%; mặt tiền nhà 71,9% → 82,1%. Khớp cột gốc 88,7–93,3%; khớp LLM cũ 88,1–100% (389 tin) | **Chạy thử:** chưa có nhãn người. Đã sửa lại 10/11 (#22) |
| 8 | Khung đánh giá chung: fold cố định 4 kịch bản, mã hóa vị trí trong fold, bootstrap theo đơn vị | `src/lib/eval_lib.py`, `archive/w2_archive/step_folds.py` → `results/w2/folds.parquet` | 4 kịch bản. Fold theo phường dùng `GroupKFold` không xáo trộn, khoảng 10.100 tin mỗi fold | Đã kiểm chứng: assert mỗi đơn vị và mỗi phường nằm gọn trong 1 fold |
| 9 | Mô hình mốc M0–M6 và đóng góp từng nhóm đặc trưng | `archive/w2_archive/step_baseline.py` → `results/w2/results.csv`, `oof_baseline.parquet`, `feature_groups.csv`, `log_baseline.txt` | Xem mục 4. Ở kịch bản đường chưa thấy: M6 = 0,7971 | **Số cũ cần chạy lại** (trước khi sửa mặt tiền) |
| 10 | Đặc trưng OSM | `src/w2/step_osm_download.py` → `data/external/osm/features/*.json`; `src/w2/step_osm_features.py` → `data/interim/osm_features_unit.parquet`, `osm_features_ward.parquet`, `listing_osm_features.parquet` | 52 đặc trưng cho 2.463 đơn vị; 7.470 tin mức phường nhận trung bình phường. Lớp công trình thiếu nhiều (Lê Duẩn 0,02) | Chạy thử. Lớp nước là bản chụp 24/07/2026, các lớp khác 08/11/2026 |
| 11 | Đo phần OSM thêm vào (M7 trực tiếp, M8 hai bước theo phần dư, M9 không có mức giá khu vực) | `archive/w2_archive/step_osm_eval.py` → `results.csv`, `oof_osm.parquet`, `osm_groups.csv`, `osm_importance.csv` | Đường chưa thấy: M7 0,8418; M8 0,8214; M9 0,8395 | **Số cũ cần chạy lại** |
| 12 | Đọc điều khoản Esri | `decision_log.md` (lần 3, mục 1) | Cấm tải về và cấm dùng để huấn luyện mô hình | Quyết định: **không dùng Esri** |
| 13 | Ảnh Sentinel-2 10 m và độ cao | `src/w2/step_s2_composite.py` → `data/external/sentinel2/s2_median_2025.tif`, `data/external/dem/dem_danang.tif`, `figures/fig_s2_composite.png`; `src/w2/step_s2_features.py` → `data/interim/sat/*` | 20 cảnh, 03–09/2025; 23 chỉ số; 2 encoder (ImageNet, SSL4EO) × 2 cửa sổ (1,12 km và 2,24 km), PCA 32 chiều | Đã chạy. Dữ liệu ảnh không phụ thuộc bước sửa mặt tiền |
| 14 | Đo phần ảnh thêm vào | `archive/w2_archive/step_sat_eval.py` → `oof_sat.parquet`, `sat_compare.csv`, `log_sat.txt` | So với M7 (đường chưa thấy): từ −0,0017 đến +0,0005; mọi khoảng tin cậy chứa 0 | **Số cũ cần chạy lại** |
| 15 | Đối chứng tọa độ: OSM giúp vì nội dung hay chỉ vì cho biết vị trí | `archive/w2_archive/step_summary.py` → `summary_table.csv`, `oof_xy.parquet`; `archive/w2_archive/fig_summary.py` → `figures/fig_model_compare.png`, `fig_feature_groups.png` | Đường chưa thấy: mốc + tọa độ 0,8297; mốc + OSM 0,8418 (+0,0121 [+0,0077; +0,0166]) | **Số cũ cần chạy lại** |
| 16 | Kiểm tra dữ liệu còn nợ: tin thuê sót, giá trong mô tả lệch cột giá, nhiều lô, tin dự án | `src/w2/step_data_checks.py` → `results/w2/data_flags.parquet`, `log_checks.txt` | 231 tin có chữ "thuê" trong tiêu đề mà không có từ "bán"; mới đọc 8 tin, cả 8 là tin bán. Bỏ 484 tin nghi ngờ nhất: R² 0,7971 → 0,7989 | Chạy thử. Chỉ gắn cờ, chưa xóa tin nào |
| 17 | Nhãn gợi ý cho 150 tin; kiểm tra regex trên 40 tin mới | `src/w2/step_prelabel.py` → `data/labels/label_sample_prefill.csv`, `results/w2/prelabel_check.csv`; `src/w2/step_regex_holdout.py` → `results/w2/holdout_check.csv` | Trên 40 tin mới: mặt tiền 31/31, độ rộng đường 28/29, số tầng 22/24, phòng ngủ 18/19, phòng vệ sinh 12/13. Nhãn do LLM đọc, **không phải nhãn người** | **Số cũ cần chạy lại:** regex đã sửa ngày 10/11 |

### 09/11/2026

| # | Việc, mục đích | File / script | Kết quả | Trạng thái |
|---|---|---|---|---|
| 18 | Trả lời câu hỏi về hệ hành chính, GADM, VNSDI | `decision_log.md` (lần 4, mục 1–4); sửa dòng tên phường trong quy ước dự án | Dữ liệu dùng hệ NQ 1251 (47 phường, 47 tên ở cả 10 tháng); **GADM chưa tải, chưa thử**; nguyên nhân Overpass trả 0 đa giác chưa chẩn đoán; VNSDI cần trình duyệt, có reCAPTCHA | Đã kiểm chứng phần dữ liệu. GADM và VNSDI: bỏ dở |
| 19 | Đo TP.HCM và Hà Nội bằng đúng 6 bước lọc (chỉ đo, không đổi phạm vi) | `src/w2/do_hcm_hn.py` → `results/w2/do_hcm_hn/` | Còn lại sau lọc: TP.HCM 298.703 tin, Hà Nội 262.410. Đơn vị ≥ 10 tin: 2.983 và 2.394. Tỉ lệ "Nhà": 86,5% và 75,4% (Đà Nẵng 40,2%) | Đã kiểm chứng: chạy Đà Nẵng qua cùng code khớp `results/w1/funnel.csv` ở cả 7 dòng |

### 10/11/2026

| # | Việc, mục đích | File / script | Kết quả | Trạng thái |
|---|---|---|---|---|
| 20 | Độ vững của phần OSM: 5 lần chia fold × cấu hình thường, 3 lần × cấu hình lớn, so theo cặp | `archive/w2_archive/step_osm_robust.py` → `osm_robust.csv`, `osm_robust_delta.csv`, `log_osm_robust.txt` (mtime 10:54) | Mốc + tọa độ → + OSM, đường chưa thấy: +0,0122 (từ +0,0107 đến +0,0131), khoảng tin cậy > 0 ở 5/5 lần. Phường chưa thấy: +0,109, nhưng so với "bảng + tọa độ" chỉ +0,012 (khoảng tin cậy > 0 ở 1/5 lần) | **Số cũ cần chạy lại** (trước khi sửa mặt tiền), nhưng ổn định qua các lần chia |
| 21 | Kiểm tra OSM hiện tại theo hệ hành chính nào (Nominatim, 3 điểm) | `decision_log.md` (lần 4, mục 5) | Trả về "Phường An Hải", "Xã Bà Nà", không có cấp quận, tức hệ sau 07/2025 | Chạy thử (chỉ 3 điểm) |
| 22 | Tương quan diện tích – mặt tiền trên mọi tin có mặt tiền | `results_summary.md` mục P (không có script riêng) | Nhà: Pearson 0,637 → 0,029; đất: 0,849 → 0,402. Dùng **cột gốc chưa làm sạch** (n 16.194 / 22.317) | Đã chạy; đã có số mới hơn ở #26 |
| 23 | Bốn điểm mentor hỏi: C diện tích sàn, B VIF, A Pearson/Spearman, D kiến trúc đặc trưng | `src/w2/step_mentor_checks.py` → `results/w2/mentor_*.csv`, `mentor_C_flags.parquet`, `log_mentor_C.txt`, `log_mentor_BA.txt`, `figures/fig_pearson_spearman_gap.png` (mtime 12:09–12:13) | C: **136 tin nghi (0,60%)**, Shophouse 66 (7,57%). B: VIF cao chỉ ở phòng ngủ (6,20) và phòng tắm (6,97). A: 6 cặp chênh > 0,10, đều ở nhóm nhà. D: danh sách cột chép lặp ở 5 script | Đã chạy **trước khi sửa mặt tiền**. Riêng C1 (chiều sâu = diện tích/mặt tiền) dùng mặt tiền cũ. (C, B4: đã có trong báo cáo v2) |
| 24 | Sửa lỗi mất dấu phẩy thập phân ở cột gốc và lỗi regex đọc "m2" | `src/lib/regex_extract.py` (47 test), `src/w2/step_tab_features.py` → `data/interim/tab_features.parquet` (14:11) | Xem mục 2.6 | Đã kiểm chứng: test, đọc 9 ca. Kết quả mô hình chưa chạy lại |
| 25 | Độ nhạy diện tích sàn: bỏ 136 tin nghi khi học | `archive/w2_archive/step_floorarea_sensitivity.py` → `floorarea_sensitivity.csv`, `log_floorarea_sensitivity.txt` (14:14) | ΔR² +0,0024 [−0,0002; +0,0050]; Shophouse +0,028, khoảng tin cậy rộng | Đã chạy **sau khi sửa mặt tiền**, 3 seed (đã có trong báo cáo v2) |
| 26 | Hình tương quan cho báo cáo | `src/w2/fig_corr_report.py` → `figures/fig5b_corr_house.png`, `fig6b_corr_land.png`, `fig_corr_gap_examples.png` (15:02) | Hệ số góc ln(mặt tiền) theo ln(diện tích): nhà 0,517 [0,508; 0,526], đất 0,689 [0,684; 0,695] | Đã chạy **sau khi sửa mặt tiền** (đã có trong báo cáo v2) |

### 11/11/2026

| # | Việc | Nơi lưu | Kết quả | Trạng thái |
|---|---|---|---|---|
| 27 | Pearson và Spearman giữa ln(diện tích) và ln(mặt tiền/√diện tích) | Chỉ in ra trong hội thoại; script tạm ngoài dự án; **chưa ghi vào `results_summary.md`** | Nhà n = 16.186: Pearson 0,03, Spearman −0,09. Đất n = 22.308: 0,41 và 0,38 | Sau khi sửa mặt tiền (là Bảng 1 của báo cáo v2) |
| 28 | Đề xuất kế hoạch end-to-end (v0 → v6) và 3 câu hỏi cần chốt | Chỉ có trong hội thoại, **chưa ghi file**; nội dung chính chép ở mục 5 | — | Chờ quyết định |

---

## 2. Quyết định đã thay đổi so với báo cáo tuần 1

1. **Hệ tên phường.** Báo cáo mục 4 viết "dữ liệu dùng tên phường cũ". Thực tế dữ liệu dùng hệ **NQ 1251 (hiệu lực 01/01/2025, 47 phường/xã)**, tức sau đợt sắp xếp 01/2025 và trước đợt hai cấp 01/07/2025. Cả 10 tháng dữ liệu đều có đúng 47 tên, không có tên cũ, không có đơn vị của Quảng Nam. Nguồn: `decision_log.md` lần 4 mục 1; `results_summary.md` mục A. Đã sửa quy ước dự án; báo cáo `.docx` chưa sửa.

2. **Ranh giới phường.** Báo cáo đề xuất sửa truy vấn Overpass hoặc thử GADM. Thực tế đã làm khác:
   - Dùng **Kontur Boundaries Vietnam 28/06/2023** (dựng từ OSM, tải từ HDX), gồm 56 phường/xã cũ, rồi gộp thành 47 theo `data/reference/ward_crosswalk_2020_to_2025.csv`.
   - Lý do: file HDX 2020 không còn; bộ HDX hiện tại chỉ đến cấp tỉnh.
   - **GADM chưa tải. Nguyên nhân Overpass trả 0 đa giác chưa được chẩn đoán.**
   - OSM hiện tại theo hệ sau 07/2025 (#21), nên ranh giới lấy từ OSM hôm nay sẽ không khớp tên phường trong tin; Kontur 2023 thì khớp.
   - Hai điều chỉnh một phần ranh giới (Hòa Minh → Thanh Khê Tây; Thuận Phước → Thanh Bình) không thể hiện được.

3. **Tỉ lệ khớp tên đường.** Số 89,93% của báo cáo được thay bằng **85,2% tin ở mức đường × phường**:
   - Bỏ khớp fuzzy, vì 48/93 đơn vị fuzzy lệch chữ số.
   - Bắt buộc đoạn đường OSM nằm trong phường (nới 30 m), hoặc cách phường dưới 300 m (giáp ranh).
   - Thêm khớp theo số hiệu `ref` (ĐT, QL).
   - Đường cách phường từ 300 m trở lên chỉ giữ ở mức phường.

   Nguồn: `decision_log.md` (08/11, lần 1 và 2).

4. **Đơn vị.** Sau chuẩn hóa tên đường còn 3.962 đơn vị (báo cáo: 3.967) và 1.924 khóa tên đường (báo cáo: 1.938).

5. **Tọa độ đơn vị (báo cáo chưa có khái niệm này).** Tin đăng không có tọa độ. Tọa độ được tính trong `archive/w2_archive/step_summary.py` (và tính lặp lại trong `step_osm_robust.py`):
   - Tin ở mức đường × phường: trung bình (hệ UTM 49N) các điểm lấy mẫu của đơn vị trong `data/interim/unit_points.gpkg`. Các điểm này cách nhau 250 m dọc đoạn đường OSM đã khớp.
   - Tin ở mức phường (14,8%): tâm có trọng số của các đơn vị trong phường, trọng số là số tin.

   Vì vậy tọa độ cũng là thông tin lấy từ OSM.

6. **Regex thay LLM.**
   - Lý do: người dùng chưa muốn chọn hướng tốn tiền (`decision_log.md` lần 3 mục 3); regex đạt độ phủ gần bằng LLM cũ trên 389 tin chung (`results_summary.md` mục I).
   - Việc "chạy thử LLM 200 tin để đo chi phí" trong kế hoạch tuần 1 **không làm**.
   - LLM chỉ xét lại nếu nhãn người cho thấy regex kém rõ rệt.

7. **Sửa 21 tin mặt tiền / độ rộng đường (10/11).**
   - Cột gốc `frontage_width` của bộ HF có giá trị mất dấu phẩy thập phân, ví dụ tin r147549 ghi 71 trong khi mô tả là "Mặt tiền dài 7,1 m".
   - **Quy tắc mới:** nếu giá trị gốc ≈ 10 × giá trị regex (lệch ±2%) **và** có bằng chứng (số regex có phần lẻ, hoặc mặt tiền gốc làm chiều sâu lô < 6 m) thì dùng giá trị regex.
   - Bản quy tắc đầu không có điều kiện bằng chứng đã sửa nhầm 3/9 tin, nên đã siết lại.
   - Cùng lúc sửa lỗi regex: chữ số "2" trong "m2" bị đọc thành cạnh lô ("400m2 20x20" ra 2 m).
   - **Tin bị ảnh hưởng:**
     - Cột gốc: 5 tin mặt tiền (55→5,5; 50→5; 63→6,3; 58→5,8; 71→7,1) và 1 tin độ rộng đường (35→3,5).
     - Giá trị regex mặt tiền đổi ở 106 tin.
     - **Mặt tiền hợp nhất mà mô hình dùng đổi ở 20 tin** (15 do lỗi "m2", 5 do mất dấu phẩy); độ rộng đường hợp nhất đổi ở 1 tin.

   Nguồn: `results_summary.md` mục R; `decision_log.md` (10/11).

8. **Nguồn ảnh vệ tinh.** Không dùng Esri, vì điều khoản cấm tải về và cấm huấn luyện mô hình. Chuyển sang Sentinel-2 L2A 10 m (AWS Open Data). Ảnh thô hơn nhiều so với ảnh khoảng 0,3 m của paper, nên cửa sổ là 1,12 km và 2,24 km thay vì khoảng 150 m.

9. **Hai bước theo phần dư (như paper).** Báo cáo dự định "giữ cách làm hai bước". Kết quả đo: hai bước kém hơn đưa OSM thẳng vào mô hình (đường chưa thấy 0,8214 so với 0,8418; phường chưa thấy 0,4368 so với 0,7776). **Đề xuất** đưa trực tiếp vào mô hình nhưng vẫn báo cả hai để so với paper. Đề xuất này **chưa được người dùng/mentor xác nhận** (`decision_log.md` lần 3 mục 8b).

10. **Định nghĩa baseline.** Báo cáo mục 3.3 viết "baseline phải gồm giá trung bình khu vực". Đề xuất mới là mốc so sánh gồm **cả tọa độ đơn vị**, vì chỉ riêng tọa độ đã giải thích phần lớn mức tăng của OSM. **Chưa xác nhận** (`decision_log.md` lần 3 mục 8a).

11. **Diện tích sàn.**
    - Báo cáo v2 viết "giữ lại các tin này kèm cờ đánh dấu" như một việc đã quyết.
    - `decision_log.md` (10/11 mục 2) ghi đây là **đề xuất, chờ người dùng/mentor chọn**.
    - Trong code, cờ `nghi_manh` chỉ có ở `results/w2/mentor_C_flags.parquet`; **chưa có trong danh sách đặc trưng của mô hình**.

12. **Danh sách đặc trưng: báo cáo (mục 3.4.3) khác code hiện tại.** Đặc trưng mô hình nền đang dùng, theo `TAB` trong `step_summary.py` và `step_osm_robust.py`: `ln_area`, `la_dat`, `mt_tren_can_dt`, `ln_road`, `floor_count`, `bedroom_count`, `bathroom_count`, 13 cờ `co_*`, `loai`, `huong`, `thang_idx`. Các chỗ khác:
    - **Mặt tiền:** báo cáo ghi dạng log(mặt tiền/√diện tích); code dùng tỉ lệ **không log** (`mt_tren_can_dt = frontage_width / exp(ln_area/2)`).
    - **Độ rộng đường:** báo cáo ghi chia nhóm kèm nhóm "thiếu"; code dùng `ln_road` liên tục, để trống khi thiếu (LightGBM tự xử lý giá trị trống). Các cột `*_thieu` có trong `tab_features.parquet` nhưng **không nằm trong `TAB`**.
    - **Phòng ngủ, phòng tắm:** báo cáo ghi giữ tối đa một trong hai; code giữ cả hai.
    - **Lô góc, nhà cấp 4:** báo cáo ghi chờ nhãn tay; code đã dùng cờ regex `co_lo_goc`, `co_cap4`. Cờ `co_so` ("sổ đỏ/sổ hồng…") cũng đã có.
    - **Hướng nhà:** báo cáo ghi chưa xét; code đã có `huong`.

13. **Không xóa tin nghi ngờ khỏi `df_scope`.** Chỉ gắn cờ (`results/w2/data_flags.parquet`, `mentor_C_flags.parquet`) (`decision_log.md` lần 3 mục 7).

14. **Fold theo phường không xáo trộn.** Bản có xáo trộn cho các fold lệch cỡ (từ 2.854 đến 13.542 tin) (`decision_log.md` lần 3 mục 6).

---

## 3. Bản đồ file

### 3.1 Luồng chính (mũi tên = "là đầu vào của")

```
bộ HF (cache) ─ src/w1/build_nb.py → src/w1/R2_phieu_du_lieu.ipynb ─→ data/raw/danang_raw.parquet, df_scope.parquet, data/processed/df_scope_nodedup.parquet, results/w1/funnel.csv, fig1/fig3/fig_monthly
df_scope ─ src/w1/build_nb2.py → src/w1/R1_R3_phuong_sai.ipynb ─→ fig2, fig4, results/w1/r1_r3_results.json
df_scope + danang_raw + data/interim/checkpoint_extracted_features.csv ─ src/w1/build_nb3.py → src/w1/R4_R5_dac_trung.ipynb ─→ fig5, fig6, fig_llm_coverage, results/w1/r5_results.json

Kontur + ward_crosswalk + df_scope ─ build_wards.py ─→ wards_danang_56_old.gpkg, wards_danang_47.gpkg
df_scope + danang_raw ─ step_a_e.py (dùng street_norm.py) ─→ street_keys.csv, scope_ids.csv, label_sample.csv
df_scope + scope_ids + wards_* + osm_named/ref_only_highways ─ step_location.py ─→ listing_location.parquet, units_geom.gpkg, unit_points.gpkg, units_match.csv, ward_mismatch.csv

df_scope + scope_ids (+ checkpoint để đối chiếu) ─ step_tab_features.py (dùng regex_extract.py) ─→ tab_features.parquet
df_scope + tab_features + listing_location ─ eval_lib.load_base ─→ (mọi script đánh giá)
load_base ─ step_folds.py ─→ eval/folds.parquet

step_osm_download.py ─→ data/external/osm/features/*.json
features/*.json + unit_points + units_geom + wards_47 + listing_location ─ step_osm_features.py ─→ listing_osm_features.parquet (+ osm_features_unit/ward)
unit_points + wards_47 ─ step_s2_composite.py ─→ s2_median_2025.tif, dem_danang.tif
tif + unit_points + units_geom + listing_location ─ step_s2_features.py ─→ data/interim/sat/listing_sat_*.parquet

load_base + folds ─ step_baseline.py ─→ eval/results.csv (M0–M6), oof_baseline.parquet, feature_groups.csv
+ oof_baseline + listing_osm_features ─ step_osm_eval.py ─→ results.csv (M7–M9), oof_osm.parquet, osm_groups.csv
+ oof_osm + data/interim/sat/* ─ step_sat_eval.py ─→ sat_compare.csv, oof_sat.parquet
+ oof_* + unit_points + units_geom ─ step_summary.py ─→ summary_table.csv, oof_xy.parquet ─ fig_summary.py ─→ fig_model_compare, fig_feature_groups
```

### 3.2 Từng script

| Script | Đầu vào chính | Đầu ra | Tình trạng |
|---|---|---|---|
| `src/w1/build_nb.py`, `src/w1/build_nb2.py`, `src/w1/build_nb3.py` | bộ HF; `df_scope`; checkpoint LLM | 3 notebook R1–R5 (phải chạy notebook mới ra file) | Dùng được. Số R1–R5 trong `results_summary.md` là số trước khi sửa ngày (xem mục H) |
| `src/w2/build_wards.py` | Kontur, bảng quy đổi, `df_scope` | `wards_danang_*.gpkg`, `fig_wards47_map.png` | Dùng được |
| `src/lib/street_norm.py` | — (thư viện) | — | Dùng được, có test |
| `src/w2/step_a_e.py` | `danang_raw`, `df_scope` | `street_keys.csv`, `scope_ids.csv`, `label_sample.csv` (không ghi đè nếu đã có) | Dùng được |
| `archive/w2_archive/step_c_d.py` | `df_scope`, `wards_47`, đường OSM | `units_match.csv`, `units_geom.gpkg`, `osm_named_highways_danang.gpkg` | **Lỗi thời. Không chạy:** sẽ ghi đè `units_geom.gpkg` và `units_match.csv` của `step_location.py` |
| `src/w2/step_location.py` | như trên + `scope_ids`, đường chỉ có `ref` | `listing_location.parquet`, `units_geom.gpkg`, `unit_points.gpkg`, `units_match.csv`, `ward_mismatch.csv`, `fig_anhai_check.png` | Dùng được |
| `src/lib/regex_extract.py` | — (thư viện) | — | Dùng được (bản 10/11, 47 test) |
| `src/w2/step_tab_features.py` | `df_scope`, `scope_ids`, checkpoint | `tab_features.parquet` | Dùng được (bản 10/11) |
| `src/lib/eval_lib.py` | `df_scope`, `tab_features`, `listing_location`, `folds` | — (thư viện: `load_base`, `LocationEncoder`, `bootstrap_r2`…) | Dùng được |
| `archive/w2_archive/step_folds.py` | `load_base` | `eval/folds.parquet` | Dùng được. **Chạy lại sẽ tạo fold mới** và làm số cũ không so được |
| `archive/w2_archive/step_baseline.py` | `load_base`, `folds` | `results.csv` (M0–M6), `oof_baseline`, `feature_groups.csv` | Code dùng được; **kết quả cũ** |
| `src/w2/step_osm_download.py` | Overpass | `data/external/osm/features/*.json` (file đã có thì bỏ qua) | Dùng được. Khi thử truy vấn Overpass ngày 10/11, máy chủ báo lỗi 502 (`decision_log.md` lần 4 mục 5) |
| `src/w2/step_osm_features.py` | OSM, `unit_points`, `units_geom`, `wards_47`, `listing_location` | `listing_osm_features.parquet` … | Dùng được; kết quả không phụ thuộc bước sửa mặt tiền |
| `archive/w2_archive/step_osm_eval.py` | `oof_baseline`, `listing_osm_features` | `results.csv` (M7–M9), `oof_osm`, `osm_groups`, `osm_importance` | Code dùng được; **kết quả cũ** |
| `src/w2/step_s2_composite.py`, `src/w2/step_s2_features.py` | AWS Open Data; `unit_points`… | ảnh tif, `data/interim/sat/*` | Dùng được; kết quả không phụ thuộc bước sửa mặt tiền |
| `archive/w2_archive/step_sat_eval.py` | `oof_baseline`, `oof_osm`, `data/interim/sat/*` | `sat_compare.csv`, `oof_sat` | **Kết quả cũ** |
| `archive/w2_archive/step_summary.py`, `archive/w2_archive/fig_summary.py` | `oof_*`, `unit_points`, `units_geom` | `summary_table.csv`, `oof_xy`, 2 hình | **Kết quả cũ** |
| `src/w2/step_data_checks.py` | `df_scope`, `scope_ids`, `oof_baseline` | `data_flags.parquet` | Cờ không phụ thuộc mặt tiền; phần so với sai số mô hình dùng `oof_baseline` cũ |
| `src/w2/step_prelabel.py`, `src/w2/step_regex_holdout.py` | `label_sample`, `tab_features` / `holdout_sample` | `label_sample_prefill.csv`, `prelabel_check.csv`, `holdout_check.csv` | **Kết quả cũ** (regex cũ, chạy 08/11) |
| `src/w2/do_hcm_hn.py` | bộ HF (cache) | `results/w2/do_hcm_hn/*` | Dùng được, độc lập với phần còn lại |
| `archive/w2_archive/step_osm_robust.py` | `load_base`, OSM, `unit_points`, `units_geom` | `osm_robust*.csv`, log | **Kết quả cũ** (10:54, trước khi sửa) |
| `src/w2/step_mentor_checks.py` | `df_scope`, `load_base` | `mentor_*`, `fig_pearson_spearman_gap.png` | **Kết quả cũ** (12:09–12:13). Riêng cờ `nghi_manh` không dùng mặt tiền |
| `archive/w2_archive/step_floorarea_sensitivity.py` | `load_base`, `folds`, `mentor_C_flags` | `floorarea_sensitivity.csv` | Mới (sau khi sửa) |
| `src/w2/fig_corr_report.py` | `df_scope`, `tab_features`, bản sao lưu `tab_features` cũ | `fig5b`, `fig6b`, `fig_corr_gap_examples` | Mới (sau khi sửa). **Cần bản sao lưu** trong `archive/backup_truoc_sua_ngay/` để chạy được |

### 3.3 File khác
- **Tài liệu chuẩn bị từ LLM, không phải kết quả:** `docs/w2/README_tai_nguyen_W2_0811.md`, `docs/w2/A_ranh_gioi_phuong.md`, `docs/w2/B_nguon_anh_ve_tinh.md`. Đề xuất Esri trong file B đã bị bác.
- **`archive/backup_truoc_sua_ngay/`:** bản trước khi sửa ngày (`df_scope`, notebook, hình…) và `tab_features_truoc_sua_dau_phay.parquet`. `fig_corr_report.py` cần file này.
- **`figures/resolver.png`:** của tuần 1, đã bị thay bởi kết quả của `step_location.py`.
- **`old/`:** notebook cũ, không đáng tin, chưa đọc (`archive/old/Untitled4.ipynb`).
- **Python dùng cho dự án:** `C:\Users\ADMIN\miniconda3\python.exe`. Python 3.11 của hệ thống thiếu pyarrow nên không đọc được parquet.
- **Thư mục không phải git repo.** Không có lịch sử phiên bản, chỉ dựa vào mtime và thư mục sao lưu.

---

## 4. Các con số đang có

Trừ khi ghi khác, mọi dòng dùng chung các điều kiện sau:
- **Dữ liệu:** `df_scope.parquet` sau khi sửa ngày, 50.537 tin.
- **Mô hình:** LightGBM 400 cây, `random_state = 42`, một seed, chưa tinh chỉnh tham số.
- **Fold:** `results/w2/folds.parquet` (một lần chia).
- **Mức giá khu vực:** tính trong fold.
- **Khoảng tin cậy 95%:** bootstrap 1.000 lần, lấy mẫu lại theo `unit_cv` (tên đường | phường). Ở `step_osm_eval.py` và `step_osm_robust.py`, kịch bản phường chưa thấy lấy mẫu lại theo phường.

Kịch bản "tin tương lai" kiểm tra trên n = 13.497 tin; ba kịch bản còn lại kiểm tra trên toàn bộ 50.537 tin (mỗi tin được dự đoán khi nằm ở fold kiểm tra).

### 4.1 Mô hình (trước khi sửa mặt tiền; `results/w2/results.csv`, `results/w2/summary_table.csv`)
M0–M3 là hồi quy tuyến tính (ln diện tích × loại hình, cộng mức giá vị trí với hệ số cố định bằng 1). Từ M4 trở đi là LightGBM. "Mốc" = M6.

| Mô hình | R² ngẫu nhiên | R² đường chưa thấy [KTC 95%] | R² phường chưa thấy | R² tin tương lai | MdAPE % (NN / đường / phường / tương lai) |
|---|---:|---|---:|---:|---|
| M0 Diện tích + loại hình | 0,0808 | 0,0717 [0,0550; 0,0851] | 0,0375 | 0,0372 | 40,03 / 40,38 / 41,38 / 37,87 |
| M1 + mức giá quận | 0,4279 | 0,4191 | 0,2313 | 0,4127 | 31,67 / 31,94 / 36,74 / 30,85 |
| M2 + mức giá phường | 0,6016 | 0,5862 | 0,2313 | 0,5893 | 25,30 / 25,78 / 36,74 / 25,02 |
| M3 + mức giá đơn vị | 0,7350 | 0,5862 [0,5491; 0,6179] | 0,2313 | 0,7024 | 18,48 / 25,78 / 36,74 / 21,06 |
| M4 Đặc trưng bảng, không vị trí | 0,5322 | 0,4999 [0,4804; 0,5172] | 0,4425 | 0,5109 | 24,96 / 26,09 / 28,25 / 25,01 |
| M5 Cột gốc + mức giá khu vực | 0,8355 | 0,7193 | 0,0859 | 0,8234 | 13,32 / 19,77 / 35,24 / 14,35 |
| **M6 Mốc: gốc + regex + mức giá khu vực** | 0,8778 | **0,7971** [0,7781; 0,8125] | 0,2593 [−0,2205; 0,6447] | 0,8692 | 11,57 / 16,19 / 31,52 / 12,16 |
| Bảng + tọa độ (không mức giá khu vực) | 0,8652 | 0,8310 [0,8162; 0,8442] | 0,7826 | 0,8586 | 12,29 / 13,81 / 17,01 / 12,79 |
| Mốc + tọa độ | 0,8837 | 0,8297 [0,8141; 0,8432] | 0,7067 | 0,8744 | 11,20 / 14,00 / 21,15 / 11,92 |
| Mốc + ảnh Sentinel-2 (SSL4EO, 2,24 km) | 0,8880 | 0,8322 [0,8150; 0,8464] | 0,7342 | 0,8775 | 10,83 / 13,85 / 19,32 / 11,58 |
| M7 Mốc + OSM | 0,8889 | 0,8418 [0,8269; 0,8546] | 0,7776 | 0,8784 | 10,73 / 13,14 / 16,44 / 11,66 |
| Mốc + OSM + tọa độ | 0,8892 | 0,8419 | 0,7823 | 0,8778 | 10,74 / 13,27 / 16,26 / 11,73 |
| Mốc + OSM + ảnh Sentinel-2 | 0,8899 | 0,8415 | 0,7713 | 0,8784 | 10,63 / 13,19 / 16,49 / 11,54 |
| M8 M6 rồi OSM theo phần dư (hai bước) | 0,8813 | 0,8214 | 0,4368 | 0,8710 | 11,27 / 14,66 / 32,24 / 12,14 |
| M9 Bảng + OSM, không mức giá khu vực | 0,8801 | 0,8395 | 0,7656 | 0,8714 | 11,30 / 13,30 / 16,81 / 11,95 |

**ΔR² so với "Mốc + tọa độ", đường chưa thấy** (`summary_table.csv`):

| Thêm vào | ΔR² [KTC 95%] |
|---|---|
| Bảng + tọa độ (bỏ mức giá khu vực) | +0,0014 [−0,0016; +0,0044] |
| Ảnh Sentinel-2 | +0,0024 [−0,0034; +0,0071] |
| OSM | +0,0121 [+0,0077; +0,0166] |
| OSM + ảnh | +0,0118 [+0,0062; +0,0170] |

**Đối chiếu sau khi sửa mặt tiền:** chỉ có M6 ở kịch bản đường chưa thấy, seed 42, được chạy lại gián tiếp (cột "giữ, mọi tin" trong `floorarea_sensitivity.csv`). R² **0,7976**, so với 0,7971 trước khi sửa. Các dòng khác chưa chạy lại.

### 4.2 Đóng góp nhóm đặc trưng (trước khi sửa mặt tiền)
**Bỏ một nhóm khỏi M6** (`feature_groups.csv`; ΔR² âm = mất độ chính xác):

| Nhóm bỏ đi | Đường chưa thấy | Ngẫu nhiên |
|---|---|---|
| Các cờ từ mô tả | −0,0310 [−0,0354; −0,0270] | −0,0182 |
| Độ rộng đường | −0,0274 [−0,0322; −0,0232] | −0,0118 |
| Tháng đăng | −0,0182 [−0,0207; −0,0160] | −0,0188 |
| Số tầng | −0,0140 [−0,0166; −0,0117] | −0,0074 |
| Mặt tiền | −0,0072 [−0,0092; −0,0053] | −0,0027 |
| Phòng ngủ + phòng vệ sinh | −0,0019 [−0,0030; −0,0010] | −0,0002 |
| Chỉ phòng ngủ | −0,0002 [−0,0011; +0,0006] | +0,0002 |
| Chỉ phòng vệ sinh | −0,0006 [−0,0015; +0,0003] | −0,0002 |
| Hướng nhà | −0,0009 [−0,0018; 0,0000] | +0,0005 |

**Thêm một nhóm OSM vào M6, đường chưa thấy** (`osm_groups.csv`):

| Nhóm OSM | ΔR² [KTC 95%] |
|---|---|
| Khoảng cách | +0,0377 [+0,0290; +0,0455] |
| Tiện ích | +0,0328 [+0,0239; +0,0412] |
| Công trình | +0,0179 [+0,0110; +0,0244] |
| Sử dụng đất | +0,0131 [+0,0059; +0,0200] |
| Đường | +0,0051 [−0,0073; +0,0150] |
| Phường | +0,0048 [+0,0024; +0,0073] |

Các nhóm OSM trùng nhau và trùng với thông tin vị trí, nên không cộng các ΔR² này lại.

### 4.3 Ảnh vệ tinh, đường chưa thấy (trước khi sửa mặt tiền; `sat_compare.csv`)

| Biến thể ảnh | M6 + ảnh: R² | M7 + ảnh: hiệu so với M7 [KTC 95%] |
|---|---:|---|
| ImageNet 1,12 km | 0,8215 | −0,0017 [−0,0039; +0,0008] |
| ImageNet 2,24 km | 0,8288 | −0,0015 [−0,0033; +0,0002] |
| Chỉ số (cây xanh, xây dựng, nước, độ cao) | 0,8288 | +0,0003 [−0,0016; +0,0021] |
| SSL4EO 1,12 km | 0,8287 | +0,0005 [−0,0015; +0,0027] |
| SSL4EO 2,24 km | 0,8322 | −0,0003 [−0,0031; +0,0021] |

### 4.4 Độ vững của phần OSM (trước khi sửa mặt tiền; `osm_robust_delta.csv`, `log_osm_robust.txt`)
ΔR² trung bình qua các lần chia fold (nhỏ nhất – lớn nhất), kèm số lần khoảng tin cậy nằm trên 0. Cấu hình thường: 5 lần; cấu hình lớn: 3 lần.

| Cặp so sánh | Đường chưa thấy | Phường chưa thấy | Ngẫu nhiên | Tin tương lai |
|---|---|---|---|---|
| Mốc + tọa độ → + OSM, cấu hình thường | +0,0122 (0,0107–0,0131), 5/5 | +0,1088 (0,0497–0,1619), 4/5 | +0,0059, 5/5 | +0,0034, 5/5 |
| Như trên, cấu hình lớn (1.500 cây, 63 lá) | +0,0117 (0,0105–0,0128), 3/3 | +0,1159, 1/3 | +0,0064, 3/3 | +0,0040, 3/3 |
| Bảng + tọa độ → + OSM | +0,0119, 4/5 | +0,0116 (−0,0113–0,0304), 1/5 | +0,0159, 5/5 | +0,0138, 5/5 |
| Bảng → + OSM (không có tọa độ) | +0,3420, 5/5 | +0,3605, 5/5 | +0,3463, 5/5 | +0,3634, 5/5 |

### 4.5 Độ nhạy diện tích sàn (**sau khi sửa mặt tiền**; `floorarea_sensitivity.csv`)
M6, đường chưa thấy, 3 seed (42, 43, 44). Tập kiểm tra chung là các tin không nghi.

| Nhóm | n kiểm tra | R² giữ (mọi tin) | R² giữ (tin không nghi) | R² khi bỏ tin nghi | ΔR² (seed 42) [KTC] |
|---|---:|---|---|---|---|
| Tất cả | 50.401 | 0,7967–0,7976 | 0,7978–0,7987 | 0,8002–0,8010 | +0,0023 [−0,0002; +0,0050] |
| Nhà | 22.378 | 0,7312–0,7322 | 0,7342–0,7351 | 0,7368–0,7375 | +0,0024 [−0,0009; +0,0057] |
| Shophouse | 806 | 0,3093–0,3168 | 0,3402–0,3472 | 0,3649–0,3862 | +0,0169 [−0,0225; +0,0605] |

### 4.6 Số về dữ liệu, vị trí, đặc trưng (không phải mô hình)

| Số đo | Giá trị | Nguồn | Trước/sau khi sửa |
|---|---|---|---|
| Phễu Đà Nẵng | 185.973 → 185.968 → 155.239 → 144.876 → 100.934 → 98.920 → 50.537 | `results/w1/funnel.csv` | Không liên quan |
| Mức vị trí | Đường × phường 43.067 (85,2%), phường 7.470 (14,8%) | `results_summary.md` mục G | Không liên quan |
| Đơn vị có hình học / điểm lấy mẫu | 2.463 / 6.349 | mục G | Không liên quan |
| Độ phủ gốc → gốc + regex | Xem #7 | mục I | **Trước** (regex cũ) |
| Regex trên 40 tin mới (nhãn LLM) | Xem #17 | `holdout_check.csv` | **Trước** |
| Diện tích sàn nghi mạnh | 136 tin (0,60%); Shophouse 66 (7,57%) | `log_mentor_C.txt` | Không dùng mặt tiền |
| VIF nhà (n = 7.990) | ln diện tích 1,31; mặt tiền/√diện tích 1,00; ln độ rộng đường 1,21; số tầng 1,71; phòng ngủ 6,20; phòng tắm 6,97 | `mentor_B3_vif.csv` | **Trước** |
| Tương quan ln diện tích với ln mặt tiền, rồi với ln(mặt tiền/√diện tích) | Nhà 0,637 → 0,029 (Pearson); đất 0,849 → 0,402. Cột gốc **chưa làm sạch** | mục P | Cột gốc thô |
| Như trên, dữ liệu đã làm sạch và sửa | Nhà n = 16.186: Pearson 0,67 → 0,03; Spearman 0,60 → −0,09. Đất n = 22.308: 0,85 → 0,41; 0,80 → 0,38 | mục S (dòng trước) + #27 (dòng sau) | **Sau** |
| Mặt tiền/√diện tích **không log** với ln diện tích | Nhà 0,02 / −0,09; đất 0,36 / 0,38 | mục S | **Sau** |
| Hệ số góc ln(mặt tiền) theo ln(diện tích) | Nhà 0,517; đất 0,689 | mục S | **Sau** |
| Phòng ngủ – phòng tắm (nhà) | Toàn bộ: n = 13.876, Pearson 0,928, Spearman 0,784. Chỉ tin ≤ 8 phòng ngủ: n = 13.568, 0,802 / 0,768. Tin > 8 phòng ngủ: 2,42% | mục S | **Sau** |
| TP.HCM / Hà Nội | Xem #19 | mục N | Không liên quan |

---

## 5. Cần hiểu gì trước khi chốt 3 câu hỏi của kế hoạch end-to-end

Kế hoạch được đề xuất trong hội thoại ngày 11/11 và **chưa ghi vào file**. Tóm tắt như sau.

**Các phiên bản**, mỗi bản thêm đúng một thứ so với bản trước:

| Phiên bản | Nội dung | Tương ứng số hiện có |
|---|---|---|
| v0 | Mốc sàn | M0 |
| v1 = baseline | Cột gốc + mức giá khu vực + tháng | ≈ M5 |
| v2 | + regex | ≈ M6 |
| v3 | + tọa độ | Mốc + tọa độ |
| v4 | + OSM | Mốc + OSM |
| v5 | + Sentinel-2 | — |
| v6 | Tinh chỉnh tham số; LLM nếu cần | — |

**Ba câu hỏi cần chốt:**
1. Kịch bản đánh giá chính là kịch bản nào (đề xuất: đường chưa thấy).
2. Có tách tập khóa (lockbox), khoảng 15% đơn vị, chỉ dùng một lần ở cuối hay không.
3. Luật giữ hay bỏ một thành phần (đề xuất: ΔR² so theo cặp có khoảng tin cậy 95% nằm hẳn trên 0 ở kịch bản chính).

### Câu 1: kịch bản chính
- **Bốn kịch bản đo bốn thứ khác nhau** (`eval_lib.py`):
  - *Ngẫu nhiên:* đơn vị của tin kiểm tra thường đã có tin khác trong tập học.
  - *Đường chưa thấy:* 5 fold, `GroupKFold` theo `unit_cv` (tên đường | phường, kể cả tin ở mức phường). Phường của tin kiểm tra vẫn có trong tập học.
  - *Phường chưa thấy:* 5 fold theo 47 phường. Quận vẫn có trong tập học.
  - *Tin tương lai:* một lần chia, học trên tin đăng đến 12/2025 (37.040 tin), kiểm tra từ 01/2026 (13.497 tin).
- **Mức giá khu vực hoạt động khác nhau theo kịch bản.** Nhóm chưa thấy nhận mức giá của cấp cha:
  - Ở đường chưa thấy, M3 = M2 (cùng 0,5862), vì đơn vị kiểm tra không có mức giá riêng.
  - Ở phường chưa thấy, M1 = M2 = M3 (0,2313).
  - Ở phường chưa thấy, M6 (0,2593) thấp hơn M4 không có vị trí (0,4425). `results_summary.md` mục K giải thích bằng Ngũ Hành Sơn (hai phường lớn giá rất khác nhau).
- **Độ rộng khoảng tin cậy khác hẳn nhau:**
  - Đường chưa thấy: khoảng ±0,015 quanh R² của M6.
  - Phường chưa thấy: M6 có [−0,22; 0,64], vì chỉ có 47 cụm.
  - Tin tương lai: chỉ một lần chia, không đo được độ dao động giữa các lần chia.
- **Kịch bản ngẫu nhiên có thể bị thổi phồng.** `results_summary.md` ("Điểm đáng ngờ" mục 4) nêu: tin đăng lại gần giống nhau có thể nằm ở hai fold khác nhau.
- **Chưa rõ:** kịch bản nào khớp với cách mô hình sẽ được dùng thực tế. Đây là câu hỏi thuộc về người dùng/mentor, không có trong file.

### Câu 2: tập khóa
- **Hiện không có tập khóa nào.** Mọi kết quả và mọi quyết định đến nay đều dùng `folds.parquet` trên toàn bộ 50.537 tin:
  - chọn bộ đặc trưng;
  - sửa regex theo các ca sai của mẫu 150 tin (mẫu này nằm trong `df_scope`);
  - quyết định bỏ hai bước, bỏ ảnh.
- **Hệ quả:** tách tập khóa từ bây giờ chỉ bảo vệ các quyết định *từ nay trở đi*, không xóa được việc đã nhìn dữ liệu trước đó.
- **Chưa tính:** khoảng 15% đơn vị tương ứng bao nhiêu tin, và tập khóa ảnh hưởng thế nào đến số phường còn lại cho kịch bản phường chưa thấy.
- **Tập khóa theo thời gian:** dữ liệu kết thúc 03/2026, và 01–03/2026 đã được dùng làm tập kiểm tra "tin tương lai". **Chưa rõ** bộ HF có thêm dữ liệu sau 03/2026 hay không.
- **Chạy lại `step_folds.py` sẽ tạo fold mới.** Mọi số trong mục 4 khi đó không còn so được.

### Câu 3: luật giữ hay bỏ
Mức nhiễu đã đo được:
- Đổi seed mô hình (cùng fold): R² của M6 dao động 0,7967–0,7976 qua 3 seed (mục 4.5).
- Đổi cách chia fold: ΔR² của OSM dao động 0,0107–0,0131 qua 5 lần chia (mục 4.4).
- Khoảng tin cậy của ΔR² so theo cặp ở đường chưa thấy thường rộng khoảng ±0,004–0,005 (mục 4.1, 4.2).

Những thành phần đang nằm sát ranh giới của luật đề xuất:
- Chỉ phòng ngủ, chỉ phòng vệ sinh, hướng nhà (khoảng tin cậy chạm hoặc chứa 0).
- Nhóm OSM "đường".
- Ảnh vệ tinh.
- Bỏ tin diện tích sàn.

Cần biết thêm:
- Khi so nhiều thành phần cùng lúc ở mức tin cậy 95%, vài thành phần có thể "qua luật" chỉ do ngẫu nhiên. Hiện chưa có quy định nào về việc này.
- **Chưa rõ:** mức ΔR² nhỏ nhất đáng giữ về mặt thực tế. Đây là quyết định của người dùng/mentor.

### Cũng cần biết
- **Hai đề xuất liên quan đến v1–v4 chưa được xác nhận:** mốc so sánh có gồm tọa độ không; OSM đưa thẳng vào mô hình hay theo hai bước (`decision_log.md` lần 3 mục 8).
- **Danh sách đặc trưng của "v1 = cột gốc":** hiện chỉ có M5. M5 dùng `ln_area`, `la_dat`, mặt tiền/√diện tích (cột gốc), ln độ rộng đường (cột gốc), số tầng/phòng ngủ/phòng tắm (cột gốc), `loai`, `thang_idx`; không có hướng nhà và không có cờ (`step_baseline.py`).
- **Danh sách cột `FLAGS`/`TAB` viết cứng và chép lặp ở 5 script.** Định nghĩa một phiên bản hiện chưa có chỗ nào thống nhất.

---

## 6. Rủi ro và chỗ có thể sai mà chưa kiểm tra

**Kết quả cũ**
1. **Mọi kết quả mô hình ở mục 4.1–4.4 tính trước khi sửa mặt tiền.**
   - Đầu vào đổi ở 20 tin mặt tiền hợp nhất và 1 tin độ rộng đường; M5 còn đổi ở 6 giá trị cột gốc.
   - Mới có một đối chiếu: M6 ở đường chưa thấy, 0,7971 → 0,7976.
2. **Kiểm tra độ chính xác regex dùng regex cũ.** `holdout_check.csv` và `prelabel_check.csv` chưa chạy lại; mục C1 và B của mentor cũng tính trước khi sửa.

**Chưa có kiểm chứng độc lập**
3. **Chưa có nhãn người.** Mọi độ chính xác của regex chỉ so với cột gốc, LLM cũ hoặc nhãn LLM đọc. Mẫu 150 tin đã được dùng để sửa regex nên số khớp trên mẫu đó lạc quan.
4. **Ranh giới phường chưa đối chiếu nguồn chính thức.**
   - Bảng quy đổi 56 → 47 lấy từ bài báo, chưa đối chiếu văn bản NQ 1251.
   - Hai điều chỉnh một phần (Hòa Minh có 3.743 tin) không thể hiện được.
   - Nguyên nhân Overpass trả 0 đa giác ở tuần 1 chưa rõ.
5. **Gắn vị trí:**
   - 4.241 tin `lech_xa` (đường cách phường ≥ 300 m) và 3.225 tin không khớp chỉ có vị trí trung bình phường.
   - Đường dài (lớn nhất 27.604 m) chỉ có một tọa độ trung bình.
   - Đường tên dạng số trùng tên có thể khớp sai kể cả khi exact.
   - Chưa đo sai số tọa độ so với vị trí thật (không có vị trí thật).

**Có thể rò rỉ thông tin giữa tập học và tập kiểm tra**
6. Lọc p1–p99 giá/m² tính trên toàn bộ dữ liệu trước khi chia fold.
7. Tin đăng lại gần giống nhau nhưng không bị khử trùng lặp có thể nằm ở hai fold, nhất là ở kịch bản ngẫu nhiên. Chưa đo.
8. Các quyết định thiết kế (mục 5, câu 2) đã nhìn kết quả trên chính các fold này.

**Dữ liệu**
9. Bộ lọc tin thuê chỉ loại 5 tin. Trong 231 tin nghi mới đọc 8 tin.
10. Có 487 tin giá trong mô tả lệch cột giá trên 20%. Có 4.235 tin nhiều lô và 1.425 tin dự án; mô hình sai nhiều hơn ở hai nhóm này. Chỉ gắn cờ.
11. Diện tích sàn: cờ chỉ bắt được tin có mô tả rõ. Đã thấy 2 báo nhầm trong 20 ví dụ (r51540, r3697).
12. Tin trên 8 phòng ngủ (2,42%) chưa xử lý.
13. 43.942 tin bị loại vì thiếu tên đường/phường chưa được đo khả năng cứu.
14. Giá là giá rao, không phải giá giao dịch.
15. Nhóm trùng mới đọc 20 nhóm (tuần 1), chưa đọc thêm để tìm gộp nhầm.

**OSM và ảnh**
16. Lớp công trình OSM thiếu nhiều, không phản ánh mật độ xây dựng thật.
17. Các lớp OSM chụp ở các ngày khác nhau (lớp nước 24/07/2026, còn lại 08/11/2026).
18. Kết luận "ảnh không thêm được gì" chỉ áp dụng cho Sentinel-2 10 m và cách gộp theo đơn vị.

**Đánh giá**
19. Mô hình một seed, một cấu hình, chưa tinh chỉnh. Hiệu nhỏ hơn khoảng 0,005 không nên diễn giải.
20. Kịch bản phường chưa thấy chỉ có 47 cụm, khoảng tin cậy rất rộng.
21. Kịch bản tin tương lai chỉ có một lần chia.

**Vận hành**
22. **Không có git.** `eval_lib.record()` ghi đè dòng cùng tên mô hình và kịch bản trong `results.csv`, nên chạy lại sẽ mất số cũ mà không để lại dấu vết.
23. `step_c_d.py` lỗi thời nhưng vẫn chạy được và sẽ ghi đè file.
24. `fig_corr_report.py` phụ thuộc file trong `archive/backup_truoc_sua_ngay/`.
25. Danh sách đặc trưng chép lặp ở 5 script, dễ lệch nhau khi sửa.
26. Có hai bản Python. Bản 3.11 của hệ thống không chạy được dự án.

**Tài liệu lệch nhau**
27. Mục R1–R5 ở đầu `results_summary.md` giữ số trước khi sửa ngày.
28. Mục C, D của `results_summary.md` là kết quả của `step_c_d.py` đã lỗi thời.
29. Báo cáo v2 lệch với file ở các điểm:
    - Câu "tên phường cũ".
    - Câu "đang bị chặn ở ranh giới phường" (đã gỡ).
    - 426 tin LLM (sau khi sửa ngày là 428).
    - "Giữ kèm cờ" diện tích sàn (chưa quyết, cờ chưa vào mô hình).
    - Danh sách đặc trưng (mục 2.12).
30. **Chưa rõ:** mẫu 1.000 tin của `data/interim/checkpoint_extracted_features.csv` được chọn thế nào; nội dung `old/` chưa đọc.

# Danh sách chấm tập kiểm tra cuối, tuần 6 (BẢN CUỐI, ĐÃ DUYỆT 25/11/2026)

**Trạng thái:** người dùng duyệt bản cuối ngày 25/11/2026, kèm 3 điều chỉnh: thêm hai số mô tả cho v7 (mục 2.2); MdAPE ghi hai chữ số thập phân; lịch mới (mục 5). Chép vào decision_log điểm 334.
- Nội dung bản 2 đã được duyệt (decision_log điểm 317–319); thêm chỉ số sai số (điểm 327).
- 7a–7c (điểm 324) và 7d (điểm 332) đều không giữ: **không có v8; v7 là mô hình cuối nhà đất.** *(Cập nhật 26/11: 7e được giữ thành v8, gộp khai phá không giữ; v8 là mô hình cuối, xem mục 2.x; số phép thử 87.)* Số phép thử: 43 (từ tuần 3). Người dùng quyết không đếm tuần 2 và thế hệ 2 (điểm 338).
- T0/U0: người dùng chọn phương án (A) (mục 2.1; điểm 331). T0 trùng B1; U0 khác B1 về cách chia, người dùng chấp nhận (điểm 338).
- **KHÔNG mở tập khóa cho tới khi người dùng nói "mở".**

Danh sách này thay decision_log điểm 39 và 89. Lý do từng mục bỏ và thêm ở điểm 317.

## 0. Tóm tắt

| Phân khúc | Mục chấm |
|---|---|
| Nhà đất Đà Nẵng | v1, v3, v6, v7, **v8 (mô hình cuối, thêm 26/11, điểm 356)**; T0, U0 cho v6; **T0, U0 cho v8 (thêm 26/11, điểm 381; phép đo)** |
| Chung cư Đà Nẵng | c3 (bậc cuối), kèm số mô tả khi bỏ tin giá/m² ngoài [15; 400] triệu; **c3_7e: MÔ TẢ — không thay bậc cuối (thêm 26/11, điểm 385)**, kèm cặp c3_7e − c3 |
| TP. HCM nhà đất | h7, **h8s (bậc cuối, thêm 26/11, điểm 363)**, kèm cặp h8s − h7 |
| Hà Nội nhà đất (thêm 26/11, điểm 366–375) | hn_nen, **hn_7e (bậc cuối)**, kèm cặp hn_7e − hn_nen; mở cùng lượt với hai khu vực kia (người dùng, prompt gộp 26/11) |

Mục bỏ so với điểm 39: 5 mô hình hướng A; biến thể B được chọn (U3); "v6 + vị trí vi mô".

## 1. Quy tắc chung

- **Mở một lần**, ở tuần 6, chỉ sau khi người dùng nói "mở". Trước khi chạy: ghi mã commit của script chấm và md5 của ba file tập khóa vào decision_log.
- **Học trên toàn bộ phần CV** của từng tập dữ liệu, đúng cấu hình đã chốt: cột, tham số, seed 42. Không tìm tham số lại, không sửa đặc trưng sau khi mở.
- **Mức giá khu vực**, nếu có, làm như một fold kiểm tra:
  - tin học nhận giá trị ngoài fold trong (5 fold trong, gom theo nhóm đơn vị);
  - tin tập khóa nhận giá trị tính từ toàn bộ phần CV.
- **PCA văn bản** (v7, v8, h7, h8s) chỉ khớp trên vector của phần CV, rồi chiếu vector tập khóa.
- **Điểm Ridge TF-IDF** (v8; thêm 26/11, điểm 356) làm như mức giá khu vực: tin học nhận điểm ngoài 5 fold trong (theo nhóm đơn vị, seed 42); tin tập khóa nhận điểm từ TF-IDF + Ridge (alpha 3) khớp trên toàn phần CV, áp lên văn bản đã che của tập khóa. Từ vựng TF-IDF chỉ học từ phần CV.
- **Văn bản tập khóa:**
  - che bằng đúng luật `src/w4/w4_2b_che.py`;
  - chỉ qua các cổng tự động: (a) chữ số, (b) đơn vị, (c') chuỗi số viết bằng chữ;
  - **không ai đọc tay** văn bản hay tin của tập khóa;
  - nếu một cổng tự động khác 0, dừng và báo **số lượng** cho người dùng, không in văn bản.
- **Chỉ số** (cho mọi mục chấm điểm; KTC 95% bootstrap 1.000 lần, seed 42, theo nhóm của chính tập khóa; đặt cạnh số phần CV ở results_summary mục AC13):
  - R² (thang log), RMSE thang log;
  - thang gốc (triệu đồng/m², P̂ = exp(ŷ), không hiệu chỉnh độ lệch): MAE, MdAE (thêm 25/11, decision_log điểm 327);
  - phần trăm: MdAPE, MdPE (sai số % có dấu trung vị), tỉ lệ tin có sai số tuyệt đối < 10% và < 20% (thêm, điểm 327);
  - MdPE (kèm MdAPE) theo 10 nhóm thập phân vị giá dự đoán, như Hình 4 tuần 3 (thêm, điểm 327);
  - các cặp (v7 − v6 …): hiệu từng chỉ số, KTC theo cặp.
- **Phép so trên tập khóa là mô tả, không là phép thử.** Mọi quyết định giữ/bỏ đã chốt trên phần CV; kết quả tập khóa không đổi mô hình cuối.
- **Không xem** dự đoán hay sai số của từng tin tập khóa; chỉ in số tổng hợp và khoảng tin cậy.
- **Dự đoán từng tin tập khóa chỉ giữ trong bộ nhớ, không ghi ra file nào** (#6a, rà soát độc lập; điểm 336). Bảng theo 10 nhóm giá dự đoán chỉ ghi ranh giới thập phân vị, không ghi giá đoán nhỏ nhất/lớn nhất.
- **Kiểm khi mở** (rà soát mục L #2, điểm 338): assert md5 của file phạm vi, fold, nhóm của cả ba tập; assert tập id có `tap == "khoa"` trùng tập id trong file tập khóa (chỉ in số lượng, không in id).
- **Nhóm con dưới 30 tin chỉ báo n** (mục L #3, điểm 338).
- **Phép mô tả: tin gần trùng phần CV** (#6b, điểm 336; thêm trước khi commit script):
  - với nhà đất (v1, v3, v6, v7, v8 và các cặp) và TP. HCM (h7, h8s và cặp h8s − h7), đếm tin tập khóa có ít nhất một tin phần CV với cosine vector văn bản đã che (768 chiều) ≥ 0,97 và diện tích lệch trong ±1%; không dùng y;
  - báo số chấm khi bỏ các tin đó, cạnh số chấm đầy đủ.
- **Script chấm:** một file cho cả ba tập (`src/w6/cham_tap_khoa.py`), gồm T0, U0. Quy trình:
  1. viết;
  2. chạy thử trên phần CV (fold s42 thay cho tập khóa) cho khớp số đã báo;
  3. commit;
  4. chỉ chạy thật khi người dùng nói "mở".

## 2. Nhà đất Đà Nẵng

- **Tập khóa:** `W2/eval/lockbox_ids.csv`, 8.324 tin, 909 nhóm đơn vị; md5 de5e1804920d74a6470f12f03afe1f5c (`results/w2/manifest_p1.csv`).
- **Phần học:** 43.187 tin phần CV. Bootstrap theo nhóm đơn vị của tập khóa.

| Mục | Cấu hình | Số phần CV (s42) để đặt cạnh |
|---|---|---|
| v1 | `V1` + mức giá khu vực, `PARAMS_V4` | R² 0,726, MdAPE 20,59% |
| v3 | `V3` (v2 + tọa độ) + mức giá khu vực, `PARAMS_V4` | R² 0,823, MdAPE 14,90% |
| v6 | `V6` + mức giá khu vực, `V6_PARAMS` (`v6_thu_24`) | R² 0,841, MdAPE 13,38%, MAE 21,5, MdAE 10,8 triệu/m² |
| v7 | v6 + 32 PCA vector văn bản đã che, `V6_PARAMS` | R² 0,847, MdAPE 13,45%, MAE 21,2, MdAE 10,8 triệu/m² |
| **v8 (mô hình cuối; thêm 26/11, điểm 356)** | v7 + điểm Ridge TF-IDF văn bản đã che + 15 cột điều chế (`src/w6/w6_7e_lib.py`), `V6_PARAMS` | R² 0,865, MdAPE 12,84%, MAE 19,8, MdAE 10,4 triệu/m² (chạy thử 26/11, khớp OOF 7e lệch 0) |

- **Báo kèm (mô tả):** v3 − v1, v6 − v3, v7 − v6, **v8 − v7** theo cặp; phân rã G* của v7 và v8, đặt cạnh v6 (như T11b).
- **Đặc trưng tập khóa:** bảng, tọa độ, OSM đã tính sẵn cho toàn `df_scope_p1`, kể cả tập khóa (đặc trưng không dùng y).
- **Việc trước khi chấm v7, v8:** che và nhúng 8.324 văn bản tập khóa, **ngay trước khi chấm**; cùng mô hình nhúng; chỉ qua cổng tự động. Mất khoảng 25–30 phút khi máy rảnh.
  - v8 dùng cùng file văn bản đã che (`cache/w6/dn/van_ban_che.parquet`) cho điểm Ridge và 15 cột điều chế; không ai đọc tay.

### 2.1. Khoảng dự đoán T0, U0 (chỉ cho v6)

- **Biến thể:**
  - T0 = hiệu chuẩn thông thường;
  - U0 = hiệu chuẩn theo nhóm đường, độ rộng cố định.
  - Cả hai đặt quanh dự đoán của v6 học trên toàn phần CV.
  - **Không áp cho v7.**
- **Mức:** 80% và 90%.
- **Chỉ số:** độ phủ, hụt dưới, hụt trên, độ rộng trung vị (% giá), điểm Winkler. Đặt cạnh số phần CV: ở mức 90%, T0 phủ 83,7%, U0 phủ 90,7%.
- **Code:** dùng nguyên hàm của `src/w2/g2_b1_lib.py` (phân vị có hiệu chỉnh mẫu hữu hạn, điểm Winkler); không sửa code thế hệ 2.
- **Kiểm trước khi chấm:**
  - md5 của `results/w2/oof_g2/b1_sai_so_trong.parquet` (77872ca0e28153f9071a9888aefb6a01) và `b1_khoang.parquet` (bbf21d73edb4eb1b1253ac38d1ccc1ca) phải khớp `docs/w2/gen2/BAN_DO_FILE.md`;
  - chạy thử tái tạo độ phủ phần CV từ `b1_khoang.parquet`.
- **Tập hiệu chuẩn cho tập khóa.** Người dùng đồng ý hiệu chuẩn trên toàn 43.187 tin phần CV, với điều kiện khớp quy trình đã đóng băng của B1 (25/11/2026).
  - **Kiểm (25/11, chỉ đọc OOF đã lưu): có lệch nhỏ, báo trước khi sửa.**

    | Biến thể, mức | Đề xuất ban đầu (OOF 5 fold có sẵn): q_dưới; q_trên | B1 đóng băng (5 fold ngoài): q_dưới; q_trên |
    |---|---|---|
    | T0 90% | −0,3270; +0,3299 | −0,3335 … −0,3268; +0,3295 … +0,3371 |
    | T0 80% | −0,2257; +0,2279 | −0,2272 … −0,2250; +0,2253 … +0,2312 |
    | U0 90% | −0,3993; +0,4451 | −0,4163 … −0,4023; +0,4448 … +0,4697 |
    | U0 80% | −0,2803; +0,3090 | −0,2889 … −0,2845; +0,3130 … +0,3245 |

  - **Nguồn lệch:**
    - B1 lấy sai số trong từ mô hình học trên **3/4 tập học** (bước 1: r_nhom từ cặp fold, r_thuong từ `GroupKFold(4)` theo nhóm tài sản).
    - Đề xuất ban đầu dùng OOF 5 fold có sẵn, tức mô hình học trên **4/5**. Mô hình học nhiều hơn thì sai số nhỏ hơn, nên U0 hẹp hơn B1 khoảng 1–4%. T0 gần như trùng.
    - Cách chia khớp B1: `fold_ngau_nhien` cũng theo nhóm tài sản, `fold_don_vi_s42` theo nhóm đơn vị, và mức giá khu vực dùng đúng kịch bản tương ứng.
  - **NGƯỜI DÙNG CHỌN (A), 25/11/2026** (decision_log điểm 331): 4 fold theo nhóm, gọi lại hàm đã đóng băng, không sửa code.
  - **Sửa lời văn (rà soát mục L #1, điểm 338):** (A) không "khớp đúng B1" hoàn toàn.
    - Khớp: tỉ lệ học 3/4; T0 trùng B1 ở cả 5 fold (cùng `GroupKFold(4)` theo nhóm tài sản).
    - Khác: U0 của B1 lấy r_nhom từ cặp fold s42; (A) dùng `GroupKFold(4)` theo nhóm đơn vị. Chạy thử trên phần CV: U0 90% phủ 90,9% so với 90,7% của B1.
    - Người dùng chấp nhận khác biệt này.
  - Hai phương án đã nêu:
    - **(A) Theo B1 bước 1, tỉ lệ học 3/4 (đề xuất; U0 khác B1 về cách chia, xem trên).** Coi toàn phần CV là "tập học" của B1 bước 1:
      - r_thuong: `GroupKFold(4, shuffle=True, random_state=42)` theo `nhom_tai_san`, kịch bản `ngau_nhien`;
      - r_nhom: `GroupKFold(4, shuffle=True, random_state=42)` theo `nhom_don_vi`, kịch bản `don_vi`;
      - mỗi tin có đúng một sai số; cùng `hoc_va_doan` (v6, `V6_PARAMS`);
      - phân vị bằng `g2_b1_lib.phan_vi`.
      - Tỉ lệ học 3/4 như B1. Chi phí: 8 lần học v6, khoảng 5 phút máy. Không sửa code đóng băng, chỉ gọi lại hàm.
    - **(B) Giữ đề xuất ban đầu:** OOF 5 fold có sẵn, không học thêm. U0 hẹp hơn B1 khoảng 1–4%.
  - Không phương án nào dùng phần kiểm tra hay tập khóa để chọn.

### 2.1b. Khoảng dự đoán T0, U0 cho v8 (thêm 26/11/2026, decision_log điểm 381; phép đo, không là phép thử)
- Cùng cách với v6 (phương án A): sai số trong của phần học từ `GroupKFold(4)` (T0 theo nhóm tài sản, mức giá khu vực kiểu chia ngẫu nhiên; U0 theo nhóm đơn vị, kiểu đơn vị); mô hình trong là đủ đường v8; khoảng = dự đoán v8 + phân vị có hiệu chỉnh mẫu hữu hạn.
- Điểm Ridge của mô hình trong tính bằng `w6_tfidf_nhanh` (kho đếm trên văn bản phần CV). Ở mỗi lần chia, điểm Ridge v8 theo đường nhanh phải trùng `w6_7e_lib.diem_mot` (lệch ≤ 1e-9), kể cả lúc chấm thật.
- Chỉ số như 2.1. Số phần CV để đặt cạnh (chạy thử 5 fold, điểm 387):

| Mức | Độ phủ T0 | Độ phủ U0 | Độ rộng trung vị T0 / U0 (% giá) |
|---|---|---|---|
| 90% | 85,5% [84,4; 86,6] | 90,7% [89,8; 91,6] | 65,8% / 82,7% |
| 80% | 73,0% [71,7; 74,3] | 81,4% [80,2; 82,6] | 45,6% / 57,9% |

### 2.2. Hai số mô tả thêm cho v7 (người dùng thêm 25/11/2026; mô tả, không là phép thử)

- **Thêm 26/11 (điểm 356):** báo cả v8 cạnh v7 ở (a) và (b), vì v8 là mô hình cuối. Số của v7 giữ nguyên (cùng bộ trọng số bootstrap).

- **(a) Sai số theo loại hình:** Nhà, Đất, Biệt thự/Nhà liền kề, Shophouse.
  - Mỗi nhóm báo: số tin, R² (thang log), MdAPE, MAE, MdAE, RMSE (triệu đồng/m²), như bảng sai số theo nhóm của báo cáo tuần 3.
  - KTC bootstrap theo nhóm đơn vị của tập khóa.
  - Đặt cạnh số phần CV, lấy từ lần chạy thử của script chấm.
- **(b) Theo mức định vị:** tin định vị được tới đoạn đường so với tin chỉ biết phường. Báo số tin, MdAPE, MAE, kèm hiệu và KTC.
  - Phần CV: MdAPE 12,94% so với 17,22% (decision_log điểm 333).
  - **Hiệu MdAPE và MAE (chỉ biết phường − tới đoạn đường) kèm KTC**, cùng bộ rút mẫu theo nhóm đơn vị (mục L #4, điểm 338).

### 2.x v8: MÔ HÌNH CUỐI NHÀ ĐẤT (cập nhật 26/11/2026, decision_log điểm 355); phần chấm CHƯA viết
- **26/11:** phép gộp khai phá v9 = v8 + T06 + T07 + T08 cho +0,0028 [+0,0014; +0,0043] < 0,005 → không giữ. **v8 là mô hình cuối nhà đất**, thay v7. Số phép thử 87.
- Độ bền 7e − v7 ở s43–s46 đã chạy tối 25/11: trung bình +0,0179, KTC > 0 ở 4/4 (điểm 353).
- Phần chấm v8 chưa có trong `src/w6/cham_tap_khoa.py`; viết khi người dùng yêu cầu.
- *Ghi chép cũ (25/11, trước phép gộp):*
- **7e đạt luật giữ trên phần CV:** ΔR² so với v7 là +0,0179 [+0,0134; +0,0233].
- **Cấu hình 7e:** v7 + điểm Ridge trên TF-IDF văn bản đã che + 15 cột điều chế (spec `docs/w6/SPEC_7E.md`).
- **Chỉ là ứng viên** (sửa 3 khi duyệt spec 7e):
  - Các ý thắng của phiên khai phá đêm 25/11 sẽ gộp với 7e trong một phép quyết định nữa.
  - Phần chấm chỉ viết một lần, cho mô hình cuối.
  - **Chưa** có trong `src/w6/cham_tap_khoa.py`.
- **Độ bền s43–s46:** chạy sáng 26/11, sau phiên khai phá.

## 3. Chung cư Đà Nẵng

- **Tập khóa:** `data/lockbox/chung_cu_lockbox_ids.csv`, 1.585 tin, 102 nhóm dự án; md5 0f6f647e7310f8fc46bc8e73fd4c3aae.
- **Phần học:** 7.848 tin phần CV.
- **Bootstrap** theo nhóm dự án của tập khóa. KTC sẽ rất rộng (102 nhóm, 28 dự án có tên); ghi rõ khi báo.

| Mục | Cấu hình | Số phần CV để đặt cạnh |
|---|---|---|
| **c3 (bậc cuối)** | c0 (ln diện tích, phòng ngủ, phòng tắm, hướng nhà, hướng ban công, tháng) + tọa độ (b), `PARAMS_V4` | R² 0,198, MdAPE 18,6%, RMSE log 0,371 |
| c3_7e — **MÔ TẢ, không thay bậc cuối** (điểm 385) | c3 + điểm Ridge TF-IDF văn bản đã che (từ vựng bỏ cụm lóng giá; lồng 5 fold trong theo nhóm dự án) + 15 cột điều chế, `PARAMS_V4` | R² 0,272, MdAPE 17,8%; c3_7e − c3 +0,0737 [+0,0125; +0,1701] |

- **Cam kết trước (điểm 385):** kết quả tập khóa của c3_7e không được dùng để đổi bậc cuối chung cư. Phép giả của QĐ không đạt (−0,0033); với 58 dự án phép giả không đủ nhạy (KTC khoảng ±0,03).
- **Văn bản tập khóa chung cư:** `che_nhung_tap_khoa.py cc` lúc mở (chỉ che và chạy cổng tự động, không nhúng); không ai đọc tay.

- **Báo:** R², MdAPE, RMSE thang log đặt cạnh nhau (decision_log điểm 310). Kèm mốc "trung bình y của phần CV" (không là mô hình).
- **Số mô tả, ghi trước:** chấm lại c3 và mốc trên tin tập khóa có giá/m² trong [15; 400] triệu.
  - Luật tự động trên cột giá và diện tích; không đọc tay.
  - Mô hình không học lại.
  - Báo kèm số tin bị bỏ.
- **Tọa độ (b) của tin tập khóa:**
  - đã có trong `data/interim/cc_toa_do.parquet`, tính bằng quy tắc tự động ba bậc (điểm 265–266; có dùng văn bản tập khóa nhưng chỉ đếm tự động);
  - không đọc tay, không dùng giá.

## 4. TP. HCM nhà đất

- **Tập khóa:** `data/lockbox/hcm_nha_dat_lockbox_ids.csv`, 50.213 tin, 3.542 nhóm đơn vị; md5 457318288feb15a3aabc756151cf30e5.
- **Phần học:** 256.354 tin phần CV.
- **Bootstrap** theo nhóm đơn vị của tập khóa.

| Mục | Cấu hình | Số phần CV (s42) để đặt cạnh |
|---|---|---|
| h7 (bậc cuối tới 26/11; nay xem 4.x: h8s) | `V2` bỏ `co_mat_tien`, `co_khu_do_thi` + mức giá khu vực + 32 PCA vector văn bản đã che, `V6_PARAMS` | R² 0,800, MdAPE 16,5% |

- **Đặc trưng tập khóa:** bảng và cờ đã tính cho toàn `df_scope_hcm`, kể cả tập khóa (`data/interim/hcm_tab_features.parquet`).
- **Văn bản tập khóa:**
  - che và nhúng 50.213 văn bản **đêm 25/11**, ngay sau khi commit script chấm; chỉ qua cổng tự động;
  - khoảng 2,5–3 giờ khi máy rảnh; lần nhúng phần CV mất 786 phút cho 256.354 văn bản.
- **Báo kèm (mô tả):** phân rã G* của h7.

### 4.x h8s TP. HCM (thêm 26/11/2026, decision_log điểm 361–363)
- **Cấu hình:** h7 + điểm Ridge TF-IDF văn bản đã che (cấu hình 7e, từ vựng bỏ cụm lóng giá: tỏi, lít, "`<số>` củ", "`<số>` k") + 15 cột điều chế, `V6_PARAMS`. Phần CV: R² 0,8414, h8s − h7 +0,0410 [+0,0373; +0,0450].
- **Điểm Ridge:** tin học (toàn phần CV) nhận điểm ngoài 5 fold trong theo nhóm đơn vị (seed 42); tin tập khóa nhận điểm từ TF-IDF + Ridge (alpha 3) khớp trên toàn phần CV.
  - Tính bằng `src/w6/w6_tfidf_nhanh.py`: kho đếm dựng trên văn bản phần CV; văn bản tập khóa đếm theo đúng từ vựng đó. Đã kiểm lệch 0 so với TfidfVectorizer.
- **Văn bản tập khóa TP. HCM:** `cache/w6/hcm/van_ban_che.parquet`, do `che_nhung_tap_khoa.py hcm` tạo lúc mở, chỉ qua cổng tự động; dùng cho vector (h7), điểm Ridge và 15 cột điều chế; không ai đọc tay.
- **Báo kèm:** h8s − h7 theo cặp; phân rã G* của h7 và h8s; #6b (bỏ tin gần trùng) cho cả hai.
- **Giới hạn:** 906 tin phần CV (0,35%) có lóng giá mà lớp che không che; tập khóa có thể có tỉ lệ tương tự. Vector văn bản của h7 vẫn nhúng từ văn bản còn các từ này.
- **Chạy thử chế độ CV: chỉ fold 0** của `fold_don_vi_s42` (người dùng yêu cầu, điểm 362), h7 và h8s khớp OOF lệch ≤ 1e-9.

### 4.y Hà Nội nhà đất (thêm 26/11/2026, decision_log điểm 366–375)
- **Tập khóa:** `data/lockbox/hn_nha_dat_lockbox_ids.csv`, 41.458 tin, 3.233 nhóm đơn vị; md5 2956f1d5a9511aff6ead8332c059e5a0. Phần học 227.281 tin phần CV. Bootstrap theo nhóm đơn vị của tập khóa.
- **Mục chấm:** hn_nen (H2 + mức giá khu vực, `V6_PARAMS`; phần CV R² 0,7508, MdAPE 17,72%) và **hn_7e (bậc cuối)** (+ điểm Ridge TF-IDF bỏ cụm lóng giá + 15 cột điều chế; phần CV R² 0,8142, MdAPE 14,82%); cặp hn_7e − hn_nen; phân rã G* cả hai; MdPE/MdAPE theo 10 nhóm giá.
- **Văn bản tập khóa:** `che_nhung_tap_khoa.py hn` lúc mở, chỉ che và chạy cổng tự động, không nhúng; không ai đọc tay.
- **Không làm #6b** (không có vector văn bản). Giới hạn: độ chính xác regex chưa đo trên Hà Nội; 306 tin lóng giá ở phần CV.
- **Kiểm khi mở:** md5 `df_scope_hn`, `hn_folds`, `hn_groups`, file tập khóa; tập id `tap == "khoa"` trùng file tập khóa.

## 5. Thứ tự (lịch mới, người dùng duyệt 25/11/2026)

1. Chép danh sách vào decision_log (điểm 334), commit.
2. Viết `src/w6/cham_tap_khoa.py`; chạy thử trên phần CV cho khớp số đã báo, kể cả T0, U0 (phương án A) và hai mục mô tả mới; commit.
3. **Ngay sau đó, đêm 25/11:** che và nhúng văn bản tập khóa TP. HCM.
   - Chỉ cổng tự động.
   - Cổng khác 0 thì dừng, chỉ báo số lượng.
4. **Dừng, chờ người dùng nói "mở"** (dự kiến 26/11). Sau đó:
   1. kiểm md5 ba file tập khóa và hai file `oof_g2`; khác thì dừng;
   2. che và nhúng tập khóa Đà Nẵng;
   3. chạy chấm một lần; lưu bảng tổng hợp vào `results/w6/` (không lưu dự đoán từng tin vào git);
   4. ghi số vào `results_summary.md`, kèm số phần CV đặt cạnh.

## 6. Ước tính thời gian

| Việc | Thời gian |
|---|---|
| Viết và chạy thử script chấm trên phần CV (gồm T0, U0) | 2–3 giờ |
| Nhúng tập khóa Đà Nẵng | 25–30 phút |
| Nhúng tập khóa TP. HCM (đêm 25/11) | 2,5–3 giờ máy khi rảnh; lâu hơn nếu máy bận |
| Học và chấm 4 + 1 + 1 mô hình, cộng T0, U0 (8 lần học v6 cho hiệu chuẩn A, khoảng 5 phút) | dưới 1 giờ |

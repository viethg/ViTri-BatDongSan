# Spec Hà Nội nhà đất (bản rút gọn như TP. HCM), bản 1 (25/11/2026), ĐÃ DUYỆT NGUYÊN VĂN (decision_log điểm 340), CHƯA CHẠY

**Bắt đầu sau khi lần chấm tập khóa tuần 6 hiện tại xong.**

## BẢN 2: ĐỀ XUẤT SỬA (26/11/2026, LLM soạn theo yêu cầu người dùng), CHƯA DUYỆT, CHƯA CHẠY

Các mục dưới đây **thay** phần tương ứng của bản 1. Mục nào không nhắc thì giữ nguyên bản 1.

- **S1. Thời điểm:** bắt đầu ngay khi duyệt, không chờ lần chấm tập khóa tuần 6. Vẫn không chạm tập khóa Đà Nẵng và TP. HCM.
- **S2. Thang còn 2 bậc**, thay mục 5:
  - **hn_nen:** cột gốc như h1 của TP. HCM + hướng + tháng + mức giá khu vực trong fold (3 cấp), `V6_PARAMS`. Cấu hình như h2p của TP. HCM, nhưng xem S4 về regex.
  - **hn_7e:** hn_nen + đúng cấu hình 7e: điểm Ridge TF-IDF văn bản đã che (lồng 5 fold trong theo nhóm đơn vị, seed 42) + 15 cột điều chế (`w6_7e_lib`). Từ vựng TF-IDF loại cụm lóng giá như h8s (tỏi, lít, "`<số>` củ", "`<số>` k").
  - **Bỏ:** h0, h1, h2 và bậc PCA văn bản, nên không phải nhúng. Bỏ kịch bản phường chưa thấy (PT h2 − h1) và phép đo mức mất.
  - **QĐ duy nhất: hn_7e − hn_nen.** `fold_don_vi_s42`, bootstrap theo cặp 1.000 lần theo nhóm đơn vị. Luật giữ như 7e: KTC > 0 và ΔR² ≥ 0,005; ΔR² > 0,02 thì dừng và kiểm rò rỉ trước khi áp luật.
  - **Báo kèm:** R², MdAPE, MAE, MdAE, RMSE thang log, PPE10/20 [KTC]; phân rã giữa/trong đơn vị (KTC cho hiệu); phân rã G* của bậc cuối, đặt cạnh TP. HCM và Đà Nẵng.
  - **Số phép thử: +1** (thay +3 của bản 1).
- **S3. Văn bản:**
  - Che bằng đúng luật `src/w4/w4_2b_che.py` (như TP. HCM).
  - Cổng tự động trên phần CV: chữ số, đơn vị rõ (phải bằng 0), lóng sau `<số>` (đếm, báo).
  - Kiểm rò rỉ của hn_7e, như h8s: quét từ vựng; gần trùng (bản văn bản trùng, vì không có vector) và tin mẫu; phép giả xáo văn bản. Các phép này là phép đo.
- **S4. Regex (mục 4.2):** chọn một trong hai:
  - **(R-a, đề xuất)** dùng nguyên các cột bảng đã bổ sung bằng regex của TP. HCM (`hcm_dac_trung.py` / `hcm_regex_v2.py`), không gán nhãn mù 50 tin. Ghi giới hạn: precision regex chưa đo trên Hà Nội. Tiết kiệm 1–2 giờ đọc.
  - (R-b) giữ bản 1: gán nhãn mù 50 tin, sửa một lần.
- **S5. Kiểm tay (mục 3):** chọn một trong hai:
  - **(K-a, đề xuất)** chỉ giữ (c): 30 tin ngẫu nhiên, đọc địa chỉ so với phường và thành phố. Giữ các điểm dừng tự động: chạm trần giá/m² > 0,5%, sai thành phố > 1%. Bỏ (a), (b) (luật A và `norm_key` đã kiểm ở Đà Nẵng và TP. HCM). Tiết kiệm khoảng 2 giờ đọc.
  - (K-b) giữ bản 1: (a), (b), (c), 90 mục.
- **S6. Bậc PCA văn bản (phần phụ, tùy chọn):** nếu muốn, nhúng văn bản phần CV Hà Nội qua đêm (ước 12–14 giờ, như TP. HCM), rồi bổ sung "hn_nen + PCA 32" và "hn_7e + PCA 32" như phép mô tả, không đổi bậc cuối.
- **S7. Ước thời gian (máy rảnh):**
  - phễu, đơn vị, nhóm, tập khóa: 20–40 phút;
  - hn_nen: 20–40 phút;
  - hn_7e: khoảng 1 giờ với cách tính điểm Ridge hiện tại (khoảng 228 nghìn tin, như TP. HCM), ít hơn nếu tối ưu tốc độ của điểm 362 đạt;
  - kiểm rò rỉ: khoảng 1–1,5 giờ (phép giả là phần nặng);
  - kiểm tay (K-a): khoảng 30–45 phút đọc;
  - script chấm phần `hn` và chạy thử: khoảng 1 giờ.
  - Tổng khoảng 4–5 giờ, nếu không chạm điểm dừng.

**Khuôn mẫu:** `docs/w4/SPEC_HCM.md` bản 2 (đã duyệt, decision_log điểm 282–287), kèm các sửa đổi (a)–(d) của bản đó. Mọi quy tắc giữ nguyên, trừ chỗ ghi "khác TP. HCM".

**Phạm vi:**
- Chỉ nhà đất: Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse.
- **Không** dùng tọa độ, OSM, ảnh hay vector mô tả, nên không có h7.
- Đặc trưng chỉ gồm cột bảng, regex từ mô tả, và mức giá khu vực.

**Không cần dữ liệu ngoài:**
- Dữ liệu thô Hà Nội đã có trong bộ nhớ đệm Hugging Face của máy. `src/w2/do_hcm_hn.py` và `src/w4/do_san_sang.py` đã đọc từ đó. Không tải gì.

**Ràng buộc:**
- seed 42; không tải, không cài; không mở lại thế hệ 2; không push;
- không ghi tên công ty hay dự án nội bộ;
- **không chạm tập khóa Đà Nẵng và TP. HCM**;
- danh sách chấm tuần 6 hiện tại giữ nguyên;
- tập khóa Hà Nội dựng và khóa trước mọi mô hình.

**Số đã có (chỉ đếm, results_summary mục N và AC1):**
- 1.140.542 tin toàn Hà Nội.
- Sau 6 bước còn 262.410 tin; khi thêm quận vào khóa khử trùng lặp còn 268.868.
- 30 quận/huyện, 488 phường, 7.980 đơn vị (2.394 đơn vị có ≥ 10 tin).
- Nhà chiếm 75,4%; Đất 15,8%; Biệt thự/Nhà liền kề 7,9%.
- Trung vị giá/m²: Nhà 255,8 triệu, Đất 119,1 triệu.

## 0. Thứ tự và điểm dừng
1. **Duyệt spec.** Chép vào decision_log và commit trước khi chạy. Từ đó làm theo thứ tự, không chờ người dùng, trừ các điểm dừng dưới đây.
2. **Phễu, khử trùng lặp, đơn vị** (mục 1–2).
   - Điểm dừng: số tin chạm trần giá/m² 1.500 triệu > 0,5%.
   - Điểm dừng: tin nhiễu sai thành phố > 1% (mục 2, khác TP. HCM).
3. **Kiểm tay** (mục 3), LLM đọc.
   - Điểm dừng chờ người dùng đọc chéo: (a) có ≥ 4/30 "khác tài sản", (b) có ≥ 2/30 sai, hoặc (c) có ≥ 2/30 sai thành phố.
4. **Dựng nhóm, dựng và khóa tập khóa Hà Nội.** Ghi md5 vào decision_log, commit.
5. **Đo regex** (mục 4.2): LLM gán nhãn mù 50 tin phần CV.
6. **Khai báo cột, rồi chạy h0 → h2p** (mục 5): kịch bản chính, và kịch bản phường chưa thấy (chỉ h1, h2).
7. **Danh sách chấm tập khóa Hà Nội** (mục 6): viết script, chạy thử trên phần CV cho khớp số, commit.
   - Chỉ chấm thật khi người dùng nói "mở Hà Nội". Lệnh "mở" của danh sách tuần 6 hiện tại không tính cho tập khóa Hà Nội.

## 1. Phễu (giữ nguyên quy tắc của TP. HCM, `src/w4/hcm_pham_vi.py`, chỉ đổi tỉnh)

| Bước | Quy tắc |
|---|---|
| 0 | Toàn bộ Hà Nội (`province_name`) |
| 1 | Loại tin cho thuê (`is_rent`) |
| 2 | Giữ Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse |
| 3 | Giá > 0, diện tích > 0 |
| 4 | Đủ tên đường **và** phường **và** quận |
| 5 | Giá/m² trong [0,5; 1.500] triệu |
| 6 | Cờ diện tích sàn (chỉ gắn cờ) |
| 7 | Khử trùng lặp luật A, khóa thuộc tính dùng (quận, phường) |

**Kiểm thêm ở bước 5 (khác TP. HCM):**
- Trung vị giá Nhà ở Hà Nội gấp gần 2 lần TP. HCM, nên trần 1.500 triệu/m² dễ bị chạm hơn.
- In số tin chạm trần, và 20 ví dụ (chỉ phần CV chưa tồn tại lúc này, nên ví dụ rút từ toàn phạm vi; các tin này rồi sẽ thành tin được bảo vệ, xem mục 3).
- Nếu > 0,5%: dừng, hỏi người dùng. Không tự nới trần.

**Lưu:**
- `data/processed/df_scope_hn.parquet`;
- `data/processed/df_scope_hn_nodedup.parquet` (không vào git);
- `results/w6/hn/hn_pheu.csv`.

## 2. Đơn vị hành chính và đơn vị
- **Khóa:**
  - quận = `district_name` chuẩn hóa (NFC, bỏ tiền tố "Quận", "Huyện", "Thị xã", "Q.", "H.");
  - phường = quận | `ward_name`;
  - đơn vị = `norm_key`(đường) | quận | phường.
  - Tin thiếu quận bị loại ở bước 4. Không suy quận từ tên phường.
- **Khác TP. HCM, phải đo thêm:**
  - **Danh mục phường dao động theo tháng:** 452–496 phường; chỉ 411 phường có tin đủ 10 tháng.
    - In số phường dưới 20 tin.
    - Không gộp hay sửa tên phường. Phường ít tin vẫn giữ: mức giá khu vực đã có bước co về cấp quận.
  - **Nhiễu sai thành phố:** đã thấy một tin Hà Nội ghi "Phường 1 Quận Gò Vấp".
    - Đếm tự động số tin có trong tên hoặc mô tả mẫu `quận \d+` hoặc tên một quận của TP. HCM (danh sách 22 quận từ `df_scope_hcm`, bỏ các tên trùng với tên quận/huyện Hà Nội).
    - Hà Nội không có quận đánh số. Chỉ đếm, không in văn bản.
    - **> 1% thì dừng hỏi;** ≤ 1% thì loại các tin này ở bước 4 và ghi số.
  - **Huyện ngoại thành** (Ba Vì, Sóc Sơn, …) có nhiều đơn vị một tin. In số đơn vị và số tin theo nhóm nội thành/ngoại thành, chỉ để mô tả.
- **In thêm:** số quận, phường, đơn vị; số đơn vị ≥ 10 tin; 20 khóa đường gộp nhiều tên gốc nhất.
  - Cần kiểm `norm_key` với tên phố Hà Nội gần nhau (ví dụ "Láng" và "Láng Hạ") và phố trải qua nhiều quận. `norm_key` viết cho Đà Nẵng.

## 3. Nhóm và kiểm tay
- **Nhóm tài sản và nhóm đơn vị:** như `src/w4/hcm_nhom_khoa.py`.
- **Kiểm tay (LLM đọc 30 mục mỗi mẫu, seed 42):**
  - (a) 30 nhóm trùng lặp của luật A: cùng tài sản / khác tài sản / không rõ. Nếu > 6/30 "khác tài sản" thì dừng, đề xuất sửa luật.
  - (b) 30 cặp (tên đường gốc → khóa): đúng / gộp nhầm / tách nhầm. Nếu > 3/30 sai thì dừng.
  - **(c) mới:** 30 tin ngẫu nhiên. Địa chỉ đọc trong mô tả có khớp Hà Nội và khớp phường đã ghi không? Ghi "khớp / khác phường cùng quận / khác quận / khác thành phố / không rõ".
  - **Đọc chéo:** như TP. HCM bản 2. Chỉ xuất 10 mục mỗi mẫu và dừng chờ người dùng khi chạm ngưỡng ở mục 0.
- **Tin đã đọc tay** ở mục 1, 2 và 3 không được vào tập khóa. Loại cả nhóm đơn vị chứa tin đó ra khỏi việc chọn tập khóa (như `hcm_protected_ids.csv`).

## 4. Tập khóa, fold, đặc trưng

### 4.1 Tập khóa và fold
- **Tập khóa:**
  - Chọn theo nhóm đơn vị, phân tầng theo quận|phường; mục tiêu 15%, trần 20%, seed 42. Thuật toán của Đà Nẵng và TP. HCM.
  - Đường dẫn `data/lockbox/hn_nha_dat_lockbox_ids.csv`.
  - md5 vào decision_log; commit **trước mọi mô hình**.
  - Ước khoảng 40 nghìn tin; phần CV khoảng 228 nghìn.
- **Fold:**
  - `fold_don_vi_s42` là kịch bản chính, và là kịch bản duy nhất dùng cho phép so quyết định;
  - `fold_don_vi_s43`…`s46` để dự phòng;
  - `fold_phuong` gom theo quận|phường, dùng cho phép phân tích;
  - không dựng `fold_thoi_gian`.

### 4.2 Đặc trưng
- **Cột gốc:** như h1 của TP. HCM: ln(diện tích), loại hình, mặt tiền/√diện tích, ln(độ rộng đường), số tầng, số phòng ngủ/tắm, hướng, tháng đăng.
- **Regex:**
  - Dùng `src/lib/regex_extract.py` và bản sửa của TP. HCM (`src/w4/hcm_regex_v2.py`) như hiện có.
  - **Đo trước khi dùng:** LLM gán nhãn mù 50 tin phần CV (seed 42).
  - Đặc trưng nào precision < 0,8 thì sửa một lần, rồi chấm trên 50 tin mới (seed 43). Vẫn không đạt thì bỏ.
- **Khác TP. HCM, cần để ý khi đo:**
  - Hà Nội gọi mặt tiền là "mặt phố", "mặt đường" nhiều hơn "mặt tiền". `co_mat_tien` có thể thiếu.
  - Hẻm gọi là "ngõ", "ngách"; regex `co_kiet` đã có hai từ này.
  - **Không thêm đặc trưng mới** (ví dụ "ô tô đỗ cửa", "phân lô"), để thang so được với TP. HCM. Sửa một lần chỉ trong phạm vi đặc trưng đã có.
- **Mức giá khu vực trong fold:** `location_features_p1`, ba cấp (quận, phường, đơn vị).

## 5. Thang mô hình

| Bậc | Cột | Tham số | Tương ứng | Phép so |
|---|---|---|---|---|
| h0 | ln(diện tích) × loại hình, hồi quy tuyến tính | — | v0, h0 | mốc |
| h1 | cột gốc + tháng + mức giá khu vực | `PARAMS_V4` | v1, h1 | mô tả (h1 − h0) |
| h2 | h1 + regex đạt + cờ đạt + hướng | `PARAMS_V4` | v2, h2 | **QĐ: h2 − h1** |
| h2p | h2 với `V6_PARAMS` cố định | `V6_PARAMS` | h2p | **QĐ: h2p − h2** |

- **Kịch bản chính** `fold_don_vi_s42`:
  - Bootstrap theo cặp, 1.000 lần, theo nhóm đơn vị.
  - Quy tắc PROTOCOL 7.2: KTC 95% > 0.
  - Báo kèm R², MdAPE, MAE, MdAE, RMSE thang log, tỉ lệ sai dưới 10% và dưới 20%.
  - **Bậc cuối** theo chuỗi h1 → h2 → h2p, như TP. HCM.
- **Kịch bản phường chưa thấy:** chỉ h1, h2 (`PARAMS_V4`), `fold_phuong`, bootstrap theo phường.
  - h2 − h1 ở kịch bản này là phép phân tích.
  - **Mức mất (mô tả):** R²(kịch bản chính) − R²(phường chưa thấy) của h1 và h2.
  - Đặt cạnh TP. HCM (mất 0,062 và 0,049) và Đà Nẵng (mất 0,50 và 0,43).
- **Phân rã G*** (như T11b; đơn vị = đường|quận|phường; bootstrap theo nhóm đơn vị):
  - Tính cho bậc cuối.
  - Đặt cạnh h2p của TP. HCM (phần giữa đơn vị 13,0%) và v6 của Đà Nẵng (22,7%).
- **Đặt cạnh hai thành phố kia:** chênh R² từng bậc. R² không so trực tiếp được, nên báo kèm phương sai của y và MdAPE.
- **Số phép thử:**
  - Hà Nội: 2 QĐ + 1 PT = 3.
  - Dự án: 43 → **46**. Cộng spec đường cong độ thưa bản 2 (35 phép): 43 + 35 + 3 = **81**.

## 6. Danh sách chấm tập khóa Hà Nội (riêng, chấm một lần ở cuối)
- **Mục chấm:** bậc cuối Hà Nội theo chuỗi ở mục 5 (h2p nếu cả hai QĐ đều giữ).
- **Quy tắc:** như danh sách tuần 6 mục 1.
  - Học trên toàn phần CV Hà Nội, đúng cấu hình đã chốt.
  - Mức giá khu vực: tin học nhận giá trị ngoài fold trong (5 fold trong, gom theo nhóm đơn vị); tin tập khóa nhận giá trị tính từ toàn phần CV.
  - Không tìm tham số lại. Phép so trên tập khóa chỉ để mô tả.
  - Dự đoán từng tin chỉ giữ trong bộ nhớ, không ghi file.
  - Không xem dự đoán hay sai số từng tin. Nhóm con dưới 30 tin chỉ báo n.
- **Chỉ số:** cùng bộ với tuần 6, KTC 95% bootstrap 1.000 lần, seed 42, theo nhóm đơn vị của tập khóa:
  - R² và RMSE thang log;
  - MAE, MdAE (triệu đồng/m², P̂ = exp(ŷ), không hiệu chỉnh);
  - MdAPE, MdPE, tỉ lệ sai dưới 10% và dưới 20%;
  - MdPE và MdAPE theo 10 nhóm thập phân vị giá dự đoán (chỉ ghi ranh giới);
  - phân rã G* của bậc cuối.
- **Kiểm khi mở:**
  - assert md5 của `df_scope_hn`, fold, nhóm và file tập khóa;
  - assert tập id có `tap == "khoa"` trùng file tập khóa (chỉ in số lượng).
- **Không làm phép "tin gần trùng" (#6b),** vì Hà Nội không có vector văn bản. Ghi vào giới hạn: khử trùng lặp luật A đã chạy trước khi chia, nhưng không bắt được bản đăng lại có mô tả viết lại.
- **Script:** thêm phần `hn` vào `src/w6/cham_tap_khoa.py` **sau khi** lần chấm tuần 6 hiện tại đã chạy xong. Không sửa script chấm trước lần mở đang chờ.
  - Quy trình: chạy thử trên phần CV (fold s42 thay cho tập khóa) cho khớp số; commit; chỉ chạy thật khi người dùng nói "mở Hà Nội".

## 7. Ước thời gian (máy rảnh; không có nhúng)

| Việc | Máy | Người hoặc LLM đọc |
|---|---|---|
| Phễu, khử trùng lặp (union-find trên khoảng 500 nghìn tin), đơn vị, nhóm, tập khóa | 20–40 phút | — |
| Kiểm tay (a), (b), (c): 90 mục | — | 2–3 giờ |
| Regex: nhãn mù 50 tin, chấm; có thể thêm 1 lượt sửa và 50 tin mới | vài phút | 1–2 giờ |
| h0, h1, h2 (`PARAMS_V4`), kịch bản chính | 15–30 phút | — |
| h2p (`V6_PARAMS`, 2.000 cây, khoảng 228 nghìn tin × 5 fold) | 30–60 phút | — |
| Phường chưa thấy h1, h2 | 15–30 phút | — |
| Bootstrap, G*, bảng | 10–15 phút | — |
| Script chấm phần `hn`, chạy thử trên phần CV | 30–60 phút | 1 giờ viết |
| **Tổng** | **khoảng 2,5–4,5 giờ máy** | **khoảng 4–6 giờ** |

- **Tổng thời gian thực:** khoảng **một ngày làm việc** nếu không chạm điểm dừng nào. Mỗi điểm dừng thêm thời gian chờ người dùng.
- **Chấm tập khóa Hà Nội khi "mở Hà Nội":** khoảng 30–60 phút máy, vì phải học h2p trên toàn phần CV.
- **Chạy khi nào:** sau khi nhúng tập khóa TP. HCM xong. Không chạy song song với spec đường cong độ thưa, để khỏi tranh máy.

## 8. Đầu ra
- **Script:** `src/w6/hn_pham_vi.py`, `hn_nhom_khoa.py`, `hn_dac_trung.py`, `hn_regex_cham.py`, `hn_mo_hinh.py`.
- **Kết quả:** `results/w6/hn/` (log, phễu, thang, phân rã, OOF kèm md5 `.json`).
- **Dữ liệu:** `data/processed/df_scope_hn.parquet` (không vào git); `data/lockbox/hn_nha_dat_lockbox_ids.csv` (vào git, như TP. HCM).
- **Ghi lại:** decision_log (khai báo trước từng bước có điểm dừng), `results/CHI_MUC_PHEP_THU.md`, `results_summary.md` (mục mới), danh sách chấm Hà Nội `docs/w6/DANH_SACH_CHAM_HA_NOI.md`.

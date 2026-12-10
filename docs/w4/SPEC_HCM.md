# Spec TP. HCM (nhà đất), bản 2 (24/11/2026), ĐÃ DUYỆT (decision_log điểm 282–287)

Bản nháp 1 (23/11/2026) được người dùng duyệt kèm sửa đổi (a)–(d) ngày 24/11/2026; bản này đã ghi các sửa đổi đó.

**Mục đích (bản 2, sửa đổi (a)).** Phiên bản này **không kiểm phần vị trí** (không có tọa độ, OSM, ảnh). Kết quả chính:
1. **Phân rã sai số giữa/trong đơn vị** của h2p (và h7 nếu có), như T11b, đặt cạnh Đà Nẵng (v6: khoảng 77% sai số bình phương nằm trong đơn vị, 23% giữa các đơn vị).
2. **Mức mất của mức giá khu vực ở kịch bản phường chưa thấy:** R² của h1, h2 ở kịch bản chính so với kịch bản phường chưa thấy, đặt cạnh v1, v2 của Đà Nẵng (v1 0,726 → 0,222; v2 0,791 → 0,362, registry).
3. **h7 (vector mô tả)** nếu kịp.
- Kèm theo, như bản nháp: thang cột gốc → regex → mức giá khu vực và tham số v6 (h2 − h1, h2p − h2).

**Phiên bản này không cần dữ liệu ngoài:** không tọa độ, không OSM, không ảnh. Không tải gì.
- Dữ liệu thô đã có trong bộ nhớ đệm Hugging Face của máy: 10 shard, việc 1 tuần 4 đã đọc (`src/w4/do_san_sang.py`).

**Ràng buộc:**
- seed 42;
- không tải, không cài;
- không chạm tập khóa Đà Nẵng;
- không mở lại thế hệ 2;
- tập khóa TP. HCM dựng và khóa trước mọi mô hình.

**Phạm vi:** chỉ nhà đất (Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse), như `df_scope_p1` của Đà Nẵng. Chung cư TP. HCM để sau, vì cần làm lại toàn bộ phần đối chiếu tên dự án như Đà Nẵng (843 dự án).

## 0. Thứ tự và điểm dừng
1. Duyệt spec: **xong** (24/11/2026). Từ đây làm theo thứ tự, không chờ người dùng, trừ hai điểm dừng dưới đây.
2. Phễu, khử trùng lặp, đơn vị: phép đo, in số từng bước.
   - **Điểm dừng:** số tin chạm trần giá/m² 1.500 triệu > 0,5% → dừng hỏi người dùng.
3. Kiểm tay (mục 3), LLM đọc.
   - **Điểm dừng (sửa đổi (c)):** mẫu (a) có ≥ 4/30 "khác tài sản" hoặc mẫu (b) có ≥ 2/30 sai → dừng chờ người dùng đọc chéo. Dưới ngưỡng thì đi tiếp, không cần đọc chéo.
4. Dựng nhóm, **dựng và khóa tập kiểm tra cuối**; ghi md5 vào decision_log; commit.
5. Đo regex (mục 4.2): LLM gán nhãn 50 tin phần CV. Không xuất tin để người dùng đọc chéo (sửa đổi (c)).
6. Khai báo cột, rồi chạy h0 → h2p (mục 5), kịch bản chính và kịch bản phường chưa thấy (chỉ h1, h2).
7. h7 (vector mô tả): chỉ nhúng qua đêm, khi tập khóa đã dựng và máy rảnh (sửa đổi (d), mục 6).

## 1. Phễu (giữ nguyên quy tắc `src/w2/p1_build_scope.py`, chỉ đổi tỉnh)

| Bước | Quy tắc | Số đã đo ở việc 1 |
|---|---|---|
| 0 | Toàn bộ TP. HCM (`province_name`) | (đếm lại) |
| 1 | Loại tin cho thuê (`is_rent`) | (đếm lại) |
| 2 | Giữ Đất, Nhà, Biệt thự/Nhà liền kề, Shophouse | 1.077.497 |
| 3 | Giá > 0, diện tích > 0 | 1.013.963 |
| 4 | Đủ tên đường **và** phường **và** quận (mới, xem mục 2) | 633.543 khi chưa đòi quận |
| 5 | Giá/m² trong [0,5; 1.500] triệu | 632.922 |
| 6 | Cờ diện tích sàn (như Đà Nẵng, chỉ gắn cờ) | — |
| 7 | Khử trùng lặp luật A (mô tả chuẩn hóa giống hệt, hoặc cùng (đường, phường, giá, diện tích); đường kiểu số không nối theo thuộc tính) | 306.313 |

- **Kiểm thêm ở bước 5:** giá/m² p99 của TP. HCM cao hơn Đà Nẵng (trung vị 132 triệu so với 88). In số tin chạm trần 1.500 và 20 ví dụ; nếu > 0,5% thì dừng hỏi người dùng.
- **Bước 7:** khóa thuộc tính của luật A phải dùng (quận, phường) thay cho (phường), vì tên phường trùng giữa các quận (mục 2).
- **Lưu:**
  - `data/processed/df_scope_hcm.parquet`;
  - bản trước khử trùng lặp `data/processed/df_scope_hcm_nodedup.parquet` (không vào git);
  - phễu ở `results/w4/hcm_pheu.csv`.

## 2. Đơn vị hành chính và đơn vị
- **Vướng mắc đã đo (việc 1):**
  - 6,2% số tin thiếu quận;
  - 20,9% số tin có tên phường trùng tên ở quận khác;
  - 21 tên phường lặp ở nhiều quận;
  - tên quận có dạng số ("1", "7", …).
- **Khóa:**
  - quận = `district_name` chuẩn hóa (NFC, bỏ tiền tố "Quận", "Q.");
  - phường = quận | `ward_name`;
  - đơn vị = khóa đường chuẩn hóa (`norm_key` của `src/lib/street_norm.py`) | quận | phường.
  - Tin thiếu quận bị loại ở bước 4. Không suy quận từ tên phường, vì tên phường trùng giữa các quận.
- **In:** số quận, phường, đơn vị; số đơn vị ≥ 10 tin và số tin chứa trong đó; 20 khóa đường gộp nhiều tên gốc nhất (để kiểm `norm_key` với tên đường TP. HCM, ví dụ "Nguyễn Văn Linh" có ở nhiều quận).
- `norm_key` viết cho Đà Nẵng. Kiểm 30 cặp (tên gốc → khóa) ngẫu nhiên trong bước kiểm tay.

## 3. Nhóm và kiểm tay
- **Nhóm tài sản và nhóm đơn vị:** như `src/w2/p1_groups_folds.py`, khóa (i)–(iv). Phường thay bằng quận|phường.
- **Kiểm tay (LLM đọc, rồi xuất 10 mục mỗi mẫu cho người dùng đọc chéo):**
  - (a) 30 nhóm trùng lặp của luật A (seed 42): cùng tài sản / khác tài sản / không rõ. Nếu "khác tài sản" > 6/30 thì dừng, đề xuất sửa luật.
  - (b) 30 cặp (tên đường gốc → khóa): đúng / gộp nhầm / tách nhầm. Nếu sai > 3/30 thì dừng.
  - **Đọc chéo (bản 2, sửa đổi (c)):** chỉ xuất 10 mục mỗi mẫu và dừng chờ người dùng khi (a) có ≥ 4/30 "khác tài sản" hoặc (b) có ≥ 2/30 sai. Ngưỡng dừng để sửa luật giữ như trên (> 6/30, > 3/30).
- **Ghi chú:** việc 1 đã đọc giá và diện tích toàn bộ TP. HCM (đếm), như Đà Nẵng. Tin đọc tay ở mục 3 không được vào tập khóa (như `protected_ids` của Đà Nẵng: loại cả nhóm đơn vị chứa tin đó, vì ở nhà đất nhóm đơn vị nhỏ).

## 4. Tập khóa, fold, đặc trưng

### 4.1 Tập khóa và fold
- **Tập khóa:**
  - chọn theo nhóm đơn vị, phân tầng theo phường (quận|phường);
  - mục tiêu 15%, trần 20%, seed 42, đúng thuật toán của Đà Nẵng;
  - đường dẫn `data/lockbox/hcm_nha_dat_lockbox_ids.csv`;
  - md5 vào decision_log; khóa trước mọi mô hình.
- **Fold (phần CV):**
  - `fold_don_vi_s42` là kịch bản chính và duy nhất cho phép so;
  - `fold_don_vi_s43`…`s46` để dự phòng;
  - `fold_phuong`: phép phân tích, mô tả;
  - **không** dựng `fold_thoi_gian`, vì bài học ở phần đính chính tuần 4 là kịch bản này bị rò qua bản sao, trừ khi bỏ bản sao ngay từ đầu.

### 4.2 Đặc trưng (chỉ từ bảng và mô tả)
- **Cột gốc:**
  - ln(diện tích), loại hình, mặt tiền / √diện tích, ln(độ rộng đường), số tầng, số phòng ngủ/tắm (như `CORE` của Đà Nẵng);
  - hướng nhà, tháng đăng.
- **Regex:**
  - dùng nguyên `src/lib/regex_extract.py` (mặt tiền, độ rộng đường, số tầng… bóc từ mô tả, hợp nhất gốc trước, regex sau);
  - cờ `FLAGS_P1` (mặt tiền, kiệt/hẻm, …).
  - **Đo trước khi dùng:** LLM gán nhãn mù 50 tin phần CV (seed 42) cho các cờ và số đo. Bản 2: không xuất tin để người dùng đọc chéo.
  - Đặc trưng nào precision < 0,8 thì sửa một lần, chấm trên 50 tin mới, vẫn không đạt thì bỏ (như chung cư Đà Nẵng).
  - Lưu ý: `co_gan_bien` và `co_khu_do_thi` có thể có độ phủ khác hẳn Đà Nẵng. Báo độ phủ.
- **Mức giá khu vực trong fold:** `location_features_p1` với ba cấp (quận, phường, đơn vị). Không có tọa độ, OSM hay ảnh.

## 5. Thang mô hình (tương ứng Đà Nẵng)

| Bậc | Cột | Tham số | Tương ứng Đà Nẵng | Phép so |
|---|---|---|---|---|
| h0 | ln(diện tích) × loại hình, hồi quy tuyến tính | — | v0 | mốc |
| h1 | cột gốc + tháng + mức giá khu vực | `PARAMS_V4` | v1 | mô tả (h1 − h0) |
| h2 | h1 + regex hợp nhất + cờ mô tả + hướng | `PARAMS_V4` | v2 | **QĐ: h2 − h1** |
| h2p | h2 với `V6_PARAMS` cố định (không tìm tham số) | `V6_PARAMS` | v6 so với v4 | **QĐ: h2p − h2** |
| h7 | h2p + 32 cột PCA vector mô tả đã che | `V6_PARAMS` | v7 | **QĐ: h7 − h2p**, chỉ khi nhúng (mục 6) |

- **Kịch bản chính** `fold_don_vi_s42`: bootstrap theo cặp 1.000 lần, rút theo nhóm đơn vị.
  - Quy tắc như PROTOCOL 7.2: KTC 95% > 0. Thêm ΔR² ≥ 0,005 cho thành phần tốn kém (h7).
  - Báo kèm R², MdAPE, RMSE thang log và phân rã G* như T11b.
- **Kịch bản phường chưa thấy (bản 2, sửa đổi (b)):** chỉ chạy h1, h2 (`PARAMS_V4`); bỏ h2p, h7 ở kịch bản này.
  - Fold `fold_phuong` (gom theo quận|phường); bootstrap theo phường.
  - h2 − h1 ở kịch bản này: phép phân tích (PT).
  - **Mức mất của mức giá khu vực (phép đo, mô tả):** R²(kịch bản chính) − R²(phường chưa thấy) của h1 và h2, đặt cạnh v1, v2 của Đà Nẵng. Ở kịch bản phường chưa thấy, tin kiểm tra chỉ còn mức giá cấp quận.
- **Phân rã G*** (như T11b; đơn vị = đường|quận|phường; bootstrap theo nhóm đơn vị) cho h2p và h7 (nếu có), đặt cạnh v6 và v7 của Đà Nẵng.
- **Đặt cạnh Đà Nẵng:** chênh R² từng bậc. R² không so trực tiếp được, vì phương sai của y khác nhau; báo kèm phương sai.
- **Số phép thử (bản 2):**
  - 2 QĐ (h2 − h1, h2p − h2) + 1 PT (h2 − h1, phường chưa thấy) = 3; cộng 1 QĐ nếu chạy h7.
  - Tổng dự án: 35 (sau c3–c6, d1–d3 chung cư) → **38**, hoặc **39** nếu chạy h7.

## 6. Vector mô tả (h7) và thời gian nhúng trên CPU
- **Che nhãn:** đúng luật `src/w4/w4_2b_che.py`, chạy lại các cổng tự động (a)–(c). Cổng (d) bản 2 (sửa đổi (c)): chỉ LLM đọc 50 tin, người dùng không đọc lại.
- **Mô hình nhúng:** `vietnamese-embedding` (có sẵn trong bộ nhớ đệm).
- **Tốc độ đo được trên máy này:**
  - 5.000 văn bản chưa che (tách từ + nhúng, 256 token) mất 14 phút, khoảng **6 văn bản/giây** khi máy rảnh;
  - toàn phần CV Đà Nẵng (43.187 văn bản) mất 1.016 phút, khoảng **0,7 văn bản/giây**, vì máy chạy song song việc khác suốt thời gian đó;
  - chạy thử 500 văn bản: 5,0 văn bản/giây.
- **Ước cho TP. HCM** (khoảng 306 nghìn tin sau khử trùng lặp; phần CV khoảng 260 nghìn, tập khóa khoảng 46 nghìn nhúng ở tuần 6):

| Điều kiện | Phần CV (260 nghìn) | Cả tập khóa (306 nghìn) |
|---|---|---|
| Máy rảnh, khoảng 5–6 văn bản/giây | **12–15 giờ** | 14–17 giờ |
| Máy chạy song song việc khác, khoảng 0,7 văn bản/giây | khoảng 4 ngày | khoảng 5 ngày |

- **Quyết định (bản 2, sửa đổi (d)):** chỉ nhúng qua đêm, khi tập khóa TP. HCM đã dựng và máy rảnh (không chạy việc nặng khác). Chia lô, ghi từng phần ra đĩa để chạy tiếp được (như `src/w4/w4_2b_nhung.py`). Dung lượng vector khoảng 0,8 GB (float32), để ở `cache/`.
- Nếu h7 thành bậc cuối TP. HCM: ghi vào kế hoạch chấm tuần 6 thời gian nhúng tập khóa (khoảng 46 nghìn tin; khoảng 2–2,5 giờ khi máy rảnh, khoảng 18 giờ khi máy bận).
- Nếu không đủ thời gian thì bỏ h7, không rút gọn mô hình hay cắt token khác Đà Nẵng: làm vậy sẽ không còn so được với v7.

## 7. Chi phí ước tính (trừ nhúng)
- Phễu, khử trùng lặp, nhóm, tập khóa: dưới 30 phút. Khử trùng lặp trên khoảng 630 nghìn tin dùng union-find như Đà Nẵng.
- Kiểm tay mục 3 và regex mục 4.2: khoảng 2–3 giờ đọc.
- LightGBM trên khoảng 260 nghìn tin, 5 fold:
  - `PARAMS_V4`: khoảng 5–10 phút mỗi bậc;
  - `V6_PARAMS` (2.000 cây): khoảng 30–60 phút mỗi bậc.
- **Đầu ra:**
  - `src/w4/hcm_*.py`;
  - `results/w4/hcm_*`;
  - `data/processed/df_scope_hcm.parquet` (không vào git);
  - `data/lockbox/hcm_nha_dat_lockbox_ids.csv` (vào git).

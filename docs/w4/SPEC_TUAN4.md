# Spec tuần 4: bản ghi trước (đã duyệt 22/11/2026, kèm sửa đổi của người dùng)

- Bản 1 (22/11): nháp. **Bản 2 (22/11, bản này):** người dùng duyệt kèm sửa đổi. Đã chép vào `decision_log.md` (điểm 205–218) và commit TRƯỚC khi chạy.
- Thứ tự chạy: **2c → đính chính tin tương lai → 2a → 2b**. 2b dừng ở cổng (d), chờ người dùng xác nhận.

**Quy ước chung** (giữ như tuần 3):
- Chỉ phần CV, 43.187 tin, lần chia s42. Không đọc dự đoán, sai số hay nội dung tin của tập kiểm tra cuối.
- Bootstrap dùng lại dự đoán ngoài fold đã lưu, không học lại mô hình; KTC 95% là phân vị 2,5% và 97,5%.
  - Rút lại theo nhóm đơn vị (`bootstrap_p1`, multinomial, 1.000 lần, seed 42). Ở kịch bản phường chưa thấy thì rút theo phường.
  - Mọi hiệu số được tính theo cặp, trên cùng một mẫu rút.
- R² và ΔR² tính trên thang log.
- Không tải, không cài gì. Bộ ảnh 0,6 m chỉ dùng cục bộ. Không mở lại thế hệ 2. Không ghi tên công ty hay dự án nội bộ.
- **Số phép thử:**
  - 12 (tuần 3) + 12 (2a, phép phân tích) + 2 (2b: 1 phép quyết định, 1 phép phân tích) = **26**.
  - 2c và phần đính chính là phép đo, không tính.

---

## 2c. Tin rao lệch giá: sai số của v6 có khớp với việc người bán đổi giá không (phép đo)

**Câu hỏi.** Khi v6 cho rằng một tin rao cao hơn mức chung, người bán có hay hạ giá ở lần đăng sau không? Liên hệ đó có rõ hơn so với một mô hình không biết gì không?

**Vì sao cần mốc.**
- r_f = y_f − ŷ_f và Δ = y_l − y_f cùng chứa y_f, với dấu ngược nhau.
- Chỉ riêng nhiễu của giá rao lần đầu đã đủ làm tương quan âm (hồi quy về trung bình), kể cả với mô hình không biết gì. Vì vậy mọi chỉ số đều tính cả cho mốc B0, và chỉ kết luận khi v6 khác B0 rõ ràng.

### Dữ liệu và định nghĩa

- **Nhóm:** cột `nhom_tai_san` (`results/w2/groups_p1.parquet`), chỉ tin phần CV, nhóm có ≥ 2 tin. Đã đếm 1.265 nhóm, đều có diện tích lệch ≤ 1%.
- **Lần đầu f, lần cuối l:** theo `published_at`; trùng ngày thì lấy `raw_row` nhỏ hơn làm lần đầu.
- **Đổi giá thô:** Δ_thô = y_l − y_f, với y = ln(giá/m²).
  - Tập C (nhóm đổi giá): |Δ_thô| > 0,005, đã đếm 768 nhóm.
  - Tập K (nhóm không đổi): |Δ_thô| ≤ 0,005, đã đếm 497 nhóm.
- **Đổi giá đã khử thời gian (chính):** Δ = Δ_thô − (ŷ6_l − ŷ6_f), với ŷ6 là dự đoán ngoài fold của v6 (s42).
  - Chỉ số nào cũng báo kèm bản dùng Δ_thô.
- **Ba mô hình cho r_f:**
  - **v6:** dự đoán ngoài fold, s42.
  - **v1:** dự đoán ngoài fold, s42; mốc phụ.
  - **B0, "mô hình không biết gì":** dự đoán = trung bình y theo tháng đăng (`thang_idx`), tính trên tin học của từng fold s42 (tin phần CV không thuộc fold đó). Tháng nào không có tin học thì dùng trung bình chung của tập học.
- **Bootstrap:** mỗi nhóm gắn với nhóm đơn vị của tin lần đầu, rút lại theo nhóm đơn vị.

### Chỉ số (tính cho v6, v1, B0)

- **P1:** tương quan hạng Spearman giữa r_f và Δ, trên tập C.
- **P2:** tỉ lệ nhóm trong C có dấu Δ ngược dấu r_f, tức giá đổi về phía dự đoán.
  - Mốc không phải 50%. Mốc là phép xáo trộn Δ giữa các nhóm của C: 1.000 lần, seed 42; báo trung bình và khoảng 2,5–97,5% của phân phối xáo trộn.
  - Trong bootstrap dùng kỳ vọng đúng của phép xáo trộn: E0 = P(Δ > 0)·P(r_f < 0) + P(Δ < 0)·P(r_f > 0).
  - **Phần vượt mốc:** E2 = P2 − E0.
- **Hiệu so với mốc** (chính): dP1 = P1(v6) − P1(B0) và dE2 = E2(v6) − E2(B0), mỗi hiệu kèm KTC.
- **P3** (mốc phụ): P1(v6) − P1(v1), kèm KTC.
- **P4** (mô tả): trung vị |r_f| ở C trừ trung vị |r_f| ở K, cho v6 và B0, kèm KTC.

### Quy tắc kết luận (ghi trước)

- KTC của dP1 nằm hẳn dưới 0 **và** KTC của dE2 nằm hẳn trên 0 → "sai số của v6 chứa phần rao lệch giá mà người bán tự sửa, rõ hơn mô hình không biết gì".
- Thêm KTC của P3 nằm hẳn dưới 0 → "rõ hơn cả v1".
- Không đạt → "chưa thấy v6 khác mô hình không biết gì".
- **Cách đọc ghi trước:**
  - Sai số của B0 chứa trọn y_f, nên mang phần hồi quy về trung bình; đồng thời chứa toàn bộ chênh mức giá giữa các tài sản, nên liên hệ của B0 bị pha loãng.
  - Vì vậy dP1 và dE2 đo việc v6 tách phần lệch riêng của tin rõ hơn mốc đến đâu.
  - Không phân biệt được rao lệch thật với lỗi nhập giá; độ nhạy 1 xử lý một phần.

### Kiểm tay trước khi tính

- Đọc 30 nhóm của C (ngẫu nhiên, seed 42): tiêu đề, mô tả, giá, diện tích, ngày, đơn vị; **không xem sai số**.
- Nhãn mỗi nhóm: "cùng tài sản", "khác tài sản", "không rõ".
- Nếu "khác tài sản" > 6/30 (tức > 20%) thì dừng, sửa định nghĩa nhóm, chưa tính chỉ số.

### Độ nhạy

Tính lại P1, E2, dP1, dE2 trên:
1. C bỏ nhóm có |Δ_thô| > ln 2;
2. r_f trừ trung bình r của các tin phần CV khác cùng đơn vị (không kể tin của nhóm). Nhóm mà đơn vị không còn tin nào khác thì bị bỏ;
3. chỉ nhóm có hai lần đăng cách nhau ≥ 14 ngày.

Báo kèm, không đổi quy tắc kết luận chính; nếu dấu đảo thì ghi rõ.

**Hạn chế.**
- Nhóm đổi giá gần như chỉ nối qua khóa (iii) (tiêu đề, diện tích, đơn vị).
- Mẫu chỉ gồm tài sản được đăng lại; giá là giá rao.
- Hai lần đăng cách nhau ngắn (trung vị 16 ngày).

**Chi phí.** Vài phút; kiểm tay khoảng 30–45 phút.
**Đầu ra.** `src/w4/w4_2c_rao_lech.py`; `results/w4/w4_2c_*.csv`, `log_w4_2c.txt`. Danh sách đọc tay để ở `cache/w4/` (không vào git).

---

## Đính chính: kịch bản tin tương lai không có bản sao ở phần học (phép đo)

**Câu hỏi.** Việc 1d cho thấy 259 nhóm tài sản (545 tin) có tin ở cả phần học (đăng đến 31/12/2025) và phần kiểm tra (từ 01/01/2026) của kịch bản tin tương lai. R² và ΔR² của kịch bản này có lạc quan vì rò rỉ đó không?

**Cách đo.** Không học lại mô hình.
- Phần kiểm tra T là tin phần CV có `fold_thoi_gian` = 1 (11.545 tin).
- Bỏ khỏi T các tin thuộc nhóm tài sản có ít nhất một tin ở phần học, được T_sạch.
- Trên T và T_sạch, tính lại từ dự đoán ngoài fold đã lưu (`results/w2/oof_p1/v*__fold_thoi_gian.parquet`):
  - R² của v0–v6;
  - ΔR² của tọa độ (v3 − v2) và OSM (v4 − v3), kèm KTC (bootstrap theo nhóm đơn vị, như tuần 2).

**Báo.** Số tin bị bỏ. Bảng cũ và mới đặt cạnh nhau, kèm hiệu.

**Giới hạn.** Mô hình vẫn đã học trên các bản sao ở phần học; phép đo chỉ bỏ chúng khỏi phần kiểm tra.

**Ghi vào.** Mục đính chính của báo cáo tuần 4; `results_summary.md`.
**Đầu ra.** `src/w4/w4_dc_tin_tuong_lai.py`; `results/w4/w4_dc_tin_tuong_lai.csv`, `log_w4_dc.txt`.

---

## 2a. Bậc thang vị trí (12 phép phân tích)

**Câu hỏi.** Mỗi dạng thông tin vị trí thêm bao nhiêu R² vào mô hình chỉ có đặc trưng của chính bất động sản? Tổng của mọi dạng vị trí là bao nhiêu? Câu trả lời đổi thế nào khi phường chưa có tin nào?

**Mô hình nền L0 ("nội tại").**
- L0 = cột `V2` trừ `co_gan_bien` và `co_khu_do_thi`, chạy không có mức giá khu vực.
- Hai cờ này là thông tin vị trí, nên thành dạng riêng K6.
- `co_mat_tien`, `co_kiet` giữ trong L0, vì là đặc điểm của chính bất động sản. Báo cáo phải ghi rõ điều này.

| Mã | Mô hình | Cột | Mức giá khu vực | Cách có dự đoán ngoài fold |
|---|---|---|---|---|
| L0 | nội tại | V2 − {co_gan_bien, co_khu_do_thi} | không | chạy mới |
| K1 | L0 + mức giá khu vực | L0 | có | chạy mới |
| K2 | L0 + tọa độ | L0 + XY | không | chạy mới |
| K3 | L0 + OSM | L0 + OSM_P1 (53) | không | chạy mới |
| K4 | L0 + ảnh | L0 + SAT_P1 (55) | không | chạy mới |
| K6 | L0 + vị trí đọc từ mô tả | L0 + {co_gan_bien, co_khu_do_thi} | không | chạy mới |
| K5 | L0 + cả năm dạng | V5 (= v5) | có | dùng lại dự đoán của v5 nếu md5 của 7 file đầu vào khớp `registry.csv`; không khớp thì chạy lại V5 |

- Tham số cố định của tuần 2 (`PARAMS_V4`).
- Hai kịch bản: `fold_don_vi_s42` và `fold_phuong`. Bậc trong sổ kết quả: `w4_2a_<mã>`.

**Phép so.** ΔR² = R²(Kk) − R²(L0), với k ∈ {1, 2, 3, 4, 5, 6}, ở mỗi kịch bản: **6 × 2 = 12 phép phân tích**.
- Báo kèm: ΔMAE thang gốc; ΔR²(Kk)/ΔR²(K5).
- Mức trùng giữa các dạng = tổng mức đứng riêng (K1, K2, K3, K4, K6) − ΔR²(K5). **Chỉ để mô tả**, không kiểm định.

**Quy tắc kết luận** (cho từng ΔR²):
- KTC nằm hẳn trên 0 → "có đóng góp khi đứng riêng".
- KTC chứa 0 → "không phân biệt được với 0".
- KTC nằm hẳn dưới 0 → "làm kém".

Báo riêng hai kịch bản.

**Giới hạn.**
- "Đứng riêng" chưa phải "đóng góp riêng phần"; không làm phép tách kiểu Shapley.
- Ở kịch bản phường chưa thấy, mức giá khu vực chỉ còn cấp quận; KTC rộng vì chỉ có 47 phường.

**Chi phí.** 12 lượt LightGBM 400 cây × 5 fold, ước 20–40 phút.
**Đầu ra.** `src/w4/w4_2a_thang_vi_tri.py`; `results/w4/w4_2a.csv`, `log_w4_2a.txt`.

---

## 2b. Vector mô tả thêm vào v6 (1 phép quyết định + 1 phép phân tích; dừng ở cổng (d))

### Chọn mô hình nhúng

Trong bộ nhớ đệm của máy (không tải thêm), máy chỉ có CPU:
- `dangvantuan/vietnamese-embedding`: PhoBERT-base, 768 chiều, 256 token, Apache-2.0, tách từ bằng `pyvi` (có sẵn).
- `BAAI/bge-m3`: 1.024 chiều, 8.192 token, MIT, chậm khoảng 4 lần.

Đã loại: `paraphrase-multilingual-MiniLM` (128 token), `phobert-large` (không phải mô hình nhúng câu, còn file chưa tải xong).

**Chọn `vietnamese-embedding` làm chính.**
- Luật chọn ghi trước: chạy thử 500 tin ngẫu nhiên (seed 42) của phần CV, trên văn bản đã che.
- Nếu hơn 20% số tin bị cắt ở 256 token, dùng `bge-m3`.
- Phép chạy thử là phép đo.

### Che nhãn trước khi nhúng

1. Ghép tiêu đề + " . " + mô tả, chuẩn hóa Unicode (NFC).
2. Thay mọi token có chữ số bằng `<số>`.
3. Che đơn vị tiền và diện tích:
   - tiền: tỷ, tỉ, ty, triệu, trieu, tr, nghìn, ngàn, đồng, đ, vnđ, vnd;
   - diện tích: m2, m², mét vuông, met vuong, ha, sào, công.
4. Che số viết bằng chữ đứng trong khoảng 3 từ quanh một đơn vị ở bước 3.
5. Giữ cụm mô tả giá không có con số ("giá rẻ"…).

**Cổng kiểm** (đạt cả bốn mới chạy phép thử):
- (a) 0 tin còn chữ số.
- (b) 0 tin còn đơn vị tiền hoặc diện tích.
- (c) Đếm tin còn số viết bằng chữ cạnh "giá" hoặc "diện tích"; lớn hơn 0 thì đọc từng tin và mở rộng luật.
- (d) **LLM đọc 50 tin đã che** (seed 42), ghi nhãn từng tin ("còn lộ giá", "còn lộ diện tích", "sạch"); phải có 0 tin lộ.
  - Rồi **xuất 10 tin ngẫu nhiên trong 50 tin đó** ra `cache/w4/2b_cong_d_10_tin.txt` (không vào git) để người dùng đọc lại.
  - **Dừng, chờ người dùng xác nhận cổng (d)** rồi mới nhúng toàn bộ và chạy phép thử.

**Phép đo bổ sung** (không là cổng): ridge trong từng fold, từ vector đã che dự đoán ln(diện tích) và ln(giá), so với vector của văn bản chưa che.

### Giảm chiều

PCA khớp trong từng fold, chỉ trên tin học; 32 thành phần; báo phương sai giữ lại; không chọn số chiều theo R².

### Phép thử

- **D-txt (phép quyết định):** (v6 + 32 cột PCA văn bản) − v6.
  - Tham số `V6_PARAMS`, s42.
  - Quy tắc giữ: KTC 95% của ΔR² nằm hẳn trên 0 **và** ΔR² ≥ 0,005.
  - **Nếu qua: gọi là v7, dùng v7 cho tập kiểm tra cuối ở tuần 6, không tinh chỉnh lại tham số.**
- **A-txt (phép phân tích):** (v2 + 32 cột PCA văn bản) − v2, tham số `PARAMS_V4`.
- **Đo thêm:** phân rã sai số giữa và trong đơn vị (G*) trên dự đoán ngoài fold của D-txt.

**Giới hạn.**
- 19 nhóm tài sản (38 tin) trải 2 fold ở s42.
- Văn bản dài hơn 256 token bị cắt; báo tỉ lệ.
- Tập kiểm tra cuối chỉ được nhúng ở tuần 6, chiếu bằng PCA khớp trên toàn phần CV.

**Chi phí.** Nhúng khoảng 43 nghìn văn bản trên CPU (số chính xác từ lần chạy thử); 1 lượt v6, 1 lượt v2; đọc 50 tin.
**Đầu ra.** `src/w4/w4_2b_*.py`; `results/w4/w4_2b_*`; vector để ở `cache/w4/`.

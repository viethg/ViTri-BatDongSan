# Kết quả vin2_d — phân tích sai số + khai phá đợt 1 trên c3 (05/12/2026, tab code)

Giao việc: [20261205_vin2_d.md](20261205_vin2_d.md); ước đoán ở `decision_log.md` điểm 442. Đã làm xong mục 1–3 và dừng ở đó. Chưa commit. Nhật ký: [NHAT_KY_vin2_d.md](../vin2/NHAT_KY_vin2_d.md) (các lựa chọn đã chốt **trước khi chạy** mục 3).

**Tóm tắt:** không ý nào qua luật giữ, nên **d_gop = c3** (MdAPE (ii) 5,72%). Hai ý cải thiện rõ trên (i) sửa nhưng chưa chắc trên (ii) là d6 (hàm mất mát L1) và d7 (làm sạch phần học). Hai ý làm kém rõ trên (ii) là d2 (giá căn so sánh, +0,88 điểm %) và d8 (thêm chung cư không phải V, +1,04 điểm %).

- **Script:** [d_chung.py](../../src/vin2/d_chung.py) (thư viện chung), [d_tap_do.py](../../src/vin2/d_tap_do.py) (dựng lại fold (i) sửa), [d_boc.py](../../src/vin2/d_boc.py) (mục 1), [d_sai_so.py](../../src/vin2/d_sai_so.py) (mục 2), [d_khai_pha.py](../../src/vin2/d_khai_pha.py) (mục 3), [d_danh_gia.py](../../src/vin2/d_danh_gia.py) (chấm).
- **Log:** [log_d.txt](../../results/vin2/log_d.txt).
- **Bảng:** [d_khai_pha.csv](../../results/vin2/d_khai_pha.csv) (Δ của từng ý), [d_khai_pha_chi_so.csv](../../results/vin2/d_khai_pha_chi_so.csv) (đủ chỉ số mọi cấu hình × 3 tập), [d_sai_so_c3.csv](../../results/vin2/d_sai_so_c3.csv), [d_sai_so_toa.csv](../../results/vin2/d_sai_so_toa.csv), [d_boc_ty_le.csv](../../results/vin2/d_boc_ty_le.csv).
- **Dự đoán từng tin:** [d_oof/](../../results/vin2/d_oof/).
- **Kỹ thuật:** một tiến trình, LightGBM `n_jobs=6`.
- **Kiểm tái tạo:** fold (i) sửa dựng lại cho dự đoán c3 **trùng tuyệt đối** với vin2_a. c3 chạy với `n_jobs=6` cho dự đoán (ii) cũng trùng tuyệt đối, và KTC [4,94; 6,70] khớp vin2_a.
- **Lưu ý:** tập (ii) được dùng lặp lại để chọn, nên mọi số dưới đây hơi lạc quan. Đánh giá thật sẽ làm trên dữ liệu cào.

## Mục 1. Sửa bóc tòa/tầng

| (16.378 tin) | vin2_a | Sau sửa |
|---|---|---|
| Có tòa cụ thể | 42,4% | **39,7%** (tòa hoặc cụm: 42,5%; chỉ có cụm trần: 2,8%) |
| Có tầng | 7,0% | 6,8% (tin có tầng 1–3: 147 → 126) |
| Mã căn đầy đủ | 2,1% | 1,9% |
| Bỏ "L81" đứng sau "view/nhìn/hướng/ngắm" | — | 0,4% tin (5,4% tin ở ĐT4) |

- **Cụm tòa:** S1, S2 ở ĐT1 và S1–S4 ở ĐT3 khi không có số phân tòa → ghi vào `cum_toa`. Giao việc chỉ nêu S2–S4 ở ĐT3; tôi đưa cả S1 vào vì cùng bản chất "không có phân tòa". Tòa có số phân tòa (vd. S2.17) → `cum_toa` lấy từ tiền tố (S2), để d1 co theo thứ tự tòa → cụm → phân khu.
- **Tầng 1–3:** chỉ giữ khi chữ "tầng" đứng ngay trước số, hoặc khi nằm trong mã căn có tòa.
- **Mẫu kiểm thêm:** [d_mau_kiem_toa_2.csv](../../results/vin2/d_mau_kiem_toa_2.csv) gồm 10 tin "T16" ở ĐT2 (có 18 tin đủ điều kiện) và 10 tin có tòa ở ĐT7 (có 62 tin). Đã che số tiền và số điện thoại.
- **Phạm vi dùng:** bản bóc mới chỉ dùng cho d1, d2 và mục 2. Fold (i) sửa vẫn giữ y như vin2_a.

## Mục 2. Sai số c3 trên (ii)

Toàn tập: 2.318 tin, MdAPE 5,72%, MdPE +1,22% (MdPE dương nghĩa là đoán cao hơn giá thật).

Cách đọc bảng: "đóng góp" là phần trăm tổng sai số (APE) mà nhóm chiếm. "Vượt" = đóng góp − tỉ lệ số tin, tính bằng điểm %. Dưới đây là 10 dòng "vượt" lớn nhất; đủ 38 dòng ở file.

| Chiều | Nhóm | n (% tin) | MdAPE | MdPE | Đóng góp (vượt) |
|---|---|---|---|---|---|
| tòa | không tòa | 1.318 (56,9%) | 6,50% | +1,93% | 63,4% (+6,6) |
| giá đoán | ngũ phân vị cao nhất | 464 (20,0%) | 7,77% | −1,66% | 26,3% (+6,3) |
| diện tích | ≥ 100 m² | 283 (12,2%) | 7,54% | −0,32% | 16,8% (+4,6) |
| phân khu | PK7 (ĐT2) | 371 (16,0%) | 7,86% | **+4,74%** | 19,9% (+3,9) |
| tháng | 02/2026 | 543 (23,4%) | 5,98% | +1,39% | 27,0% (+3,5) |
| phân khu | PK chưa có mã trong bảng mã tên (Hà Nội) | 84 (3,6%) | 8,32% | −1,11% | 5,8% (+2,2) |
| phân khu | gộp 2 phân khu < 30 tin | 35 (1,5%) | 11,88% | −5,10% | 3,5% (+2,0) |
| phân khu | PK15 (ĐT3) | 145 (6,3%) | 6,25% | +3,73% | 7,8% (+1,5) |
| phân khu | PK38 (ĐT13) | 75 (3,2%) | 9,91% | −4,56% | 4,4% (+1,2) |
| tỉnh | TP. HCM | 1.001 (43,2%) | 6,51% | +2,01% | 44,2% (+1,0) |

- **Tin có tòa** sai ít hơn hẳn: MdAPE 4,85% (MdPE +0,14%), so với 6,50% ở tin không tòa. Hà Nội 5,17%, TP. HCM 6,51%.
- **Phần dư nằm giữa các tòa trong cùng phân khu** (chỉ tin có tòa):
  - Trên (ii): **33,1%** phương sai phần dư (946 tin, 185 tòa, 19 phân khu). Sau hiệu chỉnh cho nhóm nhỏ (kiểu ω²) còn **18,4%**.
  - Trên (i) sửa (mô tả): 13,9%, hiệu chỉnh còn 6,4%.
  - Như vậy có phần sai số gắn với tòa, nhưng nhiều tòa chỉ có vài tin nên con số không chắc.

## Mục 3. Khai phá đợt 1

Δ MdAPE = (ý − c3), tính bằng điểm %, âm là tốt hơn. KTC 95% từ bootstrap theo cặp, 1.000 lần theo phân khu, seed 42. p Holm tính trên 8 ý (m = 8). Luật giữ một ý: cận trên KTC trên (ii) < 0 **và** Δ trên (i) sửa cũng âm.

| Ý | MdAPE (ii) | Δ (ii) [KTC] | p (Holm) | Δ (i) sửa [KTC] | MdAPE (i)∩(ii) / (i) | Ước đoán Δ (ii) | Giữ |
|---|---|---|---|---|---|---|---|
| c3 | 5,72% | — | — | — | 5,34% / 6,41% | — | — |
| d1 tòa | 5,64% | −0,08 [−0,47; +0,21] | 0,64 (1) | **−0,21 [−0,36; −0,05]** | 5,24% / 6,20% | −0,1 đến −0,4 | không |
| d2 giá căn so sánh | 6,60% | **+0,88 [+0,41; +1,42]** | <0,001 (<0,001) | −0,11 [−0,28; +0,04] | 5,24% / 6,30% | −0,2 đến −0,7 | không |
| d3 chỉ số tháng | 5,73% | +0,01 [−0,18; +0,21] | 0,87 (1) | +0,09 [−0,05; +0,17] | 5,37% / 6,50% | −0,1 đến −0,5 | không |
| d4 đặc điểm w5 | 5,71% | −0,02 [−0,33; +0,34] | 0,76 (1) | **−0,13 [−0,26; −0,02]** | 5,39% / 6,28% | −0,05 đến −0,3 | không |
| d5 văn bản | 5,88% | +0,15 [−0,29; +0,56] | 0,57 (1) | −0,15 [−0,25; +0,02] | 5,24% / 6,27% | −0,1 đến −0,5 | không |
| d6 hàm mất mát L1 | 5,58% | −0,14 [−0,45; +0,14] | 0,27 (1) | **−0,47 [−0,72; −0,31]** | 4,88% / 5,94% | −0,05 đến −0,3 | không |
| d7 làm sạch phần học | 5,56% | −0,16 [−0,46; +0,09] | 0,20 (1) | **−0,46 [−0,70; −0,27]** | 5,11% / 5,95% | −0,05 đến −0,3 | không |
| d8 thêm chung cư khác | 6,76% | **+1,04 [+0,56; +1,56]** | <0,001 (<0,001) | **+0,87 [+0,66; +1,11]** | 6,31% / 7,29% | −0,2 đến +0,3 | không |
| (phụ) d1pk: chỉ mức giá phân khu | 5,84% | +0,12 [−0,21; +0,42] | — | +0,00 [−0,10; +0,11] | 5,24% / 6,42% | — | mô tả |

**Gộp (d_gop):** không ý nào được giữ, nên d_gop = c3. Chỉ số của c3:

| Tập | n (phân khu) | MdAPE [KTC] | MdPE | PPE5 | PPE10 | PPE20 | MAPE |
|---|---|---|---|---|---|---|---|
| (ii) | 2.318 (21) | 5,72% [4,94; 6,70] | +1,22% | 44,8% | 73,6% | 93,9% | 7,83% |
| (i) sửa ∩ (ii) | 2.318 (21) | 5,34% [4,71; 6,07] | +0,18% | 47,7% | 76,0% | 94,5% | 7,30% |
| (i) sửa | 16.378 (36) | 6,41% [5,54; 7,40] | −0,04% | 40,8% | 67,9% | 90,2% | 14,53% |

Ước đoán gộp 4,6–5,3% (điểm 442): **sai**, vì không có gì để gộp.

Ghi chú từng ý:
- **d1:** d1pk (chỉ mức giá phân khu) không giúp gì; phần cải thiện trên (i) sửa đến từ cấp tòa và cụm tòa.
- **d2:** trên (ii) MdPE đổi từ +1,22% thành **−1,73%**, tức là chuyển sang đoán thấp. Giải thích có khả năng nhất là lệch giữa lúc học và lúc đoán:
  - Ở phần học, tin cần tính có tin so sánh "tươi", đăng ngay trước nó, nên mô hình học cách dựa nhiều vào giá so sánh.
  - Ở tháng 02–03, tin so sánh gần nhất đã cũ 1–2 tháng, vì phần học dừng ở 31/01, nên giá so sánh bị cũ và kéo dự đoán xuống.
  - Trên (i) sửa, nơi không có khoảng trống thời gian này, d2 giúp nhẹ (−0,11).
- **d3:** khử xu hướng theo chỉ số tháng (ngoại suy bằng mức tháng 01/2026) không đổi gì; MdPE trên (ii) vẫn +1,36%.
- **d4:** độ phủ w5 ở tập kiểm tra (ii): 91,6% tin có regex, 41,1% có LLM; 8,4% không có (thuộc `giu_lai` hoặc ngoài w5).
- **d5:** Δ không dưới −0,5 nên chưa cần chạy bộ kiểm rò rỉ.
- **d7:** bỏ 546 / 12.580 tin học (4,3%) ở (ii) và khoảng 520 tin mỗi fold ở (i) sửa.
- **d8:**
  - Thêm 57.907 tin (ii) hoặc 73.705 tin ((i) sửa) không phải V, cùng quận; đã bỏ 23.513 tin `giu_lai`.
  - Đã kiểm không phải lỗi code: khung đặc trưng chung, khi chỉ học trên tin V, cho đúng 5,721% như c3; phân bố các cột regex của tin V và tin không V tương đương.
  - Có lẽ kém vì tin không V không có đặc trưng vị trí cấp phân khu (cột OSM để trống), nên chỉ phân biệt được qua quận và cờ `la_v`. Đoán cao thêm: MdPE +2,52%.

## Ba nhận xét lớn về sai số còn lại

1. **Sai số dồn vào tin không có tòa và tin giá cao hoặc diện tích lớn.** Tin không tòa chiếm 57% số tin nhưng 63% tổng sai số (MdAPE 6,50% so với 4,85% ở tin có tòa). Ngũ phân vị giá đoán cao nhất và nhóm ≥ 100 m² có MdAPE 7,5–7,8% và bị đoán thấp. Mức tòa (d1) giúp trên (i) sửa nhưng chưa chắc trên (ii).
2. **Lệch theo thời gian và theo phân khu là phần lớn của sai số trên (ii), và các ý đợt này chưa xử lý được.**
   - c3 đoán cao +1,2% ở tháng 02–03; riêng PK7 (ĐT2) đoán cao +4,7%, PK15 (ĐT3) +3,7%.
   - Chỉ số tháng (giữ mức tháng cuối) không sửa được độ lệch này. Giá căn so sánh thì lệch ngược chiều vì tin so sánh bị cũ.
   - Hướng đáng thử ở đợt sau: dựng đặc trưng "tin so sánh" cho phần học với cùng độ trễ như lúc dự đoán (bỏ khoảng 1–2 tháng gần nhất), tức là mô phỏng đúng khoảng trống lúc đoán.
   - Dữ liệu cào mới (vin2_c) cũng sẽ lấp khoảng trống thời gian này.
3. **Hai thay đổi rẻ, d6 (L1) và d7 (làm sạch phần học), cải thiện ổn định trên (i) sửa** (khoảng −0,46 điểm %, KTC không chứa 0) và cùng chiều trên (ii) (−0,14 và −0,16), nhưng KTC trên (ii) chứa 0 vì chỉ có 21 cụm phân khu. Đây là những ứng viên gần qua luật nhất; nên chấm lại trên dữ liệu cào thay vì nới luật trên (ii).

## Việc ngoài phạm vi (ghi lại, không làm)

- Không chạy thêm tổ hợp mô tả nào (vd. d6 + d7), vì không ý nào được giữ.
- Bộ kiểm rò rỉ cho d5 chưa chạy (không cần theo luật).
- Một phân khu ở Hà Nội không có trong [ban_do_ten.csv](../../data/labels/vin/ban_do_ten.csv) nên chưa có mã PK. Bảng mã cần bổ sung.
- [log_d.txt](../../results/vin2/log_d.txt) có vài dòng thừa ở đoạn đầu, do một lần chạy kiểm d8 bằng script nháp có import `d_khai_pha` (không chạy mô hình nào ghi ra file).
- Không ghi `decision_log.md`, `CHI_MUC_PHEP_THU.md`, `results_summary.md`.

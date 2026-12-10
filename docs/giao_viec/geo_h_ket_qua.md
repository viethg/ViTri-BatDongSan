# Kết quả geo_h — H2 A1(b) với chọn cụm từ lồng trong fold, H1 thước đo A0 ở lần chia khác (06/12/2026, tab code 1)

Giao việc: [20261206_geo_h.md](20261206_geo_h.md). Nhật ký (cách làm chốt trước, chạy thử, tiến độ): [NHAT_KY_geo_h.md](../geo/NHAT_KY_geo_h.md). Ước đoán ghi trước ở `decision_log.md` điểm 451.

**Phạm vi:** nhà đất Đà Nẵng, chỉ phần CV (43.187 tin). Mô hình là LightGBM `V6_PARAMS` với `n_jobs` 2. KTC 95% tính bằng bootstrap theo cặp, 1.000 lần, rút theo nhóm của kịch bản, seed 42. Kịch bản S2 rút theo phường (47 nhóm) nên KTC rộng. Δ MdAPE tính bằng điểm %.

**Chạy:** runner nền chạy từ 02:07 đến 05:27 ngày 06/12, PID 18800. Xong 10/10 bước, không bước nào lỗi. RAM chưa lần nào xuống dưới 1,5 GB nên không phải chờ. Chi phí LLM 0,046 USD (cộng 0,001 USD lúc chạy thử). Không commit.

**Kiểm đường code:**
- Chọn cụm theo cách mới nhưng trên toàn phần CV thì ra đúng 2.000/2.000 cụm của `a1_cum_tu.csv`.
- Điểm Ridge của bản "đủ" (dùng toàn bộ từ vựng) khớp điểm đã lưu của geo_a, lệch 0.
- v7 và bản "đủ" chạy lại với `n_jobs` 2 cho dự đoán trùng hệt OOF cũ (`n_jobs` 6), lệch 0. Vì vậy so số cũ với số mới là hợp lệ.
- Ở lần chia 42, ΔR²(L3 − L1) khớp số điều phối ghi ở điểm 451.

## H2. A1(b) với 2.000 cụm chọn lồng trong từng fold ngoài

**Chọn cụm.** Mỗi fold ngoài chỉ khớp Ridge trên phần học của fold rồi lấy 2.000 cụm có |hệ số| lớn nhất. Bộ cụm đổi khá nhiều giữa các fold: mỗi fold chỉ có 77–82% số cụm trùng với 2.000 cụm cũ. Hợp 10 fold (S1 và S2) được 3.813 cụm khác nhau, trong đó 1.820 cụm chưa có nhãn. Các cụm này được gán nhãn bằng DeepSeek với **đúng prompt của a1a** (đọc nguyên văn từ file): gán được cả 1.820, không cụm nào phải xếp "khac" vì lỗi API. Số cụm mỗi nhóm khá đều giữa các fold, ví dụ vi_mo 269–308, dia_danh 677–723 ([h2_so_cum_nhom_fold.csv](../../results/geo/h2_so_cum_nhom_fold.csv)).

**Cũ và mới cạnh nhau.** Mọi bản đều so với v7. "Tỉ trọng" = ΔR² của bản / ΔR² của bản "đủ". "% trong" là phần mức tăng nằm trong đơn vị. Dấu * nghĩa là qua Holm theo ΔR², tính như A9 (họ 92 phép, thay 32 phép A1(b) cũ bằng 32 phép mới).

| Bản | S1 ΔR² cũ → mới [KTC mới] | S1 Δ MdAPE mới | S1 tỉ trọng cũ → mới | S1 % trong mới | S2 ΔR² cũ → mới [KTC mới] | S2 Δ MdAPE mới | S2 tỉ trọng cũ → mới |
|---|---|---|---|---|---|---|---|
| đủ (không phụ thuộc cách chọn) | +0,0173 → +0,0173* [+0,0130; +0,0225] | −0,60 | 100% | 33% | +0,0217 → +0,0217 [+0,0116; +0,0404] | −0,79 | 100% |
| **chỉ 2.000 cụm** | +0,0199 → **+0,0149*** [+0,0104; +0,0202] | −0,47 | 115% → **86%** | 22% | +0,0261 → **+0,0187** [+0,0078; +0,0389] | −0,50 | 121% → **86%** |
| chỉ vi_mo | +0,0047 → +0,0043* [+0,0024; +0,0065] | −0,10 | 27% → 25% | 3% | +0,0059 → +0,0054* [+0,0028; +0,0089] | −0,24 | 27% → 25% |
| chỉ dia_danh | +0,0064 → +0,0055* | −0,15 | 37% → 32% | ≈ 0% | +0,0049 → +0,0045 | −0,10 | 23% → 21% |
| chỉ cau_truc | +0,0034 → +0,0031* | −0,08 | 20% → 18% | 50% | +0,0049 → +0,0047 | −0,10 | 22% → 22% |
| chỉ tiep_thi | +0,0022 → +0,0022* | −0,04 | 13% → 13% | 46% | +0,0028 → +0,0016 | −0,01 | 13% → 7% |
| chỉ khac | +0,0061 → +0,0044* | −0,07 | 35% → 25% | 14% | +0,0066 → +0,0055 | −0,15 | 31% → 25% |
| chỉ phap_ly / chỉ tinh_trang | +0,0002 / +0,0008 | ≈ 0 | 1% / 5% | — | −0,0001 / +0,0000 | ≈ 0 | ≈ 0% |
| bỏ vi_mo | +0,0166 → +0,0168* | −0,56 | 96% → 97% | 33% | +0,0200 → +0,0205 | −0,79 | 92% → 95% |
| bỏ dia_danh | +0,0136 → +0,0144* | −0,55 | 78% → 83% | 37% | +0,0180 → +0,0190* | −0,72 | 83% → 88% |
| bỏ nhóm khác (cau_truc, phap_ly, tinh_trang, tiep_thi, khac) | +0,0160…+0,0174 → +0,0170…+0,0174* | −0,54…−0,64 | 92–100% → 98–100% | 33–34% | +0,0190…+0,0217 → +0,0201…+0,0217 | −0,77…−0,86 | 88–100% → 93–100% |

- **Chỉ có các bản "chỉ …" đổi đáng kể.** Bản "chỉ 2.000" giảm −0,0050 (S1) và −0,0074 (S2) R², và giờ **thấp hơn** bản "đủ" (86%). Như vậy dấu hiệu rò rỉ do chọn đặc trưng mà geo_a nêu ("chỉ 2.000" vượt "đủ") đã mất. Bản "chỉ khac" giảm −0,0017 / −0,0011, bản "chỉ dia_danh" giảm −0,0009 / −0,0004. Bản "chỉ vi_mo" gần như không đổi (−0,0004 / −0,0005).
- **Các bản "bỏ g" không giảm, còn tăng nhẹ** (+0,000 đến +0,001). Lý do: mỗi fold chọn nhóm g mới, và nhóm này chỉ phủ 77–82% số cụm của nhóm g cũ.
- **Δ MdAPE:** ở S1, các bản "bỏ g", "đủ" và "chỉ 2.000" qua Holm. Các bản "chỉ g" không qua (trước đây "chỉ dia_danh" qua, nay không). Ở S2, chỉ "bỏ dia_danh" qua Holm theo cả ΔR² lẫn Δ MdAPE; "chỉ vi_mo" qua Holm theo ΔR² (p 0,036). Mọi bản còn lại ở S2 không qua Holm vì chỉ có 47 nhóm.
- **Phân rã trong/giữa đơn vị:** mức tăng của "chỉ vi_mo" gần như toàn bộ nằm **giữa** đơn vị (tăng trong +0,0001, KTC chứa 0, ở cả S1 và S2). Mức tăng của "chỉ dia_danh" cũng vậy.
- Bảng đủ: [h2_S1_cu_moi.csv](../../results/geo/h2_S1_cu_moi.csv), [h2_S2_cu_moi.csv](../../results/geo/h2_S2_cu_moi.csv), [h2_S1_hieu.csv](../../results/geo/h2_S1_hieu.csv), [h2_S2_hieu.csv](../../results/geo/h2_S2_hieu.csv), Holm: [h2_holm.csv](../../results/geo/h2_holm.csv).

**Bộ kiểm rò rỉ ở S2.** Có 7 bản ΔR² > 0,02: đủ, bỏ vi_mo, bỏ cau_truc, bỏ phap_ly, bỏ tinh_trang, bỏ tiep_thi, bỏ khac. Bản "chỉ 2.000" nay chỉ +0,0187 nên không vào danh sách.
- **Quét từ vựng:** 85 cụm (trong các cụm đã chọn của 10 fold) khớp mẫu từ chỉ giá/tiền. Không cụm nào chứa chữ số. Nhiều nhất là nhóm tiep_thi (35 cụm, như "giá chỉ", "giá cực tốt"; hệ số âm), tiếp đến là tên riêng trùng chữ. Bỏ tiep_thi vẫn còn +0,0214. Danh sách: [h2_S2_kiem_quet.csv](../../results/geo/h2_S2_kiem_quet.csv).
- **Tin gần trùng:** 180 tin kiểm tra (0,4%) có tin học gần trùng. Ở 43.007 tin không gần trùng, mức tăng là +0,0200 đến +0,0216, gần bằng toàn bộ ([h2_S2_kiem_gan_trung.csv](../../results/geo/h2_S2_kiem_gan_trung.csv)).
- **Phép giả xáo văn bản** (6 bản "bỏ g"; bản "đủ" đã đạt ở geo_a): ΔR² từ −0,0004 đến +0,0000, cả 6 KTC đều chứa 0 → **đạt** ([h2_S2_kiem_gia.csv](../../results/geo/h2_S2_kiem_gia.csv)).

## H1. Thước đo A0 ở ba lần chia

Lần chia 42 là A0 (đọc lại OOF của geo_a). Lần chia 43, 44 cho S1, S3 dùng `fold_don_vi_s43`, `fold_don_vi_s44`. Với S2, hai lần chia phường mới tạo bằng `p1_lib.greedy_folds(phuong, seed=43|44, shuffle=True)`, tức cùng hàm đã tạo `fold_don_vi_s43..s46`: xáo thứ tự phường rồi đưa lần lượt vào fold đang ít tin nhất. Mỗi fold có 7.561–9.610 tin, 5–13 phường. Chỉ 17–19% cặp phường cùng fold ở lần chia gốc vẫn cùng fold ở lần chia mới. Lý do không dùng `sklearn GroupKFold`: hàm này chia đều số phường chứ không chia đều số tin, mà 47 phường có cỡ rất lệch. Bảng phường → fold: [h1_fold_phuong.csv](../../results/geo/h1_fold_phuong.csv). Hoán vị độ thưa của S3 và bootstrap vẫn dùng seed 42.

**MdAPE (%) của v8 (L5) và mức tăng của tọa độ + OSM so với mức giá khu vực (L3 − L1)**

| Kịch bản | Lần chia | MdAPE L1 | MdAPE L3 | MdAPE v8 | PPE10 v8 | ΔR²(L3 − L1) [KTC] | Δ MdAPE (L3 − L1) [KTC] |
|---|---|---|---|---|---|---|---|
| S1 có lịch sử giá | 42 | 16,85 | 13,39 | 12,84 | 40,7 | +0,045 [+0,034; +0,055] | −3,47 [−4,04; −2,92] |
| | 43 | 16,84 | 13,56 | 12,85 | 40,6 | +0,042 [+0,033; +0,052] | −3,28 [−3,77; −2,79] |
| | 44 | 17,25 | 13,60 | 12,82 | 40,6 | +0,047 [+0,036; +0,058] | −3,66 [−4,21; −3,08] |
| S3 còn 10% nhóm | 42 | 21,40 | 18,56 | 18,15 | 29,2 | +0,070 [+0,052; +0,092] | −2,84 [−3,76; −1,93] |
| | 43 | 21,17 | 18,36 | 17,78 | 29,8 | +0,057 [+0,041; +0,075] | −2,81 [−3,73; −1,94] |
| | 44 | 21,67 | 18,44 | 17,87 | 29,8 | +0,054 [+0,037; +0,075] | −3,23 [−4,10; −2,44] |
| S3 còn 2% nhóm | 42 | 28,13 | 24,05 | 23,89 | 22,3 | +0,200 [+0,151; +0,249] | −4,08 [−5,51; −2,71] |
| | 43 | 30,10 | 23,55 | 24,05 | 22,4 | +0,263 [+0,196; +0,335] | −6,56 [−8,13; −4,93] |
| | 44 | 29,17 | 23,19 | 23,46 | 23,0 | +0,200 [+0,145; +0,263] | −5,98 [−7,42; −4,59] |
| S2 khu chưa có tin | 42 | 31,01 | 15,89 | 14,93 | 35,3 | +0,468 [+0,143; +0,772] | −15,13 [−27,43; −6,68] |
| | 43 | 37,60 | 17,36 | 15,68 | 33,6 | +0,667 [+0,197; +1,182] | −20,24 [−40,18; −8,11] |
| | 44 | 32,53 | 16,09 | 14,89 | 35,3 | +0,520 [+0,153; +1,002] | −16,44 [−28,41; −8,00] |

**Phép chính:** xét giá trị điểm, thứ tự S1 < S3 10% < S3 2% < S2 của ΔR²(L3 − L1) **giữ ở cả ba lần chia** ([h1_thu_tu_giu.json](../../results/geo/h1_thu_tu_giu.json)).

**Thêm** (không thuộc luật đọc, để xem độ chắc): KTC của hiệu ΔR² giữa hai kịch bản kề nhau, bootstrap theo phường ([h1_thu_tu.csv](../../results/geo/h1_thu_tu.csv)).

| Bước | Lần chia 42 | 43 | 44 |
|---|---|---|---|
| S3 10% − S1 | +0,025 [−0,002; +0,050] | +0,016 [−0,017; +0,042] | +0,007 [−0,029; +0,033] |
| S3 2% − S3 10% | +0,130 [+0,041; +0,236] | +0,206 [+0,096; +0,366] | +0,145 [+0,049; +0,244] |
| S2 − S3 2% | +0,268 [−0,083; +0,557] | +0,404 [−0,005; +0,831] | +0,321 [−0,055; +0,800] |

Chỉ có bước từ 10% xuống 2% là có KTC không chứa 0 ở cả ba lần chia. Hai bước còn lại cùng dấu ở cả ba lần chia nhưng KTC chứa 0.

- Bảng đủ (L0 … L5, R², PPE10): [h1_bang.csv](../../results/geo/h1_bang.csv), [h1_thuoc_do_s43.csv](../../results/geo/h1_thuoc_do_s43.csv), [h1_thuoc_do_s44.csv](../../results/geo/h1_thuoc_do_s44.csv). Hiệu từng bậc: [h1_hieu_s43.csv](../../results/geo/h1_hieu_s43.csv), [h1_hieu_s44.csv](../../results/geo/h1_hieu_s44.csv).
- **Gần như toàn bộ phần tăng L3 − L1 khi dữ liệu thưa đến từ tọa độ, không từ OSM.** Ở S3 2%, tọa độ (L2 − L1) cho +0,193 / +0,251 / +0,205, còn OSM thêm sau tọa độ (L3 − L2) chỉ +0,007 / +0,013 / −0,006. MdAPE của L3 so với L2 đổi dấu giữa các lần chia (+0,85, −0,53, −0,40 điểm %). Ở S1, OSM sau tọa độ ổn định hơn: +0,011 đến +0,013.

## Ba nhận xét

1. **Lỗi chọn cụm chỉ làm lệch các bản "chỉ …", không đổi kết luận.** Khi chọn lồng, bản "chỉ 2.000" mất 0,005–0,007 R² và không còn vượt bản "đủ". Các bản "bỏ g" gần như không đổi. Nhóm vi mô vẫn nhỏ:
   - "chỉ vi_mo" đạt 25% mức tăng của văn bản ở cả S1 và S2;
   - bỏ vi_mo chỉ mất 3% (S1, +0,0173 → +0,0168) và 5% (S2);
   - nhóm tên địa danh vẫn lớn hơn: "chỉ dia_danh" 32% ở S1, bỏ dia_danh mất 17% (S1) và 12% (S2).
2. **Ngay cả cụm vi mô ("kiệt", "mặt tiền", "ô tô") cũng tác động giữa đơn vị, không trong đơn vị.** Phần trong đơn vị của "chỉ vi_mo" là 3%, KTC chứa 0. Văn bản thêm vào dự đoán chủ yếu theo kiểu nhận ra **khu vực** (đơn vị nào đắt hơn mức giá khu vực đã mã hóa), không phân biệt được hai lô trong cùng một đơn vị. Phần trong đơn vị của bản "đủ" (33% ở S1) đến từ các nhóm cấu trúc, tiếp thị (46–50% trong đơn vị), không từ vi_mo. Chưa kiểm: bộ phân loại kiệt/mặt tiền chưa đạt chuẩn (geo_a A1c), nên đây là đo qua chữ, không phải đo hiệu ứng vi mô thật.
3. **Thước đo A0 ổn định theo lần chia, trừ S2.**
   - v8 ở S1 có MdAPE 12,82–12,85% ở ba lần chia; S3 10% 17,78–18,15%; S3 2% 23,46–24,05%.
   - S2 dao động nhiều hơn: v8 14,89–15,68%, còn L1 (chỉ có mức giá cấp quận) R² 0,105–0,342. Nguyên nhân là lần chia quyết định phường lớn nào bị giữ lại để kiểm tra.
   - Vì vậy ΔR²(L3 − L1) ở S2 dao động +0,47 đến +0,67, KTC rộng gần ±0,5. Con số này đủ để nói "rất lớn", không đủ để nêu một con số chính xác.
   - Thứ tự điểm giữ ở cả ba lần chia. Tuy nhiên, phần chắc chắn theo KTC chỉ là: **lợi ích của tọa độ tăng rõ khi lịch sử giá còn 2%** (so với 10%). Ở 10%, lợi ích chưa tách được khỏi mức của S1.

## So với ước đoán (điểm 451)

| Ước đoán | Kết quả | Đánh giá |
|---|---|---|
| H1: thứ tự S1 < S3 10% < S3 2% < S2 của ΔR²(L3 − L1) giữ ở cả ba lần chia (tự tin cao) | Giữ ở cả 3/3 lần chia (giá trị điểm) | **Đúng.** Lưu ý: chỉ bước 10% → 2% có KTC không chứa 0; bước S1 → S3 10% và bước S3 2% → S2 cùng dấu nhưng KTC chứa 0 |
| H2: "chỉ 2.000 cụm" giảm 0,003–0,015 R² so với cũ | S1 −0,0050; S2 −0,0074 | **Đúng** (nằm trong khoảng, nửa dưới) |
| H2: phần của nhóm vi mô ≤ 40% mức tăng văn bản (tự tin trung bình) | "chỉ vi_mo" 25% (S1), 25% (S2); bỏ vi_mo mất 3% / 5% | **Đúng** |

**Số phép thử:**
- H2: 32 phép so (16 bản × S1, S2), 6 phép giả, quét từ vựng, kiểm gần trùng.
- H1: 48 mô hình mới (2 lần chia × 4 kịch bản × 6 bậc), 48 phép so từng bậc, 6 phép thứ tự. Lần chia 42 tính lại từ OOF cũ: 4 phép L3 − L1 và 3 phép thứ tự.

Ghi `decision_log.md`, `CHI_MUC_PHEP_THU.md`, `results_summary.md`: để điều phối.

**Giới hạn đã ghi trước khi chạy:**
- Điểm Ridge của tin học được tính từ 5 fold trong, nhưng tập cụm thì chọn trên toàn phần học của fold ngoài. Vì vậy điểm của tin học hơi lạc quan hơn điểm của tin kiểm tra. Giá của tin kiểm tra không lọt vào đâu cả. Nếu có lệch thì lệch về phía làm kém tin kiểm tra, tức là phía thận trọng.
- Phép giả xáo văn bản giữ tập cụm đã chọn từ văn bản thật, như a1b.

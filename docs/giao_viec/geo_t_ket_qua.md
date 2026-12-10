# Kết quả geo_t — hình thái công trình tại từng căn từ Google Open Buildings v3 (07/12/2026, tab code)

Giao việc: [20261207_geo_t.md](20261207_geo_t.md). Ước đoán, luật: `decision_log.md` điểm 478. Nhật ký: [NHAT_KY_geo_t.md](../geo/NHAT_KY_geo_t.md).
Phạm vi: phần phát triển geo_q (38.480 tin, 18 vùng); tập kiểm tra geo_q chỉ dùng ở T9.

## 1. Nguồn, dung lượng, giấy phép, độ phủ
- **Nguồn:** Google Open Buildings **v3, đa giác**, theo ô S2 cấp 4 (bucket `open-buildings-data`, thư mục `v3/polygons_s2_level_4_gzip/`).
- **Giấy phép:** CC BY 4.0 hoặc ODbL v1.0. Ghi nguồn: "Google Open Buildings v3".
- **Chọn ô:**
  - Có 5 ô phủ tọa độ tin, kể cả khi lệch ±150 m: 311, 313, 315, 317, 319.
  - Tổng **9,52 GB** (đo bằng HEAD trước khi tải), dưới trần 20 GB, nên tải cả 5 ô, không ô nào bị bỏ.
  - Mã ô S2 tự tính, đã kiểm: 278.718/278.718 dòng của ô 319 ra đúng mã.
- **Nơi tải:** `D:/geo_tam/open_buildings/`; riêng ô 319 (25 MB) nằm ở ổ C. Đường dẫn: [t0_tai.csv](../../results/geo/t0_tai.csv).
- **Đã xóa csv.gz của cả 5 ô** sau khi lọc và kiểm số dòng. Đây là ngoại lệ được phép trong T0.
- **Lọc:** chỉ giữ khối có tâm cách một tin ≤ 150 m.
  - Đọc 100,8 triệu dòng, giữ 4,05 triệu khối: 317 có 2,84 triệu, 313 có 0,70 triệu, 315 có 0,29 triệu, 311 có 0,23 triệu, 319 có 0.
  - RAM tiến trình lúc lọc ≤ ~1,1 GB. RAM lúc tính đặc trưng TP. HCM đạt đỉnh 1,65 GB, hơi vượt mục tiêu 1,5 GB.
- **Độ phủ.** "Khớp" = khối chứa điểm tin, hoặc khối gần nhất trong 15 m. Bảng gồm 44.407 tin (phát triển và kiểm tra, chỉ dùng tọa độ). Toàn bộ: [t1_do_phu.csv](../../results/geo/t1_do_phu.csv).

| Vùng | Số tin | Khớp | Chứa đúng điểm |
|---|---:|---:|---:|
| **Gộp** | 44.407 | **68,8%** | 21,7% |
| TP. HCM cũ | 10.473 | 80,0% | 28,6% |
| Bình Dương | 7.181 | 68,7% | 20,9% |
| Đăk Lăk | 4.645 | 65,2% | 16,0% |
| Hà Nội | 4.610 | 93,9% | 45,8% |
| Đồng Nai | 3.029 | 51,6% | 15,2% |
| Bà Rịa – Vũng Tàu | 2.593 | 52,4% | 12,1% |
| Hải Phòng | 1.484 | 89,1% | 15,4% |
| Bình Phước | 1.671 | **24,2%** | 4,8% |
| 10 vùng còn lại | 8.321 | 44–82% | 9–23% |

- Chỉ khoảng 1/5 số tin có điểm ghim rơi đúng vào một khối nhà. Phần lớn các tin còn lại ghim trên đường hoặc vỉa hè, và được khớp nhờ khối gần nhất. Khối đó có thể là nhà bên cạnh.

## 2. Đặc trưng (36 cột, 7 nhóm)
Quy ước chốt trước khi chạy, ghi ở đầu [t1_dac_trung.py](../../src/geo/t1_dac_trung.py).

| Nhóm | Số cột | Nội dung |
|---|---:|---|
| A | 7 | Cờ khớp; diện tích, chu vi, độ thuôn L/W, độ đặc, confidence của khối; góc giữa trục dài và đường |
| B | 5 | Khoảng lùi tới tim đường OSM; sát đường; cạnh gần đường là cạnh ngắn; mặt tiền thực; dài mặt tiền |
| C | 1 | Số khối chạm hoặc cách ≤ 0,5 m |
| D | 18 | Trong 30 / 60 / 120 m: số khối, trung vị và hệ số biến thiên diện tích, tỉ lệ phủ, độ thuôn trung bình, entropy hướng |
| E | 3 | Khoảng cách tới khối > 2.000 m²; số khối 150–400 m² không chung tường, và tỉ lệ của chúng |
| F | 1 | Khoảng cách tới khoảng trống ≥ 2.000 m² (cần chứa ô 40 × 40 m) |
| G | 1 | Diện tích khối / diện tích đất của tin |

Không đặc trưng nào dùng giá.

## 3. Bảng (a): CV phần phát triển, E++ + nhóm − E++
- GroupKFold 5 theo đơn vị; KTC bootstrap 1.000 lần theo đơn vị.
- MdAPE của nền E++: 25,64% (seed 42), 25,48% (seed 43).
- Δ MdAPE tính bằng điểm %; tiền/căn = Δ × giá trung vị 3,6 tỷ.
- Số đầy đủ: [t_bang.csv](../../results/geo/t_bang.csv).

| Ý | Δ MdAPE s42 [KTC 95%] | KTC sau Holm (8 ý) | ΔR² s42 [KTC] | Δ MdAPE s43 | Vùng tốt hơn ở (b) | Tiền/căn s42 | Kết luận |
|---|---|---|---|---:|---:|---:|---|
| A. Khối tại căn | +0,01 [−0,25; +0,27] | [−0,25; +0,27] | +0,0004 [−0,0002; +0,0011] | −0,05 | 9/18 | +0,2 tr | không đạt |
| B. Quan hệ với đường | +0,12 [−0,12; +0,37] | [−0,20; +0,44] | +0,0002 [−0,0004; +0,0008] | −0,08 | 8/18 | +4,2 tr | không đạt |
| C. Chung tường | −0,07 [−0,34; +0,20] | [−0,39; +0,25] | +0,0010 [+0,0002; +0,0017] | −0,20 | 7/18 | −2,6 tr | không đạt |
| **D. Hạt đô thị** | **−0,71 [−1,05; −0,37]** | **[−1,19; −0,27]** | **+0,0033 [+0,0023; +0,0045]** | **−0,59** | **11/18** | **−25,4 tr** | **đạt** |
| E. Khối lớn lân cận | −0,10 [−0,38; +0,18] | [−0,46; +0,26] | +0,0005 [−0,0006; +0,0015] | −0,22 | 8/18 | −3,5 tr | không đạt |
| F. Khoảng trống | −0,20 [−0,48; +0,05] | [−0,58; +0,15] | +0,0012 [+0,0005; +0,0019] | −0,17 | 9/18 | −7,1 tr | không đạt |
| G. Khối / diện tích đất | −0,05 [−0,35; +0,26] | [−0,40; +0,30] | +0,0008 [−0,0001; +0,0015] | −0,13 | 10/18 | −1,8 tr | không đạt |
| **Cả gói A–G** | **−0,54 [−0,89; −0,21]** | **[−1,00; −0,10]** | **+0,0029 [+0,0018; +0,0040]** | **−0,48** | **13/18** | **−19,5 tr** | **đạt** |

- Luật giữ (điểm 477/478), cả ba điều kiện:
  - KTC của cả Δ MdAPE và ΔR² không chứa 0 ở mức Holm, seed 42;
  - seed 43 cùng dấu;
  - ≥ 60% vùng tốt hơn ở (b), tức ≥ 11/18.
- A, B, C, E, F, G thua ở điều kiện thứ nhất. Riêng 6 nhóm này đều cùng dấu ở seed 43 nhưng Δ nhỏ.
- PPE10 (tỉ lệ tin sai ≤ 10%), seed 42: D +0,65 điểm %, gói +0,49 điểm %.
- **Ứng viên E+++ từ geo_t: nhóm D (18 cột).** Không lấy cả gói, vì luật ghép trong T9 (ghi trước) là dùng các nhóm đạt riêng.

## 4. Bảng (b): bỏ-một-tỉnh
- Học trên 17 vùng, chấm vùng còn lại; vùng bị bỏ không có mức giá khu vực.
- Kết quả: cả gói tốt hơn ở 13/18 vùng, nhóm D ở 11/18 vùng. Số đầy đủ: [t_bo_mot_tinh.csv](../../results/geo/t_bo_mot_tinh.csv).

| Vùng (tin phát triển) | MdAPE nền | Δ gói | Δ D |
|---|---:|---:|---:|
| TP. HCM cũ (10.473) | 52,0 | −2,14 | −2,54 |
| Bình Dương (5.903) | 35,5 | −2,23 | −2,39 |
| Đăk Lăk (3.976) | 69,8 | +1,45 | −6,57 |
| Hà Nội (3.882) | 73,4 | −2,02 | +0,20 |
| Đồng Nai (2.330) | 39,6 | −1,72 | −3,67 |
| Bà Rịa – Vũng Tàu (2.161) | 45,8 | −1,24 | −2,61 |
| Khánh Hòa (1.734) | 51,1 | +5,23 | +2,32 |
| Bình Phước (1.509) | 184,9 | −24,63 | +18,52 |
| Long An (1.204) | 37,0 | −1,14 | +1,08 |
| Hải Phòng (1.194) | 36,5 | −2,15 | −2,80 |
| Quảng Ninh (1.164) | 31,7 | −1,56 | −1,56 |
| Lâm Đồng (1.090) | 43,7 | +4,12 | +3,16 |
| Bình Thuận (913) | 52,2 | −2,28 | −2,68 |
| Tây Ninh (700) | 80,9 | −0,66 | −0,52 |
| 4 vùng < 120 tin | 37–70 | −18,4 đến +8,6 | −20,4 đến +4,7 |

- MdAPE nền ở (b) rất cao vì vùng bị bỏ không có mức giá khu vực. Δ ở vùng nhỏ và ở Bình Phước dao động lớn, nên không nên đọc riêng từng vùng.

## 5. Mô tả thêm (seed 42, cả gói; không dùng để giữ)
- Số đầy đủ: [t_mo_ta.csv](../../results/geo/t_mo_ta.csv).

| Phạm vi | Số tin | Δ MdAPE [KTC 95%] |
|---|---:|---|
| Gộp | 38.480 | −0,54 [−0,89; −0,21] |
| Nhà (không Đất) | 9.564 | −0,35 [−0,78; +0,03] |
| Đất | 28.916 | −0,63 [−1,00; −0,27] |
| Tin khớp khối | 26.393 | −0,20 [−0,50; +0,12] |
| Tin không khớp | 12.087 | **−1,62 [−2,59; −0,79]** |
| Nhà và khớp | 9.153 | −0,22 [−0,69; +0,08] |

- **Phép giả (kiểm thêm sau khi thấy số, không đổi kết luận):**
  - Xáo nguyên khối 18 cột D giữa các tin, rồi chạy lại CV seed 42.
  - Kết quả: Δ MdAPE **+0,12 [−0,15; +0,39]** điểm %, ΔR² −0,0002 [−0,0010; +0,0006].
  - Không cải thiện, nên lợi ích của D đến từ thông tin thật, không phải do có thêm cột.
  - Số: [t2b_kiem_them.csv](../../results/geo/t2b_kiem_them.csv).

## 6. T9: chấm chung trên tập kiểm tra geo_q (lần dùng thứ hai)
- **Điều kiện đủ lúc 05:24:07:** geo_t (a), (b) xong lúc 01:20, và geo_s đặt `tong` = `xong`.
- **Thành phần:**
  - geo_s: S1 và S3 "không đạt", S2 "loại (chưa kịp)" theo `s_bang.csv`, nên không có kỹ thuật nào.
  - geo_t: nhóm D.
  - **E+++ = E++ + D (18 cột).**
- **Giờ chấm:** ghi vào [t9_da_cham.txt](../../results/geo/t9_da_cham.txt) lúc **05:24:15**, trước khi dự đoán. Khóa md5 9650a1f6… không đổi.
- **Sự cố:**
  - Dự đoán đã ghi xong lúc 05:24, sau đó bước tính chỉ số lỗi (gọi `.median()` trên mảng numpy).
  - Sửa đúng dòng đó. Runner chạy lại lúc 05:27, thấy file giờ chấm nên **không dự đoán lại**, chỉ tính chỉ số từ đúng dự đoán đã lưu.
  - Mô hình và dữ liệu không đổi.
- **Đối chiếu:** dự đoán U và E++ ở T9 trùng tuyệt đối với dự đoán Q3 của geo_q (lệch lớn nhất 0).
- 5.927 tin, 1.437 đơn vị, toàn bộ ngoài TP. HCM cũ. KTC bootstrap 1.000 lần theo đơn vị.

| Phép so | MdAPE trước → sau | Δ MdAPE [KTC 95%] | ΔR² | Δ PPE10 | Tiền/căn |
|---|---|---|---:|---:|---:|
| **E+++ − E++** | 25,76% → 25,75% | **−0,01 [−0,64; +0,76]** | +0,0014 | +0,86 | −0,5 triệu |
| E+++ − U | 31,61% → 25,75% | −5,86 [−7,90; −3,95] | +0,0366 | +3,76 | −211 triệu |
| E++ − U (đối chiếu Q3) | 31,61% → 25,76% | −5,85 [−7,92; −3,95] | +0,0349 | +2,90 | −210 triệu |

- Theo vùng (E+++ − E++): 7/17 vùng âm. Bình Dương −0,84 [−1,84; +0,26]; Hải Phòng −2,88 [−6,25; −1,21]; Bà Rịa – Vũng Tàu +2,25 [−0,34; +4,21]; Hà Nội +0,48. Các vùng khác KTC rộng.
- Bảng đầy đủ: [t9_kiem_tra.csv](../../results/geo/t9_kiem_tra.csv). Tóm tắt máy: [t9_ket_luan.json](../../results/geo/t9_ket_luan.json).
- **Kết luận T9: nhóm D không cải thiện MdAPE trên tập kiểm tra.**
  - Δ ≈ 0, KTC chứa 0; PPE10 tăng nhẹ +0,86 điểm %.
  - KTC [−0,64; +0,76] vẫn chứa mức −0,6 đến −0,7 thấy ở CV. Vậy tập này không đủ để bác hẳn một lợi ích nhỏ, nhưng cũng **không xác nhận** lợi ích đó.

- **Phân tích sau (05:30, sau khi thấy T9; chỉ mô tả, dùng dự đoán CV đã lưu, không học lại):**
  - Lợi ích của D trong CV, tách theo TP. HCM cũ / ngoài. Số: [t_phan_tich_sau_hcm.csv](../../results/geo/t_phan_tich_sau_hcm.csv).

  | Seed | TP. HCM cũ (10.473) | Ngoài TP. HCM cũ (28.007) |
  |---|---|---|
  | 42 | −0,05 [−0,44; +0,50] | −0,83 [−1,29; −0,54] |
  | 43 | −0,02 [−0,45; +0,42] | −0,71 [−1,09; −0,42] |

  - Ở CV, lợi ích nằm gần hết ở ngoài TP. HCM cũ, đúng loại tin của tập kiểm tra. Vì vậy **không thể giải thích** T9 bằng khác biệt thị trường.
  - Hai khả năng còn lại, chưa kiểm:
    - (1) lợi ích CV ~−0,7 là thật nhưng nhỏ, và tập 5.927 tin có KTC ±0,7 nên thấy ra ~0 do dao động;
    - (2) CV lạc quan vì kết cấu khối nhà gần nhau trong không gian: fold theo đơn vị không tách vùng lân cận, nên D có thể giúp nhận ra "khu" đã thấy trong tập huấn luyện.
  - Muốn phân biệt (1) và (2): chạy CV theo khối không gian (vd. ô 2 km).

## 7. Ba nhận xét
1. **Lợi ích đến từ hạt đô thị quanh căn, không đến từ khối nhà tại căn.**
   - Nhóm D (mật độ, cỡ khối, độ phủ, độ thuôn, entropy hướng trong 30–120 m) đạt luật.
   - A (hình khối tại căn), B (mặt tiền, khoảng lùi), C (chung tường) gần 0.
   - Giả thuyết "khối tại đúng căn mang thông tin dưới cấp đơn vị" **không được ủng hộ**. Điều có ích là mô tả kết cấu khu xung quanh: dày hay thưa, nhà nhỏ hay lớn, quy hoạch hay tự phát.
2. **Phần lợi nằm ở tin không khớp khối và ở đất.**
   - Tin không khớp: −1,62 điểm %. Đất: −0,63.
   - Nhà có khối khớp: −0,22, KTC chứa 0.
   - Với nhà, diện tích, rộng × dài và vi mô hẻm đã có trong E++, nên hình khối không thêm gì. Với lô đất trống hoặc tin ghim xa nhà, kết cấu xung quanh thay cho thông tin mà dữ liệu tin không có.
3. **Không lặp lại trên tập kiểm tra (T9).** E+++ − E++ = −0,01 [−0,64; +0,76] điểm %. Nên đọc nhóm D là "có tín hiệu trong CV, chưa được xác nhận độc lập". Chưa đưa lên slide như một cải thiện.
   - Phân tích sau loại trừ giải thích "khác thị trường": lợi ích CV vốn nằm ở ngoài TP. HCM cũ.
   - Ổn định trong CV giữa các vùng lớn: trong 6 vùng ≥ 2.000 tin phát triển, gói tốt hơn ở 5 vùng.
   - Không dùng giá, nên không có đường rò rỉ giá.
   - Rủi ro còn lại là CV theo đơn vị chưa tách vùng lân cận (mục 6).

   - Chi tiết CV:
     - Ngoại lệ trong 6 vùng lớn là Đăk Lăk: gói +1,45, trong khi riêng D −6,57.
     - Mức cải thiện cùng cỡ ở hai seed: −0,71 / −0,59 cho D.
     - Phần lợi của D đã là phần thêm sau OSM của E++.

## 8. So với ước đoán điểm 478
| Ước đoán | Thực tế | Đánh giá |
|---|---|---|
| Độ phủ khớp 50–80%, thấp hơn ở ven đô | 68,8%; Bình Phước 24%, Lâm Đồng 44%, Hà Nội 94% | đúng |
| Cả gói −0,2 đến −1,0 | −0,54 (s42), −0,48 (s43) | đúng |
| A/B và D mạnh nhất | D −0,71 mạnh nhất; A +0,01, B +0,12 | đúng một nửa: D đúng, A/B sai |
| G gần 0 | −0,05, KTC chứa 0 | đúng |
| Gói đạt luật ~40% | đạt | đã xảy ra (xác suất ước 40%) |
| T9 E+++ − E++ 0 đến −1,5 | −0,01 [−0,64; +0,76] | trong khoảng nhưng sát đầu 0; thực chất không cải thiện |

## 9. Kiểm thêm, phép thử
- Phép giả D xáo: +0,12 [−0,15; +0,39] điểm %, đạt (KTC chứa 0). Hình: [fig_geo_t_nhom.png](../../figures/fig_geo_t_nhom.png).
- Số phép thử geo_t:
  - (a): 8 ý × 2 seed = 16;
  - (b): 8 ý × 18 vùng = 144 lần chấm, gộp thành 8 phép;
  - mô tả: 6 phạm vi × 8 ý;
  - phép giả: 1;
  - T9: 1 lần chấm (3 phép so);
  - phân tích sau: 2 (TP. HCM cũ / ngoài × 2 seed, chỉ mô tả).
  - Phép theo luật: 8 ý. Mô tả và kiểm thêm: 51.
- Runner: PID 21280, 00:21:57 → 05:27:33, không bước nào lỗi ở lần cuối (T9 lỗi lần 1 ở bước tính chỉ số, xem mục 6).
- Trạng thái: [t_trang_thai.json](../../results/geo/t_trang_thai.json) `tong` = `xong`.
- Tóm tắt máy: [t_tom_tat.md](../../results/geo/t_tom_tat.md).
- Chờ khóa việc nặng: T2b chờ khoảng 4 giờ (01:20 → 05:20) vì geo_s giữ khóa.

## 10. Giới hạn
- **Sai số nhận dạng:**
  - Open Buildings là sản phẩm của mô hình nhận dạng; ngưỡng confidence ≥ 0,65.
  - Nhà dính nhau thường bị gộp thành một khối hoặc tách sai, nên C (chung tường) và độ thuôn bị nhiễu.
  - Ảnh nguồn có niên đại khác nhau theo vùng, không khớp thời điểm rao (2025).
- **Khối không phải là lô đất.** Diện tích khối là diện tích mái, không phải diện tích đất hay sàn. G có giá trị cực đoan (tỉ lệ tới 93 lần) khi khối là cả dãy nhà hoặc chung cư.
- **Điểm ghim:** chỉ 21,7% tin rơi đúng vào khối. Phần còn lại khớp bằng khối gần nhất ≤ 15 m, có thể là nhà bên cạnh.
- **Đường OSM không có bề rộng.** "Sát đường" và mặt tiền dùng nửa bề rộng ước theo cấp đường.
- **Dữ liệu chỉ giữ 150 m quanh tin.** E và F bị chặn ở 150 m (NaN nếu không có trong vòng).
- **Kết quả là phân tích trên phần phát triển.** Tập kiểm tra geo_q đã dùng một lần ở Q3; T9 là lần thứ hai.

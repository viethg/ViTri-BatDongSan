# Kết quả geo_s — 3 kỹ thuật vị trí cấp căn tinh vi (tab code, 07/12/2026)

Giao việc: [20261207_geo_s.md](20261207_geo_s.md). Khai báo trước: `decision_log.md` điểm 477. Nhật ký chi tiết: [NHAT_KY_geo_s.md](../geo/NHAT_KY_geo_s.md).

- Phạm vi: chỉ phần phát triển 38.480 tin (18 vùng). Tập kiểm tra geo_q bị loại bằng cột id ở mọi lần đọc.
- **Không chạy S9** (T9 do tab geo_t làm).
- Runner [s0_chay.py](../../src/geo/s0_chay.py) chạy 00:21–05:23. PID lần lượt 1756 → 18132 → 19056 (khởi động lại 2 lần để chỉnh S2, xem mục 5). `results/geo/s_trang_thai.json`: `tong` = `xong`, không bước lỗi.

## 1. Bảng chính (so với E++, phần phát triển)

| Kỹ thuật | Seed | Δ MdAPE (điểm %) [KTC 95%] | KTC sau Holm | ΔR² [KTC 95%] | Δ PPE10 | Bỏ-một-tỉnh: vùng cải thiện ; không hại | Kết luận theo luật |
|---|---|---|---|---|---|---|---|
| S1 so sánh bằng attention (K = 20, chọn ở seed 42) | 42 | **−1,49** [−1,83; −1,17] | [−1,94; −1,12] | +0,0038 [+0,0021; +0,0058] | +1,5 | 4/18 ; 14/18 | **không đạt** (chỉ hỏng ở (b)) |
| | 43 | −0,89 [−1,17; −0,60] | | +0,0034 [+0,0019; +0,0055] | +1,1 | | |
| S3 bề mặt giá nhiều thang | 42 | +0,02 [−0,26; +0,30] | [−0,26; +0,30] | +0,0008 [−0,0000; +0,0016] | +0,1 | 3/18 ; 3/18 | **không đạt** |
| | 43 | −0,01 [−0,26; +0,27] | | +0,0006 [−0,0004; +0,0017] | −0,1 | | |
| S2 biểu diễn mạng đường | 42 | **+0,32** [+0,04; +0,61] | [+0,01; +0,64] | −0,0019 [−0,0026; −0,0012] | −0,2 | 10/18 ; 10/18 | **không đạt** (tệ hơn) |
| | 43 | +0,27 [+0,09; +0,58] | | −0,0017 [−0,0023; −0,0010] | −0,2 | | |

- MdAPE nền E++: 25,64% (seed 42), 25,48% (seed 43).
- Holm m = 3; p của mỗi kỹ thuật = max(p ΔMdAPE, p ΔR²), như tầng 2 geo_q. Mức Holm: S1 0,0167, S2 0,025, S3 0,05.
- **Không kỹ thuật nào đạt → không có E+++ từ geo_s** (cột `ket_luan` của [s_bang.csv](../../results/geo/s_bang.csv)).
- Nguồn khác: [s_bo_mot_tinh.csv](../../results/geo/s_bo_mot_tinh.csv), [s_kiem_tra.csv](../../results/geo/s_kiem_tra.csv). Hình: [fig_geo_s_ky_thuat.png](../../figures/fig_geo_s_ky_thuat.png).

Phép mô tả của S1 (không vào luật):

| Phép | Seed 42 | Seed 43 |
|---|---|---|
| S1 K = 40 (cấu hình không chọn) | −1,33 | −0,99 |
| Bản đơn giản (trung bình theo 1/khoảng cách, không attention) | −0,46 [−0,67; −0,27] | −0,42 |
| Attention − bản đơn giản | −1,03 [−1,32; −0,76] | −0,47 [−0,72; −0,22] |

## 2. Kiểm rò rỉ
- **Bộ đếm cấu trúc** (mọi fold và vùng, phải = 0, đều = 0):
  - đơn vị chung giữa học và chấm;
  - cặp so sánh nằm ngoài phần học;
  - cặp cùng đơn vị, cả lúc chấm và lúc tính lồng;
  - cặp lấy từ vùng bị bỏ.
- **Phép giả** (giá phần học xáo giữa các tin, giữ nguyên mô hình): S1 +5,61 [+4,96; +6,37], S3 +4,62 [+3,78; +5,57]. Cả hai tệ hơn rõ → mô hình không lấy được gì ngoài giá thật.
- **Tin gần trùng:** 0,27% tin chấm (104 tin) có tin phần học khác đơn vị trong 10 m, cùng diện tích ±2%, cùng loại. Trên 38.376 tin còn lại, S1 vẫn −1,49 [−1,78; −1,16] → lợi ích không đến từ tin đăng lại.
- **S2** không dùng giá. Véc-tơ được tính cho cả tin của tập kiểm tra, nhưng chỉ từ tọa độ (để T9 dùng được); không đọc giá của tập kiểm tra.

## 3. Nhận xét
1. **S1 là kỹ thuật duy nhất cải thiện rõ trong CV:** −1,49 điểm % ở seed 42 (KTC sau Holm không chứa 0), cùng dấu ở seed 43 (−0,89).
   - Phần lớn lợi ích đến từ attention, không phải từ việc thêm giá lân cận: bản trung bình theo khoảng cách chỉ được −0,4 đến −0,5. Điều này khớp với việc nhóm F (giá lân cận) của geo_q không đạt: lấy giá lân cận thô chưa đủ, phải chọn đúng tin giống căn cần đoán.
   - ΔR² nhỏ (+0,004, dưới ngưỡng 0,005 cho thành phần tốn kém trong `PROTOCOL.md`). Lý do: S1 học bằng loss Huber, nên cải thiện trung vị sai số nhiều hơn bình phương sai số.
   - Chênh giữa hai seed (−1,49 so với −0,89) lớn hơn độ rộng KTC → ước lượng điểm chưa ổn định; con số an toàn để trích là "khoảng −0,9 đến −1,5 điểm %".
2. **S1 không đạt chỉ vì (b), mà (b) gần như không đo được S1.** Vùng bị bỏ không có giá nào.
   - 9/18 vùng có < 0,5% tin chấm có tin so sánh trong 2 km từ vùng khác. Với các vùng này Δ = 0 theo cấu trúc, vì S1 có ô "không so sánh" nên đầu ra đúng bằng E++.
   - 6 vùng có ≥ 3% tin có tin so sánh: TP. HCM cũ −0,45, Bình Dương −0,58, Đồng Nai +0,05, Bà Rịa – Vũng Tàu +0,29, Long An +0,21, Đắk Nông 0. Ngay cả ở đây cũng chưa thấy S1 chuyển được sang tỉnh khác.
   - **Đề nghị điều phối:** luật "≥ 60% vùng có Δ < 0" gần như không thể đạt với kỹ thuật dựa trên giá. Nếu muốn đánh giá công bằng, có thể đọc (b) là "không hại" (S1: 14/18). Đổi luật là quyết định của điều phối và phải ghi là đổi sau khi thấy số. Nếu giữ luật, S1 không vào T9.
3. **S3 không thêm gì khi đã có E++, S2 làm tệ hơn.**
   - S3: Δ ≈ 0 ở cả hai seed. Mức giá phường và E++ đã mang thông tin "giá quanh đây"; ô 50–800 m không thêm gì. Ở bỏ-một-tỉnh, S3 làm hại mạnh ở vùng nhỏ (vd. Bình Phước +59, Đắk Lắk +34 điểm %), vì mọi mức ô thành mức chung, số tin = 0 — tổ hợp mô hình chưa thấy lúc học.
   - S2: +0,3 điểm %, KTC không chứa 0 theo hướng xấu, ΔR² âm ở cả hai seed. 32 cột véc-tơ không mang thông tin giá mà làm loãng các lần chia cây.
   - Bỏ-một-tỉnh của S2: 10/18 vùng âm nhưng dao động rất lớn ở vùng nhỏ (Ninh Thuận −19,6, Bình Phước −18,0, Hải Dương +7,3, Khánh Hòa +6,3); TP. HCM cũ +0,53. Không đáng tin.

## 4. So với ước đoán (điểm 477)
| Ước đoán | Thực tế | Đánh giá |
|---|---|---|
| S1 −0,3 đến −1,5 | −1,49 (seed 42), −0,89 (seed 43) | trong khoảng (seed 42 sát mép mạnh) |
| Attention hơn bản 1/khoảng cách 0 đến −0,5 | −1,03 (seed 42), −0,47 (seed 43) | seed 42 ngoài khoảng (mạnh hơn), seed 43 trong khoảng |
| S2 −0,1 đến −0,8 | +0,32 / +0,27 | sai (ngược dấu) |
| S3 −0,2 đến −1,2 | +0,02 / −0,01 | sai (yếu hơn) |
| ≥ 1 kỹ thuật đạt luật ~45% | 0 kỹ thuật đạt | không xảy ra. Riêng S1 đạt (a), hỏng ở (b) vì lý do cấu trúc nêu ở nhận xét 2 |
| S9 E+++ − E++ 0 đến −1,2 | không chạy (chuyển sang T9 của geo_t) | — |

**Số phép thử geo_s (tab đếm): 10.**
- 3 kỹ thuật theo luật, mỗi kỹ thuật gồm 2 seed CV và 18 vùng.
- 3 phép mô tả của S1: K = 40, bản đơn giản, attention − bản đơn giản (mỗi phép 2 seed).
- 2 phép giả.
- 1 kiểm tin gần trùng.
- 1 lần chạy thử S1 bị loại vì lệch giữa học và chấm (mục 5).

## 5. Giới hạn và lệch giao việc
- **S1:**
  - Thêm ô "không so sánh" vào softmax, cần cho căn không có tin so sánh trong 2 km.
  - Với hàng học, dự đoán E++ của tin so sánh dùng CV lồng hai lớp. Đây là sửa sau lần chạy thử nhỏ, trước khi chạy đủ dữ liệu: bản đầu cho α âm do mô hình của tin so sánh đã thấy y_i.
  - Hình trọng số attention chỉ vẽ khi S1 đạt → không vẽ. Trọng số 2 căn mẫu vẫn lưu trong `data/interim/geo_s/du_doan/S1_s42_f0.npz` nếu điều phối cần.
- **S2** (lệch vì giới hạn tính toán, quyết định trước khi có bất kỳ số nào của S2):
  - Thay đổi:
    - dùng SGD kiểu word2vec thay SparseAdam (chậm gấp 3);
    - chỉ giữ nút giao, nút bậc 2 được rút gọn;
    - chỉ giữ nút trong một đệm quanh tin. Đệm thu dần tới khi đồ thị ≤ 200 nghìn nút, để kịp trần 45 phút.
  - Đệm thực tế: 1.000 m cho 7 lãnh thổ, Hà Nội 500 m, TP. HCM + Bình Dương + Bà Rịa – Vũng Tàu 175 m. Chi tiết ở `results/geo/s2_bieu_dien.json`.
  - Không lãnh thổ nào bị bỏ; 0% tin thiếu véc-tơ.
  - Hệ quả: ở TP. HCM gộp, bước đi chỉ lan trong dải 175 m quanh tin → biểu diễn mang tính cục bộ hơn ở các vùng khác.
- **Bỏ-một-tỉnh:** nền E++ đoán rất lệch ở vùng chưa thấy (vd. Bình Phước MdAPE 185%, Hà Nội 73%). Đây là vấn đề của nền, không riêng geo_s. Vì thế Δ ở vùng nhỏ rất nhiễu.
- **Đếm vùng cải thiện:** bỏ qua |Δ| ≤ 0,01 điểm %, vì đó là nhiễu làm tròn float32 khi đầu ra S1 = E++. Cách đếm này chặt hơn luật, không lỏng hơn.
- **Khóa dùng chung:** `s_cham.py` giữ khóa liền tối đa 40 phút qua nhiều fold rồi nhả; S2 lấy khóa theo từng lãnh thổ.
  - S1 seed 43 mất 41 phút, phần lớn do chờ khóa.
  - geo_t (T2b) phải chờ khoảng 02:58–03:07.
- **Dữ liệu:** tin rao, giá rao, tọa độ do người đăng ghim (như geo_q).
- **File trung gian:** véc-tơ nút S2 nằm ở `D:/geo_tam/geo_s/`; dự đoán theo fold ở `data/interim/geo_s/du_doan/`. Không xóa file nào. Có một file cất riêng (đổi tên), xem nhật ký.

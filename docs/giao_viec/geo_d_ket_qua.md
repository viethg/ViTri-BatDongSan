# Kết quả geo_d: G1 ở ba thành phố — đường cong độ thưa + tách theo số tin cùng phường (phần CV, phân tích sau) — tab 3, 05/12/2026

Giao việc: [20261205_geo_d.md](20261205_geo_d.md). Ước đoán: `decision_log.md` điểm 447. Nhật ký: [NHAT_KY_geo_d.md](../geo/NHAT_KY_geo_d.md).
Phép thử: D1 (đường cong ở 4 bộ dữ liệu) và D2 (tách theo n). Số mô hình OOF mới: 44 với fold seed 42, cộng 88 ở phần đuôi (fold seed 43, 44). Tab này **không** ghi `decision_log.md`, `CHI_MUC_PHEP_THU.md`, `results_summary.md`.

## Điều phối cần biết trước

**1. TP. HCM và Hà Nội bộ HF không có tọa độ, OSM, ảnh.**
- Hai mô hình nền h2 và hn_nen chỉ có hai dạng vị trí: mức giá khu vực (quận → phường → đơn vị) và cờ `co_gan_bien`.
- Vì thế ở hai bộ này **K2, K3 không làm được**. K5 = K1 + `co_gan_bien`, nên K5 − K1 chỉ đo một cờ văn bản, **không đo đặc trưng không gian**.
- Đã làm đúng như giao việc ("làm với dạng có sẵn") và ghi rõ.

**2. Phương án thay thế: thêm TP. HCM bộ Kaggle** (có tọa độ từng tin, 28 cột OSM, 4 cột vi mô; đơn vị và fold như kg6/geo_c).
- Không tải gì mới. Mục đích là để G1 vẫn có câu trả lời ở TP. HCM.
- Các bậc:
  - L0 = họ B+D của kg6. Tương ứng L0 Đà Nẵng, vốn đã có cờ kiệt/mặt tiền và độ rộng đường.
  - K1 = L0 + mức giá phường.
  - K2 = L0 + tọa độ tin.
  - K3 = L0 + 28 cột OSM.
  - K5 = K1 + tọa độ + OSM + vi mô, tức (B+D,E+) của kg6.
- Bộ này nhỏ: 8.553 tin, chỉ một tháng. Đơn vị là đơn vị dựng theo đường gần nhất, không phải đơn vị theo tên đường như bộ HF.

**3. Đà Nẵng không chạy lại**, như giao việc.
- R², MdAPE, ΔR² lấy từ `results/w4/thua/`. KTC của ΔMdAPE tính lại từ OOF đã lưu.
- Tính lại ΔR² K5 − K1 kèm KTC thì **trùng** `duong_cong_thua.csv` ở cả 4 mức.
- Để tránh nạp tập kiểm tra cuối, không dùng `load_p1`: chỉ đọc `groups_p1`, `folds_p1` và cột `district_name` đã lọc theo id phần CV; y lấy từ OOF.

**4. Kiểm tương đương:**
- Kaggle K5 ở 100%: R² 0,8850, trùng kg6.
- TP. HCM K5 ở 100% so với OOF `h2` đã lưu: lệch lớn nhất 1e-16 (R² 0,7769).

**5. Phần đuôi** (người dùng bổ sung): chạy lại toàn bộ với fold seed 43 và 44.
- Mặt nạ độ thưa và bootstrap vẫn seed 42.
- Không có Đà Nẵng, vì chạy lại phải nạp cả tập kiểm tra cuối và đặc trưng ảnh. Việc này để điều phối quyết.

## D1. Đường cong độ thưa

Bảng dưới dùng fold seed 42. KTC 95% là bootstrap 1.000 lần theo nhóm đơn vị, seed 42.

| Bộ | Mức | Tin học mỗi fold | Tin kiểm tra ở phường không còn tin học | R² L0 / K1 / K5 | ΔR² K5 − K1 [KTC] | ΔMdAPE K5 − K1, điểm % [KTC] | ΔR² K1 − L0 |
|---|---|---|---|---|---|---|---|
| Đà Nẵng | 100% | 34.491–34.567 | 0% | 0,445 / 0,789 / 0,835 | **+0,046** [+0,036; +0,057] | −3,57 [−4,09; −3,01] | +0,343 |
| | 25% | 7.810–9.036 | 0,4% | 0,353 / 0,750 / 0,794 | +0,044 [+0,033; +0,056] | −2,59 [−3,21; −1,93] | +0,397 |
| | 10% | 3.178–4.377 | 3,2% | 0,295 / 0,687 / 0,757 | +0,070 [+0,052; +0,091] | −2,90 [−3,66; −2,03] | +0,393 |
| | 2% | 915–1.869 | 18,6% | 0,120 / 0,418 / 0,620 | **+0,201** [+0,152; +0,248] | −4,06 [−5,67; −2,52] | +0,299 |
| TP. HCM (Kaggle) | 100% | 6.709–7.019 | 0,4% | 0,721 / 0,829 / 0,885 | **+0,056** [+0,043; +0,071] | −3,91 [−5,07; −2,99] | +0,108 |
| | 25% | 1.459–1.579 | 2,3% | 0,670 / 0,793 / 0,853 | +0,061 [+0,047; +0,076] | −6,88 [−8,28; −5,33] | +0,122 |
| | 10% | 553–672 | 16,8% | 0,637 / 0,696 / 0,824 | +0,128 [+0,101; +0,157] | −7,60 [−9,90; −5,41] | +0,059 |
| | 2% | 119–158 | 61,6% | 0,610 / 0,610 / 0,761 | **+0,152** [+0,129; +0,178] | −9,14 [−11,78; −6,76] | −0,001 |
| TP. HCM (HF) | 100% | 204.584–205.256 | 2,2% | 0,559 / 0,777 / 0,777 | +0,0003 [−0,0001; +0,0008] | −0,03 [−0,07; +0,02] | +0,218 |
| | 25% | 43.492–48.769 | 9,2% | 0,542 / 0,737 / 0,737 | −0,0002 [−0,0009; +0,0005] | −0,04 [−0,10; +0,02] | +0,195 |
| | 10% | 18.200–20.623 | 24,0% | 0,519 / 0,719 / 0,720 | +0,0006 [−0,0002; +0,0015] | −0,03 [−0,10; +0,03] | +0,200 |
| | 2% | 3.197–4.160 | 61,2% | 0,440 / 0,599 / 0,599 | +0,0005 [−0,0009; +0,0019] | −0,11 [−0,19; −0,02] | +0,159 |
| Hà Nội (HF) | 100% | 180.305–182.247 | 6,9% | 0,547 / 0,746 / 0,746 | +0,0001 [−0,0006; +0,0006] | −0,02 [−0,06; +0,03] | +0,199 |
| | 25% | 40.635–46.474 | 21,4% | 0,528 / 0,712 / 0,715 | +0,0021 [+0,0001; +0,0049] | −0,13 [−0,30; −0,00] | +0,185 |
| | 10% | 13.499–19.176 | 38,5% | 0,507 / 0,681 / 0,681 | 0,0000 [−0,0018; +0,0015] | −0,01 [−0,09; +0,06] | +0,174 |
| | 2% | 2.518–3.782 | 75,3% | 0,425 / 0,401 / 0,401 | 0 (K5 = K1) | 0 | **−0,024** |

**TP. HCM (Kaggle), từng dạng so với L0 (ΔR²):**

| Mức | K1 mức giá | K2 tọa độ | K3 OSM | K5 tất cả |
|---|---|---|---|---|
| 100% | +0,108 | +0,137 | +0,145 | +0,164 |
| 2% | −0,001 | +0,023 | +0,139 | +0,151 |

Ở 2%, mức giá khu vực không còn giá trị, OSM giữ gần trọn, còn tọa độ trần thì mất phần lớn.

**Ổn định theo lần chia fold (đuôi).** K5 − K1 ở các fold seed 42 / 43 / 44:

| Bộ | Chỉ số | 100% | 25% | 10% | 2% |
|---|---|---|---|---|---|
| Kaggle | ΔR² | +0,056 / +0,054 / +0,059 | +0,061 / +0,066 / +0,058 | +0,128 / +0,103 / +0,124 | +0,152 / +0,148 / +0,131 |
| Kaggle | ΔMdAPE (điểm %) | −3,9 / −3,8 / −4,5 | −6,9 / −5,3 / −5,6 | −7,6 / −5,6 / −8,2 | −9,1 / −10,8 / −8,5 |

- Kaggle: mọi KTC ở mọi seed đều trên 0 (ΔR²) và dưới 0 (ΔMdAPE).
- TP. HCM HF: mọi |ΔR²| ≤ 0,004. KTC chỉ không chứa 0 ở mức 2% với seed 43 (+0,0040 [+0,0020; +0,0066]) và seed 44 (+0,0024 [+0,0003; +0,0047]).
- Hà Nội HF: KTC chỉ không chứa 0 ở 25% seed 42.
- K1 − L0 ở Hà Nội mức 2%: −0,024 / −0,008 / +0,032. Dấu đổi theo seed.

Hình: [fig_geo_d1_thua_ba_tp.png](../../figures/fig_geo_d1_thua_ba_tp.png). Bản đuôi: `fig_geo_d1_thua_ba_tp_s43.png`, `_s44.png`.

## D2. Tách theo n = số tin học cùng phường (mức 100%, fold seed 42)

k của cấp phường lấy từ bộ mã hóa (k = phương sai trong ÷ phương sai giữa trong `_shrink`; trung bình 5 fold):

| Bộ | k [min; max qua 5 fold] |
|---|---|
| Đà Nẵng | 1,9 [1,7; 2,0] |
| TP. HCM Kaggle | 0,4 |
| TP. HCM HF | 5,7 [5,4; 6,3] |
| Hà Nội HF | 4,2 [4,0; 4,7] |

**Δ sai số bình phương ln(giá/m²) của K5 − K1 theo nhóm n** (âm là tốt; trong ngoặc là trung vị n của nhóm). Năm nhóm Q1–Q5 chia theo ngũ phân vị:

| Bộ | n = 0 | Q1 | Q2 | Q3 | Q4 | Q5 | Q1/Q5 |
|---|---|---|---|---|---|---|---|
| Đà Nẵng | không có | −0,021 (299) | −0,028 (832) | −0,022 (1.630) | −0,022 (2.378) | −0,028 (3.231) | 0,73 |
| TP. HCM Kaggle | 30 tin: −0,777 [−1,900; −0,046] | −0,085 (29) | −0,073 (74) | −0,102 (118) | −0,141 (207) | −0,094 (297) | 0,90 (seed 43: 0,62; seed 44: 1,01) |
| TP. HCM HF | 5.604 tin: −0,0066 [−0,0128; +0,0006] | mọi |Δ| ≤ 0,0003, KTC chứa 0 | | | | | — |
| Hà Nội HF | 15.772 tin: −0,0007 [−0,0023; +0,0009] | mọi |Δ| ≤ 0,0005, KTC chứa 0 | | | | | — |

**ΔMdAPE (điểm %) theo nhóm, Q1 → Q5:**
- Đà Nẵng: −2,2; −2,7; −4,1; −3,5; −5,1.
- Kaggle: −2,2; −1,7; −5,2; −6,0; −4,8.

Lợi ích theo MdAPE **tăng** theo n, ngược với dạng k/(n+k).

Bảng đủ (KTC từng nhóm, MSE và MdAPE của K1, cột phụ K1 − L0): [d2_k_n.csv](../../results/geo/d2_k_n.csv). Hình: [fig_geo_d2_k_n.png](../../figures/fig_geo_d2_k_n.png); nhóm n = 0 của Kaggle nằm ngoài thang nên ghi bằng chữ trên hình.

## Ba nhận xét
1. **Ở nơi có dạng không gian, giá trị cộng thêm vào mức giá khu vực lớn dần khi dữ liệu giá thưa.**
   - Đà Nẵng: ΔR² +0,046 ở 100% → +0,201 ở 2%.
   - TP. HCM bộ Kaggle: +0,056 → +0,152. MdAPE giảm thêm từ 3,9 lên 9,1 điểm %. Kết quả ổn định qua 3 lần chia fold.
   - Cơ chế thấy được ở Kaggle: ở 2%, 62% tin kiểm tra nằm ở phường không còn tin học, nên mức giá khu vực gần như vô dụng (K1 − L0 ≈ 0). Trong khi đó OSM vẫn giữ +0,139 R² so với L0.
2. **TP. HCM và Hà Nội bộ HF không trả lời được G1, vì không có tọa độ hay OSM.**
   - K5 − K1 ở đây chỉ là cờ gần biển, ≈ 0 như dự kiến.
   - Điều đo được là mức giá khu vực mất giá trị nhanh nhất ở Hà Nội: K1 − L0 từ +0,199 (100%) xuống quanh 0 ở 2% (dấu đổi theo seed), khi 75% tin kiểm tra ở phường không còn tin học. Đây chính là chỗ đặc trưng không gian sẽ cần.
   - Muốn đo thật ở hai bộ này phải gắn tọa độ cho đơn vị:
     - TP. HCM: đã có đường có tên OSM trong `data/external/osm_kaggle/`.
     - Hà Nội: phải tải OSM.
   - Việc này là mở rộng phạm vi, để điều phối quyết.
3. **D2 không thấy dạng k/(n+k).**
   - k của cấp phường rất nhỏ (0,4–6) so với n (trung vị nhóm 29–3.231). Ở mức 100%, mức giá phường gần như không bị co về cấp trên, nên đường k/(n+k) phẳng về 0 từ n ≈ 10.
   - Δ đo được không giảm theo n: Q1/Q5 là 0,73 (Đà Nẵng) và 0,62–1,01 (Kaggle, qua 3 seed). Theo MdAPE, lợi ích còn tăng theo n.
   - Cách đọc: ở 100%, lợi ích của dạng không gian không đến từ "phường ít tin". Nó đến từ thông tin trong phường, khớp với geo_c (mức tăng nằm trong đơn vị). Lợi ích lớn ở D1 khi thưa đến từ phường hoặc đơn vị **mất hẳn** dữ liệu (n = 0), không phải từ co dần.
   - Nhóm n = 0 ở Kaggle có Δ lớn (−0,78) nhưng chỉ có 30 tin, 17 đơn vị.

**So với ước đoán (điểm 447):**

| Ước đoán | Kết quả |
|---|---|
| K5 − K1 ở TP. HCM, Hà Nội: +0,02–0,07 ở 100% và +0,10–0,25 ở 2% | **Đúng ở TP. HCM Kaggle** (+0,054–0,059 và +0,131–0,152, cả 3 seed). **Không kiểm được ở HF** vì không có dạng không gian; đo được ≈ 0. |
| D2: Δ giảm đơn điệu theo n, nhóm n nhỏ nhất gấp ≥ 3 lần nhóm n lớn nhất | **Sai** ở Đà Nẵng (0,73) và ở Kaggle khi xét các ngũ phân vị (0,62–1,01). Ở Kaggle, tỉ số chỉ đạt 4,4–8,3 khi tính cả nhóm n = 0, nhóm này có 17–30 tin. |

## Giới hạn
- Phân tích sau, chỉ trên phần CV. Mặt nạ độ thưa dùng một hoán vị (seed 42).
- Đà Nẵng chỉ có fold seed 42 và dùng cấu hình của đợt w4 (PARAMS_V4, K5 = V5 có ảnh). L0 của Kaggle khác L0 của Đà Nẵng về bộ cột.
- Bộ Kaggle nhỏ, khoảng một tháng; đơn vị dựng bằng đường gần nhất. Ở 2% chỉ còn 41 đơn vị học, nên KTC rộng.
- D2: các nhóm n gắn với cỡ phường, mà phường lớn và phường nhỏ khác nhau ở nhiều mặt (nội thành/ngoại thành). Δ theo n là mô tả, không phải quan hệ nhân quả.
- HF: ở Hà Nội mức 2%, K5 trùng K1 đến từng số, vì cờ `co_gan_bien` gần như không có ở Hà Nội.

## File
- Script:
  - [d_lib.py](../../src/geo/d_lib.py)
  - [d0_chay.py](../../src/geo/d0_chay.py): điều phối chạy nền, canh gác, phần đuôi
  - [d2_tong_hop.py](../../src/geo/d2_tong_hop.py): đối số `_s43`, `_s44` cho bản đuôi
- Kết quả:
  - [d1_thua_ba_tp.csv](../../results/geo/d1_thua_ba_tp.csv), [d2_k_n.csv](../../results/geo/d2_k_n.csv)
  - bản đuôi: `d1_thua_ba_tp_s43/_s44.csv`, `d2_k_n_s43/_s44.csv`
  - mô tả từng mức: `results/geo/d_muc/`
  - log: [d_log.txt](../../results/geo/d_log.txt), `d_log_tong_hop*.txt`
  - trạng thái: [d_trang_thai.json](../../results/geo/d_trang_thai.json) (`tong = xong`, không bước lỗi)
  - OOF: `results/geo/d_oof/*.parquet` (ngoài git)
  - chạy thử: `results/geo/d_thu/`
- Hình: [fig_geo_d1_thua_ba_tp.png](../../figures/fig_geo_d1_thua_ba_tp.png), [fig_geo_d2_k_n.png](../../figures/fig_geo_d2_k_n.png), cùng các bản `_s43`, `_s44`.
- Ghi chú chạy:
  - Runner đầu (pid 15020) đã ghi 20 OOF Kaggle rồi bị dừng để thêm phần đuôi.
  - Runner thứ hai (pid 1044) chạy phần còn lại và phần đuôi, mất 3.527 s, không bước nào lỗi.
  - Sau đó sửa hình D2 (nhóm n = 0 kéo giãn thang, nhãn trục lặp) và chạy tay lại phần tổng hợp.
- **Chạy lại (một dòng, từ thư mục gốc; bỏ qua phần đã có):** `C:\Users\ADMIN\miniconda3\python.exe src/geo/d0_chay.py`
- **Chỉ tổng hợp lại:** `C:\Users\ADMIN\miniconda3\python.exe src/geo/d2_tong_hop.py [_s43|_s44]`
- Chưa commit.

# Kết quả geo_i — S4 thành phố mới: học ở hai thành phố, định giá thành phố thứ ba chưa có tin nào (06/12/2026, tab 3)

Giao việc: [20261206_geo_i.md](20261206_geo_i.md). Ước đoán và luật đọc: [decision_log.md](../../decision_log.md) điểm 453. Nhật ký: [NHAT_KY_geo_i.md](../geo/NHAT_KY_geo_i.md).
Tất cả là **phân tích sau**, chỉ dùng phần CV của mỗi thành phố. Tập kiểm tra cuối chỉ được đọc cột `tap`/id để loại ra.

## 0. Tóm tắt
- **Chưa hiệu chỉnh** (cách a: không biết gì về thành phố đích): MdAPE 30,5–119,3% ở cả 12 ô. Mức giá chung của thành phố **không chuyển được**. Thêm OSM còn làm lệch mức nặng hơn ở Đà Nẵng: mô hình đoán cao khoảng gấp 2,2 lần, MdAPE 119,3%.
- **Hiệu chỉnh bằng trung vị phần dư trên 200 tin của thành phố đích** (cách b, phép chính): **OSM chuyển được ở 3/3 hướng**. T1 − T0 giảm MdAPE 12,88 / 5,54 / 5,44 điểm % (Đà Nẵng / TP. HCM / Hà Nội), KTC đều nằm dưới 0.
- **Giá nhà nước thêm vào sau OSM** (T3 − T1, cách b) chỉ đạt ở Hà Nội (−1,01 điểm %); Đà Nẵng và TP. HCM không phân biệt được với 0. Giá nhà nước **đứng riêng** (T2 − T0) có ích ở cả 3 hướng (−4,05 đến −4,87 điểm %), nhưng gần như trùng thông tin với OSM.
- Mô hình chuyển sang thành phố mới (T1/T3, cách b) đạt MdAPE 25,8–27,6%. T3 vẫn kém mô hình đủ đặc trưng học trong chính thành phố ở phường chưa thấy (S2) **8,7–10,2 điểm %**.

## 1. Thiết kế đã chạy (chốt trước khi chạy, không dừng để hỏi)
| Mục | Cách làm |
|---|---|
| Hướng | (TP. HCM + Hà Nội → Đà Nẵng), (Đà Nẵng + Hà Nội → TP. HCM), (Đà Nẵng + TP. HCM → Hà Nội) |
| Tập huấn luyện | Phần CV của hai thành phố nguồn. TP. HCM rút 150.000/256.354 tin, Hà Nội 150.000/227.281 (`default_rng(42)`, không lặp); Đà Nẵng dùng hết 43.187 tin. Học 300.000 tin khi đích là Đà Nẵng, 193.187 tin cho hai hướng còn lại. Không có cột chỉ thành phố |
| Chấm | Toàn bộ phần CV của thành phố đích: Đà Nẵng 43.187 tin / 2.973 nhóm đơn vị; TP. HCM 256.354 / 6.504; Hà Nội 227.281 / 4.576 |
| Mô hình | LightGBM `PARAMS_V4`, seed 42, `n_jobs` 3; mỗi ô chạy một lần |
| T0 = L0 | 21 cột đặc điểm BĐS chung. Đà Nẵng bỏ `co_mat_tien` vì bộ HF không có cột này |
| T1 = L0 + OSM | + 51 cột OSM chung. Bỏ `kc_bien_m`, `kc_bien_m_min` vì Hà Nội không có. **Không dùng x, y tuyệt đối** |
| T2 = L0 + giá nhà nước | + `ln_gia_nn`, `nn_nhieu_doan` (QĐ 59 Đà Nẵng; geo_f cho TP. HCM, Hà Nội). Tin không khớp bảng giá để trống. Đơn vị đã kiểm ở cả ba: ln(triệu đồng/m²) |
| T3 | L0 + OSM + giá nhà nước |
| Tâm thành phố (`kc_trung_tam_m`, đã tính sẵn ở geo_e/geo_g) | Đà Nẵng: trọng tâm đường OSM "Cầu Rồng"; TP. HCM: (10,7725; 106,6980), quận 1; Hà Nội: (21,0287; 105,8524), Hồ Hoàn Kiếm |
| (a) thô | Dự đoán dùng nguyên, chấm trên toàn phần CV đích |
| (b) hiệu chỉnh một số | 20 lần rút 200 tin ngẫu nhiên của thành phố đích (`default_rng(42)`). Mỗi lần cộng trung vị (y − dự đoán) trên 200 tin đó vào mọi dự đoán, rồi chấm trên phần còn lại; chỉ số là trung bình 20 lần. Mọi bậc dùng chung 200 tin của mỗi lần rút (so theo cặp). Giả định: **biết sơ bộ mặt bằng giá thành phố** qua 200 tin rao |
| KTC hiệu | Bootstrap 1.000 lần theo nhóm đơn vị của thành phố đích, seed 42. Ở (b), lần lặp i dùng lần rút thứ ⌊i/50⌋ (50 lần lặp cho mỗi lần rút), nên KTC gồm cả biến động do chọn 200 tin. "Đạt" = KTC 95% của Δ MdAPE nằm hẳn dưới 0 |
| Tham chiếu | OOF đã có ở S2 (phường chưa thấy, học trong chính thành phố đích); chỉ đọc lại, không chạy lại. Đà Nẵng: geo_e L0, K3 (L0 + OSM), L0 + giá NN, A0 L3 (đủ: + mức giá khu vực + tọa độ + OSM). TP. HCM, Hà Nội: geo_g L0, K3, K5 (đủ) và geo_f L0 + giá NN. Chấm trên toàn phần CV |

Ghi chú về cột: `kc_bai_tam_m` có ở cả ba thành phố nên được giữ theo luật giao việc, dù nghĩa khác nhau (Hà Nội: trung vị 6,0 km, là điểm bơi trong OSM, không phải biển). Danh sách cột đầy đủ nằm ở [i_cot.json](../../results/geo/i_cot.json).

## 2. Bảng chỉ số tuyệt đối ([i_bang.csv](../../results/geo/i_bang.csv))
MdAPE và PPE10 tính bằng %. Cột "(b) MdAPE" ghi trung bình 20 lần rút, trong ngoặc là khoảng nhỏ nhất – lớn nhất. "Lệch mức" là trung vị (y − dự đoán) ở cách thô.

| Đích | Bậc | (a) R² | (a) MdAPE | (a) PPE10 | Lệch mức | (b) R² | (b) MdAPE | (b) PPE10 |
|---|---|---|---|---|---|---|---|---|
| Đà Nẵng | T0 | 0,109 | 38,55 | 13,6 | +0,012 | 0,105 | 38,70 [37,72; 39,91] | 13,6 |
| Đà Nẵng | T1 | −0,485 | 119,30 | 3,3 | −0,785 | 0,625 | **25,82** [25,36; 26,83] | 21,1 |
| Đà Nẵng | T2 | 0,218 | 35,96 | 13,3 | +0,231 | 0,305 | 34,52 [34,18; 36,22] | 15,6 |
| Đà Nẵng | T3 | −0,254 | 102,14 | 4,3 | −0,704 | 0,631 | 26,10 [25,72; 26,75] | 20,6 |
| TP. HCM | T0 | 0,220 | 41,38 | 14,1 | −0,273 | 0,373 | 32,43 [32,15; 33,62] | 16,2 |
| TP. HCM | T1 | 0,409 | 35,59 | 11,8 | +0,325 | 0,520 | **26,89** [26,71; 27,21] | 19,5 |
| TP. HCM | T2 | 0,248 | 46,74 | 12,4 | −0,359 | 0,503 | 28,38 [28,21; 29,34] | 19,0 |
| TP. HCM | T3 | 0,514 | 30,47 | 15,8 | +0,188 | 0,534 | 27,37 [27,24; 27,71] | 19,2 |
| Hà Nội | T0 | 0,042 | 35,86 | 14,6 | +0,337 | 0,317 | 33,03 [31,99; 34,98] | 15,4 |
| Hà Nội | T1 | −0,273 | 46,08 | 5,9 | +0,597 | 0,490 | 27,59 [27,15; 28,83] | 19,3 |
| Hà Nội | T2 | 0,191 | 36,02 | 12,6 | +0,383 | 0,499 | 28,16 [27,85; 28,64] | 18,4 |
| Hà Nội | T3 | −0,075 | 42,79 | 7,4 | +0,534 | 0,522 | **26,58** [26,29; 27,28] | 19,8 |

Số hiệu chỉnh tính từ 200 tin khá ổn định: độ lệch chuẩn qua 20 lần rút là 0,026–0,045 (trên thang ln).

**Tham chiếu: học trong thành phố đích, S2** ([i_tham_chieu.csv](../../results/geo/i_tham_chieu.csv))

| Đích | L0 | L0 + OSM (K3) | L0 + giá NN | Đủ đặc trưng |
|---|---|---|---|---|
| Đà Nẵng | R² 0,388, MdAPE 30,88 | 0,785, 16,65 | 0,571, 23,23 | A0 L3: 0,810, **15,89** |
| TP. HCM | 0,549, 25,34 | 0,764, 18,08 | 0,684, 20,90 | K5: 0,773, **17,53** |
| Hà Nội | 0,545, 22,57 | 0,735, 18,21 | 0,673, 19,65 | K5: 0,746, **17,91** |

Số tham chiếu khớp các file nguồn: Đà Nẵng L0 0,3875 và K3 0,7853 = [e1_bang.csv](../../results/geo/e1_bang.csv); A0 L3 0,8102 = [a0_thuoc_do.csv](../../results/geo/a0_thuoc_do.csv); TP. HCM K5 0,7732 và Hà Nội K5 0,7459 = [g2_bang.csv](../../results/geo/g2_bang.csv).

## 3. Hiệu theo cặp ([i_hieu.csv](../../results/geo/i_hieu.csv))
**Cách (b), phép chính.** Δ MdAPE tính bằng điểm %; KTC 95% trong ngoặc vuông.

| Đích | So sánh | ΔR² | Δ MdAPE | Đọc |
|---|---|---|---|---|
| Đà Nẵng | T1 − T0 (OSM) | +0,520 [+0,459; +0,580] | **−12,88** [−15,03; −10,89] | đạt |
| TP. HCM | T1 − T0 | +0,147 [+0,117; +0,168] | **−5,54** [−7,03; −4,38] | đạt |
| Hà Nội | T1 − T0 | +0,173 [+0,134; +0,212] | **−5,44** [−7,21; −4,08] | đạt |
| Đà Nẵng | T3 − T1 (giá NN khi đã có OSM) | +0,006 [−0,005; +0,021] | +0,28 [−0,31; +0,81] | không phân biệt được với 0 |
| TP. HCM | T3 − T1 | +0,014 [−0,003; +0,030] | +0,48 [−0,12; +1,02] | không phân biệt được với 0 |
| Hà Nội | T3 − T1 | +0,031 [+0,024; +0,039] | **−1,01** [−1,72; −0,56] | đạt |
| Đà Nẵng | T2 − T0 (giá NN đứng riêng) | +0,200 [+0,145; +0,264] | **−4,18** [−6,33; −2,11] | đạt |
| TP. HCM | T2 − T0 | +0,130 [+0,112; +0,151] | **−4,05** [−4,86; −3,24] | đạt |
| Hà Nội | T2 − T0 | +0,182 [+0,153; +0,211] | **−4,87** [−6,81; −3,64] | đạt |

Ở cả 9 dòng, ΔR² và Δ MdAPE cho cùng một kết luận. Sáu dòng "đạt" có p bootstrap < 0,001, nên vẫn đạt sau Holm trên 9 phép chính. Hai dòng còn lại có p 0,348 (Đà Nẵng) và 0,092 (TP. HCM).

**Cách (a), thô, chỉ để mô tả.** T1 − T0: Đà Nẵng +80,75 điểm % [+74,31; +86,86], TP. HCM −5,78 [−8,18; −3,44], Hà Nội +10,22 [+9,19; +11,36]. T3 − T1: −17,16 / −5,13 / −3,29 (KTC đều nằm dưới 0). T2 − T0: −2,60 / +5,37 / +0,17. Ở cách thô, hiệu giữa các bậc chủ yếu phản ánh bậc nào tình cờ lệch mức giá ít hơn, không phản ánh khả năng xếp hạng giá trong thành phố.

## 4. Hình
[fig_geo_i_thanh_pho_moi.png](../../figures/fig_geo_i_thanh_pho_moi.png): MdAPE theo bậc cho ba thành phố đích. Cột nhạt là cách (a), cột đậm là cách (b). Đường nét đứt là tham chiếu S2 đủ đặc trưng trong thành phố; đường chấm là tham chiếu S2 L0 + OSM trong thành phố.

## 5. Ba nhận xét
1. **Mức giá chung của thành phố không chuyển được; 200 tin là đủ để sửa mức.** Ở cách thô, mức lệch tới 0,79 trên thang ln (Đà Nẵng T1: đoán cao khoảng 2,2 lần). Hướng lệch cũng đổi theo bậc: ở TP. HCM, T0 đoán cao còn T1 đoán thấp. Lý giải khả dĩ (chưa kiểm riêng): mô hình học quan hệ "đô thị dày thì giá cao" ở thang giá của TP. HCM/Hà Nội, rồi áp nguyên thang đó cho Đà Nẵng. Sau khi cộng một số tính từ 200 tin, MdAPE ở T1/T3 giảm còn 25,8–27,6%; số hiệu chỉnh dao động ít (độ lệch chuẩn ≤ 0,045). Vì vậy câu hỏi "cái gì chuyển được" chỉ có nghĩa khi đã cho biết mặt bằng giá của thành phố.
2. **Sau khi sửa mức, OSM chuyển được và là phần chuyển được lớn nhất.** T1 − T0 giảm 5,4–12,9 điểm % ở cả 3 hướng. Mức giảm lớn nhất ở Đà Nẵng: thành phố nhỏ, cấu trúc giá theo khoảng cách tới trung tâm/biển rõ, và L0 chuyển sang đó gần như vô dụng (T0 (b) R² chỉ 0,105). Dù vậy, thứ chuyển được chỉ là một phần. T1 (b) vẫn kém mô hình L0 + OSM học trong chính thành phố (S2) 9,2 / 8,8 / 9,4 điểm % (Đà Nẵng / TP. HCM / Hà Nội). Ở TP. HCM và Hà Nội, T1 (b) còn kém cả **mô hình L0 trong thành phố** (26,89 so với 25,34; 27,59 so với 22,57). Nói cách khác, học trong thành phố chỉ với đặc điểm BĐS, không có thông tin vị trí, vẫn tốt hơn mô hình mang từ thành phố khác sang dù có bản đồ. Đà Nẵng là ngoại lệ (25,82 so với 30,88).
3. **Giá nhà nước có ích khi đứng riêng nhưng không làm cầu nối mức giá giữa các thành phố.** Ở cách (b), T2 − T0 giảm 4,0–4,9 điểm % ở cả 3 hướng, tức giá nhà nước mang thứ hạng giá đường trong thành phố đích. Nhưng khi đã có OSM, nó chỉ thêm được ở Hà Nội (−1,01 điểm %). Ở cách thô, giá nhà nước **không** sửa được mức: T2 − T0 ở TP. HCM còn tăng sai số 5,37 điểm %. Lý do là tỉ lệ giá rao trên giá nhà nước khác hẳn giữa các thành phố: trung vị giá rao chia trung vị giá nhà nước là khoảng 2,8 ở Đà Nẵng (86,0/30,6), 1,2 ở TP. HCM (127,3/103,7), 2,4 ở Hà Nội (239,1/100,9). Đây là tỉ số của hai trung vị tính trên hai tập tin khác nhau (giá nhà nước chỉ có trên tin khớp bảng), nên chỉ là số xấp xỉ. Mô hình học tỉ lệ khoảng 2,5 từ Đà Nẵng + Hà Nội rồi áp cho TP. HCM nên đoán cao (lệch mức −0,359).

## 6. So với ước đoán điểm 453
| Ước đoán | Thực tế | Đánh giá |
|---|---|---|
| Cách thô: MdAPE ≥ 30% ở cả ba hướng (trung bình) | 30,47–119,30% ở mọi ô; thấp nhất là TP. HCM T3 30,47 | **đúng** (TP. HCM T3 sát ngưỡng) |
| T1 − T0 (b): −2 đến −10 điểm %, KTC không chứa 0 ở ≥ 2/3 hướng (thấp – trung bình) | −12,88 / −5,54 / −5,44; đạt 3/3 | **đúng về dấu và số hướng đạt**; độ lớn đúng ở 2/3 hướng, Đà Nẵng vượt khoảng |
| T3 − T1 (b): −1 đến −6 điểm % ở ≥ 2/3 hướng (thấp) | +0,28 / +0,48 / −1,01; đạt 1/3 (Hà Nội, sát cận dưới của khoảng) | **sai** |
| T3 kém tham chiếu S2 trong thành phố ≥ 3 điểm % (trung bình) | So với tham chiếu đủ đặc trưng: +10,21 / +9,84 / +8,67 điểm % | **đúng** (kém nhiều hơn ước đoán) |

**Luật đọc 453:**
- "Bản đồ OSM chuyển được sang thành phố chưa có tin": T1 − T0 (b) đạt ở 3/3 hướng → **đạt**. Kèm điều kiện: phải biết mặt bằng giá thành phố (200 tin), và vẫn kém học trong thành phố khoảng 9 điểm %.
- "Bảng giá nhà nước là cầu nối mức giá giữa thành phố": T3 − T1 (b) đạt ở 1/3 hướng → **không đạt**. Cách (a) cũng cho thấy giá nhà nước không sửa được mức giá chung (nhận xét 3).
- Không hướng nào bị loại vì thiếu cột: cả 3 hướng đều đủ 21 + 51 + 2 cột chung.

## 7. Giới hạn
- Chỉ có 3 thành phố, và hai trong số đó rất lớn. Thành phố "mới" ở đây là thành phố trong cùng bộ dữ liệu và cùng thời gian đăng, nên chưa đại diện cho tỉnh nhỏ.
- Mỗi ô chạy một lần (một lần rút nguồn, seed 42). KTC chỉ gồm biến động do nhóm đơn vị của thành phố đích và do chọn 200 tin; chưa gồm biến động do rút 150.000 tin nguồn hay seed của mô hình.
- Không tinh chỉnh tham số cho bài toán chuyển thành phố; `PARAMS_V4` giữ nguyên. Cách hiệu chỉnh (b) chỉ dịch mức, không co giãn thang. Nếu thang giá khác giữa các thành phố (nhận xét 1), cách hiệu chỉnh hai số (dịch + giãn) có thể tốt hơn. Chưa thử vì nằm ngoài giao việc.
- Bảng giá TP. HCM, Hà Nội lấy từ bản chép lại (geo_f), không phải văn bản gốc.

## 8. Số phép thử, file
- 12 mô hình (3 hướng × 4 bậc); 18 phép so (3 hướng × 3 cặp × 2 cách), trong đó 9 là phép chính (cách b). Chạy thử nhỏ (5.000 tin/nguồn, 20 cây) ở `results/geo/i_thu/`, không dùng cho kết quả.
- Code: [i_lib.py](../../src/geo/i_lib.py), [i1_du_lieu.py](../../src/geo/i1_du_lieu.py), [i2_mo_hinh.py](../../src/geo/i2_mo_hinh.py), [i3_tong_hop.py](../../src/geo/i3_tong_hop.py), runner [i0_chay.py](../../src/geo/i0_chay.py).
- Kết quả: [i_bang.csv](../../results/geo/i_bang.csv), [i_hieu.csv](../../results/geo/i_hieu.csv), [i_tham_chieu.csv](../../results/geo/i_tham_chieu.csv), OOF ở [i_oof/](../../results/geo/i_oof/), nhật ký [i_log.txt](../../results/geo/i_log.txt), trạng thái [i_trang_thai.json](../../results/geo/i_trang_thai.json) (`tong` = `xong`, không bước lỗi; runner chạy 09:00–09:06, PID 30004).
- Hình được vẽ lại 2 lần sau khi runner chạy xong (chỉ sửa nhãn đè nhau, dấu thập phân; [i_hieu.csv](../../results/geo/i_hieu.csv) giống hệt từng byte).
- Chưa ghi `decision_log.md`, `results/CHI_MUC_PHEP_THU.md`, `results_summary.md` (phần của tab điều phối). Không commit.

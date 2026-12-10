# Kết quả geo_n — sai số theo %, theo tiền; bảng nguồn × tình huống (06/12/2026, tab code)

Giao việc [20261206_geo_n.md](20261206_geo_n.md); `decision_log.md` điểm 465. **Đây là phép đo, không phải phép thử**: không học mô hình mới, chỉ đọc dự đoán ngoài fold đã lưu và bảng có sẵn; chỉ phần CV. Không thêm phép thử nào.
Nhật ký, cách chạy, phép kiểm: [NHAT_KY_geo_n.md](../geo/NHAT_KY_geo_n.md). Bảng chính: [n_bang_slide.csv](../../results/geo/n_bang_slide.csv) (251 dòng, cột `phan` = a…e). Đo điểm cho mọi OOF: [n1_tien_tat_ca.csv](../../results/geo/n1_tien_tat_ca.csv) (462 file). Code: [n_lib.py](../../src/geo/n_lib.py), [n1_tien.py](../../src/geo/n1_tien.py), [n2_bang.py](../../src/geo/n2_bang.py), [n3_hinh.py](../../src/geo/n3_hinh.py).

**Cách tính.** Giá cả căn = exp(y) × diện tích (triệu đồng). Sai số tiền của một tin = |exp(dự đoán) × diện tích − giá cả căn|; báo **trung vị** (triệu đồng/căn). Hiệu tiền giữa hai mô hình = **hiệu hai trung vị**, không phải trung vị của hiệu. KTC 95%: bootstrap 1.000 lần theo nhóm của tình huống (S1, S3: nhóm đơn vị; S2: phường), seed 42, so theo cặp — cùng cách rút với `a_lib.danh_gia`.

**Đối chiếu (đạt, không phải dừng).** MdAPE tính lại khớp [a0_thuoc_do.csv](../../results/geo/a0_thuoc_do.csv) (24 ô), [g2_bang.csv](../../results/geo/g2_bang.csv) (50 ô), [d1_thua_ba_tp.csv](../../results/geo/d1_thua_ba_tp.csv) (56 ô), lệch lớn nhất 7e-15 điểm %. KTC bootstrap trùng KTC đã ghi trong a0, d1, g2. Δ MdAPE phần (c) khớp 33 ô của các bảng nguồn (a2, e1, f2, j1, tuần 3), lệch lớn nhất 4e-15.

## Giá cả căn trung vị (phần CV)
| Bộ | Số tin | Giá cả căn trung vị | Diện tích trung vị | Nguồn diện tích |
|---|---|---|---|---|
| Đà Nẵng (HF) | 43.187 | 9.640 triệu đồng | 107 m² | `df_scope_p1.parquet`, cột `area` |
| TP. HCM (HF) | 256.354 | 8.600 triệu đồng | 74 m² | `df_scope_hcm.parquet`, cột `area` |
| Hà Nội (HF) | 227.281 | 13.400 triệu đồng | 56 m² | `df_scope_hn.parquet`, cột `area` |
| TP. HCM (Kaggle) | 8.553 | 7.400 triệu đồng | 144 m² | `kg_scope.parquet`, cột `Area`, `Price` (triệu đồng) |

## (a) Đà Nẵng, thang A0 (V6_PARAMS)
MdAPE (%) [KTC] · PPE10 (%) · sai số tiền trung vị (triệu đồng/căn) [KTC].

| Tình huống | L0 đặc điểm BĐS | L1 + mức giá khu vực | L3 + tọa độ + OSM | L5 v8 |
|---|---|---|---|---|
| S1 đủ lịch sử giá | 28,2 [26,7; 29,5] · 19,5 · 2.712 | 16,9 [16,3; 17,6] · 31,8 · 1.534 [1.410; 1.675] | 13,4 [12,9; 13,9] · 39,4 · 1.234 [1.138; 1.353] | 12,8 · 40,7 · 1.172 |
| S3 còn 10% | 31,8 · 17,6 · 2.946 | 21,4 · 24,7 · 1.914 | 18,6 · 29,1 · 1.666 | 18,1 · 29,2 · 1.602 |
| S3 còn 2% | 34,3 · 15,9 · 3.142 | 28,1 · 18,9 · 2.660 | 24,1 · 22,3 · 2.242 | 23,9 · 22,3 · 2.183 |
| S2 khu mới | 30,4 · 17,9 · 2.924 | 31,0 [22,0; 43,6] · 18,3 · 2.949 | 15,9 [15,0; 16,9] · 33,5 · 1.432 | 14,9 · 35,3 · 1.363 |

Hiệu L3 − L1 (thêm tọa độ + OSM): S1 −3,5 điểm % [−4,0; −2,9], PPE10 +7,6, tiền −300 triệu [−356; −247]; S3 10% −2,8 / +4,4 / −248; S3 2% −4,1 / +3,4 / −419; S2 −15,1 điểm % [−27,4; −6,7] / +15,2 / −1.518 triệu [−2.924; −514]. L5 − L3 (thêm mô tả): −0,5 / −0,4 / −0,2 (KTC chứa 0 ở 2%) / −1,0 điểm %. Đủ các hiệu L1 − L0, L3 − L0 và KTC: bảng chính, `phan = a`.

## (b) Bốn bộ, đường cong độ thưa (Δ = K5 − K1, thêm tọa độ + OSM)
MdAPE và KTC lấy từ d1 (Đà Nẵng, Kaggle) và g2 (`tap = tat_ca`; TP. HCM, Hà Nội HF); tiền tính từ OOF.

| Bộ | 100% | 25% | 10% | 2% |
|---|---|---|---|---|
| Đà Nẵng | 17,47 → 13,90; −3,57 [−4,09; −3,01]; −294 triệu | 18,68 → 16,09; −2,59; −218 | 21,31 → 18,41; −2,90; −263 | 28,45 → 24,39; −4,06 [−5,67; −2,52]; −394 |
| TP. HCM Kaggle | 24,00 → 20,09; −3,91; −272 | 29,93 → 23,05; −6,88; −418 | 34,07 → 26,47; −7,60; −798 | 42,77 → 33,63; −9,14 [−11,78; −6,76]; −911 |
| TP. HCM HF | 17,28 → 17,00; −0,28 [−0,43; −0,14]; −26 | 18,67 → 18,28; −0,40; −36 | 19,53 → 19,01; −0,52; −59 | 23,88 → 23,21; −0,67 [−1,30; +0,03]; −68 |
| Hà Nội HF | 18,07 → 17,31; −0,76 [−1,19; −0,41]; −91 | 19,62 → 18,54; −1,08; −145 | 20,64 → 19,23; −1,41; −180 | 26,33 → 23,60; −2,73 [−3,75; −1,72]; −406 |

K3 − K1 ở S2 (OSM không mức giá so với mức giá khu vực): Đà Nẵng −14,95 điểm % [−27,04; −6,28], −1.520 triệu (tính từ OOF tuần 4, không có trong d1/g2); TP. HCM −0,82 [−1,46; −0,34], −83 triệu; Hà Nội −1,17 [−1,73; −0,67], −106 triệu; Kaggle **chưa đo**.
Lưu ý: K5 của Đà Nẵng ở d1 là v5 (có cả ảnh); số Đà Nẵng ở (b) thuộc họ PARAMS_V4 nên khác (a) (vd. K1 100% 17,47 so với L1 16,85).

## (c) Nguồn × tình huống (Đà Nẵng)
Δ MdAPE điểm % [KTC] · Δ tiền triệu đồng/căn [KTC] (hiệu hai trung vị). (i) = đứng riêng so với L0; (i\*) = so với L1 vì không có bản so với L0; (ii) = thêm vào khi đã có tọa độ + OSM. Đọc: "giúp" = KTC Δ MdAPE nằm dưới 0.

| Nguồn | S1 (i) | S1 (ii) | S2 (i) | S2 (ii) |
|---|---|---|---|---|
| Tọa độ | −13,98 [−15,39; −12,57] · −1.393 [−1.541; −1.239] | −0,01 [−0,11; +0,09] · −10 [−20; +7] | −12,36 [−16,12; −8,20] · −1.258 | −0,26 [−0,50; −0,01] · −9 [−34; +11] |
| OSM | −14,72 [−16,15; −13,30] · −1.481 | −1,13 [−1,42; −0,80] · −94 [−131; −59] | −14,23 [−18,62; −9,77] · −1.474 | −3,42 [−6,20; −1,36] · −304 [−596; −142] |
| Ảnh vệ tinh 10 m | −14,07 [−15,47; −12,69] · −1.427 | −0,07 [−0,22; +0,04] · −11 [−27; +4] | −12,67 [−16,00; −9,00] · −1.288 | −0,18 [−0,66; +0,40] · −17 [−62; +49] |
| Ảnh vệ tinh 0,6 m | chưa đo | +0,03 [−0,15; +0,22] · −2 [−26; +19] (nền v4) | chưa đo | chưa đo |
| SatCLIP | (i\*) −2,51 [−3,08; −2,01] · −215 | −0,08 [−0,24; +0,05] · −11 (nền L1 + OSM) | (i\*) −14,10 [−25,62; −6,12] · −1.442 | −0,38 [−1,21; +0,46] · −9 (nền L1 + OSM) |
| GeoCLIP | (i\*) −2,61 [−3,23; −2,11] · −231 | −0,05 [−0,20; +0,08] · −13 (nền L1 + OSM) | (i\*) −13,37 [−24,57; −4,67] · −1.297 | −0,24 [−1,20; +0,96] · −6 (nền L1 + OSM) |
| Bảng giá đất nhà nước | −7,30 [−8,67; −6,11] · −686 | −0,21 [−0,38; −0,04] · −20 [−39; −0,1] (nền v5) | −7,65 [−9,91; −5,36] · −724 | +0,00 [−0,32; +0,39] · +9 (nền v5) |
| Giá đơn vị lân cận (J2) | chưa đo | +0,10 [−0,10; +0,29] · +12 | chưa đo | −0,53 [−1,18; −0,06] · −35 [−83; +0,1] |
| Nội dung mô tả | chưa đo | −0,55 [−0,78; −0,33] · −62 [−88; −41] | chưa đo | −0,96 [−1,47; −0,57] · −69 [−105; −32] |

Bản so với L1 cho tọa độ, OSM, bảng giá đất (để đặt cạnh SatCLIP/GeoCLIP): S1 −2,34 / −3,46 / −1,91; S2 −11,71 / −14,86 / −4,30 điểm % (bảng chính, `cach = i_L1`). TP. HCM, Hà Nội HF có thêm (i) tọa độ, OSM, bảng giá đất ở S1 và S2 (đều "giúp", Δ từ −2,9 đến −7,8 điểm %) và bảng giá đất trên nền K1 (−0,12 đến −0,59): bảng chính, `bo = hcm/hn`.

**Ô chưa đo (12) và file đã tìm:**
- Ảnh 0,6 m (i) S1, S2; (ii) S2: `results/w2/oof_p1/w3_t9_*` chỉ có trên nền v4, chỉ `fold_don_vi_s42`; `results/w3/t9_anh06.csv`, `log_t9_anh06.txt`.
- SatCLIP, GeoCLIP (i) so với L0, S1 và S2: `results/geo/a_oof/a2_*`, `a2_mo_hinh.csv` (chỉ trên nền L1).
- Giá đơn vị lân cận (i) S1, S2: `results/geo/j_oof/` (J1, J2 chỉ trên nền L3; `j_du_L0_*` là phần dư L0 để dựng J2, không phải mô hình), `j1_bang.csv`.
- Nội dung mô tả (i) S1, S2: `results/geo/a_oof/a1_*` (nền v7/L3), `results/w2/oof_p1/w4_2b_*` (v7 = v6 + văn bản), `results/geo/e_oof/v8*`.
- (b) Kaggle K3 − K1 ở S2: `results/geo/d_oof/kg_*` (chỉ chia theo đơn vị), `d1_thua_ba_tp.csv`, `results/geo/c_oof/`, `g2_bang.csv` (chỉ TP. HCM, Hà Nội).

## (d) Thành phố mới
Không có dự đoán theo tin cho bản hiệu chỉnh (geo_i), geo_k, geo_m (`k_o/`, `m_o/` chỉ lưu thước đo) → **quy đổi gần đúng: MdAPE × giá cả căn trung vị của thành phố đích**. Đo trên 462 OOF có dự đoán theo tin, sai số tiền thật / quy đổi gần đúng có trung vị 0,95 (Đà Nẵng), 1,02 (TP. HCM HF), 0,94 (Hà Nội), 0,96 (Kaggle) → bản gần đúng thường cao hơn số thật khoảng 5%.

| Đích, n tin tại chỗ | A mượn + hiệu chỉnh theo quận | B tự học tại chỗ | C mượn rồi học thêm |
|---|---|---|---|
| Đà Nẵng, 200 | 23,7% · ≈2.284 triệu | 22,2% · ≈2.138 | 21,3% · ≈2.052 |
| Đà Nẵng, 1.000 | 23,2% · ≈2.241 | 16,8% · ≈1.623 | 17,2% · ≈1.655 |
| Đà Nẵng, 20.000 | 23,8% · ≈2.293 | 12,8% · ≈1.234 | 12,9% · ≈1.247 |
| TP. HCM, 200 | 22,5% · ≈1.937 | 26,7% · ≈2.293 | 22,9% · ≈1.971 |
| TP. HCM, 1.000 | 21,4% · ≈1.843 | 20,9% · ≈1.794 | 20,5% · ≈1.765 |
| TP. HCM, 20.000 | 21,4% · ≈1.838 | 16,9% · ≈1.455 | 17,2% · ≈1.479 |
| Hà Nội, 200 | 27,6% · ≈3.697 | 25,9% · ≈3.471 | 23,4% · ≈3.141 |
| Hà Nội, 1.000 | 27,1% · ≈3.630 | 20,1% · ≈2.691 | 20,3% · ≈2.726 |
| Hà Nội, 20.000 | 26,8% · ≈3.590 | 16,7% · ≈2.237 | 17,1% · ≈2.290 |

Đủ các mức n = 200, 500, 1.000, 2.000, 5.000, 20.000, KTC và geo_k (H0/H1/H2 theo n): bảng chính, `phan = d`. Dự đoán **thô** của geo_i (mượn mô hình, chưa hiệu chỉnh) có theo tin nên tính được tiền thật: vd. Đà Nẵng T1 (+ OSM) MdAPE 119,3%, 10.651 triệu/căn — mức giá lệch hẳn khi chưa hiệu chỉnh.

## (e) Độ chính xác tọa độ (geo_c, TP. HCM Kaggle)
Δ MdAPE của "tọa độ + OSM (+ vi mô hẻm)" so với tọa độ xáo, khi dịch tọa độ ngẫu nhiên trong bán kính R. Họ nền B+D (là L0 của Kaggle ở geo_d):

| R (m) | 0 | 10 | 25 | 50 | 100 | 200 | 500 |
|---|---|---|---|---|---|---|---|
| Δ MdAPE (điểm %) | −1,57 [−2,22; −1,04] | −1,58 | −1,46 [−2,05; −0,92] | −1,25 [−1,84; −0,74] | −0,91 [−1,46; −0,42] | −0,43 | −0,08 |
| Phần còn lại so với R = 0 | 100% | 101% | 93% | 80% | 58% | 28% | 5% |
| Δ tiền gần đúng (triệu đồng/căn) | −116 | −117 | −108 | −93 | −67 | −32 | −6 |

Họ nền B (ít đặc điểm hơn): −2,65 ở R = 0, còn 62% ở 100 m, 14% ở 500 m. KTC chỉ có ở R = 0, 25, 50, 100 m (bảng nguồn).

## Hình nháp
- [fig_geo_n_bon_tinh_huong.png](../../figures/fig_geo_n_bon_tinh_huong.png): Đà Nẵng, 4 tình huống, cột L1 ("không có thông tin vị trí từ bản đồ") và L3 ("có tọa độ + OSM"), MdAPE kèm KTC, ghi MdAPE và tiền/căn (tỷ đồng) trên đầu cột.
- [fig_geo_n_bon_bo.png](../../figures/fig_geo_n_bon_bo.png): Δ MdAPE (K5 − K1) theo mức 100 → 2%, 4 bộ, thanh KTC.
- [fig_geo_n_nguon.png](../../figures/fig_geo_n_nguon.png): nguồn × {đủ lịch sử, khu mới} × {đứng riêng, thêm vào}; xanh = giúp, xám = không phân biệt được với 0, khung nét đứt = chưa đo; dấu \* = so với L1 (chú thích phải đặt ở chân slide).

## Ca biên
1. **Hai họ tham số.** Cách (i) so với L0 chỉ có ở họ PARAMS_V4 (tuần 4/geo_e; `e_oof` L0, K2, K3 trùng hẳn `w4_2a_*`); cách (ii) chủ yếu ở họ V6_PARAMS (geo_a). Mỗi hiệu tính trong một họ; MdAPE nền giữa các cột vì thế khác nhau (L0: 28,79 so với 28,18).
2. **SatCLIP, GeoCLIP:** không có bản trên nền L0 → ghi bản trên nền L1 (dấu \*). Cách (ii) dùng nền L1 + OSM (chưa có tọa độ), vì geo_a không chạy bản trên nền tọa độ + OSM.
3. **Bảng giá đất (ii):** nền K5 = v5 (L1 + tọa độ + OSM + ảnh), PARAMS_V4. Ở S1 KTC tiền chạm sát 0 (−0,1 triệu).
4. **Nội dung mô tả (ii) = L5 − L3:** L5 (v8) có thêm 2 cờ `co_gan_bien`, `co_khu_do_thi` ngoài văn bản.
5. **Ảnh 0,6 m:** chỉ S1, trên nền v4 (tuần 3).
6. **Khu mới (S2) có 47 phường** → KTC rộng (vd. L1 [22,0; 43,6]). Ở S2 "mức giá khu vực" chỉ còn cấp quận nên L1 ≈ L0; cột xanh "không có thông tin vị trí từ bản đồ" ở hình 1 vẫn có mức giá quận.
7. **Dấu của Δ MdAPE và Δ tiền có thể ngược nhau** khi cả hai gần 0 (ảnh 0,6 m: +0,03 điểm % nhưng −2 triệu) vì hiệu tiền là hiệu hai trung vị trên thang khác (tin giá cao nặng hơn). Cả hai đều không phân biệt được với 0.
8. **Ô "+0,00 điểm %"** trên hình nguồn: giá trị +0,004.
9. **Hình 2:** Đà Nẵng có tọa độ cấp đơn vị và K5 gồm cả ảnh; TP. HCM, Hà Nội HF có tọa độ cấp đơn vị; Kaggle có tọa độ từng tin. Nên ghi ở chú thích slide.
10. Hình chỉ có Đà Nẵng ở bảng nguồn; số TP. HCM, Hà Nội của (c) nằm trong bảng chính.

## File đã ghi
`src/geo/n_lib.py`, `n1_tien.py`, `n2_bang.py`, `n3_hinh.py`; `results/geo/n_bang_slide.csv`, `n1_tien_tat_ca.csv`, `n1_doi_chieu.csv`, `n2_doi_chieu_c.csv`, `n_log.txt`, `n2_chay.out`; `figures/fig_geo_n_*.png` (3); `docs/geo/NHAT_KY_geo_n.md`; báo cáo này. Không ghi `decision_log.md`, không commit.

## Bổ sung (06/12 tối, theo `decision_log.md` điểm 466)
Code mới: [n4_luat.py](../../src/geo/n4_luat.py) (tô theo luật gốc), [n5_ngau_nhien.py](../../src/geo/n5_ngau_nhien.py) (học L1/L3 ở chia ngẫu nhiên), [n6_bang_ngau_nhien.py](../../src/geo/n6_bang_ngau_nhien.py) (bảng); [n3_hinh.py](../../src/geo/n3_hinh.py) vẽ lại. Bảng chính [n_bang_slide.csv](../../results/geo/n_bang_slide.csv) nay 260 dòng: thêm cột `doc_luat_goc`, `ly_do_luat` cho phần c và phần f (chia ngẫu nhiên). Kết luận từng ô: [n4_luat_to.csv](../../results/geo/n4_luat_to.csv).

### B1. Hình nguồn tô theo luật của thí nghiệm gốc
**Vì sao ba ô "giúp" trông xám:** đo pixel trong PNG cũ thì ba ô (OSM thêm vào S1, bảng giá đất thêm vào S1, tọa độ thêm vào S2) **đã tô xanh** (#bfe5c9). Màu xanh nhạt và màu xám nhạt (#e3e2de) quá gần nhau nên nhìn như cùng màu. Bản mới dùng xanh đậm hơn (#7fcf98).

**Luật tô mới** (ghi ở chân hình): "giúp" khi (1) KTC 95% Δ MdAPE không chứa 0; (2) qua Holm (p < 0,05) nếu thí nghiệm gốc báo Holm cho phép đó; (3) KTC không chứa 0, cùng dấu ở lần chia seed 43, 44 nếu thí nghiệm gốc có lặp. Thiếu một điều kiện thì tô xám. Luật gốc từng nguồn:
- geo_a (OSM, ảnh 10 m thêm vào; SatCLIP, GeoCLIP; tọa độ/OSM so với L1): Holm họ Δ MdAPE 92 phép (`a9_holm.csv`) + lặp seed 43, 44 của geo_h (`h1_hieu_s43/s44.csv`). Báo cáo geo_a gọi "có đóng góp" theo KTC thô và chỉ đánh dấu Holm; ở đây áp cả Holm như điểm 466 yêu cầu.
- Tọa độ thêm vào khi đã có OSM (L3 − L1_osm) không có trong thí nghiệm gốc → thêm 2 p vào họ Holm của geo_a (94 phép): p thô S1 0,87, S2 0,044; p Holm 1 và 1.
- geo_e (đứng riêng so với L0; bảng giá đất thêm vào): lặp seed 43, 44 ở S1 (`e1_bang_s43/s44.csv`); S2 không có lần chia khác, không có Holm → theo KTC.
- geo_f (bảng giá đất so với K1): Holm ở S2 (3 thành phố), lặp seed ở S1. geo_j: cột `dat` (KTC Δ MdAPE và ΔR² + Holm 8 phép). Ảnh 0,6 m: luật tuần 3 (KTC ΔR² chứa 0). Ảnh 10 m đứng riêng (tuần 4): chỉ KTC.

**10 ô đổi từ "giúp" (KTC thô) sang xám:**

| Ô | Δ MdAPE | Lý do |
|---|---|---|
| Đà Nẵng S1, bảng giá đất thêm vào | −0,21 | không lặp lại ở seed 44 (+0,08 [−0,11; +0,27]) |
| Đà Nẵng S2, tọa độ thêm vào | −0,26 | p Holm 1 (thêm vào họ 94 phép) |
| Đà Nẵng S2, OSM thêm vào | −3,42 | p Holm 0,35; seed 43 KTC chứa 0 (−2,43 [−7,43; +0,03]) |
| Đà Nẵng S2, giá đơn vị lân cận | −0,53 | p Holm 0,49 (geo_j) |
| Đà Nẵng S2, tọa độ / OSM / SatCLIP / GeoCLIP so với L1 | −11,7 / −14,9 / −14,1 / −13,4 | p Holm 0,51 / 0,27 / 0,25 / 0,35 |
| Đà Nẵng S2, bảng giá đất so với K1 | −4,30 | p Holm 0,062 (geo_f) |
| TP. HCM S1, bảng giá đất so với K1 | −0,12 | không lặp lại ở seed 43, 44 |

OSM thêm vào S1 (−1,13) qua đủ (p Holm 1,6e-11; seed 43 −0,94, seed 44 −1,06, KTC không chứa 0) → vẫn xanh.

**Cần điều phối lưu ý:**
- Ở khu mới (S2, 47 phường) **mọi phép của geo_a đều không qua Holm**, kể cả các bước lớn (−12 đến −15 điểm %). Lý do: độ lệch chuẩn bootstrap theo 47 phường lớn, họ Holm có 92 phép. Trên hình, cột "Khu mới, đứng riêng" vẫn xanh ở tọa độ, OSM, ảnh 10 m, bảng giá đất vì các ô đó lấy từ geo_e/tuần 4 (so với L0, thí nghiệm gốc không có Holm). Còn SatCLIP, GeoCLIP (so với L1, geo_a) thì xám. Như vậy cùng một cột đang áp hai luật khác nhau, vì thí nghiệm gốc khác nhau. Nếu slide nói "có ích nhiều nhất ở khu chưa có giao dịch", câu đó dựa trên KTC thô (L3 − L1 ở S2: −15,1 [−27,4; −6,7]), **chưa qua Holm** (phép L3 − L1 không nằm trong họ Holm của geo_a; ở geo_h, ΔR² L3 − L1 ở S2 có KTC không chứa 0 ở seed 43).
- Dòng "Nội dung mô tả" đã bỏ khỏi hình, vẫn giữ trong bảng: S1 −0,55, S2 −0,96, qua Holm và lặp seed → "giúp".
- Tiêu đề cột đổi thành "thêm vào khi đã có tọa độ/OSM". "Đủ lịch sử giá" đổi thành "Đường chưa có tin" (S1 thực là đường chưa có tin, phường đã có).

### B2. Tình huống "đường đã có giao dịch" (chia ngẫu nhiên)
**Tìm trước:** `results/w2/oof_p1/*__fold_ngau_nhien` có v0–v6, w6_7e, `phu_*`, w4_2b_D_txt (đều có thêm 2 cờ `co_gan_bien`, `co_khu_do_thi`, phần lớn PARAMS_V4). Registry không có L1/L3 của geo_a ở chia ngẫu nhiên. Không có OOF chia ngẫu nhiên cho TP. HCM, Hà Nội → chạy mới.

**Lần chia:** dùng `fold_ngau_nhien` có sẵn của `results/w2/folds_p1.parquet`, **không phải KFold trơn**: 5 fold, seed 42, xếp tham lam theo nhóm bất động sản (`nhom_tai_san`) (tin trùng của cùng một BĐS không nằm hai bên; cỡ fold 8.637–8.638). Đây là chia "ngẫu nhiên" chuẩn của dự án (thang v0–v8). KFold trơn sẽ để tin trùng của cùng một BĐS lọt hai bên, có thể cho số lạc quan hơn (chưa đo). Mức giá khu vực lồng trong fold, fold trong theo nhóm bất động sản (`location_features_p1`, scheme "ngau_nhien"). TP. HCM, Hà Nội: dựng cùng cách (`greedy_folds` theo nhóm bất động sản, seed 42; 0 nhóm nằm ở > 1 fold).

**Cấu hình:** Đà Nẵng L1, L3 đúng như A0 (V6_PARAMS, n_jobs 3). TP. HCM, Hà Nội K1, K5 như geo_g (PARAMS_V4: K5 = K1 + tọa độ đơn vị + OSM + `co_gan_bien`), vì đó là cấu hình đã dùng cho hai thành phố này ở (b). Kiểm đường code: chạy lại L1 ở S1 (Đà Nẵng) và K1 fold 0 ở S1 (TP. HCM, Hà Nội) → lệch dự đoán so với OOF đã lưu **0**. Tổng thời gian chạy 6 phút (18:25–18:31). KTC bootstrap 1.000 lần theo nhóm đơn vị, seed 42.

| Bộ | Không có vị trí từ bản đồ | Có tọa độ + OSM | Δ MdAPE (điểm %) | Δ PPE10 | Δ tiền (triệu/căn) |
|---|---|---|---|---|---|
| Đà Nẵng | 11,29% [10,97; 11,65] · PPE10 45,4% · 1.056 triệu | 10,11% · 49,6% · 946 | −1,18 [−1,32; −1,04] | +4,2 [+3,7; +4,7] | −110 [−128; −93] |
| TP. HCM HF | 16,14% [15,76; 16,55] · 33,2% · 1.416 | 15,93% · 33,6% · 1.401 | −0,21 [−0,27; −0,15] | +0,4 | −15 [−20; −9] |
| Hà Nội HF | 15,85% [15,58; 16,11] · 33,3% · 2.004 | 15,67% · 33,7% · 1.985 | −0,19 [−0,24; −0,13] | +0,5 | −19 [−26; −9] |

Mốc (tuần 2–4, chia ngẫu nhiên, Đà Nẵng): v2 12,06%, v4 11,20%, v6 10,10%, v8 10,39%. L3 mới (10,11%) gần v6 (10,10%).

**So với ước đoán điểm 466 (Đà Nẵng, L3 − L1):** Δ MdAPE −1,18 nằm trong khoảng −0,3 đến −1,5 (đúng); Δ tiền −110 triệu nằm trong −30 đến −150 (đúng); MdAPE L1 11,29% nằm trong 11–14% (đúng); **Δ PPE10 +4,2 ngoài khoảng +0,5 đến +3 (cao hơn)**. Theo luật đọc của điểm 466: |Δ| = 1,18 ≥ 1 điểm % và KTC không chứa 0 → Đà Nẵng **không** thuộc "gần như không thêm". TP. HCM, Hà Nội: |Δ| ≈ 0,2 < 1 → "gần như không thêm".

**Hình 1 vẽ lại:** [fig_geo_n_bon_tinh_huong.png](../../figures/fig_geo_n_bon_tinh_huong.png), 5 tình huống: đường đã có giao dịch → đường chưa có tin → còn 10% → còn 2% → khu mới. Dòng PPE10 dưới mỗi cặp cột: 45 → 50%, 32 → 39%, 25 → 29%, 19 → 22%, 18 → 33%. Tên file giữ nguyên.

### File ghi thêm
`src/geo/n4_luat.py`, `n5_ngau_nhien.py`, `n6_bang_ngau_nhien.py`; `n_lib.py` (thêm tùy chọn trả p cho `boot`); `results/geo/n4_luat_to.csv`, `n6_ngau_nhien.csv`, `n_oof/` (6 OOF + 2 khung chia), `n5_chay_{dn,hcm,hn}.out`; cập nhật `n_bang_slide.csv`, `n_log.txt`; 2 hình vẽ lại. Không ghi `decision_log.md`, không commit.

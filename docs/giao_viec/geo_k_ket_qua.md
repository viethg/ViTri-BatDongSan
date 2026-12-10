# Kết quả geo_k — hiệu chỉnh mức cục bộ ở thành phố mới (S4)

Giao việc: [20261206_geo_k.md](20261206_geo_k.md). Ước đoán và luật đọc: `decision_log.md` điểm 457 (ghi trước khi chạy). **Phân tích sau, chỉ phần CV**; không học lại mô hình (dùng dự đoán thô của geo_i). Nhật ký: [NHAT_KY_geo_k.md](../geo/NHAT_KY_geo_k.md). Tóm tắt tự sinh: [k9_tom_tat.md](../../results/geo/k9_tom_tat.md).

Runner nền [k0_chay.py](../../src/geo/k0_chay.py), PID 7404, chạy 09:45–12:00 ngày 06/12, `tong = xong`, không bước lỗi.

## Tóm tắt
- Kiểm tương đương với geo_i: **khớp** ở cả ba thành phố (15/15 số MdAPE mỗi thành phố, lệch lớn nhất 7·10⁻¹⁵ điểm %).
- Phép chính (H1 − H0, mô hình đặc điểm + OSM, 200 tin hiệu chỉnh): Đà Nẵng **−2,17** điểm %, TP. HCM **−4,31** điểm %, Hà Nội **+0,03** điểm % (không phân biệt được với 0). Đạt sau Holm **2/3** hướng → theo luật điểm 457: **"với ~200 giao dịch tại chỗ, hiệu chỉnh theo quận tốt hơn một mức chung"** — đúng ở Đà Nẵng và TP. HCM, **không** đúng ở Hà Nội.
- Rút phân tầng theo quận không tốt hơn rút ngẫu nhiên. Dù đến 1.000 tin, sai số vẫn cao hơn mô hình học trong chính thành phố 3–8 điểm %.

## Cách làm (tóm tắt)
- Thành phố đích: dùng dự đoán thô của mô hình học ở hai thành phố kia ([i_oof](../../results/geo/i_oof/)). Mỗi lần rút, n tin của thành phố đích làm tin hiệu chỉnh (chỉ dùng y của các tin này), chấm trên **các tin còn lại**. Có 20 lần rút; n = 200 dùng đúng các lần rút của geo_i.
- **H0:** cộng một mức chung a = trung vị phần dư (đúng cách (b) của geo_i). **H1:** cộng thêm mức theo quận, co rút n_q/(n_q + k), k ước bằng ANOVA một chiều trên tin hiệu chỉnh. **H2:** cộng thêm mức làm trơn theo khoảng cách giữa tâm đơn vị (nhân Gauss, băng thông h chọn bằng bỏ-một-ra trong tin hiệu chỉnh, cùng k).
- Hiệu theo cặp trên cùng tin chấm của cùng lần rút, lấy trung bình 20 lần rút. KTC 95%: bootstrap 1.000 lần theo nhóm đơn vị của thành phố đích (seed 42), dùng cùng trọng số cho mọi lần rút → KTC **chưa gồm** biến động do chọn tin hiệu chỉnh; biến động đó báo riêng bằng min–max giữa 20 lần rút (và phần kiểm thêm ở cuối).

## Kiểm tương đương với geo_i
Dựng lại H0 bằng code mới, so với [i_bang.csv](../../results/geo/i_bang.csv), [i_hieu.csv](../../results/geo/i_hieu.csv) (MdAPE cách (b) của 4 bậc, min, max, 3 hiệu):

| Đích | Số MdAPE khớp (≤ 0,01 điểm %) | Lệch lớn nhất | Tham khảo (R², PPE10, KTC theo cách geo_i) |
|---|---|---|---|
| Đà Nẵng | 15/15 | 7·10⁻¹⁵ | 14/14 khớp |
| TP. HCM | 15/15 | 4·10⁻¹⁵ | 14/14 khớp |
| Hà Nội | 15/15 | 4·10⁻¹⁵ | 14/14 khớp |

File: [k_kiem_dn.csv](../../results/geo/k_kiem_dn.csv), [k_kiem_hcm.csv](../../results/geo/k_kiem_hcm.csv), [k_kiem_hn.csv](../../results/geo/k_kiem_hn.csv).

## Phép chính: H1 − H0 (T1 = đặc điểm + OSM, n = 200, rút ngẫu nhiên)

| Đích (học ở) | MdAPE H0 → H1 (%) | Δ MdAPE (điểm %) [KTC 95%] | KTC mức Holm | min–max giữa 20 lần rút | p | p Holm | Đạt | ΔR² [KTC] | Δ PPE10 (điểm %) [KTC] |
|---|---|---|---|---|---|---|---|---|---|
| Đà Nẵng (TP. HCM + Hà Nội) | 25,82 → 23,65 | **−2,17** [−3,09; −1,29] | [−3,27; −1,10] | −3,32 đến −1,06 | < 0,002 | < 0,006 | có | +0,050 [+0,031; +0,071] | +1,46 [+0,63; +2,22] |
| TP. HCM (Đà Nẵng + Hà Nội) | 26,89 → 22,57 | **−4,31** [−5,16; −3,59] | [−5,27; −3,51] | −5,39 đến −2,68 | < 0,002 | < 0,006 | có | +0,091 [+0,077; +0,107] | +4,15 [+3,58; +4,72] |
| Hà Nội (Đà Nẵng + TP. HCM) | 27,59 → 27,62 | **+0,03** [−0,30; +0,38] | [−0,30; +0,38] | −0,74 đến +0,73 | 0,902 | 0,902 | không | +0,047 [+0,033; +0,062] | −0,24 [−0,53; +0,07] |

p = 2·min(tỉ lệ lần lặp ≥ 0, tỉ lệ ≤ 0); "< 0,002" nghĩa là không lần lặp nào trong 1.000 cho hiệu ≥ 0. "Đạt" = Δ < 0 và p Holm < 0,05. Ở Đà Nẵng và TP. HCM, cả 20/20 lần rút cho hiệu âm; ở Hà Nội 10/20.

**Đọc theo luật điểm 457:** phép chính đạt ở 2/3 hướng (≥ 2/3) → kết luận "với ~200 giao dịch tại chỗ, hiệu chỉnh theo quận tốt hơn một mức chung" **được giữ**. Cần ghi kèm: ở Hà Nội không thấy lợi ích về MdAPE (R² vẫn tăng +0,047). H2 chỉ báo cáo, không thay phép chính.

## Phép phụ (chỉ báo cáo)

### H1 − H0 và H2 − H0 theo bậc đặc trưng (n = 200, rút ngẫu nhiên), Δ MdAPE điểm % [KTC 95%]

| Bậc | So sánh | Đà Nẵng | TP. HCM | Hà Nội |
|---|---|---|---|---|
| T0 đặc điểm BĐS | H1 − H0 | −2,79 [−3,79; −1,81] | −3,38 [−3,97; −2,78] | +0,78 [+0,41; +1,14] |
| T0 | H2 − H0 | −2,52 [−3,26; −1,81] | −2,66 [−3,07; −2,23] | +0,97 [+0,70; +1,23] |
| T1 + OSM | H1 − H0 (chính) | −2,17 [−3,09; −1,29] | −4,31 [−5,16; −3,59] | +0,03 [−0,30; +0,38] |
| T1 | H2 − H0 | −3,02 [−3,91; −2,29] | −3,65 [−4,31; −3,07] | −0,33 [−0,53; −0,15] |
| T2 + giá nhà nước | H1 − H0 | −2,73 [−3,78; −1,82] | −0,89 [−1,21; −0,56] | +0,04 [−0,31; +0,35] |
| T2 | H2 − H0 | −2,81 [−3,79; −1,99] | −0,77 [−0,95; −0,59] | −0,13 [−0,32; +0,03] |
| T3 + OSM + giá nhà nước | H1 − H0 | −2,69 [−3,60; −1,83] | −3,90 [−4,61; −3,17] | −0,51 [−0,95; −0,13] |
| T3 | H2 − H0 | −3,58 [−4,42; −2,82] | −3,34 [−3,86; −2,84] | −0,74 [−1,03; −0,51] |

Giá trị tuyệt đối (MdAPE, R², PPE10 của H0/H1/H2, mọi bậc): [k_bang.csv](../../results/geo/k_bang.csv). Mọi hiệu kèm ΔR², Δ PPE10: [k_hieu.csv](../../results/geo/k_hieu.csv).

### Đường cong theo số tin hiệu chỉnh (T1), MdAPE % (trung bình 20 lần rút)

| n | Đà Nẵng H0 / H1 / H2 | TP. HCM H0 / H1 / H2 | Hà Nội H0 / H1 / H2 |
|---|---|---|---|
| 50 | 26,17 / 24,68 / 24,63 | 27,18 / 25,02 / 25,18 | 28,01 / 28,50 / 27,82 |
| 100 | 26,15 / 23,91 / 23,59 | 27,08 / 23,89 / 24,46 | 27,80 / 27,94 / 27,55 |
| 200 | 25,82 / 23,65 / 22,80 | 26,89 / 22,57 / 23,23 | 27,59 / 27,62 / 27,26 |
| 500 | 25,91 / 23,23 / 21,97 | 26,88 / 22,01 / 22,39 | 27,75 / 27,21 / 27,01 |
| 1.000 | 25,73 / 23,07 / 21,07 | 26,81 / 21,49 / 21,58 | 27,76 / 27,08 / 26,54 |
| Tham chiếu: học trong thành phố, phường chưa thấy (đặc điểm + OSM / đủ đặc trưng) | 16,65 / 15,89 | 18,08 / 17,53 | 18,21 / 17,91 |

Δ MdAPE so với H0 kèm KTC: [k_duong_cong_n.csv](../../results/geo/k_duong_cong_n.csv). H1 − H0 ở n = 1.000: Đà Nẵng −2,66 [−3,80; −1,64], TP. HCM −5,33 [−6,30; −4,53], Hà Nội −0,68 [−1,18; −0,19]. Ở n = 50, H1 ở Hà Nội làm xấu đi: +0,49 [+0,26; +0,73].

![MdAPE theo số tin hiệu chỉnh](../../figures/fig_geo_k_duong_cong.png)

[fig_geo_k_duong_cong.png](../../figures/fig_geo_k_duong_cong.png): MdAPE theo số tin hiệu chỉnh (trục log), ba cách hiệu chỉnh, ba thành phố đích; đường ngang là mô hình học trong chính thành phố đích (S2, từ [i_tham_chieu.csv](../../results/geo/i_tham_chieu.csv)).

### Rút phân tầng theo quận so với rút ngẫu nhiên (H1, T1, n = 200)
Chấm cả hai trên phần giao (tin không thuộc mẫu nào trong hai mẫu), cùng chỉ số lần rút ([k_phan_tang.csv](../../results/geo/k_phan_tang.csv)):

| Đích | MdAPE phân tầng / ngẫu nhiên (%) | Δ (điểm %) [KTC bootstrap] | p | Số lần rút có Δ < 0 | Khoảng xấp xỉ gồm biến động lần rút |
|---|---|---|---|---|---|
| Đà Nẵng | 23,55 / 23,65 | −0,10 [−0,31; +0,06] | 0,264 | 10/20 | [−0,37; +0,17] |
| TP. HCM | 22,75 / 22,57 | +0,18 [+0,08; +0,27] | < 0,002 | 10/20 | [−0,19; +0,56] |
| Hà Nội | 27,75 / 27,62 | +0,14 [+0,02; +0,26] | 0,018 | 7/20 | [−0,18; +0,46] |

KTC bootstrap ở TP. HCM, Hà Nội nằm trên 0, nhưng KTC này cố định 20 lần rút. Độ lệch chuẩn của hiệu giữa các lần rút là 0,61–0,86 điểm %, và khoảng xấp xỉ TB ± 1,96·SD/√20 chứa 0 ở cả ba thành phố → **không** kết luận phân tầng tệ hơn, chỉ kết luận phân tầng **không tốt hơn**.

### Tham số chọn được (T1, n = 200; [k_tham_so.csv](../../results/geo/k_tham_so.csv))
- k (trung vị [min; max] qua 20 lần rút): Đà Nẵng 5,2 [2,4; 10,5]; TP. HCM 2,1 [1,3; 4,3]; Hà Nội 3,6 [1,0; 44,4]. Không lần nào chạm trần 200 ở n = 200; ở n = 50 chạm trần 1–3 lần mỗi thành phố.
- h: Đà Nẵng chủ yếu 0,5–1 km (15/20 lần), TP. HCM chủ yếu 2 km (13/20 lần), Hà Nội rải đều 0,5–8 km.
- Số quận có tin hiệu chỉnh: Đà Nẵng 7/7, TP. HCM 21/22, Hà Nội 22/30. Tin đích nằm ở quận không có tin hiệu chỉnh (H1 chỉ cộng a): 0%; 1,0%; 2,0%. Tin đích thiếu tọa độ (H2 dùng H1): 0%; 0,1%; 1,4%.

## So với ước đoán điểm 457 (không sửa ước đoán)

| Ý | Ước đoán | Thực tế | Đúng/sai |
|---|---|---|---|
| H1 − H0 (T1, n = 200) | −0,5 đến −3 điểm %, đạt ≥ 2/3 hướng (trung bình) | −2,17 / −4,31 / +0,03; đạt 2/3 | Số hướng đạt: **đúng**. Khoảng: đúng 1/3 (Đà Nẵng); TP. HCM giảm nhiều hơn khoảng ước đoán, Hà Nội không giảm |
| H2 − H0 (T1, n = 200) | −0,5 đến −3,5 (thấp–trung bình) | −3,02 / −3,65 / −0,33 | Đúng 1/3 (Đà Nẵng); TP. HCM vượt khoảng (giảm nhiều hơn), Hà Nội giảm ít hơn −0,5 |
| Trên T0 giảm nhiều hơn T1, −1 đến −6 (trung bình) | H1 − H0 trên T0 | −2,79 / −3,38 / +0,78 (T1: −2,17 / −4,31 / +0,03) | Khoảng: đúng 2/3. "Nhiều hơn T1": chỉ đúng ở Đà Nẵng; sai ở TP. HCM và Hà Nội (Hà Nội còn xấu đi). Với H2 thì "nhiều hơn T1" sai ở cả ba → nhìn chung **sai** |
| n = 1.000: H1 − H0 −1,5 đến −5 | | −2,66 / −5,33 / −0,68 | Đúng 1/3 (Đà Nẵng); TP. HCM giảm nhiều hơn khoảng, Hà Nội giảm ít hơn |
| Phân tầng − ngẫu nhiên (H1, n = 200): 0 đến −0,5 (thấp) | | −0,10 / +0,18 / +0,14 | Đúng 1/3 (Đà Nẵng); TP. HCM, Hà Nội dương nhẹ (nằm ngoài khoảng; tính cả biến động lần rút thì không phân biệt được với 0) |

Lệch chung: ước đoán **hẹp và cùng chiều cho cả ba thành phố**, trong khi thực tế phân tán theo thành phố. TP. HCM được lợi nhiều hơn dự kiến, Hà Nội gần như không được lợi. Căn cứ "200 tin / 7–30 quận" đúng với Đà Nẵng, TP. HCM nhưng không dự báo được trường hợp Hà Nội.

## Nhận xét
1. **Hiệu chỉnh theo quận hay theo khoảng cách có ích ở Đà Nẵng và TP. HCM, gần như không có ích ở Hà Nội.** Với 200 tin, H1 giảm MdAPE 2,2 và 4,3 điểm %, ổn định qua cả 20 lần rút; ở Hà Nội hiệu bằng 0 về MdAPE nhưng R² tăng +0,047. Nghĩa là ở Hà Nội, H1 sửa được các tin lệch xa (sai số bình phương giảm) nhưng không kéo được tin ở giữa phân phối lại gần hơn. Lý do **chưa rõ, chưa kiểm**. Mô tả trên toàn bộ tin đích ([k_quan_mo_ta.csv](../../results/geo/k_quan_mo_ta.csv)) cho thấy không phải do Hà Nội thiếu độ lệch mức giữa quận: độ lệch chuẩn giữa quận của trung vị phần dư là 0,24, so với 0,17 ở Đà Nẵng và 0,27 ở TP. HCM. Tuy nhiên độ tản phần dư trong quận ở Hà Nội lớn nhất (trung vị |phần dư| 0,26 so với 0,23 và 0,21), Hà Nội có 30 quận và chỉ 22 quận có tin hiệu chỉnh. Cần kiểm thêm: phân rã theo quận (quận nào xấu đi) và thử trung vị thay trung bình trong quận.
2. **Thêm tin giúp ít ở H0, giúp nhiều ở hiệu chỉnh cục bộ, nhưng không bắt kịp mô hình học tại chỗ.** H0 gần như phẳng từ 50 đến 1.000 tin (một mức chung đã ổn định từ 50 tin). H1, H2 tiếp tục giảm sai số đến 1.000 tin: TP. HCM H1 từ 25,0% xuống 21,5%, Đà Nẵng H2 từ 24,6% xuống 21,1%. Dù vậy, với 1.000 tin, cách tốt nhất vẫn cao hơn mô hình đặc điểm + OSM học trong thành phố (phường chưa thấy) 4,4 điểm % ở Đà Nẵng, 3,4 ở TP. HCM và 8,3 ở Hà Nội. Ở TP. HCM, H1 nhỉnh hơn H2 ở mọi n; ở Đà Nẵng, H2 tốt hơn H1, và khoảng cách rộng dần từ 200 tin. Không chọn cách nào là "tốt nhất" từ các số này vì đây là phân tích sau.
3. **Ý nghĩa nghiệp vụ (vào tỉnh mới với mô hình học ở nơi khác):** khoảng 50 giao dịch đã đủ để đặt **mức giá chung**. Khoảng 200 giao dịch cho phép hiệu chỉnh theo quận, giảm thêm 2–4 điểm % ở hai trong ba thành phố. Lợi ích tăng tiếp đến 500–1.000 giao dịch, nhưng ở mức này nên cân nhắc học mô hình tại chỗ. Ở thành phố giống Hà Nội trong dữ liệu này, hiệu chỉnh theo quận có thể không giúp, và với 50 tin còn làm xấu đi (+0,49 điểm %) → cần kiểm trên một phần tin giữ lại trước khi dùng. **Cách rút:** rút ngẫu nhiên là đủ; phân bổ theo tỉ lệ quận không thêm gì. Mọi số trên là tin rao (không phải giao dịch) và chỉ ba thành phố, nên chỉ là chỉ dẫn, không dùng làm kỳ vọng cho dữ liệu công ty.

## Kiểm thêm (ngoài danh sách đầu ra, chỉ đọc kết quả đã có)
[k3_kiem_them.py](../../src/geo/k3_kiem_them.py) → [k_bien_dong_rut.csv](../../results/geo/k_bien_dong_rut.csv) (với mỗi hiệu: độ lệch chuẩn giữa 20 lần rút, số lần rút có hiệu âm, khoảng xấp xỉ TB ± 1,96·SD/√20) và [k_quan_mo_ta.csv](../../results/geo/k_quan_mo_ta.csv) (mô tả phần dư T1 theo quận trên toàn bộ tin đích, chỉ để giải thích, không dùng chọn tham số). Phần kiểm này không đổi phép chính hay luật đọc. Phép chính ở Đà Nẵng, TP. HCM vẫn vững khi tính cả biến động lần rút (khoảng xấp xỉ [−2,39; −1,96] và [−4,59; −4,04]). Kết luận phân tầng ở trên dựa vào phần kiểm này.

## Số phép thử
**3 chính + 54 phụ = 57.** Phụ gồm: H2 − H0 ở T1 (3); H1 − H0, H2 − H0 ở T0, T2, T3 (18); H1 − H0, H2 − H0 ở n = 50, 100, 500, 1.000 (24); H1 − H0, H2 − H0 trong mẫu phân tầng (6, sinh thêm vì cùng ô tính); phân tầng − ngẫu nhiên (3). Phần kiểm thêm không tính là phép.

## Chỗ đã tự quyết (thận trọng, ghi ở nhật ký)
- Tọa độ: dùng mọi tọa độ có giá trị, kể cả tin chỉ có tâm phường (Đà Nẵng 6.185 tin, TP. HCM 22.721, Hà Nội 32.752), vì đặc trưng T1 cũng dùng tọa độ này. Chỉ tin thiếu tọa độ mới chuyển sang H1.
- k: τ̂² ≤ 0 hoặc < 2 quận có tin → k = 200 (gần như không hiệu chỉnh theo quận). Bỏ-một-ra chỉ bỏ đúng tin j, giữ a và k; hai băng thông cho kết quả bằng nhau → chọn h lớn hơn.
- n ≠ 200: mỗi n một `default_rng(42)` riêng, mẫu ở các n không lồng nhau. Phân tầng: phân bổ theo phần dư lớn nhất, so trên phần giao.
- "Đạt sau Holm" = Δ < 0 và p Holm < 0,05; báo thêm KTC ở mức Holm từng bước.
- Chạy thử: một lỗi ghi file ở ô phân tầng (kiểu số int64 không ghi được ra JSON), đã sửa trước khi chạy thật. Chạy thật không có lỗi.

## File
Code: [k_lib.py](../../src/geo/k_lib.py), [k1_tinh.py](../../src/geo/k1_tinh.py), [k2_tong_hop.py](../../src/geo/k2_tong_hop.py), [k0_chay.py](../../src/geo/k0_chay.py), [k3_kiem_them.py](../../src/geo/k3_kiem_them.py). Kết quả: [k_bang.csv](../../results/geo/k_bang.csv), [k_hieu.csv](../../results/geo/k_hieu.csv), [k_duong_cong_n.csv](../../results/geo/k_duong_cong_n.csv), [k_phan_tang.csv](../../results/geo/k_phan_tang.csv), [k_tham_so.csv](../../results/geo/k_tham_so.csv), [k9_tom_tat.md](../../results/geo/k9_tom_tat.md), [k_log.txt](../../results/geo/k_log.txt), ô trung gian [k_o/](../../results/geo/k_o/), chạy thử [k_thu/](../../results/geo/k_thu/). Hình: [fig_geo_k_duong_cong.png](../../figures/fig_geo_k_duong_cong.png).

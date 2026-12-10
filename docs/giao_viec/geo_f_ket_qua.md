# Kết quả geo_f — bảng giá đất nhà nước ở TP. HCM, Hà Nội; phép K1 + giá nhà nước ở ba thành phố (tab 2, 06/12/2026)

Giao việc: [20261205_geo_f.md](20261205_geo_f.md). Nhật ký: [NHAT_KY_geo_f.md](../geo/NHAT_KY_geo_f.md). Ước đoán, luật đọc: `decision_log.md` điểm 450. Chỉ phần CV; không đọc tập kiểm tra cuối ngoài cột `id`, `tap` để loại; không commit; không ghi `decision_log.md`, `CHI_MUC_PHEP_THU.md`, `results_summary.md` (ngoài danh sách được ghi). Phân tích sau (mô hình cuối không đổi).

## Tóm tắt
- **F1 đọc được cả hai thành phố** (bản số hóa dạng chữ của thuviennhadat.vn, ghi đúng căn cứ QĐ 79/2024 và QĐ 71/2024; vbpl.vn, thuvienphapluat.vn chặn máy → không vượt). Khớp **TP. HCM 75,9% tin, Hà Nội 82,0% tin** (Đà Nẵng geo_e: 74,6%). Bản số hóa HCM thiếu nhiều dòng giá mới (Quận 2 cũ, Bình Chánh, Quận 8…); Hà Nội thiếu phần lớn Hoàng Mai.
- **Phép chính K1 + giá nhà nước − K1 ở S2 (phường chưa thấy): KTC 95% không chứa 0 ở cả 3 thành phố.** Đà Nẵng −4,30 điểm % [−9,50; −0,20], TP. HCM −0,40 [−0,70; −0,17], Hà Nội −0,59 [−0,94; −0,29]. Sau Holm (họ 3 thành phố): ΔR² đạt 3/3; Δ MdAPE đạt 2/3 (Đà Nẵng p Holm 0,062 dù KTC phân vị không chứa 0 — chỉ 47 phường).
- **Theo luật đọc điểm 450 (≥ 2/3 thành phố đạt sau Holm) → đạt.** Nhưng độ lớn ở TP. HCM, Hà Nội chỉ ~1/10 Đà Nẵng, và **"thay được mức giá khu vực" chỉ đúng ở Đà Nẵng**: đối đầu ở S2, bảng giá đứng riêng tốt hơn K1 8,37 điểm % ở Đà Nẵng, nhưng kém hơn 2,01 điểm % ở TP. HCM và ngang ở Hà Nội. Lý do: ở thành phố lớn, khi phường chưa thấy K1 vẫn còn mức giá cấp quận (K1 − L0 ở S2: −6,45 / −3,19 điểm %), còn ở Đà Nẵng K1 ở S2 không còn tác dụng.
- Lặp phép chính ở S1 với fold seed 43, 44: Đà Nẵng, Hà Nội lặp lại cả ΔR² và Δ MdAPE; TP. HCM chỉ lặp ΔR² (+0,0024 đến +0,0036), Δ MdAPE ≈ 0 ở seed 43, 44.

## F1. Đọc bảng giá, nối vào đơn vị
Nguồn: `https://thuviennhadat.vn/bang-gia-dat/<ha-noi | ho-chi-minh>?trang=k` (robots.txt cho phép, không đăng nhập, ≥ 6 giây/lượt, không lưu HTML vì trang có tên người biên soạn). Là **bản số hóa thứ cấp**, không phải văn bản gốc. Kiểm giá cao nhất khớp báo chí: Hà Nội 695,304 triệu/m² (Hàng Ngang, Lê Thái Tổ, Đinh Tiên Hoàng…), TP. HCM 687,2 triệu/m² (Nguyễn Huệ, Lê Lợi, Đồng Khởi).

| | TP. HCM (QĐ 02/2020 sửa bởi QĐ 79/2024) | Hà Nội (QĐ 30/2019 sửa bởi QĐ 71/2024) |
|---|---|---|
| Dòng nguồn lấy được | 12.100 (nguồn đếm 13.624 nhưng chỉ hiển thị 12.100; đã kiểm Quận 1 theo trang quận: 500/571, trùng hoàn toàn) | 8.130 (đủ) |
| Dòng đất ở dùng được | 1.945 (bỏ 1.681 dòng không có giá mới; bỏ 250 dòng "giá mới" = đúng giá cũ: Quận 9 cả 192, Nhà Bè 31, Hóc Môn 27) | 2.622 |
| Bảng theo (quận cũ, đường) | 1.673; 212 nhiều đoạn | 2.071; 291 nhiều đoạn |
| **% tin CV khớp** | **75,9%** (194.484/256.354) | **82,0%** (186.378/227.281) |
| % đơn vị khớp | 49,6% | 63,1% |
| Gần đúng (% tin) | 0,4% | 0,6% |
| Kiểm tay ca gần đúng | 30 ca: sai rõ 4, nghi 7 | 26 ca (chỉ có 26): sai rõ 4, nghi 3 |
| Tương quan thô y với ln_gia_nn (tin khớp) | 0,672 | 0,523 |
| Quận khớp thấp | Quận 8 7,7%; TP. Thủ Đức ~33%; Bình Chánh, Quận 12 ~40% | Hoàng Mai 31,8%; huyện ngoại thành 0–57% |

- Quy tắc như B1/geo_e: `ln_gia_nn` = ln(trung vị VT1 các đoạn, triệu đ/m²), cờ `nn_nhieu_doan`; khớp chính xác trên (quận cũ, `norm_key`), rồi gần đúng **chỉ trong cùng quận** (ngưỡng 0,90, cùng cụm số, cách ứng viên thứ hai ≥ 0,05; chặt hơn B1 vì bảng là chữ sạch, không OCR); áp quy tắc "số viết bằng chữ" của B1 (Cách Mạng Tháng Tám ↔ Tháng 8). Tin HCM ghi "Thủ Đức" cho cả TP. Thủ Đức → gộp bảng Quận 2, Quận 9, TP Thủ Đức.
- Các dòng thiếu **không** điền bằng giá quận khác hay giá văn bản cũ (thận trọng). Chi tiết theo quận: [f1_khop_theo_quan_hcm.csv](../../results/geo/f1_khop_theo_quan_hcm.csv), [f1_khop_theo_quan_hn.csv](../../results/geo/f1_khop_theo_quan_hn.csv); mẫu 20 dòng [f1_mau_hcm.csv](../../results/geo/f1_mau_hcm.csv), [f1_mau_hn.csv](../../results/geo/f1_mau_hn.csv); ca gần đúng [f1_kiem_gan_dung_hcm.csv](../../results/geo/f1_kiem_gan_dung_hcm.csv), [f1_kiem_gan_dung_hn.csv](../../results/geo/f1_kiem_gan_dung_hn.csv); danh sách sai/nghi trong nhật ký.

## F2. Cách chấm (ngắn)
- Nền TP. HCM, Hà Nội đúng geo_d (`d_lib.nap_hf`, chỉ import): L0 = 21 cột (H2 bỏ `co_gan_bien`), K1 = L0 + mức giá khu vực. Đà Nẵng như geo_e: L0 22 cột, K1 = L0 + mức giá khu vực. "+NN" = thêm `ln_gia_nn`, `nn_nhieu_doan`. PARAMS_V4, n_jobs 2.
- S1 `fold_don_vi_s42` (mức giá khu vực trong fold chia theo nhóm đơn vị); S2 `fold_phuong` (fold trong theo phường, như `hcm_mo_hinh.py`). Bootstrap 1.000 lần, seed 42, theo nhóm đơn vị (S1) hoặc phường (S2), so theo cặp. p = 2·Φ(−|Δ|/sd bootstrap) như `a_lib`.
- **Kiểm chuyển code:** chạy lại cả nền; L0, K1 lệch 0 (≤ 8,9e-16) so với OOF geo_d (S1, seed 42/43/44) và geo_e (Đà Nẵng); K5 TP. HCM ở S2 lệch 1,8e-13 so với h2 `fold_phuong` đã lưu.

## F2. Bảng gọn — Δ MdAPE (điểm %) [KTC 95%], toàn bộ tin
Số âm = sai số giảm. Phép 3 so L0 + giá NN với K1 (số âm = bảng giá đứng riêng tốt hơn mức giá khu vực).

| Thành phố | Kịch bản | MdAPE K1 → K1 + NN | Phép 1: L0 + NN − L0 | **Phép 2: K1 + NN − K1** | Phép 3: L0 + NN so với K1 |
|---|---|---|---|---|---|
| Đà Nẵng | S1 | 17,47 → 15,57 | (geo_e: −7,30 [−8,67; −6,11]) | **−1,91** [−2,32; −1,51] | +4,02 [+2,95; +5,22] |
| Đà Nẵng | S2 | 31,60 → 27,30 | (geo_e: −7,65 [−9,91; −5,36]) | **−4,30** [−9,50; −0,20] | −8,37 [−18,24; −1,03] |
| TP. HCM | S1 | 17,28 → 17,16 | −4,51 [−4,89; −4,07] | **−0,12** [−0,23; −0,01] | +3,29 [+2,88; +3,75] |
| TP. HCM | S2 | 18,89 → 18,49 | −4,44 [−5,17; −3,78] | **−0,40** [−0,70; −0,17] | +2,01 [+1,22; +2,72] |
| Hà Nội | S1 | 18,07 → 17,65 | −2,91 [−3,46; −2,42] | **−0,41** [−0,72; −0,18] | +1,51 [+0,90; +2,12] |
| Hà Nội | S2 | 19,38 → 18,79 | −2,92 [−3,52; −2,36] | **−0,59** [−0,94; −0,29] | +0,26 [−0,27; +0,87] |

ΔR² cùng các phép (toàn bộ tin):

| Thành phố | Kịch bản | Phép 1 | **Phép 2** | Phép 3 |
|---|---|---|---|---|
| Đà Nẵng | S1 | (geo_e +0,178) | **+0,0297** [+0,0211; +0,0393] | −0,1658 [−0,1954; −0,1344] |
| Đà Nẵng | S2 | (geo_e +0,184) | **+0,1713** [+0,0279; +0,2971] | +0,2364 [−0,0708; +0,4829] |
| TP. HCM | S1 | +0,1336 [+0,1234; +0,1438] | **+0,0036** [+0,0020; +0,0054] | −0,0839 [−0,0948; −0,0738] |
| TP. HCM | S2 | +0,1352 [+0,1152; +0,1544] | **+0,0151** [+0,0090; +0,0229] | −0,0445 [−0,0645; −0,0250] |
| Hà Nội | S1 | +0,1306 [+0,1090; +0,1520] | **+0,0094** [+0,0037; +0,0168] | −0,0680 [−0,0845; −0,0518] |
| Hà Nội | S2 | +0,1287 [+0,1021; +0,1527] | **+0,0111** [+0,0052; +0,0176] | −0,0474 [−0,0679; −0,0300] |

Trên tin khớp, phép 2 (Δ MdAPE): Đà Nẵng S1 −2,58 [−3,09; −2,11], S2 −6,31 [−11,57; −2,73]; TP. HCM S1 −0,14 [−0,28; −0,02], S2 −0,53 [−0,90; −0,25]; Hà Nội S1 −0,49 [−0,86; −0,18], S2 −0,70 [−1,11; −0,36]. Đủ mọi dòng (R², MdAPE nền/mới, n tin, n nhóm, p): [f2_bang.csv](../../results/geo/f2_bang.csv).

**Holm, phép 2 ở S2, toàn bộ tin (họ 3 thành phố):**

| Thành phố | p ΔR² → Holm | p Δ MdAPE → Holm |
|---|---|---|
| Đà Nẵng | 0,011 → 0,011 | 0,062 → **0,062** |
| TP. HCM | 3,2e-5 → 9,5e-5 | 0,0030 → 0,0061 |
| Hà Nội | 5,2e-4 → 0,0010 | 3,1e-4 → 9,4e-4 |

**Lặp phép 2 ở S1, fold seed 43, 44** (S2 chỉ có một cách chia phường nên không lặp), toàn bộ tin — Δ MdAPE [KTC] / ΔR² [KTC]:

| Thành phố | seed 42 | seed 43 | seed 44 |
|---|---|---|---|
| Đà Nẵng | −1,91 [−2,32; −1,51] / +0,0297 | −1,76 [−2,15; −1,36] / +0,0270 [+0,0183; +0,0371] | −1,86 [−2,33; −1,40] / +0,0290 [+0,0177; +0,0395] |
| TP. HCM | −0,12 [−0,23; −0,01] / +0,0036 | −0,00 [−0,11; +0,10] / +0,0024 [+0,0009; +0,0039] | +0,01 [−0,09; +0,09] / +0,0030 [+0,0012; +0,0050] |
| Hà Nội | −0,41 [−0,72; −0,18] / +0,0094 | −0,37 [−0,64; −0,15] / +0,0071 [+0,0010; +0,0140] | −0,49 [−0,79; −0,23] / +0,0094 [+0,0038; +0,0169] |

Nguồn: [f2_bang_s43.csv](../../results/geo/f2_bang_s43.csv), [f2_bang_s44.csv](../../results/geo/f2_bang_s44.csv).

**Ngữ cảnh — K1 − L0 (mức giá khu vực còn tác dụng bao nhiêu), Δ MdAPE:** TP. HCM S1 −7,80 [−8,30; −7,29], S2 −6,45 [−7,46; −5,38]; Hà Nội S1 −4,42 [−5,08; −3,76], S2 −3,19 [−4,00; −2,55]; Đà Nẵng (geo_e) S1 −11,31, S2 +0,73 [−6,32; +10,22]. Nguồn: [f2_ngu_canh.csv](../../results/geo/f2_ngu_canh.csv).

## So với ước đoán (điểm 450)
| Ước đoán | Thực tế | Đọc |
|---|---|---|
| Tỉ lệ tin khớp HCM 50–80%, HN 40–75% | 75,9%; 82,0% | HCM trong khoảng; HN vượt trên |
| S2 phép chính −1 đến −6 điểm %, KTC không chứa 0 ở ≥ 2/3 thành phố | Đà Nẵng −4,30; HCM −0,40; HN −0,59; KTC không chứa 0 cả 3 | **Dấu đúng; độ lớn sai ở HCM, HN** (nhỏ hơn cận −1 khoảng 1,7–2,5 lần). Lý do bỏ sót: K1 ở S2 thành phố lớn vẫn còn mức giá cấp quận |
| S1 phép chính −0,2 đến −2 điểm % | Đà Nẵng −1,91; HN −0,41; HCM −0,12 | Đà Nẵng, HN trong khoảng; HCM dưới khoảng, không lặp ở seed 43, 44 |
| L0 + NN − L0 ở S2: KTC ΔR² không chứa 0 ở cả hai thành phố mới; −3 đến −10 điểm % | ΔR² +0,135 / +0,129 (KTC không chứa 0); MdAPE HCM −4,44, HN −2,92 | Dấu đúng; HN sát cận trên (−2,92 so với −3) |

## Ba nhận xét
1. **Bảng giá nhà nước thêm thông tin vị trí khi phường chưa có tin, ở cả ba thành phố** — phép chính ở S2 đạt sau Holm ở 3/3 (ΔR²) và 2/3 (Δ MdAPE), nên theo luật đọc 450 câu này nói chung được. Nhưng mức lợi ích ở TP. HCM, Hà Nội nhỏ (−0,4 đến −0,6 điểm %, +0,011 đến +0,015 R²), chỉ ~1/10 Đà Nẵng.
2. **"Thay được mức giá khu vực" chỉ đúng ở Đà Nẵng.** Ở S2, bảng giá đứng riêng (L0 + NN) tốt hơn K1 8,37 điểm % ở Đà Nẵng, nhưng kém K1 2,01 điểm % ở TP. HCM và ngang ở Hà Nội (+0,26 [−0,27; +0,87]). "Phường chưa thấy" ở thành phố lớn không phải "chưa có lịch sử giá": quận vẫn còn hàng nghìn tin, nên K1 ở S2 vẫn giảm 3–6 điểm % so với L0; ở Đà Nẵng K1 ở S2 không còn tác dụng. Muốn kiểm đúng "chưa có lịch sử giá" ở TP. HCM, Hà Nội cần kịch bản quận chưa thấy hoặc độ thưa 2% (chưa làm, ngoài phạm vi).
3. **Khi có lịch sử giá (S1), bảng giá thêm được bao nhiêu tùy độ trùng với mức giá khu vực và chất lượng bảng.** Đà Nẵng −1,8 đến −1,9 điểm %, ổn định ở 3 lần chia (K1 không có tọa độ/OSM; khi có, geo_e K5 + NN chỉ −0,21). Hà Nội −0,37 đến −0,49, ổn định. TP. HCM: ΔR² dương ổn định nhưng < 0,005 và Δ MdAPE không lặp lại. Bảng HCM có tương quan thô cao nhất (0,672) mà lợi ích nhỏ nhất. Lý do có thể: đơn vị HCM dày tin (K1 đã nắm phần lớn), cộng với bản số hóa thiếu giá mới ở nhiều quận. Chưa tách được hai lý do này.

## Hạn chế
- Nguồn là bản số hóa thứ cấp; chưa đối chiếu được văn bản gốc (vbpl chặn IP; thuvienphapluat 403). HCM: 1.681 dòng đất ở thiếu giá QĐ 79, 250 dòng nghi điền nhầm giá cũ (đã bỏ), 1.524 dòng nguồn đếm nhưng không hiển thị. Hà Nội: Hoàng Mai nghi thiếu phụ lục.
- Khớp gần đúng sai 13–37% (HCM), 15–27% (HN) theo kiểm tay, nhưng nhóm này chỉ chiếm 0,4–0,6% tin.
- S2 Đà Nẵng chỉ 47 phường: KTC rộng; p xấp xỉ chuẩn và KTC phân vị cho kết luận khác nhau về Δ MdAPE (ghi cả hai).
- Không làm hình.

## Cho điều phối
- Số phép thử: **22 phép so** (16 ở bước chính: phép 1 ×4, phép 2 ×6, phép 3 ×6; 6 ở phần đuôi seed 43, 44), mỗi phép tính trên 2 tập tin (toàn bộ, tin khớp); thêm 4 dòng ngữ cảnh K1 − L0 (mô tả). 33 mô hình. Cần điều phối ghi `decision_log.md`, `results/CHI_MUC_PHEP_THU.md`, `results_summary.md`.
- Runner `src/geo/f0_chay.py` PID 23636, 02:37:47–03:00:04, `results/geo/f_trang_thai.json`: `tong = "xong"`, `buoc_loi = []`. md5: `f2_bang.csv` e37abad5a1924f661a994edc165f3521; `f1_dac_trung_hcm.parquet` 3860b2aac2c8110b42d2b2ea3a9eaece; `f1_dac_trung_hn.parquet` b3f90ba2c4eb4fed1cecd703c4b47822.
- File mới: code [f1_lay_bang_gia.py](../../src/geo/f1_lay_bang_gia.py), [f1_noi.py](../../src/geo/f1_noi.py), [f0_chay.py](../../src/geo/f0_chay.py), [f2_tong_hop.py](../../src/geo/f2_tong_hop.py), [f2_ngu_canh.py](../../src/geo/f2_ngu_canh.py); dữ liệu `data/external/bang_gia_dat/` (`ho_chi_minh_tho.parquet`, `ha_noi_tho.parquet`, `hcm_bang.parquet`, `hn_bang.parquet`, `goc/tvnd_*/`; ngoài git); kết quả `results/geo/f1_*`, `f2_*`, `f_oof/`, `f_log.txt`; chạy thử `results/geo/f_thu/`.

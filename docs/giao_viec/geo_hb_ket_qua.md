# Kết quả geo_hb: đường bay (H1) và hạ tầng sắp có (H2)

> Tab geo_ov viết 09/12/2026 theo [20261209_geo_hb.md](20261209_geo_hb.md), khai báo điểm 511 (H1) và 512 (H2). **Phân tích sau, chỉ phần phát triển:**
> - Đà Nẵng: `eval_lib.load_p1`, `tap == "cv"`. Tập kiểm tra cuối do eval_lib đánh dấu; tab không mở file khóa.
> - Bộ thứ hai: `r_lib.nap_dev`, loại id tập kiểm tra geo_q trong code.
>
> Không đổi mô hình cuối, không ghi sổ chung, không commit. Các lựa chọn giao việc chưa quy định được ghi vào [NHAT_KY_geo_hb.md](../geo/NHAT_KY_geo_hb.md) **trước khi** chạy hồi quy. Mục tiêu là đo **mức chênh giá/m² do vị trí**; Δ MdAPE chỉ là số phụ.

## Kết luận
- **H1 (đường bay): chưa phát hiện hiệu ứng.**
  - Bất động sản trong hành lang bay có giá/m² thấp hơn nhóm so sánh khoảng 4–5% ở cả hai thành phố, nhưng KTC 95% đều chứa 0: Đà Nẵng −3,7% [−13,6; +4,6], TP. HCM cũ −4,7% [−10,0; +1,5].
  - Quy ra tiền theo giá trung vị: khoảng −360 triệu đồng/căn ở Đà Nẵng (giá trung vị 9,64 tỷ) và −350 triệu ở TP. HCM cũ (7,5 tỷ). Cả hai chưa phân biệt được với 0.
  - Ở Đà Nẵng, hành lang giả xoay 90° cho +16,5% [+7,8; +28,1], KTC không chứa 0. Nghĩa là phép so "cùng vành, cùng quận" ở đây còn lẫn khác biệt theo hướng và khu vực, nên theo luật 511 không kết luận cho Đà Nẵng.
- **H2 (hạ tầng sắp có): khác nhau giữa hai thành phố.**
  - **Đà Nẵng:** đạt luật đọc ở chiều âm. Bất động sản cách đường sắp có ≤ 500 m có giá/m² thấp hơn **15,8% [−20,0; −11,7]** so với bất động sản ở xa trong cùng phường, tức khoảng **−1,5 tỷ đồng/căn** [−1,9; −1,1 tỷ]. Phép giả cho p một phía 0,000: không lần nào trong 200 lần dịch cho mức âm như vậy.
  - **Lưu ý về con số Đà Nẵng:** chủ yếu do đường sắt quy hoạch (tuyến cao tốc Bắc–Nam trên OSM); chỉ có 20 phường có cả tin gần lẫn tin xa; ở ngưỡng 1.000 m hiệu ứng mất (−2,5% [−7,7; +4,1]). Đây là quan hệ, chưa phải nhân quả: tuyến quy hoạch có thể được vạch qua vùng vốn rẻ.
  - **TP. HCM cũ:** chưa phát hiện. +4,3% [−1,2; +9,8], tức khoảng +320 triệu/căn; phép giả p 0,090.
- **Số phụ:** thêm cột đường bay hoặc cột hạ tầng sắp có vào mô hình không đổi MdAPE ở cả hai bộ. Mọi KTC chứa 0, trong khoảng −0,09 đến +0,15 điểm %.

## Lệnh (từ thư mục gốc, `C:\Users\ADMIN\miniconda3\python.exe`, `PYTHONIOENCODING=utf-8`)
| Bước | Lệnh | Ra |
|---|---|---|
| Trích OSM (chạy nền, 121 giây) | `Start-Process … src/geo/hb0_trich.py` | `data/interim/geo_hb/hb0_way.parquet` (28.920 way, ngoài git), [hb0_log.txt](../../results/geo/hb0_log.txt) |
| H1 đếm | `python src/geo/hb1_duong_bay.py --chi_dem` | [hb_h1_dem.csv](../../results/geo/hb_h1_dem.csv) |
| H1 hồi quy (chạy nền, ~15 phút) | `Start-Process … src/geo/hb1_duong_bay.py` | [hb_h1_he_so.csv](../../results/geo/hb_h1_he_so.csv); từng hồi quy ở `data/interim/geo_hb/h1/`; [hb_h1_log.txt](../../results/geo/hb_h1_log.txt) |
| H2 lọc, kiểm tay | `python src/geo/hb2a_loc.py` | [hb_h2_dem.csv](../../results/geo/hb_h2_dem.csv), [hb_h2_kiem_tay.csv](../../results/geo/hb_h2_kiem_tay.csv) |
| H2 hồi quy và phép giả (chạy nền) | `Start-Process … src/geo/hb2_ha_tang.py` | [hb_h2_he_so.csv](../../results/geo/hb_h2_he_so.csv), [hb_h2_gia.csv](../../results/geo/hb_h2_gia.csv); `data/interim/geo_hb/h2/`; [hb_h2_log.txt](../../results/geo/hb_h2_log.txt) |
| H2 tách (thêm sau khi thấy số) | `python src/geo/hb2b_tach.py`; kiểm trùng đường sắt hiện có (lệnh một dòng) | [hb_h2_tach.csv](../../results/geo/hb_h2_tach.csv), [hb_h2_ray_trung.txt](../../results/geo/hb_h2_ray_trung.txt) |
| Số phụ (chạy nền) | `Start-Process … src/geo/hb3_so_phu.py` | [hb_so_phu.csv](../../results/geo/hb_so_phu.csv); OOF [hb_oof/](../../results/geo/hb_oof/); [hb_so_phu_log.txt](../../results/geo/hb_so_phu_log.txt) |
| Hình | `python src/geo/hb4_hinh.py` | [fig_geo_hb_h1_ban_do.png](../../figures/fig_geo_hb_h1_ban_do.png), [fig_geo_hb_h1_he_so.png](../../figures/fig_geo_hb_h1_he_so.png), [fig_geo_hb_h2.png](../../figures/fig_geo_hb_h2.png) |

Script: [hb_lib.py](../../src/geo/hb_lib.py), [hb0_trich.py](../../src/geo/hb0_trich.py), [hb1_duong_bay.py](../../src/geo/hb1_duong_bay.py), [hb2a_loc.py](../../src/geo/hb2a_loc.py), [hb2_ha_tang.py](../../src/geo/hb2_ha_tang.py), [hb2b_tach.py](../../src/geo/hb2b_tach.py), [hb3_so_phu.py](../../src/geo/hb3_so_phu.py), [hb4_hinh.py](../../src/geo/hb4_hinh.py). Chỉ import script tab khác (`w_lib`, `q_mo_hinh`, `t_lib`, `r_lib`, `n_lib`, `eval_lib`), không sửa.

## Dữ liệu và cách làm (chi tiết lựa chọn: nhật ký)
- **Đà Nẵng:** 43.187 tin phát triển; dùng 37.002 tin có tọa độ đơn vị (bỏ 6.185 tin chỉ có tọa độ mức phường), 1.896 đơn vị. Biến kiểm soát: 22 cột đặc điểm bất động sản L0 (diện tích, loại, mặt tiền/kiệt, số tầng, phòng, cờ mô tả, hướng, tháng).
- **TP. HCM cũ** (bộ thứ hai): 10.443 tin có tọa độ từng tin. Biến kiểm soát như geo_w (họ B, gần hẻm, quãng ra đường không phải hẻm, hướng).
- **Hồi quy:** ln(giá/m²) theo biến vị trí + hiệu ứng cố định (H1: vành × quận; H2: phường) + biến kiểm soát. % = exp(β) − 1. KTC 95%: bootstrap 1.000 lần theo đơn vị; mỗi lần khử trung bình có trọng số lại.
- **Quy ra tiền:** % × giá cả căn trung vị phần phát triển: Đà Nẵng 9.640 triệu, TP. HCM cũ 7.500 triệu.
- **Đường băng** (OSM, ảnh chụp 28/11/2026): Đà Nẵng 17L/35R, 17R/35L; Tân Sơn Nhất 07R/25L, 07L/25R. Chỉ lấy đường băng nằm trong ranh `aeroway=aerodrome` có IATA DAD/SGN; Nước Mặn, Biên Hòa, Long Thành bị loại. Hành lang giả: xoay toàn bộ đường băng +45° và +90° quanh tâm sân bay.

## H1. Đường bay
**Đếm** (hành lang thật, nửa bề rộng 500 m; [hb_h1_dem.csv](../../results/geo/hb_h1_dem.csv) có đủ các bản):
| Thành phố | Vành | Tin / đơn vị trong hành lang | Tin / đơn vị nhóm so sánh |
|---|---|---|---|
| Đà Nẵng | 0–2 km | 1.037 / 69 | 2.879 / 206 |
| Đà Nẵng | 2–4 km | 210 / 31 | 7.767 / 475 |
| Đà Nẵng | 4–6 km | 248 / 30 | 16.279 / 656 |
| Đà Nẵng | cả ba | **1.495 / 130** | 26.925 / 1.333 |
| TP. HCM cũ | 0–2 km | 132 / 36 | 198 / 74 |
| TP. HCM cũ | 2–4 km | 127 / 32 | 1.234 / 374 |
| TP. HCM cũ | 4–6 km | 176 / 28 | 1.177 / 365 |
| TP. HCM cũ | cả ba | **435 / 89** | 2.609 / 769 |

Cả hai thành phố đều ≥ 50 đơn vị trong hành lang, nên được ước. Tuy nhiên số nhóm hiệu ứng cố định (vành × quận) có cả tin trong hành lang lẫn tin so sánh ít: Đà Nẵng 6, TP. HCM cũ 10.

**Hệ số** (% chênh giá/m², KTC 95% bootstrap theo đơn vị; [hb_h1_he_so.csv](../../results/geo/hb_h1_he_so.csv) có thêm KTC sai số chuẩn cụm):
| Thành phố | Nửa bề rộng | Thật | Giả xoay 45° | Giả xoay 90° |
|---|---|---|---|---|
| Đà Nẵng | **500 m** | **−3,73 [−13,62; +4,61]** | +7,96 [−0,18; +16,88] | **+16,47 [+7,78; +28,12]** |
| Đà Nẵng | 300 m | −3,69 [−17,71; +6,13] | +12,97 [+3,03; +22,07] | +27,67 [+14,54; +43,57] |
| Đà Nẵng | 800 m | −2,25 [−10,18; +5,89] | +1,81 [−6,83; +11,88] | +8,17 [+0,31; +17,71] |
| TP. HCM cũ | **500 m** | **−4,71 [−10,03; +1,53]** | +1,34 [−3,27; +6,82] | +0,69 [−11,49; +10,65] |
| TP. HCM cũ | 300 m | −3,39 [−9,05; +4,79] | +2,74 [−2,81; +9,59] | +3,47 [−11,14; +15,92] |
| TP. HCM cũ | 800 m | −4,89 [−8,51; −0,76] | −0,36 [−4,13; +4,27] | −1,63 [−11,40; +7,38] |

![Hành lang bay thật và giả](../../figures/fig_geo_hb_h1_ban_do.png)
![Hệ số đường bay](../../figures/fig_geo_hb_h1_he_so.png)

**Đọc theo luật 511:**
- **Đà Nẵng:** hệ số thật âm nhưng KTC chứa 0, và hành lang giả 90° có KTC không chứa 0 → **không kết luận** (lẫn hướng, vùng). Trên bản đồ, hành lang giả 90° phía đông đi qua khu giá cao hơn dự kiến (đỏ); phía tây hành lang thật là khu giá thấp. Hiệu ứng cố định vành × quận chưa khử được khác biệt này.
- **TP. HCM cũ:** hệ số thật âm, KTC chứa 0 ở bản chính; hai hành lang giả chứa 0 → **chưa phát hiện hiệu ứng**. Bản độ nhạy 800 m có KTC không chứa 0 (−4,89%), nhưng đó chỉ là độ nhạy.

**So với ước đoán:** Đà Nẵng −3% đến −10%, thực tế −3,7% (giá trị điểm trong khoảng, KTC chứa 0); TP. HCM cũ −2% đến −8%, thực tế −4,7% (giá trị điểm trong khoảng, KTC chứa 0).

## H2. Hạ tầng sắp có
**Lọc** ([hb_h2_dem.csv](../../results/geo/hb_h2_dem.csv)):
- Đà Nẵng: 58 way, 94 km giao ranh nới 1 km. Trong ranh có 78 km, trong đó 40 km là đường sắt quy hoạch (chủ yếu đường sắt cao tốc Bắc–Nam), còn lại là cao tốc, quốc lộ và đường chính đang xây.
- TP. HCM cũ: 468 way, 1.250 km. Trong ranh có 781 km: đường sắt quy hoạch 365 km, cao tốc đang xây 147 km, đường chính đang xây 119 km, quốc lộ đang xây 60 km.
- Trong khung trích (trước khi lọc theo ranh), 219 way `highway=construction` ở TP. HCM và 119 ở Đà Nẵng không có thẻ `construction=` nên không được tính, theo định nghĩa.

**Kiểm tay 20 đoạn** (ghi trước khi ước):
- 14 hợp lý: đường sắt cao tốc Bắc–Nam, Metro tuyến 2 đang xây, Metro tuyến 6 quy hoạch, cao tốc TP. HCM – Mộc Bài, song hành Vành đai 3, các nhánh nút giao, hầm chui, cầu Nguyễn Khoái.
- 5 chưa chắc: một đoạn Võ Văn Kiệt (đường đang có) và 4 đoạn không tên hoặc rất ngắn.
- 1 không hợp lý: một sân ga gắn `railway=proposed`.

**Hệ số** (% chênh giá/m² khi gần so với xa, trong cùng phường):
| Thành phố | Ngưỡng gần | Hệ số [KTC 95%] | Tin / đơn vị gần | Phường có cả gần và xa | Tiền, triệu đồng/căn |
|---|---|---|---|---|---|
| Đà Nẵng | **500 m** | **−15,80 [−19,97; −11,68]** | 10.800 / 568 | 20 | −1.523 |
| Đà Nẵng | 300 m | −11,94 [−16,25; −7,56] | 6.342 / 374 | 19 | −1.151 |
| Đà Nẵng | 1.000 m | −2,53 [−7,66; +4,06] | 20.117 / 943 | 26 | −244 |
| TP. HCM cũ | **500 m** | **+4,27 [−1,17; +9,77]** | 1.862 / 751 | 76 | +320 |
| TP. HCM cũ | 300 m | +4,44 [−1,77; +10,31] | 1.099 / 493 | 74 | +333 |
| TP. HCM cũ | 1.000 m | +2,21 [−2,50; +7,14] | 3.592 / 1.217 | 70 | +165 |

**Phép giả** (200 lần dịch 2–5 km, ngưỡng 500 m; [hb_h2_gia.csv](../../results/geo/hb_h2_gia.csv)):
| Thành phố | Thật | Hệ số giả: trung bình, khoảng 95% | p một phía theo dấu |
|---|---|---|---|
| Đà Nẵng | −15,80% | +0,82% [−10,32; +13,26] | **0,000** (< 1/200) |
| TP. HCM cũ | +4,27% | −0,21% [−6,94; +7,33] | 0,090 |

![Hạ tầng sắp có](../../figures/fig_geo_hb_h2.png)

**Đọc theo luật 512:**
- **Đà Nẵng:** KTC không chứa 0 và p phép giả < 0,05 → **"có hiệu ứng hạ tầng sắp có", dấu âm**.
- **TP. HCM cũ:** KTC chứa 0, p 0,09 → **chưa phát hiện**.

**Thêm sau khi thấy số** (chỉ để hiểu con số Đà Nẵng, không đổi kết luận; [hb_h2_tach.csv](../../results/geo/hb_h2_tach.csv)):
- Tách trong một hồi quy:
  - Đà Nẵng: gần đường sắt sắp có −15,44% [−20,13; −10,73] (512 đơn vị, 15 phường có cả hai nhóm); gần đường bộ sắp có −13,08% [−19,83; −6,55] (chỉ 56 đơn vị, 5 phường).
  - TP. HCM cũ: đường sắt +6,63% [−0,43; +13,50]; đường bộ +1,01% [−4,59; +5,92].
- Đường sắt sắp có ở Đà Nẵng **không** trùng đường sắt hiện có: 0% chiều dài nằm trong 500 m quanh đường sắt hiện có. Vậy con số này không phải do lẫn tiếng ồn hay hành lang của đường sắt cũ.

**So với ước đoán** (+2% đến +8%, có thể âm): Đà Nẵng −15,8% (âm, lớn hơn nhiều so với khoảng); TP. HCM cũ +4,3% (giá trị điểm trong khoảng, KTC chứa 0).

## Số phụ: Δ MdAPE ([hb_so_phu.csv](../../results/geo/hb_so_phu.csv))
Bản nền tái tạo đúng: L3 S1 13,387% (lệch dự đoán 0 so với `a0_L3__S1`); E++ 25,643% (lệch 0 so với OOF nền geo_t).

| Bộ, mô hình | + cột đường bay (H1) | + cột hạ tầng sắp có (H2) |
|---|---|---|
| Đà Nẵng, L3 S1 | +0,003 [−0,084; +0,098] | +0,037 [−0,068; +0,117] |
| Bộ thứ hai, E++ (gộp) | −0,090 [−0,340; +0,189] | −0,063 [−0,299; +0,187] |
| Bộ thứ hai, E++ (TP. HCM cũ) | +0,109 [−0,321; +0,480] | +0,147 [−0,294; +0,586] |

Mọi KTC chứa 0: hai nhóm cột không làm mô hình định giá tốt lên. Điều này khớp với việc chúng chỉ chạm một phần nhỏ tin (H1: 1.561 tin Đà Nẵng, 446 tin bộ thứ hai trong hành lang).

## Nhận xét
1. **Phép so sánh "cùng vành, cùng quận" của H1 chưa đủ chặt ở Đà Nẵng.** Hành lang giả xoay 90° cho +16,5% với KTC không chứa 0, lớn hơn mọi hệ số thật. Quanh sân bay Đà Nẵng, giá thay đổi mạnh theo hướng: phía đông về sông Hàn và biển thì đắt, phía tây nam thì rẻ. Trong khi đó chỉ 6 nhóm vành × quận có cả hai loại tin. Muốn đo đường bay ở Đà Nẵng cần nhóm so sánh hẹp hơn (cùng phường hoặc cùng đơn vị lân cận), và đó sẽ là khai báo mới.
2. **Con số −15,8% của H2 ở Đà Nẵng đạt luật nhưng cần đọc thận trọng.** Phần lớn tin "gần" là gần tuyến đường sắt quy hoạch (9.831/10.800 tin). Hiệu ứng chỉ có ở ≤ 500 m và biến mất ở 1.000 m. Chỉ 20 phường đóng góp phép so trong phường. Có ba cách hiểu chưa tách được: (a) thị trường định giá thấp vùng sắp bị giải tỏa hoặc nằm cạnh đường sắt tương lai; (b) tuyến được vạch qua vùng vốn rẻ trong phường, do quy hoạch chọn đất rẻ; (c) thẻ `proposed` trên OSM không đều. Cách (b) nghĩa là đây không phải ảnh hưởng của hạ tầng lên giá.
3. **TP. HCM cũ cho dấu dương** (+4,3%, gần đường sắt +6,6%), cùng chiều kỳ vọng "hưởng lợi hạ tầng", nhưng chưa đạt luật (p 0,09). Thẻ OSM chụp 28/11/2026, còn thời điểm đăng tin của bộ thứ hai chưa rõ. Một số đoạn "đang xây" có thể đã xong trước khi tin được đăng, hoặc ngược lại.

## Cần điều phối xem
- H1 Đà Nẵng: có mở khai báo mới với hiệu ứng cố định phường (thay vành × quận) không, ghi rõ là khai báo sau khi thấy số.
- H2 Đà Nẵng: có cần kiểm tay vị trí tuyến đường sắt quy hoạch trên bản đồ (đi qua phường nào, có phải vùng giải tỏa không) trước khi đưa con số −15,8% lên báo cáo.
- Phép thử của tab này để điều phối ghi vào sổ chung:
  - H1: 18 hồi quy (2 thành phố × 3 bản thật/giả × 3 bề rộng).
  - H2: 6 hồi quy, 400 hồi quy giả, 4 hồi quy tách (thêm sau khi thấy số).
  - Số phụ: 6 phép so Δ MdAPE.

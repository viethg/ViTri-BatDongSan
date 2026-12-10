# Đặc tả: mô hình giá căn hộ Vinhomes, bản 2 (29/11/2026 chiều), ĐÃ DUYỆT (bản 1 + sửa đổi dưới đây)

- **Căn cứ:** `docs/vin/PROMPT_PHIEN_PHU_VIN.md` (mục 2–6 là quyết định đã chốt; đặc tả này chỉ hiện thực hóa chúng cho dữ liệu thật).
- **Số đếm:** phép đếm V1 (`docs/vin/NHAT_KY_VIN.md`), script `src/vin/vin_dem.py`, log `results/vin/log_vin_dem.txt`, bảng `results/vin/vin_dem_tinh.csv`, `results/vin/vin_dem_phan_khu.csv`. Mọi số dưới đây lấy từ log đó.
- **Hai file người dùng duyệt trước khi dựng tập khóa:** `data/labels/vin/ung_vien_ten.csv` (cột `quyet_dinh`: thêm / bỏ) và `data/labels/vin/ban_do_ten.csv` (cột `duyet`; sửa thẳng cột `phan_khu`, `dai_do_thi` nếu cần).
- **Tên trong báo cáo:** "chủ đầu tư V", `ĐT1…ĐTn`, `PK1…PKm` (mã đã có ở `ban_do_ten.csv`; xếp theo số tin, không dùng giá). Tên thật chỉ ở bảng ánh xạ và log.
- **Điểm cần người dùng quyết** được đánh dấu **[Q1]…[Q8]** và gom ở mục 11.

## BẢN 2: SỬA ĐỔI THEO `docs/vin/QUYET_DINH_PHA1_VIN.md` (nhật ký V2). Mục này được ưu tiên hơn thân bản 1.

- **S1 (Q1).** Bước 5 phễu giữ ngưỡng tuyệt đối [0,5; 1.500] triệu/m². Câu "cắt theo phân vị" trong prompt là lỗi của prompt.
- **S2 (Q2).** Thêm **Royal City** làm đại đô thị đứng riêng: tên cột (bỏ dấu) chứa "royal city", không chứa "vinhome", Hà Nội, quận Thanh Xuân. Cùng cách cho tên có "times city" không có "vinhome", quận Hai Bà Trưng → đại đô thị Times City (có "park hill" → phân khu Park Hill, còn lại "(chưa rõ phân khu)"). Báo số tin thêm. Không dùng giá.
- **S3 (Q3), phương án (d), thay mục 3 [Q3] và mục 4:**
  - **Kịch bản chính và chấm tập khóa chỉ dùng tin rõ phân khu, cả khi học lẫn khi kiểm.** Lý do: nhóm "(chưa rõ phân khu)" chứa cả căn của phân khu đang kiểm tra; để nó trong phần học thì mức giá đại đô thị và văn bản đã "thấy" phân khu đó.
  - Nhóm "chưa rõ" không vào tập khóa. Tin "chưa rõ" cùng nhóm tài sản với một tin tập khóa bị bỏ hẳn.
  - Nhóm "chưa rõ" dùng ở hai kịch bản phân tích (đại đô thị chưa thấy; ngẫu nhiên theo tài sản).
  - **Độ nhạy khai báo trước:** kịch bản chính, nhưng phần học có thêm toàn bộ tin "chưa rõ" của phần CV; chấm chỉ trên tin rõ phân khu. Báo như **cận trên lạc quan**, không dùng để quyết, không tính phép thử.
  - Không làm phương án (b).
- **S4 (Q4).** Khử trùng lặp trước, nhận diện sau. Khoảng 340 tin Vinhomes (khoảng 2%) bị mất vì bản giữ lại không ghi Vinhomes: ghi vào giới hạn.
- **S5 (Q5).** c5 = điểm Ridge TF-IDF + 6 cờ, regex `w6_7e_lib.CO` nguyên văn: `chinh_chu`, `ban_gap`, `kinh_doanh`, `view`, `phap_ly_yeu`, `dong_tien`.
- **S6 (Q6).** Thêm "view hồ/công viên" (`view_ho`) vào danh sách đo regex, trong cùng lượt đọc mù 50 tin. Người dùng kiểm **15 tin** (thay 20).
- **S7 (Q7).** Overpass, ưu tiên thấp, giãn cách truy vấn; `data/external/osm_vin/` (không vào git). Lớp đường có tên và POI của TP. HCM lưu file riêng (`hcm_named_highways.json`, `hcm_pois.json`) để phiên khác đọc lại.
- **S8 (Q8).** Hưng Yên dùng mốc trung tâm và sân bay của Hà Nội.
- **S9 (bảng hai cấp, người dùng duyệt).** Symphony thuộc Riverside; **Wonder Park và Wonder City gộp thành một đại đô thị** ("Vinhomes Wonder City"); Galaxy giữ đứng riêng; Lò Đúc 0 tin sau phễu, giữ như đề xuất. `ung_vien_ten.csv` để trống → theo đề xuất (thêm 2 tên Park Hill).
- **S10.** Bảng tọa độ: người dùng chỉ duyệt dòng phiên phụ đánh dấu không chắc.
- **Số phép thử không đổi: 15** (5 QĐ + 10 PT). Bản độ nhạy của S3 là phép mô tả.

## 1. Phễu và nhận diện (đã đếm ở V1)

| Bước | Quy tắc | Căn cứ |
|---|---|---|
| 0 | Mọi tin "Căn hộ chung cư" của tỉnh (bộ gốc 3.500.744 tin; chung cư 762.800) | |
| 1 | Bỏ tin cho thuê (`is_rent`) | như nhà đất, chung cư Đà Nẵng |
| 3 | Giá > 0, diện tích > 0 | không có y |
| 4 | Có phường và (đường hoặc tên dự án) | như chung cư Đà Nẵng (bước 4 nới) |
| 5 | Giá/m² trong [0,5; 1.500] triệu | như chung cư Đà Nẵng; xem **[Q1]** |
| 6 | Khử trùng lặp luật C, trên **toàn bộ chung cư của tỉnh**, khóa vị trí có quận; giữ tin mới nhất | `vin_do_nhanh.py` |
| 7 | Nhận diện Vinhomes trên tin được giữ: cột dự án chứa "vinhome", hoặc cột trống và tiêu đề chứa "vinhome" | quyết định 2.2 |
| 8 | Gán hai cấp tên theo `ban_do_ten.csv`; tin nhận diện theo tiêu đề mà không đọc được đại đô thị thì loại (45 tin) | quyết định 2.3 |

- **Kiểm:** Hà Nội 11.024 và TP. HCM 6.056 tin Vinhomes, khớp đúng phép đo 25/11.
- Tin Vinhomes qua từng bước (đếm trên dòng, trước khử trùng lặp): Hà Nội 29.593 → 19.529 trước luật C; TP. HCM 21.006 → 13.040; Hưng Yên 2.278 → 1.379. Bước mất nhiều nhất là bước 4 (thiếu phường).
- **Nhóm luật C trộn** (có cả tin Vinhomes và tin không Vinhomes): Hà Nội 319 nhóm (tin được giữ không Vinhomes 178), Hưng Yên 269 (139), TP. HCM 64 (25). Tức khoảng 340 tin Vinhomes bị "mất" vì bản giữ lại ghi cột dự án khác hoặc trống. Đề xuất giữ đúng thứ tự của 25/11 (khử trùng lặp rồi mới nhận diện), ghi vào giới hạn.
- **Cờ quảng cáo mở bán** (decision_log điểm 245; chỉ cờ, không loại): Hà Nội 9,8%, TP. HCM 22,1%, Hưng Yên 43,5%.

### 1.1 Tỉnh vào mô hình (≥ 300 tin sau phễu)

| Tỉnh | Tin | Đại đô thị | Phân khu (≥ 30 tin) | Phòng ngủ / phòng tắm / hướng | Vào mô hình |
|---|---:|---:|---:|---|---|
| Hà Nội | 10.995 | 17 | 33 (24) | 91% / 88% / 72% | có |
| TP. HCM | 6.055 | 4 | 11 (10) | 93% / 90% / 52% | có |
| Hưng Yên | 669 | 2 | 4 (2) | 83% / 74% / 72% | có |
| Thanh Hóa | 219 | 1 | 1 | | chỉ đếm |
| Bắc Ninh | 33 | 1 | 1 | | chỉ đếm |
| Bắc Giang | 28 | 1 | 1 | | chỉ đếm |
| Long An, Hải Phòng, Bà Rịa - Vũng Tàu | 4, 3, 1 | | | | chỉ đếm |
| Đà Nẵng | 0 | | | | |

- **Tổng trong mô hình: 17.719 tin, 23 đại đô thị, 48 phân khu** (chưa tính ứng viên). Hưng Yên vào mô hình nhờ Ocean Park 2 và 3 (Văn Giang).
- Số tầng của tòa (`floor_count`) gần như trống (0–3%); không dùng.
- Mọi tỉnh có tháng đăng 06/2025 → 03/2026. Cột quận có ở 100% số tin.
- Ứng viên tên chưa cộng vào bảng trên. Nếu người dùng duyệt đúng đề xuất ở `ung_vien_ten.csv`, số tin đổi rất ít (xem mục 2.1).

## 2. Tên: ứng viên và hai cấp

### 2.1 Ứng viên tên không ghi "Vinhomes" (`ung_vien_ten.csv`)
- Quy tắc tìm và đề xuất (ghi trước ở V1, không dùng giá): khóa = tên phân khu bỏ "the" và tên ngắn của đại đô thị; khóa địa danh không dùng. Đề xuất "thêm" khi tên có cả khóa phân khu và khóa đại đô thị cùng tỉnh, hoặc bỏ tiền tố thì đúng bằng khóa và cùng tỉnh, cùng quận. Còn lại đề xuất "bỏ".
- Kết quả: 168 tên cột khớp khóa (45.193 tin thô). Đề xuất thêm **2 tên, 112 tin sau phễu, đều ở Hà Nội**: "Park Hill Premium Times City" (98) và "Times City Park Hill" (14; 1.051 tin thô, phần lớn mất ở phễu hoặc gộp vào bản sao ghi Vinhomes). Nếu duyệt, Hà Nội thành 11.107 tin, tổng 17.831; số phân khu, đại đô thị không đổi (cả hai vào Park Hill). Đề xuất bỏ 166 tên (13.785 tin sau phễu). Các tên bị đề xuất bỏ phần lớn là dự án khác trùng chữ (ví dụ "… Riverside", "Galaxy …", "Imperia Smart City", "Lumiere …").
- Ghi chú ngoài quy tắc (chỉ nêu, không đưa vào file): "Royal City" (892 tin thô, Hà Nội) là dự án cùng tập đoàn nhưng tên không có trong danh sách phân khu/đại đô thị Vinhomes của dữ liệu, nên quy tắc 2.2 không bắt. **[Q2]**

### 2.2 Hai cấp tên (`ban_do_ten.csv`)
- 69 dòng, gồm 67 khóa tên cột có "vinhome" (mọi tỉnh) và 2 ứng viên đề xuất thêm. Mỗi dòng là một khóa tên cột dự án (bỏ dấu, chữ thường), kèm biến thể gốc, số tin thô và sau phễu, tỉnh/quận/phường phổ biến, đề xuất `phan_khu`, `dai_do_thi`, mã PK/ĐT.
- Tên chỉ khác tiền tố ("phân khu", "khu đô thị", "chung cư") đã gộp (ví dụ hai cách ghi The Beverly của Ocean Park, The Sakura của Smart City). Tên gần giống khác thì **không** tự gộp: ví dụ "The Sapphire (không số)" của Smart City để riêng với Sapphire 2, 3; Wonder Park và Wonder City để riêng.
- 5 dòng ghi "CẦN DUYỆT" ở cột `ghi_chu` (Symphony thuộc Riverside hay đứng riêng; Wonder Park/Wonder City; tên Lò Đúc kèm "Tân Hoàng Minh"; Galaxy).
- **Tin ghi ở cấp đại đô thị** (cột chỉ ghi "Vinhomes Ocean Park", "Vinhomes Grand Park"…) với đại đô thị có nhiều phân khu: 6.829 tin (37,8% số tin Vinhomes) → phân khu "(chưa rõ phân khu)" của đại đô thị đó. Lớn nhất: Ocean Park 1.691, Central Park 1.282, Smart City 866, Golden River 748, Grand Park 740, Times City 634, Ocean Park 2 608. Đo (chưa áp): 1.284 tin trong số này có văn bản nhắc đúng một phân khu của đại đô thị đó; riêng Central Park 633 tin nhắc "Landmark" (thường là "gần Landmark 81", nên con số này thổi phồng). **[Q3]**

## 3. Đơn vị, nhóm, kịch bản, fold

- **Đơn vị** = `phan_khu` (sau bảng hai cấp). Cấp trên = `dai_do_thi`.
- **Nhóm tài sản** (như `cc_dung_pham_vi.py`): nối hai tin khi (tiêu đề, giá, diện tích) trùng, hoặc (tiêu đề, diện tích, phân khu) trùng.
- **Nhóm phân khu** = thành phần liên thông nối các phân khu qua nhóm tài sản (như nhóm dự án của chung cư Đà Nẵng). **Nhóm đại đô thị** = thành phần liên thông nối các đại đô thị qua nhóm tài sản.
- **Kịch bản** (mọi kịch bản chỉ trên phần CV):

| Kịch bản | Cột fold | Chia | Bootstrap | Vai trò |
|---|---|---|---|---|
| Phân khu chưa thấy | `fold_pk_s42` | GroupKFold 5, theo nhóm phân khu, `greedy_folds` seed 42 | theo nhóm phân khu | **chính**, quyết định giữ/bỏ |
| Đại đô thị chưa thấy | `fold_dt` | min(5, số nhóm đại đô thị) = 5 fold, theo nhóm đại đô thị, seed 42 | theo nhóm đại đô thị | phân tích |
| Ngẫu nhiên theo tài sản | `fold_ts_s42` | 5 fold theo nhóm tài sản, seed 42 | theo nhóm phân khu (để KTC không hẹp giả) | phân tích |

- 48 phân khu, nhưng 15 phân khu có ≥ 500 tin và 9 phân khu < 10 tin. Mỗi fold kiểm tra khoảng 8–10 phân khu, nên KTC sẽ rộng. Kịch bản đại đô thị chưa thấy chỉ có 23 đại đô thị, trong đó 3 đại đô thị (Ocean Park, Grand Park, Smart City) chiếm 66% số tin: KTC rất rộng, ghi rõ khi báo.
- **[Q3] Nhóm "(chưa rõ phân khu)" ở kịch bản chính.** Đây là nhóm trộn: tin thật ra thuộc Zurich hay Sapphire nhưng cột không ghi. Nếu Zurich ở fold kiểm tra mà nhóm "chưa rõ" của Ocean Park ở phần học, mô hình đã thấy căn Zurich dưới nhãn khác. Ba cách:
  - **(a, đề xuất)** giữ như prompt (nhóm riêng), nhưng báo thêm R², MdAPE trên tập con chỉ gồm tin rõ phân khu. Phép so quyết định vẫn trên toàn phần CV.
  - (b) gán lại phân khu cho tin "chưa rõ" khi văn bản nhắc đúng một phân khu (luật như luật gán bản 2), phần còn lại giữ nhóm "chưa rõ". Cần đọc tay 30 tin để kiểm luật trước khi áp (khoảng 30 phút).
  - (c) gộp nhóm "chưa rõ" với mọi phân khu của đại đô thị thành một nhóm fold. Sạch nhất, nhưng biến 9 đại đô thị nhiều phân khu thành "đại đô thị chưa thấy" ở kịch bản chính, làm mất câu hỏi chính.

## 4. Tập kiểm tra cuối

- **Chọn theo nhóm phân khu, phân tầng theo tỉnh**, mục tiêu 15%, trần 20% số tin của tỉnh, seed 42, thuật toán của `cc_dung_pham_vi.py` (xáo nhóm, thêm dần khi tổng còn dưới mục tiêu, bỏ qua nhóm làm vượt trần).
- **Không rút nhóm chiếm > 10% tổng số tin.** Ở V1 không phân khu nào vượt 10% (lớn nhất: Ocean Park "chưa rõ phân khu" 9,5%). Đề xuất thêm: **nhóm "(chưa rõ phân khu)" không được rút vào tập khóa** (luôn ở phần CV), vì tập khóa phải là "phân khu chưa thấy" thật. **[Q3]**
- Số phân khu = 48 ≥ 30, nên **giữ phương án chọn theo phân khu**, không cần phương án theo thời gian.
- Ước (chưa dựng): Hà Nội khoảng 1.650 tin, TP. HCM khoảng 900, Hưng Yên chỉ chọn được nhóm nhỏ (Ocean Park 2 "chưa rõ" chiếm 91% số tin của tỉnh và vượt trần 20%), nên Hưng Yên trong tập khóa khoảng 60 tin (9%). Ghi rõ nếu vậy.
- **Tin được bảo vệ:** mọi tin đã in ra để đọc tay trước khi dựng tập khóa. Hiện chưa có (V1 không in tin nào). Mẫu đọc mù regex rút **sau** tập khóa, từ phần CV.
- **Lưu:** `data/lockbox/vin_lockbox_ids.csv` (cột `id_vin`, `id_tinh`, nhóm phân khu, tỉnh). md5 vào nhật ký, commit **trước mọi mô hình**. Sau đó chỉ đọc cột id.
- **Kiểm rò rỉ khi dựng (mục 2b của prompt):**
  - Giao `id_tinh` (dạng "n…", "h…", cùng cách đánh số với `hn_pham_vi.py`, `hcm_pham_vi.py`) với cột id của mọi file trong `data/lockbox/` và `W2/eval/lockbox_ids.csv`, chỉ đọc cột id. Kỳ vọng 0 (các tập đó là nhà đất và chung cư Đà Nẵng; Vinhomes Đà Nẵng = 0). Báo số.
  - Assert: không tin nào ở hai phía; không nhóm phân khu nào trải hai phía; nhóm tài sản trải hai phía = 0.
  - Báo số cặp tin gần trùng văn bản (mô tả chuẩn hóa giống hệt, hoặc tiêu đề chuẩn hóa giống hệt) giữa tập khóa và phần CV.
- **Danh sách chấm (ghi trước, mở một lần ở cuối):** c1, c4 và bậc cuối, ở kịch bản chính. Chỉ số như mục 7. Học trên toàn phần CV với đúng cấu hình đã chốt; mã hóa mục tiêu và điểm Ridge của tin học lấy ngoài fold trong, tin tập khóa lấy từ mô hình khớp trên toàn phần CV; không xem dự đoán từng tin; nhóm con < 30 tin chỉ báo n.

## 5. Trước mô hình: tách phương sai (mô tả)

- Trên phần CV: phương sai ln(giá/m²); tách thành giữa đại đô thị, giữa phân khu trong đại đô thị, trong phân khu (tổng bình phương lồng nhau).
- Trừ phần ảo do nhóm ít tin như G*: thành phần giữa nhóm được trừ J·s² (J = số nhóm, s² = phương sai trong nhóm gộp), như `phan_ra` của `src/w6/w6_phan_ra.py`. Báo cả hai bản (thô và đã trừ), KTC bootstrap theo nhóm đại đô thị.
- Báo kèm theo tỉnh, và riêng tin rõ phân khu (bỏ nhóm "chưa rõ").
- Ước đoán ghi trước ở mục 9.

## 6. Thang mô hình

Mọi bậc: LightGBM, mục tiêu y = ln(giá/m², triệu đồng/m²), một mô hình chung cho mọi tỉnh, chỉ phần CV.

| Bậc | Cột thêm | Tham số |
|---|---|---|
| c0 | ln(diện tích), số phòng ngủ, số phòng tắm, hướng nhà, hướng ban công (category, trống = "(trống)"), tháng đăng, tỉnh (category), + cột regex **đạt kiểm** (6.1) | `PARAMS_V4` |
| c1 | + mức giá khu vực trong fold: `LocationEncoder` lồng nhau tỉnh\|quận → đại đô thị → phân khu (co về cấp cha, như `location_features_p1`), + số tin học của phân khu; fold trong GroupKFold 5 theo nhóm của kịch bản | `PARAMS_V4` |
| c2 | + tọa độ phân khu (x, y theo UTM 48N, 6.2) | `PARAMS_V4` |
| c3 | + OSM tại điểm phân khu (6.3) | `PARAMS_V4` |
| c4 | Tinh chỉnh: đúng 40 cấu hình của `results/w2/p1_v6_cauhinh.csv` (cùng vùng tìm, cùng seed rút). Cột `co_toa_can_ho` không áp cho căn hộ: bỏ qua; 40 cấu hình vẫn khác nhau sau khi bỏ cột này (đã kiểm). Chọn theo R² ở kịch bản chính trên phần CV | tìm |
| c5 | + điểm Ridge TF-IDF trên văn bản đã che (6.5) + cột điều chế **[Q5]** | tham số c4 |

- Ở kịch bản chính, mức giá phân khu của tin kiểm tra luôn trống (bản chất bài toán); mức giá đại đô thị có khi đại đô thị có phân khu khác ở phần học. Ở kịch bản đại đô thị chưa thấy, cả hai cấp trống.
- **Luật giữ** (PROTOCOL 7.2): KTC 95% của ΔR² ở kịch bản chính (bootstrap theo cặp, 1.000 lần, theo nhóm phân khu, seed 42) không chứa 0. c2, c3 (tốn công, dữ liệu mới tải) và c5 cần thêm ΔR² ≥ 0,005. c4 chỉ cần (a). Bậc không giữ thì bậc sau dựng trên bậc giữ gần nhất, ghi rõ.
- **Bộ kiểm rò rỉ c5** (như v8; phép đo): (1) 30 cụm từ hệ số lớn nhất mỗi chiều, đọc xem có mẩu số, đơn vị, tên phân khu; (2) tin gần trùng văn bản giữa các fold; (3) tin mẫu: văn bản lặp ≥ 5 lần (môi giới), báo tỉ lệ và ΔR² khi bỏ chúng khỏi phép chấm; (4) phép giả: xáo văn bản giữa các tin trong cùng fold học, chạy lại c5; đạt khi |ΔR²(giả) − 0| ≤ 0,002. Không đạt thì báo, không nới ngưỡng. Nếu ΔR²(c5 − c4) > 0,02: dừng, kiểm rò rỉ trước khi áp luật.

### 6.1 Regex (đo trước khi dùng)
- **Danh sách đo (ghi trước):** 15 đặc trưng của chung cư Đà Nẵng, cùng mã `src/w4/cc_regex_v2.py`: view biển, view sông, view thành phố/núi/cầu, sổ hồng/đỏ, lâu dài, bàn giao thô/cơ bản, căn góc, condotel/officetel, nội thất đầy đủ, 50 năm, HĐMB, studio, duplex/penthouse/thông tầng, đang cho thuê, tầng của căn (số và nhóm). Kết quả ở Đà Nẵng không chuyển sang: đo lại hết.
- **[Q6]** thêm một đặc trưng mới khai báo trước: "view hồ/biển hồ/công viên" (đại đô thị có hồ trung tâm). Không thêm gì khác.
- Mẫu: 50 tin phần CV, seed 42, văn bản = tiêu đề + 1.500 ký tự đầu mô tả (như `cc_regex_v2.py`). Ghi ra `cache/vin/vin_regex_doc_50.txt` (không vào git).
- **Gán nhãn mù bởi phiên khác** theo prompt soạn sẵn `docs/vin/prompt_doc_mu_regex.md` (khuôn `docs/w2/specs/prompt_doc_mu_vi_tri.md`): chỉ mở file văn bản và file nhãn `data/labels/vin/vin_nhan_regex_50.csv`. **Người dùng mở phiên đó.**
- Người dùng kiểm 20 tin (seed 43 trong 50). Chấm precision/recall; đặc trưng precision < 0,8 (hoặc không bắt tin nào) sửa một lần, chấm trên 50 tin mới (seed 43, không trùng mẫu đầu), vẫn không đạt thì bỏ.

### 6.2 Tọa độ phân khu (c2)
- Bậc 1: tên phân khu/tòa khớp đối tượng OSM có tên (polygon hoặc điểm: `landuse=residential`, `place`, `building` có `name`, `name:en`, `alt_name`) trong khung đại đô thị; khớp như `cc_toa_do_tu_dong.py` (chứa chuỗi ≥ 7 ký tự không chỉ gồm từ chung, hoặc độ giống ≥ 0,75). Nhiều điểm trong 1 km → trung bình; xa hơn → gần tâm đại đô thị nhất.
- Bậc 2: không khớp → tâm đại đô thị (polygon OSM có tên đại đô thị; không có thì trung bình các điểm phân khu bậc 1 của nó).
- Nhóm "(chưa rõ phân khu)" → tâm đại đô thị. Đại đô thị không khớp gì → **dừng, hỏi người dùng** (không tự tra web).
- Bảng `data/labels/vin/toa_do_phan_khu.csv` (mã, tên, vĩ độ, kinh độ, bậc, đối tượng OSM khớp) **người dùng duyệt** trước c2. Hệ tọa độ: **EPSG:32648** (UTM 48N) cho mọi tỉnh; Hà Nội, Hưng Yên và TP. HCM đều nằm trong múi 48 (102–108° Đông). Đà Nẵng dùng 32649, nhưng không có tin Vinhomes.

### 6.3 OSM (c3): tải và tính
- **Nguồn đề xuất: Overpass API** (`overpass-api.de`), gọi bằng `requests` có sẵn, không cài gì. Truy vấn theo khung quanh mỗi đại đô thị: ±6 km cho POI, nước, sử dụng đất, đường có tên, ga; ±1,5 km cho công trình (lớp nặng nhất). Ước dung lượng: vài chục đến khoảng 200 MB JSON (Hà Nội, TP. HCM dày công trình). Lưu `data/external/osm_vin/` (không vào git); nhật ký ghi URL, truy vấn, ngày tải, md5. **[Q7]**
  - Phương án khác: Geofabrik `vietnam-latest.osm.pbf` (khoảng 300 MB) cần cài thư viện đọc PBF (`osmium`); không đề xuất.
- **Cột:** cùng mã và bán kính của `p1_osm_features.py`, tính tại một điểm/phân khu. Bỏ 15 trong 53 cột `OSM_P1`:
  - riêng Đà Nẵng: `kc_bien_m`, `kc_bai_tam_m`, `kc_bien_m_min`, `kc_bai_tam_m_min`;
  - vô nghĩa khi chỉ có một điểm (trùng cột gốc hoặc hằng 0): `kc_song_m_min`, `kc_trung_tam_m_min`, `kc_truong_m_min`, `kc_cho_m_min`, `ti_le_phu_cong_trinh_250m_dolech`, `n_poi_500m_dolech`, `chieu_dai_don_vi_m`, `so_diem`, `dac_trung_muc_phuong`;
  - không tính được ngoài Đà Nẵng (cần ranh giới và dân số phường): `dt_phuong_km2`, `mat_do_dan_so`.
  - Còn **38 cột**, `cap_duong` = cấp đoạn đường có tên gần điểm nhất (như điểm 275), **+ 1 cột khai báo trước:** `kc_metro_m`, khoảng cách tới ga đường sắt đô thị gần nhất: OSM `railway=station|halt` có `station=subway|light_rail|monorail` hoặc `subway=yes` hoặc `light_rail=yes` (bỏ ga đường sắt quốc gia). In danh sách ga theo tỉnh để người dùng xem trước khi chạy c3. **Tổng 39 cột.**
- **Trung tâm và sân bay theo tỉnh** (ghi trước): Hà Nội: Hồ Hoàn Kiếm (tâm mặt nước OSM), sân bay Nội Bài (HAN). TP. HCM: chợ Bến Thành (OSM), sân bay Tân Sơn Nhất (SGN). Hưng Yên: **dùng mốc Hà Nội** (Ocean Park 2, 3 ở Văn Giang là vùng ven Hà Nội; trung tâm tỉnh Hưng Yên xa và không phải nơi người mua so giá) **[Q8]**.
- **Giới hạn ghi trước:** mỗi phân khu một điểm, khoảng 48 điểm khác nhau cho 39 cột; mô hình dễ học thuộc điểm. Đây là lý do ước đoán c3 − c2 nhỏ ở kịch bản chính.

### 6.4 Văn bản (c5)
- **Che số:** đúng luật của `src/w4/w4_2b_che.py` (đọc mã nguồn và exec đoạn định nghĩa, như `hn_che.py`); cổng tự động: còn chữ số, còn đơn vị rõ, đơn vị mơ hồ sau số, chuỗi số bằng chữ: phải bằng 0, khác 0 thì dừng. **Thêm lóng giá** (ghi trước): sau `<số>`, các từ "tỏi", "củ", "lít", "k", "tr", "triệu", "tỷ", "tỉ" bị loại khỏi từ vựng như h8s; đếm và báo tỉ lệ tin có lóng.
- **Che thêm tên phân khu, đại đô thị?** Không: tên vị trí là thông tin hợp lệ và c1 đã có; nhưng bộ kiểm rò rỉ (1) báo cụm tên trong 30 cụm lớn nhất.
- **TF-IDF + Ridge cấu hình 7e** (`w6_7e_lib.tfidf`, `alpha = 3`, n-gram 1–3, `min_df = 20`, `max_df = 0,5`, 50.000 từ). Học **lồng trong fold**: tin học nhận điểm từ 5 fold trong GroupKFold theo nhóm của kịch bản (nhóm phân khu ở kịch bản chính); tin kiểm tra nhận điểm từ mô hình khớp trên toàn tin học. Từ vựng và IDF khớp lại trong mỗi lần.
- **[Q5] 15 cột điều chế của 7e** viết cho nhà đất: độ sâu lô, diện tích sàn (= diện tích × số tầng, mà số tầng trống), hẻm xe hơi, nở hậu, tóp hậu, lô góc, nhà nát… phần lớn hằng 0 hoặc vô nghĩa với căn hộ. Đề xuất: c5 = điểm Ridge + 6 cờ còn nghĩa với căn hộ, ghi trước, regex `w6_7e_lib.CO` nguyên văn: `chinh_chu`, `ban_gap`, `kinh_doanh`, `view`, `phap_ly_yeu`, `dong_tien`. Bỏ `thang_may` (gần như mọi căn hộ đều có) và 8 cột chỉ có nghĩa với nhà đất. Phương án khác: giữ đủ 15 cột như prompt.

## 7. Độ đo và báo cáo
- MdAPE, MdPE, PPE10, PPE20 báo trước; MAE (triệu đồng/m², P̂ = exp(ŷ)), R², RMSE thang log báo sau. KTC 95% bootstrap 1.000 lần theo nhóm của kịch bản, seed 42.
- Sau bậc cuối: G* theo phân khu (như T11b, `phan_ra`); sai số theo tỉnh, theo đại đô thị (mã), theo 10 nhóm giá dự đoán; tin quảng cáo so với tin thường.
- Khoảng dự đoán 80% và 90%: phân vị phần dư ngoài fold kịch bản chính (như `src/w6/khoang_tp.py`), báo độ phủ CV cùng mẫu, CV chéo fold, và trên tập khóa.

## 8. Số phép thử
- Quyết định (kịch bản chính): c1 − c0, c2 − c1, c3 − c2, c4 − c3, c5 − c4 = **5**.
- Phân tích: cùng 5 hiệu ở kịch bản đại đô thị chưa thấy và ngẫu nhiên theo tài sản = **10**.
- **Tổng 15 phép**, tính riêng cho hướng Vinhomes; phiên chính cộng vào tổng dự án sau. Đo regex, tách phương sai, kiểm rò rỉ, khoảng dự đoán là phép đo, không tính.

## 9. Ước đoán ghi trước (chép nguyên mục 5 của prompt; không sửa sau khi thấy số)

- Tách phương sai: giữa đại đô thị 35–55%; giữa phân khu trong đại đô thị 10–25%; trong phân khu 30–50%.
- Kịch bản chính (phân khu chưa thấy): R² c0 0,20–0,45; c1 − c0 +0,15 đến +0,35; c2 − c1 0 đến +0,02; c3 − c2 0 đến +0,02; c4 − c3 0 đến +0,02; c5 − c4 +0,02 đến +0,06. Bậc cuối MdAPE 7–11%, PPE10 50–65%.
- Đại đô thị chưa thấy: bậc cuối MdAPE 12–20%, KTC rất rộng; c2 + c3 giúp nhiều hơn ở kịch bản chính (+0,02 đến +0,10).
- Tin ngẫu nhiên theo tài sản: bậc cuối MdAPE 5–8%.
- Lý do: với đại đô thị, tên dự án đã mang hầu hết thông tin vị trí; tọa độ và OSM chỉ có ích khi đại đô thị chưa thấy.

## 10. Thứ tự, thời gian, điểm người dùng kiểm (máy rảnh, ước)

| # | Bước | Máy | Người dùng |
|---|---|---|---|
| 0 | **Duyệt đặc tả này, `ung_vien_ten.csv`, `ban_do_ten.csv`; trả lời Q1–Q8** | — | 30–60 phút |
| 1 | Áp quyết định tên, dựng phạm vi `data/processed/df_scope_vin.parquet`, nhóm, **tập khóa**, fold; kiểm giao id tập khóa dự án chính; commit md5 | 10–15 phút (dùng lại bản nháp V1, không đọc lại dữ liệu gốc trừ khi thêm ứng viên ở tỉnh mới) | — |
| 2 | Tách phương sai | 5 phút | — |
| 3 | Regex: xuất 50 tin, soạn prompt đọc mù | 5 phút | **mở phiên đọc mù (1–1,5 giờ), kiểm 20 tin (20–30 phút)** |
| 3b | Nếu có đặc trưng sửa: 50 tin mới, đọc mù lần 2 | 5 phút | thêm 1–1,5 giờ |
| 4 | c0, c1 (3 kịch bản) | 5–10 phút | — |
| 5 | Tải OSM (Overpass, ưu tiên thấp, giãn cách truy vấn) | 30–60 phút | — |
| 6 | Tọa độ phân khu; danh sách ga metro | 10 phút | **duyệt bảng tọa độ (20–40 phút)** |
| 7 | OSM tại điểm; c2, c3 | 10–15 phút | — |
| 8 | c4: 40 cấu hình × 5 fold, kịch bản chính (khoảng 14 nghìn tin học mỗi fold); rồi cấu hình chọn trên 2 kịch bản phân tích | 40–80 phút | — |
| 9 | Che văn bản, c5 (3 kịch bản), bộ kiểm rò rỉ | 45–75 phút | — |
| 10 | Mở tập khóa một lần, chấm c1, c4, bậc cuối; khoảng dự đoán | 15–20 phút | **lệnh "mở Vinhomes"** |
| 11 | `results/vin/BAO_CAO_VIN.md`, hình `figures/fig_vin_*.png` | 1–2 giờ viết | đọc |

- **Tổng máy khoảng 3–5 giờ**; người dùng khoảng 3–4 giờ ở các điểm dừng. Bước nào quá 2 giờ máy thì dừng ở điểm lưu và báo.
- Việc nặng (bước 5, 8, 9) chạy ở ưu tiên thấp, một việc một lúc, để không tranh máy với phiên chính.

## 11. Câu hỏi cho người dùng

- **[Q1] Bước 5 phễu:** prompt mục 2b viết "cắt giá/m² theo phân vị, như chung cư Đà Nẵng", nhưng chung cư Đà Nẵng (và PROTOCOL 1.2) dùng ngưỡng tuyệt đối [0,5; 1.500] triệu, không dùng phân vị. V1 đã dùng ngưỡng tuyệt đối (khớp 25/11). Đề xuất giữ ngưỡng tuyệt đối.
- **[Q2]** Royal City (ngoài quy tắc 2.2): bỏ (đề xuất, giữ đúng quy tắc) hay thêm thành đại đô thị đứng riêng?
- **[Q3]** 37,8% tin Vinhomes chỉ ghi cấp đại đô thị: chọn (a) đề xuất, (b) hay (c) ở mục 3; và đồng ý không rút nhóm "chưa rõ" vào tập khóa.
- **[Q4]** Thứ tự khử trùng lặp rồi mới nhận diện (khoảng 340 tin Vinhomes bị mất vì bản giữ lại không ghi Vinhomes): giữ (đề xuất, như 25/11) hay nhận diện trước rồi khử trùng lặp chỉ trong tin Vinhomes?
- **[Q5]** c5: điểm Ridge + 6 cờ còn nghĩa (đề xuất) hay đủ 15 cột điều chế của 7e?
- **[Q6]** Thêm đặc trưng regex "view hồ/công viên" vào danh sách đo?
- **[Q7]** Tải OSM qua Overpass, ước vài chục đến khoảng 200 MB, không cài thư viện: đồng ý?
- **[Q8]** Mốc trung tâm và sân bay của Hưng Yên: dùng mốc Hà Nội (đề xuất)?

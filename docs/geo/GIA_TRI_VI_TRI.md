# Giá trị của thông tin vị trí: luồng geo (geo_a–i)

Nguồn số: [decision_log.md](../../decision_log.md) điểm 444–460, [results_summary.md](../../results_summary.md) mục "Luồng geo", báo cáo [geo_a](../giao_viec/geo_a_ket_qua.md) … [geo_h](../giao_viec/geo_h_ket_qua.md), nhật ký [geo_i](NHAT_KY_geo_i.md). Tất cả là **phân tích sau** trên phần CV (không đụng tập kiểm tra cuối).

Ký hiệu: S1 đơn vị chưa thấy (có lịch sử giá quanh đó); S2 phường chưa thấy; S3 chỉ giữ 10% / 2% nhóm làm tập huấn luyện; L0/K0 chỉ đặc điểm bất động sản; K1/L1 = + mức giá khu vực; L2 = + tọa độ; L3 = + OSM; K5 = mọi dạng vị trí.

> **Tóm tắt cho người dùng — phiên điều phối 06/12 (chạy khi người dùng ngủ, xong 13:35).**
> - **Đã viết** (cuối file): [Chứng minh kết quả âm](#chứng-minh-kết-quả-âm) — bảng 4 kết quả âm, bằng chứng thực nghiệm, phần toán (3.1 một dòng, chặt; 3.2 trần cấp đơn vị ΔR² 0,033–0,036; 3.3 mẫu hữu hạn: khi nào f(Z) giúp, nối với số Đà Nẵng; 3.5 chỗ nào chặt, chỗ nào chỉ lập luận). [Hướng có thể ra kết quả dương](#hướng-có-thể-ra-kết-quả-dương) — 3 nơi cần tìm suy từ mục trên, 14 ý (đã đối chiếu `src/`), chọn 3. Tra tài liệu một lần: [khong_gian_chuyen_giao.md](tra_cuu/research_notes/Đặc%20trưng%20vị%20trí%20hữu%20ích/khong_gian_chuyen_giao.md), [anh_vi_vi_tri.md](tra_cuu/research_notes/Đặc%20trưng%20vị%20trí%20hữu%20ích/anh_vi_vi_tri.md).
> - **Ghi sổ** [decision_log.md](../../decision_log.md): điểm 455–458 (ước đoán + luật đọc, ghi **trước** khi chạy), 459–460 (kết quả; điều phối tự tính lại số chính từ OOF bằng code riêng: khớp).
> - **Đã chạy** (2 tác tử phụ, runner nền, không bước lỗi):
>   - **geo_j** — giá lân cận qua ranh hành chính, PID 22236, 09:50–10:16: **âm**, 0/8 phép đạt (tốt nhất S2 −0,53 điểm %, không qua Holm) → đúng luật nên không chạy kiểm chứng TP. HCM, Hà Nội. [geo_j_ket_qua.md](../giao_viec/geo_j_ket_qua.md).
>   - **geo_k** — hiệu chỉnh mức cục bộ ở thành phố mới (S4), PID 7404, 09:45–12:00: **dương ở 2/3 thành phố**. Với 200 tin có giá tại chỗ, hiệu chỉnh theo quận giảm MdAPE so với một mức chung: Đà Nẵng −2,17 điểm % (25,8 → 23,6%), TP. HCM −4,31 (26,9 → 22,6%); Hà Nội +0,03 (không đạt). Kể cả 1.000 tin vẫn kém mô hình học tại chỗ 3,4–8,3 điểm %; rút phân tầng theo quận không tốt hơn rút ngẫu nhiên. [geo_k_ket_qua.md](../giao_viec/geo_k_ket_qua.md), hình [fig_geo_k_duong_cong.png](../../figures/fig_geo_k_duong_cong.png).
>   - Canh gác [canh_gac_dem.py](../../src/tools/canh_gac_dem.py) PID 18836, giờ dừng đổi 10:00 → 14:00; không phải khởi động lại runner nào.
>   - Số phép thử phiên này: 8 (geo_j) + 3 chính + 54 phụ (geo_k) = 65.
> - **Cần người dùng quyết:**
>   1. **geo_l** (vị trí cấp tin từ chữ số trong văn bản: "cách mặt đường 30 m", "kiệt 2 lớp") chưa chạy: ai gán tay ~100 tin; có cho dùng LLM đọc mô tả không ([20261206_geo_l.md](../giao_viec/20261206_geo_l.md)).
>   2. Có đưa geo_k vào mục [Use case](#use-case-dữ-liệu-thật-của-công-ty) và slide 08/12 không ("vào tỉnh mới: ~50 tin để đặt mức chung, ~200 tin để hiệu chỉnh theo quận, ~1.000 tin thì nên học mô hình tại chỗ").
>   3. Có giao tiếp không (đều phải ghi ước đoán trước): phân rã Hà Nội theo quận (vì sao H1 không giúp); ý 6 (biểu diễn bất biến cho S4).
>   4. Ý 9 (khoảng cách theo mạng đường) cần cài thư viện `osmnx`: chưa cài, chờ người dùng cho phép.
>   5. Chưa commit: file geo_j, geo_k và các file sửa trong phiên này.

## Use case: dữ liệu thật của công ty

### Giả định về dữ liệu công ty (chưa thấy dữ liệu, chỉ là giả định)
- Tọa độ từng giao dịch, sai số cỡ địa chỉ (≤ vài chục mét).
- Giá **giao dịch** thay cho giá rao.
- Thông tin chi tiết có cấu trúc (tầng, năm xây, pháp lý, hướng, mặt tiền/hẻm…).
- Số giao dịch mỗi đơn vị **ít hơn** số tin rao (giao dịch thưa hơn rao) — giả định này quyết định nhiều dòng dưới đây; cần kiểm ngay khi có dữ liệu.

### Khác biệt làm số của ta không chuyển thẳng được
- Tọa độ của ta (trừ bộ Kaggle) là **tâm đơn vị**, không phải của từng tin → phần vi mô trong đơn vị ta gần như không đo được; bằng chứng duy nhất về vi mô là bộ Kaggle TP. HCM.
- Giá rao có nhiễu cấp căn lớn → mọi con số MdAPE tuyệt đối (12,8%, 14,9%…) **không** dùng làm kỳ vọng cho công ty. Giá giao dịch thay giá rao thay đổi kết luận đến đâu: **không kiểm được** với dữ liệu hiện có (G3 trong điểm 444 chỉ là lập luận).
- Có thông tin chi tiết → mô hình nền L0 mạnh hơn; phần giá còn lại cho vị trí lớn hơn hay nhỏ hơn: **không biết**.

### Từng kết quả: còn giá trị gì, cho quyết định nào

| Kết quả | Số chính | Còn giá trị với dữ liệu công ty? | Quyết định nó hỗ trợ |
|---|---|---|---|
| **geo_a A0**: thước đo chung S1/S2/S3 + bậc thang | Đà Nẵng, MdAPE L1 → L3: S1 16,9 → 13,4%; S2 31,0 → 15,9%; S3 2% 28,1 → 24,1% | **Có: cách đo** (khung kịch bản + MdAPE theo bậc) dùng lại nguyên. **Số tuyệt đối: không.** Hướng kết luận (vị trí đáng giá nhất khi khu chưa có lịch sử giá) nhiều khả năng chuyển được | Đầu tư đặc trưng vị trí cho **khu mới / ít giao dịch**, không kỳ vọng nhiều ở khu đã dày giao dịch |
| **geo_a**: ảnh vệ tinh 0,6 m (L4 − L3) | Δ MdAPE −0,07 / −0,18 / −0,05 / +0,06 điểm %, KTC chứa 0 cả 4 kịch bản | Có, dạng **kết quả âm**: trên nền tọa độ + OSM, ảnh không thêm. Chỉ kiểm ở cấp đơn vị, chưa kiểm đặc trưng ảnh cấp từng thửa | **Không mua/xử lý ảnh vệ tinh** cho mô hình định giá, trừ khi có giả thuyết cấp thửa cụ thể |
| **geo_a A1**: văn bản làm cảm biến vị trí | v8 − L3: +0,019 đến +0,028 R²; 67–76% là giữa đơn vị; nhóm vi mô 25% (chọn cụm lồng, geo_h) | **Gần như vô giá trị**: phần văn bản mang chủ yếu là vị trí thô và các trường thiếu; công ty đã có tọa độ và trường có cấu trúc. Chưa kiểm trực tiếp, là suy luận | Không xây mô hình văn bản cho mục đích vị trí; nếu dùng văn bản thì chỉ để trích trường còn thiếu |
| **geo_a A2**: vector vị trí học sẵn (SatCLIP/GeoCLIP) | 8/8 cặp KTC chứa 0 khi đã có OSM | Kết quả âm, chỉ kiểm ở cấp đơn vị | Ưu tiên thấp; OSM đủ |
| **geo_b B1**: đọc bảng giá đất QĐ 59, nối đơn vị | Khớp 75,4% đơn vị, 74,3% tin | Chỉ là **công cụ**; giá trị phụ thuộc geo_e/f (thấp khi có tọa độ). Có địa chỉ chính xác thì nối dễ hơn | Chỉ dùng nếu chọn đưa bảng giá vào (xem geo_e, f) |
| **geo_b B2**: khảo sát nguồn cào có tọa độ | Không nguồn nào có tọa độ từng tin | **Vô giá trị** với công ty (đã có tọa độ). Chỉ giải thích vì sao ta dùng bộ Kaggle | — |
| **geo_c**: nhiễu tọa độ bao nhiêu mét thì mất | Kaggle: còn 93–96% mức tăng R² ở 50 m, 65–71% ở 200 m; theo MdAPE còn 73–80% ở 50 m, 28–33% ở 200 m; tâm phường mất phần lớn | **Giá trị nhất cho công ty**: là yêu cầu độ chính xác định vị. Giới hạn: một bộ (TP. HCM, giá rao), nhiễu ngẫu nhiên, chưa đo nhiễu có hệ thống (gắn về tâm đường, tâm dự án) | Định vị **mức địa chỉ (≤ 50 m) là đủ**; không cần chi cho định vị chính xác hơn. Bản ghi chỉ có tâm phường/tâm dự án thì phải đánh dấu riêng, không trộn như có tọa độ |
| **geo_d**: đường cong độ thưa; sửa G1 | K5 − K1 từ 100% → 2%: Đà Nẵng +0,046 → +0,201; Kaggle +0,056 → +0,152. Dạng k/(n+k) theo số tin cùng phường: **không thấy** | Có, nếu giả định "giao dịch thưa hơn rao" đúng: dữ liệu công ty sẽ giống S3 hơn S1 → vị trí đáng giá hơn số S1 của ta | Đo số giao dịch mỗi phường/đơn vị trước; khu nào cấp gần nhất **không có lịch sử giá** thì dựa vào đặc trưng vị trí, khu dày thì dựa vào giá lân cận |
| **geo_e**: bảng giá nhà nước, Đà Nẵng | Đứng riêng (L0 + giá NN): S2 −7,65 điểm %; trên K5: S2 ≈ 0; trên v8: không lặp → không giữ | Với công ty có tọa độ: **gần như không thêm độ chính xác** (trùng với tọa độ + OSM). Còn giá trị khi bản ghi **thiếu tọa độ** | Không ưu tiên đưa bảng giá vào mô hình chính; giữ làm phương án dự phòng cho bản ghi không định vị được |
| **geo_f**: bảng giá nhà nước, ba thành phố | K1 + giá NN − K1 ở S2: Đà Nẵng −4,30; HCM −0,40; HN −0,59 điểm % (ΔR² đạt Holm 3/3). "Thay được mức giá khu vực" chỉ đúng Đà Nẵng. Bảng HCM, HN là bản chép lại, không phải văn bản gốc | Thấp: ở thành phố lớn chỉ thêm 0,4–0,6 điểm % và đó là khi **chưa có tọa độ**. Bảng còn đổi theo văn bản mới (Đà Nẵng QĐ 45/2025) → tốn công duy trì | Không đáng tích hợp toàn quốc cho mô hình có tọa độ; cân nhắc riêng cho tỉnh nhỏ, ít giao dịch, thiếu tọa độ |
| **geo_g**: G1 kiểm chứng ở HCM, HN (bộ HF) | Hiệu (2% − 100%) của K5 − K1: HCM +0,039, HN +0,161, KTC không chứa 0 (6/6 thành phố × seed) → G1 đúng 4/4 bộ. S2 K3 − K1: HCM +0,036, HN +0,014 | Kết luận G1 có giá trị (như geo_d, nay qua 4 bộ). Công cụ gán tọa độ từ tên đường: **vô giá trị** khi đã có tọa độ, chỉ dùng cho bản ghi thiếu | Như geo_d. Thêm: ở thành phố lớn, khi phường chưa thấy, mức giá quận đã mang nhiều; OSM thêm ít |
| **geo_h**: độ bền A0, chọn cụm lồng | Thứ tự S1 < S3 10% < S3 2% < S2 giữ 3/3 lần chia (chỉ bước 10% → 2% có KTC không chứa 0). Ở 2% phần tăng do tọa độ (+0,19 đến +0,25), OSM thêm −0,006 đến +0,013 | Tăng độ tin cho geo_a, geo_d; không có thông tin mới riêng | Khi thưa, làm **tọa độ** trước (giá lân cận theo khoảng cách, bề mặt giá trơn), OSM sau. Lưu ý ở S2 OSM vẫn thêm 3,4 điểm % (L2 → L3) |
| **geo_i**: S4 thành phố mới (học hai, đoán thứ ba) | Không hiệu chỉnh: MdAPE 30,5–119,3% (sai mức giá chung). Hiệu chỉnh mức bằng 200 tin đích: + OSM −12,9 / −5,5 / −5,4 điểm % (Đà Nẵng / HCM / HN), đạt 3/3; giá nhà nước sau OSM chỉ đạt 1/3 (HN −1,0); bậc đủ vẫn kém học trong thành phố (S2) 8,7–10,2 điểm % | **Có giá trị** cho bài toán vào tỉnh mới: quan hệ "đặc điểm + cấu trúc đô thị (OSM) → giá tương đối" chuyển được giữa thành phố; mức giá chung thì không (kể cả qua bảng giá nhà nước: tỉ lệ giá rao/giá NN ~2,8 / 1,2 / 2,4) | Vào tỉnh mới: dùng mô hình học nơi khác + OSM, **bắt buộc** có vài trăm giao dịch tại chỗ để hiệu chỉnh mức; coi là bản tạm, kém mô hình tại chỗ ~9–10 điểm % |

### Tóm lại (không tô hồng)
- **Dùng được thật:** (1) yêu cầu định vị ≤ 50 m (geo_c); (2) quy tắc "giá trị vị trí lớn khi cấp gần nhất không có lịch sử giá" (G1 sửa, 4/4 bộ); (3) khung đo S1/S2/S3 bằng MdAPE; (4) ba kết quả âm giúp **không tiêu tiền**: ảnh vệ tinh, vector học sẵn, văn bản cho vị trí.
- **Giá trị thấp hoặc không còn:** bảng giá nhà nước khi đã có tọa độ; công cụ cào và gán tọa độ từ tên đường; mọi con số MdAPE tuyệt đối.
- **Chưa biết, phải đo trên dữ liệu công ty:** số giao dịch mỗi đơn vị (quyết định công ty ở S1 hay S3); giá giao dịch có đổi kết luận không; mức tăng vi mô khi có tọa độ từng giao dịch (bằng chứng duy nhất là Kaggle: +0,016 R², −1,60 điểm % ở cấp từng tin); độ bền geo_i (một seed, chưa tính biến động do rút 150.000 tin).

### Bản 1 trang cho phụ lục slide (gợi ý)
| Nếu công ty có tọa độ chính xác + giá giao dịch | Kết quả geo | Nên |
|---|---|---|
| Định vị cần chính xác đến đâu? | geo_c | Mức địa chỉ (≤ 50 m) đủ; tâm phường thì mất phần lớn |
| Đặc trưng vị trí đáng đầu tư ở đâu? | geo_a, d, g, h | Khu/phân khúc chưa có lịch sử giá; ít ở khu dày giao dịch |
| Ảnh vệ tinh, vector học sẵn? | geo_a | Không (không thêm trên tọa độ + OSM) |
| Bảng giá nhà nước? | geo_e, f | Chỉ cho bản ghi thiếu tọa độ |
| Văn bản mô tả? | geo_a, h | Không cho vị trí; chỉ trích trường thiếu |
| Vào tỉnh mới chưa có dữ liệu? | geo_i, geo_k, geo_m | 0 tin: mượn mô hình nơi khác + OSM. ~50–200 tin: mượn rồi hiệu chỉnh theo quận / học thêm (−1 đến −4 điểm %). Từ ~200 tin (Đà Nẵng, Hà Nội) đến ~1.000 tin (TP. HCM) rải đều: tự học tại chỗ tốt hơn. Lạc quan vì mẫu rải đều (điểm 464) |

## Chứng minh kết quả âm

Bốn kết quả "không thêm": (i) ảnh vệ tinh; (ii) vector vị trí học sẵn SatCLIP/GeoCLIP; (iii) bảng giá nhà nước khi đã có tọa độ; (iv) tọa độ/OSM khi lịch sử giá dày. Ký hiệu: Y = ln(giá/m²); X = đặc điểm bất động sản; U = đơn vị; Z = tọa độ tâm đơn vị (hàm của U); f(Z) = đặc trưng tính từ vị trí đơn vị (ảnh tại tâm đơn vị, vector SatCLIP, OSM, giá nhà nước tra theo tên đường + quận cũ).

### 1. "Âm" đúng đến đâu (số đã đo)
| Kết quả | Số (nền) | Đọc |
|---|---|---|
| Ảnh vệ tinh | Sentinel-2 10 m trên v4: −0,0010 [−0,0034; +0,0010] ([results_summary.md:1898](../../results_summary.md#L1898)); ảnh 0,6 m trên v4: −0,0026 [−0,0060; +0,0003] ([results_summary.md:2035](../../results_summary.md#L2035)); geo_a L4 − L3: −0,07 / −0,18 / −0,05 / +0,06 điểm % (S1 / S2 / S3 10% / S3 2%), KTC chứa 0 cả bốn ([geo_a_ket_qua.md:28](../giao_viec/geo_a_ket_qua.md#L28)) | Âm thật, KTC hẹp: loại được mức tăng > +0,001 R² ở S1 |
| SatCLIP / GeoCLIP | Trên L1 + OSM: 8/8 cặp KTC chứa 0. Đứng riêng: 74–104% mức tăng của OSM. So tọa độ thô: S2 SatCLIP **−2,39 điểm %** (p Holm 0,025), S3 2% **+2,46** (kém hơn) ([geo_a_ket_qua.md:92](../giao_viec/geo_a_ket_qua.md#L92)) | Âm khi đã có OSM. Nhưng có một kết quả dương so với tọa độ thô (dùng ở mục 3.4) |
| Bảng giá nhà nước, đã có tọa độ | K5 + giá − K5: S1 +0,0043 R² [0,0005; 0,0091] (−0,21 điểm %); S2 +0,0034 [−0,0013; 0,0100] (0,00); S3 10% −0,34 / −0,43 / −0,40 điểm % (ba lần chia, KTC không chứa 0); S3 2% −0,17 [−0,48; +0,18]; v8 + giá ở S1 +0,0020, không lặp ở seed 43/44 ([decision_log.md:2616](../../decision_log.md#L2616)); S4 sau OSM đạt 1/3 | **Gần 0, không phải 0**: ≤ 0,5 điểm %; có dương nhỏ ở S3 10% |
| Tọa độ / OSM khi dày | Chia ngẫu nhiên (đơn vị đã thấy): mỗi bậc tọa độ, OSM, ảnh thêm < 0,005 R² ([results_summary.md:1506](../../results_summary.md#L1506)); OSM ngoài tọa độ +0,005 ([results_summary.md:328](../../results_summary.md#L328)). Bộ HF 100%, S1: K5 − K1 TP. HCM +0,0062 (−0,28 điểm %), Hà Nội +0,0156 (−0,76). Giá 10 đơn vị gần nhất trên v7, S1: +0,0008 [−0,0016; +0,0035] | **Nhỏ, không phải 0.** Ngoại lệ: Đà Nẵng S1 L3 − L1 +0,045 (16,9 → 13,4%) vì S1 giấu lịch sử của chính đơn vị |

### 2. Bằng chứng thực nghiệm: vì sao tin được các số âm
- **Đối chứng dương (khung đo bắt được tín hiệu thật):** đặc trưng vi mô từ tọa độ từng tin (Kaggle) so với tọa độ xáo trong đơn vị: +0,0314 [+0,0245; +0,0383] ([geo_c_ket_qua.md:14](../giao_viec/geo_c_ket_qua.md#L14)). Cùng khung đo tách được cả mức +0,0020 [0,0002; 0,0040] (v8 + giá nhà nước, seed 42). → Âm không do khung đo kém nhạy.
- **Đối chứng âm (phép giả):** xáo văn bản ΔR² −0,0002 đến +0,0002, 6/6 KTC chứa 0; bộ kiểm rò rỉ S2 đạt (geo_a, geo_h).
- **Chọn lồng:** geo_h làm lại chọn cụm từ trong fold → bản cũ lạc quan 0,005–0,007 R², kết luận giữ. Với ảnh: PCA khớp trên mọi điểm kể cả điểm kiểm tra, tức lệch **về phía có lợi cho ảnh**, ảnh vẫn ≈ 0 → kết quả âm bền với lệch này.
- **Lặp:** seed 43/44 (geo_e: v8 + giá không lặp → không giữ); 3 lần chia (geo_h); 6/6 thành phố × seed (geo_g).
- **Nhiều bộ, nhiều kịch bản:** G1 đúng 4/4 bộ; S4 ba hướng (geo_i).
- **Giới hạn chung:** mọi phép ở **cấp đơn vị** (ảnh, vector, OSM tính tại tâm đơn vị); một mô hình học (LightGBM `V6_PARAMS`); giá rao.

### 3. Toán

#### 3.1 Tổng thể (chặt)
Nếu f(Z) chỉ dùng Z thì σ(X, Z, f(Z)) = σ(X, Z), nên **E[Y | X, Z, f(Z)] = E[Y | X, Z]**: sai số bình phương nhỏ nhất có thể đạt (rủi ro Bayes) không đổi khi thêm f(Z).
- Đẳng thức, không cần giả định phân phối. Giả định duy nhất: f(Z) không mang gì ngoài vị trí đơn vị. Đúng với cách ta tính: ảnh một thời điểm tại tâm đơn vị; SatCLIP(Z); OSM quanh tâm đơn vị; giá nhà nước tra theo tên đường + quận cũ (hàm còn thô hơn đơn vị).
- **Hệ quả:** mọi mức tăng (dương hay âm) của f(Z) mà ta đo được đều là **hiệu ứng mẫu hữu hạn**: f giúp hay cản bộ học ước lượng E[Y | X, Z], không thêm thông tin. Muốn có thông tin mới phải dùng đặc trưng **không là hàm của đơn vị**: khác nhau giữa các tin trong cùng đơn vị, hoặc đến từ dữ liệu khác (giá của tin khác, dữ liệu thành phố đích).
- Bảng giá nhà nước là hàm của đơn vị, nhưng **bản thân hàm** do người lập bảng xây từ nhiều năm giao dịch: đó là tri thức có trước nén vào f. Theo 3.1 nó vô ích khi dữ liệu vô hạn; khi n nhỏ thì có ích (3.3).

#### 3.2 Chặn trên đo được cho mọi đặc trưng cấp đơn vị (chặt, giả định hiệu chỉnh cộng)
Gọi r là phần dư ngoài fold của mô hình hiện có ở S1. Hiệu chỉnh cộng tốt nhất bằng một hàm bất kỳ của đơn vị là c(U) = E[r | U], và nó giảm MSE đúng bằng Var(E[r | U]), tức phần phương sai **giữa đơn vị** của phần dư. Tuần 4 đã đo phần này (đã trừ nhiễu trong đơn vị): **0,036 [0,029; 0,044] với v6; 0,033 [0,027; 0,039] với v7** (thang 1 − R², Đà Nẵng, S1; [results_summary.md:2337](../../results_summary.md#L2337)). Phần **trong đơn vị** 0,120–0,123: không đặc trưng cấp đơn vị nào với tới.

Nối với số đo (tỉ lệ so với trần ~0,033–0,036): ảnh 10 m KTC trên +0,0010 (≈ 3%); ảnh 0,6 m KTC trên +0,0003 (≈ 1%); giá nhà nước trên v8 +0,0020 (≈ 6%); giá 10 đơn vị gần nhất +0,0008 (≈ 2%); văn bản lấy 0,0032 của phần giữa đơn vị (≈ 9%). → Ở S1 còn khoảng **0,03 R² chỗ trống cấp đơn vị**, chưa đặc trưng nào lấy được; còn 0,12 nằm trong đơn vị.

Không chặt ở hai chỗ: (1) chỉ chặn hiệu chỉnh **cộng**; f(U) tương tác với X (vd. đổi độ dốc theo diện tích ở từng khu) có thể vượt, chưa đo; (2) đo ở v6/v7, một lần chia; v8 chưa đo.

#### 3.3 Mẫu hữu hạn: khi nào f(Z) giảm sai số ước lượng
Mô hình (chặt dưới giả định hiệu ứng ngẫu nhiên Gauss, phương sai đã biết): Y = g(X) + m_U + ε, Var(ε) = σ² (trong đơn vị), m_U có trung bình là mức cấp trên và phương sai τ² (giữa đơn vị). Ước lượng tốt nhất của m_U từ n tin của đơn vị là trung bình co về cấp trên (đúng kiểu mã hóa mức giá khu vực ta dùng), sai số V(n) = σ²/(n + k) với k = σ²/τ².
Giả sử f nắm được tỉ lệ ρ² của τ² (m_U = h(f_U) + phần còn lại có phương sai (1 − ρ²)τ²) và h biết trước. Co về h(f_U) cho V_f(n) = σ²/(n + k_f), k_f = k/(1 − ρ²). Mức giảm:

  **Δ(n) = V(n) − V_f(n) = σ²(k_f − k) / [(n + k)(n + k_f)];  Δ(0) = ρ²τ²;  Δ(n)/V(n) = ρ²·k_f/(n + k_f).**

1. Lợi ích lớn nhất khi cấp gần nhất **không có lịch sử giá** (n = 0) và bằng ρ²τ²; khi n ≫ k_f nó giảm theo 1/n² (Δ ≈ ρ²τ²·k·k_f/n²).
2. Dạng k/(n + k) của G1 (điểm 444) xuất hiện **ở cấp đơn vị**, với hằng số k_f. Ở S1 đơn vị luôn có n = 0 (bị giấu), nên lợi ích bằng ρ²τ² và không phụ thuộc số tin cùng phường; ở cấp phường k = 0,4–6 ≪ n nên k/(n + k) ≈ 0 ở mọi phường còn tin. Hai điều này khớp geo_d (không thấy dốc theo số tin cùng phường) và khớp G1 dạng sửa "có/không lịch sử giá". **Đây là lập luận viết sau khi thấy số geo_d, chưa kiểm trước.**
3. Thay số Đà Nẵng: σ² ≈ 0,123; phần còn lại (1 − ρ²)τ² ≈ 0,036 (trần v6); ρ²τ² ≈ 0,045 (L3 − L1 ở S1) ⇒ τ² ≈ 0,081, k ≈ 1,5, k_f ≈ 3,4, ρ² ≈ 0,56. Dự đoán cho chia ngẫu nhiên (đơn vị đã thấy; n trong tập huấn luyện ≈ 0,8(n_U − 1), lấy trung bình theo phân bố n thật: 43.187 tin, 2.973 đơn vị, trung vị n theo tin 51): **Δ ≈ +0,002 R²**. Đo thật ở chia ngẫu nhiên: +0,005 đến +0,011 (tọa độ + OSM trên mốc có mức giá khu vực, tuần 2–3). Cùng bậc "nhỏ" nhưng thấp hơn 2–5 lần, nên mô hình co rút chỉ nắm một phần (phần còn lại có thể do tương tác, hoặc mã hóa mức giá trong fold chưa tối ưu). **Không coi là kiểm chứng:** σ², τ² lấy từ mô hình và kịch bản khác; ở S1 công thức dùng chính số 0,045 nên là vòng tròn.
4. **Chi phí ước lượng h** (lập luận, giả định tuyến tính): thêm d cột học trên M đơn vị tốn khoảng (τ_r² + σ²/n̄)·d/M, với τ_r² = (1 − ρ²)τ². Đà Nẵng S1, d = 32 (PCA ảnh), M ≈ 2.400, n̄ ≈ 14,5: ≈ (0,036 + 0,0085)·32/2.400 ≈ 0,0006 R². Với số đo ảnh −0,0010 [−0,0034; +0,0010] thì ảnh nắm được tối đa cỡ (0,0010 + 0,0006)/0,036 ≈ **4–5% phần còn lại giữa đơn vị**. Chỉ là cỡ độ lớn (LightGBM không phải hồi quy tuyến tính).

#### 3.4 Bốn điều kiện để f(Z) cho kết quả dương, đối chiếu số đã đo
| Điều kiện | Cơ chế | Số đã đo |
|---|---|---|
| n nhỏ ở cấp gần nhất | 3.3 ý 1 | L3 − L1: S1 +0,045; S3 10% +0,070; S3 2% +0,200; S2 +0,468; chia ngẫu nhiên < 0,005 mỗi bậc |
| Biểu diễn hợp cấu trúc hàm giá hơn tọa độ thô (thiên hướng quy nạp) | Cây chia theo trục trên kinh/vĩ độ cho bề mặt bậc thang; f trơn nội suy sang vùng chưa thấy tốt hơn, nếu độ trơn đúng thang | SatCLIP so tọa độ thô: S2 −2,39 điểm % (một hàm của Z thắng chính Z), nhưng S3 2% +2,46 (kém). Không phải "trơn hơn là tốt hơn" |
| Tri thức có trước nén trong f | f do người khác học từ dữ liệu khác, thay vai trò mức cấp trên | L0 + giá nhà nước ở S2 −7,65 điểm % khi K1 vô dụng; sau OSM ≈ 0 (ρ² của phần còn lại nhỏ) |
| Chuyển giữa thành phố | 3.1 chỉ đúng **trong một phân phối**. Kinh/vĩ độ hai thành phố không chồng nhau nên E[Y \| Z] học ở nguồn vô dụng ở đích; chỉ f có miền giá trị chung và quan hệ giá gần bất biến mới chuyển được. Chặn trên có sẵn (Ben-David và cs., 2010, *Machine Learning* 79): sai số ở đích ≤ sai số ở nguồn + độ lệch phân phối của f giữa hai nơi + λ (sai số của hàm chung tốt nhất). λ lớn khi mức giá chung khác nhau | geo_i: chưa hiệu chỉnh 30,5–119,3%; hiệu chỉnh mức bằng 200 tin (giảm λ) rồi OSM −12,9 / −5,5 / −5,4 điểm % (3/3); giá nhà nước làm cầu nối 1/3 (tỉ lệ giá rao/giá NN 2,8 / 1,2 / 2,4 ⇒ quan hệ giá theo f không bất biến) |

#### 3.5 Chỗ nào chặt, chỗ nào chỉ lập luận
| Mệnh đề | Mức |
|---|---|
| E[Y \| X, Z, f(Z)] = E[Y \| X, Z] | Chặt (đẳng thức); giả định f chỉ dùng Z |
| Trần cấp đơn vị 0,033–0,036 chặn mọi hiệu chỉnh cộng theo đơn vị ở S1 | Chặt theo định nghĩa, ước lượng có KTC; không phủ tương tác với X |
| Công thức Δ(n), Δ(0) = ρ²τ² | Chặt dưới mô hình hiệu ứng ngẫu nhiên, phương sai biết, h biết; với LightGBM chỉ là lập luận |
| Giải thích geo_d bằng k ở cấp đơn vị | Lập luận sau khi thấy số; chưa kiểm |
| Dự đoán chia ngẫu nhiên +0,002 so với đo +0,005 đến +0,011 | So cỡ độ lớn, không phải kiểm chứng |
| Chi phí ước lượng 0,0006; ảnh ≤ 4–5% phần còn lại | Cỡ độ lớn, giả định tuyến tính |
| Chặn trên khi chuyển thành phố | Định lý có sẵn; không tính được số (độ lệch phân phối khó ước) |
| Thông tin **trong đơn vị** (cấp từng tin, 0,12 của 1 − R²) | Các kết quả âm **không nói gì** về phần này; bằng chứng duy nhất là Kaggle (+0,016 R², −1,60 điểm %) |

## Hướng có thể ra kết quả dương

### 1. Suy từ mục "Chứng minh kết quả âm": tìm ở đâu
- **N1. Thông tin không là hàm của đơn vị** (3.1 không chặn):
  - N1a: khác nhau giữa các tin **trong** cùng đơn vị (phần 0,12 của 1 − R², gấp ~3,5 lần trần cấp đơn vị);
  - N1b: đến từ **dữ liệu khác** — giá của tin khác dùng theo cách mà mã hóa mức giá theo cấp hành chính chưa dùng (qua ranh phường), hoặc vài trăm giao dịch ở thành phố đích.
- **N2. n nhỏ ở cấp gần nhất** (S2, S3, khu mới): lợi ích tối đa ρ²τ² (3.3). Cần tri thức có trước, hoặc cách mượn giá từ hàng xóm tốt hơn lùi về mức quận.
- **N3. Chuyển giữa thành phố** (S4): cần biểu diễn có miền giá trị chung và quan hệ giá gần bất biến; mức giá chung phải lấy từ dữ liệu đích (λ trong chặn Ben-David).
- Đặc trưng **là hàm của đơn vị** (ảnh, nhúng vị trí, khoảng cách theo mạng đường tính ở tâm đơn vị…) ở S1 bị chặn bởi trần ~0,033 và theo số đo hiện có chỉ lấy được vài %. Chúng chỉ đáng thử ở N2/N3, qua thiên hướng quy nạp.

### 2. Danh sách ý (lập luận viết trước khi xem số của ý đó)
Cột "Đã làm?" kiểm trong `src/` và [CHI_MUC_PHEP_THU.md](../../results/CHI_MUC_PHEP_THU.md).

| # | Ý | Nơi | Vì sao có thể dương | Đã làm? | Dữ liệu | Chi phí | Rủi ro rò rỉ |
|---|---|---|---|---|---|---|---|
| 1 | **Giá lân cận qua ranh hành chính** (giá trung bình / phần dư của K đơn vị gần nhất trong tập huấn luyện) ở S2, S3 | N1b, N2 | Khi phường chưa thấy, mức giá khu vực lùi về **quận** (rộng, không đồng nhất); tin gần nhất theo khoảng cách nằm ở phường kề. Cây trên kinh/vĩ độ chỉ học được điều này gián tiếp, theo bậc thang. Bằng chứng gián tiếp: SatCLIP (trơn) hơn tọa độ thô −2,39 điểm % ở S2 | Một phần: 7d (v7 + trung bình 10 đơn vị gần, **chỉ S1**) +0,0008, KTC chứa 0. Chưa làm ở S2/S3, chưa làm bản phần dư | Sẵn | Thấp–vừa (học lại LightGBM; bản phần dư cần OOF lồng) | Vừa: chỉ dùng giá tập huấn luyện của fold; hàng huấn luyện phải loại chính đơn vị (S1, S3) / phường (S2) của nó |
| 2 | **Hiệu chỉnh mức cục bộ ở thành phố mới** (theo quận co về toàn thành phố, hoặc làm trơn theo khoảng cách) thay một trung vị cho cả thành phố | N1b, N3 | Sai lệch mức giữa hai thành phố khó đều trong không gian (tỉ lệ giá rao/giá NN đã khác nhau giữa thành phố, nhiều khả năng khác cả giữa quận). 200 tin đích là thông tin không phải hàm của Z. Co rút theo quận là đúng công thức 3.3 với n = số tin hiệu chỉnh mỗi quận | Chưa: geo_i chỉ dùng trung vị toàn cục (20 lần rút) | Sẵn: dự đoán đã lưu ở `results/geo/i_oof/` | **Rất thấp** (không học lại mô hình) | Thấp nếu tin hiệu chỉnh bị loại khỏi phần chấm và mọi tham số chọn chỉ trong tin hiệu chỉnh |
| 3 | **Vi vị trí cấp tin từ chữ số trong văn bản** mà v8 đã che: khoảng cách vào trong kiệt ("cách mặt đường 30 m"), "kiệt N lớp", kiệt cụt/thông, khoảng cách tới biển/đường lớn do người đăng ghi | N1a | Khác nhau giữa các tin trong cùng đơn vị → không bị 3.1 chặn; với tới phần 0,12. v8 che mọi con số nên chưa thấy các số này. Kaggle (tọa độ từng tin): vi mô +0,016 R² | Một phần: `road_width` (độ rộng đường/kiệt), cờ `co_kiet`, `co_oto` đã có trong L0; số khoảng cách bị loại có chủ đích (`RULE_DIST`) | Văn bản sẵn; cần gán tay ~100 tin để đo độ đúng regex | Vừa (gán tay) | Vừa: số có thể là giá; bắt buộc đơn vị m/km + từ ngữ cảnh; quét từ vựng |
| 4 | Giá nhà nước **đúng vị trí của tin** (VT1 mặt tiền; VT2–VT5 trong kiệt theo độ rộng) | N1a + tri thức có trước | VT2–5 khác nhau trong cùng đơn vị; bảng mã hóa mức giảm theo vị trí kiệt của từng đường | Chưa: geo_e chỉ dùng VT1 (hàm của đơn vị) | Sẵn: `dn_2025.parquet` có VT2–5 cho 662 đường (chỉ Đà Nẵng) | Thấp | Thấp. Nhưng `co_kiet` + `ln_road` đã có, cây đã học "trong kiệt rẻ hơn" → phần mới chỉ là tỉ lệ riêng từng đường, kỳ vọng nhỏ |
| 5 | Định vị lại từng tin theo số nhà/số kiệt dọc tuyến đường; ghép đoạn "Từ – Đến" của bảng giá | N1a | Vị trí dọc tuyến của đường dài đổi giá (278 đường nhiều đoạn) | Chưa (geo_b ghi "chưa làm") | Số nhà ít khi có (chưa đo tỉ lệ) | Cao | Thấp |
| 6 | **Biểu diễn bất biến giữa thành phố**: OSM chuẩn hóa theo phân vị trong từng thành phố; khoảng cách chia bán kính đô thị | N3 | Giảm số hạng "độ lệch phân phối của f" trong chặn Ben-David | Chưa | Sẵn (khung geo_i) | Thấp–vừa (học lại 12 mô hình) | Thấp (phân vị tính trên đặc trưng, không dùng giá) |
| 7 | Thiết kế mẫu hiệu chỉnh ở thành phố mới: rút phân tầng theo quận thay rút ngẫu nhiên; đường cong 50 → 1.000 giao dịch | N3 | Phủ đều không gian thì ước sai lệch mức từng quận tốt hơn | Chưa | Sẵn | Rất thấp | Thấp | 
| 8 | Bề mặt giá trơn: quá trình Gauss / kriging phần dư thay cây cho thành phần vị trí | N2 | Thiên hướng quy nạp (3.4); tài liệu định giá dùng kriging phần dư | Chưa | Sẵn | Vừa | Vừa (như ý 1) — gộp vào ý 1 dạng phần dư |
| 9 | Khoảng cách / thời gian đi theo mạng đường (thay đường thẳng) | hàm của Z | Theo 3.1 không thêm thông tin; chỉ có thể giúp qua thiên hướng quy nạp, nơi có sông/cầu (Đà Nẵng có sông Hàn) | Chưa (không có `networkx`/`osmnx` trong `src/`) | pbf sẵn; **phải cài thư viện** → hỏi trước | Vừa–cao | Thấp |
| 10 | Mật độ tin rao / tỉ lệ "cần bán gấp" theo đơn vị, theo tháng (thanh khoản) | N1b | Tín hiệu thị trường, không phải hàm của Z | Chưa (chỉ có cờ `co_can_gap` cấp tin) | Sẵn | Thấp | Vừa: đếm phải chỉ dùng tập huấn luyện; tin đăng lại làm nhiễu |
| 11 | Đô thị hóa 2016–2023 (Open Buildings 2.5D), tốc độ xây mới quanh đơn vị | hàm của Z | Vẫn là hàm của vị trí → bị trần 0,033 ở S1 | Chỉ khảo sát (T8) | Phải tải | Vừa | Thấp |
| 12 | Ảnh đường phố (Mapillary) cấp đơn vị | hàm của Z | Như 11 | Khảo sát T8 | Phải cào | Cao | Thấp |
| 13 | LLM đọc mô tả để ước vị trí cấp tin ("gần chợ Hàn", "cách biển 300 m") | N1a | Như ý 3 nhưng rộng hơn | Chưa | Văn bản sẵn; tốn API | Vừa–cao | Vừa (như ý 3) |
| 14 | Kiểm dạng k_f/(n + k_f) ở cấp đơn vị (chia ngẫu nhiên, lợi ích theo n của đơn vị) | — | Không phải hướng dương; kiểm lý thuyết 3.3 | Chưa | Sẵn | Thấp | Thấp — để sau |

### 3. Chọn
- **geo_j (ý 1 + 8): giá lân cận qua ranh hành chính, S1/S2/S3** — khai phá ở Đà Nẵng, kiểm chứng TP. HCM, Hà Nội. **Kết quả: âm**, 0/8 đạt ở Đà Nẵng, không chạy kiểm chứng (điểm 459, [geo_j_ket_qua.md](../giao_viec/geo_j_ket_qua.md)).
- **geo_k (ý 2 + 7): hiệu chỉnh mức cục bộ ở thành phố mới** — rẻ nhất, hữu ích nghiệp vụ ("vào tỉnh mới cần bao nhiêu giao dịch, rút thế nào"). **Kết quả: dương ở 2/3** (Đà Nẵng −2,17, TP. HCM −4,31 điểm %; Hà Nội không đạt) (điểm 460, [geo_k_ket_qua.md](../giao_viec/geo_k_ket_qua.md)).
- **geo_l (ý 3): vi vị trí cấp tin từ chữ số văn bản** — đã viết giao việc, **chưa chạy**: cần gán tay ~100 tin (người dùng hoặc điều phối gán) và chốt quy tắc che số giá.
- Không chọn: 9 (phải cài thư viện; theo 3.1 kỳ vọng thấp), 11–12 (hàm của Z, bị trần), 5, 13 (đắt), 4 (trùng phần lớn với cờ kiệt đã có), 10 (kỳ vọng thấp, dễ nhiễu do đăng lại), 6 (để sau geo_k: nếu hiệu chỉnh cục bộ đạt thì phần còn lại của S4 mới đáng tách).

### 4. Tài liệu ngoài (tra 06/12; ghi chú đầy đủ, kèm mức kiểm từng nguồn: [khong_gian_chuyen_giao.md](tra_cuu/research_notes/Đặc%20trưng%20vị%20trí%20hữu%20ích/khong_gian_chuyen_giao.md), [anh_vi_vi_tri.md](tra_cuu/research_notes/Đặc%20trưng%20vị%20trí%20hữu%20ích/anh_vi_vi_tri.md))
Nguồn đánh dấu (tt) = đã đọc toàn văn; (tóm tắt) = chỉ đọc tóm tắt, số chưa kiểm.
- **Thành phần vị trí thứ hai trùng thông tin thêm rất ít**: Bourassa, Cantoni, Hoesli 2007 (JREFE; Auckland) (tt): biến giả khu vực đưa PE10 39,8 → 46,8%; kriging **thêm trên** biến giả khu vực chỉ +2,2 đến +2,5 điểm (49,0–49,3%); mô hình tự hồi quy không gian dự đoán kém OLS. Deppner, Cajias 2022 (JREFE; Frankfurt) (tt): XGBoost có tọa độ + khoảng cách OSM R² 0,852, MAPE 12,89% (không có: 0,803; 15,85%); ở mô hình có trễ giá láng giềng, thêm tọa độ không đổi gì. → Khớp 3.1–3.2 và cho căn cứ cỡ độ lớn của geo_j (dương nhỏ khi dày).
- **Giá láng giềng hơn đặc trưng vùng**: Case, Clapp, Dubin, Rodriguez 2004 (JREFE) (tóm tắt); MOSAIKS (Rolf và cs. 2021, Nature Communications) (tt): ở khoảng cách gần, nội suy từ giá lân cận nhỉnh hơn ảnh vệ tinh. → Ủng hộ ý 1 hơn các ý ảnh.
- **Ảnh**: Law, Paige, Russell 2019 (ACM TIST; London) (tt): ảnh đường phố + vệ tinh +0,039 R² (chia ngẫu nhiên), +0,075 (giữ riêng một quận) trên mô hình **không có tọa độ, không có biến khu vực**. Không tìm thấy nghiên cứu đo phần thêm của ảnh khi đã có tọa độ và giá lân cận → kết quả âm của ta không mâu thuẫn tài liệu.
- **Vector vị trí**: bảng California housing của SatCLIP (tt): tọa độ thô 0,05, SatCLIP 0,57, GeoCLIP 0,75 R² — nhưng mốc "tọa độ thô" là mạng nơ-ron trên hai con số, không phải cây; so với cây (như ta) thì lợi thế mất phần lớn.
- **Mạng đường**: Lu và cs. 2014 (IJGIS; London) (tt): R² mô hình hồi quy địa phương 0,864 (đường thẳng) → 0,875 (theo đường) → 0,885 (thời gian đi), **trên chính tập huấn luyện**, nơi sông ít cầu. Không thấy đánh giá ngoài mẫu → ý 9 xếp thấp là hợp.
- **Chuyển thành phố**: MetaTransfer (arXiv 2410.08947, ACM TIST 2026) (bảng số): MAPE thành phố đích với 20 giao dịch 21,8 → 13,2%, với 500 giao dịch 13,0 → 10,6%; lợi ích co lại khi thêm dữ liệu tại chỗ. **Không thấy bài nào so hiệu chỉnh một mức với hiệu chỉnh theo không gian** → geo_k lấp đúng chỗ trống.
- **Giá đất nhà nước làm đặc trưng**: chỉ một bài hội nghị (Nhật, giá thuê; RMSE −8,1%) và chỉ đọc được đoạn trích → bằng chứng ngoài yếu; số của ta (geo_e, f) đã nhiều hơn tài liệu tìm được.
- **Vi vị trí**: view, tầng, tiếng ồn có hệ số lớn (Hong Kong: view một phần ~+11%, toàn phần ~+22%; tiếng ồn ~−0,64%/dB), nhưng là hệ số trên tập huấn luyện, không phải mức giảm sai số ngoài mẫu; chưa tìm được số cho độ sâu/độ rộng hẻm. Hà Nội (Kato, Nguyen 2010): mặt tiền hay trong ngõ có ý nghĩa (chưa thấy hệ số). → Ý 3 có cơ sở về cơ chế, chưa có số tham chiếu.

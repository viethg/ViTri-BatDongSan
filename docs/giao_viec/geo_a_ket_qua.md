# Kết quả geo_a — A0 thước đo chung, A1 văn bản là cảm biến vị trí vi mô, A2 vector vị trí học sẵn (06/12/2026, tab code 1)

Giao việc: [20261205_geo_a.md](20261205_geo_a.md). Nhật ký (cách làm chốt trước, ca biên, cài đặt, tiến độ): [NHAT_KY_geo_a.md](../geo/NHAT_KY_geo_a.md). Khai phá, chưa kiểm chứng ở TP. HCM, Hà Nội.

**Phạm vi:** nhà đất Đà Nẵng, phần CV (43.187 tin; tập kiểm tra cuối chỉ dùng cột `tap` để loại). Mọi mô hình là LightGBM `V6_PARAMS` (n_jobs 6). KTC 95% là bootstrap theo cặp, 1.000 lần, theo nhóm của kịch bản. Riêng S2 rút theo phường (~47 nhóm) nên KTC rất rộng. Δ MdAPE tính bằng điểm %. p Holm tách hai họ ΔR² và ΔMdAPE, mỗi họ 92 phép (A0 20, A1(b) 32, A2 40), p lấy từ xấp xỉ chuẩn của phân phối bootstrap.

**Kiểm đường code:** L5 ở S1 tái tạo OOF v8 (`w6_7e`) với lệch 0. v7 ở S1 khớp `w4_2b_D_txt` với lệch 0. Điểm Ridge bản "đủ" ở S1 khớp điểm 7e đã lưu với lệch 0. Đối chiếu với OOF PARAMS_V4 đã có (2a, đường cong độ thưa): L0 và L1 lệch R² ≤ 0,01 ở cả 4 kịch bản.

## A0. MdAPE (%) theo kịch bản × bậc (R² trong ngoặc)

| Bậc | S1 có lịch sử giá | S2 khu chưa có tin | S3 còn 10% nhóm | S3 còn 2% nhóm |
|---|---|---|---|---|
| L0 đặc điểm BĐS | 28,18 (0,454) | 30,42 (0,391) | 31,84 (0,287) | 34,27 (0,125) |
| L1 = L0 + mức giá khu vực | 16,85 (0,795) | 31,01 (0,342) | 21,40 (0,684) | 28,13 (0,419) |
| L2 = L1 + tọa độ | 14,51 (0,829) | 19,30 (0,736) | 19,11 (0,732) | 23,20 (0,612) |
| L3 = L2 + OSM | 13,39 (0,840) | 15,89 (0,810) | 18,56 (0,754) | 24,05 (0,618) |
| L4 = L3 + ảnh (nhánh phụ) | 13,32 (0,840) | 15,71 (0,801) | 18,51 (0,756) | 24,11 (0,624) |
| **v8 = L3 + văn bản** | **12,84** [12,44; 13,23] | **14,93** [14,08; 15,84] | **18,15** [17,43; 18,83] | **23,89** [22,73; 25,15] |
| PPE10 của v8 (% tin sai < 10%) | 40,7 | 35,3 | 29,2 | 22,3 |

Hiệu từng bậc (Δ MdAPE điểm % [KTC]; dấu * là qua Holm ở họ MdAPE):

| So sánh | S1 | S2 | S3 10% | S3 2% |
|---|---|---|---|---|
| + mức giá khu vực (L1 − L0) | −11,32 [−12,70; −9,92]* | +0,60 [−6,51; +10,03] | −10,44 [−11,67; −9,26]* | −6,13 [−7,33; −4,97]* |
| + tọa độ (L2 − L1) | −2,34 [−2,85; −1,93]* | −11,71 [−22,50; −4,28] | −2,30 [−2,81; −1,73]* | −4,94 [−5,97; −3,94]* |
| + OSM (L3 − L2) | −1,13 [−1,42; −0,80]* | −3,42 [−6,20; −1,36] | −0,54 [−1,18; +0,10] | +0,85 [−0,05; +1,95] |
| + ảnh (L4 − L3) | −0,07 [−0,22; +0,04] | −0,18 [−0,66; +0,40] | −0,05 [−0,35; +0,22] | +0,06 [−0,38; +0,52] |
| + văn bản (v8 − L3) | −0,55 [−0,78; −0,33]* | −0,96 [−1,47; −0,57]* | −0,41 [−0,81; −0,05] | −0,16 [−0,54; +0,17] |

- ΔR² của văn bản (v8 − L3): +0,025, +0,028, +0,023, +0,019. Cả 4 KTC đều không chứa 0 và đều qua Holm.
- Ở S2, các bước tọa độ và OSM có KTC không chứa 0 nhưng không qua Holm. Lý do là chỉ có 47 nhóm nên độ lệch chuẩn bootstrap lớn.
- Bảng đủ: [a0_thuoc_do.csv](../../results/geo/a0_thuoc_do.csv), [a0_hieu.csv](../../results/geo/a0_hieu.csv).

## A1. Văn bản là cảm biến vị trí vi mô

**(a) Phân nhóm.** Lấy 2.000 cụm có |hệ số| lớn nhất của Ridge TF-IDF (khớp trên toàn phần CV, theo giao việc). DeepSeek `deepseek-flash` gọi thẳng, 20 lô, tốn **0,05 USD**, 0 cụm không rõ nhóm. Quy tắc và 14 ca biên được ghi vào nhật ký trước khi chạy; ca 11–14 thêm sau lần chạy thử 40 cụm, khi chưa có kết quả mô hình nào.

| Nhóm | dia_danh | khac | vi_mo | cau_truc | tiep_thi | phap_ly | tinh_trang |
|---|---|---|---|---|---|---|---|
| Số cụm | 748 | 585 | 291 | 168 | 148 | 43 | 17 |

Mẫu 60 cụm để điều phối kiểm: [a1_mau_kiem_nhom.csv](../../results/geo/a1_mau_kiem_nhom.csv) (cột `nhom_dieu_phoi` để trống). Bảng đủ: [a1_nhom_cum_tu.csv](../../results/geo/a1_nhom_cum_tu.csv).

**(b) Chấm riêng từng nhóm.** Nền là v7; mỗi bản thêm một cột điểm Ridge. Tỉ trọng = ΔR²(bản) / ΔR²(đủ). "% trong" là phần mức tăng nằm trong đơn vị (phân rã như 7e).

| Bản | S1 ΔR² | S1 Δ MdAPE | S1 tỉ trọng | S1 % trong | S2 ΔR² | S2 Δ MdAPE | S2 tỉ trọng | S2 % trong |
|---|---|---|---|---|---|---|---|---|
| đủ (toàn từ vựng = 7e-txt) | +0,0173* | −0,60* | 100% | 33% | +0,0217 | −0,79 | 100% | 24% |
| chỉ 2.000 cụm đã gán † | +0,0199* | −0,72* | 115% | 36% | +0,0261 | −0,91 | 121% | 29% |
| chỉ vi_mo † | +0,0047* | −0,12 | 27% | 13% | +0,0059 | −0,26 | 27% | 12% |
| chỉ dia_danh † | +0,0064* | −0,25* | 37% | 4% | +0,0049 | −0,16 | 23% | 0% |
| chỉ cau_truc † | +0,0034* | −0,06 | 20% | 53% | +0,0049 | −0,11 | 22% | 35% |
| chỉ tiep_thi † | +0,0022* | −0,05 | 13% | 51% | +0,0028 | −0,12 | 13% | 44% |
| chỉ khac † | +0,0061* | −0,21 | 35% | 32% | +0,0066 | −0,25 | 31% | 29% |
| chỉ phap_ly / chỉ tinh_trang † | +0,0004 / +0,0006 | ≈ 0 | 2% / 3% | — | +0,0003 / +0,0001 | ≈ 0 | 1% | — |
| bỏ vi_mo | +0,0166* | −0,55* | 96% | 32% | +0,0200 | −0,72 | 92% | 24% |
| bỏ dia_danh | +0,0136* | −0,51* | 78% | 36% | +0,0180 | −0,72* | 83% | 29% |
| bỏ nhóm khác (cau_truc, phap_ly, tinh_trang, tiep_thi, khac) | +0,0160 đến +0,0174* | −0,52 đến −0,63* | 92–100% | 31–33% | +0,0190 đến +0,0217 | −0,71 đến −0,84 | 88–100% | 20–25% |

Dấu * là qua Holm (ΔR² hoặc ΔMdAPE, đúng cột). Ở S2 không bản nào qua Holm cho ΔR² vì chỉ có 47 nhóm, dù KTC của mọi bản "bỏ g", "đủ", "chỉ 2.000" đều không chứa 0. Bảng đủ: [a1b_S1_hieu.csv](../../results/geo/a1b_S1_hieu.csv), [a1b_S2_hieu.csv](../../results/geo/a1b_S2_hieu.csv).

**† Giới hạn quan trọng: rò rỉ do chọn cụm.** 2.000 cụm được chọn theo hệ số của Ridge khớp trên **toàn phần CV**, tức là đã dùng giá của cả tin kiểm tra. Cách này đúng theo giao việc, nhưng làm các bản "chỉ …" lạc quan, nhiều nhất là bản "chỉ 2.000": bản này vượt bản "đủ" (+0,0199 so với +0,0173), là dấu hiệu của rò rỉ do chọn đặc trưng. Phép giả xáo văn bản không bắt được loại rò rỉ này. Bản "đủ" và các bản "bỏ g" ít bị ảnh hưởng hơn: chúng giữ gần hết từ vựng, chỉ bỏ những cụm đã chọn. **Muốn số chặt thì chọn 2.000 cụm lồng trong từng fold ngoài rồi chạy lại** (~1,5 giờ); chưa làm.

**Bộ kiểm rò rỉ của v8**, áp cho 6 bản ở S2 có ΔR² > 0,02 (đủ, chỉ 2.000, bỏ cau_truc, bỏ phap_ly, bỏ tinh_trang, bỏ tiep_thi). S1 không có bản nào > 0,02.
- **Quét từ vựng:** 40 cụm (trong 2.000) khớp mẫu từ về giá/tiền. Phần lớn là tên riêng trùng chữ ("võ nguyên giáp", "phạm văn đồng", "cánh đồng"); cụm về giá thật ("giá chỉ", "giá rẻ", "bớt") không chứa con số và nằm ở nhóm tiep_thi. Bỏ tiep_thi vẫn còn +0,0206. Danh sách: [a1b_S2_kiem_quet.csv](../../results/geo/a1b_S2_kiem_quet.csv).
- **Tin gần trùng:** chỉ 0,4% tin kiểm tra có tin học gần trùng; mức tăng ở tin không gần trùng (+0,020 đến +0,026) gần bằng toàn bộ → không phải học thuộc ([a1b_S2_kiem_gan_trung.csv](../../results/geo/a1b_S2_kiem_gan_trung.csv)).
- **Phép giả xáo văn bản:** ΔR² từ −0,0002 đến +0,0002, cả 6 KTC đều chứa 0 → **đạt** ([a1b_S2_kiem_gia.csv](../../results/geo/a1b_S2_kiem_gia.csv)).

**(c) Hiệu ứng vi mô "Đo B 28/11"** (chỉ trích, không chạy lại): [a1c_do_b.csv](../../results/geo/a1c_do_b.csv).
- Trong kiệt, so với cùng đơn vị (hiệu ứng cố định đơn vị): −36,9% [−40,1; −33,6] với đất và −37,3% [−39,5; −35,0] với nhà; gộp −36,7%.
- Theo độ rộng kiệt: dưới 3 m −46,0%, 3–4,5 m −40,5%, từ 4,5 m trở lên −30,5%.
- Bộ phân loại kiệt/mặt tiền chưa đạt chuẩn nên các số này chỉ để mô tả.

## A2. Vector vị trí học sẵn

- SatCLIP ResNet50-L40 (256 chiều) và GeoCLIP (512 chiều), tính tại 2.326 điểm tọa độ đơn vị trên CPU trong vài giây, không cần Kaggle.
- Mỗi vector giảm còn PCA 32 chiều, khớp trong từng fold. Nền là L1 (L0 + mức giá khu vực).

MdAPE (%):

| Mô hình | S1 | S2 | S3 10% | S3 2% |
|---|---|---|---|---|
| L1 | 16,85 | 31,01 | 21,40 | 28,13 |
| L1 + tọa độ | 14,51 | 19,30 | 19,11 | 23,20 |
| L1 + OSM | 13,40 | 16,15 | 18,60 | 24,37 |
| L1 + SatCLIP | 14,35 | 16,91 | 18,99 | 25,65 |
| L1 + GeoCLIP | 14,24 | 17,64 | 18,95 | 23,98 |
| L1 + OSM + SatCLIP | 13,32 | 15,77 | 18,40 | 24,56 |
| L1 + OSM + GeoCLIP | 13,35 | 15,91 | 18,27 | 24,90 |

- **Đứng riêng** (ΔR² vector so với ΔR² OSM, cùng nền L1): SatCLIP đạt 77% / 95% / 89% / 95% mức tăng của OSM ở S1 / S2 / S3 10% / S3 2%; GeoCLIP đạt 74% / 87% / 67% / 104%. So với tọa độ thô, vector không hơn ở S1 (SatCLIP +0,0006, GeoCLIP −0,0007, KTC chứa 0).
- **Thêm trên OSM:** |ΔR²| ≤ 0,002, KTC chứa 0 ở cả 8 cặp (2 vector × 4 kịch bản), không cặp nào qua Holm.
- **So với OSM:** ở S1 vector kém OSM +0,85 đến +0,95 điểm % MdAPE (qua Holm).
- **Hai điểm lệch nhỏ:**
  - Ở S2, SatCLIP hơn tọa độ thô −2,39 điểm % MdAPE [−3,80; −1,22], p Holm 0,025. Có thể vì vector trơn ngoại suy sang phường chưa thấy tốt hơn cách cây chia theo tọa độ thô.
  - Ở S3 2%, SatCLIP kém tọa độ +2,46 điểm % (p Holm 0,002).
- Bảng đủ: [a2_so.csv](../../results/geo/a2_so.csv), [a2_mo_hinh.csv](../../results/geo/a2_mo_hinh.csv).

## Ba nhận xét lớn

1. **Vai trò của từng nguồn vị trí đổi theo kịch bản. Đặc trưng không gian dùng được, và có giá trị nhất đúng ở nơi thiếu lịch sử giá.**
   - Khi có lịch sử giá (S1), mức giá khu vực gánh phần lớn (−11,3 điểm %); tọa độ + OSM thêm −3,5 điểm %.
   - Khi phường chưa có tin (S2), mức giá khu vực vô dụng (+0,6). Tọa độ + OSM đưa MdAPE từ 31,0% xuống 15,9% (−15,1 điểm %); thêm văn bản thì v8 đạt 14,9%, chỉ kém S1 khoảng 2 điểm %.
   - Theo R², mức tăng của tọa độ + OSM trên L1 lớn dần khi dữ liệu thưa: S1 +0,045, S3 10% +0,070, S3 2% +0,200, S2 +0,468. Chiều này khớp giả thuyết G1, nhưng ở đây chỉ mới thấy chiều, chưa ước dạng k/(n+k).
   - Riêng ở mức 2%, OSM không thêm gì trên tọa độ (+0,85 điểm %, KTC chứa 0). Với chưa tới 1.000 tin học, 53 cột OSM có thể nhiều so với số tin; chưa kiểm.
   - Ảnh vệ tinh không thêm ở bất kỳ kịch bản nào (|Δ MdAPE| ≤ 0,18).
2. **Văn bản thêm đều ở mọi kịch bản nhưng ít, và chủ yếu giúp ước mức giá của đơn vị, chưa thấy vai trò "cảm biến vi mô" trong đơn vị.**
   - Mức tăng: −0,2 đến −1,0 điểm % MdAPE; ΔR² +0,019 đến +0,028, qua Holm ở 4/4 kịch bản.
   - Mức tăng của bản "đủ" nằm phần lớn **giữa** đơn vị: 67% ở S1, 76% ở S2. Nhóm vi_mo một mình chỉ chiếm 27% mức tăng, và 87–88% phần đó cũng là giữa đơn vị. Bỏ vi_mo chỉ mất 4–8%.
   - Cách hiểu (giả thuyết, chưa kiểm): thông tin vi mô trong đơn vị (kiệt, mặt tiền, ô tô) đã có trong 13 cờ regex của L0, nên Ridge văn bản không thêm được ở tầng này.
   - Các nhóm chồng nhau: bỏ riêng bất kỳ nhóm nào cũng còn ≥ 78% mức tăng.
   - Điều này **ngược với ước đoán** "chủ yếu trong đơn vị". Tỉ trọng vi_mo + dia_danh (27% + 37% ở S1, đo riêng từng nhóm nên không cộng thẳng được) chạm cận dưới của khoảng ước 40–70%. Tỉ trọng ở S2 không lớn hơn S1 như đã ước.
3. **Vector vị trí học sẵn không mang thêm thông tin ngoài tọa độ + OSM ở quy mô một thành phố.**
   - Đứng riêng, SatCLIP và GeoCLIP ngang tọa độ thô và kém OSM. Thêm trên OSM bằng 0.
   - Lý do có thể nằm ở thiết kế: SatCLIP L = 40 phân giải cỡ hàng trăm km (đã ghi trước khi chạy), nên trong một thành phố vector chỉ là một hàm trơn của tọa độ.
   - Muốn có vector vị trí hữu ích ở quy mô đơn vị thì phải học từ dữ liệu độ phân giải cao (ảnh 0,6 m đã thử ở tuần 3, không thêm) hoặc từ mạng đường.

## So với ước đoán (điểm 444)

| Ước đoán | Thực tế | Khớp? |
|---|---|---|
| S1 v8 ≈ 12,8% | 12,84% | khớp |
| S2 L0 25–35% | 30,42% | khớp |
| S2 đủ bậc 15–20% | 14,93% | tốt hơn cận dưới một chút |
| S3 2%, L0 + mức giá khu vực 20–30% | 28,13% | khớp |
| S3 2%, đủ bậc 15–22% | 23,89% | kém hơn khoảng ước |
| A1: vi_mo + dia_danh gánh 40–70% ở S1, tỉ trọng ở S2 lớn hơn | riêng từng nhóm 27% + 37% (S1), 27% + 23% (S2) | không rõ ở S1 (đo riêng); S2 không lớn hơn |
| A1: phần tăng chủ yếu trong đơn vị | 24–36% trong đơn vị | **sai** |
| A2: vector đạt 50–90% mức tăng của OSM ở S2 | SatCLIP 95%, GeoCLIP 87% | GeoCLIP khớp, SatCLIP vượt |
| A2: thêm trên OSM ≤ +0,01 R² | ≤ +0,002 | khớp |

## Trạng thái các bước (chạy nền 22:03 05/12 → 01:18 06/12)

- A0, A1a, A2a, A2b, A1b_S1, A1b_S2, A1c, A9 đều **xong, không bước nào lỗi, không bước nào bị bỏ qua**. Không cần Kaggle GPU.
- Trạng thái: [a_trang_thai.json](../../results/geo/a_trang_thai.json). Log: [a_chay_log.txt](../../results/geo/a_chay_log.txt).
- Chưa làm (ngoài giao việc, đề xuất): chọn 2.000 cụm lồng trong từng fold (giới hạn †); kiểm OSM ít cột hơn ở mức thưa 2%.
- Bản báo cáo tự sinh và bảng Holm đủ 92 phép: [a9_bao_cao_tu_sinh.md](../../results/geo/a9_bao_cao_tu_sinh.md), [a9_holm.csv](../../results/geo/a9_holm.csv).
- Số phép theo họ Holm:

| Phần | Số phép | Qua Holm (ΔR²) | Qua Holm (ΔMdAPE) |
|---|---|---|---|
| A0 | 20 | 11 | 9 |
| A1(b) | 32 | 14 | 11 |
| A2 | 40 | 14 | 16 |

- Chi phí và cài đặt:
  - LLM: 0,05 USD, cộng 0,003 USD cho chạy thử.
  - Đã cài `geoclip` 1.3.0 (40 MB), `geopy`, `einops`.
  - Trọng số SatCLIP (130 MB) và mã nguồn để ở `cache/geo_a/`, ngoài git.
- Lệnh chạy lại một dòng, chạy từ thư mục gốc. Lệnh bỏ qua phần đã có và không ghi đè báo cáo này:
  ```
  C:\Users\ADMIN\miniconda3\python.exe src/geo/a_chay.py
  ```
- File của luồng: [src/geo/](../../src/geo/) (`a_lib.py`, `a0_thuoc_do.py`, `a1a_cum_tu.py`, `a1b_nhom.py`, `a1c_do_b.py`, `a2a_vector.py`, `a2b_so.py`, `a9_tong_hop.py`, `a_chay.py`); đầu ra [results/geo/](../../results/geo/) (`a*`), OOF ở `results/geo/a_oof/`; đầu ra chạy thử ở `results/geo/a_thu/` (không dùng cho kết quả). Không ghi `decision_log.md`, registry, file `b_*`. Không commit.

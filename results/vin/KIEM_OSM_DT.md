# Kiểm: OSM giúp vì nhận ra đại đô thị? (V16)

**Nhãn: phân tích mô tả sau khi mở tập khóa.** Chỉ phần CV, kịch bản chính (9.549 tin, 26 phân khu, `fold_pk_s42`). Không học lại mô hình. Chỉ dùng mã ĐT/PK. Ước đoán và luật đọc được ghi trước ở `docs/vin/NHAT_KY_VIN.md` V16 (commit 00fe02e). Số lấy từ `results/vin/log_vin_kiem_osm_dt.txt`.

**Câu hỏi.** Ở kịch bản chính, c3 (c0 + 39 cột OSM) là bậc duy nhất qua luật giữ. Giả thuyết cần kiểm: OSM giúp chủ yếu vì cho mô hình nhận ra phân khu mới thuộc đại đô thị nào.

**Cách làm.**
- Đọc OOF có sẵn của c0–c3. Kiểm tái lập: MdAPE và R² khớp báo cáo ở cả 4 bậc.
- Chia tin kiểm tra của mỗi fold thành hai nhóm. "ĐT đã thấy": đại đô thị có phân khu khác nằm trong phần học. "ĐT chưa thấy": các tin còn lại. Tỉ lệ theo fold khớp `vin_kiem_c1.csv`.
- K1: tách phần giảm SSE (tổng bình phương sai số, thang log) theo hai nhóm.
- K2: so c3 với quy tắc đoán "giá trung bình của đại đô thị trong phần học".
- K3: xét phân khu học gần nhất theo khoảng cách OSM (đã chuẩn hóa z) và theo tọa độ có cùng đại đô thị không.
- KTC 95%: bootstrap theo cặp, 1.000 lần, cụm là phân khu, seed 42.

**K1. Tách theo nhóm** (R² tính trên phương sai của chính nhóm)

| Nhóm | Tin / PK | MdAPE c0 / c1 / c2 / c3 | ΔSSE c3 − c0 [KTC] | ΔR² c3 − c0 [KTC] | Tỉ lệ phần giảm SSE |
|---|---|---|---|---|---:|
| ĐT đã thấy | 7.435 / 14 | 14,3 / 15,4 / 7,6 / 9,6% | −161,8 [−386,4; +3,5] | +0,435 [−0,010; +1,220] | **58,8%** |
| ĐT chưa thấy | 2.114 / 12 | 22,7 / 22,9 / 26,1 / 16,2% | −113,2 [−209,1; −40,6] | +0,676 [+0,391; +1,729] | 41,2% |
| Toàn bộ | 9.549 / 26 | 15,6 / 17,0 / 9,6 / 10,8% | −275,0 [−485,4; −103,2] | +0,252 [+0,096; +0,529] | 100% |

So sánh thêm: với c2 (tọa độ), 93,5% phần giảm SSE nằm ở nhóm ĐT đã thấy; ở nhóm ĐT chưa thấy, c2 gần như không đổi so với c0 (ΔSSE −13,3 [−135,3; +118,6]).

**K2. Quy tắc giá đại đô thị** (nhóm ĐT đã thấy, 7.435 tin)

| Cách đoán | MdAPE [KTC] | MdPE | R² |
|---|---|---:|---:|
| (a) trung bình mọi tin học cùng ĐT | 9,73% [8,51; 11,49] | −1,7% | 0,301 |
| (b) trung bình các trung bình phân khu cùng ĐT | 9,79% [8,39; 11,74] | −2,5% | 0,287 |
| c3 | 9,65% [6,98; 14,03] | −0,1% | 0,281 |
| c1 | 15,35% [8,33; 36,13] | +6,3% | −0,676 |
| c0 | 14,27% [11,97; 17,24] | +6,4% | −0,154 |

Hiệu MdAPE c3 − (a) là −0,08 điểm % [−2,31; +3,36], theo cặp.

**K3. Láng giềng gần nhất** (phân khu thuộc nhóm ĐT đã thấy)

| Tập | Số PK | Gần nhất theo OSM cùng ĐT | Gần nhất theo tọa độ cùng ĐT |
|---|---:|---:|---:|
| Đủ | 14 | **78,6%** | 100% |
| Bỏ 5 PK có tọa độ thô | 9 | 66,7% | 100% |

Bốn phân khu có tọa độ thô có láng giềng gần nhất cách 0, vì chúng có cùng điểm và cùng cột OSM. Khi hòa, tỉ lệ cùng ĐT được tính theo các láng giềng hòa.

**Kết luận theo luật ghi trước.**
- K1 = 58,8%: nằm giữa 50% và 70%. K3 = 78,6% < 80%. Vậy kết luận là **"chưa rõ"**: giả thuyết không được ủng hộ, cũng không bị bác.
- Ước đoán K1 sai ở cả hai vế: tỉ lệ dưới 70%, và KTC của ΔR² ở nhóm ĐT chưa thấy nằm hẳn trên 0.
- Ước đoán K2 đúng (lệch 0,08 điểm %). K3 sai, sát ngưỡng.

**Mô tả (không thuộc luật).**
- **c1:** c1 làm kém ở nhóm ĐT đã thấy: SSE tăng từ 429,3 lên 623,3, MdAPE từ 14,3% lên 15,4%. Mức kém nặng nhất là 3 phân khu của ĐT1 ở fold 2, với MdAPE 46–58%. Trên cùng các tin, quy tắc (a) đạt 9,7%, ngang c3. Tức là thông tin "giá đại đô thị" có ích, nhưng cách đưa vào cây của c1 (mức giá khu vực tính trong fold) không khai thác được nó.
- **OSM so với tọa độ:** OSM giúp ở cả nhóm ĐT chưa thấy, nơi tọa độ không giúp. Láng giềng gần nhất theo OSM không luôn cùng đại đô thị (11/14 phân khu), còn theo tọa độ thì luôn cùng (14/14).
- **Sai số lớn nhất của c3:** 6 phân khu có SSE c3 lớn nhất là PK7, PK38, PK_RC, PK8, PK11, PK34, chiếm 58,7% tổng SSE.
  - Ba phân khu thuộc nhóm ĐT đã thấy: PK7, PK8, PK11, đều của ĐT2.
  - Ba phân khu thuộc nhóm ĐT chưa thấy: PK38, PK_RC, PK34.
  - Ở cả 4 phân khu của ĐT2, c3 có SSE cao hơn c0.

**Giới hạn.**
- Chỉ có 26 phân khu, 14/12 phân khu mỗi nhóm, nên KTC rất rộng. Tỉ lệ ở K3 tính trên 14 phân khu: mỗi phân khu đổi kết quả làm tỉ lệ đổi 7 điểm %.
- Nhóm ĐT đã thấy chủ yếu gồm 3 đại đô thị (ĐT1, ĐT2, ĐT3).
- Thiếu dữ liệu:
  - PK50 không có tọa độ và OSM, nên bị bỏ khỏi K3.
  - 5 phân khu dùng tọa độ thô làm K3 dễ cho kết quả "cùng ĐT".
- Đây là phân tích mô tả làm sau khi đã mở tập khóa, không phải phép thử quyết định.

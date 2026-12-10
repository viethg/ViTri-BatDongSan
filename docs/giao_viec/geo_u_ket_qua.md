# Kết quả geo_u — pipeline vị trí cấp căn giúp nhiều nhất ở đâu (07/12/2026, tab code)

Giao việc: [20261207_geo_u.md](20261207_geo_u.md). Ước đoán, luật đọc: `decision_log.md` điểm 481.
**Đây là phân tích sau, chỉ mô tả.** Không học mô hình mới, không dự đoán lại; chỉ đo trên dự đoán đã ghi của geo_q. Tập kiểm tra cuối mới (đã chấm) chỉ dùng để xem chiều, không chọn hay đổi gì theo nó.

Thuật ngữ dùng trong báo cáo:
- **U**: mô hình chỉ biết vị trí cấp đơn vị. **E+**: thêm tọa độ từng căn, OSM và vi mô hẻm. Cả hai thuộc họ đặc trưng cơ bản (B).
- **Δ** = MdAPE của E+ trừ MdAPE của U, tính bằng điểm %. Δ âm nghĩa là E+ sai ít hơn.
- **MdAPE**: sai số phần trăm tuyệt đối trung vị. **PPE10**: tỉ lệ tin đoán lệch không quá 10%.
- **KTC**: khoảng tin cậy 95%, bootstrap 1.000 lần theo đơn vị, seed 42.

## 1. Kết luận ngắn

- **Cả 8 cách chia đều có chênh giữa các nhóm qua Holm ở CV** (ước đoán: ít nhất 3/8).
- Trên tập kiểm tra: 7 cách chia cùng chiều với CV, 1 cách chia (vùng) **không kiểm được** vì tập kiểm tra không có tin TP. HCM cũ.
- "Cùng chiều" là tiêu chí lỏng. Chỉ **cách 8 (số tin của đơn vị)** có KTC của chênh trên tập kiểm tra không chứa 0. Ở cách 4, 5, 6 chênh trên tập kiểm tra gần 0 (−0,2; −0,8; −1,0 điểm %).
- Tám cách chia **không độc lập**: phần lớn là một trục "Đất, giá thấp, ít tiện ích, xa trung tâm, đơn vị = cả phường" đối với "Nhà riêng, giá cao, nội đô" nhìn từ nhiều phía (mục 5). Không nên đọc là 8 phát hiện riêng.
- Gộp cả tập: Δ = −4,18 điểm % [−4,89; −3,54], trùng số đã có ở [q1_hieu.csv](../../results/geo/q1_hieu.csv).

## 2. Bảng theo nhóm

Cột "Giảm tương đối" = −Δ chia MdAPE của U. Cột "Δ tiền/căn" = Δ / 100 × giá trung vị của nhóm. Các cột từ "Số tin" đến "Δ tiền/căn" là của CV (phần phát triển, dự đoán ngoài fold, fold seed 42); ba cột cuối là tập kiểm tra. Đủ cột (PPE10 từng mô hình, KTC của Δ PPE10 và của tiền): [u_bang.csv](../../results/geo/u_bang.csv).

| Cách chia | Nhóm | Số tin | MdAPE U | MdAPE E+ | Δ MdAPE [KTC 95%] | Giảm tương đối | Δ PPE10 | Giá trung vị (triệu) | Δ tiền/căn (triệu) | Kiểm tra: số tin | Kiểm tra: Δ MdAPE [KTC 95%] | Kiểm tra: MdAPE E++ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|  | Tất cả | 38.480 | 30,6 | 26,5 | **−4,2** [−4,9; −3,5] | 14% | +2,3 | 3.600 | −150 | 5.927 | −4,6 [−6,2; −3,1] | 25,8 |
| 1 | Đất | 28.916 | 33,5 | 28,4 | **−5,2** [−6,1; −4,3] | 15% | +2,7 | 2.660 | −137 | 4.768 | −5,2 [−6,7; −3,2] | 26,1 |
| 1 | Nhà riêng | 9.564 | 23,6 | 21,9 | **−1,8** [−2,5; −1,1] | 7% | +1,1 | 7.500 | −133 | 1.159 | −3,3 [−5,1; −1,3] | 24,7 |
| 2 | TP. HCM cũ | 10.473 | 24,6 | 22,6 | **−2,0** [−2,8; −1,3] | 8% | +1,6 | 7.500 | −153 | 0 | — | — |
| 2 | Ngoài TP. HCM cũ | 28.007 | 33,2 | 28,2 | **−5,0** [−6,0; −4,1] | 15% | +2,5 | 2.600 | −130 | 5.927 | −4,6 [−6,2; −3,1] | 25,8 |
| 3 | Đơn vị cấp đường | 27.374 | 28,2 | 24,8 | **−3,4** [−4,1; −2,8] | 12% | +2,4 | 4.900 | −168 | 4.230 | −4,0 [−5,4; −2,9] | 24,0 |
| 3 | Đơn vị = cả phường | 11.106 | 38,6 | 31,7 | **−7,0** [−9,8; −4,7] | 18% | +2,0 | 1.600 | −111 | 1.697 | −7,9 [−11,4; −3,8] | 30,5 |
| 4 | Gần (≤ 9,9 km) | 12.827 | 27,2 | 23,9 | **−3,3** [−4,0; −2,6] | 12% | +2,4 | 5.550 | −184 | 2.495 | −5,1 [−6,8; −3,3] | 23,7 |
| 4 | Vừa (9,9–23,0 km) | 12.826 | 28,5 | 24,9 | **−3,5** [−4,4; −2,5] | 12% | +2,4 | 4.230 | −149 | 1.635 | −2,6 [−5,7; −0,1] | 25,2 |
| 4 | Xa (> 23,0 km) | 12.827 | 37,8 | 31,7 | **−6,1** [−8,8; −4,4] | 16% | +2,0 | 2.050 | −125 | 1.797 | −5,3 [−7,4; −3,2] | 30,2 |
| 5 | Không có điểm nào | 17.137 | 35,4 | 29,7 | **−5,6** [−7,1; −4,4] | 16% | +2,6 | 2.050 | −116 | 2.618 | −5,7 [−7,5; −3,0] | 28,2 |
| 5 | Vừa (1–4 điểm) | 9.596 | 29,9 | 26,0 | **−3,9** [−5,1; −2,8] | 13% | +2,8 | 3.480 | −137 | 1.733 | −4,4 [−6,5; −2,3] | 23,3 |
| 5 | Nhiều (> 4 điểm) | 11.747 | 25,7 | 22,9 | **−2,8** [−3,4; −2,0] | 11% | +1,3 | 7.500 | −206 | 1.576 | −4,9 [−7,0; −2,8] | 25,4 |
| 6 | Thấp (≤ 6,5 triệu/m²) | 12.827 | 42,7 | 34,7 | **−8,0** [−10,9; −6,1] | 19% | +2,1 | 1.700 | −136 | 1.989 | −5,1 [−7,0; −2,5] | 31,4 |
| 6 | Vừa (6,5–30,0 triệu/m²) | 12.826 | 30,4 | 25,7 | **−4,7** [−5,8; −3,8] | 16% | +3,1 | 2.600 | −123 | 2.524 | −4,7 [−7,3; −2,5] | 23,6 |
| 6 | Cao (> 30,0 triệu/m²) | 12.827 | 23,0 | 21,2 | **−1,8** [−2,5; −1,1] | 8% | +1,6 | 7.000 | −124 | 1.414 | −4,0 [−5,6; −1,9] | 23,7 |
| 7 | Nhỏ (≤ 113 m²) | 12.873 | 22,0 | 20,4 | **−1,6** [−2,2; −1,1] | 7% | +1,2 | 3.950 | −65 | 1.933 | −2,5 [−4,3; −1,3] | 21,6 |
| 7 | Vừa (113–324 m²) | 12.792 | 29,9 | 25,3 | **−4,7** [−6,0; −3,7] | 16% | +3,4 | 2.150 | −101 | 2.064 | −5,6 [−8,3; −3,5] | 24,2 |
| 7 | Lớn (> 324 m²) | 12.815 | 45,5 | 37,4 | **−8,2** [−10,5; −6,3] | 18% | +2,2 | 5.900 | −481 | 1.930 | −5,7 [−8,9; −2,2] | 34,2 |
| 8 | 1–2 tin | 6.856 | 29,0 | 27,0 | **−2,0** [−2,9; −1,3] | 7% | +1,3 | 6.500 | −130 | 1.209 | −1,3 [−3,5; +0,4] | 27,1 |
| 8 | 3–9 tin | 10.089 | 28,5 | 25,4 | **−3,2** [−3,9; −2,4] | 11% | +1,9 | 5.000 | −158 | 1.661 | −5,5 [−7,4; −3,0] | 24,9 |
| 8 | ≥ 10 tin | 21.535 | 32,3 | 26,9 | **−5,4** [−6,7; −4,3] | 17% | +2,8 | 2.530 | −137 | 3.057 | −5,9 [−8,4; −3,2] | 25,6 |

Tên cách chia: 1 loại bất động sản; 2 vùng; 3 loại đơn vị; 4 khoảng cách tới trung tâm vùng; 5 số điểm tiện ích (POI) trong 500 m quanh căn; 6 phân khúc giá theo giá dự đoán của U; 7 diện tích; 8 số tin của đơn vị.

Hình: [fig_geo_u_o_dau.png](../../figures/fig_geo_u_o_dau.png) (mỗi cách chia một khối hàng; chấm đặc là CV, hình thoi rỗng là tập kiểm tra, đều có KTC 95%).

## 3. Chênh giữa các nhóm, Holm trên 8 cách chia

Chênh = Δ của nhóm giảm sai số nhiều nhất trừ Δ của nhóm giảm ít nhất (cặp nhóm chọn theo CV, giữ nguyên cho tập kiểm tra). File: [u_chenh.csv](../../results/geo/u_chenh.csv).

| Cách chia | Giảm nhiều nhất − giảm ít nhất | Chênh CV [KTC 95%] | KTC mức Holm | p Holm | Chênh kiểm tra [KTC 95%] | Chiều | Thứ tự nhóm |
|---|---|---:|---:|---:|---:|---|---|
| 1. Loại bất động sản | Đất − Nhà riêng | **−3,4** [−4,5; −2,3] | [−4,8; −1,8] | 0,016 | −1,9 [−4,5; +0,5] | cùng | cùng |
| 2. Vùng | Ngoài TP. HCM cũ − TP. HCM cũ | **−3,0** [−4,1; −1,8] | [−4,6; −1,3] | 0,016 | — | không kiểm được | không kiểm được |
| 3. Loại đơn vị | Đơn vị = cả phường − Đơn vị cấp đường | **−3,5** [−6,5; −1,1] | [−6,9; −0,8] | 0,016 | −3,9 [−7,3; +0,4] | cùng | cùng |
| 4. Khoảng cách tới trung tâm vùng | Xa (> 23,0 km) − Gần (≤ 9,9 km) | **−2,8** [−5,6; −0,8] | [−5,6; −0,8] | 0,016 | −0,2 [−2,9; +2,4] | cùng | khác |
| 5. Số điểm tiện ích trong 500 m | Không có điểm nào − Nhiều (> 4 điểm) | **−2,9** [−4,5; −1,5] | [−4,9; −1,1] | 0,016 | −0,8 [−3,6; +2,6] | cùng | khác |
| 6. Phân khúc giá (giá dự đoán của U) | Thấp (≤ 6,5 triệu/m²) − Cao (> 30,0 triệu/m²) | **−6,2** [−8,9; −4,1] | [−10,0; −3,4] | 0,016 | −1,0 [−4,0; +1,8] | cùng | cùng |
| 7. Diện tích | Lớn (> 324 m²) − Nhỏ (≤ 113 m²) | **−6,5** [−9,0; −4,7] | [−9,8; −4,0] | 0,016 | −3,2 [−6,6; +0,7] | cùng | cùng |
| 8. Số tin của đơn vị | ≥ 10 tin − 1–2 tin | **−3,4** [−4,9; −1,9] | [−5,3; −1,4] | 0,016 | −4,6 [−7,6; −1,2] | cùng | cùng |

- p bootstrap của cả 8 cách chia đều bằng 0 trên 1.000 lần (tức nhỏ hơn 0,002). Khi tính Holm lấy mức sàn 0,002, nên p Holm = 8 × 0,002 = 0,016 cho mọi cách chia.
- Ở cả 5 cách chia ba nhóm, thứ tự ở CV đơn điệu và cặp được chọn đúng là hai nhóm đầu mút, nên việc chọn cặp sau khi thấy số không làm lệch đáng kể.

**Theo luật đọc của điểm 481** (qua Holm ở CV và cùng chiều trên tập kiểm tra): cách 1, 3, 4, 5, 6, 7, 8 đủ điều kiện; cách 2 không kiểm được. Xếp theo độ chắc (đánh giá của tab code, điều phối quyết):
- **Chắc nhất:** cách 8 (KTC trên tập kiểm tra không chứa 0).
- **Khá:** cách 1, 3, 7 (cùng chiều, cùng thứ tự; chênh trên tập kiểm tra từ −1,9 đến −3,9, KTC vừa chạm 0).
- **Yếu:** cách 4, 5, 6 (chênh trên tập kiểm tra từ −0,2 đến −1,0; cách 4 và 5 đổi thứ tự nhóm).

## 4. Ba phát hiện không hiển nhiên

1. **Đơn vị nhiều tin được lợi nhiều hơn đơn vị ít tin, ngược với ước đoán.**
   - CV: đơn vị ≥ 10 tin −5,4; 3–9 tin −3,2; 1–2 tin −2,0. Tập kiểm tra giữ đúng thứ tự (−5,9; −5,5; −1,3) và là cách chia duy nhất có KTC của chênh không chứa 0.
   - Cách hiểu có thể đúng (chưa kiểm): đơn vị nhiều tin thường rộng, nên một tọa độ đại diện cho cả đơn vị mất nhiều thông tin hơn. Trong nhóm ≥ 10 tin có 47% tin thuộc đơn vị = cả phường; nhóm 1–2 tin chỉ 3%.
   - Chưa tách được phần nào do "nhiều tin", phần nào do "đơn vị = cả phường", vì việc đó cần cách chia mới (mục 7).
2. **Quy ra tiền thì gần như bằng nhau giữa các nhóm.**
   - Nhóm có Δ lớn lại có giá trung vị thấp, nên Δ tiền/căn chỉ dao động khoảng −110 đến −210 triệu đồng ở 18/21 nhóm.
   - Theo phân khúc giá: −136, −123, −124 triệu đồng dù Δ MdAPE là −8,0; −4,7; −1,8.
   - Ngoại lệ là ba nhóm diện tích: lô lớn −481 triệu đồng/căn (giá trung vị 5,9 tỷ), lô vừa −101, lô nhỏ −65 triệu đồng/căn.
3. **Nơi MdAPE giảm nhiều nhất thì PPE10 không tăng nhiều hơn nơi khác.**
   - Giá thấp (Δ −8,0), lô lớn (−8,2), đơn vị = cả phường (−7,0): PPE10 chỉ tăng +2,0 đến +2,2 điểm %, không hơn mức gộp +2,3.
   - Sau khi thêm vị trí cấp căn, MdAPE ở ba nhóm này vẫn là 32–37%. Tức lợi ích ở đó là "từ sai rất nhiều xuống sai nhiều", chưa đưa thêm được nhiều tin vào vùng lệch dưới 10%.
   - PPE10 tăng nhiều nhất ở nhóm giữa: diện tích vừa +3,4; giá vừa +3,1. So sánh PPE10 giữa các nhóm ở đây chỉ là mô tả, không kiểm định.

Điều cần dè dặt thêm: chênh theo phân khúc giá lớn ở CV (−6,2) nhưng trên tập kiểm tra chỉ còn −1,0. Tập kiểm tra không có TP. HCM cũ, trong khi nhóm giá cao ở CV có 51% tin TP. HCM cũ. Có thể một phần chênh ở cách 4, 5, 6 thực ra là chênh TP. HCM cũ so với ngoài; chưa kiểm.

## 5. Tám cách chia chồng lấn nhau

Cramér V (0 = độc lập, 1 = trùng) giữa các cách chia trên phần phát triển, chỉ đếm tin, không đo sai số: [u_chong_lan.csv](../../results/geo/u_chong_lan.csv).
- Cao nhất: loại bất động sản với phân khúc giá 0,62; loại với số điểm tiện ích 0,54; loại đơn vị với số điểm tiện ích 0,51.
- Nhóm giá thấp: 98% là Đất, 89% ngoài TP. HCM cũ, 58% thuộc đơn vị = cả phường. Nhóm giá cao: 37%, 49%, 6%.
- Nhóm không có điểm tiện ích nào: 94% là Đất, 54% thuộc đơn vị = cả phường.
- Đơn vị = cả phường: 96% là Đất, 91% ngoài TP. HCM cũ.
- Thấp nhất: vùng với diện tích 0,12; diện tích với số tin của đơn vị 0,14.

## 6. So với ước đoán điểm 481

| Ước đoán | Thực tế (CV) | Khớp |
|---|---|---|
| Đất −5 đến −8 | −5,2 | Có (sát mép dưới) |
| Nhà −2 đến −4 | −1,8 | Lệch nhẹ, giúp ít hơn ước đoán |
| Ngoài TP. HCM cũ lớn hơn TP. HCM cũ (−5,0 / −2,0) | −5,0 / −2,0 | Có |
| Đơn vị = cả phường −8 đến −15 | −7,0 [−9,8; −4,7] | Thấp hơn ước đoán |
| Đơn vị cấp đường −2 đến −4 | −3,4 | Có |
| Xa lớn hơn gần, chênh 2–5 điểm | chênh 2,8 | Có ở CV; trên tập kiểm tra chênh 0,2 |
| Ít POI lớn hơn nhiều POI | −5,6 / −2,8 | Có ở CV; trên tập kiểm tra chênh 0,8 |
| Phân khúc giá: không có chiều rõ (tự tin thấp) | chênh 6,2, giá thấp được lợi hơn | **Sai** ở CV; trên tập kiểm tra chênh 1,0 |
| Diện tích lớn lớn hơn nhỏ (tự tin thấp) | chênh 6,5, lớn nhất trong 8 cách | Có |
| Đơn vị ít tin lớn hơn nhiều tin (tự tin trung bình) | ngược lại: ≥ 10 tin −5,4, 1–2 tin −2,0 | **Sai chiều**, tập kiểm tra xác nhận |
| ≥ 3/8 cách chia qua Holm | 8/8 | Có, vượt ước đoán |

## 7. Chỗ spec chưa rõ, đã chọn trước khi chạy (ghi ở đầu [u1_do.py](../../src/geo/u1_do.py))

1. **E++ ở CV: không làm.** Không có dự đoán E++ theo tin ở fold seed 42: `results/geo/q_t2/` chỉ có dự đoán của E+ cộng từng nhóm ở seed 43; `q9_oof_s44.parquet` có E++ nhưng ở seed 44. Theo spec, CV chỉ làm E+ − U. Trên tập kiểm tra có cột E++ nên bảng có thêm MdAPE của E++.
2. **Tập kiểm tra cuối mới không có tin TP. HCM cũ** (thiết kế của geo_q), nên cách 2 không xem chiều được. Hệ quả: mọi phép xem chiều khác trên tập kiểm tra là trong phạm vi ngoài TP. HCM cũ, còn CV gồm cả TP. HCM cũ.
3. **Tercile tính gộp 18 vùng** trên phần phát triển, áp nguyên điểm cắt cho tập kiểm tra (nên nhóm trên tập kiểm tra không đều nhau).
4. **Số điểm tiện ích không chia đều được:** 44,5% tin có 0 điểm trong 500 m, nên ba nhóm là 0 điểm; 1–4 điểm; trên 4 điểm (17.137; 9.596; 11.747 tin).
5. Cách 4 và 5 dùng đặc trưng theo **tọa độ từng căn** (`q1_osm_E`), không phải tọa độ đơn vị.
6. Cách 6 dùng **giá/m² dự đoán của U** (đúng biến mục tiêu), không dùng tổng giá.
7. **Cách 8:** ở kịch bản đơn vị chưa thấy, đơn vị của tin cần đoán không có tin nào trong phần học của fold. Đã lấy "số tin của đơn vị" là số tin của đơn vị trong chính tập đang xét (CV: phần phát triển; tập kiểm tra: tập kiểm tra, vì đơn vị hai tập không trùng nhau).
8. **Bootstrap:** lấy mẫu lại đơn vị trên toàn tập rồi tính chỉ số từng nhóm trong cùng một lần lấy mẫu, để KTC của chênh giữ được tương quan giữa hai nhóm. KTC theo nhóm vì thế hơi khác KTC lấy mẫu riêng trong nhóm (ví dụ ngoài TP. HCM cũ: [−5,99; −4,09] so với [−6,09; −4,05] ở `q1_hieu.csv`).

## 8. Việc ngoài phạm vi, chỉ ghi lại (chưa làm, cần khai báo trước nếu muốn làm)

- Lặp lại bảng ở CV **chỉ với tin ngoài TP. HCM cũ**, để so đúng cùng phạm vi với tập kiểm tra (trả lời câu hỏi ở cuối mục 4).
- Tách "số tin của đơn vị" khỏi "đơn vị = cả phường" (chia chéo cách 3 với cách 8).
- E++ theo nhóm ở CV: cần dự đoán E++ ngoài fold seed 42, tức phải học lại, ngoài phạm vi phép đo này.

## 9. File và số phép thử

- Script: [u1_do.py](../../src/geo/u1_do.py) (đo), [u2_chong_lan.py](../../src/geo/u2_chong_lan.py) (chồng lấn), [u3_hinh.py](../../src/geo/u3_hinh.py) (hình).
- Kết quả: [u_bang.csv](../../results/geo/u_bang.csv), [u_chenh.csv](../../results/geo/u_chenh.csv), [u_chong_lan.csv](../../results/geo/u_chong_lan.csv), [u_log.txt](../../results/geo/u_log.txt), [fig_geo_u_o_dau.png](../../figures/fig_geo_u_o_dau.png).
- Số phép thử: 1 phép đo (U), 8 phép so chênh có Holm ở CV; trên tập kiểm tra chỉ mô tả. Không thêm cách chia nào sau khi thấy số.
- Lần chạy đầu (08:59) dừng trước khi in số nào vì nhóm TP. HCM cũ rỗng trên tập kiểm tra; đã sửa để ghi "không kiểm được" rồi chạy lại (09:00). Dòng đầu của lần hỏng còn trong `u_log.txt`.
- Thời gian: khoảng 20 phút, trong hạn 2 giờ. Chạy 1 tiến trình, không học mô hình. Không ghi `decision_log.md`, không commit, không sửa slide. Không đọc Description và 4 cột người đăng; không in dữ liệu từng tin.
- Chưa thêm dòng vào `results/CHI_MUC_PHEP_THU.md` và `results_summary.md` vì nằm ngoài danh sách file được ghi; để điều phối làm.

# Kết quả geo_c: cần tọa độ chính xác đến đâu (bộ Kaggle TP. HCM, phần CV, phân tích sau) — tab 3, 05/12/2026

Giao việc: [20261205_geo_c.md](20261205_geo_c.md). Ước đoán ghi trước: `decision_log.md` điểm 445. Nhật ký: [NHAT_KY_geo_c.md](../geo/NHAT_KY_geo_c.md).
Một phép thử (trục làm nhiễu, 7 mức R), gồm 19 lần dịch (R, seed) × 4 mô hình + 4 mô hình mốc = 80 mô hình OOF. Tab này **không** ghi `CHI_MUC_PHEP_THU.md`, `results_summary.md`, `decision_log.md` (để điều phối ghi).

## Cách làm (tóm tắt)
- Phần CV: 8.553 tin, 2.017 đơn vị, 110 phường. Dòng tập kiểm tra cuối không được nạp: lọc theo id ngay khi đọc parquet; `kg_tap_khoa.csv` chỉ đọc cột `listing_id` để đối chiếu. Không đọc Description, không đọc 4 cột người đăng.
- Mỗi tin được dịch một vector đều trong đĩa bán kính R. R ∈ {0, 10, 25, 50, 100, 200, 500} m, seed 42, 43, 44. R = 0 chỉ chạy một lần.
- Tại điểm đã dịch, tính lại x, y, 28 cột OSM và 4 cột vi mô bằng đúng code kg5/kg3 ([c_lib.py](../../src/geo/c_lib.py)). Đơn vị, fold, mức giá phường giữ như cũ (dựng từ tọa độ gốc).
- Mô hình đúng kg6: `PARAMS_V4`, chỉ đổi `n_jobs` 8 → 4.
- **Kiểm tương đương.** Ở R = 0, đặc trưng tính lại trùng tuyệt đối `kg5_osm_E` và cột vi mô kg3 (lệch lớn nhất 0). R² của mọi mốc trùng kg6 đến 4 chữ số:
  - (B,U) 0,8343; (B,E_xáo) 0,8450; (B,E) 0,8601; (B,E+) 0,8764;
  - (B+D,U) 0,8599; (B+D,E_xáo) 0,8632; (B+D,E) 0,8755; (B+D,E+) 0,8850.
- Mức tăng gốc (mẫu số của "phần còn lại"): (B,E+) − (B,E_xáo) = **+0,0314** [+0,0245; +0,0383]. Giao việc ghi ≈ +0,028, nhưng theo chính bảng R² kg6 thì là 0,8764 − 0,8450 = 0,0314. Ở họ B+D: **+0,0218** [+0,0157; +0,0275].
- "Phần mức tăng còn lại" = [(·,E+_R) − (·,E_xáo)] ÷ [(·,E+_0) − (·,E_xáo)]. **100%** = tọa độ gốc; **0%** = không hơn tọa độ xáo trong đơn vị.

## C1. Bảng theo R (trung bình 3 lần rút [min–max]; KTC 95% bootstrap 1.000 lần theo đơn vị, chỉ cho R = 0, 25, 50, 100)

**Họ B** (mốc: (B,E_xáo) R² 0,8450, MdAPE 24,32%; (B,U) 0,8343, MdAPE 24,37%)

| R (m) | R² (B,E+_R) | MdAPE (B,E+_R) % | ΔR² so với E_xáo | ΔR² so với U | ΔMdAPE so với E_xáo (điểm %) | Phần còn lại theo R² | Phần còn lại theo MdAPE | Phần vi mô (E+ − E) còn lại |
|---|---|---|---|---|---|---|---|---|
| 0 | 0,8764 | 21,67 | +0,0314 [+0,0245; +0,0383] | +0,0421 [+0,0308; +0,0526] | −2,65 [−3,41; −1,97] | 100% | 100% | 100% (+0,0162) |
| 10 | 0,8757 [0,8751–0,8763] | 21,59 | +0,0307 | +0,0414 | −2,73 | 97,7% [96,0–99,7] | 103% | 95% |
| 25 | 0,8748 [0,8739–0,8753] | 21,64 | +0,0299 [+0,0229; +0,0366] | +0,0405 [+0,0289; +0,0504] | −2,68 [−3,41; −1,97] | **95,1%** [92,0–96,6]; KTC [90,4; 99,0] | 101% | 87% |
| 50 | 0,8741 [0,8737–0,8747] | 22,40 | +0,0291 [+0,0224; +0,0355] | +0,0398 [+0,0285; +0,0496] | −1,92 [−2,58; −1,29] | **92,7%** [91,5–94,6]; KTC [88,0; 97,2] | 73% | 79% |
| 100 | 0,8708 [0,8695–0,8715] | 22,68 | +0,0259 [+0,0193; +0,0321] | +0,0365 [+0,0255; +0,0466] | −1,65 [−2,28; −0,97] | **82,3%** [78,3–84,4]; KTC [75,0; 88,5] | 62% | 66% |
| 200 | 0,8653 [0,8643–0,8668] | 23,45 | +0,0204 | +0,0311 | −0,87 | 64,9% [61,7–69,6] | 33% | 43% |
| 500 | 0,8547 [0,8530–0,8563] | 23,96 | +0,0098 | +0,0205 | −0,36 | 31,1% [25,6–36,2] | 14% | 27% |

**Họ B+D** (mốc: (B+D,E_xáo) R² 0,8632, MdAPE 21,66%; (B+D,U) 0,8599, MdAPE 21,61%)

| R (m) | R² (B+D,E+_R) | MdAPE % | ΔR² so với E_xáo | ΔR² so với U | ΔMdAPE so với E_xáo (điểm %) | Phần còn lại theo R² | Theo MdAPE | Phần vi mô còn lại |
|---|---|---|---|---|---|---|---|---|
| 0 | 0,8850 | 20,09 | +0,0218 [+0,0157; +0,0275] | +0,0251 [+0,0171; +0,0327] | −1,57 [−2,22; −1,04] | 100% | 100% | 100% (+0,0095) |
| 10 | 0,8847 [0,8845–0,8848] | 20,08 | +0,0215 | +0,0248 | −1,58 | 98,6% [97,9–99,0] | 101% | 100% |
| 25 | 0,8841 [0,8839–0,8843] | 20,20 | +0,0209 [+0,0152; +0,0265] | +0,0242 [+0,0167; +0,0313] | −1,46 [−2,05; −0,92] | **96,0%** [95,1–96,7]; KTC [90,4; 102,4] | 93% | 89% |
| 50 | 0,8842 [0,8838–0,8849] | 20,40 | +0,0210 [+0,0157; +0,0265] | +0,0243 [+0,0168; +0,0313] | −1,25 [−1,84; −0,74] | **96,3%** [94,4–99,6]; KTC [90,4; 104,0] | 80% | 90% |
| 100 | 0,8820 [0,8813–0,8824] | 20,75 | +0,0188 [+0,0134; +0,0242] | +0,0221 [+0,0145; +0,0287] | −0,91 [−1,46; −0,42] | **86,3%** [83,0–88,3]; KTC [78,8; 94,0] | 58% | 76% |
| 200 | 0,8788 [0,8783–0,8790] | 21,22 | +0,0156 | +0,0189 | −0,43 | 71,4% [69,3–72,5] | 28% | 47% |
| 500 | 0,8714 [0,8700–0,8730] | 21,58 | +0,0082 | +0,0115 | −0,08 | 37,5% [31,2–45,2] | 5% | 18% |

Mất mát so với tọa độ gốc, (·,E+_R) − (·,E+_0), KTC 95%:

| Họ | 25 m | 50 m | 100 m |
|---|---|---|---|
| B | [−0,0028; −0,0003] | [−0,0038; −0,0008] | [−0,0079; −0,0035] |
| B+D | [−0,0022; +0,0005] (chứa 0) | [−0,0021; +0,0008] (chứa 0) | [−0,0049; −0,0011] |

Như vậy ở họ B, sai số 25 m đã làm mất một phần nhỏ nhưng đo được (khoảng −0,0016). Ở họ B+D, đến 50 m vẫn chưa thấy mất.

Phần do riêng tọa độ và OSM, (B,E_R) so với (B,E_0), gần như không giảm đến 100 m (100% ở 100 m, 89% ở 200 m, 36% ở 500 m). Phần giảm theo R chủ yếu là **4 đặc trưng vi mô**: ΔR² của (B,E+_R) − (B,E_R) đi từ +0,0162 (0 m) xuống +0,0128 (50 m), +0,0107 (100 m), +0,0069 (200 m), +0,0043 (500 m).

Hình: [fig_geo_c1_nhieu_toa_do.png](../../figures/fig_geo_c1_nhieu_toa_do.png). Trục x là R (thang log), trục y là phần mức tăng R² còn lại. Vạch lỗi là min–max của 3 lần rút; ô xám là ước đoán ghi trước.

## C2. MdAPE (%) của (·,E+_R) theo `Position` tự khai (trung bình 3 lần rút; chỉ báo số, không là phép thử)

| Họ | Position | Số tin | (·,E_xáo) | R = 0 | 10 | 25 | 50 | 100 | 200 | 500 |
|---|---|---|---|---|---|---|---|---|---|---|
| B | Đường chính | 3.612 | 24,66 | 21,46 | 21,69 | 21,62 | 22,52 | 22,99 | 24,07 | 24,35 |
| B | Trong hẻm | 2.141 | 17,41 | 15,72 | 15,65 | 15,76 | 16,22 | 16,33 | 16,84 | 16,78 |
| B | không khai | 2.800 | 30,95 | 27,60 | 27,31 | 27,58 | 28,03 | 28,67 | 29,33 | 30,60 |
| B+D | Đường chính | 3.612 | 22,37 | 20,35 | 20,32 | 20,37 | 20,67 | 21,20 | 21,91 | 21,88 |
| B+D | Trong hẻm | 2.141 | 14,43 | 13,68 | 13,89 | 14,05 | 14,11 | 13,95 | 13,97 | 14,46 |
| B+D | không khai | 2.800 | 29,63 | 26,73 | 27,06 | 27,01 | 27,73 | 27,96 | 28,24 | 29,52 |

Ở họ B, tính phần mức giảm MdAPE còn lại so với (B,E_xáo):

| Nhóm | Mức giảm gốc | Còn lại ở 50 m | Còn lại ở 100 m |
|---|---|---|---|
| Đường chính | 3,2 điểm % | 67% | 52% |
| Trong hẻm | 1,7 điểm % | 70% | 64% |
| không khai | 3,4 điểm % | 87% | 68% |

Theo bảng này, tin "Đường chính" mất nhanh nhất. Đây là trung vị trên từng nhóm, chưa có KTC, nên chỉ để gợi ý.

## Ba nhận xét
1. **Mức tăng chịu được sai số tọa độ đến khoảng 50 m.**
   - Theo R²: ở 50 m còn 93% (họ B) và 96% (họ B+D) mức tăng; ở 100 m còn 82–86%. Mất một nửa chỉ khi R vào khoảng 200–500 m.
   - **Theo MdAPE thì giảm nhanh hơn:** còn 73–80% ở 50 m, 58–62% ở 100 m, 28–33% ở 200 m.
   - Ý nghĩa thực tế: nếu dữ liệu thật có định vị sai ≤ 25 m (GPS điện thoại, gắn số nhà tốt) thì giữ gần trọn mức tăng. Nếu định vị chỉ đến cỡ 100 m (gắn tọa độ theo đoạn phố) thì mất khoảng 40% phần giảm MdAPE. Nếu sai từ 200 m trở lên thì phần lớn mức giảm MdAPE mất.
   - Lưu ý: đây là sai số ngẫu nhiên đều quanh điểm thật. Sai số có hệ thống (vd. mọi tin bị gắn về tâm đường hoặc tâm phường) **chưa đo**.
2. **Phần nhạy với sai số là 4 đặc trưng vi mô; phần tọa độ + 28 cột OSM gần như không nhạy đến 100 m.**
   - Phần vi mô còn 79% ở 50 m, 66% ở 100 m, 43% ở 200 m (họ B).
   - Phần (B,E) so với (B,E_xáo) vẫn còn 36% ở 500 m. Như vậy có một phần thông tin dưới cấp đơn vị nằm ở thang hàng trăm mét. Giả thuyết (**chưa kiểm**): đơn vị là "đường × phường", có thể dài hàng km, nên E_xáo xáo tọa độ dọc cả con đường; tọa độ nhiễu 500 m vẫn định vị tốt hơn thế. Cách kiểm: tách theo độ tản của đơn vị.
3. **Ước đoán (điểm 445) sai về độ dốc: thực tế giảm chậm hơn nhiều từ 25 m trở đi.**
   - Đúng ở 10 m: ước 85–100%, đo 98–99%.
   - Đúng hướng "B+D giảm chậm hơn B": B+D cao hơn B ở mọi R ≥ 25 m. Chênh nhỏ (1–6 điểm phần trăm), dải min–max chồng nhau ở 50 m và 500 m, và chưa có KTC cho hiệu này.
   - Sai ở mọi mức còn lại:

| R | Ước đoán | Đo được |
|---|---|---|
| 25 m | 60–90% | 95–96% |
| 50 m | 30–70% | 93–96% |
| 100 m | 5–40% | 82–86% |
| 200 m | ≤ 15% | 65–71% |
| 500 m | ≤ 15% | 31–37% |

   - Căn cứ "thang 13 m của khoảng cách hẻm" chỉ nói về một cột vi mô. Phần lớn mức tăng R² nằm ở tọa độ và OSM thang trăm mét, và chính phần vi mô cũng chịu được 25 m (còn 87–89%).
   - Nếu đo theo MdAPE thì ước đoán gần hơn ở 100–200 m, nhưng vẫn thấp hơn thực tế.

## Giới hạn
- Phân tích sau, chỉ trên phần CV: một lần chia fold, một seed mô hình. KTC chỉ phản ánh dao động theo đơn vị, không phản ánh cách chia.
- Tọa độ gốc của bộ Kaggle tự nó đã có sai số chưa biết, nên R = 0 là "tọa độ như rao", không phải "0 m". Sai số thật cộng thêm R.
- Đơn vị và tập kiểm tra cuối vẫn dựng từ tọa độ gốc, theo giao việc. Trên dữ liệu thật có tọa độ nhiễu thì đơn vị cũng sẽ lệch; phần này chưa đo.
- Chỉ có nhiễu đều trong đĩa: không đo nhiễu có hệ thống, nhiễu đuôi dài, hay tọa độ bị gắn về đường.
- C2 là trung vị theo nhóm tự khai (32% không khai), chưa kiểm tay, không có KTC.

## File
- Script: [c_lib.py](../../src/geo/c_lib.py), [c0_chay.py](../../src/geo/c0_chay.py) (điều phối chạy nền, canh gác đêm), [c2_tong_hop.py](../../src/geo/c2_tong_hop.py).
- Kết quả:
  - [c_bang_theo_R.csv](../../results/geo/c_bang_theo_R.csv), [c_c2_theo_position.csv](../../results/geo/c_c2_theo_position.csv);
  - log: [c_log.txt](../../results/geo/c_log.txt), [c_log_tong_hop.txt](../../results/geo/c_log_tong_hop.txt);
  - trạng thái: [c_trang_thai.json](../../results/geo/c_trang_thai.json) (`tong = xong`, không bước lỗi);
  - đặc trưng `results/geo/c_dac_trung/*.parquet` và OOF `results/geo/c_oof/*.parquet` (ngoài git).
- Chạy thử 500 tin: `results/geo/c_thu/`.
- Hình: [fig_geo_c1_nhieu_toa_do.png](../../figures/fig_geo_c1_nhieu_toa_do.png).
- Ghi chú chạy:
  - OOF R = 0 do runner đầu (pid 15408) ghi xong trước khi bị dừng để thêm trường canh gác. Phần mô hình của runner không đổi. Runner thứ hai (pid 20692) bỏ qua R = 0 và chạy 18 lần còn lại.
  - Bước tổng hợp lỗi lần đầu do một dòng vẽ hình; đã sửa rồi chạy tay.
- **Chạy lại (một dòng, từ thư mục gốc; bỏ qua phần đã có):** `C:\Users\ADMIN\miniconda3\python.exe src/geo/c0_chay.py`. Chỉ tổng hợp lại: `C:\Users\ADMIN\miniconda3\python.exe src/geo/c2_tong_hop.py`.
- Chưa commit.

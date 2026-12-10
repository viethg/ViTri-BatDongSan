# Kết quả geo_sim2 — SIMEX ở Đà Nẵng, thiếu chợ và sai số, độ bền nhóm D

> Tổng hợp ngày 09/12/2026 theo giao việc [20261209_geo_sim2.md](20261209_geo_sim2.md), khai báo và luật đọc `decision_log.md` điểm 499.
> **Phân tích sau, chỉ xác thực chéo trên phần phát triển.** Không mở tập kiểm tra cuối nào, không đổi mô hình cuối. Nhật ký chạy nền trước đó: [NHAT_KY_geo_sim2.md](../geo/NHAT_KY_geo_sim2.md).
> *(Ghi chú: tiến trình nền `sb1_simex.py L3` hoàn tất lúc 15:27 ngày 09/12, đủ 43/43 file OOF cho cả 3 mốc; đã chạy lại `sb1_tong_hop.py` để cập nhật đầy đủ bảng và hình.)*

## Tóm tắt
- **A. SIMEX ở Đà Nẵng (3 mốc `geo_n`):**
  - **Mốc (i) OSM đứng riêng, đơn vị chưa có tin (S1, gốc −14,72 điểm %):** xóa tới 60% điểm tiện ích (ngẫu nhiên hoặc lệch), dời tới 200 m, hay thêm tới 40% điểm giả đều giữ **99,4–100,6%** mức giảm; mọi KTC so với gốc và độ dốc đều chứa 0.
  - **Mốc (ii) OSM đứng riêng, phường chưa có tin (S2, gốc −14,23 điểm %):** xóa ngẫu nhiên 10–60%, dời điểm, thêm điểm giả đều giữ **98,6–100,7%** (KTC chứa 0). Riêng **xóa lệch** (xóa nhiều hơn ở nơi OSM vốn thưa) ở mức 40% và 60% làm mức giảm co nhẹ còn **95,7%** và **94,5%** (hiệu so gốc **+0,61 [+0,02; +1,38]** và **+0,78 [+0,17; +1,50]**; độ dốc **+0,124 [+0,016; +0,237]** mỗi 10% xóa).
  - **Mốc (iii) OSM thêm sau tọa độ, phường chưa có tin (S2, gốc −3,42 điểm %):** xóa ngẫu nhiên và thêm điểm giả có KTC chứa 0 (giữ 91,0–98,6%). Nhưng **xóa lệch** ở mức 40% và 60% làm mất còn **77,4%** và **70,8%** (hiệu **+0,77 [+0,02; +2,00]** và **+1,00 [+0,18; +2,06]**; độ dốc **+0,168 [+0,035; +0,338]**), và **dời điểm** 100–200 m làm mất nhẹ còn **93,5%–93,0%** (hiệu **+0,22 [+0,03; +0,40]** và **+0,24 [+0,06; +0,41]**; độ dốc **+0,116 [+0,021; +0,199]** mỗi 100 m).
- **B. Nơi OSM thiếu chợ có sai số lớn hơn không (Đà Nẵng, mô tả):** ngược chiều ước đoán. Trong 6.006 tin nói "gần chợ", nhóm OSM không có chợ trong 500 m có MdAPE **10,38%** so với **12,09%** ở nhóm có chợ; hiệu trong cùng quận là **−1,73 [−3,23; −0,52]** điểm % (bỏ Hòa Vang còn **−1,04 [−2,43; +0,09]**, chứa 0).
- **C. Độ bền nhóm D (Open Buildings, bộ thứ hai, 9 cấu hình ô 1/2/5 km × seed 42–44):** **9/9 cấu hình** có KTC không chứa 0 (theo cả bootstrap đơn vị lẫn bootstrap ô), trung vị Δ = **−0,546** điểm % (từ −0,287 đến −0,865) → theo luật 499: **đứng vững**.

## 1. Lệnh và file
- `src/geo/sb1_simex.py K3` và `src/geo/sb1_simex.py L3` → `results/geo/sb1_oof/` (43 + 43 + 43 file `.npy`), `results/geo/sb1_log_K3.txt`, `results/geo/sb1_log_L3.txt` (6.768 s).
- `src/geo/sb1_tong_hop.py` → [sb_a_bang.csv](../../results/geo/sb_a_bang.csv), [sb_a_cap.csv](../../results/geo/sb_a_cap.csv), [sb1_log_tong_hop.txt](../../results/geo/sb1_log_tong_hop.txt), [fig_geo_sb_simex.png](../../figures/fig_geo_sb_simex.png).
- `src/geo/sb2_cho.py` (101 s) → [sb_b_bang.csv](../../results/geo/sb_b_bang.csv), [sb2_log.txt](../../results/geo/sb2_log.txt).
- `src/geo/sb3_o_luoi.py` (1.030 s) → [sb_c_bang.csv](../../results/geo/sb_c_bang.csv), [sb3_log.txt](../../results/geo/sb3_log.txt).

## 2. Phần A — SIMEX ở Đà Nẵng (chi tiết từ `sb_a_bang.csv`, `sb_a_cap.csv`)
**Điểm dừng 1: đạt.** Tại `p = 0`, ba mốc tái tạo khớp `geo_n` (lệch ≤ 0,003 điểm %):
- Mốc (i) S1: nền L0 28,786%, K3 14,065% → Δ(0) = **−14,72 [−16,15; −13,30]** (geo_n −14,72).
- Mốc (ii) S2: nền L0 30,878%, K3 16,651% → Δ(0) = **−14,23 [−18,62; −9,77]** (geo_n −14,23).
- Mốc (iii) S2: nền L2 19,304%, L3 15,885% → Δ(0) = **−3,42 [−6,20; −1,36]** (geo_n −3,42).

| Mốc | Kiểu nhiễu | Mức đáng chú ý | Δ [KTC 95%] | % còn giữ | Hiệu so gốc Δ(nhiễu) − Δ(0) | Độ dốc chính (và p) |
|---|---|---|---|---|---|---|
| (i) S1 | Xóa ngẫu nhiên | 40% / 60% | −14,76 / −14,73 | 100,2% / 100,1% | −0,04 [−0,17; +0,08] / −0,01 [−0,17; +0,13] | +0,003 [−0,020; +0,025] / 10% (p = 0,89) |
| (i) S1 | Xóa lệch | 40% / 60% | −14,71 / −14,64 | 99,9% / 99,4% | +0,01 [−0,14; +0,15] / +0,08 [−0,10; +0,24] | +0,020 [−0,009; +0,045] / 10% (p = 0,22) |
| (i) S1 | Dời điểm | 100 m / 200 m | −14,72 / −14,78 | 100,0% / 100,4% | −0,00 [−0,13; +0,11] / −0,06 [−0,20; +0,06] | −0,030 [−0,097; +0,026] / 100 m (p = 0,25) |
| (i) S1 | Thêm điểm giả | 20% / 40% | −14,66 / −14,68 | 99,6% / 99,7% | +0,06 [−0,08; +0,18] / +0,04 [−0,11; +0,16] | +0,016 [−0,020; +0,046] / 10% (p = 0,39) |
| (ii) S2 | Xóa ngẫu nhiên | 40% / 60% | −14,20 / −14,15 | 99,8% / 99,5% | +0,02 [−0,29; +0,41] / +0,07 [−0,38; +0,55] | −0,002 [−0,069; +0,069] / 10% (p = 0,99) |
| (ii) S2 | **Xóa lệch** | **40% / 60%** | −13,62 / −13,45 | **95,7% / 94,5%** | **+0,61 [+0,02; +1,38]** / **+0,78 [+0,17; +1,50]** | **+0,124 [+0,016; +0,237]** / 10% (p = 0,024) |
| (ii) S2 | Dời điểm | 100 m / 200 m | −14,20 / −14,11 | 99,8% / 99,2% | +0,03 [−0,22; +0,29] / +0,12 [−0,14; +0,35] | +0,056 [−0,075; +0,173] / 100 m (p = 0,37) |
| (ii) S2 | Thêm điểm giả | 20% / 40% | −14,19 / −14,32 | 99,7% / 100,7% | +0,04 [−0,33; +0,35] / −0,09 [−0,62; +0,42] | −0,018 [−0,133; +0,097] / 10% (p = 0,79) |
| (iii) S2 | Xóa ngẫu nhiên | 40% / 60% | −3,27 / −3,15 | 95,5% / 92,2% | +0,15 [−0,35; +0,76] / +0,27 [−0,21; +0,86] | +0,031 [−0,043; +0,126] / 10% (p = 0,53) |
| (iii) S2 | **Xóa lệch** | **40% / 60%** | −2,65 / −2,42 | **77,4% / 70,8%** | **+0,77 [+0,02; +2,00]** / **+1,00 [+0,18; +2,06]** | **+0,168 [+0,035; +0,338]** / 10% (p = 0,006) |
| (iii) S2 | **Dời điểm** | **100 m / 200 m** | −3,20 / −3,18 | **93,5% / 93,0%** | **+0,22 [+0,03; +0,40]** / **+0,24 [+0,06; +0,41]** | **+0,116 [+0,021; +0,199]** / 100 m (p = 0,012) |
| (iii) S2 | Thêm điểm giả | 20% / 40% | −3,26 / −3,31 | 95,2% / 96,7% | +0,16 [−0,18; +0,48] / +0,11 [−0,28; +0,48] | +0,029 [−0,066; +0,124] / 10% (p = 0,56) |

So cặp `lệch − ngẫu nhiên`: mốc (i) chứa 0 ở mọi mức; mốc (ii) dương không chứa 0 ở 40% (**+0,58 [+0,02; +1,23]**, p = 0,044) và 60% (**+0,71 [+0,09; +1,38]**, p = 0,034); mốc (iii) dương không chứa 0 ở 40% (**+0,62 [+0,19; +1,28]**, p = 0,000) và 60% (**+0,73 [+0,23; +1,33]**, p = 0,004).

**Đọc theo luật 499:** Không có phép nào tăng mức giảm khi thêm nhiễu. Ở kịch bản có lịch sử giá phường (mốc i), mô hình hoàn toàn trơ với nhiễu điểm tiện ích (vì tọa độ, cột đường và phân bổ không gian đủ gánh). Ở kịch bản phường chưa có tin (mốc ii, iii), xóa ngẫu nhiên hay thêm điểm giả không đổi Δ, nhưng **xóa lệch dồn vào nơi thưa** (tới 80–100% điểm ở vùng thưa khi `p = 0,4–0,6`) và **dời vị trí 100–200 m** (ở mốc iii) làm mức giảm co lại có KTC > 0 — **bác** nghi ngờ "cải thiện do nhiễu" về chiều.

![SIMEX Đà Nẵng](../../figures/fig_geo_sb_simex.png)

## 3. Phần B — Nơi OSM thiếu chợ và sai số (`sb_b_bang.csv`)
Dùng OOF của L3 S1 trên 37.002 tin có điểm đơn vị (MdAPE chung 12,84%):
- **Chợ (500 m, 6.006 tin nói gần, 7 quận):** không có chợ trên OSM (2.035 tin) MdAPE **10,38%**; có chợ (3.971 tin) **12,09%**; hiệu trong quận **−1,73 [−3,23; −0,52]** điểm % (chênh mạnh nhất ở Hòa Vang −19,39; khi bỏ Hòa Vang còn **−1,04 [−2,43; +0,09]**, KTC chứa 0).
- Tham khảo: **Trường (500 m, 5.341 tin trong 6 quận):** hiệu **−1,54 [−2,81; +0,97]** (chứa 0); **Biển/sông (1 km, 6.769 tin trong 5 quận):** **+0,33 [−2,15; +3,03]** (chứa 0).

## 4. Phần C — Độ bền nhóm D trên lưới ô 1/2/5 km (`sb_c_bang.csv`)
Tất cả 9/9 cấu hình (`E++ + D − E++`, bộ thứ hai, 38.480 tin phát triển) đều đạt KTC không chứa 0 (cả khi bootstrap theo đơn vị lẫn theo ô):
- **Ô 1 km (4.016 ô):** seed 42 **−0,483 [−0,843; −0,134]**; seed 43 **−0,629 [−0,923; −0,346]**; seed 44 **−0,403 [−0,714; −0,122]**.
- **Ô 2 km (2.471 ô):** seed 42 **−0,546 [−0,876; −0,246]**; seed 43 **−0,287 [−0,580; −0,031]**; seed 44 **−0,375 [−0,657; −0,081]**.
- **Ô 5 km (1.126 ô):** seed 42 **−0,865 [−1.166; −0,518]**; seed 43 **−0,636 [−1,025; −0,303]**; seed 44 **−0,551 [−0,881; −0,232]**.
Trung vị 9 cấu hình = **−0,546** điểm %, **9/9** KTC không chứa 0 → theo luật 499: **đứng vững**.

## 5. So với ước đoán (điểm 499) & Câu trả lời cho Đà Nẵng
- **So ước đoán:** Mốc (i) và (ii) xóa ngẫu nhiên/dời/giả giữ ~99–100% (vượt cận trên ước đoán 75–95% / 60–100% / ≥ 80%); mốc (iii) xóa ngẫu nhiên 40% giữ 95,5% (trúng [50; 100]%). Phần B ước đoán [0; +1,5] → trật (thực tế −1,73). Phần C ước đoán 1 km (−0,6 đến −0,7) và 5 km (−0,3 đến −0,6) → gần trúng (1 km TB −0,51; 5 km TB −0,68).
- **Câu trả lời "OSM đúng 100% ở Đà Nẵng thì mức giảm tăng hay giảm?":** Tổng hợp cùng `geo_ov` (thêm Overture gấp 3,6 lần số điểm): mức giảm ở Đà Nẵng hầu như đứng vững (~−14,7 / −14,2 điểm % ở S1/S2; −3,4 điểm % sau tọa độ ở S2) vì OSM thưa vẫn xếp đúng thứ hạng mật độ khu vực; chỉ ở kịch bản phường chưa có tin mới thấy suy giảm khi làm mất hẳn điểm ở vùng thưa (xóa lệch) hoặc làm lệch vị trí tiện ích (100–200 m). Ngoại suy minh họa không cho thấy tăng đáng kể nếu OSM đầy đủ hơn.

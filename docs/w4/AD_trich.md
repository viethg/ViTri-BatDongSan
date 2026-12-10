# Trích phần AD (AD1–AD12) của results_summary.md

Trích nguyên văn ngày 26/11/2026 từ `results_summary.md`, dòng 2551–2908 (từ tiêu đề "## AD. Tuần 6" tới trước AD13). Gồm cả mục "Giới hạn bổ sung sau đóng băng" nằm giữa AD8 và AD9. Không gồm AD13 (kết quả tập khóa). Bản gốc vẫn là `results_summary.md`.

## AD. Tuần 6 (từ 25/11/2026; chỉ phần CV, s42; tập khóa chưa mở)

### AD1. Chẩn đoán phần dư trong đơn vị của v7 (phép đo, không tính phép thử; decision_log điểm 342–343; `src/w6/chan_doan_phan_du_v7.py`, `results/w6/chan_doan_v7.csv`)
- **Phần dư:** r = y − ŷ(v7), OOF s42; trừ trung bình theo đơn vị.
- **Mẫu:** 42.372 tin ở 2.245 đơn vị có ≥ 2 tin; bỏ 815 tin ở đơn vị một tin.
- **KTC:** bootstrap 1.000 lần theo nhóm đơn vị.
- **Đọc dấu:** ρ > 0 nghĩa là v7 đoán thấp hơn giá rao so với tin cùng đơn vị.

| Ứng viên | n (tin có cờ) | Spearman ρ [KTC 95%] | Phần dư trong đơn vị TB ở tin có cờ |
|---|---|---|---|
| Độ sâu lô (diện tích/mặt tiền) | 36.323 | −0,0165 [−0,0385; +0,0036] | — |
| Diện tích sàn (diện tích × số tầng) | 17.810 | −0,0447 [−0,0710; −0,0208] | — |
| Hẻm/kiệt xe hơi | 4.546 | −0,0203 [−0,0366; −0,0034] | −1,61% |
| Nở hậu | 2.835 | −0,0184 [−0,0319; −0,0041] | −1,49% |
| Tóp hậu | 4 | −0,0026 [−0,0066; +0,0021] | −3,72% |
| Lô góc / hai mặt tiền | 10.051 | +0,0174 [+0,0015; +0,0347] | +0,68% |
| Sổ hồng/đỏ riêng | 743 | −0,0004 [−0,0132; +0,0124] | +0,12% |
| Chính chủ | 13.997 | −0,0126 [−0,0236; −0,0011] | −0,38% |
| Bán gấp / cắt lỗ | 2.507 | −0,0078 [−0,0224; +0,0072] | −1,51% |
| Nhà nát / đất trống | 619 | −0,0038 [−0,0150; +0,0080] | −0,31% |
| Kinh doanh | 14.143 | −0,0128 [−0,0261; −0,0003] | −0,10% |
| View sông/biển/hồ/công viên | 1.868 | −0,0019 [−0,0200; +0,0160] | −0,71% |
| Pháp lý chưa hoàn chỉnh | 29 | −0,0248 [−0,0356; −0,0131] | −30,51% |
| Thang máy | 1.205 | +0,0212 [+0,0066; +0,0389] | +2,19% |
| Đang cho thuê / dòng tiền | 7.434 | +0,0038 [−0,0117; +0,0190] | +0,02% |

- **Mọi |ρ| ≤ 0,045.** Không ứng viên nào giải thích được phần đáng kể của sai số trong đơn vị: ρ² lớn nhất là 0,2%.
- **Bảy ứng viên có KTC không chứa 0:**
  - v7 đoán thấp hơn giá rao: thang máy, lô góc.
  - v7 đoán cao hơn giá rao: diện tích sàn lớn, hẻm xe hơi, nở hậu, chính chủ, kinh doanh.
- **Nở hậu** (lô rộng dần về phía sau): v7 đoán cao hơn giá rao khoảng 1,5%. Đây có thể là chiều ngược với kỳ vọng thông thường; chưa kiểm vì sao.
- **Pháp lý chưa hoàn chỉnh:** chỉ 29 tin, giá rao thấp hơn dự đoán khoảng 30%. n quá nhỏ để dùng.
- **Tóp hậu:** regex chỉ bắt 4 tin; ứng viên này gần như không có thông tin.
- **Giới hạn:** chỉ để giải thích. Không dùng để chọn đặc trưng; 7e dùng toàn bộ 15 ứng viên (điểm 342). Spearman trên cờ nhị phân có nhiều giá trị bằng nhau, nên ρ nhỏ về độ lớn.


### AD2. Đường cong độ thưa dữ liệu giá (35 phép phân tích, chỉ mô tả; spec `docs/w6/SPEC_DUONG_CONG_THUA.md` bản 2; decision_log điểm 339, 344–345; `src/w6/duong_cong_thua.py`, `results/w6/thua/`, hình `figures/fig_w6_thua_duong_cong.png`)
- **Kiểm:**
  - L0 và K1 ở mức 100% chạy qua đường code mới khớp OOF của 2a, lệch 0.
  - KTC của Kk − L0 ở mức 100% trùng AC4.
- **Cách cắt:** chỉ cắt phần học, rút theo nhóm đơn vị, lồng nhau. Phần kiểm tra giữ đủ 43.187 tin ở mọi mức.

**Mỗi mức (seed rút 42):**

| Mức | Tin học mỗi fold | Tin kiểm tra ở phường không còn tin học | R² L0 | R² K1 | R² K5 |
|---|---|---|---|---|---|
| 100% | 34,5–34,6 nghìn | 0 | 0,4452 | 0,7886 | 0,8345 |
| 50% | 15,7–17,0 nghìn | 14 | 0,4167 | 0,7694 | 0,8141 |
| 25% | 7,8–9,0 nghìn | 154 | 0,3530 | 0,7496 | 0,7935 |
| 10% | 3,2–4,4 nghìn | 1.367 | 0,2945 | 0,6874 | 0,7572 |
| 5% | 1,9–3,0 nghìn | 2.075 | 0,2395 | 0,6168 | 0,6931 |
| 2% | 0,9–1,9 nghìn | 8.012 | 0,1197 | 0,4182 | 0,6196 |

**(i) Đóng góp đứng riêng so với L0, ΔR² [KTC 95%]:** cả 25 phép đều "có đóng góp".

| Mức | K1 mức giá khu vực | K2 tọa độ | K3 OSM | K4 ảnh | K5 cả năm dạng |
|---|---|---|---|---|---|
| 100% (2a) | +0,343 | +0,377 | +0,383 | +0,373 | +0,389 |
| 50% | +0,353 [0,332; 0,378] | +0,390 [0,368; 0,415] | +0,394 [0,368; 0,421] | +0,372 [0,331; 0,405] | +0,397 [0,373; 0,424] |
| 25% | +0,397 [0,372; 0,425] | +0,435 [0,408; 0,467] | +0,437 [0,409; 0,468] | +0,417 [0,374; 0,457] | +0,441 [0,414; 0,470] |
| 10% | +0,393 [0,362; 0,427] | +0,438 [0,407; 0,473] | +0,456 [0,422; 0,491] | +0,411 [0,369; 0,453] | +0,463 [0,432; 0,497] |
| 5% | +0,377 [0,348; 0,411] | +0,458 [0,424; 0,498] | +0,445 [0,405; 0,485] | +0,394 [0,350; 0,438] | +0,454 [0,421; 0,489] |
| 2% | +0,299 [0,238; 0,363] | +0,529 [0,478; 0,591] | +0,469 [0,415; 0,527] | +0,415 [0,298; 0,500] | +0,500 [0,450; 0,556] |

**(ii) Tọa độ, OSM, ảnh, cờ thêm vào mức giá khu vực (K5 − K1):**

| Mức | 100% | 50% | 25% | 10% | 5% | 2% |
|---|---|---|---|---|---|---|
| ΔR² | +0,046 [0,036; 0,057] | +0,045 [0,032; 0,059] | +0,044 [0,033; 0,056] | +0,070 [0,052; 0,091] | +0,076 [0,055; 0,100] | +0,201 [0,152; 0,248] |
| Seed rút 43 / 44 | — | +0,046 / +0,053 | +0,047 / +0,044 | +0,028 / +0,035 | +0,102 / +0,079 | +0,180 / +0,188 |

**(iii) Độ dốc (mức 2% trừ mức 100%):**

| Phép | ΔR² [KTC 95%] | Đọc |
|---|---|---|
| Tọa độ (K2 − L0) | +0,153 [+0,100; +0,212] | lớn hơn khi thưa |
| OSM (K3 − L0) | +0,085 [+0,024; +0,143] | lớn hơn khi thưa |
| Ảnh (K4 − L0) | +0,042 [−0,064; +0,121] | không phân biệt được |
| K5 − K1 | +0,155 [+0,105; +0,204] | lớn hơn khi thưa |

**Cách đọc:**
- **Điều kiện của mục 2.5 đạt:** (iii) của K5 − K1 có KTC > 0, và (ii) có KTC > 0 ở mọi mức.
  - Nhưng câu viết phải cụ thể hơn câu mẫu: **phần tăng khi thưa đến từ tọa độ và OSM; ảnh không phân biệt được.**
- **Đường cong phẳng từ 100% xuống 25%:** phần thêm vào mức giá khu vực đứng ở 0,044–0,046.
  - **Ở 10%:** tăng lên 0,070 với seed rút 42, nhưng không bền: seed 43 và 44 cho 0,028 và 0,035, thấp hơn mức đầy đủ.
  - **Ở 5%:** tăng rõ và bền qua 3 seed (0,076–0,102).
  - **Ở 2%:** khoảng 0,18–0,24 qua 3 seed và cấu hình nhỏ.
- **Cơ chế ở mức 2%:**
  - 8.012 tin kiểm tra (19%) nằm ở phường không còn tin học nào, nên mức giá khu vực chỉ còn cấp quận. K1 − L0 tụt từ 0,34–0,40 xuống 0,30.
  - Tọa độ và OSM vẫn có cho mọi tin, nên thay được phần đó.
- **Câu được viết:** "Khi còn từ 25% số đoạn đường có dữ liệu giá trở lên (khoảng 8 nghìn tin học), tọa độ, OSM, ảnh và hai cờ vị trí đọc từ mô tả chỉ thêm khoảng 0,045 R² vào mức giá khu vực. Khi dữ liệu giá thưa tới 5% (khoảng 2–3 nghìn tin học), phần này tăng lên khoảng 0,08–0,10; ở 2% (dưới 2 nghìn tin, một phần năm số tin kiểm tra ở phường không còn tin học nào) là khoảng 0,20. Phần tăng đến từ tọa độ và OSM; ảnh vệ tinh không phân biệt được."
- **Độ nhạy:**
  - Cấu hình nhỏ ở 2%: không phép nào đổi dấu (K5 − K1 = +0,237).
  - (i) ở 2% dao động khá mạnh giữa các seed rút: ví dụ K3 − L0 là 0,469 / 0,615 / 0,468, vì chỉ còn 60 nhóm.
  - Seed 43 ở 2% chỉ còn 388–576 tin học mỗi fold; R² của L0 là −0,013.
- **Giới hạn:**
  - Chỉ đo kiểu thưa "thiếu hẳn một số đoạn đường", không đo kiểu "mỗi đoạn đường đều có ít tin".
  - Tham số `PARAMS_V4` được chỉnh ở mật độ đầy đủ.
  - Tọa độ ở đây là tọa độ đoạn đường đã định vị (cùng có cho tin chưa có giá). Đây là giả định của kịch bản: bản đồ có ở mọi nơi.

### AD3. 7e: TF-IDF + Ridge văn bản đã che và 15 cột điều chế (1 QĐ + 2 PT; spec `docs/w6/SPEC_7E.md` bản 2; decision_log điểm 346–347; `src/w6/w6_7e_phep_thu.py`, `results/w6/7e*.csv`, `log_7e.txt`)
- **Kiểm:**
  - Thẻ trong văn bản đã che: chỉ `<số>`, `<đv>`.
  - v7 chạy lại lệch 0 so với OOF đã lưu.
  - Regex của 15 cột điều chế trùng phép đo phần dư.
- **Điểm Ridge đứng riêng** (R² ngoài fold): alpha 1: 0,736; alpha 3: 0,735; alpha 10: 0,707. Gói chỉ dùng alpha 3.

| Phép | R² | ΔR² so với v7 [KTC 95%] | ΔMdAPE (điểm %) | ΔMAE (triệu/m²) | ΔPPE10 (điểm %) | ΔPPE20 (điểm %) | Kết luận |
|---|---|---|---|---|---|---|---|
| v7 | 0,8469 | — | (13,45%) | — | — | — | — |
| **7e (QĐ)** | **0,8648** | **+0,0179 [+0,0134; +0,0233]** | −0,61 [−0,82; −0,42] | −1,41 [−1,82; −1,03] | +1,60 [+1,05; +2,13] | +2,24 [+1,65; +2,78] | **GIỮ → v8 (ỨNG VIÊN)**; vượt 0,01 |
| 7e-txt (PT) | 0,8642 | +0,0173 [+0,0130; +0,0225] | −0,60 [−0,80; −0,40] | −1,32 [−1,71; −0,96] | +1,42 [+0,86; +1,98] | +1,99 [+1,44; +2,54] | có đóng góp |
| 7e-dc (PT) | 0,8474 | +0,0005 [−0,0004; +0,0014] | −0,08 [−0,20; +0,03] | −0,08 [−0,15; +0,01] | +0,19 [−0,10; +0,48] | +0,29 [+0,02; +0,57] | không phân biệt được với 0 |

- **Nguồn đóng góp:** gần như toàn bộ từ điểm Ridge văn bản. Phần trùng (mô tả): (7e-txt + 7e-dc) − 7e = −0,0001.
- **Phân rã G*:**
  - v7: 1 − R² 0,1531 = giữa 0,0328 [0,0272; 0,0392] + trong 0,1203; phần giữa 21,4%.
  - 7e: 1 − R² 0,1352 = giữa 0,0209 [0,0179; 0,0244] + trong 0,1142; phần giữa 15,5% [13,3; 17,8].
  - Phần sai số **giữa** đơn vị giảm 0,0119 (36%); phần **trong** đơn vị chỉ giảm 0,0061.
- **Cụm từ** (Ridge khớp trên toàn phần CV; `7e_cum_tu.csv`):
  - Không cụm nào chứa chữ số.
  - Không thấy đơn vị giá hay diện tích. Các cụm có `<số>` chỉ là số đã che đứng cạnh chữ ("<số> tầng", "<số> đất ở").
  - **Phần lớn là tên địa danh:**
    - phía dương: biển, Hoàng Sa, An Thượng, Hồ Nghinh, Nguyễn Văn Linh, Trần Bạch Đằng, Phạm Văn Đồng, Hải Châu, Sơn Trà;
    - phía âm: Hòa Vang, Hòa Tiến, Hòa Bắc, Đại Hiệp, Quang Châu, thôn, xã, quốc lộ, KCN.
  - Còn lại là đặc điểm tài sản: tầng, mặt tiền/"mt", góc, khách sạn, nhà hàng, kinh doanh (dương); vườn, nhà vườn, đất vườn, kiệt, trọ, đất ở (âm).
- **Cách đọc:**
  - Ở kịch bản đơn vị chưa thấy, điểm Ridge chủ yếu mang **thông tin vị trí đọc từ chữ** (tên đường, khu, gần biển) mà mức giá khu vực và 32 PCA chưa bắt được. Điều này khớp với việc phần giữa đơn vị giảm mạnh hơn.
  - Đây không phải rò rỉ giá: mô tả có trước giá, và địa danh là thông tin hợp lệ của tin.
  - Nhưng mức tăng lớn hơn hẳn ước đoán ghi trước (+0,002 đến +0,006), và đầu trên của KTC (+0,0233) vượt ngưỡng nghi rò rỉ 0,02, dù điểm ước lượng (+0,0179) thì không.
- **Việc còn lại theo spec:** độ bền s43–s46 chạy sáng 26/11, sau phiên khai phá.
- **Ba phép đo "học thuộc"** (phép đo, không tính phép thử; decision_log điểm 348–349; `src/w6/do_7e_hoc_thuoc.py`, `results/w6/7e_hoc_thuoc.csv`, `7e_hoc_thuoc_phan_ra.csv`):
  - Chỉ chấm lại OOF đã lưu ở s42. KTC: bootstrap theo cặp 1.000 lần theo nhóm đơn vị.
  - "Phần giảm SSE" = phần của nhóm trong tổng mức giảm bình phương sai số của 7e so với v7.

| Nhóm tin kiểm tra | n | ΔR² 7e − v7 [KTC 95%] | ΔMdAPE (điểm %) [KTC] | Phần giảm SSE |
|---|---|---|---|---|
| Toàn bộ | 43.187 | +0,0179 [+0,0134; +0,0233] | −0,61 [−0,82; −0,42] | 100% |
| 1. Có bản gần trùng ở tin học | 289 | +0,0403 [+0,0270; +0,0584] | −1,00 [−2,58; +0,17] | 1,3% |
| 1. Không có | 42.898 | **+0,0178 [+0,0133; +0,0235]** | −0,61 [−0,85; −0,40] | 98,7% |
| 2. Văn bản trùng nguyên văn tin học đơn vị khác (tin mẫu) | 6 | +0,0549 [−0,0076; +1,3831] | +4,32 [−3,04; +8,92] | 0,1% |
| 2. Không phải tin mẫu | 43.181 | **+0,0179 [+0,0134; +0,0235]** | −0,61 [−0,83; −0,42] | 99,9% |
| 3. Tên đường có trong tin học (ở phường khác) | 32.112 | +0,0210 [+0,0156; +0,0282] | −0,76 [−1,04; −0,52] | 91,7% |
| 3. Tên đường không có trong tin học | 11.075 | +0,0076 [+0,0041; +0,0119] | −0,38 [−0,68; −0,04] | 8,3% |

  - **Đọc theo luật ghi trước:** ở nhóm không gần trùng và nhóm không phải tin mẫu, ΔR² vẫn ≥ 0,01 (+0,0178; +0,0179), nên **loại khả năng học thuộc**. Nhóm CÓ chỉ chiếm 1,3% và 0,1% phần giảm SSE, nên phần tăng không dồn ở đó. Chỉ có 6 tin mẫu.
  - **Tên đường xuyên phường:** 92% phần giảm SSE nằm ở tin có tên đường đã xuất hiện ở phường khác trong tin học (74% số tin).
    - Ở nhóm này, phần sai số giữa đơn vị giảm 0,0330 → 0,0200; ở nhóm còn lại 0,0386 → 0,0293.
    - **Cách đọc:** phần lớn mức tăng của điểm Ridge là mức giá **theo tên đường, xuyên qua ranh phường** (đường dài như Nguyễn Văn Linh, Phạm Văn Đồng). Mức giá khu vực hiện tại không có cấp này: nó chỉ có quận → phường → đơn vị (đường × phường), nên đơn vị chưa thấy không mượn được giá của cùng con đường ở phường bên cạnh.
    - Điều này hợp lệ trong kịch bản đơn vị chưa thấy, không phải rò rỉ.
    - **Gợi ý cho phiên khai phá (chưa làm):** thêm cấp "tên đường, mọi phường" vào mức giá khu vực có thể lấy được phần này rẻ hơn, không cần văn bản.
  - Nhóm tên đường chưa xuất hiện vẫn có ΔR² +0,0076 [+0,0041; +0,0119]: văn bản còn đóng góp ngoài tên đường.
- **Kiểm trung thực 7e** (phép đo, không tính phép thử; decision_log điểm 350–351; `src/w6/kiem_7e_trung_thuc.py`, `results/w6/7e_kiem_*.csv`, `log_7e_kiem.txt`):
  1. **Quét giá lọt qua chữ** (toàn từ vựng 49.598 cụm):
     - Không cụm nào chứa tỷ, tỉ, triệu, tr, nghìn, ngàn. "củ" có 1 cụm (hệ số 0,057).
     - "giá" có 1.479 cụm. Các cụm nặng nhất là lời quảng cáo không kèm độ lớn ("giá chỉ" −0,62; "giá siêu" −0,39; "giá cực tốt" −0,25), vì số đã che.
     - "thương lượng" có 66 cụm.
     - Số viết bằng chữ chủ yếu là trùng chữ: "tư" trong "đầu tư", "tư vấn"; "năm" trong "lâu năm".
     - 2.339 cụm bị đánh dấu, chiếm 4,1% tổng |hệ số|.
     - Thẻ `<đv>` gộp đơn vị giá (tỷ, triệu, nghìn, vnđ; ty, tr, đồng, đ sau số) và đơn vị diện tích (m², mét vuông; ha, sào, công, mét sau số).
  2. **Bỏ mọi cụm ở mục 1 rồi chạy lại 7e-txt:** ΔR² so với v7 **+0,0172 [+0,0128; +0,0226]** (7e-txt +0,0173); ΔMdAPE −0,52 điểm. Ngưỡng ghi trước là 0,0143, nên **không thấy rò rỉ giá**.
  3. **Phép giả** (xáo văn bản giữa các tin, cùng pipeline 7e-txt): ΔR² **+0,0004 [−0,0001; +0,0010]**; ΔMdAPE +0,02 điểm. Đạt (|ΔR²| ≤ 0,002): mức tăng của 7e không đến từ cách dựng pipeline.
- **Hiệu phần giữa / phần trong của 7e − v7, có KTC** (decision_log điểm 352–353; `results/w6/7e_phan_ra_hieu.csv`; bộ rút mẫu T11b; assert G + T = Σr² và mỗi `unit_cv` một nhóm đều qua):
  - Δgiữa **−0,0119 [−0,0161; −0,0084]**; Δtrong **−0,0060 [−0,0081; −0,0040]**.
  - Cả hai phần đều giảm. Phần giữa giảm gấp khoảng 2 lần phần trong.
- **PT "mức giá theo tên đường"** (2 PT; số phép thử 81 → 83; `results/w6/7e_te_duong*.csv`):
  - Cột `te_duong` = mức phường + hiệu ứng tên đường (bỏ phường), co bằng `_shrink`, lồng 5 fold trong theo nhóm đơn vị. Tin chỉ định vị tới phường để NaN.

| Phép | R² | ΔR² [KTC 95%] | ΔMdAPE | Δgiữa [KTC] | Δtrong [KTC] | Kết luận |
|---|---|---|---|---|---|---|
| (a) v7 + te_duong − v7 | 0,8469 → 0,8481 | +0,0012 [−0,0002; +0,0027] | −0,02 | −0,0017 [−0,0032; −0,0004] | +0,0005 [−0,0000; +0,0009] | không phân biệt được với 0 |
| (b) v8 + te_duong − v8 | 0,8648 → 0,8654 | +0,0005 [−0,0001; +0,0012] | +0,02 | −0,0008 [−0,0013; −0,0002] | +0,0002 [−0,0002; +0,0006] | không phân biệt được với 0 |

  - **Đọc (a):** mức giá theo tên đường chỉ lấy lại khoảng **7%** mức tăng của 7e-txt (+0,0012 so với +0,0173).
  - **Đọc (b):** thêm `te_duong` vào v8 gần như không thêm gì, nên văn bản đã chứa phần nhỏ này.
  - **Đính chính cách đọc ở phép đo nhóm 3** (điểm 349): câu "phần lớn mức tăng của điểm Ridge là mức giá theo tên đường, xuyên qua ranh phường" **không đứng được**.
    - Việc 92% phần giảm SSE nằm ở tin có tên đường xuất hiện ở phường khác chỉ là tương quan. Nhóm này chiếm 74% số tin, phần lớn ở khu trung tâm và ven biển.
    - Mức giá theo tên đường dựng trực tiếp chỉ thêm +0,0012.
    - Văn bản mang thông tin khác: tên khu, gần biển, mô tả tài sản. Gợi ý "thêm cấp tên đường cho phiên khai phá" vì vậy có kỳ vọng thấp.
- **Độ bền 7e − v7** (spec 7e mục 5; `results/w6/7e_ben.csv`; v7 chạy lại ở từng lần chia):

| Lần chia | R² v7 → 7e | ΔR² [KTC 95%] | ΔMdAPE (điểm %) |
|---|---|---|---|
| s42 (phép chính) | 0,8469 → 0,8648 | +0,0179 [+0,0134; +0,0233] | −0,61 |
| s43 | 0,8441 → 0,8627 | +0,0186 [+0,0146; +0,0231] | −0,68 |
| s44 | 0,8444 → 0,8647 | +0,0203 [+0,0158; +0,0258] | −0,78 |
| s45 | 0,8451 → 0,8617 | +0,0166 [+0,0130; +0,0207] | −0,66 |
| s46 | 0,8468 → 0,8627 | +0,0159 [+0,0126; +0,0195] | −0,69 |

  - **Kết quả:** trung bình s43–s46 **+0,0179** (nhỏ nhất +0,0159). KTC > 0 ở 4/4 lần chia; ΔR² ≥ 0,005 ở 4/4. Mức tăng không phụ thuộc lần chia s42.
  - **Điểm Ridge s42–s46 đã lưu:** `cache/w6/7e_diem_ridge__fold_don_vi_s4{2..6}.parquet`, kèm `.json` md5 (không vào git).
    - Với s42, điểm tính lại cho 7e lệch 0 so với OOF đã lưu.

### AD4. Gộp khai phá vào v8: v9 = v8 + T06 + T07 + T08 (1 QĐ + 3 PT; decision_log điểm 354–355; `src/w6/w6_gop_phep_thu.py`, `w6_gop_lib.py`; `results/w6/gop*.csv`, `log_gop.txt`)

- **Nguồn:** phiên khai phá rộng đêm 25/11 (`experiments/khai_pha/BAO_CAO_KHAI_PHA.md`; nền v7): 41 ý sàng lọc, 10 đủ chuẩn, 3 đề xuất giữ. Đây là khám phá, không tính vào số phép thử.
- **Chuyển code:** T06–T08 lấy nguyên văn bằng `ast` từ mã khai phá. v7 + từng ý qua code mới lệch 0 so với OOF của khai phá; v8 lệch 0 so với OOF 7e.
- **Phép so với v8** (s42, V6_PARAMS, bootstrap theo cặp 1.000 lần theo nhóm đơn vị; MAE theo triệu đồng/m²; MdAPE, PPE theo điểm %):

| Phép | Loại | R² | ΔR² [KTC 95%] | ΔMdAPE [KTC] | ΔMAE [KTC] | ΔPPE10 [KTC] | ΔPPE20 [KTC] | Kết luận |
|---|---|---|---|---|---|---|---|---|
| v9 = v8 + T06 + T07 + T08 | QĐ | 0,8648 → 0,8677 | **+0,0028 [+0,0014; +0,0043]** | −0,08 [−0,19; +0,05] | −0,28 [−0,44; −0,13] | +0,13 [−0,25; +0,49] | +0,20 [−0,18; +0,59] | **KHÔNG GIỮ** (< 0,005) |
| v8 + T06 (TF-IDF → SVD 64) | PT | 0,8665 | +0,0017 [+0,0008; +0,0026] | −0,04 [−0,14; +0,08] | −0,12 [−0,21; −0,03] | +0,02 [−0,33; +0,35] | +0,05 [−0,24; +0,35] | có đóng góp |
| v8 + T07 (Ridge, mục tiêu phần dư trong đơn vị) | PT | 0,8653 | +0,0005 [−0,0005; +0,0015] | −0,03 [−0,13; +0,08] | −0,02 [−0,13; +0,11] | +0,05 [−0,28; +0,38] | −0,01 [−0,30; +0,28] | không phân biệt được với 0 |
| v8 + T08 (Ridge tiêu đề) | PT | 0,8656 | +0,0008 [−0,0001; +0,0018] | +0,01 [−0,08; +0,12] | −0,09 [−0,18; −0,00] | +0,07 [−0,23; +0,37] | −0,08 [−0,35; +0,18] | không phân biệt được với 0 |

- **Phân rã giữa/trong đơn vị (G*, hiệu so với v8, KTC):**

| Phép | Δgiữa | Δtrong |
|---|---|---|
| v9 | −0,0003 [−0,0012; +0,0006] | −0,0026 [−0,0036; −0,0016] |
| v8 + T06 | −0,0007 [−0,0013; −0,0002] | −0,0010 [−0,0016; −0,0003] |
| v8 + T07 | +0,0010 [+0,0004; +0,0017] | −0,0015 [−0,0023; −0,0008] |
| v8 + T08 | −0,0003 [−0,0009; +0,0003] | −0,0005 [−0,0011; +0,0001] |

- **Kết luận:**
  - Ba ý khai phá trên nền v7 cho +0,0077 / +0,0076 / +0,0116. Trên nền v8 chỉ còn +0,0017 / +0,0005 / +0,0008, gộp lại +0,0028. Điểm Ridge của 7e đã chứa phần lớn thông tin từ vựng mà ba ý này khai thác.
  - v9 không qua luật giữ (cần ≥ 0,005). **v8 là mô hình cuối nhà đất.** Số phép thử: **87**.
  - Phần cải thiện còn lại của v9 nằm ở trong đơn vị. T07 đúng cơ chế ở phần trong (−0,0015), nhưng làm phần giữa kém đi (+0,0010).
  - Ước đoán ghi trước "+0,002 đến +0,005" đúng. "Chủ yếu từ T07" sai: T06 đóng góp nhiều nhất.
  - Các phép kiểm chỉ chạy khi giữ (quét giá tiêu đề, phép giả, độ bền) không chạy.

### AD5. TP. HCM h8 = h7 + cấu hình 7e (1 QĐ; decision_log điểm 357–358; `src/w6/w6_h8_phep_thu.py`; `results/w6/h8*.csv`, `log_h8.txt`)

- Phần CV TP. HCM, 256.354 tin, 6.504 nhóm đơn vị; `fold_don_vi_s42`. Mốc h7 chạy lại lệch 0.

| Phép | R² | ΔR² [KTC 95%] | ΔMdAPE | ΔMAE (triệu/m²) | ΔPPE10 | ΔPPE20 | Δgiữa | Δtrong |
|---|---|---|---|---|---|---|---|---|
| h8 − h7 | 0,8004 → 0,8415 | **+0,0411 [+0,0373; +0,0450]** | −1,49 [−1,64; −1,35] | −3,82 [−4,16; −3,51] | +3,00 [+2,70; +3,32] | +4,18 [+3,85; +4,52] | −0,0085 [−0,0101; −0,0069] | −0,0326 [−0,0351; −0,0304] |

- Riêng điểm Ridge: R² 0,7474.
- **Trạng thái: qua luật giữ nhưng CHƯA thành bậc cuối.** ΔR² vượt 0,02 (gấp đôi cận trên ước đoán). Theo điều khoản của 7e, phải kiểm rò rỉ trước. Điều khoản này bị sót ở khai báo điểm 357.
- Khác Đà Nẵng: ở TP. HCM, 79% mức giảm sai số nằm ở phần trong đơn vị. Ở Đà Nẵng (7e − v7), phần giữa giảm nhiều hơn phần trong.
- **Kiểm rò rỉ (điểm 359–360):** cổng che số: chữ số 0, đơn vị rõ 0; lóng ngay sau `<số>` 17.699 văn bản (6,9%), phần lớn là "vuông vức" (hình dạng lô).
- **Giới hạn (điểm 361):** **906 tin (0,35%) có lóng giá** ngay sau `<số>` (tỏi 636, củ 183, k 78, lít 11) mà lớp che không che. Ứng viên thay thế h8s loại các cụm này khỏi từ vựng TF-IDF; vector văn bản của h7 vẫn nhúng từ văn bản còn các từ này.

#### AD5b. h8s: h8 bỏ cụm lóng giá khỏi từ vựng (1 QĐ; decision_log điểm 361–363; `src/w6/w6_h8s.py`; `results/w6/h8s*.csv`, `log_h8s.txt`)

- **Kiểm A (phép đo):**
  - Quét từ vựng h8s: 0 cụm số liền đơn vị giá; cụm có đơn vị giá 0,35% tổng |hệ số|.
  - Gần trùng 1.920 tin: nhóm KHÔNG +0,0410, nhóm CÓ chiếm 0,8% phần giảm SSE.
  - Tin mẫu 69 tin: nhóm KHÔNG +0,0411.
  - 906 tin lóng giá chiếm 0,01% phần giảm SSE.
  - → Loại khả năng học thuộc và rò rỉ qua lóng giá.

| Phép | R² | ΔR² [KTC 95%] | ΔMdAPE | ΔMAE (triệu/m²) | ΔPPE10 | ΔPPE20 | Δgiữa | Δtrong | Kết luận |
|---|---|---|---|---|---|---|---|---|---|
| h8s − h7 (QĐ) | 0,8004 → 0,8414 | **+0,0410 [+0,0373; +0,0450]** | −1,50 [−1,65; −1,35] | −3,82 [−4,15; −3,51] | +3,05 [+2,74; +3,36] | +4,16 [+3,82; +4,49] | −0,0084 [−0,0100; −0,0068] | −0,0326 [−0,0351; −0,0304] | **GIỮ** (phép giả đạt) |
| h8s − h8 (mô tả) | 0,8415 → 0,8414 | −0,0000 [−0,0002; +0,0001] | −0,00 | −0,00 | +0,05 | −0,02 | | | |
| h8s-giả − h7 (phép giả) | 0,8004 → 0,8002 | −0,0002 [−0,0005; +0,0000] | | | | | | | đạt |

- **Bậc cuối TP. HCM = h8s.** Số phép thử 89.
- **Kết luận:** ở TP. HCM, điểm Ridge từ vựng thêm +0,041. Mức này gấp hơn 2 lần ở Đà Nẵng (+0,018). 79% phần giảm nằm trong đơn vị.
  - Một cách giải thích: h7 không có tọa độ, OSM hay ảnh, nên văn bản còn nhiều thông tin chưa dùng.
  - Văn bản đã xáo không thêm gì, và bỏ 42 cụm lóng giá không đổi kết quả.
- **Tốc độ (điểm 362):** điểm Ridge tính bằng TF-IDF nhanh, khớp tuyệt đối với cách cũ (lệch 0). Mỗi fold mất khoảng 2 phút, so với 10–12 phút trước.

### AD6. SHAP v8 (phép đo; decision_log điểm 364; `src/w6/w6_shap_v8.py`; `results/w6/shap_v8_*.csv`; hình `figures/_nhap_w4/fig_w6_shap_v8_tam_quan_trong.png`, `fig_w6_shap_v8_phu_thuoc.png`)

- 5 mô hình fold v8 học lại từ điểm Ridge đã lưu: dự đoán khớp OOF 7e lệch 0. TreeSHAP của LightGBM; tổng SHAP + hằng số khớp dự đoán (lệch ≤ 7e-14).
- **|SHAP| trung bình (thang log giá/m²), 8 đầu:** điểm văn bản 0,273; tháng đăng tin 0,071; mức giá phường 0,059; độ rộng đường 0,056; khoảng cách tới trung tâm (gần nhất trong đơn vị) 0,056; diện tích 0,038; số điểm du lịch trong 500 m 0,034; số tầng 0,030. 32 thành phần PCA văn bản cộng lại 0,086.
- **Đọc:** điểm Ridge gánh phần lớn thông tin vị trí và tài sản, nên mức giá phường còn đứng thứ ba. Tháng đăng tin có ảnh hưởng lớn và tăng đều theo tháng (SHAP từ khoảng −0,2 ở 6/2025 lên +0,1 ở 3/2026). Đây là xu hướng giá rao trong mẫu, cần lưu ý khi đọc tập khóa (cùng khoảng thời gian).
- **13 cờ điều chế (SHAP trung bình khi cờ = 1, quy ra %):** thang máy +1,71% (1.235 tin); lô góc / hai mặt tiền +1,03% (10.209); kinh doanh +0,29%; hẻm xe hơi −2,01% (4.621); cần bán gấp −0,45%; nhà nát / đất trống −0,43%; các cờ khác |%| < 0,35%. Hầu hết tác động nhỏ vì điểm Ridge đã chứa cùng thông tin.

### AD7. PT 7e − v7 ở kịch bản chia ngẫu nhiên (1 PT; decision_log điểm 365, 372; `src/w6/w6_7e_ngau_nhien.py`)

| Kịch bản | R² v7 → 7e | ΔR² [KTC 95%] | ΔMdAPE | Δgiữa | Δtrong |
|---|---|---|---|---|---|
| Đơn vị chưa thấy (chính, s42) | 0,8469 → 0,8648 | +0,0179 [+0,0134; +0,0233] | −0,61 | −0,0119 | −0,0060 |
| Chia ngẫu nhiên (fold_ngau_nhien) | 0,8875 → 0,8972 | +0,0097 [+0,0080; +0,0116] | −0,26 [−0,39; −0,12] | −0,0014 [−0,0019; −0,0009] | −0,0083 [−0,0102; −0,0066] |

- Giả thuyết ghi trước (ΔR² ≤ +0,009) **bị bác, sát ngưỡng**. Mức tăng còn 54% so với kịch bản chính.
- **Cơ chế rõ:** khi đơn vị đã có trong tập học, phần giữa đơn vị của văn bản gần như mất (−0,0014 so với −0,0119); phần trong đơn vị lớn hơn. Ở kịch bản chính, văn bản chủ yếu thay cho thông tin vị trí của đơn vị chưa thấy. Số phép thử 90.

### AD8. Hà Nội bản 2 (1 QĐ; decision_log điểm 366–375; `src/w6/hn_*.py`; `results/w6/hn/`)

- **Phễu:** 1.140.542 → 268.739 tin (nhà 226.528, đất 42.211). Không chạm điểm dừng: sai thành phố 289 tin (0,056%), chạm trần giá/m² 457 tin (0,089%). Mẫu (c) 30 tin: 24 khớp, 4 không rõ, 2 khác phường cùng quận, 0 khác thành phố.
- **Tập khóa:** 41.458 tin (15,4%), 3.233 nhóm đơn vị, md5 2956f1d5a9511aff6ead8332c059e5a0; phần CV 227.281 tin.

| Bậc | R² | MdAPE | Phần giữa đơn vị (G*) |
|---|---|---|---|
| hn_nen (H2 + mức giá khu vực, V6_PARAMS) | 0,7508 | 17,72% | 18,3% |
| **hn_7e (bậc cuối)** | 0,8142 | 14,82% | 12,9% |

- **hn_7e − hn_nen: +0,0634 [+0,0532; +0,0764]**; ΔMdAPE −2,90 [−3,19; −2,63]; ΔMAE −11,09 [−12,80; −9,74] triệu/m²; ΔPPE10 +5,38; ΔPPE20 +7,77. Δgiữa −0,0217; Δtrong −0,0417.
- **Kiểm rò rỉ đạt:** quét từ vựng sạch (0 cụm số liền đơn vị giá); gần trùng 261 tin và tin mẫu 53 tin chiếm 0% phần giảm SSE; phép giả +0,0000 [−0,0006; +0,0009].
- **Đặt cạnh:** mức tăng từ văn bản lớn dần khi nền nghèo vị trí: Đà Nẵng +0,018 (nền có tọa độ, OSM, PCA văn bản), TP. HCM +0,041 (nền có PCA văn bản, không tọa độ), Hà Nội +0,063 (nền không văn bản, không tọa độ). Không so thẳng R² giữa thành phố (phương sai y: Hà Nội 0,477).
- **Giới hạn:** độ chính xác regex chưa đo trên Hà Nội (R-a); 306 tin lóng giá (0,13%), cụm lóng giá đã loại khỏi từ vựng; không có phép gần trùng theo vector.
- **Giới hạn (điểm 378):** mẫu (c) kiểm khóa vị trí chỉ có một lượt đọc, do LLM làm từ hiểu biết sẵn có, không tra bản đồ và không có người đọc chéo. Với 30 tin, phép kiểm chỉ bắt được lỗi khóa vị trí khá phổ biến (vài phần trăm trở lên).

### Giới hạn bổ sung sau đóng băng (decision_log điểm 377)
- Chưa xem lại vì sao giá trị hợp nhất (cột gốc trước, LLM bổ sung) khớp nhãn kém hơn regex đứng riêng. Không làm vì phiên khai phá 41 ý cho thấy phần đặc trưng bảng đã bão hòa; kỳ vọng thấp. **Cập nhật (điểm 394):** đã phân tích sau (chỉ đếm, `docs/w6/HOP_NHAT_VS_REGEX.md`): 29/37 ca lệch là cột gốc có giá trị mà mô tả không nhắc (lỗi đo của nhãn chỉ đọc mô tả); mâu thuẫn thật 5/37 ca ở 3/50 tin; cận trên tin CV có ít nhất một đặc trưng cột gốc lệch regex 9,73%.
- Không sửa và kiểm riêng từng cột ảnh. Giá trị của ảnh đã được đo ở 2a và trên đường cong độ thưa; ảnh trùng phần lớn thông tin với tọa độ.

### AD9. Chung cư: c3_7e − c3 (1 QĐ; decision_log điểm 382, 384, 385; `src/w6/cc_che.py`, `src/w6/cc_7e.py`; `results/w6/cc/`)

| | R² | MdAPE |
|---|---|---|
| c3 (bậc cuối) | 0,1982 | 18,59% |
| c3_7e (chỉ mô tả) | 0,2719 | 17,81% |

- **ΔR² +0,0737 [+0,0125; +0,1701]**; ΔMdAPE −0,77 [−2,44; +0,56]; ΔMAE −0,65 [−1,93; +0,48] triệu/m². Vượt cận trên ước đoán (+0,05).
- Kiểm rò rỉ:
  - quét từ vựng đạt (0 cụm giá; cụm mạnh nhất là tên dự án, mỗi tên chỉ nằm trong một fold);
  - gần trùng và tin mẫu: 0 tin;
  - **phép giả −0,0033 [−0,0354; +0,0258], không đạt luật |ΔR²| ≤ 0,002** → không giữ.
- **Bậc cuối chung cư: c3.** c3_7e chấm trên tập khóa chỉ để mô tả. Đã cam kết trước: kết quả đó không dùng để đổi bậc cuối.
- **Giới hạn:** với 58 dự án, phép giả không đủ nhạy (KTC khoảng ±0,03). Số phép thử 92.

### AD10. Khoảng dự đoán T0, U0 cho v8 (phép đo; decision_log điểm 381, 387; phần nhà đất của `src/w6/cham_tap_khoa.py`; `results/w6/thu/cham_nd_khoang_T0_U0.csv`)

Phần CV, 5 fold s42 (43.187 tin), KTC theo nhóm đơn vị; cùng cách với v6 (phương án A).

| Mô hình | Biến thể | Mức | Độ phủ [KTC] | Hụt dưới / trên | Độ rộng trung vị (% giá) | Winkler |
|---|---|---|---|---|---|---|
| v6 | T0 | 90% | 83,7% [82,3; 85,0] | 7,6% / 8,7% | 67,7% | 1,370 |
| v6 | U0 | 90% | 90,9% [89,9; 91,8] | 4,5% / 4,6% | 92,8% | 1,317 |
| v8 | T0 | 90% | 85,5% [84,4; 86,6] | 6,8% / 7,7% | 65,8% | 1,210 |
| v8 | U0 | 90% | 90,7% [89,8; 91,6] | 4,7% / 4,6% | 82,7% | 1,184 |
| v6 | T0 | 80% | 70,7% [69,1; 72,3] | 13,9% / 15,5% | 45,9% | 1,038 |
| v6 | U0 | 80% | 81,2% [79,9; 82,6] | 9,5% / 9,3% | 63,2% | 1,009 |
| v8 | T0 | 80% | 73,0% [71,7; 74,3] | 13,0% / 14,0% | 45,6% | 0,928 |
| v8 | U0 | 80% | 81,4% [80,2; 82,6] | 9,3% / 9,2% | 57,9% | 0,914 |

- **U0 vẫn phủ đúng mức danh nghĩa với v8, và hẹp hơn v6:** ở 90%, độ rộng trung vị 82,7% so với 92,8% giá đoán. T0 vẫn phủ thiếu (85,5% ở mức 90%), nhưng thiếu ít hơn v6.
- Điểm Ridge của mô hình trong tính bằng đường nhanh; ở cả 5 fold, điểm Ridge v8 theo đường nhanh trùng `w6_7e_lib`, lệch 0. Các mục cũ của phần nhà đất giữ nguyên số (lệch 0).

### AD11. A1: v6, v7, v8 ở kịch bản tin tương lai (1 PT; decision_log điểm 389, 391; `src/w6/w6_tuong_lai_v8.py`; `results/w6/tuong_lai/`)

Học đến 12/2025, kiểm tra từ 01/2026. Bản đính chính bỏ 272 tin có bản sao ở phần học, còn 11.273 tin. v6 tính lại khớp OOF gốc, lệch 0.

| Mô hình | R² | MdAPE | PPE10 | PPE20 |
|---|---|---|---|---|
| v6 | 0,8818 | 11,41% | 45,4% | 73,1% |
| v7 | 0,8807 | 11,93% | 43,1% | 71,9% |
| v8 | 0,8895 | 11,55% | 44,7% | 73,2% |

- **v8 − v7 +0,0087 [+0,0060; +0,0121]** (trong ước đoán +0,005 đến +0,012); v8 − v6 +0,0077 [+0,0040; +0,0124]; v7 − v6 −0,0010 [−0,0031; +0,0013].
- **MdPE theo tháng:** cả ba mô hình đoán thấp, tăng dần theo tháng (v8: −2,8% tháng 1, −3,4% tháng 2, −5,2% tháng 3/2026). Mô hình học đến 12/2025 không theo kịp giá rao tăng; văn bản không sửa được.

### AD12. A2: Shapley của 4 dạng vị trí trên nền L0 (mô tả, cấu hình rẻ; decision_log điểm 390, 392; `src/w6/w6_shapley_vi_tri.py`; `results/w6/shapley/`)

Cấu hình rẻ (V6_PARAMS, 400 cây, learning_rate 0,05) cho cả 16 tổ hợp. Kiểm: L0 và K5 bản rẻ cùng chiều với 2a.

| Dạng | Chính: Shapley [KTC] | Tỉ lệ | Phường chưa thấy: Shapley [KTC] | Tỉ lệ |
|---|---|---|---|---|
| K1 mức giá khu vực | +0,088 [+0,083; +0,095] | 22,9% | −0,004 [−0,085; +0,098] | −0,8% |
| K2 tọa độ | +0,097 [+0,092; +0,103] | 25,2% | +0,127 [+0,087; +0,167] | 30,8% |
| K3 OSM (53 cột) | +0,105 [+0,096; +0,113] | 27,2% | +0,176 [+0,111; +0,239] | 42,8% |
| K4 ảnh (55 cột) | +0,095 [+0,089; +0,102] | 24,7% | +0,112 [+0,049; +0,156] | 27,3% |
| Tổng vị trí v(K1234) | +0,385 | | +0,411 | |
| Phần trùng (Σ đứng riêng − tổng) | +1,084 [+1,025; +1,148] | | +0,611 [+0,425; +0,912] | |

- **Kịch bản chính:** mỗi dạng đứng riêng đã gần đủ (+0,34 đến +0,38), nên phần trùng rất lớn và bốn dạng chia gần đều.
- **Phường chưa thấy:** mức giá khu vực mất hết giá trị; OSM đóng góp lớn nhất. KTC rộng (47 phường).
- Shapley chỉ là cách chia mô tả, không phải đóng góp nhân quả.
- **So cấu hình (điểm 393):** trên 6 mô hình có cả hai bản (L0, K1–K5, hai kịch bản), R² bản rẻ lệch cấu hình của 2a (`PARAMS_V4`) tối đa 0,0059, dưới ngưỡng 0,01, nên giữ bản rẻ.

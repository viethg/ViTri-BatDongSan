# Đặc tả C: phần sai số trong đơn vị — sàn nhiễu (C1) và vị trí vi mô (C2)

Ngày 15/11/2026. Đọc `docs/w2/specs/00_quy_uoc_chung.md` trước. Khai báo trước: `decision_log.md` mục 15/11/2026. Hướng C được người dùng duyệt ngày 15/11/2026.

Bối cảnh: 77% sai số bình phương của v6 nằm giữa các tin trên cùng một đoạn đường (`results_summary.md` mục Y1). Đặc tả này đo hai thứ:
- **C1:** bao nhiêu trong phần đó là nhiễu của giá rao, không mô hình nào học được.
- **C2:** vị trí ở thang dưới con đường (mặt tiền hay trong kiệt/hẻm, hẻm rộng bao nhiêu, vào sâu bao nhiêu) quyết định giá đến mức nào. Đây là trụ cột của hướng C và là hình chủ lực H3 của báo cáo.

Không thuộc đặc tả này: nhúng văn bản có che số (C3). C3 chỉ viết sau khi có kết quả C1 và C2.

Thứ tự làm: C2.1 → C2.2 → C1 → C2.3 → C2.4. (C1 dùng lớp vị trí của C2.1.)

---

## Phần C2.1. Phân loại vị trí vi mô từ tiêu đề và mô tả

Script `src/w2/g2_c_vi_tri.py`; hàm thuần `phan_loai_vi_tri(tieu_de, mo_ta)` có phép thử.

### Đầu ra cho mỗi tin

| Cột | Giá trị |
|---|---|
| `vi_tri` | `MT` (nằm trên mặt tiền con đường của đơn vị), `KIET` (nằm trong kiệt/hẻm/ngõ), `KHONG_RO` |
| `do_sau_hem_m` | Khoảng cách từ tài sản ra mặt tiền hoặc đường chính, mét; trống nếu không ghi |
| `do_rong_hem_m` | Bằng `road_width` (cột hợp nhất đã có) khi `vi_tri == "KIET"`; trống trong các trường hợp khác |
| `vi_tri_nguon` | Luật nào đã quyết định (để kiểm) |

Lưu `data/interim/vi_tri_vi_mo_p1.parquet`, đủ 51.511 dòng theo thứ tự `scope_row` (đặc trưng phải có cho mọi tin để về sau chấm được tập kiểm tra cuối). **Mọi thống kê, mẫu in và mẫu đọc tay chỉ lấy từ phần CV.**

### Luật, theo thứ tự ưu tiên

Văn bản đưa về NFC, chữ thường. Xét tiêu đề trước; tiêu đề không quyết định được thì xét mô tả.

1. Có cụm "cách mặt tiền / cách MT / cách đường chính / cách đường lớn / cách trục chính … X m" → `KIET`, `do_sau_hem_m = X` (chỉ nhận 3 ≤ X ≤ 500).
2. Có địa chỉ dạng kiệt của Đà Nẵng: `K` hoặc `H` liền số, có thể kèm `/số` (ví dụ "K123/45 Lê Duẩn", "H12/3") → `KIET`.
3. Có "mặt tiền kiệt", "mặt kiệt", "mặt tiền hẻm", "2 mặt kiệt" → `KIET` (mặt tiền của kiệt, không phải của đường).
4. Có từ kiệt/hẻm/ngõ/ngách, **trừ** khi từ đó chỉ mô tả lối phụ: "kiệt sau", "kiệt hông", "kiệt bên hông", "phía sau là kiệt", "kiệt thoát hiểm", "hẻm hậu" → `KIET`.
5. Có "mặt tiền / mặt phố / MT" và không rơi vào luật 1–4 → `MT`. Riêng "gần mặt tiền", "sát mặt tiền", "sau lưng mặt tiền", "ra mặt tiền" không tính là `MT`.
6. Còn lại → `KHONG_RO`.

Không cố xử lý mọi trường hợp. Mơ hồ thì để `KHONG_RO`.

### Phép thử bắt buộc (`--kiem`)

| Văn bản | `vi_tri` | Độ sâu |
|---|---|---|
| "nhà cách mặt tiền 15m , kiệt 5m ôtô thông" | KIET | 15 |
| "cách mt 30m thẳng" | KIET | 30 |
| "Bán nhà 3 tầng kiệt ô tô" | KIET | — |
| "bán nhà kiệt hải phòng 40m2 thông đường lê duẩn mới xây" | KIET | — |
| "K123/45 Trần Cao Vân, nhà 2 tầng" | KIET | — |
| "lô góc 2 mặt kiệt thoáng" | KIET | — |
| "nhà 2 tầng mặt tiền kiệt 5m" | KIET | — |
| "hẻm xe hơi, cách đường chính 50 mét" | KIET | 50 |
| "kiệt thông ra mặt tiền Lê Duẩn" | KIET | — |
| "nhà mặt tiền đường Nguyễn Văn Linh, kinh doanh" | MT | — |
| "đất mặt tiền đường 7m5" | MT | — |
| "nhà MT, phía sau là kiệt thoát hiểm" | MT | — |
| "nhà 2 mặt tiền trước sau, kiệt hông 2m" | MT | — |
| "đất nền đường bê tông 5m, gần chợ" | KHONG_RO | — |
| "nhà gần mặt tiền Điện Biên Phủ" | KHONG_RO | — |
| "cách biển 500m, đường 7m5" | KHONG_RO | — (khoảng cách tới biển không phải độ sâu hẻm) |
| "cách mặt tiền 2km" | KHONG_RO | — (ngoài khoảng hợp lệ) |

### In ra

Bảng chéo `vi_tri` × (Nhà, Đất); so với cờ cũ (`co_kiet`, `co_mat_tien`); tỉ lệ có độ rộng hẻm và có độ sâu trong lớp `KIET`; số đơn vị có từ 2 tin `MT` và từ 2 tin `KIET`, theo quận.

Số tham chiếu từ cờ cũ, phần CV (đếm ngày 15/11/2026, để đối chiếu, không phải mục tiêu):

| Nhóm theo cờ cũ | Số tin | % |
|---|---:|---:|
| Chỉ nhắc mặt tiền | 20.320 | 47,1 |
| Chỉ nhắc kiệt/hẻm | 4.889 | 11,3 |
| Nhắc cả hai | 4.294 | 9,9 |
| Không nhắc | 13.684 | 31,7 |

- Độ rộng đường có giá trị ở 63,5% tin chỉ nhắc kiệt (3.103 tin; trung vị 4,0 m, tứ phân vị 3–5 m).
- 337/3.060 đơn vị có từ 2 tin chỉ-kiệt và từ 2 tin chỉ-mặt-tiền; chúng chứa 4.280 tin chỉ-kiệt và 7.766 tin chỉ-mặt-tiền. Theo quận (đơn vị; tin kiệt): Hải Châu 72; 777. Sơn Trà 72; 865. Thanh Khê 61; 960. Ngũ Hành Sơn 50; 740. Liên Chiểu 42; 693. Cẩm Lệ 25; 199. Hòa Vang 15; 46.
- Một regex thô tìm "cách mặt tiền/đường chính X m" khớp 874 tin (2,0%), trong đó 702 tin có nhắc kiệt; X trung vị 50 m. Regex này chưa kiểm độ chính xác.

## Phần C2.2. Kiểm độ chính xác của bộ phân loại

1. Rút 150 tin phần CV, seed 42: 50 tin mỗi lớp dự đoán (`MT`, `KIET`, `KHONG_RO`). Không lấy tin đã có trong các file đọc tay cũ của `results/w2/audit/`.
2. Ghi `results/w2/audit/g2_vi_tri_doc.txt` (id, tiêu đề, mô tả) và `results/w2/audit/g2_vi_tri_nhan.csv` (id và các cột nhãn để trống: `vi_tri_nhan`, `do_rong_nhan`, `do_sau_nhan`, `ghi_chu`). **Hai file này không chứa kết quả của regex**, thứ tự tin xáo ngẫu nhiên. Kết quả của regex cho 150 tin này lưu riêng ở `results/w2/audit/g2_vi_tri_khoa.csv` (id, lớp dự đoán, độ rộng, độ sâu) để chấm ở bước 4; người đọc nhãn không mở file này.
3. Gán nhãn: do một phiên đọc độc lập thực hiện (không thấy kết quả regex, không phải phiên đã viết regex). Người dùng kiểm lại 30 tin rút ngẫu nhiên (seed 42); báo tỉ lệ đồng thuận. **Người viết code không tự gán nhãn.** Dừng ở bước này và báo để người dùng sắp xếp việc đọc.
4. Sau khi có nhãn, script `src/w2/g2_c_vi_tri_kiem.py` tính:

| Chỉ số | Ngưỡng đặt trước |
|---|---|
| Độ đúng của lớp `MT` (trong 50 tin regex gán `MT`, bao nhiêu có nhãn `MT`) | ≥ 90% (≥ 45/50) |
| Độ đúng của lớp `KIET` | ≥ 90% |
| Độ rộng hẻm lệch không quá 0,5 m, trên các tin `KIET` có cả hai giá trị | ≥ 80% |
| Độ sâu lệch không quá max(5 m; 20%), trên các tin có cả hai | ≥ 80% (chỉ báo nếu có từ 15 tin) |
| Trong 50 tin `KHONG_RO`: bao nhiêu thật ra là `MT`, bao nhiêu là `KIET` | Chỉ báo cáo |

5. Không đạt: sửa regex **một lần**, rút mẫu **mới** (seed 43, không trùng mẫu cũ), kiểm lại. Tối đa hai vòng. Sau hai vòng vẫn không đạt: dừng, báo ma trận nhầm lẫn; C2.3 khi đó chỉ chạy nếu người dùng đồng ý, và mọi hệ số phải kèm hiệu chỉnh ở mục R7.
6. Lưu ma trận nhầm lẫn `results/w2/g2_c_vi_tri_nham_lan.csv`.

## Phần C1. Sàn nhiễu của giá rao

Script `src/w2/g2_c_san_nhieu.py`. Không học mô hình nào.

### Đại lượng cần kẹp

σ²_tin = phương sai của ln(giá rao/m²) của **cùng một tài sản, cùng một thời điểm**, nếu nó được rao nhiều lần độc lập (người rao khác nhau, lúc nhập khác nhau). Không mô hình nào dùng đặc điểm tài sản giảm được phần này.

Mốc so sánh W = phương sai sai số trong đơn vị của v6 = tổng bình phương của (r − trung bình r của đơn vị) chia (n − số đơn vị), với r là sai số OOF của v6 ở s42. In W.

### Khử xu hướng tháng (dùng cho cả hai phép đo)

- Hồi quy trên phần CV: y theo hiệu ứng cố định đơn vị (`unit_cv`) + biến giả tháng (`thang_idx`, tháng đầu làm gốc) + `ln_area` × nhà/đất + biến giả loại hình. Ước bằng phép trừ trung bình theo đơn vị rồi bình phương nhỏ nhất.
- τ_m = hệ số của tháng m. In bảng τ_m kèm sai số chuẩn theo cụm `nhom_don_vi`.
- Bản kiểm độ nhạy: ước τ riêng cho nhà và cho đất.
- Giá đã khử xu hướng: y* = y − τ_m. Với tin gốc trước khử trùng lặp, tháng lấy từ ngày đăng của chính tin đó.

### Phép đo L: tin đăng lại của cùng tài sản → **cận dưới** của σ²_tin

- Mẫu: tài sản phần CV như phép 4 của `src/w2/g2_do_re.py` (nhóm tài sản có mọi tin được giữ thuộc phần CV; thành viên là mọi tin gốc trong các nhóm trùng của chúng). Giữ tài sản có tin đầu và tin cuối cách nhau ít nhất 14 ngày. **Giữ cả tài sản không đổi giá.**
- Δ = ln(giá/m² tin cuối) − ln(giá/m² tin đầu) − (τ của tháng cuối − τ của tháng đầu).
- L = ½ × trung bình của Δ².
- Báo ba bản: L chính (khử xu hướng); L không khử xu hướng; L khi bỏ |Δ| > ln 1,5.
- Báo riêng, **không dùng làm cận**: cùng phép tính chỉ trên tài sản có đổi giá. Nhóm này được chọn theo chính kết quả nên không là cận của đại lượng nào.

Vì sao là cận dưới:
- Phần lớn tin đăng lại do cùng một người rao, chép lại giá cũ. Chênh lệch định giá giữa những người rao khác nhau, và việc một người rao lệch thị trường một cách nhất quán, đều bị triệt tiêu trong hiệu.
- Tin đăng lại chỉ được nối khi mô tả hoặc tiêu đề giống hệt. Tin viết lại kèm giá mới không được nối.

Xu hướng thời gian: nếu không khử, mức tăng giá chung của thị trường bị tính nhầm thành nhiễu (ở 762 tài sản đổi giá, 69,7% là tăng; mục Y4). Vì vậy bản chính là bản đã khử.

### Phép đo U: cặp "sinh đôi" khác tài sản trên cùng đường → **cận trên** của σ²_tin

Cặp sinh đôi = hai tin cùng `unit_cv`, khác `nhom_tai_san`, cách nhau không quá 1 tháng, giống nhau theo một trong ba mức:

| Mức | Điều kiện ghép |
|---|---|
| 1 (lỏng) | Cùng loại hình; \|hiệu ln diện tích\| ≤ 0,05 |
| 2 (vừa) | Mức 1 + cùng `vi_tri` (C2.1) + với nhà: cùng số tầng, cả hai có giá trị |
| 3 (chặt) | Mức 2 + mặt tiền cả hai có giá trị và lệch ≤ 0,5 m + độ rộng đường cả hai có giá trị và lệch ≤ 0,5 m + cùng cờ lô góc |

- Ghép 1–1, tất định: trong mỗi đơn vị và mỗi tầng ghép (loại hình, và các điều kiện "cùng" của mức đó), xếp tin theo (`ln_area`, `scope_row`); duyệt từ đầu, hai tin liền nhau thỏa điều kiện thì thành một cặp và cùng bị loại khỏi lượt duyệt tiếp. Mỗi tin vào nhiều nhất một cặp ở mỗi mức.
- Với mỗi mức, tính trên cùng các cặp:
  - U_y = ½ × trung bình của (hiệu y*)²;
  - U_r = ½ × trung bình của (hiệu sai số OOF của v6)².
- Báo: số cặp, số đơn vị, U_y, U_r, theo nhà/đất, kèm khoảng tin cậy bootstrap theo `nhom_don_vi`; và bản bỏ cặp có |hiệu| > ln 5 (nghi lỗi nhập).

Mỗi con số là cận nào:
- Hiệu giữa hai tài sản khác nhau = 2 lần nhiễu + khác biệt thuộc tính chưa ghép (vị trí trong đường, chất lượng nhà, pháp lý…). Vậy **U_y và U_r đều là cận trên của σ²_tin**. Ghép càng chặt, cận càng sát.
- U_r ≤ U_y khi v6 giải thích được một phần khác biệt còn lại trong cặp. **Cận trên dùng để báo cáo là U_r ở mức 3.**
- U_y ở mức 3 cũng xấp xỉ sàn sai số trong đơn vị của mọi mô hình chỉ dùng các thuộc tính đã ghép.
- Giới hạn: cặp sinh đôi chỉ có ở đơn vị nhiều tin và ở khu phân lô đều, nên U không đại diện cho mọi đơn vị. Vì vậy in thêm W tính riêng trên các tin có mặt trong cặp mức 3.

### Bảng kết luận và luật đặt trước

Bảng: W; L (ba bản); U_y và U_r ở ba mức; tỉ số L/W và U_r(mức 3)/W.

| Luật | Điều kiện | Hệ quả |
|---|---|---|
| N1 | L/W ≥ 0,5 | Phần trong đơn vị chủ yếu là nhiễu giá rao. Bỏ lượt nhúng văn bản (C3). C2 chỉ còn là kết quả mô tả về cấu trúc giá, không kỳ vọng tăng độ chính xác |
| N2 | (U_r mức 3 − L)/W > 0,6 | Ghi: "hai cận cách nhau quá xa; dữ liệu giá rao không xác định được sàn nhiễu; cần giá giao dịch" |
| N3 | Ngoài hai trường hợp trên | Báo khoảng [L; U_r mức 3] và phần W − U_r mức 3 (nếu dương) là phần mà thuộc tính chưa quan sát còn có thể giải thích |

Không diễn giải gì thêm ngoài ba luật này.

**Đính chính sau khi có kết quả (15/11/2026 tối).** Luật N3 so U_r (tính trên các tin có cặp sinh đôi) với W (tính trên mọi tin). Hai mẫu khác nhau: W trên mọi tin là 0,0644, trên các tin thuộc cặp mức 3 chỉ là 0,0277. Vì vậy con số "W − U_r mức 3 = 73% của W" **không được dùng làm kết luận**; con số so được là U_r/W trên cùng tập tin (62% ở mức 3). Luật N1–N3 vẫn đọc như đã ghi; cách diễn giải và các phép tính bổ sung ở `decision_log.md` 15/11 tối, điểm 69–74.

## Phần C2.3. Ước lượng hedonic với hiệu ứng cố định đơn vị

Script `src/w2/g2_c_hedonic.py`. Chỉ chạy khi C2.2 đạt (hoặc người dùng cho phép).

*Hedonic:* hồi quy giá theo đặc điểm tài sản để đọc ra giá của từng đặc điểm. *Hiệu ứng cố định đơn vị:* mỗi đường × phường có một mức giá riêng, nên mọi hệ số chỉ được ước từ so sánh giữa các tin **trên cùng một đoạn đường**.

### Mẫu và cổng dữ liệu

- Phần CV, mọi tin (ba lớp `vi_tri`). Tách hai mẫu con: **Đất** và **Nhà** (Nhà, Biệt thự/Nhà liền kề, Shophouse).
- *Đơn vị nhận dạng* của một mẫu con: đơn vị có từ 2 tin `MT` và từ 2 tin `KIET` trong mẫu con đó. Hệ số hẻm chỉ được ước từ các đơn vị này; in số đơn vị và số tin.
- **Cổng G2:** gộp cả hai mẫu con phải có từ 200 đơn vị nhận dạng và từ 2.000 tin `KIET` trong đó. Không đạt thì dừng và báo.

### Mô hình

y = hiệu ứng cố định `unit_cv` + biến giả tháng + khối vị trí vi mô + biến kiểm soát + sai số.

Biến kiểm soát:
- Đất: `ln_area`; mặt tiền/√diện tích kèm biến báo thiếu; `co_lo_goc`; `co_2_mat_tien`; `co_so`.
- Nhà: như Đất, thêm biến giả loại hình; số tầng theo nhóm (1, 2, 3, 4, từ 5, thiếu); số phòng ngủ kèm biến báo thiếu; `co_cap4`; `co_noi_that`; `co_toa_can_ho`.
- **Không** đưa `co_kinh_doanh` và `co_oto` vào bản chính: kinh doanh được là một phần lý do mặt tiền đắt, đưa vào sẽ lấy mất một phần chênh lệch cần đo; ô tô vào được là một dạng của độ rộng hẻm.

Bốn mô hình, khối vị trí vi mô khác nhau:

| Mô hình | Khối vị trí vi mô (gốc so sánh: `MT`) | Mẫu |
|---|---|---|
| M1 | `KIET`; `KHONG_RO` | Đất; Nhà (hai hồi quy) |
| M2 | Thay `KIET` bằng 6 nhóm: bốn nhóm độ rộng theo bảng giá đất nhà nước (dưới 1,7 m; 1,7 đến dưới 3 m; 3 đến dưới 4,5 m; từ 4,5 m); thiếu độ rộng nhưng ghi ô tô vào được; thiếu độ rộng, không ghi ô tô | Gộp (biến kiểm soát nhân với nhà/đất); kèm bảng tách Đất, Nhà |
| M3 | M2 + độ sâu theo các khoảng của bảng giá đất nhà nước: dưới 50 m; 50 đến dưới 100 m; 100 đến dưới 150 m; 150 đến dưới 200 m; từ 200 m; và nhóm "không ghi độ sâu" | Gộp. **Chỉ chạy nếu có từ 300 tin `KIET` có độ sâu nằm trong đơn vị nhận dạng**; không thì ghi "không đủ dữ liệu" |
| M4 | M1 với `KIET` × quận | Gộp. Chỉ báo quận có từ 30 đơn vị nhận dạng và từ 300 tin `KIET` |

**Các mốc do văn bản bên ngoài đặt, không chọn theo dữ liệu** (sửa 15/11/2026, thay cho các mốc 2,5; 3,5; 5 m và 30; 70 m của bản trước): xem mục "Đối chiếu bảng giá đất nhà nước" bên dưới.

**Luật gộp nhóm, đặt trước:** nhóm nào có dưới 100 tin `KIET` nằm trong đơn vị nhận dạng thì gộp với nhóm liền kề phía rộng hơn (với độ rộng) hoặc phía gần hơn (với độ sâu), lặp lại cho đến khi mọi nhóm có từ 100 tin. In số tin của từng nhóm trước và sau khi gộp. Không gộp theo bất kỳ lý do nào khác.

### Đối chiếu bảng giá đất nhà nước

Nguồn (đọc ngày 15/11/2026 trên bản sao văn bản ở trang tổng hợp pháp luật `hethongphapluat.com`; **chưa đối chiếu với Công báo**):
- **Quy định kèm Quyết định 09/2020/QĐ-UBND ngày 07/4/2020** của UBND thành phố Đà Nẵng (bảng giá đất giai đoạn 2020–2024), Điều 3.
- Văn bản này còn áp dụng cho địa bàn Đà Nẵng cũ đến hết 31/12/2025: Quyết định 59/2024/QĐ-UBND có hiệu lực "kể từ ngày 01 tháng 01 năm 2025 đến khi ban hành Bảng giá đất mới có hiệu lực thi hành" và chỉ điều chỉnh giá; Quyết định 45/2025/QĐ-UBND điều chỉnh giá từ 07/7/2025; Công văn 973/UBND-KT ngày 11/8/2025 đề nghị tiếp tục áp dụng đến 31/12/2025 (theo bài báo ngày 11/8/2025). Quyết định 12/2022/QĐ-UBND sửa khoản 3 và khoản 5 của Điều 3, không sửa khoản 1 và khoản 2.
- **Từ 01/01/2026** áp dụng Nghị quyết 32/2025/NQ-HĐND ngày 11/12/2025. **Tôi không đọc được toàn văn nghị quyết này**, nên chưa biết cách phân vị trí có đổi không. Ba tháng cuối của dữ liệu (01–03/2026) vì vậy nằm ngoài phần đã kiểm.

Trích Điều 3 khoản 1 điểm a (phân vị trí đất ở đô thị):
- "Vị trí 1: Đất ở mặt tiền đường phố."
- "Vị trí 2: Đất ở ven các đường kiệt có độ rộng từ 4,5m trở lên."
- "Vị trí 3: Đất ở ven các đường kiệt có độ rộng từ 3m đến dưới 4,5m."
- "Vị trí 4: Đất ở ven các đường kiệt có độ rộng từ 1,7m đến dưới 3m."
- "Vị trí 5: Đất ở ven các đường kiệt có độ rộng dưới 1,7m."

Trích Điều 3 khoản 2 điểm a (hệ số theo khoảng cách từ thửa đất đến đường phố, áp cho vị trí 2–5):
- "Hệ số 1,00: Áp dụng cho các thửa đất cách đường phố dưới 50m."
- "Hệ số 0,95: … từ 50m đến dưới 100m."
- "Hệ số 0,90: … từ 100m đến dưới 150m."
- "Hệ số 0,85: … từ 150m đến dưới 200m."
- "Hệ số 0,80: … từ 200m trở lên."

Hai quy định liên quan khác của Điều 3 khoản 1, chỉ ghi để biết, không dùng làm nhóm: kiệt vị trí 2, 3 là đường đất thì giá bằng 0,8; kiệt có lòng đường từ 5,5 m và có vỉa hè thì giá bằng 1,2 so với vị trí 2.

Điều dùng được và điều không dùng được:
- **Mốc độ rộng và mốc độ sâu: dùng** (M2, M3).
- **So sánh "thị trường chiết khấu [x]% so với hệ số nhà nước [y]%":**
  - *Theo độ sâu: làm được, nếu M3 chạy.* Hệ số nhà nước là các số trích ở trên (giảm 5% mỗi 50 m, tối đa 20%). Trong bảng hệ số của M3, in thêm cột hệ số nhà nước tương ứng của từng khoảng, quy về cùng gốc (khoảng dưới 50 m = 1,00).
  - *Theo độ rộng: không làm trong đặc tả này.* Văn bản không có hệ số chung cho vị trí 2–5 so với vị trí 1; giá của từng vị trí được ghi riêng cho từng tuyến đường trong phụ lục, và tôi không lấy được phụ lục từ nguồn mở không cần đăng nhập. Nếu người dùng có file phụ lục chính thức, một đặc tả nhỏ về sau sẽ tính tỉ số giá vị trí k trên vị trí 1 theo từng tuyến đường.
- Khác biệt về cách đo phải ghi trong báo cáo: văn bản đo độ rộng kiệt ở **chỗ hẹp nhất** từ thửa đất ra đường phố; tin rao ghi độ rộng hẻm trước nhà, thường là con số có lợi cho người bán. Văn bản áp cho đất; với nhà, mức chênh của thị trường còn lẫn giá trị công trình.

### Tính đại diện của các đơn vị nhận dạng

Hệ số hẻm chỉ được ước từ các đơn vị có cả tin mặt tiền lẫn tin hẻm. Các đơn vị này có thể lệch về khu trung tâm, đường dài, đường đắt. Vì vậy phải báo:

1. **Bảng so sánh** ba nhóm đơn vị: (i) đơn vị nhận dạng; (ii) đơn vị có tin `KIET` nhưng không nhận dạng; (iii) mọi đơn vị của phần CV. Cho mỗi nhóm: số đơn vị, số tin, số tin `KIET`; tỉ lệ theo quận; trung vị giá/m² của đơn vị (triệu đồng); trung vị độ dài đơn vị; trung vị số tin mỗi đơn vị; tỉ lệ đất; tỉ lệ tin chỉ biết phường.
2. **Độ phủ:** các đơn vị nhận dạng chứa bao nhiêu % tổng số tin `KIET` và bao nhiêu % tổng số tin của phần CV.
3. **Ước lượng tính lại trọng số.** Tổng thể đích = mọi tin `KIET` của phần CV. Hai phép, mỗi phép một chiều:
   - theo quận: ước hệ số `KIET` riêng cho từng quận (như M4), rồi lấy trung bình theo tỉ lệ tin `KIET` của từng quận trong tổng thể đích;
   - theo mức giá: chia mọi đơn vị thành ba nhóm theo trung vị giá/m² của đơn vị (hai điểm phân vị 1/3 và 2/3, tính trên mọi đơn vị phần CV), ước hệ số riêng từng nhóm, rồi lấy trung bình theo tỉ lệ tin `KIET` của từng nhóm.
   - Tầng nào không đủ điều kiện ước (dưới 30 đơn vị nhận dạng hoặc dưới 300 tin `KIET`) thì **không** gán hệ số; in tỉ lệ tin `KIET` của tầng đó và ghi là "ngoài phạm vi kết luận". Trọng số chuẩn hóa lại trên các tầng ước được.
   - Khoảng tin cậy của hai ước lượng này: bootstrap theo `nhom_don_vi`.
4. **Phạm vi áp dụng** ghi kèm mọi kết luận của H3: "trong các đường có cả tin mặt tiền lẫn tin hẻm, chiếm [a]% số tin hẻm; không gồm [các quận hoặc nhóm giá ngoài phạm vi]".

### Ước lượng và sai số

- Trừ trung bình theo `unit_cv` cho mọi biến, rồi bình phương nhỏ nhất (`statsmodels` OLS trên dữ liệu đã trừ trung bình).
- Sai số chuẩn vững theo cụm `nhom_don_vi`. Kiểm chéo hệ số chính của M1 bằng bootstrap theo cụm 1.000 lần; hai khoảng tin cậy lệch nhau nhiều thì báo.
- Đổi hệ số β thành % chênh giá: (exp(β) − 1) × 100, kèm khoảng tin cậy 95%.
- M4: kiểm định Wald (vững theo cụm) cho giả thuyết "mức chênh như nhau ở các quận đủ điều kiện".
- Phép thử `--kiem`: dữ liệu giả có hiệu ứng đơn vị tương quan với tỉ lệ tin hẻm; hồi quy không có hiệu ứng cố định phải ra hệ số lệch, có hiệu ứng cố định phải ra đúng hệ số thật (lệch dưới 0,01).

### Báo thêm

- **Phần phương sai trong đơn vị mà vị trí vi mô giải thích:** 1 − RSS(đủ) / RSS(bỏ khối vị trí vi mô), cho M1, M2, M3.
- **Bảng cân bằng:** trong các đơn vị nhận dạng, so `MT` với `KIET` về tỉ lệ đất, diện tích trung vị, số tầng trung vị, tỉ lệ có cờ kinh doanh. (Số đếm sơ bộ theo cờ cũ: nhóm hẻm có 32% là đất, nhóm mặt tiền 56%; diện tích trung vị 81 so với 128 m²; số tầng trung vị 2 so với 3. Hai nhóm khác nhau rõ, nên biến kiểm soát và việc tách Đất/Nhà là bắt buộc.)

### Kiểm độ vững (đặt trước; báo hết, kể cả khi bất lợi)

| # | Thay đổi so với bản chính | Mục đích |
|---|---|---|
| R1 | Chỉ Đất (đã là một nửa của M1) | Đất không có giá trị công trình, là phép so sạch nhất |
| R2 | Thêm `co_kinh_doanh`, `co_oto` | Xem bao nhiêu phần chênh lệch đi qua khả năng kinh doanh |
| R3 | Bỏ tin có cờ `gia_m2_bien` | Lỗi nhập giá |
| R4 | Chỉ đơn vị có từ 5 tin `MT` và từ 5 tin `KIET` | Đơn vị ít tin |
| R5 | Bỏ lớp `KHONG_RO` khỏi mẫu | Lớp này trộn cả hai loại |
| R6 | Ghép cặp trong đơn vị: một tin `KIET` với một tin `MT` cùng loại hình, diện tích lệch ≤ 20%, cách nhau ≤ 1 tháng; trung bình hiệu y | Không dựa vào dạng hàm của hồi quy |
| R7 | Hiệu chỉnh phân loại nhầm: chia hệ số M1 cho (tỉ lệ đúng của `MT` + tỉ lệ đúng của `KIET` − 1), lấy từ C2.2 | Phân loại nhầm kéo hệ số về 0 |
| R8 | Dùng cột `vi_tri_r8`: tin nhóm A ("mặt tiền" viết liền một con số, không có "mặt tiền đường/phố") xếp vào `KHONG_RO` | "Mặt tiền 5 m" có thể chỉ bề ngang lô, không phải vị trí |

**Bản chính và R8 đổi vai theo nhãn đọc tay** (luật đặt trước, `decision_log.md` 15/11 tối, điểm 67): gọi p_A là độ đúng của lớp `MT` trên 50 tin nhóm A của mẫu đọc tay. p_A dưới 80% thì bản dùng `vi_tri_r8` thành bản chính của mọi mô hình M1–M4, và bản dùng `vi_tri` thành phép kiểm R8. p_A từ 80% trở lên thì giữ như bảng trên.

### Luật đặt trước cho hình chủ lực H3

| Luật | Điều kiện | Nếu không đạt |
|---|---|---|
| V1 | Hệ số `KIET` của M1 âm và khoảng tin cậy không chứa 0 ở **cả** Đất và Nhà | H3 không thành hình chủ lực; báo như kết quả mô tả |
| V2 | Ở M2, mức chênh của nhóm hẻm hẹp nhất (sau khi gộp theo luật) khác nhóm từ 4,5 m: khoảng tin cậy của hiệu không chứa 0 | Chỉ kết luận "hẻm rẻ hơn mặt tiền [x]%", không nói về độ rộng |
| V3 | Kiểm định Wald của M4 có p < 0,05 | Ghi "không thấy khác biệt giữa các quận trong dữ liệu này"; bỏ vế "khác nhau theo quận" |
| V4 | M3 chạy được và nhóm sâu nhất (sau khi gộp) khác nhóm dưới 50 m, khoảng tin cậy không chứa 0 | Bỏ vế "sâu [d] m" và bỏ phép so với hệ số nhà nước |
| V5 | R1, R4, R6, R8 cùng dấu với bản chính và lệch không quá một nửa độ lớn | Ghi "nhạy với cách ước lượng", nêu khoảng dao động |
| V6 | Hai ước lượng tính lại trọng số (theo quận, theo mức giá) cùng dấu với hệ số `KIET` của M1 gộp và lệch không quá một nửa độ lớn | Kết luận chỉ phát biểu cho các đơn vị nhận dạng, kèm bảng so sánh; không nói "ở Đà Nẵng" |

### Gây nhiễu đã biết, phải ghi trong báo cáo

- Người rao nhắc "mặt tiền" khi đó là điểm bán hàng; tin trong hẻm có thể không nhắc gì và rơi vào `KHONG_RO`. Hệ số đo chênh lệch giữa tin **tự khai** mặt tiền và tin tự khai hẻm.
- Nhà mặt tiền cao tầng hơn, rộng hơn, hay dùng kinh doanh. Biến kiểm soát chỉ bắt được phần đã quan sát; chất lượng công trình thì không. Vì vậy kết quả trên Đất là bằng chứng chính.
- Kiệt được đặt theo tên đường chính, nên tin trong kiệt thường thuộc đúng đơn vị của đường đó. Trường hợp kiệt nối hai đường thì không kiểm được.
- Khu phân lô mới gần như không có kiệt; ở đó độ rộng đường là của cả con đường, không đổi trong đơn vị. Kết quả chủ yếu nói về khu đô thị cũ.
- Giá là giá rao.

### Đầu ra

- `results/w2/g2_c_hedonic_he_so.csv`: mọi mô hình và phép kiểm độ vững: hệ số, sai số chuẩn, % chênh, khoảng tin cậy, n, số đơn vị nhận dạng.
- `results/w2/g2_c_hedonic_luat.csv`: V1–V5.
- `results/w2/g2_c_hedonic_dai_dien.csv`: bảng so sánh ba nhóm đơn vị, độ phủ, hai ước lượng tính lại trọng số.
- `figures/fig_g2_c_hem.png` (H3). Khung trái: % chênh giá so với mặt tiền cùng đường theo các nhóm độ rộng hẻm của bảng giá đất nhà nước (và 2 nhóm thiếu độ rộng), thanh sai số 95%; hai dãy điểm Đất và Nhà; nhãn trục ghi cả tên vị trí của văn bản ("vị trí 2: từ 4,5 m"…). Khung phải: % chênh của hẻm theo quận (M4), thanh sai số 95%, chỉ quận đủ điều kiện. Nếu M3 chạy: thêm hình `fig_g2_c_do_sau.png`, % chênh theo khoảng độ sâu, đặt cạnh hệ số nhà nước.

## Phần C2.4. Vị trí vi mô có giúp dự đoán không (một lượt, so với v6)

Script `src/w2/g2_c_du_doan.py`. Theo PROTOCOL 2.4 và 7.2.

- Bộ cột = `features.V6` + `vi_tri` (phân loại) + `do_sau_hem_m` + `do_rong_hem_m`. Tham số `V6_PARAMS`. Kịch bản chính, s42. Đúng **một** lượt; không thử tổ hợp cột khác.
- Ghi sổ bằng `Data.save_run`, bậc `g2_c_v6_vi_tri`.
- ΔR² so theo cặp với OOF đã lưu của v6, bootstrap theo nhóm đơn vị. Luật 7.2(a): khoảng tin cậy không chứa 0. Điều kiện (c) không áp, vì đây không phải thành phần tốn kém.
- Báo thêm MdAPE, và phân rã sai số giữa/trong đơn vị của mô hình mới (dùng lại hàm `phan_ra` của `src/w2/g2_do_re.py`).
- Kỳ vọng ghi trước (đoán của kiến trúc sư): ΔR² từ +0,001 đến +0,004, vì v6 đã có cờ kiệt, cờ mặt tiền và độ rộng đường ở dạng thô. ΔR² trên +0,02 coi là nghi rò rỉ: dừng và báo.
- Nếu qua luật: mô hình này thành ứng viên bậc cuối mới và được chấm trên tập kiểm tra cuối cùng với v6 (đã ghi ở `decision_log.md` mục 15/11/2026). Người viết code không tự đổi bậc cuối.

## Chi phí

- C2.1, C2.2, C1, C2.3: không học mô hình giá; mỗi script dưới 2 phút.
- C2.4: một lượt v6, khoảng 2 phút.
- Việc tốn thời gian nhất là đọc tay 150 tin (C2.2).
- Ổ cứng: dưới 10 MB.

## Thứ tự làm và điểm dừng báo cáo

1. C2.1: viết bộ phân loại, chạy `--kiem`, chạy trên dữ liệu, in bảng độ phủ. Commit `g2_c_vi_tri_truoc_chay` trước khi chạy trên dữ liệu.
2. C2.2 bước 1–2: rút mẫu, ghi hai file đọc tay. **Dừng, báo độ phủ và chờ nhãn.**
3. Trong lúc chờ nhãn: C1 (sàn nhiễu). Báo bảng kết luận và N1–N3.
4. Có nhãn: C2.2 bước 4–6. Đạt thì làm C2.3 rồi C2.4; không đạt thì theo bước 5 của C2.2.
5. Báo cáo theo mục 12 của đặc tả 00, kèm bảng V1–V5 và luật 7.2(a) của C2.4.

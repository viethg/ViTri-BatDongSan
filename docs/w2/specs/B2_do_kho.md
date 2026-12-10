# Đặc tả B2: độ khó đo cái gì — không gian (U3, U4), tin rao hay tài sản, tập sạch, đọc tay

Ngày 15/11/2026. Đọc `docs/w2/specs/00_quy_uoc_chung.md` và `docs/w2/specs/B1_khoang_du_doan.md` trước. Khai báo trước: `decision_log.md` mục 15/11/2026 (tối), phần J.

B2 dựng trên kết quả B1 và **không học lại v6**: mọi sai số trong và giá đoán lấy từ `results/w2/oof_g2/b1_sai_so_trong.parquet` và OOF đã lưu.

---

## 1. Bối cảnh và câu hỏi

Kết quả B1 (`results/w2/log_g2_b1_khoang.txt`):
- Khoảng 90% hiệu chuẩn thông thường chỉ phủ 83,7% ở đường chưa thấy; hiệu chuẩn theo nhóm đường phủ 90,7%.
- Mô hình độ khó có ích: điểm Winkler 90% là 1,3174 (U0), 1,2182 (U1), 1,1786 (U2). Biến thể được chọn: U2.
- Tương quan hạng giữa độ khó của U2 và sai số: 0,330.

B2 trả lời bốn câu, theo thứ tự:
1. Nội dung OSM (U3) và ảnh vệ tinh (U4) có báo trước được chỗ mô hình sai, ngoài những gì mật độ dữ liệu giá đã cho biết không?
2. Độ khó đang đo "tin rao viết thế nào" hay "tài sản và vị trí thế nào"?
3. Trên một tập tin ít nghi ngờ về chất lượng, điểm về tài sản còn xếp hạng được sai số không?
4. Đọc tay: các tin bị cho là khó nhất là tin đáng ngờ hay tài sản khó định giá?

Hai quyết định đã chốt, không làm lại trong B2:
- **Không sửa Z2 và không chạy lại U2.** Ở B1, đầu vào "khoảng cách tới dữ liệu giá gần nhất" của tin học tính trên tập tham chiếu nhỏ hơn của tin kiểm tra và không được quy đổi. Độ phủ và điểm Winkler của U2 đo trên tin kiểm tra với chính cách tính đó, nên các con số vẫn đúng cho quy trình đã dựng. U3 và U4 dùng **đúng Z2 của B1** để phép so với U2 chỉ khác một nhóm cột.
- **Không thêm hiệu chuẩn riêng theo nhóm.** Với U2, mọi nhóm đã nằm trong khoảng ±3,1 điểm ở mức 90%.

## 2. Bước 0: tái lập U2 (cổng bắt buộc)

Script `src/w2/g2_b2_khoang.py`, dùng lại hàm của `src/w2/g2_b1_lib.py` và cách dựng đầu vào của `src/w2/g2_b1_khoang.py`. Không sửa hai file đó; cần dùng lại đoạn nào thì `import`, không chép rồi sửa.

- Dựng lại U2 từ đầu bằng code của B2. `assert`: `s_U2` và các cận L, U của U2 ở hai mức khớp `results/w2/oof_g2/b1_khoang.parquet`, lệch tuyệt đối lớn nhất dưới 1e-9.
- Không khớp thì dừng. Mọi phép so của B2 dựa trên việc U2 của B2 chính là U2 của B1.

## 3. Phần 1: U3 và U4

| Biến thể | Đầu vào của mô hình độ khó | Tên trên hình |
|---|---|---|
| U3 | Z1 + Z2 + 53 cột OSM (`features.OSM_P1`) | "… thêm nội dung OSM" |
| U4 | U3 + 55 cột ảnh (`features.SAT_P1`; nạp bằng `load_p1(with_osm=True, with_sat=True)`) | "… thêm ảnh vệ tinh" |

- Quy trình giống hệt bước 3–4 của B1: cùng sai số trong `r_nhom`, cùng tham số mô hình độ khó, cùng cách tính chéo, chặn dưới, hai phân vị, cùng chỉ số và bootstrap.
- Cột trùng tên giữa Z2 và OSM (ví dụ độ dài đơn vị) chỉ giữ một; `assert` danh sách cột không trùng và không chứa cột cấm.
- PCA của ảnh đã khớp sẵn ở tuần 2, không dùng giá; không khớp lại.

Luật đặt trước:

| # | Luật | Ngưỡng |
|---|---|---|
| K1 | U3 "có ích" so với U2; U4 "có ích" so với U3 | Hiệu điểm Winkler 90% có khoảng tin cậy không chứa 0, theo chiều giảm (như L3 của B1) |
| K2 | Đáng báo cáo là phát hiện "nội dung không gian báo trước chỗ mô hình sai" | K1 đạt cho U3 **và** điểm Winkler 90% của U3 thấp hơn U2 ít nhất 3% (U2 = 1,1786, tức giảm từ 0,0354 trở lên) |
| K3 | Biến thể được chọn (cập nhật L5) | Đi U0 → U1 → U2 → U3 → U4, dừng ở bước đầu tiên không "có ích"; lấy biến thể ngay trước |
| K4 | Nghi rò rỉ | U3 hoặc U4 giảm điểm Winkler trên 15% so với biến thể trước: dừng và báo |

Báo thêm (mô tả): hiệu U4 − U2; độ phủ chung và theo nhóm của U3, U4; đường tự định giá và tương quan hạng của U3, U4; 15 cột có độ quan trọng (gain) cao nhất của mô hình độ khó U3 ở fold ngoài 0, ghi bằng tên dễ hiểu.

Kỳ vọng ghi trước (đoán của kiến trúc sư): U3 giảm dưới 3%; U4 xấp xỉ 0. Xác suất K2 đạt: 25–30%.

## 4. Phần 2: hai điểm độ khó

Tách đầu vào của U2 thành hai nhóm, không thêm cột nào:

| Nhóm | Cột | Biến thể |
|---|---|---|
| Về tin rao (tin được viết thế nào) | Số ô trống; `nhieu_so_m2`; `nghi_duong_rong`; `mat_tien_goc_sau_lt3`; số lần đăng theo mô tả | UT, cho điểm s_tin |
| Về tài sản và vị trí | `loai`, `la_dat`, `ln_area`, giá đoán, và 7 cột Z2 | UA, cho điểm s_ts |

Hai nhóm gộp lại đúng bằng đầu vào của U2. UT và UA chạy cùng quy trình như mọi biến thể khác.

Chỉ số:
- G_T = Winkler 90% của U0 trừ của UT; G_A = của U0 trừ của UA; G_2 = của U0 trừ của U2. Kèm khoảng tin cậy.
- Tỉ phần G_T/G_2 và G_A/G_2 (hai tỉ phần không cần cộng lại bằng 1).
- Tương quan hạng: s_tin với |r|; s_ts với |r|; s_tin với s_ts. Trên tin kiểm tra.

Luật đặt trước:

| # | Kết quả | Ghi |
|---|---|---|
| P1 | G_T/G_2 ≥ 2/3 và G_A/G_2 < 1/3 | "Độ khó chủ yếu đo cách tin được viết" |
| P2 | G_A/G_2 ≥ 2/3 và G_T/G_2 < 1/3 | "Độ khó chủ yếu đo tài sản và vị trí" |
| P3 | Các trường hợp khác | "Độ khó đo cả hai"; báo hai tỉ phần |

Giới hạn phải ghi: tách theo nguồn gốc cột, không phải nhận dạng nhân quả. Ví dụ số ô trống cũng phản ánh loại tài sản (đất thì không có số tầng).

## 5. Phần 3: kiểm trên tập sạch

**Tập sạch** = tin được giữ của phần CV thỏa cả ba điều kiện:
1. Tài sản của tin có tin gốc đầu và tin gốc cuối cách nhau ít nhất 14 ngày và giá không đổi: |ln(giá cuối / giá đầu)| ≤ 0,005. Dựng như mẫu L của `src/w2/g2_c_san_nhieu.py` (ở đó có 7.246 tài sản như vậy).
2. Bốn cờ chất lượng đều bằng 0: `nhieu_so_m2`, `nghi_duong_rong`, `mat_tien_goc_sau_lt3`, `gia_m2_bien`.
3. Sai số không dùng để chọn.

Lý do: giá được rao lại nguyên vẹn sau ít nhất hai tuần thì khó là lỗi gõ nhầm một lần. Giá chỉ dùng để chọn tập đánh giá, không là đầu vào của mô hình nào.

Tính trên tập sạch, và trên phần còn lại để so:
- số tin, số đơn vị, MdAPE của v6;
- tương quan hạng giữa s_ts và |r|; giữa s_tin và |r|; giữa s của U2 và |r|; kèm khoảng tin cậy bootstrap;
- đường tự định giá theo s_ts (25%, 50%, 75%, 100%);
- độ phủ của khoảng U2 ở hai mức.

Luật đặt trước:

| # | Điều kiện | Ghi |
|---|---|---|
| S1 | Trên tập sạch, tương quan hạng giữa s_ts và \|r\| có cận dưới khoảng tin cậy trên 0 **và** giá trị từ một nửa giá trị trên toàn phần CV trở lên | "Điểm về tài sản không chỉ đo tin đáng ngờ" |
| S2 | Không đạt S1 | "Không tách được: độ khó có thể chủ yếu phản ánh chất lượng tin rao"; khi cắm giá giao dịch phải học lại mô hình độ khó |

Cổng: tập sạch dưới 2.000 tin thì vẫn báo số nhưng ghi "mẫu nhỏ", không áp S1.

## 6. Phần 4: mẫu đọc tay 60 tin

Script `src/w2/g2_b2_mau_doc.py`.

1. Xếp 43.187 tin kiểm tra theo `s_U2` (của B1). Hai tầng: **khó nhất** = 10% có s cao nhất; **giữa** = từ phân vị 45% đến 55%.
2. Rút 30 tin mỗi tầng, seed 42. Không lấy tin đã có trong các file đọc tay cũ của `results/w2/audit/` (kể cả mẫu vị trí vi mô).
3. Ghi ba file:
   - `results/w2/audit/g2_do_kho_doc.txt`: id; loại hình; quận, phường, đường; giá (tỷ đồng); diện tích (m²); giá/m² (triệu đồng); các cột gốc mặt tiền, độ rộng đường, số tầng, phòng ngủ; tiêu đề; mô tả. Thứ tự xáo ngẫu nhiên.
   - `results/w2/audit/g2_do_kho_nhan.csv`: id và ba cột trống `nhan`, `muc_chac`, `ghi_chu`.
   - `results/w2/audit/g2_do_kho_khoa.csv`: id, tầng, `s_U2`, s_tin, s_ts, sai số r, giá đoán.
4. **Hai file đầu không chứa:** tầng, điểm độ khó, giá đoán, sai số. Người đọc không mở file khóa.
5. Gán nhãn: một phiên đọc độc lập, đọc mù; người dùng kiểm lại 15 tin (seed 42). Người viết code không gán nhãn. Prompt cho phiên đọc do kiến trúc sư viết sau.

Ba nhãn (định nghĩa cho người đọc sẽ nằm trong prompt đọc):
- `tin_dang_ngo`: con số giá hoặc diện tích của tin không phải giá bán và diện tích của đúng tài sản được tả (gõ nhầm, giá đặt cọc, giá mỗi m², "chỉ từ", một tin gộp nhiều lô, tin quảng cáo dự án).
- `tai_san_kho`: tin đáng tin, nhưng tài sản khác thường (rất lớn, hình dạng hoặc vị trí lạ, loại hình hiếm, công năng đặc biệt) hoặc thiếu hẳn thông tin để định giá.
- `binh_thuong`: không thuộc hai loại trên.

Chấm sau khi có nhãn (script `src/w2/g2_b2_doc_cham.py`, đợt sau):

| # | Điều kiện | Ghi |
|---|---|---|
| D1 | Từ 15/30 tin khó nhất có nhãn `tin_dang_ngo` | "Độ khó chủ yếu bắt tin đáng ngờ" |
| D2 | Dưới 15/30 | "Độ khó không chủ yếu là bộ lọc tin đáng ngờ"; báo tỉ lệ ba nhãn |

Báo thêm: tỉ lệ từng nhãn ở hai tầng kèm kiểm định chính xác Fisher cho `tin_dang_ngo`; trung vị s_tin và s_ts theo nhãn; tỉ lệ đồng thuận ở 15 tin người dùng kiểm.

## 7. Phần 5: bảng hạng tin cậy và bản đồ

Dùng biến thể được chọn theo K3.

- **Bảng ba hạng:** dễ = 50% số tin có s thấp nhất; vừa = 35% kế tiếp; khó = 15% cao nhất. Mỗi hạng: số tin, MdAPE, độ rộng trung vị của khoảng 90% (% giá), độ phủ ở mức 90%. Các mốc 50% và 85% đặt trước.
- **Bản đồ độ khó:** mỗi đơn vị có từ 3 tin và có tọa độ mức đường × phường là một điểm; màu theo trung bình ln(s) của đơn vị, thang màu liên tục một chiều; nền là ranh giới phường (`data/interim/wards_danang_47.gpkg`). `figures/fig_g2_b_ban_do_do_kho.png`. Tin chỉ biết phường không vẽ; ghi số tin bị bỏ dưới hình.

## 8. Đầu ra

| File | Nội dung |
|---|---|
| `results/w2/oof_g2/b2_khoang.parquet` | Mỗi tin kiểm tra: s và cận L, U của U3, U4, UT, UA ở hai mức |
| `results/w2/g2_b2_do_phu.csv` | Độ phủ, hụt dưới, hụt trên, độ rộng, điểm Winkler của U3, U4, UT, UA (và U2 tái lập) |
| `results/w2/g2_b2_so_cap.csv` | U3 − U2, U4 − U3, U4 − U2; G_T, G_A, G_2 và hai tỉ phần |
| `results/w2/g2_b2_tap_sach.csv` | Phần 3 |
| `results/w2/g2_b2_hang_tin_cay.csv` | Bảng ba hạng |
| `results/w2/g2_b2_luat.csv` | K1–K4, P1–P3, S1–S2: con số, ngưỡng, kết quả |
| `results/w2/g2_b2_quan_trong.csv` | Độ quan trọng cột của mô hình độ khó U3 |
| `figures/fig_g2_b_ban_do_do_kho.png` và file số kèm theo | Bản đồ |
| `results/w2/audit/g2_do_kho_*.txt/.csv` | Mẫu đọc tay |
| `results/w2/log_g2_b2_*.txt` | Nhật ký |

## 9. Chi phí

Không học v6. Mô hình độ khó: (U2 tái lập, U3, U4, UT, UA) × 5 fold × 5 lần = 125 lần học nhỏ, vài phút. Tổng dưới 15 phút máy, dưới 15 MB.

## 10. Rò rỉ và giới hạn

- Mọi chặn của B1 mục 10 giữ nguyên; `assert` danh sách cột cấm áp cho cả U3, U4, UT, UA.
- Cột OSM và ảnh là của đơn vị, không dùng giá.
- Tập sạch chọn theo giá rao lại không đổi; không chọn theo sai số.
- Giới hạn đã biết của Z2 (đầu mục 1) áp cho mọi biến thể có Z2.

## 11. Thứ tự làm và điểm dừng

1. Viết `g2_b2_khoang.py`; chạy bước 0. Commit `g2_b2_truoc_chay`.
2. Chạy phần 1. **Điểm dừng bắt buộc 1:** báo mức lệch của bước 0; bảng U2, U3, U4; K1–K4; 15 cột quan trọng nhất của U3.
3. Sau khi được trả lời: chạy phần 2, 3, 5; rút mẫu phần 4. Commit `g2_b2`. **Điểm dừng bắt buộc 2:** báo P1–P3, S1–S2, bảng ba hạng, đường dẫn bản đồ và ba file đọc tay.
4. Chấm nhãn đọc tay (D1–D2): đợt sau, khi có nhãn.

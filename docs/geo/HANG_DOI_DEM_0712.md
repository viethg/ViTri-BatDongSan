# Hàng đợi việc phiên đêm 07/12 (tự lặp bằng /loop; điều phối viết 07/12 ~0h)

**Mục tiêu duy nhất:** làm câu chuyện slide 08/12 chắc hơn và khó bắt bẻ hơn. Không tối ưu MdAPE.

**Câu chuyện đã chốt** (`decision_log.md` điểm 470–476, giao việc `docs/giao_viec/20261206_slide_v7_2.md` mục "CẬP NHẬT 07/12"):
1. Vị trí cấp đơn vị ảnh hưởng lớn nhưng đã khai thác hết.
2. Vị trí của từng căn còn ảnh hưởng.
3. Pipeline vị trí cấp căn giảm MdAPE 31,6 → 27,0 → 25,8% trên tập kiểm tra cuối mới (17 tỉnh, khóa trước).

**Bối cảnh người nghe** (người dùng, 07/12): khối bất động sản thuộc khối Dữ liệu và AI của công ty. Dữ liệu công ty chủ yếu là sản phẩm trong các đại đô thị do công ty phát triển: chung cư và thấp tầng (liền kề, biệt thự, shophouse).

**Trên mọi file ra:** không ghi tên công ty hay tên dự án thật. Dùng "công ty", "chủ đầu tư V", "đại đô thị".

Hệ quả cần dùng trong V3, V4, V6:
- **Thấp tầng trong đại đô thị:** các nhóm đã đạt chuyển được:
  - bối cảnh quanh căn (công viên, hồ, tiện ích 50–300 m);
  - độ trung tâm mạng đường (trục chính nội khu hay nhánh khuất);
  - lô góc.

  Nhóm "mạng hẻm" không áp dụng.
- **Chung cư:** giá do dự án quyết định khoảng 70% phương sai (kết quả cũ, xem `docs/STATE.md`). Vị trí từng căn ở đây là tòa, tầng, hướng, view. Đó là hướng khác, không phải tọa độ.

**V3 bắt buộc có các câu:**
- "Áp dụng cho sản phẩm của công ty được không?"
- "Dữ liệu công ty cần những trường gì để chạy pipeline này?"
- "25,8% vẫn quá cao để định giá, vậy giá trị ở đâu?"
- "Mức giảm 4,6 điểm có phụ thuộc cách định nghĩa đơn vị không?" (TP. HCM cũ chỉ −2,0, ngoài −5,0: `results/geo/q1_hieu.csv`)
- "Pipeline này khác gì kỹ thuật đặc trưng GIS thông thường?"
- "Thấp tầng bán sơ cấp có giá do chủ đầu tư định thì mô hình dùng vào đâu?"
- "Có phải kể chuyện sau khi thấy số không?" (trả lời bằng các mốc commit trước khi chạy)

Trả lời phải thật, không né.

**Đề xuất** (V4, V6) nói theo hai nhánh thấp tầng / chung cư.

## Mỗi vòng lặp
1. Đọc file này, chọn **việc đầu tiên chưa "XONG"** mà điều kiện chạy đã thỏa.
2. Làm việc đó. Ghi kết quả vào file ra của việc. Sửa dòng trạng thái ở đây thành `XONG hh:mm` hoặc `CHẶN: lý do`.
3. Thêm 2–4 dòng vào `docs/geo/NHAT_KY_DEM_0712.md`: giờ, việc, kết quả chính, chỗ cần người dùng hoặc điều phối quyết.
4. Hẹn lần thức tiếp:
   - còn việc làm được ngay: 60–120 giây;
   - chỉ còn việc chờ geo_r: 900 giây;
   - hết việc: dừng vòng lặp.

## Điều cấm (vi phạm = dừng ngay, ghi nhật ký)
- Không đọc tập kiểm tra cuối nào: `data/lockbox/`, `W2/eval/lockbox_ids.csv`, `data/interim/geo_q/q3_du_doan.parquet`. Không chấm lại tập kiểm tra.
- Không ghi `decision_log.md`, `docs/STATE.md`, `HANDOFF.md`, `results_summary.md`, chỉ mục. Mọi kết luận ghi ở nhật ký đêm để điều phối duyệt sáng mai.
- Không sửa file slide hiện có (`SLIDE_v7*`), không sửa file `q_*`, `r_*`, `c_*`, `kg*`. Chỉ tạo file mới ghi ở từng việc.
- Không xóa file. Không commit. Không cài phần mềm. Không tải file > 50 MB.
- Không in dữ liệu từng tin. Bộ Kaggle: không đọc Description và 4 cột người đăng.
- Không chạy quá 1 tiến trình tính toán nền cùng lúc (geo_r có thể đang chạy). `n_jobs ≤ 2`.
- Báo cáo: không tên công ty/dự án thật, không tên trợ lý AI, không nhắc tuyển dụng; thuật ngữ theo `docs/QUY_UOC_TRINH_BAY.md`; "đơn vị" không gọi là "đường".
- Mọi con số phải lấy từ file. Không chắc thì ghi "chưa kiểm".

## Hàng đợi (theo thứ tự)

### V1. Kiểm độc lập geo_r
**Điều kiện:** `results/geo/r_trang_thai.json` có `"tong": "xong"`. Nếu chưa xong thì làm V2–V5 trước, quay lại sau.
- Đọc `docs/giao_viec/geo_r_ket_qua.md`, so với ước đoán `decision_log.md` điểm 476.
- **Tự tính lại bằng code riêng** (file mới trong `$TEMP` hoặc `src/geo/dem_*.py`) ít nhất:
  - (a) hệ số 3 yếu tố R1 lớn nhất, bằng hồi quy hiệu ứng cố định đơn vị viết lại;
  - (b) một mức R2;
  - (c) E++ − E+ ở R3.
- Kiểm: R1 chỉ dùng phần phát triển; không có biến dùng giá; diễn giải không gọi là nhân quả.
- Ra: `docs/geo/DEM_kiem_geo_r.md` (khớp hay lệch, lỗi nếu có, yếu tố nào đủ điều kiện lên slide theo luật 476).
- Trạng thái: XONG 00:29

### V1b. Kiểm độc lập geo_s
**Điều kiện:** `results/geo/s_trang_thai.json` có `"tong": "xong"`. Chưa xong thì làm việc khác trước.
- So báo cáo `docs/giao_viec/geo_s_ket_qua.md` với ước đoán điểm 477.
- Kiểm rò rỉ S1/S3 bằng cách đọc code: giá chỉ từ phần học, khác đơn vị, lồng.
- Tự tính lại Δ MdAPE chính từ file dự đoán ngoài fold.
- Nếu có S9: tính lại từ file dự đoán. Chỉ đọc file dự đoán S9 do geo_s ghi, không đọc file khóa.
- Ra: `docs/geo/DEM_kiem_geo_s.md`.
- Trạng thái: XONG 05:37

### V1c. Kiểm độc lập geo_t (+ T9)
**Điều kiện:** `results/geo/t_trang_thai.json` có `"tong": "xong"`.
- So báo cáo `docs/giao_viec/geo_t_ket_qua.md` với ước đoán điểm 478.
- Kiểm T9 ghi giờ chấm trước dự đoán và chỉ chấm một lần.
- Tự tính lại Δ MdAPE chính (CV và T9) từ file dự đoán do geo_t ghi; không đọc file khóa.
- Ra: `docs/geo/DEM_kiem_geo_t.md`.
- Trạng thái: XONG 05:40

### V1d. Trông runner (mỗi vòng, không đánh dấu XONG cho tới khi r, s, t đều xong)
- Đọc `results/geo/{r,s,t}_trang_thai.json` và đuôi `results/geo/_khoa_nang_log.txt`.
- Runner chết mà canh gác không cứu (pid không còn, `tong` = `dang_chay` quá 30 phút không đổi file): ghi nhật ký. Chỉ được chạy lại đúng lệnh trong `lenh_chay_lai` một lần, nền (Start-Process), rồi ghi lại.
- Không sửa code của r, s, t.
- Trạng thái: XONG 05:40 (r, s, t đều "xong")

### V2. Soát số slide
Mọi con số trong `reports/final/slide/SLIDE_v7.tex` và mục "CẬP NHẬT 07/12" của `20261206_slide_v7_2.md`: lần ra file nguồn, đối chiếu.
- Ra: `docs/geo/DEM_soat_so.md`, bảng (trang, con số, file nguồn, khớp / lệch / không tìm thấy).
- Trạng thái: XONG 00:15

### V3. Phản biện: câu hỏi khó
Đóng hai vai: (1) mentor, chuyên gia khoa học dữ liệu và thị giác máy tính; (2) giám đốc dữ liệu bất động sản. Viết 20 câu hỏi khó nhất về câu chuyện mới, ví dụ:
- vì sao tin được tọa độ người đăng ghim;
- 31,6% có cao không;
- U có phải mốc yếu không;
- có rò rỉ không;
- áp dụng cho chung cư được không;
- vì sao bỏ ảnh vệ tinh;
- E++ chọn trên cùng dữ liệu có lạc quan không;
- giá rao khác giá giao dịch.

Mỗi câu: câu trả lời 1–3 câu, file bằng chứng, mức "trả lời tốt / tạm / yếu". Câu "yếu" thì đề xuất cách vá (phụ lục, một dòng trên slide, hay một phép đo nhỏ) và ước công sức.
- Ra: `docs/geo/DEM_cau_hoi_kho.md`
- Trạng thái: XONG 00:34

### V4. Lời thuyết trình 10 phút
Theo mạch v7_2 (trang 1–8, trang 6 dùng số geo_q). Mỗi trang 3–6 câu nói tự nhiên, kèm số giây; câu nối giữa các trang; tổng ≤ 10 phút. Văn nói tiếng Việt, câu đủ ý, không giọng "AI", không thuật ngữ chưa giải thích.
- Ra: `docs/geo/DEM_loi_noi.md`
- Trạng thái: XONG 00:37

### V5. Tra tài liệu ủng hộ
Dùng WebSearch, tối đa 15 lượt; không dùng deep-research. Tìm nghiên cứu đã công bố về:
- (a) ảnh hưởng giá của vị trí cấp căn: độ sâu trong hẻm, gần kênh rạch hoặc ngập, gần khu công nghiệp, nghĩa trang, đường lớn, công viên; ưu tiên Việt Nam và châu Á;
- (b) tọa độ từng căn so với vị trí khu vực trong mô hình định giá;
- (c) độ trung tâm mạng đường (space syntax) và giá nhà.

Mỗi nguồn: tên, năm, nơi đăng, con số chính, mức xác minh (đã đọc tóm tắt / chỉ thấy trích dẫn). **Không bịa nguồn.**
- Ra: `docs/geo/DEM_tai_lieu.md`
- Trạng thái: XONG 00:41

### V6. Sau V1: đề xuất trang slide cho R1
Nếu V1 xác nhận ≥ 3 yếu tố đủ điều kiện:
- viết kịch bản một trang "Vị trí của từng căn ảnh hưởng tới giá thế nào": tiêu đề ngắn, hình, ≤ 1 dòng chữ, phần nói;
- vẽ nháp hình bằng script mới `reports/final/slide/lam_viec/dem_ve_r1.py`, ra `figures/fig_dem_r1_nhap.png`, từ số `results/geo/r_*`.

Không sửa slide.
- Ra: `docs/geo/DEM_trang_r1.md`
- Trạng thái: XONG 00:44

### V7. Tự phản biện vòng 2
Đọc lại V2–V6 với con mắt người chấm khó tính: sửa câu trả lời yếu, lỗi số, chỗ viết cụt. Ghi phần đã sửa vào nhật ký.
- Trạng thái: XONG 00:48 (lần 1); bổ sung 05:43 sau V1b, V1c

### V8. Tóm tắt buổi sáng
Viết `docs/geo/DEM_TOM_TAT.md`, ≤ 25 dòng:
- đã làm gì;
- phát hiện quan trọng (đặc biệt lỗi số, câu hỏi chưa trả lời được);
- các quyết định cần người dùng hoặc điều phối;
- danh sách file ra.

Xong thì dừng vòng lặp.
- Trạng thái: XONG 05:43

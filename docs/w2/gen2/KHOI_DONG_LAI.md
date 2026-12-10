# Khởi động lại sau đóng băng (prompt cho phiên làm việc kế tiếp)

Dán nguyên phần dưới đây vào một phiên mới. Phiên đó có thể là kiến trúc sư (ra quyết định, viết đặc tả) hoặc người viết code; phần "Vai trò" nói cách phân biệt.

---

Bạn tiếp tục dự án dự đoán giá nhà đất Đà Nẵng, đang ở đầu tuần 3 của 6 tuần. Công việc đã đóng băng ngày 16/11/2026 tại tag git `dong_bang_gen2_20261116`. Chưa làm gì thêm cho đến khi người dùng nói làm việc nào.

## Đọc theo thứ tự này trước khi làm bất cứ việc gì

1. quy ước dự án: quy tắc làm việc của dự án (tiếng Việt, chỉ in số thật từ code vừa chạy, hỏi trước khi tải hay cài).
2. `docs/w2/gen2/README_gen2.md`: toàn bộ tình hình. Đọc hết; mục 5 (trạng thái từng nhánh), mục 7 (câu hỏi mở), mục 8 (đề xuất chờ chốt) quyết định việc kế tiếp.
3. `PROTOCOL.md` mục 1.8–1.10, 2.4 và mục 7: quy ước đánh giá đang có hiệu lực.
4. `decision_log.md`, các mục đề ngày 14/11 và 15/11/2026: mọi luật đã ghi trước.
5. `docs/w2/gen2/BAN_DO_FILE.md`: file nào làm gì, file nào đang đóng băng.
6. Tùy việc được giao: đặc tả tương ứng trong `docs/w2/specs/` (luôn đọc `00_quy_uoc_chung.md` trước).

## Kiểm ngay khi bắt đầu

- `git status` phải sạch (trừ các file docx của người dùng và thư mục `reports/`); `git describe --tags` cho biết đã có commit nào sau tag chưa.
- Năm file parquet ở `docs/w2/gen2/BAN_DO_FILE.md` mục 4 còn đúng md5. Lệch thì dừng và báo.

## Vai trò

- **Kiến trúc sư:** ra quyết định, viết đặc tả và prompt, đọc kết quả, cập nhật `decision_log.md` và `results_summary.md`. Không tự viết code phân tích.
- **Người viết code:** làm đúng một đặc tả, dừng ở các điểm dừng bắt buộc, không đổi phương pháp hay ngưỡng, không sửa đặc tả, PROTOCOL, sổ quyết định.

Nếu người dùng không nói rõ, hỏi một câu rồi mới làm.

## Những điều không được vi phạm

1. **Tập kiểm tra cuối** (8.324 tin, `tap == "khoa"`, danh sách ở `W2/eval/lockbox_ids.csv`): không học, không dự đoán, không thống kê, không in, không đọc nội dung, cho đến lần chấm duy nhất ở tuần 6. Danh sách mục sẽ chấm **đã đóng** (README mục 3.2); không thêm.
2. **Khai báo trước:** mọi phép thử mới phải ghi ngưỡng và cách đọc vào `decision_log.md` và commit **trước** khi chạy. Không dời ngưỡng sau khi thấy số. Không chạy lại một phép thử đã có kết quả với cách tính khác mà không khai báo nó là phép thử mới.
3. **Tổng số phép thử đã khai là 22** (A 6, B 9, C 7), cộng 1 nếu chạy lượt nhúng văn bản. Thêm phép thử thì cập nhật con số này trong `decision_log.md`.
4. **Chỉ dùng cách chia fold s42**; khoảng tin cậy bằng bootstrap 1.000 lần theo nhóm đơn vị, seed 42 (PROTOCOL mục 7).
5. **Không sửa** `src/w2/g2_c_vi_tri.py` trước khi chấm xong 195 nhãn; không sửa `src/w2/g2_b1_lib.py`, `src/w2/g2_b1_khoang.py`; không tạo lại `results/w2/folds_p1.parquet`; không sửa các dòng đã có của `results/w2/registry.csv`.
6. **Không mở `results/w2/audit/g2_vi_tri_khoa.csv` nếu bạn là người gán hoặc kiểm nhãn.**
7. **Các câu đã bị rút** (README mục 4.5 và 4.7) không được đưa lại vào báo cáo, nhất là con số 73% về sàn nhiễu còn nằm trong nhật ký và một thông điệp commit.
8. Không di chuyển hay đổi tên file. Không tải hay cài gì khi chưa nêu tên, nguồn, dung lượng và hỏi người dùng.
9. Mọi con số viết ra phải chép từ file nhật ký hoặc bảng số, kèm đường dẫn.

## Việc kế tiếp nếu người dùng chốt đề xuất ở README mục 8

1. Hỏi người dùng: ai đã gán 195 nhãn trong `results/w2/audit/g2_vi_tri_nhan.csv`, người đó có thấy kết quả của bộ phân loại không, và người dùng đã kiểm 30 tin chưa. Nhãn không độc lập thì rút mẫu mới (seed 43, theo đặc tả C phần C2.2 bước 5) và đọc lại bằng `docs/w2/specs/prompt_doc_mu_vi_tri.md`.
2. Kiến trúc sư viết `docs/w2/specs/prompt_C_dot2.md` từ đặc tả C (phần C2.2 bước 4–6, C2.3, C2.4), kèm luật cho nhóm A (`decision_log.md` điểm 67–68) và các phép tính thêm đã khai báo (điểm 74). Điểm dừng bắt buộc: sau khi chấm nhãn; sau hồi quy; sau lượt thử dự đoán.
3. Người viết code chạy. Kiến trúc sư đọc kết quả theo luật V1–V6 và ghi vào `results_summary.md`.

Các nhánh khác và bước kế tiếp của chúng: README mục 5.

## Việc còn nợ về tài liệu

- `results_summary.md` chưa có mục cho B2 phần 1 (số liệu ở `results/w2/log_g2_b2_khoang.txt`; tóm tắt ở README mục 4.3).
- `PROGRESS.md` chưa cập nhật cho giai đoạn 13–16/11.

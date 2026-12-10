# Kết quả 04/12/2026 — w5: trang HTML gán nhãn cho người dùng (50 tin)

Người làm: tab code. Giao việc: `docs/giao_viec/20261204_w5_cong_cu_nhan.md`. **Mọi tiêu chí ở mục 6 đều đạt.** Đã dừng ở mục 7; không commit.

## 1. File
| File | Ghi chú |
|---|---|
| `src/w5/tao_cong_cu_nhan.py` | sinh trang; đọc xlsx (sheet `gan_nhan`), `NHAN_DAC_DIEM.md` (bảng giá trị + "Quy ước bổ sung"), mục 4 của file giao việc (định nghĩa) |
| `data/labels/w5/cong_cu_gan_nhan_van_ban.html` | trang gán nhãn, 50 tin, 67.708 ký tự; **ngoài git**: `git check-ignore` → `.gitignore:48:data/labels/w5/*_van_ban.html` |
| `cache/w5/cong_cu/tin1.png`, `cache/w5/cong_cu/quy_uoc.png` | 2 ảnh chụp (ngoài git, vì có văn bản tin) |
| `cache/w5/cong_cu/nhan_nguoi_dung_thu.csv` | CSV tải về trong lần thử (2 tin gán giả; ngoài git) |

Lệnh sinh lại trang: `PYTHONIOENCODING=utf-8 C:\Users\ADMIN\miniconda3\python.exe src/w5/tao_cong_cu_nhan.py`.

## 2. Cách mở
- Nhấp đúp `data/labels/w5/cong_cu_gan_nhan_van_ban.html`, hoặc kéo file vào Edge / Chrome. Không cần mạng, không cần máy chủ.
- Gán xong (hoặc giữa chừng) bấm **"Tải nhan_nguoi_dung.csv"**. File về thư mục Tải xuống của trình duyệt.
- Nhãn tự lưu trong trình duyệt (localStorage). Đổi máy hoặc xóa dữ liệu trình duyệt thì dùng **"Nhập lại từ CSV"** để làm tiếp.

## 3. Đã làm theo mục 5
- **Bố cục:**
  - hai cột: trái là tiêu đề và mô tả (chữ 16,5 px, giữ xuống dòng, cuộn riêng); phải là các ô nhập;
  - mỗi biến có định nghĩa ở mục 4 (chép nguyên văn từ file giao việc bằng code, không gõ lại) dưới tên biến, chữ nhỏ màu nhạt;
  - nhóm ★ ở trên cùng, viền vàng; nhóm còn lại đặt trong khối gập được.
- **Mặc định:**
  - ô ★ để trống, hiện "— chưa gán" màu đỏ tới khi chọn;
  - ô còn lại theo bảng nhãn (`loai_can=thuong`, `uu_dai=khong`, `loai_hinh=thuong_mai`, `noi_that/so_hong/tinh_trang=khong_ro`, ô số và ghi chú trống).
  - Riêng `tang_so` (★): để trống cũng là một câu trả lời hợp lệ. Vì vậy có nút **"Tin không ghi tầng (để trống)"**: bấm nút thì ô được tính là đã gán.
- **Thanh trên:**
  - "Tin x / 50", "Đủ ô ★: n / 50", Trước / Sau, ô "Tới tin";
  - nút "Quy ước bổ sung (15 điểm)" mở bảng nổi, chép nguyên văn mục đó của `NHAN_DAC_DIEM.md` (đọc bằng code, 15 điểm);
  - ô "Tô từ khóa" (mặc định tắt): tô tầng, view, góc, sổ, nội thất, chiết khấu, chính chủ, giỏ hàng.
- **Lưu và xuất:**
  - tự lưu vào localStorage, bọc try/catch; không lưu được thì hiện dải cảnh báo đỏ;
  - CSV utf-8 có BOM, đúng 16 cột theo thứ tự yêu cầu;
  - bấm tải khi còn tin thiếu ô ★ thì hộp xác nhận liệt kê stt thiếu, vẫn cho tải;
  - "Nhập lại từ CSV" khớp theo `id`.
- **Phím tắt:** ← → chuyển tin. Bấm vào một biến (viền xanh) rồi phím 1–9 chọn giá trị theo số nhỏ cạnh mỗi nút. Esc đóng bảng quy ước.
- **Không hiện** id, nhóm mẫu, giá, diện tích, dự án; `id` chỉ nằm trong dữ liệu nhúng để ghi ra CSV. Không có tài nguyên ngoài mạng.

## 4. Kiểm (mục 6) — Playwright 1.58 điều khiển Edge (`channel="msedge"`), mở bằng `file://`
- Console: **không có lỗi hay cảnh báo** (bắt cả `console` và `pageerror`).
- Ảnh chụp: `cache/w5/cong_cu/tin1.png` (tin 1, cửa sổ 1440×900) và `cache/w5/cong_cu/quy_uoc.png` (bảng quy ước). Đã xem cả hai: bố cục đúng, chữ tiếng Việt hiển thị đúng.
- **Gán giả 2 tin rồi tải:**
  - tin 1: tầng 12, nhóm tầng cao; view `mat_nuoc` (chọn bằng phím 1); căn góc co; người đăng ban_lai; ghi chú có dấu phẩy, ngoặc kép, xuống dòng;
  - tin 2: "không ghi tầng"; người đăng chu_dau_tu; ưu đãi co; chiết khấu 10.
  - "Đủ ô ★" = 2. Tải lại trang vẫn còn 2 (đã tự lưu).
- **CSV:** `pandas.read_csv(..., encoding="utf-8-sig")` đọc được; 50 dòng, **đúng 16 cột**, đúng thứ tự. Mọi giá trị nằm trong bảng của `NHAN_DAC_DIEM.md` (kiểm tự động). Ghi chú nhiều dòng có ngoặc kép đọc lại đúng.
- **Dọn dữ liệu thử:** đã xóa các khóa `w5_gan_nhan*` trong localStorage; tải lại trang thì "Đủ ô ★" = 0.
  - Lần thử chạy trong hồ sơ Edge tạm của Playwright, không phải hồ sơ Edge thường của người dùng, nên trình duyệt của người dùng không có dữ liệu thử nào.

## 5. Ghi chú
- **Bộ dữ liệu gốc đã tự che số điện thoại** thành chữ `[phone_number]` (thấy ở tin 1). Điều này giải thích vì sao bước che ở 0b chỉ bắt được vài chuỗi số.
- **Khi nhập lại CSV**, ô `tang_so` trống được hiểu là "không ghi tầng" nếu bốn ô ★ kia đã gán; nếu chưa gán thì vẫn tính là chưa gán.
- Không đọc `data/labels/w5/nhan_dieu_phoi*.csv`, `docs/w5/CA_KHO_NHAN.md`, hay dữ liệu giá. Không cài thư viện mới (Playwright có sẵn trong miniconda).

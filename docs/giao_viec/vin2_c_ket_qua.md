# Kết quả vin2_c — công cụ cào căn hộ V: OneHousing (chính), Homedy (phụ) (05/12/2026, tab code 2)

Giao việc: [20261205_vin2_c.md](20261205_vin2_c.md). Nhật ký chi tiết: [NHAT_KY_vin2_c.md](../vin2/NHAT_KY_vin2_c.md). Chưa commit.

## 1. Điều khoản (Bước 0)
- Không trang nào **cấm rõ** thu thập tự động → giữ cả hai nguồn.
- OneHousing (điều khoản dạng PDF) có điều khoản sở hữu trí tuệ rộng. Thành viên không được "sử dụng, ... sao chép ... Tài Sản Trí Tuệ" (gồm cả "thông tin") nếu chưa có chấp thuận bằng văn bản.
- Homedy cấm chung "sao chép, sử dụng và phổ biến bất hợp pháp".
- → **Rủi ro cho điều phối:** chỉ dùng nội bộ cho nghiên cứu, không tái công bố dữ liệu thô.

## 2. Cách lấy
- **OneHousing:**
  - Không dùng API mà trang tự gọi, vì robots.txt có `Disallow: /onehousing-channel/`.
  - Đọc HTML `/mua-ban-can-ho-chung-cu?page=N`, gồm 1.238 căn hộ trên 62 trang, chỉ giữ đại đô thị V. Sau đó đọc từng trang chi tiết.
- **Homedy:** đọc HTML `/ban-can-ho-<dự án>/pN` rồi đọc từng trang chi tiết.
- Không đăng nhập, không giả trình duyệt, không gặp lớp chặn nào.
- Script: [c_cao_lib.py](../../src/vin2/c_cao_lib.py), [c_cao_onehousing.py](../../src/vin2/c_cao_onehousing.py), [c_cao_homedy.py](../../src/vin2/c_cao_homedy.py), [c_kiem.py](../../src/vin2/c_kiem.py).

## 3. Bản thử 30 tin mỗi nguồn — cả hai ĐẠT

| Trường | OneHousing | Homedy |
|---|---|---|
| giá + diện tích | 96,7% | 96,7% |
| tòa / tầng / mã căn / phân khu | 100% | 0% (chỉ có trong chữ) |
| pháp lý | 100% | 0% (đã sửa nhãn sau thử; khoảng 80% tin có) |
| hướng ban công / hướng cửa | 100% / 0% | 7% / 80% |
| phòng ngủ, phòng tắm, nội thất | 100% | 3%, 0%, 7% |
| mô tả | 0% (trang không có) | 100% |
| ngày đăng / ngày cập nhật | 0% / 100% | 100% / 0% |
| cờ phí môi giới | 100% (giá **đã gồm** phí môi giới) | 0% |
| tin còn dáng SĐT/email sau che | 0 | 0 |

Thêm `them.*` (OneHousing): đơn giá, vị trí căn, tầm nhìn, bàn giao, cắt lỗ/bán gấp, tọa độ. Tọa độ là tâm dự án, không phải của từng căn.

## 4. Chạy toàn bộ (khởi chạy lại 15:30, PID 16520)
- Lần 1 (15:25, PID 25352) đã dừng ở trang 15/62 để sửa thư viện cho chịu được sập nguồn, mất mạng (yêu cầu bổ sung của người dùng). Chi tiết sửa và kiểm ở [NHAT_KY_vin2_c.md](../vin2/NHAT_KY_vin2_c.md).
  - Kiểm `taskkill /F` giữa chừng rồi chạy lại: 34 → 40 tin, không trùng `ma_tin`.
  - Mất mạng thì script tự chờ (1 → 2 → 5 → 10 phút, lặp mãi) rồi chạy tiếp. Chỉ dừng nguồn khi bị chặn (403/429/captcha) hai lần liền.
  - Tắt máy giữa lúc ghi thì dòng cụt cuối tệp bị bỏ qua; trạng thái ghi theo kiểu nguyên tử nên không hỏng.
- Lệnh đã chạy: `Start-Process -WindowStyle Minimized C:\Users\ADMIN\miniconda3\python.exe -ArgumentList 'src/vin2/c_cao_onehousing.py','--roi-homedy' -WorkingDirectory 'C:\Users\ADMIN\Desktop\New folder'`. Chạy OneHousing xong mới đến Homedy, không chạy song song.
- **Ước thời gian (tự tin trung bình), khoảng 4,5–5,5 giờ tổng, xong khoảng 20:00–21:00 ngày 05/12:**
  - OneHousing: khoảng 62 trang danh sách và khoảng 600 trang chi tiết, mỗi lượt khoảng 7 giây → khoảng 1,2 giờ.
  - Homedy: khoảng 40 lượt dò slug dự án, khoảng 120 trang danh sách, khoảng 1.500–2.000 trang chi tiết → khoảng 3–4 giờ.
  - Đĩa ước dưới 20 MB.
- **Kiểm tiến độ (PowerShell):**
  - `(Get-Content data\raw\vin2\onehousing\20261205\tin.jsonl).Count` (Homedy thì thay `onehousing` bằng `homedy`)
  - `Get-Content results\vin2\log_c_onehousing.txt -Tail 5 -Encoding UTF8` (cũng có `log_c_homedy.txt`)
  - Còn chạy không: `Get-CimInstance Win32_Process -Filter "name='python.exe'" | ? CommandLine -match 'c_cao_' | select ProcessId, CommandLine`
- **Dừng:** `Stop-Process -Id 16520` (nếu PID đổi: dùng lệnh "còn chạy không" rồi nối `| % { Stop-Process -Id $_.ProcessId }`).
- **Sau khi bật máy lại:** chạy lại đúng lệnh `Start-Process` ở trên.
  - Script đọc `dang_chay.json` và `trang_thai.json`, tiếp đúng thư mục `20261205` và bỏ qua tin đã ghi.
  - Nếu OneHousing đã xong trước khi tắt máy, lệnh trên sẽ mở thư mục ngày mới và cào lại OneHousing từ đầu. Khi đó, để chỉ chạy tiếp Homedy, đổi thành `-ArgumentList 'src/vin2/c_cao_homedy.py'`.
  - Xem log để biết đang ở nguồn nào.
- **Nhắc:** để chạy qua đêm, cắm sạc và đặt Power → Sleep = Never.

## 5. Lưu ý cho bước sau
- Trang OneHousing xếp theo "đề xuất" nên thứ tự có thể đổi giữa các trang khi đang cào. Có thể sót hoặc lặp vài tin: lặp đã bỏ theo `ma_tin`, còn sót thì cần chạy lại một lượt để bù.
- Giá OneHousing gồm phí môi giới → lệch có hệ thống so với giá rao cá nhân. Cần biến chỉ nguồn khi đưa vào mô hình.
- Homedy chỉ có tòa/tầng trong chữ → dùng `boc_toa_tang.py` ở bước xử lý sau.
- Thư mục thử `data/raw/vin2/*/20261205_thu/` là bản riêng, không trộn với lượt chạy chính.

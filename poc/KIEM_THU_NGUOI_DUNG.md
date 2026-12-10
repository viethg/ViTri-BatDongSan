# Kiểm thử PoC bằng tay

Checklist 15 bước để tự kiểm app trước khi viết báo cáo (decision_log điểm 407; câu chữ cập nhật theo điểm 410). Mỗi bước: làm gì, kỳ vọng thấy gì, đánh dấu Đạt/Không đạt và ghi chú. Làm theo thứ tự; cả lượt mất khoảng 30–40 phút.

📷 = màn nên chụp ảnh cho báo cáo và slide (3 màn: bước 2, 12, 13).

**Tin mẫu** (dùng ở bước 2, 4, 6): giữ nguyên lựa chọn mặc định (quận, phường, đường đầu danh sách; loại hình Nhà; diện tích 100 m²; tháng 03/2026; các ô không bắt buộc để trống; tiêu đề trống), chỉ dán mô tả sau:

> Bán nhà mặt tiền 5m, 3 tầng, 4 phòng ngủ, sổ hồng riêng, hẻm ô tô, giá 12 tỷ, 80m2.

Số kỳ vọng của tin mẫu và câu chữ dưới đây đã kiểm tự động bằng `poc/kiem_chu.py` (AppTest, 27/11, sau khi sửa câu chữ). App viết số kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn (ví dụ 70,1; 8.324).

**Tin tự dán** (bước 3, 5, 7): chọn một tin rao bán nhà đất đăng SAU 03/2026 trên một trang rao vặt. Ghi lại giá rao, diện tích, địa chỉ. App chỉ cho chọn tháng đến 03/2026: chọn 03/2026. Mô hình chưa thấy giá sau 03/2026, nên có thể đoán thấp hơn giá rao.

| # | Làm gì | Kỳ vọng thấy | Kết quả | Ghi chú |
|---|---|---|---|---|
| 1 | Mở một cửa sổ PowerShell mới, gõ hai lệnh ở mục "Mở app" của `poc/HUONG_DAN.md`. Mở trình duyệt tại `http://localhost:8501`. Ghi thời gian từ lúc Enter đến khi cửa sổ in "You can now view your Streamlit app". | Dòng "You can now view…" hiện trong khoảng 10 giây (đo tự động: 6–7 giây). Tab trình duyệt tên "Định giá nhà đất Đà Nẵng, TP. HCM, Hà Nội (PoC)". Trang mở ở màn "Định giá một tin"; thanh bên có 4 trang. KHÔNG có khung vàng "ĐANG DÙNG DỮ LIỆU GIẢ". | ☐ Đạt ☐ Không đạt | Thời gian: … giây |
| 2 📷 | Đà Nẵng, **tin mẫu**. Bấm **Định giá**. Ghi thời gian chờ. | Lần đầu có chữ "Đang tính… Lần đầu mất khoảng 20–30 giây để nạp mô hình đọc mô tả." (đo tự động: 25,7 giây). Sau đó hiện: Giá/m² đoán **70,1 triệu đồng/m²**, tổng **7,01 tỷ đồng**, khoảng 90% **48,2 – 104,8 triệu**; câu "Khoảng 90%: giá thật của khoảng 9/10 tin tương tự nằm trong khoảng này…"; biểu đồ "Lý do chính"; bảng cụm từ; độ tin cậy của phường. Một khung vàng "Chỉ biết tin nằm ở phường nào, không rõ đoạn đường… khoảng 13,7% (so với 10,7% khi biết đoạn đường)". Không có khung đỏ. Bấm lại Định giá: chỉ "Đang tính…", dưới 2 giây. | ☐ Đạt ☐ Không đạt | Thời gian lần đầu: … giây |
| 3 | Đà Nẵng, **tin tự dán**: chọn đúng quận, phường, đường của tin (nếu không có đường thì chọn "Đường khác" và chuyển sang tin khác); nhập loại hình, diện tích; dán tiêu đề và mô tả; Định giá. | Có giá đoán và khoảng 90%, hoặc khung đỏ "Chưa định giá được: …". Không có khung đỏ "App gặp lỗi…". | ☐ Đạt ☐ Không đạt | Giá rao … triệu/m²; giá đoán …; lệch …%; trong khoảng 90%? ☐ có ☐ không |
| 4 | TP. HCM, **tin mẫu**. Định giá. | Giá/m² **168,3 triệu đồng/m²**, tổng **16,83 tỷ đồng**, khoảng 90% **106,4 – 264,7 triệu**. Không có khung cảnh báo. Câu dưới khoảng giống bước 2 (không có tên mô hình hay cách tính). Nếu chưa định giá Đà Nẵng trong phiên này: lần đầu khoảng 20 giây (đo tự động: 18,2 giây), có chữ "Lần đầu mất khoảng 20–30 giây…"; nếu đã định giá Đà Nẵng: khoảng 1 giây. | ☐ Đạt ☐ Không đạt | Thời gian: … giây |
| 5 | TP. HCM, **tin tự dán** (như bước 3). | Như bước 3. | ☐ Đạt ☐ Không đạt | Giá rao …; đoán …; lệch …%; trong khoảng? ☐ có ☐ không |
| 6 | Hà Nội, **tin mẫu**. Định giá. | Giá/m² **32,0 triệu đồng/m²**, tổng **3,20 tỷ đồng**, khoảng 90% **21,1 – 49,0 triệu**, trong khoảng 1 giây. Hai khung vàng: "Chưa đủ tin ở phường này để biết mô hình đoán chính xác đến đâu." và "Giá ước tính rất cao hoặc rất thấp so với các tin cùng loại…". | ☐ Đạt ☐ Không đạt | |
| 7 | Hà Nội, **tin tự dán** (như bước 3). | Như bước 3. | ☐ Đạt ☐ Không đạt | Giá rao …; đoán …; lệch …%; trong khoảng? ☐ có ☐ không |
| 8 | Thành phố bất kỳ: ở ô Đường chọn **"(Đường khác, không có trong danh sách)"**, Định giá. | Một khung đỏ "Chưa định giá được: đoạn đường này chưa có trong dữ liệu của mô hình. Hãy chọn một đường trong danh sách."; không hiện giá, khoảng hay biểu đồ. | ☐ Đạt ☐ Không đạt | |
| 9 | Hà Nội, tin mẫu, **để trống mọi ô không bắt buộc**; Định giá; mở mục "Giá trị mô hình đã dùng và nguồn". Sau đó nhập Mặt tiền = **45**, Định giá lại. | Lần 1: Mặt tiền 5, Số tầng 3, Số phòng ngủ 4, nguồn "đọc từ mô tả"; Độ rộng đường và Số phòng tắm để trống, nguồn "trống". Lần 2: thêm khung vàng "Không dùng mặt tiền bạn nhập (45 m): giá trị này nằm ngoài khoảng hợp lệ hoặc có vẻ nhập nhầm…"; mặt tiền dùng vẫn là 5 (đọc từ mô tả), giá đoán không đổi (32,0). | ☐ Đạt ☐ Không đạt | |
| 10 | **Mô tả rất ngắn:** chỉ gõ "nhà đẹp", Định giá. **Mô tả rất dài:** dán mô tả mẫu khoảng 50 lần liên tiếp, Định giá. | Ngắn: có giá + khung vàng "Mô tả trống hoặc quá ngắn. Mô hình đọc nhiều thông tin từ mô tả…". Dài: có giá, app không treo, dưới 10 giây. | ☐ Đạt ☐ Không đạt | Thời gian bản dài: … giây |
| 11 | **Tin chung cư / cho thuê:** mô tả "Cho thuê căn hộ chung cư 2 phòng ngủ, full nội thất, view sông". Sau đó thử mô tả "Bán nhà 3 tầng đang cho thuê 20 triệu/tháng, sổ hồng riêng, hẻm ô tô". | Lần 1: vẫn có giá, kèm khung vàng "Tin có dấu hiệu là căn hộ chung cư…" và "Tin có dấu hiệu là tin cho thuê…". Lần 2: KHÔNG có khung "tin cho thuê" (tin bán nhà đang cho thuê). | ☐ Đạt ☐ Không đạt | |
| 12 📷 | Thanh bên → **Tra tin tập kiểm tra cuối**. Bấm "Lấy ngẫu nhiên một tin" vài lần; thử lọc theo quận, phường. | Đầu trang: Số tin **8.324**, R² **0,8984**, Sai số trung vị **11,17%**, Tỉ lệ tin nằm trong khoảng 90% **93,2%**; dòng "Kiểm khớp: Dự đoán của app khớp mô hình đã chấm trên toàn bộ tập kiểm tra cuối." Mỗi tin hiện giá rao, giá đoán, % lệch, khoảng 90% (trong/ngoài khoảng), biểu đồ đóng góp. KHÔNG hiện tiêu đề hay mô tả của tin. | ☐ Đạt ☐ Không đạt | |
| 13 📷 | Thanh bên → **Độ tin cậy theo phường**. Xem lần lượt Đà Nẵng, TP. HCM, Hà Nội. | Đà Nẵng: dòng "Sai số trung vị trên tập kiểm tra cuối: tin biết tới đoạn đường 10,7% (6.714 tin); tin chỉ biết phường 13,7% (1.610 tin)."; bản đồ phường không nền (màu đậm = sai số lớn, ô xám = ít dữ liệu), di chuột hiện "Sai số trung vị …%"; bảng phường bên dưới (cột Sai số trung vị, Lệch trung vị, Số tin kiểm tra, Số tin học). TP. HCM, Hà Nội: khung xanh "Chưa có bản đồ phường của thành phố này; hiện bảng xếp hạng." và bảng. Phường dưới 30 tin ghi "ít dữ liệu". | ☐ Đạt ☐ Không đạt | |
| 14 | Thanh bên → **Giới hạn**. Đọc hết. | Có các mục: giá rao không phải giá giao dịch; chỉ đoạn đường có trong dữ liệu; thời gian (đoán thấp dần sau 03/2026); phạm vi (nhà đất ở Đà Nẵng, TP. HCM và Hà Nội); không phải thẩm định giá; độ chính xác (sai số trung vị Đà Nẵng 11,2%, TP. HCM 14,9%, Hà Nội 14,5%); danh sách việc cần làm để thành sản phẩm. Ghi chỗ nào lỗi thời hoặc khó hiểu. | ☐ Đạt ☐ Không đạt | |
| 15 | Tắt app: Ctrl+C trong cửa sổ PowerShell. Tải lại trang trong trình duyệt. | Cửa sổ trở về dấu nhắc lệnh; trang báo mất kết nối. | ☐ Đạt ☐ Không đạt | |

Ghi chung (câu khó hiểu, số trông lạ, chỗ chậm):

…

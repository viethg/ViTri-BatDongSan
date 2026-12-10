# Hướng dẫn dùng PoC định giá nhà đất

PoC là bản thử chạy trên máy cá nhân. Nó đoán giá/m² của một tin rao bán nhà đất ở Đà Nẵng, TP. Hồ Chí Minh và Hà Nội bằng các mô hình đã chấm trên tập kiểm tra cuối. Không cần mạng và không gửi dữ liệu đi đâu.

## Mở app

Trong PowerShell:

```powershell
cd "C:\Users\ADMIN\Desktop\New folder"
C:\Users\ADMIN\miniconda3\python.exe -m streamlit run poc/app.py --server.address localhost --server.headless true --browser.gatherUsageStats false
```

- Sau khoảng 5–10 giây, cửa sổ in "You can now view your Streamlit app" và địa chỉ (thường là `http://localhost:8501`). App không tự mở trình duyệt: mở trình duyệt ở địa chỉ đó.
- Lần định giá đầu tiên ở Đà Nẵng hoặc TP. HCM mất khoảng 20–30 giây để nạp mô hình đọc mô tả (hai thành phố dùng chung, nên chỉ chậm một lần); Hà Nội khoảng 1 giây. Các lần sau dưới 1 giây.
- Trong lần định giá đầu, cửa sổ PowerShell có thể in vài dòng như `VisibleDeprecationWarning` (của thư viện tách từ tiếng Việt) và thanh `Loading weights … 100%`. Đó là thông báo vô hại, không phải lỗi.
- Nếu app gặp lỗi, màn hình hiện khung đỏ bắt đầu bằng "App gặp lỗi" kèm gợi ý; chi tiết kỹ thuật in ở cửa sổ PowerShell.
- Tắt app bằng Ctrl+C trong cửa sổ PowerShell.

## Màn 1: Định giá một tin

1. **Chọn thành phố.** Mỗi thành phố có mô hình riêng (tên trong tài liệu dự án):

   | Thành phố | Mô hình |
   |---|---|
   | Đà Nẵng | v8 |
   | TP. HCM | h8s |
   | Hà Nội | hn_7e |

2. **Chọn quận → phường → đường** trong danh sách. Chỉ có các đoạn đường đã gặp trong dữ liệu.
   - Chọn "Đường khác" thì app từ chối đoán.
   - Nhãn "(chỉ biết phường)" (chỉ ở Đà Nẵng): đoạn đường đó chỉ định vị được tới phường.
   - Nhãn "(chưa có tin học)": đoạn đường không có tin nào trong dữ liệu học.
3. **Nhập loại hình, diện tích, tháng đăng.**
   - Tháng đăng chọn được từ 06/2025 đến **03/2026** (khoảng thời gian của dữ liệu học). Tin đăng sau 03/2026 thì chọn 03/2026; mô hình chưa biết giá sau thời điểm đó nên có thể đoán thấp.
   - Mặt tiền, số tầng, độ rộng đường, số phòng và hướng là ô không bắt buộc. Ô để trống thì mô hình đọc từ mô tả, giống cách dữ liệu học được dựng.
4. **Dán tiêu đề và mô tả**, rồi bấm **Định giá**.
5. **Giá rao của tin (tỷ đồng)**, không bắt buộc. Ô này chỉ dùng cho khối "So với khu vực"; mô hình không dùng nó khi ước tính.

Kết quả hiện ra:
- **Giá rao ước tính/m² và tổng giá rao ước tính.** Mô hình chỉ học từ **giá rao** (dữ liệu không có giá giao dịch), nên con số này là mức giá rao thường gặp (trung vị) của tin có đặc điểm như vậy, **không phải giá giao dịch hay giá trị thật**. Số viết kiểu Việt Nam: dấu phẩy thập phân, dấu chấm hàng nghìn.
- **Khoảng 90%:** giá rao của khoảng 9/10 tin tương tự nằm trong khoảng này. Cách tính ở mục "Khoảng 90% được tính thế nào" bên dưới.
- **So với khu vực** (xem mục "Khối So với khu vực" bên dưới): khoảng giá rao phổ biến của khu vực, vị trí của giá rao ước tính và giá rao của tin trên thanh, vì sao giá ước tính khác mức thường gặp của khu vực, và lịch sử giá theo tháng.
- **Lý do chính (so với mặt bằng cả thành phố):** các nhóm đặc trưng đẩy giá lên (đỏ) hoặc kéo giá xuống (xanh) so với mức chung của cả thành phố.
  - Phần trăm ghi trên mỗi thanh là xấp xỉ cho riêng nhóm đó; các phần trăm không cộng thẳng với nhau được.
- **Cụm từ ảnh hưởng nhiều nhất** trong mô tả bạn dán. Số trong mô tả đã được che (hiện là `<số>`), nên mô hình không đọc được giá hay diện tích từ mô tả.
- **Độ tin cậy của phường:** sai số trung vị của phường trên tập kiểm tra cuối. Phường có dưới 30 tin thì ghi "Ít dữ liệu".
- **Cảnh báo**, chia ba mức:
  - đỏ = từ chối;
  - vàng = nên thận trọng, ví dụ giá trị nhập ít gặp, giá trị nhập không được dùng vì ngoài khoảng hợp lệ, mô tả quá ngắn, tin có vẻ là chung cư hoặc cho thuê;
  - xanh = thông tin, ví dụ giá trị nhập khác số trong mô tả.

## Khoảng 90% được tính thế nào

Khoảng 90% là **khoảng dự đoán từ sai số ngoài fold**:
- "Sai số ngoài fold" là sai số của mô hình trên những tin nó chưa thấy khi học (dữ liệu học được chia thành nhiều phần; mỗi phần lần lượt được giữ ra, mô hình học trên các phần còn lại rồi đoán phần giữ ra). Các phần được chia theo đoạn đường, nên tin được đoán nằm trên đoạn đường mô hình chưa thấy.
- Lấy mức sai số mà 5% số tin thấp hơn (phân vị 5%) và mức mà 95% số tin thấp hơn (phân vị 95%), có hiệu chỉnh nhỏ theo cỡ mẫu. Khoảng của một tin = giá đoán nhân với hai mức này (trên thang log), nên độ rộng tương đối (theo % giá đoán) như nhau cho mọi tin của một thành phố.
- Khác nhau giữa các thành phố:
  - Đà Nẵng: sai số ngoài fold lấy bằng một lần chia riêng (4 phần, theo nhóm đoạn đường) bên trong tập học. Trên tập kiểm tra cuối, khoảng chứa 93,2% số tin; trên kiểm chéo 90,7%.
  - TP. HCM và Hà Nội: dùng thẳng sai số ngoài fold của lần kiểm chéo 5 phần (theo đoạn đường) trên dữ liệu học. Trên tập kiểm tra cuối, khoảng chứa 90,0% (TP. HCM) và 90,4% (Hà Nội) số tin; trên kiểm chéo 90,0% ở cả hai.
- Cả ba đều đo trên đoạn đường chưa thấy khi học. Với đoạn đường đã có tin học, khoảng có thể rộng hơn mức cần (chưa đo).

## Khối "So với khu vực" được tính thế nào

Khối này thêm ngày 01/12/2026 (`decision_log.md` điểm 423). Nó không đổi giá ước tính; chỉ đặt giá ước tính (và giá rao của tin nếu bạn nhập) cạnh mức giá rao của khu vực. Mọi phép so ở đây là **giá rao so với giá rao**: dữ liệu không có giá giao dịch, nên app không nói được tin "đắt" hay "rẻ" so với giá trị thật.

- **Khu vực.** App thử lần lượt ba cấp và dùng cấp đầu tiên đủ tin:
  1. phường × loại hình (ví dụ: nhà ở phường Hòa An);
  2. phường × nhóm, với hai nhóm là đất và nhà ở (nhà, biệt thự/liền kề, shophouse);
  3. quận × nhóm.

  "Đủ tin" nghĩa là có ít nhất 30 tin mô hình đã học **và** ít nhất 30 tin mô hình chưa học (tập kiểm tra cuối). Tên khu vực đang dùng được ghi trên màn hình.
- **Khoảng giá phổ biến:** từ mức 10% đến mức 90% của giá rao thật (triệu/m²) trong các tin mô hình đã học ở khu vực đó, nên 8/10 tin rao nằm trong khoảng. Vạch xanh trên thanh là trung vị. Đây là giá rao, không phải giá giao dịch.
- **Mức giá rao ước tính điển hình của khu vực:** trung bình giá ước tính của app cho các tin cùng khu vực mà mô hình chưa học (tập kiểm tra cuối). Trung bình lấy trên thang log, tức trung bình nhân.
- **Vì sao giá ước tính khác mức thường gặp của khu vực.** Với mỗi nhóm đặc trưng, lấy đóng góp của nhóm đó cho tin của bạn trừ đi đóng góp trung bình của nhóm ở các tin trong khu vực. Các hiệu này cộng lại (trên thang log) đúng bằng mức chênh giữa giá ước tính và mức điển hình, không xấp xỉ. App hiện 5 nhóm lớn nhất và gộp phần còn lại vào "Các yếu tố khác".
  - Nhóm vị trí thường nhỏ, vì các tin trong khu vực có vị trí gần nhau.
  - Đây là điều mô hình dựa vào, không phải quan hệ nhân quả. Các đặc trưng đi cùng nhau (diện tích, số phòng, số tầng) có thể chia nhau phần đóng góp, nên nên đọc theo nhóm.
- **Giá rao của tin:** app tính giá rao/m² = giá rao ÷ diện tích, rồi so với khoảng giá rao phổ biến, với giá rao ước tính và với mức điển hình. Chênh với giá ước tính nghĩa là tin rao cao/thấp hơn mức người bán khác thường rao cho căn có cùng đặc điểm (theo thông tin đã nhập), không phải đắt/rẻ so với giá trị thật; phần chênh có thể do đặc điểm mô hình không thấy.
- **Lịch sử giá:** trung vị giá rao theo tháng (06/2025–03/2026) của khu vực, chỉ vẽ tháng có từ 20 tin trở lên. Nếu chưa đủ 6 tháng đạt mức đó, app dùng cấp khu vực rộng hơn cho riêng hình này và ghi tên cấp.
- **Giới hạn:** mức điển hình lấy từ ít tin hơn khoảng giá (tập kiểm tra cuối nhỏ hơn dữ liệu học), nên ở khu vực nhỏ nó có thể lệch so với trung vị giá rao. Dữ liệu giả (chế độ thử giao diện) không có khối này.

## Màn 2: Tra tin tập kiểm tra cuối (Đà Nẵng)

- Chọn một tin, hoặc bấm "Lấy ngẫu nhiên".
- So giá rao của tin với giá rao ước tính, xem giá rao có nằm trong khoảng 90% không, và xem đóng góp theo nhóm đặc trưng.
- Không hiện tiêu đề hay mô tả của tin.
- Đầu trang có số tổng hợp và dòng kiểm khớp: "Dự đoán của app khớp mô hình đã chấm trên toàn bộ tập kiểm tra cuối". Dòng này dựa trên phép kiểm khớp: toàn bộ tập kiểm tra cuối của 3 thành phố đi qua đường tính của app cho đúng giá đoán lúc chấm, lệch 0 (chi tiết: `poc/BAO_CAO_DEM.md`).

## Màn 3: Độ tin cậy theo phường

- Bảng sai số trung vị và lệch trung vị (dương là mô hình thường đoán cao hơn giá rao) của từng phường trên tập kiểm tra cuối.
- Đà Nẵng có thêm bản đồ không nền: màu đậm là sai số lớn, ô xám là phường ít dữ liệu.
- TP. HCM và Hà Nội chỉ có bảng xếp hạng, vì máy không có ranh phường của hai thành phố này.

## Màn 4: Giới hạn (tóm tắt)

- Đoán **giá rao**, không phải giá giao dịch.
- Chỉ dùng được cho đoạn đường có trong dữ liệu.
- Mô hình học tin đăng đến 03/2026 và đoán thấp dần theo thời gian.
- Không dùng cho chung cư, tin cho thuê, thẩm định giá, cho vay hay thuế.
- Màn 4 trong app có đủ giới hạn và danh sách việc cần làm để thành sản phẩm.

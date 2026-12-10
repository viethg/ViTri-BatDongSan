# Quyết định cho Pha 1 Vinhomes (người dùng + kiến trúc sư, 29/11/2026 chiều)

Áp vào `docs/vin/SPEC_VIN.md` (bản 2), ghi vào nhật ký trước khi chạy Pha 2.

- **Q1:** giữ ngưỡng tuyệt đối [0,5; 1.500] triệu/m² như chung cư Đà Nẵng. Câu "cắt theo phân vị" trong prompt là lỗi của prompt.
- **Q2: thêm Royal City** làm đại đô thị đứng riêng (dự án Vinhomes; thường được rao không kèm chữ "Vinhomes"). Chỉ nhận tin ở Hà Nội, quận Thanh Xuân, để tránh trùng tên. Áp cùng cách kiểm cho "Times City" ghi trống chữ "Vinhomes" (Hai Bà Trưng) nếu chưa được bắt. Báo số tin thêm. Không dùng giá khi quyết.
- **Q3: không chọn (a), (b) hay (c); dùng phương án (d)**:
  - Lý do: nhóm "(chưa rõ phân khu)" chứa cả căn của phân khu đang được kiểm tra. Để nó ở phần học thì mức giá đại đô thị và văn bản đã "thấy" phân khu đó, cả ở phần CV lẫn tập khóa. Báo riêng tập con tin rõ phân khu (a) không gỡ được điều này, vì nhiễm nằm ở phần học.
  - **Kịch bản chính và chấm tập khóa dùng chỉ tin rõ phân khu, cả khi học lẫn khi kiểm.** Nhóm "chưa rõ" không vào tập khóa (đồng ý với đề xuất).
  - Nhóm "chưa rõ" vẫn dùng ở hai kịch bản phân tích (đại đô thị chưa thấy; ngẫu nhiên theo tài sản), nơi nó không gây nhiễm vì đi cùng đại đô thị hoặc cùng tài sản.
  - Thêm một bản độ nhạy, khai báo trước: kịch bản chính nhưng có nhóm "chưa rõ" trong phần học. Báo như **cận trên lạc quan**, không dùng để quyết.
  - Không làm (b).
- **Q4:** giữ thứ tự như 25/11 (khử trùng lặp trước, nhận diện sau). Khoảng 340 tin bị mất (khoảng 2%) ghi vào giới hạn.
- **Q5:** điểm Ridge + 6 cờ còn nghĩa với căn hộ (như đề xuất). Ghi tên 6 cờ vào đặc tả.
- **Q6:** thêm "view hồ/công viên" vào danh sách đo, trong cùng lượt đọc mù 50 tin (không thêm lượt).
- **Q7:** đồng ý Overpass, ưu tiên thấp, giãn cách truy vấn. Lưu ở `data/external/osm_vin/`, không vào git. Nếu tải được lớp đường có tên và POI của TP. HCM thì để file riêng, dễ dùng lại (phiên ba sẽ đọc, chỉ đọc).
- **Q8:** Hưng Yên dùng mốc trung tâm và sân bay của Hà Nội.
- **Bảng hai cấp, 5 dòng "CẦN DUYỆT":** người dùng quyết trong `ban_do_ten.csv`. Dòng nào người dùng để trống thì theo đề xuất của phiên phụ.
- **Thời gian người dùng:** kiểm regex giảm còn 15 tin (thay 20), bảng tọa độ chỉ duyệt các dòng phiên phụ đánh dấu không chắc.

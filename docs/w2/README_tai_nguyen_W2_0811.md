# W2: tài nguyên chuẩn bị (tạo 08/11/2026)

Chép cả thư mục `W2/` vào thư mục dự án.

| File | Dùng để | Trạng thái |
|---|---|---|
| `A_ranh_gioi_phuong.md` | Nguồn ranh giới phường, phát hiện NQ 1251 (47 phường), prompt cho LLM | Nguồn đã tra; số cấp hành chính trong file HDX chưa xác nhận |
| `ward_crosswalk_2020_to_2025.csv` | Bảng quy đổi phường cũ → 47 phường theo NQ 1251 (để gộp đa giác) | Lấy từ bài báo; cần đối chiếu với tên phường trong dữ liệu |
| `B_nguon_anh_ve_tinh.md` | So sánh nguồn ảnh, kích thước ảnh zoom 18 ở Đà Nẵng, đề xuất Esri | Điều khoản tải hàng loạt chưa đọc |
| `street_norm.py` | Chuẩn hóa tên đường/phường (29/3 ↔ Đường 29 Tháng 3, Số 5, 14B, Hải Châu I) và so khớp | 26 test đạt (`python street_norm.py`) |
| `label_tool.html` | Gán nhãn tay offline: mở CSV (cột `id`, `description`, tùy chọn `name`), xuất `labels.csv` | Đã chạy thử trong trình duyệt |

## Prompt cho LLM (phiên sau, theo thứ tự)
1. **Kiểm tra tên phường:** làm mục "Prompt cho LLM" trong `docs/w2/A_ranh_gioi_phuong.md`.
2. **Resolver lại:** dùng `src/lib/street_norm.py` (`norm_key`, `match_names`) để chuẩn hóa tên đường trong `df_scope.parquet`; in số tên đường trước/sau chuẩn hóa, số đơn vị đường × phường trước/sau; nếu có danh sách tên đường OSM cũ thì chạy `match_names` và in tỉ lệ exact/fuzzy/none trên 50.537 tin; liệt kê 20 tên không khớp nhiều tin nhất. Ghi số vào `results_summary.md` mục Tuần 2. Không đổi `df_scope`.
3. **Mẫu gán nhãn:** lấy ngẫu nhiên 150 tin từ `df_scope.parquet` (seed 42, chia đều nhà/đất), xuất `data/labels/label_sample.csv` với cột `id, name, description, property_type_name`; `id` phải nối ngược được về tin gốc.

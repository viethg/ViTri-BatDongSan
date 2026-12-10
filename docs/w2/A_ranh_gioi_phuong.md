# A. Ranh giới phường Đà Nẵng: nguồn và cách dựng (chuẩn bị tuần 2)

Ngày tra cứu: 08/11/2026. Mức tin cậy ghi rõ ở từng dòng.

## Phát hiện chính: dữ liệu dùng tên phường theo Nghị quyết 1251, không phải tên trước 2025
- Nghị quyết 1251/NQ-UBTVQH15, hiệu lực **01/01/2025**: Đà Nẵng còn **8 đơn vị cấp huyện, 47 đơn vị cấp xã** ([Báo Đà Nẵng](https://baodanang.vn/english/politics/202411/da-nang-to-have-36-wards-from-2025-onwards-3992889)).
- Tập đã lọc của mình có đúng **47 phường** (Bảng 2 báo cáo tuần 1). Tin đăng từ 6/2025 đến 3/2026, dùng tên trước sáp nhập 01/07/2025, nên khả năng cao là tên theo NQ 1251. **Cần kiểm chứng** bằng cách đối chiếu danh sách tên phường trong dữ liệu với `ward_crosswalk_2020_to_2025.csv` (ví dụ: dữ liệu không được có "Hòa Khê", "Tam Thuận", "Hải Châu I"; phải có "An Hải Nam", "Hải Châu").
- Hệ quả: không cần tìm ranh giới "đúng năm 2025". Lấy ranh giới cũ (2018–2020) rồi **gộp đa giác theo bảng quy đổi** là ra 47 đơn vị. Kiểm tra số học: trước NQ 1251 có 56 đơn vị cấp xã; 9 đơn vị bị nhập (7 phường nhập vào phường khác, 2 cặp gộp thành phường mới) → 47.
- Giới hạn: 2 điều chỉnh "một phần" (một phần Hòa Minh → Thanh Khê Tây; một phần Thuận Phước → Thanh Bình) không tái tạo được bằng gộp đa giác; ghi vào phần giới hạn, ảnh hưởng nhỏ.

## Nguồn ranh giới cũ (thứ tự thử)
| # | Nguồn | Cấp | Năm | Giấy phép | Ghi chú |
|---|---|---|---|---|---|
| 1 | [HDX COD-AB Việt Nam](https://data.humdata.org/m/dataset/cod-ab-vnm) (`vnm_adm_gov_20201027.zip`, SHP 25,9 MB) | Trang không ghi cấp; tên file gợi ý có cấp xã, **chưa xác nhận** | 27/10/2020 | CC BY-IGO (dùng được, ghi nguồn) | Nguồn: Chính phủ VN qua OCHA. Ưu tiên vì giấy phép rõ. |
| 2 | GADM 4.1, `gadm41_VNM` cấp 3 | Xã/phường | khoảng 2018 (chưa xác nhận) | Miễn phí cho học thuật, không phân phối lại | Có gói R [gadmVN](https://github.com/epix-project/gadmVN); có [bài gán mã hành chính chính thức cho GADM cấp phường](https://hal-enpc.archives-ouvertes.fr/hal-01917034). |
| 3 | GADM 2.8 (2015) qua [Stanford](https://geo.nyu.edu/catalog/stanford-dk039bc2779) | Cấp 3 | 2015 | Không ghi trên trang | Cũ hơn, chỉ dùng nếu 1 và 2 hỏng. |
| 4 | OSM (Overpass, `admin_level=8`) | Phường | Hiện hành | ODbL | Có thể đã đổi sang ranh giới sau 01/07/2025; là lý do lần trước trả 0 đa giác (truy vấn có thể dùng sai admin_level). |

Không dùng: [Free-GIS-Data](https://github.com/nguyenduy1133/Free-GIS-Data) (chỉ có điểm trụ sở xã sau 2025, ranh giới chỉ cho Thủ Đức); GeoPostcodes (trả phí).

## Lưu ý về cách đặt tên
Tên trong ranh giới cũ có thể không dấu hoặc khác kiểu viết ("Hai Chau I", "Hải Châu 1"). So khớp sau khi chuẩn hóa (bỏ dấu, chữ thường, "I"→"1"), dùng `street_norm.py` (hàm `norm_key`).

## Prompt cho LLM (chạy ở phiên sau)
> Đọc `docs/w2/A_ranh_gioi_phuong.md` và `data/reference/ward_crosswalk_2020_to_2025.csv`. (1) In danh sách 47 tên phường trong `df_scope.parquet` kèm quận; đối chiếu với cột `ten_cu` và `ten_moi_2025`; báo tên nào là tên cũ, tên nào không có trong bảng. (2) Hỏi tôi trước khi tải `vnm_adm_gov_20201027.zip` từ HDX (25,9 MB); tải xong thì lọc Đà Nẵng, liệt kê các cấp hành chính có trong file. (3) Nếu có cấp xã: gộp đa giác theo bảng quy đổi (dissolve), so tên với 47 phường trong dữ liệu, in số khớp, lưu `figures/` một bản đồ 47 phường có nhãn. (4) Nếu không có cấp xã: dừng lại, báo tôi để thử GADM. Không tự sửa vòng lặp dài.

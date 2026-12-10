# B. Nguồn ảnh vệ tinh: so sánh nhanh (chuẩn bị tuần 2)

Ngày tra cứu: 08/11/2026. "Đã kiểm" = đọc từ trang chính thức hôm nay; "chưa kiểm" = cần đọc điều khoản trước khi tải hàng loạt.

## Kích thước ảnh cần (tính được, không phụ thuộc nguồn)
Ở vĩ độ Đà Nẵng (khoảng 16°B), độ phân giải mức zoom 18 = 156.543 × cos(16°) / 2^18 ≈ **0,57 m/điểm ảnh**, nên ảnh 256×256 bao phủ khoảng **147 m**, đúng như paper gốc (khoảng 150 m). Ước tính khối lượng: 3.967 đơn vị × khoảng 3 điểm/đơn vị ≈ 12.000 ảnh; JPEG 256×256 khoảng 20 KB → khoảng 240 MB (ước tính thô, số điểm thật phụ thuộc chiều dài đoạn đường).

## So sánh
| Nguồn | Độ phân giải | Điều khoản / giới hạn | Nhận xét |
|---|---|---|---|
| **Esri World Imagery** | Đã kiểm: 1 m ở phần lớn thế giới, 0,3 m ở một số đô thị lớn; zoom tối đa 19–21 tùy gói ([tài liệu Esri](https://doc.arcgis.com/en/data-appliance/2022/maps/world-imagery.htm)). Đà Nẵng 0,3 m hay 1 m: chưa kiểm. | Ghi nguồn bắt buộc: "Sources: Esri, Maxar, Earthstar Geographics, and the GIS User Community" (đã kiểm). Quyền tải hàng loạt và lưu để huấn luyện: **chưa kiểm** ([thảo luận cộng đồng Esri](https://community.esri.com/t5/arcgis-online-questions/current-terms-of-use-for-http-services/td-p/173432)). | Ứng viên chính để thử 30 đơn vị. |
| Google Map Tiles API (2D, vệ tinh) | Cao | Đã kiểm: giới hạn 15.000 tile/ngày/dự án, 6.000/phút ([Google](https://developers.google.com/maps/documentation/tile/usage_limits?hl=en)). Lưu trữ, phân tích tile: trang không nói, chuyển sang Terms of Service, **chưa kiểm** (thường hạn chế). | Rủi ro điều khoản cao nhất. |
| Bing Maps (paper gốc dùng) | Cao | Microsoft đang ngừng Bing Maps for Enterprise, khuyến nghị chuyển sang Azure Maps ([thông báo trên cộng đồng Esri](https://community.esri.com/t5/arcgis-online-questions/action-required-announcing-bing-maps-for/m-p/1619482)); mốc thời gian **chưa kiểm**. | Không nên xây quy trình trên nguồn sắp ngừng. |
| Sentinel-2 (Copernicus) | 10 m | Miễn phí, mở (hiểu biết chung, chưa đọc lại hôm nay) | Ảnh 147 m chỉ còn khoảng 15×15 điểm ảnh: quá thô cho mức đơn vị; chỉ hợp cho cửa sổ lớn (khoảng 1–2,5 km) như chỉ số mật độ xây dựng, cây xanh. |

## Đề xuất
1. Thử **Esri World Imagery, zoom 18, 256×256** trên 30 đơn vị; ghi nguồn đúng câu ở trên; trước khi tải toàn bộ, đọc điều khoản dịch vụ và ghi kết luận vào `decision_log.md`.
2. Dự phòng hợp pháp: Sentinel-2 ở cửa sổ lớn, dùng như đặc trưng bổ sung nếu Esri không được phép.
3. Lưu kèm mỗi ảnh: nguồn, zoom, tọa độ tâm, ngày tải (Esri không cho ngày chụp trực tiếp qua tile).

# geo_q: danh sách ý đặc trưng vị trí cấp căn (06/12/2026, điều phối; ghi trước khi chạy, điểm 473)

Mọi ý tính từ: tọa độ của căn, OSM trích từ `vietnam-261128.osm.pbf`, và giá của các tin **thuộc phần học của fold**. Không tải dữ liệu mới. Ký hiệu "đi" = theo mạng đường (networkx), "bay" = đường thẳng.

## A. Mạng hẻm và đường (đồ thị)
| Mã | Ý |
|---|---|
| A1 | Quãng đi tới đường không phải hẻm gần nhất (m) |
| A2 | Số cấp hẻm / số lần rẽ trên lộ trình A1 |
| A3 | Căn nằm trong hẻm cụt (lộ trình từ căn có nút bậc 1 trong 50 m, hoặc đoạn gần nhất là nhánh cụt) |
| A4 | Quãng đi tới đường primary/secondary gần nhất |
| A5 | Độ quanh co: quãng đi / quãng bay tới đường lớn |
| A6 | Bậc của nút gần nhất (giao lộ nhiều nhánh) |
| A7 | Chiều dài đoạn đường chứa căn (đoạn ngắn = hẻm nhỏ) |
| A8 | Loại `highway` của đoạn gần nhất (residential/service/footway/track/...) |

## B. Tiếp cận tiện ích theo đường đi
| Mã | Ý |
|---|---|
| B1 | Quãng đi tới chợ/siêu thị gần nhất |
| B2 | Quãng đi tới trường học gần nhất |
| B3 | Quãng đi tới bệnh viện/phòng khám gần nhất |
| B4 | Quãng đi tới trung tâm tỉnh (điểm trung tâm chốt trước, ghi định nghĩa) |
| B5 | Số tiện ích trong 800 m đi bộ theo mạng (vùng đi bộ ~10 phút) |
| B6 | Quãng đi / quãng bay tới trung tâm (bị sông, kênh chắn) |

## C. Độ trung tâm mạng đường (kiểu space syntax)
| Mã | Ý |
|---|---|
| C1 | Closeness trong bán kính 500 m |
| C2 | Closeness trong bán kính 1.000 m |
| C3 | Betweenness xấp xỉ (lấy mẫu, seed 42), bán kính 1.000 m |
| C4 | Mật độ giao lộ trong 300 m |
| C5 | Mật độ ngõ cụt trong 300 m |

## D. Hình học lô, khối nhà
| Mã | Ý |
|---|---|
| D1 | Quãng bay tới giao lộ gần nhất (dấu hiệu lô góc) |
| D2 | Số đường có tên trong 15 m (dấu hiệu hai mặt tiền) |
| D3 | Căn nằm trong một khối nhà OSM (0/1) |
| D4 | Diện tích khối nhà OSM chứa hoặc gần nhất (≤ 20 m) |
| D5 | Mật độ khối nhà trong 30 m |
| D6 | Tỉ lệ phủ công trình trong 50 m |

## E. Môi trường (bất lợi, thuận lợi) trong bán kính nhỏ
| Mã | Ý |
|---|---|
| E1 | Đường sắt trong 300 m (khoảng cách, có/không) |
| E2 | Landuse công nghiệp trong 300 m |
| E3 | Nghĩa trang trong 300 m |
| E4 | Motorway/trunk trong 100 m (ồn) |
| E5 | Kênh rạch (waterway=canal/drain) trong 100 m |
| E6 | Sông lớn/hồ trong 200 m (cảnh quan) |
| E7 | Công viên/mảng xanh trong 300 m |
| E8 | Chùa/nhà thờ trong 100 m |

## F. Giá và thị trường lân cận (chỉ từ phần học của fold, đơn vị khác)
| Mã | Ý |
|---|---|
| F1 | Giá/m² trung vị các tin trong 100 m (+ số tin) |
| F2 | Như F1, 200 m |
| F3 | Như F1, 300 m |
| F4 | Trung bình trọng số khoảng cách của 10 tin gần nhất |
| F5 | Phần dư của mô hình E+ (ngoài fold, lồng) trung bình trong 300 m, kiểu kriging phần dư |
| F6 | Mật độ tin rao trong 300 m (nguồn cung) |
| F7 | Tỉ lệ Đất/Nhà riêng trong 300 m |
| F8 | Giá lân cận **cùng loại** (Đất với Đất, Nhà với Nhà) trong 300 m |

## G. Bối cảnh OSM nhiều bán kính tại căn
| Mã | Ý |
|---|---|
| G1 | Số POI trong 50 m |
| G2 | Số POI trong 100 m |
| G3 | Tổng chiều dài đường theo cấp trong 200 m |
| G4 | Độ đa dạng loại POI (entropy) trong 300 m |

**Tổng: 45 ý.**

Không làm (ghi lý do):
- Cao độ/ngập (DEM): phải tải dữ liệu.
- Ảnh vệ tinh tại căn: không có ảnh cho các tỉnh này.
- Mô tả tin: cấm đọc ở bộ Kaggle.

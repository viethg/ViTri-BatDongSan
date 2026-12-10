# Bổ sung tuần 6: kiểm chứng sau buổi trình bày (09/12/2026)

> Mọi phép thử mô hình đều là **phân tích sau**, đo trên **xác thực chéo phần phát triển** (không mở tập kiểm tra cuối, không đổi mô hình cuối).

---

## 1. Mức giảm sai số nhờ bản đồ OSM là thật, không phải do nhiễu

**Câu hỏi:** Bản đồ mở OpenStreetMap (OSM) ở Việt Nam thiếu nhiều; mức giảm sai số có bị ảo hay đổi khác nếu OSM đầy đủ hơn không?

| Phép kiểm chứng | Kết quả chính (sai số MdAPE) | Ý rút ra |
|---|---|---|
| **OSM đầy đủ tới đâu?** (so với Overture Places) | OSM chỉ có **12,4%** số tiện ích ở Đà Nẵng và **7,2%** ở TP. HCM cũ | OSM rất thưa |
| **Làm OSM tệ đi** (Đà Nẵng: xóa tới 60% điểm, dời 200 m, thêm 40% điểm giả) | Giữ **99–100%** mức giảm ở đơn vị chưa có tin; **95–100%** khi cả phường chưa có tin | Không nhạy với nhiễu |
| **Làm OSM đầy đủ hơn thật** (Đà Nẵng: gộp Overture, gấp 3,6 lần số điểm) | Chênh lệch ở cả 3 kịch bản: **−0,09**, **+0,18**, **+0,34 điểm %** (đều chứa 0) | Thêm tiện ích không đổi kết quả |
| **Cấp từng BĐS** (bộ thứ hai: gộp Overture) | **−0,34 điểm %** (chứa 0 ở lần chia chính; **−0,40** trung bình 5 lần chia) | Chỉ là dấu hiệu nhỏ |

- **Lý do:** OSM tuy thưa nhưng vẫn xếp đúng thứ hạng khu nào nhiều tiện ích, khu nào ít tiện ích (tương quan thứ hạng **0,86–0,97**).

---

## 2. Đa giác chỉ giúp một ít ở kết cấu khu xung quanh

**Câu hỏi:** Dùng đa giác khối nhà, khối phố hay thửa đất có giảm thêm sai số cho từng BĐS không?

| Loại đa giác (bộ thứ hai) | Sai số thay đổi | Dùng được không? |
|---|---|---|
| **Kết cấu khối nhà quanh BĐS** (Open Buildings, 30–120 m) | **−0,55 điểm %** (đạt ở **9/9** cách chia ô vuông 1–5 km) | **Có, lợi ích nhỏ có thật** (~20 triệu/căn) |
| **Khối nhà ngay tại BĐS** | Gần **0** | **Không** (tin rao đã có diện tích, hẻm) |
| **Khối phố khép từ mạng đường OSM** | **+0,02 điểm %** (chứa 0) | **Không** (trong cùng đơn vị tin ở sâu rẻ hơn mép **13,4%**, nhưng mô hình đã có tọa độ và hẻm) |
| **Đa giác thửa đất thật** (cổng quy hoạch TP. HCM, 50 tin) | Chỉ **18%** khớp diện tích tin (lệch ≤ 20%) | **Không** (thửa trả về lớn gấp **4,6 lần** BĐS) |

---

## 3. Không có nguồn công khai đạt ngưỡng; chưa đưa hai yếu tố vị trí mới lên kết luận

- **Nguồn công khai (củng cố Đề xuất 1 — tự lưu tọa độ khi nhập BĐS):**
  - Kiểm **17 trang tin rao**: không trang nào đạt ngưỡng tọa độ từng tin (`guland.vn` Đà Nẵng trùng tọa độ 22,4%, TP. HCM có 61,3% tin cách đường > 50 m; thực tế chỉ ~20% tin đúng đường có tọa độ).
  - Kiểm **3 cổng quy hoạch**: không có bộ địa chính mở hay dịch vụ tải hàng loạt đa giác thửa.
- **Hai yếu tố vị trí mới (chưa đưa vào kết luận chính):**
  - **Đường bay:** giá/m² thấp hơn **3,7%** (Đà Nẵng) và **4,7%** (TP. HCM cũ), khoảng tin cậy đều chứa 0 → **chưa phát hiện**.
  - **Gần tuyến quy hoạch ≤ 500 m:** TP. HCM cũ +4,3% (chứa 0). Đà Nẵng rẻ hơn **15,8%** (chủ yếu gần tuyến đường sắt cao tốc quy hoạch), nhưng có thể do tuyến được vạch qua vùng vốn rẻ → cần xem bản đồ trước khi kết luận.

---

## 4. Kết luận gọn (bổ sung cho trang 9–10 slide v16)

1. **Mức giảm sai số nhờ OSM là thật:** dữ liệu tiện ích thưa hơn hay đầy đủ gấp 3,6 lần thì kết quả ở Đà Nẵng vẫn đứng vững.
2. **Đa giác giúp một ít ở kết cấu khu xung quanh** (−0,55 điểm %); khối nhà tại BĐS, khối phố từ mạng đường và thửa đất từ cổng quy hoạch chưa giúp thêm cho mô hình.
3. **Chưa có nguồn công khai đạt chuẩn** cho tọa độ từng BĐS hay đa giác thửa, nên hướng đúng vẫn là tự ghim tọa độ khi nhập dữ liệu.

> **Còn tồn:** chưa chạy `geo_qhkt` (khảo sát `qhkt.hochiminhcity.gov.vn` và lớp biệt thự My Maps do thiếu link lớp); chưa cập nhật [decision_log.md](../../decision_log.md) (cho `geo_sim2`, `geo_kp`), [HANDOFF.md](../../HANDOFF.md) và chưa commit đợt 09/12.

---

## Nguồn chi tiết (tra cứu khi cần)

| Nội dung | File báo cáo |
|---|---|
| Độ bền OSM ở Đà Nẵng, độ bền nhóm khối nhà quanh BĐS | [geo_sim_ket_qua.md](../giao_viec/geo_sim_ket_qua.md), [geo_sim2_ket_qua.md](../giao_viec/geo_sim2_ket_qua.md) |
| So sánh OSM với Overture (Đà Nẵng & cấp từng BĐS) | [geo_ov_ket_qua.md](../giao_viec/geo_ov_ket_qua.md), [geo_ov3_ket_qua.md](../giao_viec/geo_ov3_ket_qua.md) |
| Đa giác khối phố khép từ mạng đường OSM | [geo_kp_ket_qua.md](../giao_viec/geo_kp_ket_qua.md) |
| Khảo sát 17 trang tin rao, `guland`, thửa đất TP. HCM | [geo_ng_ket_qua.md](../giao_viec/geo_ng_ket_qua.md), [geo_gl_ket_qua.md](../giao_viec/geo_gl_ket_qua.md), [geo_thua_ket_qua.md](../giao_viec/geo_thua_ket_qua.md) |
| Đường bay & hạ tầng sắp có | [geo_hb_ket_qua.md](../giao_viec/geo_hb_ket_qua.md) |

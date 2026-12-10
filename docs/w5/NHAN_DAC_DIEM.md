# Bảng nhãn đặc điểm căn hộ (w5) — dùng chung cho gán tay, regex và LLM

Bản 1, 04/12/2026 (điều phối). Mỗi tin đọc **tiêu đề + mô tả**. Chỉ ghi điều tin **nói rõ**. Không suy từ giá, không đoán. Không chắc thì chọn "không rõ" và ghi lý do vào cột `ghi_chu`.

| Cột | Giá trị | Cách gán |
|---|---|---|
| `tang_so` | số nguyên, hoặc để trống | Tầng của **căn đang bán**. "Tầng 12", "tầng 12A", mã căn "A-1205" / "1205" (hai chữ số cuối là số căn, phần trước là tầng) → 12. **Không** lấy số tầng của tòa ("tòa 30 tầng"), tầng hầm, tầng tiện ích. "12A" ghi 12 và ghi chú "12A". |
| `tang_nhom` | thap / trung / cao / khong_ro | Theo chữ của tin ("tầng thấp", "tầng trung", "tầng cao", "tầng đẹp" → khong_ro). Có `tang_so` thì vẫn ghi nhóm theo chữ nếu tin có ghi; không có chữ thì khong_ro. |
| `view` | mat_nuoc / cong_vien / thanh_pho / noi_khu / khong_ro | View **cụ thể** của căn: sông, hồ, biển → mat_nuoc; công viên → cong_vien; "view thành phố", "view Landmark", "view thoáng toàn thành phố" → thanh_pho; "view nội khu", "view bể bơi nội khu" → noi_khu. "View đẹp", "view thoáng" không kèm đối tượng → khong_ro. Nhiều loại thì chọn loại nêu trước và ghi chú. |
| `can_goc` | co / khong_ro | "Căn góc", "hai mặt thoáng", "3 mặt thoáng" → co. |
| `loai_can` | thuong / studio / duplex / penthouse / shophouse / dual_key / khac | Mặc định thuong. "Sky villa", "thông tầng" → duplex. "Shophouse khối đế", "kiot" → shophouse. |
| `noi_that` | tho / co_ban / day_du / cao_cap / khong_ro | "Bàn giao thô" → tho; "nội thất cơ bản", "nội thất chủ đầu tư" → co_ban; "full nội thất", "đầy đủ nội thất" → day_du; "nội thất cao cấp", "nhập khẩu" → cao_cap. |
| `so_hong` | co_so / hdmb / cho_so / khong_ro | "Sổ hồng", "sổ đỏ", "đã có sổ", "sổ lâu dài" → co_so; "hợp đồng mua bán", "HĐMB" mà không nói đã có sổ → hdmb; "chờ sổ", "sắp ra sổ" → cho_so. |
| `nguoi_dang` | chu_dau_tu / ban_lai / khong_ro | chu_dau_tu: tin của chủ đầu tư hoặc đại lý phân phối (mở bán, giỏ hàng, booking, quỹ căn, chính sách bán hàng, "giá gốc chủ đầu tư"). ban_lai: chủ nhà hoặc môi giới bán căn đã mua ("chính chủ cần bán", "bán lại", "chuyển nhượng"). |
| `uu_dai` | co / khong | Có nhắc chiết khấu, hỗ trợ lãi suất, ân hạn nợ gốc, thanh toán giãn → co. |
| `chiet_khau_pct` | số, hoặc để trống | % chiết khấu nêu rõ. "Lên tới 15%" → 15, ghi chú "lên tới". |
| `loai_hinh` | thuong_mai / noxh / tai_dinh_cu / tap_the / mini / condotel_50nam / khong_ro | Mặc định thuong_mai. "Nhà ở xã hội", "NOXH" → noxh; "tái định cư" → tai_dinh_cu; "tập thể", "khu tập thể", "KTT" → tap_the; "chung cư mini", "CCMN" → mini; "condotel", "officetel", "sở hữu 50 năm" → condotel_50nam. |
| `tinh_trang` | dang_xay / da_ban_giao / khong_ro | "Đang xây", "dự kiến bàn giao quý …" → dang_xay; "đã bàn giao", "đang ở", "đã có người ở", "đang cho thuê" → da_ban_giao. |
| `nam_ban_giao` | số năm, hoặc để trống | Năm bàn giao hoặc năm xây nếu tin ghi. |
| `ghi_chu` | chữ tự do | Ca khó, lý do chọn "không rõ". |

**Quy ước bổ sung (04/12 tối, chốt sau 50 tin đầu):**
1. **Thuộc tính của căn hay của dự án.** Thuộc tính của căn (tầng, view, căn góc, nội thất, sổ hồng) chỉ lấy từ câu nói về **chính căn đang bán**. Câu nằm trong đoạn giới thiệu dự án hoặc nói về căn khác trong danh sách → khong_ro. Thuộc tính của dự án (`loai_hinh`, `tinh_trang`, `nam_ban_giao`) được lấy từ đoạn giới thiệu dự án.
2. **Tin bán nhiều căn** (danh sách nhiều căn, tin tổng hợp): các cột của căn để khong_ro hoặc để trống; ghi `NHIEU_CAN` ở đầu `ghi_chu`.
3. **Sổ hồng:** co_so chỉ khi sổ **đã có** ("đã có sổ", "sổ sẵn", "sổ hồng chính chủ"). "Sở hữu lâu dài" hay "sổ hồng lâu dài" ở dự án **đang xây hoặc chưa bàn giao** nói về hình thức sở hữu, nên → khong_ro (hoặc hdmb nếu tin nhắc hợp đồng mua bán). Ở căn **đã có người ở hoặc đã bàn giao**, "sổ hồng lâu dài", "pháp lý: sổ hồng" → co_so.
4. **Nội thất:** "nội thất liền tường" → co_ban, kể cả khi ghi "full nội thất liền tường". "Không nội thất" → tho.
5. **Ưu đãi:** quà tặng (chỗ đậu xe, gói nội thất, phí quản lý) cũng tính là ưu đãi → co.
6. **Người đăng khi tín hiệu mâu thuẫn:**
   - câu nói rõ người bán ("chính chủ", "bán lại", "chuyển nhượng", "nhà mình") thắng chữ "giỏ hàng"/"quỹ căn" → ban_lai;
   - nội dung là chính sách bán hàng của chủ đầu tư (chiết khấu, ân hạn, phòng kinh doanh chủ đầu tư) thắng tiêu đề kiểu "bán gấp" → chu_dau_tu;
   - hai phía ngang nhau → khong_ro.
7. **Tình trạng:** "dọn vào ở ngay", "đang ở", "gần như chưa ở", "giao nhà ngay" → da_ban_giao.
8. **Penthouse:** "tầng penthouse" của một căn thường (tầng trên cùng) → `loai_can=thuong`, vẫn ghi `tang_so`. "Penthouse-duplex" → penthouse. Officetel → `loai_hinh=condotel_50nam`.
9. **Không lấy tầng** từ số phòng ở dòng liên hệ, hay từ mã căn bị che số. Tầng ghi dạng khoảng ("16–20") → để trống `tang_so`, `tang_nhom` theo chữ nếu có. "Lầu N" → ghi đúng N như tin viết, `ghi_chu` ghi `LAU` (cách đếm lầu có thể lệch một tầng; để phân tích sau xử lý).
10. **Ưu đãi chỉ tính khi bên bán (chủ đầu tư, đại lý, chủ nhà) đưa ra.** "Ngân hàng hỗ trợ vay, lãi suất ưu đãi x%" → khong. "Bớt lộc", "có thương lượng" → khong. Chữ "ưu đãi" chung chung nhưng do bên bán đưa ra → co. Nhiều mức chiết khấu → ghi mức cao nhất vào `chiet_khau_pct`, kèm ghi chú.
11. **Nội thất theo tiêu chuẩn bàn giao của chủ đầu tư** ("bàn giao thiết bị cao cấp", "nội thất bàn giao cao cấp", "bàn giao hoàn thiện") → co_ban. cao_cap chỉ dùng khi căn đã được làm thêm nội thất cao cấp ngoài phần bàn giao.
12. **View công viên nội khu, hồ bơi nội khu** → noi_khu. cong_vien chỉ dùng cho công viên ngoài dự án.
13. **Người đăng:** chỉ có chữ "cần bán", "bán nhanh", "bán gấp" thì chưa đủ → khong_ro. ban_lai cần một câu như "chính chủ", "chủ bán", "tôi bán", "bán lại", "chuyển nhượng", "sang nhượng", "nhà mình", "gia đình cần bán", "đã thanh toán x%", "nhượng lại suất", "chuyển đổi đầu tư".
14. **Loại hình:** "căn hộ thương mại dịch vụ", "HĐMB 50 năm" → condotel_50nam.
15. **Năm bàn giao ghi dạng khoảng** ("cuối 2025 – đầu 2026") → ghi năm đầu, kèm ghi chú.
16. **Căn chính kèm giỏ hàng** (thêm 04/12, điểm 431): tin có một căn chính (tiêu đề, giá chính) rồi liệt kê "giỏ hàng" căn khác → gán cột của căn theo căn chính, bỏ qua giỏ hàng. Chỉ tin danh sách không có căn chính mới ghi NHIEU_CAN (quy ước 2).

**Ghi chú:**
- Hướng ban công, số phòng, diện tích đã có cột gốc, không gán.
- Người gán không xem giá của tin khi gán (file mẫu không có cột giá).
- Đo độ đúng: với mỗi cột, so bộ đọc (regex hoặc LLM) với nhãn tay. Precision tính trên các tin bộ đọc gán giá trị khác "khong_ro"/trống. Ngưỡng dùng: precision ≥ 0,9. Recall báo kèm.

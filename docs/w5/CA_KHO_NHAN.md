# Ca khó khi gán nhãn 150 tin (điều phối) — để người dùng kiểm sâu

04/12/2026. **Người dùng mở file này SAU KHI đã gán xong 50 tin của mình**, để không bị ảnh hưởng (nhãn của người dùng dùng để đo độ khớp người–máy).

Nhãn gộp: `data/labels/w5/nhan_dieu_phoi.csv` (md5 `8fc870449a88d8b895938b3f4494b478`). Quy tắc: `docs/w5/NHAN_DAC_DIEM.md` (gồm 15 quy ước bổ sung chốt trong lúc gán).

## 1. Cách làm và kiểm
- Ba người gán (tác tử của điều phối), mỗi người 50 tin, cùng quy tắc. Sau lần gán đầu, điều phối chốt 15 quy ước từ các ca khó, và cả ba soát lại theo quy ước.
- Gộp: áp quy ước 2 cho 22 tin nhiều căn (đổi 3 ô); `loai_can` của 9 tin nhiều căn để trống; tin 108 đổi view → noi_khu.
- Điều phối soát ngẫu nhiên 8 tin (34, 86, 91, 100, 115, 125, 131, 136), khoảng 100 ô: sai 2 ô, cùng ở tin 91, đã sửa (`nguoi_dang` → ban_lai vì "đã đóng 5%"; `tinh_trang` → da_ban_giao vì đang cho thuê).

## 2. Ca khó theo loại (stt; một câu lý do)
**Tầng — bẫy cho bộ đọc tự động**
- 88, 90: "tầng 1 / tầng 2" là hai sàn của căn duplex, không phải tầng của căn.
- 91: "tầng 35" là tầng tiện ích trên mái.
- 27: "tầng 24 tầng penthouse" là căn thường ở tầng trên cùng → tang_so 24, loai_can thuong.
- 115, 94, 99: tầng ghi dạng khoảng ("16–20", "14–23", "trên 20") → để trống số tầng.
- 139: "lầu 1" (cách đếm lầu có thể lệch một tầng) → ghi 1, ghi chú LAU.
- 29: số phòng chỉ có ở dòng liên hệ; 32, 55: mã căn bị che hoặc không suy ra được tầng.

**Người đăng (chủ đầu tư hay bán lại)**
- 12, 49, 141: tiêu đề "bán gấp", "chủ bán", nhưng nội dung là chính sách chủ đầu tư → chu_dau_tu.
- 13, 33, 45, 85, 131: chữ "giỏ hàng / rổ hàng / PKD" đi cùng dấu hiệu bán lại → xử lý theo quy ước 6 (131 → ban_lai, các tin còn lại → khong_ro).
- 53, 56, 69, 130: "suất ngoại giao", "chính chủ đầu tư", "nhượng lại suất": các cụm mơ hồ.
- 115, 140, 143, 17: chỉ có "cần bán", "bán gấp" → khong_ro (quy ước 13).
- 134, 135, 93: tín hiệu yếu ("miễn trung gian", "cư dân đã về ở", "làm việc trực tiếp chủ nhà") → giữ ban_lai.

**Sổ hồng**
- 3, 47, 98, 112, 116: "sổ lâu dài" khi dự án còn đang xây → khong_ro / hdmb (quy ước 3).
- 11, 42, 82, 85, 89, 120: "sổ lâu dài" khi căn đã có người ở → co_so.
- 105, 71: pháp lý ghi lẫn "HĐMB / sổ hồng" → khong_ro / hdmb.

**Nội thất**
- 23, 41, 47, 116: "nội thất liền tường" → co_ban (quy ước 4).
- 58, 75, 81, 98, 108, 125, 128, 141: gói bàn giao của chủ đầu tư ghi "full", "cao cấp" → co_ban (quy ước 11).
- 15, 34: nội thất cao cấp do chủ nhà làm thêm → cao_cap.

**Ưu đãi**
- 105, 132, 138, 13: ngân hàng hỗ trợ lãi suất → khong (quy ước 10).
- 121, 139, 140, 150: "bớt lộc" → khong.
- 38, 46, 107, 63, 83: quà tặng → co.
- 125, 137, 98, 58: nhiều mức chiết khấu → ghi mức cao nhất, hoặc mức chiết khấu chính.

**Loại hình**
- 6: nhà ở xã hội chỉ suy từ đoạn mô tả dự án (loại hình là thuộc tính dự án nên chấp nhận).
- 1, 37, 104, 115, 132, 60: officetel, "HĐMB 50 năm", "căn hộ thương mại dịch vụ", "chuyển sổ 50 năm sang lâu dài" → condotel_50nam.
- 83: dấu hiệu chung cư mini nhưng tin không ghi rõ → thuong_mai.

**Tin nhiều căn** (22 tin, `ghi_chu` bắt đầu NHIEU_CAN): các cột của căn để khong_ro. Ca giáp ranh: 128 (một loại căn, không tính nhiều căn) và 126 (nhiều loại diện tích, tính nhiều căn); 72 (hai căn loft, giữ duplex).

# Kết quả geo_thua — ghép thửa đất qua API cổng quy hoạch TP. HCM, 50 điểm (tab geo_ng, 09/12/2026)

Giao việc: [20261209_geo_thua.md](20261209_geo_thua.md); khai báo, luật đọc: điểm 503; quyết định thăm dò: điểm 505. Nhật ký: [NHAT_KY_geo_thua.md](../geo/NHAT_KY_geo_thua.md); log: [th_log.txt](../../results/geo/th_log.txt); số: [th_tong_hop.csv](../../results/geo/th_tong_hop.csv).

## Kết luận
- **9/50 = 18% tin có diện tích thửa lệch ≤ 20% so với diện tích tin → dưới 25% → theo luật điểm 503: tọa độ bộ thứ hai không đủ để ghép thửa; dừng hướng thửa trên bộ dữ liệu này.**
- API truy cập được: 33/50 điểm trả thửa (66%). Điểm 1 "locked" ở lượt đầu là **khóa riêng một số thửa**, không phải khóa cả dịch vụ (4/50 điểm "locked").
- Lý do chính: thửa trả về **lớn hơn nhiều** so với bất động sản trong tin (trung vị tỉ lệ diện tích 4,6 lần; 21/33 thửa ≥ 2 lần; trung vị diện tích thửa 2.082 m² so với 159 m² của tin).
- So với ước đoán (điểm 503): có thửa 80–100% → thực tế 66% (thấp hơn); lệch ≤ 20%: 25–50% → thực tế 18% (thấp hơn khoảng).

## Bảng số (50 điểm, seed 42; chỉ số tổng hợp)

| | Chung | Nhà riêng | Đất |
|---|---:|---:|---:|
| Số điểm | 50 | 25 | 25 |
| Có thửa trả về | 33 (66%) | 16 (64%) | 17 (68%) |
| "Locked" (tính là không có thửa) | 4 | 3 | 1 |
| Phản hồi khác (không phải JSON, không có chữ "locked") | 13 | 6 | 7 |
| Điểm nằm trong ranh thửa trả về | 33/33 | 16/16 | 17/17 |
| Trung vị tỉ lệ diện tích thửa / diện tích tin | 4,59 | 2,97 | 4,89 |
| **Lệch ≤ 20%, trên 50 điểm** | **9 (18%)** | 5 (20%) | 4 (16%) |
| Lệch ≤ 50%, trên 50 điểm | 10 (20%) | 6 (24%) | 4 (16%) |
| Lệch ≤ 20%, trên số điểm có thửa | 9/33 (27%) | 5/16 (31%) | 4/17 (24%) |
| Thửa ≥ 2 lần diện tích tin | 21 | 9 | 12 |
| Thửa ≤ một nửa diện tích tin | 1 | 0 | 1 |

Phân bố tỉ lệ diện tích (33 thửa): ≤ 0,5: 1; 0,8–1,2: 9; 1,2–2: 2; 2–5: 7; 5–20: 7; > 20: 7. Diện tích thửa: trung vị 2.082 m², khoảng tứ phân vị 306–4.169 m²; 19 thửa ≥ 1.000 m², 7 thửa ≥ 5.000 m². Không có hai tin nào rơi vào cùng một thửa. Diện tích ghi trong API khớp diện tích tính từ ranh (trung vị tỉ lệ 1,00) → ranh và diện tích nhất quán.

## Nhận xét chất lượng ghép
- Điểm luôn nằm trong thửa trả về (API trả thửa chứa điểm), nên "khoảng cách tới ranh" luôn bằng 0 và không phân biệt được.
- Khi khớp (9 thửa lệch ≤ 20%) thì đúng lô. Phần lớn còn lại là thửa lớn gấp vài đến vài chục lần: thửa gốc chưa tách, thửa của cả khu/dự án, hoặc tọa độ tin rơi vào thửa lớn bên cạnh. Với 50 điểm và không có thêm dữ liệu, chưa tách được ba nguyên nhân này.
- Tỉ lệ khớp cao hơn ở nhà riêng (5/16) so với đất (4/17), nhưng n quá nhỏ để so.

## Đã làm
1. Mẫu (ghi trước khi gọi): [th0_mau.py](../../src/geo/th0_mau.py) → [th_mau.csv](../../results/geo/th_mau.csv). 38.480 tin phần phát triển → 10.473 tin TP. HCM cũ, nhà riêng/đất, có diện tích và tọa độ → 50 tin (25 nhà riêng, 25 đất). Id tập kiểm tra cuối geo_q loại bằng code (chỉ đọc cột id).
2. Điểm cuối: `POST https://sqhkt-qlqh.tphcm.gov.vn/computing/930/api/v3.1/a-z/all` (form `Lat`, `Lon`), đọc từ mã trang; không đăng nhập, không gửi khóa, token hay cookie. robots.txt máy chủ API: `Disallow:` trống. Không thử `aZNew` hay điểm cuối khác.
3. Lượt 1–2 (điểm 1): "The land is temporarily locked!" → dừng, báo (điểm 505).
4. Thăm dò theo điểm 505 ([th2_chon5.py](../../src/geo/th2_chon5.py), [th3_tham5.py](../../src/geo/th3_tham5.py)): 5 điểm ở 5 quận cũ khác nhau. 3 điểm đầu (3 quận) đều trả thửa → đa số → dừng thăm dò sớm (3 lượt, 2 điểm còn lại không gọi ở bước này).
5. Chạy đủ ([th1_goi.py](../../src/geo/th1_goi.py), Start-Process, 46 điểm còn lại, 14:19–14:24): không lỗi, không gặp lỗi quyền hay thử thách. "Locked" ghi là không có thửa rồi đi tiếp.
6. Tính số: [th4_tinh.py](../../src/geo/th4_tinh.py) → [th_tong_hop.csv](../../results/geo/th_tong_hop.csv).
Tổng **51 lượt** gọi API (50 điểm + 1 lượt gọi lại điểm 1 để xem loại nội dung), ≥ 5,5 giây/lượt.

## Giới hạn
- **Không lấy được mục đích sử dụng đất**: trường này nằm trong `DCCB.properties` (GeoJSON), script chỉ đọc mức ngoài cùng. Không gọi lại API để lấy, vì không cần cho luật 503.
- 13 phản hồi "khác": HTTP 200, không phải JSON, không có chữ "locked"; script không ghi nội dung phản hồi (đúng quy định) nên chưa biết đó là "không có thửa ở điểm này" hay lỗi khác. Tính là không có thửa.
- 50 điểm; khoảng tin cậy rộng. Kể cả trường hợp tốt (tính trên số điểm có thửa: 27%) vẫn dưới ngưỡng 40%.

## Ghi chú tuân thủ
- Chỉ lưu các trường được phép: id tin, mã thửa, số tờ, số thửa, diện tích thửa, ranh thửa, cờ `blocked`. Phản hồi không có trường tên chủ sử dụng (tên trường `ThongTinChung`: dientich, dsdoan, dsttdoan, marker, mathuadat, ranh, sothua, soto, tenphuongxa, tenquanhuyen); không ghi phản hồi thô. Log chỉ có tên trường.
- Sự cố đã báo ở điểm 505: một lệnh `head` của tôi đã in tên cột và một id của file khóa geo_q. Từ đó chỉ đọc cột id bằng code.
- Dữ liệu ngoài git: `data/raw/geo_thua/` (`mau_toa.csv`, `tham5.csv`, `thua.jsonl`, `th_tung_diem.csv`, `trang_thai.json`, stdout/stderr lần chạy nền).
- Không ghi các sổ chung, không commit.

## Ước thời gian nếu sau này chạy rộng (không đề xuất, vì luật 503 cho kết quả "dừng")
200 điểm ≈ 18 phút; 2.000 điểm ≈ 3 giờ (5,5 giây/lượt).

## Chạy lại
```
C:\Users\ADMIN\miniconda3\python.exe src/geo/th0_mau.py
C:\Users\ADMIN\miniconda3\python.exe src/geo/th1_goi.py      (bỏ qua điểm đã có trong data/raw/geo_thua/thua.jsonl)
C:\Users\ADMIN\miniconda3\python.exe src/geo/th4_tinh.py
```

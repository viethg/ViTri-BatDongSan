# Danh sách chỗ sửa: kịch bản nháp 2 → nháp 3 (02/12)

Viết tắt nguồn: **T2, T3, T4** = báo cáo chi tiết tuần 2, 3, 4; **TT4** = tóm tắt tuần 4 bản 30-11h; **N5** = nháp báo cáo cuối `nhap5` (chỉ tìm ý); **log_cham** = `results/w6/mo/log_cham.txt`.

## A. Hai nguồn lệch nhau: cần anh quyết (chưa tự chọn)

| # | Chỗ | Nguồn 1 | Nguồn 2 | Ghi chú |
|---|---|---|---|---|
| L1 | Độ rộng khoảng dự đoán 90% của v8 (M13, E4) | TT4 2.5.2: "rộng khoảng 67–80% giá đoán" | T4 Bảng 29 (tập kiểm tra cuối): T0 65,3%, U0 80,7% (CV: 65,8% / 82,7%); T4 7.3: "65–94% tùy thành phố và cách lập" | Không tìm thấy 67 trong bảng v8; 67,6 là của **v6** T0. Nháp 2 (E4) không ghi số; KHO ghi "81–83% / 65–66%". |
| L2 | 15 cột thêm cùng điểm Ridge ở v8 (D4, M11) | TT4 2.4.1: "15 cột cờ cụm từ ghi trước" | T4 Bảng 2: "15 cột điều chế: độ sâu lô, diện tích sàn và 13 cờ cụm từ" | Lệch về mô tả, không lệch số 15. Đề xuất ghi theo T4 (chi tiết hơn), cần anh duyệt. |
| L3 | Hai tin thử ngoài dữ liệu của app (F1) | N5 mục 12: Hòa Minh 57 → 61,7 tr/m² (+8%, trong khoảng); Bình Chánh 38,75 → 67,4 (ngoài khoảng) | Không thấy log nào trong repo; `poc/KIEM_THU_NGUOI_DUNG.md` còn để trống ô kết quả | Chỉ số 36,9% (MdAPE phường Vĩnh Lộc A, Bình Chánh) khớp `poc/data_hcm/theo_phuong.csv`. Cần anh xác nhận hai giá còn lại hoặc bỏ. |

## B. Sai về số hoặc nội dung trong nháp 2

| # | Mục | Nháp 2 viết | Sửa thành | Nguồn |
|---|---|---|---|---|
| S1 | M11 (tiêu đề) | "Văn bản mô tả: bước tăng lớn nhất" | "bước tăng lớn nhất **từ sau khi có OSM (v4)**". Cả thang: v2 +0,065 và v3 +0,032 lớn hơn v8 +0,018 | T2 Bảng 11; TT4 Bảng 6 |
| S2 | M7 | "2% con đường có giá, **tọa độ và OSM** thêm +0,20" | "2% **nhóm đơn vị** còn tin rao trong dữ liệu học; **tọa độ, OSM, ảnh và hai cờ vị trí** thêm +0,201 vào mức giá khu vực; phần tăng đến từ tọa độ và OSM (ảnh không phân biệt được với 0)" | TT4 Bảng 4, 2.2.2 |
| S3 | M14 | "đại đô thị đã có **giao dịch**" | "đã có **tin rao**" (dữ liệu là tin rao, không phải giao dịch) | TT4 Bảng 11 |
| S4 | F2 (từ N5 Bảng 10) | V, phân khu mới trong ĐT đã có tin: "10,8% trên phần CV" | 10,8% là **mọi** phân khu mới ở phần CV; riêng nhóm ĐT đã có tin là **9,6%** | TT4 Bảng 11, 12 |
| S5 | F2 (từ N5 Bảng 10) | V, đại đô thị mới: "lệch tới 60% ở vài phân khu" | Bỏ: không tìm thấy nguồn. (MdAPE 46–58% trong TT4 là của c1 ở ba phân khu, không phải c3) | TT4 2.6.2 |
| S6 | F2 (từ N5 Bảng 10) | Dòng "Phát hiện tin rao lệch giá" | **Bỏ cả dòng** (thuộc phép "rao lệch giá", không đưa vào slide) | Quy định trong prompt |
| S7 | F2 (từ N5 Bảng 10) | Khoảng 90% "phủ 90–93%" | "phủ 89–93%" | TT4 2.5.2; T4 Bảng 29 |
| S8 | E3 (nguồn) | "Nguồn: T4 Bảng 27" cho sai số thang gốc ba thành phố trên tập kiểm tra cuối | T4 Bảng 27 chỉ có phần CV. Số tập kiểm tra cuối (MdAE v8 8,93; h8s 17,46; hn_7e 33,43 tr/m²) lấy từ log_cham; đã kiểm khớp số 8,9 / 17,5 / 33,4 của M13 | log_cham dòng 24, 116, 147 |
| S9 | C9 (nguồn) | "Nguồn: TT4 Bảng 8; BAO_CAO_ABC" | "TT4 Bảng 8; T4 5.7" (không có file BAO_CAO_ABC) | T4 5.7 |
| S10 | C8 (nguồn) | "N5 7.8; T4 4.5" | "T4 4.5; TT4 Bảng 9" (bỏ N5) | |
| S11 | M10 | "mỗi bậc thêm một nhóm thông tin" | v6 chỉ đổi tham số, không thêm thông tin; sửa câu | T2 Bảng 11 |
| S12 | M6 | "8 cách thử (DINOv3, ảnh 0,6 m…)" | Ghi rõ: 8 phép trên nền đã có tọa độ và OSM (v5 tuần 2 + 7 phép tuần 3), không phép nào khác 0 | T2 Bảng 11; T3 Bảng 7 |

## C. Số đúng nhưng phải ghi rõ cách hiểu (dễ bị hỏi lại)

| # | Mục | Điểm cần ghi | Nguồn |
|---|---|---|---|
| G1 | M5, M6 | "0,445 → 0,835" (+0,390) là **5 dạng**, tham số tuần 2; "cả bốn dạng +0,385" (Bảng 3) là **4 dạng**, cấu hình rẻ dùng cho Shapley. Slide ghi +0,39 cho câu chung, +0,385 chỉ trong bảng Shapley | T4 4.1, 4.2; TT4 Bảng 3 |
| G2 | M3, A4 | 84,9% định vị được tính trên 51.511 tin; 85,7% trên phần CV; 14,3% phần CV chỉ biết phường | T2 3.3.1; T3 mục 4 |
| G3 | M13 | MdAE 8,9 / 17,5 / 33,4 tr/m² là trên **tập kiểm tra cuối**; giá/m² trung vị tương ứng 84,0 / 129,6 / 250,0 | log_cham; TT4 Bảng 1 |
| G4 | E8 | 48 = số **nhóm phân khu** quét được; 38 = phân khu ghi rõ, dùng ở kịch bản chính (26 CV + 12 tập kiểm tra cuối) | T4 6.6; TT4 2.6.2 |
| G5 | D5 | "5 cách chia" = s42 + 4 lần chia dự phòng (+0,0159 đến +0,0203) | TT4 2.4.1; T4 5.4.2 |
| G6 | M7 | +0,201 ổn định qua seed (+0,180, +0,188); mức 10% không bền | TT4 Bảng 4 |
| G7 | F1 | "900 đầu vào biên" = 300 × 3 thành phố | `poc/BAO_CAO_DEM.md` dòng 155–157 |

## D. Thuật ngữ

| # | Chỗ (nháp 2) | Viết | Sửa |
|---|---|---|---|
| T1 | Quy ước chữ | "đơn vị" hoặc "con đường trong một phường" | Chỉ "đơn vị" (= một tên đường nằm trong một phường) |
| T2 | Thông điệp xuyên suốt; M8 (tiêu đề và thông điệp); M16 ý 2 | "Ở mức con đường…", "trên cùng một con đường" | "Ở mức đơn vị…", "trong cùng một đơn vị" |
| T3 | M3 | "định vị được đến con đường trong một phường" | "định vị được đến đơn vị (tên đường trong phường)" |
| T4 | M4 | "đoán cho con đường nó chưa thấy giá nào" | "đoán cho đơn vị chưa có giá nào trong dữ liệu học" |
| T5 | M5 | "quận, phường và con đường"; "con đường 14%" | "quận, phường và đơn vị"; "đơn vị 14%" |
| T6 | M7 | "2% con đường có giá" | "2% nhóm đơn vị còn tin rao" |
| T7 | M9 (tiêu đề, thông điệp) | "Vị trí trong con đường…", "cùng một con đường", "sai số trong con đường" | "trong đơn vị", "cùng một đơn vị" |
| T8 | C8 | "Phường → con đường"; "giữa các con đường" | "Phường → đơn vị"; "giữa các đơn vị" |
| T9 | C9 | "so các tin trên cùng con đường, mỗi con đường một mức giá nền" | "so các tin trong cùng đơn vị, mỗi đơn vị một mức giá nền (fixed effects)" |
| T10 | C10 | "xáo tọa độ trong con đường" | "xáo tọa độ giữa các tin trong cùng đơn vị" |
| T11 | C6 | "40.470 con đường" (London) | **Giữ**: ở đây nói về cả con đường thật |
| T12 | D5 | "phép thử giả" / "placebo" | "phép thử giả (placebo)" |

## E. Việc phải làm khi dựng (chưa làm ở bước này)

- Các hình cũ trong `figures/bao_cao_w4/` (H1–H7, `ve_hinh_bao_cao_w4.py`) còn chữ "đoạn đường", "tập khóa", "tài sản" trên hình → phải vẽ lại trước khi dùng (M6, M7, C3, C4…). Bốn hình trong `tom_tat_30-11h/` chỉ có chữ "tài sản" trong chú thích mã, cần mở xem hình trước khi dùng.
- Ảnh chụp app `results/w6/poc/chup_man_hinh/` có một file mang tên dự án thật trong tên file; phải xem nội dung ảnh, che tên thật trước khi đưa vào F1.
- F2–F7 đang dựa vào bố cục N5; mọi số trong đó đã truy về T2–T4/TT4 (ghi trong kịch bản), câu chữ sẽ viết lại.

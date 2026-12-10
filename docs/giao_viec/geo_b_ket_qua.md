# Kết quả geo_b — bảng giá đất nhà nước Đà Nẵng + khảo sát nguồn tọa độ từng tin (tab 2, 05/12/2026)

Giao việc: [20261205_geo_b.md](20261205_geo_b.md). Nhật ký chi tiết (nguồn, dung lượng, quyết định, lỗi): [NHAT_KY_geo_b.md](../geo/NHAT_KY_geo_b.md). Không commit. Không ghi `decision_log.md`, không đụng file `a_*`.

## Tóm tắt
- **B1 xong (bản dùng được, còn hạn chế).** Bảng giá đất ở QĐ 59/2024 đọc từ PDF scan có sẵn lớp chữ OCR (không cài OCR). Nối vào đơn vị: **75,4% đơn vị, 74,3% tin** khớp (Hòa Vang chỉ 15,9% tin). Khoảng 5–8% các ca khớp gần đúng có thể sai tên (kiểm tay 40 ca).
- **QĐ 45/2025 (hiệu lực 07/07/2025) đã ban hành lại cả bảng đô thị**, giá tăng không đều (trung vị ×1,37). Bản đọc QĐ 45 còn kém (khớp 34,1% tin) → **chưa dùng**; bảng chính tạm là QĐ 59.
- **B2: không nguồn nào trong số đã kiểm có tọa độ của từng tin.** Homedy cho điểm cấp khu vực (cách đường trong tin 1,6–2,1 km) hoặc (0,0); Meeyland mã hóa địa chỉ từ chữ "Đường X, Phường Y" (sát đường nhưng không có số nhà; 1/3 mẫu rơi sang tỉnh khác); OneHousing là tọa độ dự án. **Đề xuất: không cào để lấy tọa độ.**

## B1. Bảng giá đất nhà nước

### Văn bản và nguồn
| Văn bản | Trạng thái | File (ngoài git) |
|---|---|---|
| QĐ 59/2024/QĐ-UBND (31/12/2024, hiệu lực 01/01/2025) + phụ lục | đã tải, đã đọc | [goc/](../../data/external/bang_gia_dat/goc/) `Quyet-dinh-59-2024-DN.pdf` (197 tr., 18,8 MB) |
| QĐ 45/2025/QĐ-UBND (hiệu lực 07/07/2025) + PL I–V | đã tải, đọc được một phần | `45-qd-dn-*.pdf` (7 file, ~70 MB) |
| NQ 32/2025/NQ-HĐND (từ 01/01/2026) | **chưa tải được** văn bản gốc | — |

- Nguồn tải được: CDN công khai của thuviennhadat.vn (robots `Allow: /`, không đăng nhập). vbpl.vn đã đổi cấu trúc (link cũ 404); thuvienphapluat.vn trả 403; luatvietnam, hethongphapluat đòi đăng nhập → bỏ, không vượt.
- NQ 32/2025: theo các trang hỏi đáp (nguồn thứ cấp) là **tiếp tục áp dụng bảng Đà Nẵng cũ** → không tạo `dn_2026` riêng. Cần kiểm lại khi có văn bản gốc. (NQ 28/2026, bảng mới từ 10/06/2026, nằm sau giai đoạn dữ liệu nên không dùng.)

### Đọc bảng QĐ 59
- Phụ lục dùng: **PL I** đất ở đô thị (toàn thành phố, xếp theo vần, STT 1–2.551, chỉ thiếu 6 STT) và **PL II** nông thôn (Hòa Vang).
- Phụ lục bỏ: PL III (theo khu dân cư + độ rộng đường, không có tên đường → không nối được vào đơn vị), PL IV–V (khu công nghệ cao, đất nông nghiệp), PL VI–VII (165 đường mới đặt tên/vị trí bổ sung: ô nhiều dòng, bộ đọc gán số sai → không dùng).
- Ra [dn_2025.parquet](../../data/external/bang_gia_dat/dn_2025.parquet): **2.774 dòng** (PL I 2.548, PL II 226), mỗi dòng = một đường; giá VT1 (mặt tiền) và VT2–VT5 (kiệt/hẻm; có ở 662 đường) tính bằng **triệu đồng/m²**; 278 đường nhiều đoạn (lấy trung vị các đoạn, cờ `nhieu_doan`, kèm min/max). Tên đường trong bảng là chữ OCR (mất dấu); tên chuẩn lấy qua bước khớp.
- Kiểm nhanh: giá cao nhất PL I = 286.520 nghìn đ/m² (Bạch Đằng, đoạn Lê Duẩn – Nguyễn Văn Linh), khớp với báo chí (286,52 triệu/m²).
- Mẫu 20 dòng (seed 42) để điều phối so với PDF gốc, có số trang: [b1_mau.csv](../../results/geo/b1_mau.csv). Cột `o1..o5` = nghìn đ/m² như văn bản.

### Nối vào đơn vị (QĐ 59)
Cách khớp: (1) chính xác trên khóa tên bỏ dấu, bỏ khoảng trắng (có sửa lỗi OCR hay gặp); (2) gần đúng **chỉ trong cửa sổ STT** kẹp giữa hai tên đã khớp chính xác liền kề theo thứ tự vần — bảng xếp theo vần nên tên đúng phải nằm trong khoảng đó. Bản đầu khớp gần đúng toàn bảng đã cho ca sai rõ ("Tân An 4" → "Thuận An 4") nên bỏ. Nối theo **quận/huyện cũ**: tin Hòa Vang → PL II, các quận → PL I (cột `district_name` của dữ liệu là quận cũ, nên không cần đến phường sau sáp nhập).

| Quận/huyện cũ | Số đơn vị | % đơn vị khớp | Số tin | % tin khớp | % tin khớp gần đúng | % tin đường nhiều đoạn |
|---|---:|---:|---:|---:|---:|---:|
| Cẩm Lệ | 496 | 76,6 | 5.012 | 75,8 | 41,2 | 24,4 |
| Hòa Vang | 185 | 23,8 | 1.767 | 15,9 | 0,0 | 2,1 |
| Hải Châu | 610 | 80,8 | 6.185 | 78,5 | 31,8 | 40,5 |
| Liên Chiểu | 701 | 79,3 | 8.130 | 75,3 | 35,7 | 18,9 |
| Ngũ Hành Sơn | 747 | 72,4 | 13.674 | 70,0 | 45,3 | 18,1 |
| Sơn Trà | 848 | 77,7 | 12.570 | 79,4 | 46,1 | 31,0 |
| Thanh Khê | 404 | 83,7 | 4.173 | 87,7 | 33,8 | 58,9 |
| **Toàn bộ** | **3.991** | **75,4** | **51.511** | **74,3** | 39,5 | 27,4 |

Nguồn: [b1_khop_theo_quan.csv](../../results/geo/b1_khop_theo_quan.csv). Từng đơn vị: [b1_don_vi.csv](../../results/geo/b1_don_vi.csv) (`gia_nn_vt1`, `gia_nn_vt2` triệu đ/m², `kieu` khớp, `diem`, `nhieu_doan`, `trung_ten` — 28 đơn vị). 30 tên không khớp nhiều tin nhất (10,8% tin): [b1_khong_khop_top30.csv](../../results/geo/b1_khong_khop_top30.csv).

**Hạn chế cần biết trước khi chấm:**
1. **Khớp gần đúng sai ~5–8%** (2–3/40 ca kiểm tay, vd "Trương Vĩnh Ký" → "Trương Văn Linh", "Tân Trà" → "Tân Trào"). Nhóm này chiếm 39,5% tin. Có cột `kieu`, `diem` để lọc (vd chỉ dùng `chinh_xac`: 17.733 tin).
2. **Một số đường lớn chưa khớp**: lớp OCR mất tên (Lê Duẩn, Tôn Đức Thắng…), hoặc ô nhiều dòng có STT nằm giữa ô làm dòng đầu của tên dính vào đường phía trên. "Đường 5" (661 tin) và "An Thượng" không số (311 tin) không có trong bảng.
3. **Hòa Vang** khớp kém (PL II nhiều mục, STT đánh lại, chỉ khớp chính xác hoặc ≥ 0,9).
4. Giá QĐ 59 là bảng áp dụng đến 06/07/2025; dữ liệu tin phần lớn sau mốc này (xem QĐ 45 dưới đây).
5. Thiếu ~25% tin không có giá → khi chấm cần giá trị thiếu + cờ (LightGBM xử lý được), hoặc so trên tập con có giá.

### QĐ 45/2025 (đọc kèm, chưa dùng)
- Bảng đô thị mới có cột đoạn "Từ – Đến"; scan nghiêng mạnh, lớp OCR **sót chữ** ở nhiều dòng, đường nhiều đoạn chỉ có một STT + dòng con → đọc kém: PL I 2.388 dòng, 1.964 dòng có tên và giá; khớp **34,1% tin**. File: `dn_2025_qd45.parquet`, [b1_don_vi_qd45.csv](../../results/geo/b1_don_vi_qd45.csv).
- So với QĐ 59 trên 621 đường một đoạn khớp cả hai ([b1_so_qd45_qd59.csv](../../results/geo/b1_so_qd45_qd59.csv)): tỉ số giá VT1 QĐ45/QĐ59 trung vị **1,367** (5%: 0,825; 25%: 1,266; 75%: 1,532; 95%: 1,903). Tương quan thứ hạng (Spearman) 0,87; Pearson trên log 0,765. Phần lệch có cả do QĐ 45 đọc/khớp sai (39 đường tỉ số < 0,95, 23 đường > 2).
- Nghĩa là thứ tự giá giữa các đường **có thay đổi** sau 07/2025, không chỉ nhân một hệ số. Nếu bước chấm cho thấy giá nhà nước có ích, nên đầu tư đọc lại QĐ 45 cho đúng (cần OCR lại bằng phần mềm — phải hỏi người dùng trước khi cài — hoặc nhập tay ~100 đường nhiều tin nhất).

## B2. Nguồn tin rao có tọa độ từng tin

| Nguồn | robots.txt (trang tin) | Tọa độ trong dữ liệu trang | Mô tả | Tin Đà Nẵng (ước) | Kết luận |
|---|---|---|---|---|---|
| homedy.com | `Allow: /` (chặn riêng GPTBot, Ahrefs…) | có, ở trang chi tiết (biến điểm đánh dấu bản đồ) | có | ~5.282 tin nhà đất (số trang tự ghi) | **không phải từng tin** → loại |
| meeyland.com | `Allow: /`, chặn `/api/*`, `/_next/*` | có, `location: Point` + cờ `correct` (chỉ tin chính ở trang chi tiết) | có (HTML) | chưa đếm | **mã hóa địa chỉ từ chữ, không số nhà** → loại cho mục đích này |
| onehousing.vn | cho phép `/mua-ban-*`, chặn API | có (`lat_cdnt`, `long_cdnt`) ở trang danh sách | — | gần như không có Đà Nẵng | **tọa độ dự án** → loại |
| mogi.vn | `Allow: /`, chặn `/api/`, `/Property/` | không có | có | chưa đếm | loại |
| guland.vn | chặn tin xác thực/độc quyền | không có trong HTML (chỉ qua gọi bản đồ JS) | có | chưa đếm | không kiểm (không gọi API) |
| alonhadat, muaban.net | cho phép | — (đoán sai URL, 404) | — | — | chưa kiểm |
| batdongsan, nhatot | — | — | — | — | loại sẵn theo giao việc |

Nhịp đề xuất nếu sau này vẫn cào (vì lý do khác tọa độ): ≥ 5 giây/lượt, 1 kết nối.

### Kiểm tọa độ trên mẫu ([b2_kiem_toa.csv](../../results/geo/b2_kiem_toa.csv), [b2_kiem_toa_tom_tat.csv](../../results/geo/b2_kiem_toa_tom_tat.csv))
| | Homedy | Meeyland |
|---|---:|---:|
| Số tin mẫu (trang chi tiết) | 15 | 15 |
| Có tọa độ khác (0,0) | 11 | 15 |
| Nằm trong Đà Nẵng | 10 | 10 |
| Rơi ngoài Đà Nẵng hoặc (0,0) | 5 (4 tin (0,0); 1 tin Đà Nẵng mà điểm ở Hà Nội) | 5 (sang Thanh Hóa, Điện Biên, Ninh Bình, Quảng Ninh, Lâm Đồng) |
| Tin trùng tọa độ | 0 | 2 (cùng tâm phường, tin không có tên đường) |
| Đo được khoảng cách tới đường OSM có tên trong tin | 4 tin | 6 tin |
| Khoảng cách: trung vị / lớn nhất | **1.711 m / 2.114 m** | **19 m / 348 m** |

- **Homedy:** điểm cách đường ghi trong tin 1,6–2,1 km (1 tin 0 m là đường rất dài) → điểm cấp khu vực/phường. Cùng một điểm cũng dùng cho liên kết "khám phá khu vực quận". 1/3 mẫu không có tọa độ.
- **Meeyland:** tọa độ là **kết quả mã hóa địa chỉ từ chuỗi chữ** `addressCrawl` ("Đường X, Phường Y", không có số nhà): khi chuỗi đúng thì điểm nằm trên đường (2–20 m), khi sai thì nhảy sang tỉnh khác (vd đường "Điện Biên Phủ" → tỉnh Điện Biên); tin chỉ có phường → tâm phường. Cờ `correct` luôn `true` nên không dùng để lọc được. Thông tin này **không hơn** cách ta đang làm (đơn vị = tên đường trong phường, gắn hình học OSM) — đúng bài học bộ Kaggle.
- Cỡ mẫu 15/nguồn **thấp hơn mức 30–50** trong giao việc: mỗi tin cần một lượt tải trang chi tiết, trần 20 lượt/tên miền (đã dùng 17). Lỗi mang tính hệ thống nên kết luận không đổi khi tăng mẫu.

### Đề xuất
1. **Không cào để lấy tọa độ từng tin** từ các nguồn đã kiểm.
2. Nếu cần vị trí mịn hơn đơn vị: trích số nhà / số kiệt / "kiệt X đường Y" từ mô tả tin (đã có trong dữ liệu HF) rồi tự định vị — rẻ hơn cào, không đụng điều khoản nguồn. Cần giao việc riêng.
3. Guland, alonhadat, muaban.net chưa kiểm hết; chỉ đáng làm nếu điều phối thấy cần (Guland nhiều khả năng cùng kiểu: tọa độ người đăng ghim tay hoặc mã hóa địa chỉ; phải gọi API bản đồ → cần xem điều khoản trước).

## Bước lỗi / bỏ qua
| Bước | Trạng thái | Lý do |
|---|---|---|
| Tải văn bản gốc NQ 32/2025 | bỏ qua | thuvienphapluat 403; nơi khác đòi đăng nhập |
| PL III, IV, V, VI–VII của QĐ 59 | không dùng | không có tên đường / không phải đất ở / đọc sai (VI–VII) |
| QĐ 45 dùng làm bảng chính | hoãn | OCR sót chữ, đường nhiều đoạn đọc sai; khớp 34,1% tin |
| B2 mẫu 30–50 tin/nguồn | làm 15/nguồn | trần 20 lượt/tên miền |
| B2 Guland, alonhadat, muaban.net | chưa kiểm | tọa độ chỉ qua API (Guland); đoán sai URL (2 trang kia) |
| OCR lại PDF | không làm | cần cài phần mềm → phải hỏi người dùng |

Không có bước nào lỗi khi chạy (trạng thái: [b_trang_thai.json](../../results/geo/b_trang_thai.json), `tong = "xong"`; log: [log_b_chay.txt](../../results/geo/log_b_chay.txt)).

## Chạy lại (nếu máy tắt)
```
C:\Users\ADMIN\miniconda3\python.exe src/geo/b_chay.py
```
(từ thư mục gốc; bỏ qua bước đã có đầu ra; thêm `--lam-lai` để tính lại B1 — không tải mạng lại B2.)

## File đã tạo
- Code: [b1_doc_bang_gia.py](../../src/geo/b1_doc_bang_gia.py), [b1_doc_qd45.py](../../src/geo/b1_doc_qd45.py), [b1_noi_don_vi.py](../../src/geo/b1_noi_don_vi.py), [b1_so_hai_bang.py](../../src/geo/b1_so_hai_bang.py), [b2_lay.py](../../src/geo/b2_lay.py), [b2_mau.py](../../src/geo/b2_mau.py), [b2_meey_dv.py](../../src/geo/b2_meey_dv.py), [b2_kiem_toa.py](../../src/geo/b2_kiem_toa.py), [b_chay.py](../../src/geo/b_chay.py).
- Dữ liệu (ngoài git): [bang_gia_dat/](../../data/external/bang_gia_dat/) (`dn_2025.parquet`, `dn_2025_qd45.parquet`, `qd59_dong_tho.parquet`, `qd45_dong_tho.parquet`, PDF gốc trong `goc/`); [data/raw/geo/b2/](../../data/raw/geo/b2/) chỉ còn robots.txt + bộ đếm lượt.
- Kết quả: [results/geo/](../../results/geo/) các file `b1_*`, `b2_*`, `b_trang_thai.json`.

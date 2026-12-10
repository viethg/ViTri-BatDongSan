# Kết quả geo_ng — nguồn tọa độ từng tin, đa giác thửa đất, My Ocean City (tab code, 09/12/2026)

Giao việc: [20261209_geo_ng.md](20261209_geo_ng.md); khai báo: điểm 497. Bảng từng trang: [ng_nguon.csv](../../results/geo/ng_nguon.csv) (26 dòng: A 17, B 8, C 1). Số kiểm tọa độ: [ng_kiem_toa.csv](../../results/geo/ng_kiem_toa.csv). Nhật ký: [NHAT_KY_geo_ng.md](../geo/NHAT_KY_geo_ng.md).
Tổng lượt tải: **244** trên 24 tên miền (≤ 94/tên miền, ≥ 5,5 giây/lượt, 1 kết nối, `requests`, không trình duyệt tự động, không đăng nhập, không gọi đường dẫn bị Disallow — công cụ tự kiểm robots trước mỗi lượt).

## Tóm tắt
1. **Phần A:** trong 17 trang, chỉ **2 trang có tọa độ từng tin**: guland.vn và nhadat.cafeland.vn. **Chưa trang nào đạt ngưỡng "tốt" một cách chắc chắn**: guland TP. HCM đạt **sát biên** (12/24 = 50% tin cách đường ≤ 50 m; 0/14 trùng); guland Đà Nẵng 44% (không đạt); cafeland Đà Nẵng đạt trên giấy nhưng chỉ đo được 7 tin → chưa kết luận.
2. **Phần B:** **không có nguồn đa giác thửa nào lấy hàng loạt được.** Cổng chính thức TP. HCM có đúng dữ liệu (ranh thửa, số tờ, số thửa, diện tích) nhưng chỉ qua API nội bộ từng thửa; các trang thương mại chỉ có ảnh lát; cổng Đà Nẵng và Hà Nội không kết nối được. Không có bộ địa chính mở. **Không lấy ô mẫu** (không có dịch vụ công khai) → bước đếm tin bộ thứ hai rơi vào thửa không làm được.
3. **Phần C:** My Ocean City = **myoceancity.vn** (MOC, công cụ bán hàng trả phí cho môi giới). Khách xem được bảng hàng sơ cấp (mã căn, tầng, diện tích, trạng thái) nhưng **không có giá** (đòi đăng nhập). Không dùng được cho định giá; có thể dùng làm bảng thuộc tính căn.
4. So với ước đoán ở điểm 497: "0–2 trang đạt" → đúng khoảng (0 chắc chắn, 1 sát biên); "cổng chính thức có lớp thửa nhưng chỉ xem từng thửa" → đúng ở TP. HCM.

## A. Nguồn tin rao có tọa độ từng tin (17 trang)

| Trang | Tọa độ từng tin | Ghi chú chính | Kết luận |
|---|---|---|---|
| guland.vn | **có**, ngay trong thẻ tin ở trang danh sách | ĐN 16.288 tin (58% có tọa độ), HCM 140.988 (51%), HN 63.129 (32%); điều khoản: cấm robot "can thiệp hạ tầng kỹ thuật, thay đổi số dư Credit", có câu "hạn chế khai thác dữ liệu" | tốt nhất đã thấy; xem kiểm ở dưới |
| nhadat.cafeland.vn | **có**, trang chi tiết (iframe Google Maps) | ĐN 14.760, HCM 281.945, HN 80.858; chữ vị trí chỉ "đường, phường" ở 10–27% tin, còn lại chỉ phường | không đạt / chưa kết luận |
| muaban.net | không: trường `lat_lng` rỗng 12/12 | ĐN chỉ ~480 tin | không dùng |
| alonhadat.com.vn | không: 0/15 tin gọi hàm bản đồ với tọa độ | nhiều tin (ĐN ~37.000), địa chỉ có cấu trúc | không có tọa độ |
| 123nhadatviet.com | không (cùng nền tảng alonhadat) | | không có tọa độ |
| i-batdongsan.com | không trong trang tin; bản đồ lấy dữ liệu qua `/publish/handler/*` bị Disallow | | không dùng |
| bds123.vn | không: bản đồ nhúng theo **chữ địa chỉ** | có số kiệt 2/7 tin; ĐN ~1.200 tin | không có tọa độ |
| rongbay.com | không: `map_x/map_y` rỗng 10/10 | ít tin, nhiều tin cũ | không dùng |
| datdep.com | không | cả trang ~3.600 tin | không dùng |
| batdongsan.vn | không | ĐN bán nhà 600 | không dùng |
| nhadat24h.net | không kiểm | robots: `Content-Signal: ai-train=no` | không dùng (cùng lý do nhatot) |
| sosanhnha.com | không kiểm | robots `Disallow: /` | không dùng |
| rever.vn | không kiểm | điều khoản cấm tải về, lưu trữ (theo vin2_b) | không dùng |
| tinbatdongsan.com | — | 503 thử thách → chặn máy | bỏ qua |
| dothi.net | — | lỗi SSL | bỏ qua |
| cenhomes.vn, 1homez.com | — | tin nạp bằng JS | cần trình duyệt, chưa kiểm |

Không làm lại: homedy, meeyland, onehousing, mogi (geo_b); batdongsan.com.vn, nhatot (loại sẵn).

### Kiểm chất lượng tọa độ ([ng_kiem_toa.csv](../../results/geo/ng_kiem_toa.csv))
Mẫu: guland 28/29/27 tin (ĐN/HCM/HN, gồm 2 trang theo đường mỗi thành phố để có nhóm cùng đường), cafeland 30/26/30 tin. Đường OSM: bản Đà Nẵng cũ và bản trích PBF geo_q (HCM, HN); phường: ranh phường cũ Kontur.

| | guland ĐN | guland HCM | guland HN | cafeland ĐN | cafeland HCM | cafeland HN |
|---|---:|---:|---:|---:|---:|---:|
| Rơi ngoài thành phố | 0/28 | 0/29 | 0/27 | 3/30 | 3/25 | **13/30** |
| Đo được khoảng cách tới đường ghi trong tin | 27 | 24 | 21 | 7 | 5 | 1 |
| Trung vị khoảng cách (m) | 74 | 64 | 539 | 21 | 1 | 11 |
| **Tỉ lệ ≤ 50 m** (ngưỡng ≥ 50%) | 44% | **50%** | 19% | 71% | 100% | 100% |
| Tin có tin khác cùng (đường, phường) | 16 | 14 | 13 | 2 | 0 | 0 |
| **Tỉ lệ trùng tọa độ < 5 m trong nhóm** (ngưỡng ≤ 20%) | **0%** | **0%** | 38% | 0% | — | — |
| Trùng tâm phường (≤ 100 m) | 0/25 | 0/19 | 0/15 | — | 0/11 | 1/7 |
| Nằm đúng phường ghi trong tin (đệm 200 m) | 100% | 89% | 80% | — | 64% | 29% |
| Ước số tin nhà đất (≥ 3.000) | 16.288 | 140.988 | 63.129 | 14.760 | 281.945 | 80.858 |
| **Đạt ngưỡng "tốt"** | không | **sát biên** | không | chưa kết luận (n = 7 và 2) | không | không |

Đọc kết quả:
- **guland:** tọa độ **không phải mã hóa từ chữ** (0% trùng trong nhóm cùng đường ở ĐN, HCM; không trùng tâm phường; 80–100% nằm đúng phường) — đây là điểm ghim riêng từng tin. Nhưng nhiều điểm **cách xa đường ghi trong tin**: trong 6 trang theo đường, trung vị 6–86 m ở 5 trang, 539 m ở 1 trang Hà Nội; trong trang chung, trung vị 563 m (ĐN), 563 m (HCM), 703 m (HN). Chưa tách được nguyên nhân: ghim lệch, hay tên đường trong tin là đường lớn gần đó chứ không phải đường mặt tiền (bất động sản trong kiệt/hẻm). Cỡ mẫu nhỏ (21–27 tin đo được), TP. HCM nằm đúng biên 50% → kết luận "đạt" không vững.
- **cafeland:** HN có 13/30 tin cùng **một điểm mặc định ở TP. HCM**; tin chỉ ghi phường trùng điểm trong cùng phường (ĐN 4/18, HCM 2/5, HN 10/12) → một phần là mã hóa cấp phường. Chỉ 10–27% tin ghi tên đường nên không đo được phép phân biệt chính.
- Cả hai trang **không có số nhà / số kiệt** trong trường địa chỉ.

## B. Nguồn đa giác thửa đất

| Nguồn | Lớp có gì | Cách truy cập | Lấy hàng loạt | Kết luận |
|---|---|---|---|---|
| thongtinquyhoach.hochiminhcity.gov.vn (chính thức, TP. HCM) | ranh thửa (MultiPolygon), mã thửa, số tờ, số thửa, diện tích, phường; quy hoạch phân khu sử dụng đất, cao độ nền, chỉ giới; nền địa chính cơ bản | **API nội bộ không tài liệu** (`sqhkt-qlqh.tphcm.gov.vn/api/...`; truy vấn thửa theo điểm bấm qua máy chủ bên thứ ba) + ảnh lát; **không có WMS/WFS**; robots cho phép tất cả; không thấy điều khoản | không: chỉ từng thửa | có đúng dữ liệu cần nhưng **không lấy ô mẫu** vì không phải dịch vụ công khai → cần điều phối quyết định |
| gisxaydung.tphcm.gov.vn | công trình xây dựng gắn số tờ/thửa (không phải lớp thửa) | API có đăng nhập | không | không dùng |
| gisportal.danang.gov.vn (Đà Nẵng) | theo báo: số thửa, số tờ, diện tích, loại đất | hết thời gian kết nối từ máy này | — | chưa kiểm được |
| qhkhsdd.hanoi.gov.vn (Hà Nội) | quy hoạch, KHSDĐ | lỗi SSL từ máy này | — | chưa kiểm được |
| quyhoach.hanoi.vn (tư nhân, không phải gov.vn) | giải thửa, số tờ, quy hoạch | chỉ ảnh lát PNG | không | không dùng làm đa giác |
| guland.vn (soi quy hoạch) | ranh thửa, quy hoạch | ảnh lát + API nội bộ; có cơ chế chặn vùng và hệ thống điểm trả phí | không | không dùng |
| meeymap.com | ranh thửa | ảnh lát + `/api/` bị Disallow | không | không dùng |
| Dữ liệu mở | — | không tìm thấy bộ địa chính vector mở; OSM không có lớp thửa ở Việt Nam; CSDL đất đai quốc gia chia sẻ qua API cho cơ quan (QĐ 441/QĐ-BNNMT 2026, theo kết quả tìm kiếm, chưa đọc văn bản gốc) | — | không có |

Không có ô mẫu → **bước so diện tích thửa với diện tích tin (bộ thứ hai) không làm được**. Không đụng tập kiểm tra cuối geo_q.

## C. My Ocean City
- Tên miền: **myoceancity.vn** ("MOC — nền tảng toàn diện cho cộng đồng Ocean City"). robots chỉ chặn `/isocms/`, `/admin/`...; không thấy trang điều khoản; không chặn máy.
- Phủ 3 đại đô thị của chủ đầu tư V phía Đông Hà Nội (trang p1 = **ĐT1**, p2 = **ĐT7**, p3 = **ĐT17**) và nhiều dự án của chủ đầu tư khác.
- Trường khách xem được (không đăng nhập): bảng hàng **sơ cấp** theo tòa — lưới mã căn × tầng, trạng thái (đã bán / độc quyền / còn hàng / quỹ thứ cấp); theo trục căn: diện tích thông thủy và tim tường, loại căn, hướng, view (dạng mã), mặt bằng. Mẫu 6 tòa (2/dự án): 570 ô căn.
- **Giá: không có** khi chưa đăng nhập (ghi chú "giá đã gồm VAT & KPBT"; ô còn hàng có khóa, bấm vào → trang đăng nhập; trang "bảng giá" là bảng giá gói tài khoản). Không có ngày đăng, không có lịch sử giá. Đã thử đúng 1 ô rồi dừng.
- So với OneHousing (vin2_b, vin2_c): OneHousing là **tin thứ cấp có giá**; MOC là **bảng hàng sơ cấp không giá** → không trùng. **Dùng được cho:** bảng thuộc tính căn (diện tích thông thủy/tim tường, hướng, view theo trục) để nối vào mã căn OneHousing (tòa.tầng.căn) — nếu cần đặc trưng view/hướng cho căn hộ V. **Không dùng được** để định giá.

## Đề xuất bước tiếp (cần điều phối chọn)
1. **Phép thử thửa đất trên bộ thứ hai (TP. HCM): chưa làm được bằng nguồn công khai.** Lựa chọn duy nhất có đa giác thật là API nội bộ của cổng TP. HCM (truy vấn từng điểm). Nếu điều phối/người dùng cho phép: thử trước **50 điểm** (phần phát triển, không đụng geo_q) ≈ 5 phút; mỗi 10.000 điểm ≈ 15 giờ ở 5,5 giây/lượt (chưa đếm số tin phần phát triển TP. HCM của bộ thứ hai), dung lượng ước < 50 MB/10.000 thửa (GeoJSON, chưa đo). Rủi ro: API không tài liệu, đi qua máy chủ bên thứ ba, có thể đổi bất kỳ lúc nào. Thay thế không cần cào: dấu chân công trình OSM đã có ở `data/interim/geo_q/osm/vung_building_*.parquet` (diện tích, hình dạng công trình chứa điểm) — **không phải thửa**, phải ghi rõ.
2. **Cào nguồn mới có tọa độ: guland là ứng viên duy nhất**, nhưng (a) điều khoản là vùng xám ("hạn chế khai thác dữ liệu"), (b) chất lượng chưa đạt chắc ngưỡng, (c) phân trang bằng nút "Xem thêm" (JS) — muốn đủ tin phải đi qua trang theo đường/phường (≤ 45 thẻ/trang) hoặc gọi điểm cuối nạp thêm (chưa kiểm). Ước lượng thô nếu đi trang theo đường/phường Đà Nẵng (chưa đếm số trang): mỗi 1.000 trang × 5,5 giây ≈ 1,5 giờ, ~880 KB/trang (không lưu HTML, chỉ giữ cột cho phép → vài MB); thu ~9.000 tin ĐN có tọa độ. Trước khi cào nên **tăng mẫu kiểm lên ~100 tin/thành phố** để chốt ngưỡng (hiện TP. HCM đúng biên, n = 24).
3. Nếu chỉ cần vị trí mịn hơn đơn vị cho Đà Nẵng: hướng geo_b đề xuất (trích số nhà/kiệt từ mô tả HF) vẫn rẻ hơn và không đụng điều khoản nguồn.

## Việc cần điều phối kiểm / quyết định
- **Đệm trang thô** `data/raw/geo_ng/<tên miền>/` (ngoài git) là HTML nguyên trang, **có chứa tên và số điện thoại người đăng** trong thẻ tin (guland, cafeland...). Các file mẫu `mau_*.csv` chỉ giữ cột cho phép. Đề nghị điều phối quyết định xóa đệm sau khi kiểm (tôi không xóa file theo quy định).
- 19 tin guland lấy nhầm từ trang toàn quốc (đường dẫn `...-ho-chi-minh` chuyển về trang Việt Nam) đã tách sang `data/raw/geo_ng/mau_guland_loai.csv`, không tính vào kiểm; đã lấy lại 20 tin từ `...-tp-ho-chi-minh`.
- Đã sửa 1 lỗi trong phép kiểm trước khi chốt số: tin không tên đường bị gom nhóm theo phường (giá trị trống so bằng nhau).
- Không ghi decision_log, không commit.

## Chạy lại
```
C:\Users\ADMIN\miniconda3\python.exe src/geo/ng_mau.py cafeland 30
C:\Users\ADMIN\miniconda3\python.exe src/geo/ng_mau.py guland 30      (rồi: ng_mau.py guland 20 HCM)
C:\Users\ADMIN\miniconda3\python.exe src/geo/ng_kiem_toa.py
C:\Users\ADMIN\miniconda3\python.exe src/geo/ng_moc.py
```
Trang đã tải nằm trong đệm nên chạy lại không tải mạng.

## File đã tạo
- Code: [ng_lay.py](../../src/geo/ng_lay.py), [ng_ghi.py](../../src/geo/ng_ghi.py), [ng_tham.py](../../src/geo/ng_tham.py), [ng_dieu_khoan.py](../../src/geo/ng_dieu_khoan.py), [ng_muaban.py](../../src/geo/ng_muaban.py), [ng_alonhadat.py](../../src/geo/ng_alonhadat.py), [ng_mau.py](../../src/geo/ng_mau.py), [ng_kiem_toa.py](../../src/geo/ng_kiem_toa.py), [ng_moc.py](../../src/geo/ng_moc.py).
- Kết quả: [ng_nguon.csv](../../results/geo/ng_nguon.csv), [ng_kiem_toa.csv](../../results/geo/ng_kiem_toa.csv), log lấy mẫu [ng_log_mau_cafeland.txt](../../results/geo/ng_log_mau_cafeland.txt), [ng_log_mau_guland.txt](../../results/geo/ng_log_mau_guland.txt).
- Ngoài git: `data/raw/geo_ng/` (mẫu `mau_*.csv`, `kiem_toa_tung_tin.csv`, `mau_moc_truc_can.csv`, đệm trang, `dem.json`).

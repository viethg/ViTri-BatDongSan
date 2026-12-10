# Kết quả geo_gl — Bước 1: kiểm lại tọa độ guland.vn với mẫu lớn (tab geo_ng, 09/12/2026)

Giao việc: [20261209_geo_gl.md](20261209_geo_gl.md); khai báo, ngưỡng: điểm 508. **Mới làm Bước 1; dừng, chờ điều phối. Chưa làm Bước 2.**
Số: [gl_kiem_toa.csv](../../results/geo/gl_kiem_toa.csv) (theo luật), [gl_kiem_phu.csv](../../results/geo/gl_kiem_phu.csv) (phân tích sau). Log: [gl1_log.txt](../../results/geo/gl1_log.txt). Nhật ký: [NHAT_KY_geo_gl.md](../geo/NHAT_KY_geo_gl.md).

## Kết luận
- **Theo ngưỡng điểm 508, cả hai thành phố đều KHÔNG đạt.**
  - **Đà Nẵng:** vế khoảng cách **đạt** (76,5% tin cách đường ≤ 50 m, KTC 95% 65–85%; trung vị 16 m). Vế trùng **không đạt**: 22,4% (11/49 tin trong nhóm cùng đường, phường) trùng tọa độ < 5 m, ngưỡng ≤ 20%.
  - **TP. HCM:** vế khoảng cách **không đạt** (38,7%, KTC 95% 29–49%; trung vị 105 m). Vế trùng đạt (0/64).
- **Đà Nẵng thiếu mẫu:** 78/100 tin sau 250 trang đường (trần tôi tự đặt để giới hạn thời gian). TP. HCM đủ 100 tin sau 101 trang.
- So với ước đoán (điểm 508): Đà Nẵng ≤ 50 m ước 45–70% → thực tế 76,5% (cao hơn khoảng); trùng ước < 5% → thực tế 22,4% (cao hơn nhiều).

## Bảng số (theo luật; [gl_kiem_toa.csv](../../results/geo/gl_kiem_toa.csv))

| | Đà Nẵng | TP. HCM |
|---|---:|---:|
| Tin mẫu (có tọa độ, đúng đường của trang) | 78 | 100 |
| Số trang đường có tin trong mẫu | 42 | 37 |
| Rơi ngoài thành phố | 0 | 0 |
| Đo được khoảng cách tới đường tham chiếu (OSM) | 68 | 93 |
| Trung vị khoảng cách (m) | 16 | 105 |
| **Tỉ lệ ≤ 50 m** (ngưỡng ≥ 50%) | **76,5%** (52/68; KTC 95% 65–85%) | **38,7%** (36/93; KTC 95% 29–49%) |
| ≤ 100 m / ≤ 200 m | 86,8% / 94,1% | 47,3% / 67,7% |
| Tin có tin khác cùng (đường, phường) | 49 | 64 |
| **Trùng tọa độ < 5 m trong nhóm** (ngưỡng ≤ 20%) | **22,4%** (11/49) | **0%** (0/64) |
| Nằm đúng phường ghi trong tin (đệm 200 m) | 95,8% | 84,4% |
| Trùng tâm phường (≤ 100 m) | 0 | 1 |
| **Đạt ngưỡng 508** | **không** (vế trùng) | **không** (vế khoảng cách) |

## Phân tích sau (không thuộc luật, chỉ để điều phối đọc)
- **11 tin trùng ở Đà Nẵng nằm trong 4 cụm:** 3 cụm 2 tin **cùng diện tích và cùng giá** (gần như chắc là một bất động sản đăng 2 lần); 1 cụm 5 tin cùng diện tích, 3 mức giá (cùng một lô do nhiều người đăng, hoặc các lô giống nhau liền kề). Không có cụm nào gồm các bất động sản khác diện tích. Kiểu mã hóa từ chữ thì sẽ gom các bất động sản khác nhau trên cùng đường về một điểm; ở đây không thấy kiểu đó.
- Gộp tin đăng lại (cách nhau < 5 m, cùng đường, cùng diện tích và giá → giữ 1 tin): còn 73 tin; tỉ lệ trùng trong nhóm **3/41 = 7,3%**. Đây là cách đọc khác với luật đã khai báo; đọc thế nào là quyết định của điều phối.
- **TP. HCM, sai lệch dồn theo đường:** trong 32 trang đường đo được, 12 trang có trung vị khoảng cách ≤ 50 m, 8 trang 50–200 m, **12 trang > 200 m**. Đà Nẵng: 30/37 trang ≤ 50 m. Chưa tách được nguyên nhân ở TP. HCM: điểm ghim lệch, hay đường OSM cùng tên ở gần không có (khi đó phép đo lấy đường cùng tên ở xa). Đường thẻ khớp đường trang theo địa chỉ cũ: 87% ở TP. HCM so với 97% ở Đà Nẵng.

## Phát hiện ảnh hưởng tới Bước 2
- **Tỉ lệ tin có tọa độ thấp hơn nhiều so với geo_ng.** Trong các thẻ đúng đường của trang: Đà Nẵng **94/467 = 20%** có tọa độ; TP. HCM 267/511 = 52%. Con số 58% ở geo_ng (trang thành phố) bị thổi lên bởi thẻ VIP: thẻ VIP lặp lại ở đầu mọi trang và thường có tọa độ.
- **Ước lại Bước 2 (thô):** 16.288 tin Đà Nẵng × ~20% → khoảng **3.000–3.500 tin có tọa độ**, không phải ~9.400 như điểm 508. Đà Nẵng có 3.251 trang đường; đi hết ở 6,5 giây/lượt ≈ 6 giờ, quá trần 4 giờ. Mỗi trang đường chỉ hiện ≤ 45 thẻ, chưa biết có phủ hết tin của các đường đông tin không. Đây là ước thô từ mẫu đường ngẫu nhiên, chưa kiểm.
- Loại bất động sản trong mẫu không chỉ nhà đất (có homestay, căn hộ, phòng): trang `mua-ban-bat-dong-san` gồm mọi loại. Bước 2 cần lọc loại.

## Đã làm
1. [gl_lay.py](../../src/geo/gl_lay.py): tải trong bộ nhớ, **không lưu HTML**, ≥ 6,5 giây/lượt, 1 kết nối, tự kiểm robots, dừng khi 403/429/503/thử thách/trang rỗng/chuyển hướng lạ. Không lần nào phải dừng; không gặp 404.
2. [gl0_ds_duong.py](../../src/geo/gl0_ds_duong.py): sitemap `seo-index.xml` → `listing-mua-ban-road-1..4.xml` (33.338 trang đường toàn quốc) → Đà Nẵng 3.251, TP. HCM 13.390 trang (chỉ lưu đường dẫn).
3. [gl1_mau.py](../../src/geo/gl1_mau.py): đường ngẫu nhiên seed 42; mỗi trang chỉ lấy thẻ có đường trong địa chỉ (cũ hoặc mới) khớp đường của trang, tối đa 5 thẻ có tọa độ/đường. Chỉ ghi: mã tin, lat, lon, địa chỉ cũ/mới (đường, phường, quận), loại, đặc điểm, diện tích, giá, ngày đăng (dạng "x ngày trước"), đường dẫn tin. Không ghi tên, số điện thoại, ảnh người đăng.
4. [gl2_kiem.py](../../src/geo/gl2_kiem.py) (luật), [gl3_phu.py](../../src/geo/gl3_phu.py) (phân tích sau).

**Lỗi ở lần chạy đầu (đã sửa, dữ liệu loại):** regex lấy tên đường từ đường dẫn chỉ nhận dạng có quận, trong khi trang đường là dạng địa chỉ mới (`...-duong-<đường>-phuong-<phường>-...`). Thêm vào đó, tôi lấy 5 thẻ có tọa độ đầu tiên mỗi trang, mà các thẻ này là thẻ VIP lặp lại → 0/60 thẻ đúng đường. 60 tin chuyển sang `data/raw/guland/gl_mau_loai_v1.csv`, không dùng. 89 trang đã thăm ở lần này không tải lại; trần 250 trang Đà Nẵng tính cả 80 trang đó.

**Lượt tải guland:** 364 (robots, sitemap 6 file, 351 trang đường; seo-index tải 2 lần). Không lưu HTML. Không in nội dung file khóa (không đụng tới). Không ghi các sổ chung, không commit.

## Cần điều phối quyết định
1. Đọc Đà Nẵng theo luật ("không đạt", 22,4%) hay chấp nhận cách gộp tin đăng lại (7,3%)? Luật 508 không nói gì về tin đăng lại.
2. Nếu sang Bước 2: Đà Nẵng ước chỉ ~3.000–3.500 tin có tọa độ (không phải ~9.400), đi hết trang đường ≈ 6 giờ (quá trần 4 giờ). Cần lọc loại nhà đất và gộp tin đăng lại.
3. TP. HCM không đạt vế khoảng cách → không dùng guland TP. HCM để ghép thửa (gợi ý ở điểm 509) nếu chưa rõ nguyên nhân sai lệch theo đường.

## Chạy lại
```
C:\Users\ADMIN\miniconda3\python.exe src/geo/gl0_ds_duong.py
C:\Users\ADMIN\miniconda3\python.exe src/geo/gl1_mau.py      (bỏ qua trang đã thăm trong data/raw/guland/gl_da_tham.csv)
C:\Users\ADMIN\miniconda3\python.exe src/geo/gl2_kiem.py
C:\Users\ADMIN\miniconda3\python.exe src/geo/gl3_phu.py
```
Dữ liệu ngoài git: `data/raw/guland/` (`ds_duong.csv`, `gl_mau.csv`, `gl_mau_loai_v1.csv`, `gl_da_tham.csv`, `gl_kiem_tung_tin.csv`, `nhip.json`).

# Kết quả geo_ov: Overture Places, độ đầy đủ của OSM, OSM ∪ Overture ở ba mốc geo_n

> Tab code viết 09/12/2026 theo [20261209_geo_ov.md](20261209_geo_ov.md), khai báo điểm 500. **Phân tích sau, chỉ CV.** Không mở tập kiểm tra cuối, không đổi mô hình cuối, không ghi sổ chung, không commit. Nhật ký chi tiết: [NHAT_KY_geo_ov.md](../geo/NHAT_KY_geo_ov.md).

## Tóm tắt
- **Điểm dừng 1 đạt:** tính lại 53 cột OSM từ điểm thô khớp tuyệt đối bảng đã lưu; ba mốc tái tạo đúng −14,72 / −14,23 / −3,42 (lệch 0,00).
- **D1:** so với Overture, OSM có **12,4% [9,9; 14,7]** số điểm ở Đà Nẵng và **7,2% [6,3; 8,4]** ở TP. HCM cũ (7 nhóm, ghép 50 m). Kiểm tay cho thấy phần lớn cặp khớp ở khu dày là hai cơ sở khác nhau. Sau khi trừ số khớp ngẫu nhiên (phép giả dịch 300 m), con số còn **5,9% và 3,5%**. Cả hai thấp hơn ước đoán 15–45%.
- **D2:** thêm Overture làm số điểm tiện ích trong 7 nhóm ở Đà Nẵng tăng từ 3.456 lên 12.361 (độ tin ≥ 0,5). Dù vậy, **mức giảm sai số không đổi rõ ở cả ba mốc**: mọi KTC 95% của Δ(gộp) − Δ(OSM) đều chứa 0, các giá trị điểm nằm trong khoảng −0,12 đến +0,35 điểm %. Theo luật đọc, **độ đầy đủ ở mức hiện có không quyết định mức giảm**.
- **Câu trả lời:** ở Đà Nẵng, bổ sung tiện ích để OSM "đầy đủ hơn" (tăng khoảng 3,6 lần trong 7 nhóm) **không làm mức giảm sai số tăng hay giảm phân biệt được**. Lý do khả dĩ: OSM thưa vẫn xếp đúng thứ hạng mật độ giữa các khu (tương quan hạng 0,86–0,97 giữa cột đếm OSM và cột đếm gộp).

## Lệnh đã chạy (từ thư mục gốc, `C:\Users\ADMIN\miniconda3\python.exe`, `PYTHONIOENCODING=utf-8`)
| Bước | Lệnh | Ra |
|---|---|---|
| 0 | `pip install duckdb` (2.0.1); `python src/geo/ov0_tai.py --uoc`, rồi `--tai` | [places_vn_2026-11-18.0.parquet](../../data/external/overture/places_vn_2026-11-18.0.parquet) (ngoài git), [ov0_tai_log.txt](../../results/geo/ov0_tai_log.txt) |
| D2 tái tạo | `python src/geo/ov1_dac_trung.py osm`; `python src/geo/ov2_mo_hinh.py osm i,ii,iii`; `python src/geo/ov3_so.py` | [dn_osm.parquet](../../data/interim/geo_ov/dn_osm.parquet), [ov1_log.txt](../../results/geo/ov1_log.txt), [ov3_log.txt](../../results/geo/ov3_log.txt) |
| D1 | `python src/geo/ov4a_bang_loai.py` (trước khi ghép); `python src/geo/ov4_day_du.py`; `python src/geo/ov4b_khop_ngau_nhien.py` (kiểm thêm) | [ov_bang_loai.csv](../../results/geo/ov_bang_loai.csv), [ov_d1_nhom.csv](../../results/geo/ov_d1_nhom.csv), [ov_d1_quan.csv](../../results/geo/ov_d1_quan.csv), [ov_d1_khop_gia.csv](../../results/geo/ov_d1_khop_gia.csv), [ov4_log.txt](../../results/geo/ov4_log.txt) |
| D2 | `python src/geo/ov1_dac_trung.py gop05` (và `gop08`, `ov05`); `python src/geo/ov2_mo_hinh.py gop05,gop08,ov05 i,ii,iii`; `python src/geo/ov2_mo_hinh.py osm,gop05,gop08,ov05 i --s43`; `python src/geo/ov3_so.py` (và `--s43`); `python src/geo/ov5_hinh.py` | [ov_d2_bang.csv](../../results/geo/ov_d2_bang.csv), [ov_d2_bang_s43.csv](../../results/geo/ov_d2_bang_s43.csv), OOF ở [ov_oof/](../../results/geo/ov_oof/), [ov2_log.txt](../../results/geo/ov2_log.txt), [fig_geo_ov_d2.png](../../figures/fig_geo_ov_d2.png) |

Script: [ov_lib.py](../../src/geo/ov_lib.py), [ov_gop.py](../../src/geo/ov_gop.py), [ov0_tai.py](../../src/geo/ov0_tai.py), [ov1_dac_trung.py](../../src/geo/ov1_dac_trung.py), [ov2_mo_hinh.py](../../src/geo/ov2_mo_hinh.py), [ov3_so.py](../../src/geo/ov3_so.py), [ov4a_bang_loai.py](../../src/geo/ov4a_bang_loai.py), [ov4_day_du.py](../../src/geo/ov4_day_du.py), [ov4b_khop_ngau_nhien.py](../../src/geo/ov4b_khop_ngau_nhien.py), [ov5_hinh.py](../../src/geo/ov5_hinh.py). Không sửa script của tab khác; chỉ import `n_lib` (`nap_dn`, `boot`, `doc_ktc`), `eval_lib`, `features`, `p1_model_lib`.

## Bước 0. Dữ liệu
- Bản phát hành **2026-11-18.0** (mới nhất trên kho công khai; bản trước là 2026-10-21.0). Theo metadata, ước tải 195 MB (cận trên); thực tải ~3,5 phút. File ghép: 101,3 MB, **2.296.945 điểm trong khung bao Việt Nam** (khung chữ nhật lon 102,1–109,6, lat 8,3–23,5, có lẫn một phần nước láng giềng; không có ranh giới quốc gia để cắt đúng). Trong vùng Đà Nẵng (47 phường): 71.435 điểm; TP. HCM cũ (269 phường có hình): 371.088 điểm.
- **Khác giao việc:** bản 2026 không còn cột `categories`; dùng `taxonomy.primary` (loại chính) và `taxonomy.hierarchy` (cây phân loại). Không lấy điện thoại, email, website, mạng xã hội, địa chỉ.
- Nguồn dữ liệu trong khung: dataset `meta` chiếm 2.275.356 điểm (99%); Microsoft 8.962; AllThePlaces 7.887; Foursquare 2.852; còn lại < 2.000. **Không điểm nào có nguồn OpenStreetMap**, nên tỉ lệ bị loại vì nguồn OSM là 0%.
- **Công nhận nguồn:** chứa dữ liệu của Overture Maps Foundation (Overture Places, bản 2026-11-18.0), giấy phép CDLA Permissive 2.0; nguồn thành phần của từng điểm ghi trong trường `sources`.

## D1. Độ đầy đủ của OSM
Bảng chuyển loại ([ov_bang_loai.csv](../../results/geo/ov_bang_loai.csv), 202 loại Overture) được ghi trước khi ghép và không sửa sau đó. Có hai quyết định cần điều phối xem lại:
1. Bản này không có loại `supermarket` riêng. Siêu thị nằm lẫn trong `grocery_store` (tạp hóa), nên `grocery_store` được đưa vào nhóm siêu thị/cửa hàng tiện lợi với thẻ `shop=convenience` (cách OSM Việt Nam gắn tạp hóa).
2. Quán bar, pub được tính vào nhóm quán ăn/cà phê, vì OSM gộp chúng chung cột `an_uong`.

Ghép một–một theo khoảng cách tăng dần, cùng nhóm, trong 50 m. KTC 95% tính bằng bootstrap 1.000 lần theo ô 1 km.

| Nhóm | ĐN: OSM / Overture / khớp | ĐN: đầy đủ [KTC] | ĐN: trừ ngẫu nhiên | HCM cũ: OSM / Overture / khớp | HCM: đầy đủ [KTC] | HCM: trừ ngẫu nhiên |
|---|---|---|---|---|---|---|
| Chợ | 51 / 39 / 5 | 12,8% [3,1; 23,5] | 12,8% | 205 / 175 / 9 | 5,1% [2,3; 8,5] | 4,4% |
| Trường | 257 / 1.355 / 147 | 10,8% [9,0; 12,8] | 8,8% | 1.439 / 7.494 / 847 | 11,3% [10,4; 12,3] | 8,6% |
| Bệnh viện, phòng khám | 57 / 921 / 38 | 4,1% [2,9; 5,5] | 3,2% | 409 / 6.772 / 279 | 4,1% [3,2; 5,2] | 2,7% |
| Siêu thị, cửa hàng tiện lợi | 462 / 1.559 / 158 | 10,1% [7,6; 12,8] | 6,4% | 1.413 / 7.358 / 653 | 8,9% [7,7; 10,1] | 5,8% |
| Ngân hàng, ATM | 412 / 317 / 117 | 36,9% [28,7; 44,0] | 27,8% | 1.152 / 1.810 / 491 | 27,1% [23,7; 30,4] | 22,2% |
| Quán ăn, cà phê | 2.036 / 14.336 / 1.835 | 12,8% [10,0; 15,4] | 5,2% | 4.551 / 66.544 / 4.220 | 6,3% [5,3; 7,6] | 2,2% |
| Công viên | 147 / 55 / 7 | 12,7% [3,8; 20,8] | 11,8% | 804 / 546 / 74 | 13,6% [10,8; 16,4] | 11,3% |
| **Cả 7 nhóm** | 3.422 / 18.582 / 2.307 | **12,4% [9,9; 14,7]** | **5,9%** | 9.973 / 90.699 / 6.573 | **7,2% [6,3; 8,4]** | **3,5%** |

- Độ nhạy theo bán kính ghép (cả 7 nhóm): 25 m 10,1% / 5,8%; 50 m 12,4% / 7,2%; 100 m 14,1% / 8,4% (Đà Nẵng / TP. HCM cũ).
- Ước tổng Lincoln–Petersen (ước tổng số điểm thật từ hai lần đếm độc lập; 50 m, cả 7 nhóm): Đà Nẵng 27.563 [21.890; 34.140], TP. HCM cũ 137.615 [125.129; 152.968]. Từng nhóm có trong [ov_d1_nhom.csv](../../results/geo/ov_d1_nhom.csv). **Không nên dùng số này như số thật.** Hai nguồn không độc lập (cùng bỏ sót những nơi vắng), và số khớp bị thổi lên bởi khớp ngẫu nhiên (xem dưới).
- Ở chợ và công viên, OSM có nhiều điểm hơn Overture (51 so với 39; 147 so với 55). Overture yếu ở hai loại này, nên với hai nhóm này "độ đầy đủ OSM" theo cách tính trên không có ý nghĩa.
- **Theo quận** ([ov_d1_quan.csv](../../results/geo/ov_d1_quan.csv), cả 7 nhóm): nội thành cao hơn ngoại thành. Đà Nẵng: Ngũ Hành Sơn 18,9%, Sơn Trà 16,6%, Hải Châu 13,8% so với Cẩm Lệ 4,2%, Hòa Vang 5,4%. TP. HCM: Quận 5 22,5%, Quận 1 17,1% so với Hóc Môn 2,1%, Củ Chi 2,3%. Tuy nhiên khớp ngẫu nhiên cao hơn ở khu dày, nên một phần chênh này đến từ mật độ.
- **Kiểm tay** (20 cặp khớp, 20 điểm Overture không khớp ở Đà Nẵng; tên chỉ dùng để đối chiếu, không ghi ra đây):
  - Trong 20 cặp khớp, chỉ 4 cặp là cùng cơ sở; 2 cặp chưa xác định vì OSM không có tên; **14 cặp là hai cơ sở khác nhau ở gần nhau**.
  - Overture **nhầm nhóm 2/40** (cửa hàng máy pha cà phê bị gắn loại quán cà phê; đại lý bạc bị gắn loại trung tâm thương mại), thêm 1 điểm chưa rõ; 2 điểm đúng nhóm nhưng sai loại con (mầm non gắn tiểu học; phòng khám gắn bệnh viện).
  - **Hạn chế:** không xem được bản đồ OSM trực quan. Việc kiểm dựa trên loại, thẻ OSM và tên, nên điều phối có thể muốn kiểm lại vài điểm trên bản đồ.
- **Kiểm thêm, ngoài giao việc** ([ov4b_khop_ngau_nhien.py](../../src/geo/ov4b_khop_ngau_nhien.py)): dịch toàn bộ điểm OSM 300 m theo 8 hướng rồi ghép lại để đo số khớp do ngẫu nhiên. Kết quả: Đà Nẵng khớp ngẫu nhiên trung bình 1.218 (1.062–1.356) trên 2.307 khớp thật; TP. HCM cũ 3.416 trên 6.573. Ảnh hưởng tập trung ở quán ăn/cà phê. Phép này chỉ để đọc đúng số khớp, không thay số chính; cột "trừ ngẫu nhiên" ở bảng trên là (khớp thật − khớp giả) / số Overture.

**So với ước đoán (điểm 500):**
| Ước đoán | Thực tế | Đánh giá |
|---|---|---|
| Toàn bộ 15–45% | 12,4% / 7,2%; trừ ngẫu nhiên 5,9% / 3,5% | thấp hơn khoảng |
| Trường 40–80% | 10,8% / 11,3% | thấp hơn nhiều |
| Chợ 25–60% | 12,8% (chỉ 39 điểm Overture) / 5,1% | thấp hơn, và Overture yếu ở chợ |
| Quán ăn/cà phê < 25% | 12,8% / 6,3% | trúng |
| Nội thành cao hơn ngoại thành | đúng theo giá trị điểm | trúng, nhưng có lẫn ảnh hưởng của mật độ |

## D2. OSM ∪ Overture thay OSM ở ba mốc (Đà Nẵng)
- **Điểm dừng 1, đạt:** 25 cột OSM phụ thuộc bộ tiện ích (đếm 9 nhóm × 500/1.000 m, `n_poi_500m`, khoảng cách tới trường/bệnh viện/chợ và `_min`, `n_poi_500m_dolech`) được tính lại từ [pois.json](../../data/external/osm/features/pois.json) và trùng tuyệt đối bảng đã lưu (lệch 0 trên 51.511 tin). 28 cột còn lại (đường, công trình, đất, nước, phường) giữ nguyên. Ba mốc tái tạo được:

| Mốc | Phép so | Δ tính lại | Δ geo_n | Lệch |
|---|---|---|---|---|
| (i) | K3 − L0, có lịch sử giá (đơn vị chưa thấy), PARAMS_V4 | −14,72 | −14,72 | 0,00 |
| (ii) | K3 − L0, khu chưa có tin (phường chưa thấy), PARAMS_V4 | −14,23 | −14,23 | 0,00 |
| (iii) | L3 − L2, khu chưa có tin, V6_PARAMS | −3,42 | −3,42 | 0,00 |

- **Các bộ tiện ích thử** ([ov_gop.py](../../src/geo/ov_gop.py)). Vùng lấy Overture là khung bao của chính các điểm OSM; trong vùng này có 18.945 điểm Overture thuộc 7 nhóm.
  - **Gộp ≥ 0,5:** 13.907 điểm Overture đạt độ tin; 5.002 điểm có điểm OSM cùng nhóm trong 50 m; **thêm 8.905 điểm** (quán ăn/cà phê 6.214; trường 991; siêu thị/cửa hàng tiện lợi 873; bệnh viện/phòng khám 638; ngân hàng/ATM 117; công viên 47; chợ 25).
  - **Gộp ≥ 0,8:** thêm 3.354 điểm.
  - **Chỉ Overture:** bỏ 3.456 điểm OSM thuộc 7 nhóm, thay bằng 13.907 điểm Overture ≥ 0,5.
  - Mỗi điểm thêm vào mang thẻ OSM theo bảng chuyển loại, nên được tính vào đúng các cột như điểm OSM cùng thẻ (kể cả `n_cua_hang`, `n_giai_tri`, `n_poi_500m`).
  - Không lọc theo trạng thái hoạt động (giao việc không nêu; ở Đà Nẵng trường này trống ở mọi điểm).
- **Số chính:** Δ(bộ) − Δ(OSM) = MdAPE(bộ) − MdAPE(OSM), so theo cặp, bootstrap 1.000 lần (mốc i theo nhóm đơn vị; mốc ii, iii theo phường), chia fold seed 42.

| Mốc | Bộ tiện ích | Δ so với nền | **Δ − Δ(OSM) [KTC 95%]** | ΔPPE10 [KTC] | Δ sai số tiền, triệu đồng/căn [KTC] | Đọc |
|---|---|---|---|---|---|---|
| (i) | OSM gốc | −14,72 | — | — | — | — |
| (i) | Gộp ≥ 0,5 | −14,81 | −0,09 [−0,25; +0,05] | +0,15 [−0,28; +0,60] | −10 [−25; +10] | chứa 0 |
| (i) | Gộp ≥ 0,8 | −14,84 | −0,12 [−0,28; +0,01] | −0,11 [−0,49; +0,30] | −1 [−16; +18] | chứa 0 |
| (i) | Chỉ Overture | −14,82 | −0,10 [−0,28; +0,03] | −0,19 [−0,61; +0,28] | +2 [−18; +15] | chứa 0 |
| (ii) | OSM gốc | −14,23 | — | — | — | — |
| (ii) | Gộp ≥ 0,5 | −14,04 | +0,18 [−0,25; +0,57] | −0,22 [−0,94; +0,57] | +28 [−2; +61] | chứa 0 |
| (ii) | Gộp ≥ 0,8 | −14,34 | −0,11 [−0,46; +0,27] | +0,20 [−0,56; +0,88] | +13 [−28; +47] | chứa 0 |
| (ii) | Chỉ Overture | −13,87 | +0,35 [−0,01; +0,70] | **−0,97 [−1,72; −0,12]** | **+30 [+2; +73]** | chứa 0 (sát) |
| (iii) | OSM gốc | −3,42 | — | — | — | — |
| (iii) | Gộp ≥ 0,5 | −3,07 | +0,34 [−0,06; +0,79] | −0,45 [−1,38; +0,37] | +17 [−21; +87] | chứa 0 |
| (iii) | Gộp ≥ 0,8 | −3,43 | −0,01 [−0,28; +0,25] | +0,24 [−0,35; +0,74] | −6 [−28; +25] | chứa 0 |
| (iii) | Chỉ Overture | −3,19 | +0,22 [−0,23; +0,74] | −0,52 [−1,51; +0,37] | +7 [−31; +78] | chứa 0 |

- **Lặp với chia fold seed 43 (mốc i):** gộp ≥ 0,5 −0,05 [−0,22; +0,12]; gộp ≥ 0,8 −0,10 [−0,25; +0,04]; chỉ Overture −0,05 [−0,24; +0,11]. Đều chứa 0 và cùng chiều với seed 42. Mốc (ii) và (iii) chia theo phường nên chỉ có một cách chia.
- **So với ước đoán:** (i) [−1,0; +0,5] → khoảng −0,12 đến −0,09, trúng; (ii) [−2,0; +1,0] → −0,11 đến +0,35, trúng; (iii) [−1,0; +0,5] → −0,01 đến +0,34, trúng. Các ước đoán là khoảng rộng và có chứa 0, nên "trúng" ở đây không mang nhiều thông tin.
- **Luật đọc** (chỉ đọc các mốc đạt kiểm khớp; cả ba mốc đều đạt): mọi KTC của Δ(gộp) − Δ(OSM) đều chứa 0 → **độ đầy đủ ở mức hiện có không quyết định mức giảm**. Không có bằng chứng dữ liệu thật để bác hay xác nhận nghi ngờ "cải thiện do nhiễu".

![Mức giảm MdAPE theo mốc và bộ tiện ích](../../figures/fig_geo_ov_d2.png)

Hình [fig_geo_ov_d2.png](../../figures/fig_geo_ov_d2.png): bên trái là mức giảm MdAPE so với nền ở từng mốc và bộ tiện ích; bên phải là hiệu so với OSM gốc. Hình phải được thêm vì chênh lệch giữa các bộ (dưới 0,4 điểm %) gần như không thấy được trên thang 15 điểm % của hình trái.

## Nhận xét
1. **OSM thưa nhưng vẫn giữ đúng thứ hạng giữa các khu.** OSM chỉ có khoảng 6–12% số tiện ích mà Overture ghi nhận, nhưng cột đếm OSM có tương quan hạng (Spearman, trên 43.187 tin phần phát triển) 0,86–0,97 với cột đếm sau khi gộp ≥ 0,5 (quán ăn 0,91; trường 0,86; y tế 0,86; chợ/siêu thị 0,91; tài chính 0,97; `n_poi_500m` 0,94). Khoảng cách tới trường/chợ tương quan thấp hơn (0,78; 0,82). Mô hình cây dựa vào thứ tự giá trị, nên thêm điểm mà giữ nguyên thứ tự thì gần như không thêm thông tin. Kết quả ở [ov_tuong_quan_hang.txt](../../results/geo/ov_tuong_quan_hang.txt).
2. **Thêm nhiều điểm độ tin thấp có xu hướng làm hại ở kịch bản khu chưa có tin.** Bộ chỉ Overture và bộ gộp ≥ 0,5 có Δ dương ở mốc (ii), (iii) (+0,18 đến +0,35 điểm %, KTC chứa 0 nhưng sát). Với bộ chỉ Overture ở mốc (ii), hai thước đo phụ có KTC không chứa 0: PPE10 −0,97 điểm % và sai số tiền +30 triệu đồng/căn. Bộ ≥ 0,8 trung tính ở cả ba mốc. Kết luận thận trọng: điểm Overture độ tin thấp ở Việt Nam có nhiễu về loại và vị trí, nên không nên đưa vào mà không lọc.
3. **Độ đầy đủ đo bằng ghép vị trí bị thổi lên ở khu dày.** Cả kiểm tay và phép giả dịch 300 m đều cho thấy khoảng một nửa số khớp trong 50 m là ngẫu nhiên (ở quán ăn/cà phê tới 60–66%). Muốn đo độ đầy đủ đúng hơn cần ghép thêm theo tên, việc này chưa làm. Số Lincoln–Petersen và thứ hạng theo quận chỉ nên đọc như thứ bậc thô.

## Điểm cần điều phối quyết định hoặc kiểm
- Hai lựa chọn trong bảng chuyển loại (`grocery_store` → `shop=convenience`; tính bar/pub vào quán ăn/cà phê).
- Phép giả dịch 300 m là kiểm thêm ngoài giao việc; có giữ cột "trừ ngẫu nhiên" trong báo cáo chính hay không.
- Kiểm tay chưa xem trên bản đồ; nếu cần, mẫu 40 điểm (có tọa độ, loại, tên) nằm ở `results/geo/ov_d1_mau_kiem.parquet` (có tên cơ sở kinh doanh, không phải tên người; không đưa vào báo cáo).
- Phép thử của tab này chưa được ghi vào [CHI_MUC_PHEP_THU.md](../../results/CHI_MUC_PHEP_THU.md), `results_summary.md` hay `decision_log.md` (theo phân vai, điều phối ghi). Gồm: D1 (độ đầy đủ, 2 thành phố), D1 kiểm thêm (khớp ngẫu nhiên), D2 (3 bộ × 3 mốc, cộng seed 43 ở mốc i).

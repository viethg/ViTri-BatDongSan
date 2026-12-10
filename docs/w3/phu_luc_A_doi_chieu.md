# Phụ lục A, đối chiếu với code (T11, 19/11/2026)

Bảng này đọc thẳng từ code, không suy đoán; decision_log điểm 191. Số đo trên tin lấy từ `results/w3/t11_pl_a.csv` và `results/w3/log_t11.txt`, tính trên phần CV (43.187 tin).

**File nguồn:**

- OSM: `src/w2/p1_osm_features.py`. Bản `_p1` được chép từ `src/w2/step_osm_features.py`, giữ nguyên quy tắc. Giá trị của đơn vị cũ lấy từ bộ nhớ đệm do bản cũ tính; đã kiểm lại 20 đơn vị, khớp.
- Tải OSM: `src/w2/step_osm_download.py`.
- Điểm lấy mẫu: `src/w2/p1_location.py`.
- Phường: `src/w2/build_wards.py`.
- Ảnh: `src/w2/p1_sat_features.py`, `src/w2/step_s2_composite.py`.
- Danh sách cột của mô hình: `src/lib/features.py` (OSM_P1, SAT_IDX).

## 0. Phần chung

| Mục | Code làm gì | File:dòng |
|---|---|---|
| Hệ tọa độ, khoảng cách | Mọi hình học được đổi sang UTM 49N (EPSG:32649). Mọi khoảng cách là **đường thẳng (Euclid)** trên mặt phẳng UTM. Không có phép đo nào theo mạng đường. | p1_osm_features.py:16, 46–52 |
| Điểm lấy mẫu | **Đoạn dài dưới 250 m:** 1 điểm ở giữa.<br>**Đoạn dài từ 250 m:** n = ⌊L/250⌋ + 1 điểm, cách nhau 250 m, cụm điểm canh giữa đoạn.<br>**Khi n > 20:** lấy đúng 20 điểm, cách đều L/20 (lúc này khoảng cách > 250 m).<br>Bỏ điểm cách một điểm đã giữ dưới 50 m. | p1_location.py:24, 280–301 |
| Gộp điểm → đơn vị | Trung bình qua các điểm.<br>Thêm giá trị nhỏ nhất cho 6 khoảng cách.<br>Thêm độ lệch chuẩn qua các điểm cho 2 cột; bằng 0 nếu đơn vị chỉ có 1 điểm. | p1_osm_features.py:156–162 |
| Gộp đơn vị → phường (tin chỉ biết phường) | Trung bình có trọng số n_tin của các đơn vị trong phường. Trước khi lấy trung bình, ô thiếu được điền bằng trung bình cột trong phường. **n_tin đếm trên cả 51.511 tin của df_scope_p1** (gồm tập kiểm tra cuối; chỉ dùng số tin, không dùng giá). | p1_osm_features.py:198–200; p1_location.py:69–73 |
| Gán cho tin | Tin có đơn vị nhận giá trị của đơn vị; tin không có nhận giá trị của phường, kèm cờ dac_trung_muc_phuong = 1. Phần CV có 6.185 tin (14,32%) mang cờ này. | p1_osm_features.py:211–218 |
| Giá trị thiếu | Không điền. LightGBM tự xử lý NaN. Chỉ dt_cong_trinh_tv_500m có thiếu, ở 0,37% tin phần CV. | p1_osm_features.py:138 |
| Thời điểm dữ liệu OSM | Overpass, khung 15,918–16,2155°B, 107,8188–108,3391°Đ. Riêng bờ biển dùng khung rộng hơn. | step_osm_download.py:7–8 |

## A1. 53 cột OSM

| Cột | Số cột | Nguồn OSM | Hình học | Cách đo | Gộp | File:dòng |
|---|---|---|---|---|---|---|
| n_giao_duc_500m, _1000m | 2 | amenity ∈ {school, university, college, kindergarten} | Một điểm cho mỗi đối tượng: node lấy tọa độ node; way/relation lấy "center" Overpass trả về (tâm khung bao). | Đếm số điểm trong **vòng tròn** bán kính 500 m và 1.000 m. | trung bình | 57–65, 67–82 |
| n_y_te_* | 2 | amenity ∈ {hospital, clinic, doctors, pharmacy, dentist} | như trên | như trên | trung bình | 69 |
| n_cho_sieu_thi_* | 2 | amenity = marketplace, hoặc shop ∈ {supermarket, mall, department_store, convenience} | như trên | như trên | trung bình | 70 |
| n_an_uong_* | 2 | amenity ∈ {restaurant, cafe, fast_food, bar, pub, food_court} | như trên | như trên | trung bình | 71 |
| n_tai_chinh_* | 2 | amenity ∈ {bank, atm} | như trên | như trên | trung bình | 72 |
| n_du_lich_* | 2 | có thẻ tourism (mọi giá trị) | như trên | như trên | trung bình | 73 |
| n_giai_tri_* | 2 | có thẻ leisure (mọi giá trị) | như trên | như trên | trung bình | 74 |
| n_ton_giao_* | 2 | amenity = place_of_worship | như trên | như trên | trung bình | 75 |
| n_cua_hang_* | 2 | có thẻ shop (mọi giá trị) | như trên | như trên | trung bình | 76 |
| n_poi_500m | 1 | **Mọi đối tượng trong pois.json** (6.872 đối tượng). File gồm mọi amenity (kể cả parking, fuel…), shop, tourism, leisure, cùng aeroway = aerodrome, railway = station, natural = beach. | như trên | Đếm trong vòng tròn 500 m. | trung bình | 83–84; download 14–17 |
| n_poi_500m_dolech | 1 | như n_poi_500m | | Độ lệch chuẩn của n_poi_500m giữa các điểm của đơn vị. **Đây là cột thứ 20 của nhóm tiện ích.** | độ lệch chuẩn | 161–162 |
| kc_truong_m, kc_truong_m_min | 2 | **chỉ** amenity = school (195 đối tượng) | Điểm (node, hoặc center của way/relation) | Khoảng cách đường thẳng tới điểm gần nhất | trung bình; nhỏ nhất | 85–86, 159–160 |
| kc_benh_vien_m | 1 | amenity ∈ {hospital, clinic} | điểm | như trên | trung bình (không có bản nhỏ nhất) | 85–86 |
| kc_cho_m, kc_cho_m_min | 2 | Cùng nhóm với n_cho_sieu_thi (518 đối tượng). **Trong đó 409 là shop = convenience; chỉ 54 là amenity = marketplace.** | điểm | như trên | trung bình; nhỏ nhất | 85–86 |
| kc_bien_m, _min | 2 | way natural = coastline (khung rộng) | đường | Khoảng cách tới điểm gần nhất trên hợp các đường | trung bình; nhỏ nhất | 89–96 |
| kc_song_m, _min | 2 | way waterway ∈ {river, canal} | đường | như trên | trung bình; nhỏ nhất | 93, 97 |
| kc_mat_nuoc_m | 1 | way natural = water. **Chỉ lấy way, không có relation** (water.json chỉ có 693 way). | **Viền vùng được dựng thành đường**, nên điểm nằm trong hồ nhận khoảng cách tới bờ, không phải 0. | như trên | trung bình | 93, 98; download 19–21 |
| kc_bai_tam_m, _min | 2 | natural = beach | điểm (center nếu là vùng) | Khoảng cách đường thẳng tới điểm gần nhất | trung bình; nhỏ nhất | 99–100 |
| kc_san_bay_m | 1 | aeroway = aerodrome. Có 2 đối tượng; chỉ giữ cái có iata = DAD. | điểm (center) | như trên | trung bình | 101–105 |
| kc_trung_tam_m, _min | 2 | Các way đường OSM tên "Cầu Rồng" | Tâm hình học của hợp các way đó | Khoảng cách đường thẳng | trung bình; nhỏ nhất | 110–115 |
| dai_duong_250m_km, _500m_km | 2 | **Chỉ way highway có thẻ name** (osm_named_highways_danang.json, 8.660 way, mọi loại highway kể cả service, motorway, construction, footway) | Vòng tròn = shapely buffer (đa giác 64 cạnh) | Tổng chiều dài phần đường nằm trong vòng tròn, đơn vị km | trung bình | 107–109, 118–123 |
| n_cong_trinh_250m, _500m | 2 | way building. **Chỉ way, không có relation.** Bỏ đa giác lỗi và đa giác có diện tích ≤ 5 m²; 54.894 way. | Tâm của từng công trình | Đếm công trình có tâm nằm trong vòng tròn | trung bình | 126–136 |
| ti_le_phu_cong_trinh_250m, _500m | 2 | như trên | | **Tổng diện tích nguyên của** các công trình có tâm trong vòng tròn, chia πr². Không cắt theo vòng tròn, không chặn ở 1. Lớn nhất ở phần CV là 0,389. | trung bình | 137 |
| ti_le_phu_cong_trinh_250m_dolech | 1 | như trên | | Độ lệch chuẩn giữa các điểm của đơn vị | độ lệch chuẩn | 161–162 |
| dt_cong_trinh_tv_500m | 1 | như trên | | Trung vị diện tích nền (m²) của các công trình có tâm trong 500 m. NaN nếu không có công trình nào. | trung bình (bỏ NaN) | 138 |
| ti_le_dat_dan_cu_500m | 1 | way landuse = residential. **Chỉ way, không có relation**; bỏ đa giác lỗi, không sửa. | Giao với vòng tròn 500 m (đa giác 64 cạnh) | Diện tích giao chia π·500², chặn trong [0; 1]. Các vùng cùng loại chồng nhau bị cộng hai lần trước khi chặn. Các loại khác nhau tính độc lập, nên tổng các loại có thể vượt 1. | trung bình | 141–153 |
| ti_le_dat_thuong_mai_500m | 1 | landuse ∈ {commercial, retail} | như trên | như trên | trung bình | 146 |
| ti_le_dat_cong_nghiep_500m | 1 | landuse = industrial | như trên | như trên | trung bình | 146 |
| ti_le_dat_xanh_500m | 1 | landuse ∈ {forest, farmland, grass, meadow, orchard, farmyard, recreation_ground, village_green}. Công viên không vào nhóm này (leisure = park không phải landuse). | như trên | như trên. Bằng 0 ở 30,19% tin phần CV. | trung bình | 147 |
| cap_duong | 1 | highway của các way cùng khóa tên với đơn vị. Đơn vị khớp theo số hiệu đường thì lấy các way chạm hình học đơn vị. | Phần way nằm trong viền phường nới 30 m, hoặc 300 m nếu giáp ranh | Thang thứ bậc 1–6: motorway/trunk = 6, primary = 5, secondary = 4, tertiary = 3, residential/unclassified/road = 2, còn lại = 1. Lấy cấp có tổng chiều dài lớn nhất. Đưa vào mô hình như **biến số**. **Tin chỉ biết phường nhận trung bình có trọng số nên có giá trị lẻ**, ví dụ 2,29 hoặc 3,40. | mức đơn vị | 164–181 |
| chieu_dai_don_vi_m | 1 | Hình học đơn vị (units_geom_p1) | | Chiều dài đoạn đường của đơn vị, m | mức đơn vị | 182 |
| so_diem | 1 | | | Số điểm lấy mẫu của đơn vị | mức đơn vị | 183 |
| dt_phuong_km2 | 1 | Đa giác 47 phường (Kontur 2023-06-28 gộp theo NQ 1251) | | Diện tích đa giác trên UTM, km² | theo phường của đơn vị | 204–206 |
| mat_do_dan_so | 1 | Cột `population` của Kontur Boundaries VN 2023-06-28. NaN được thay bằng 0. Tổng số dân của 56 phường cũ được cộng theo phường mới. **Code không ghi năm của số dân.** Không phường nào có số dân 0; tổng 1.122.893. | | Số dân / diện tích (km²) | theo phường | 204; build_wards.py:28, 51 |
| dac_trung_muc_phuong | 1 | | | 1 nếu tin không có hình học đơn vị | mức tin | 218 |

Phân loại theo nhóm của Phụ lục A: khoảng cách 15 cột, tiện ích 20, công trình 6, sử dụng đất 4, đường 5, phường 3; tổng 53. Nhóm đặt theo `p1_model_lib.osm_groups`.

## A2. 23 cột phổ + địa hình

**Ảnh tổng hợp:**

- **Chọn cảnh:** tìm cảnh Sentinel-2 L2A trong 03–09/2025 có mây < 30% và điểm ảnh trống < 85%. Mỗi ô lưới giữ 4 cảnh ít mây nhất; được 20 cảnh, chụp từ 02/03 đến 17/07/2025.
- **Lưới và lấy mẫu lại:** mọi kênh được chiếu lên lưới UTM 49N 10 m bằng GDAL WarpedVRT, nội suy **song tuyến**. Lớp phân loại cảnh (SCL) dùng điểm gần nhất.
- **Lọc điểm ảnh:** chỉ giữ SCL ∈ {4 thực vật, 5 không thực vật, 6 nước}. Bỏ 0 trống, 1 bão hòa, 2 vùng tối, 3 bóng mây, 7 chưa phân loại, 8–9 mây, 10 mây ti, 11 tuyết.
- **Ghép:** lấy trung vị theo từng điểm ảnh, từng kênh.
- **Năm kênh:** lam, lục, đỏ, cận hồng ngoại, swir16 (B11, 1,6 µm).
- Nguồn: step_s2_composite.py:16–18, 33–38, 42–44, 59–66, 80–85; tag cảnh trong file tif.

**Điểm ảnh hợp lệ và cửa sổ:**

- Điểm ảnh hợp lệ là điểm có kênh đỏ > 0, tức có ít nhất một lần quan sát sạch.
- Mọi trung bình theo ô là **trung bình có trọng số hợp lệ trong ô vuông** (uniform_filter). Cạnh ô = ⌊2r/10⌋ + 1 điểm ảnh: 31, 101 và 301 điểm ảnh, tức 310 m, 1,01 km và 3,01 km. Tên cột ghi nửa cạnh (150m, 500m, 1500m).
- Giá trị tại điểm lấy từ điểm ảnh 10 m chứa điểm (rowcol).
- Gộp điểm → đơn vị: trung bình. Đơn vị → phường: trung bình trọng số n_tin, không điền NaN.
- Nguồn: p1_sat_features.py:35–37, 43–46, 135–144.

| Cột | Số cột | Công thức trong code | Trả lời "Chờ đối chiếu" | Dòng (p1_sat_features.py) |
|---|---|---|---|---|
| s2_ndvi_150m/500m/1500m | 3 | nd(nir, red) = (nir − red)/(nir + red + 1e-6). Trả 0 khi nir + red ≤ 0. Lấy trung bình trong ô. | **Mặt nước:** không loại. Điểm SCL = 6 vẫn được giữ và vào trung bình. **Mây sót:** chỉ loại theo SCL lúc ghép ảnh, không xử lý thêm. | 41–42, 47, 52–54 |
| s2_ndbi_* | 3 | nd(swir, nir) | **Kênh:** swir16 = B11, 20 m. **Đổi về 10 m:** song tuyến khi chiếu lên lưới 10 m. | 47; composite 18, 43, 65 |
| s2_mndwi_* | 3 | nd(green, swir) | như NDBI | 47 |
| s2_do_sang_* | 3 | (đỏ + lục + lam)/3/10000 | Tính trên **giá trị phản xạ gốc chia 10.000**, không kéo giãn. Code không cộng hay trừ offset nào. | 48 |
| s2_ti_le_xay_dung_* | 3 | Tỉ lệ điểm ảnh có NDBI > −0,05 **và** NDVI < 0,3 **và** MNDWI < 0,2 | Ngưỡng: −0,05; 0,3; 0,2 | 49 |
| s2_ti_le_nuoc_* | 3 | Tỉ lệ điểm ảnh có MNDWI > 0,2 | Ngưỡng: 0,2 | 50 |
| s2_ndvi_dolech_500m | 1 | √max(E[NDVI²] − E[NDVI]², 0) trong ô 1,01 km, có trọng số hợp lệ | | 55–56 |
| do_cao_m | 1 | Điểm ảnh 10 m chứa điểm, trên DEM | **Cách lấy giá trị:** DEM GLO-30 (30 m) được nội suy song tuyến lên lưới 10 m, các ô DEM ghép bằng nanmax. Sau đó lấy điểm ảnh 10 m chứa điểm. Giá trị 0 (biển, ngoài ô) đổi thành NaN rồi thành 0. Ở phần CV, nhỏ nhất là 0,55 m, không tin nào bằng 0. | 57–58; composite 103–106 |
| do_cao_tb_500m | 1 | Trung bình DEM trong ô 1,01 km | **Trọng số là mặt nạ hợp lệ của Sentinel-2** (kênh đỏ > 0), không phải mặt nạ của DEM. | 59 |
| do_cao_so_voi_1500m | 1 | Trung bình ô 1,01 km trừ trung bình ô 3,01 km | | 60 |
| do_doc_tb_500m | 1 | √(sobel_x² + sobel_y²)/(8 × 10), lấy trung bình trong ô 1,01 km | **Đơn vị:** tỉ số cao/dài (m/m, tức tan của góc dốc). Không phải độ, không phải %; × 100 thì ra %. **Cách tính:** toán tử Sobel 3 × 3 trên lưới 10 m (biên dùng chế độ reflect); chia 8 để chuẩn hóa Sobel, chia 10 m để ra độ dốc. Ở phần CV, trung vị 0,037, lớn nhất 0,345. | 61–62 |

## Chỗ code khác Phụ lục A hoặc báo cáo

1. **"Khoảng cách tới điểm gần nhất của đối tượng dạng đường hay vùng"** chỉ đúng với biển, sông và mặt nước. Với trường, bệnh viện, chợ, bãi tắm và sân bay, code đo tới **một điểm**: tọa độ node, hoặc center Overpass (tâm khung bao) nếu đối tượng vẽ dạng vùng. Với mặt nước, code đo tới **viền** hồ, nên điểm nằm trong hồ không nhận 0.
2. **"Chợ" trong kc_cho_m và n_cho_sieu_thi** gồm cả cửa hàng tiện lợi: 409/518 đối tượng là shop = convenience, chỉ 54 là marketplace. **"Trường"** trong kc_truong_m chỉ có amenity = school, còn nhóm "giáo dục" thì gồm cả university, college, kindergarten. **"Ngân hàng"** gồm cả ATM (amenity = atm).
3. **Tổng số tiện ích** (n_poi_500m) đếm mọi đối tượng trong file, kể cả parking, fuel, ATM, nhà ga, bãi tắm; không chỉ 9 loại. **Cột thứ 20** của nhóm tiện ích là n_poi_500m_dolech (độ lệch chuẩn dọc đường).
4. **Không lọc trùng tiện ích.** Một đối tượng vẽ cả dạng node lẫn dạng way bị đếm hai lần. Một đối tượng có thể vào nhiều loại: shop = supermarket vào cả "chợ/siêu thị" lẫn "cửa hàng".
5. **Hai cột công trình còn lại** là dt_cong_trinh_tv_500m (trung vị diện tích nền) và ti_le_phu_cong_trinh_250m_dolech. Tỉ lệ phủ cộng **diện tích nguyên** của công trình có tâm trong vòng tròn, không cắt theo vòng tròn.
6. **Công trình, sử dụng đất và mặt nước chỉ tải `way`**, không tải relation, nên các vùng vẽ dạng multipolygon bị thiếu. Đa giác sử dụng đất bị lỗi thì bỏ, không sửa.
7. **Chiều dài đường chỉ tính đường có tên**, gồm mọi loại highway, kể cả service, motorway, construction. Đường không tên, gồm phần lớn kiệt, không được tính.
8. **cap_duong** là biến số có thứ bậc 1–6. Ở tin chỉ biết phường, nó là trung bình có trọng số nên nhận giá trị lẻ.
9. **Số dân** lấy từ cột population của Kontur Boundaries 2023-06-28. Code không ghi năm của số dân.
10. **Trọng số khi gộp lên phường** (n_tin) đếm trên cả 51.511 tin, gồm tập kiểm tra cuối. Chỉ dùng số tin, không dùng giá; cùng loại với việc khớp PCA trên mọi điểm.
11. **"Ô cạnh 300 m, 1 km, 3 km"** thực tế là 310 m, 1,01 km, 3,01 km. Đây là ô vuông, trung bình có trọng số theo điểm ảnh hợp lệ.
12. **Độ dốc là tỉ số m/m**, không phải độ hay %. Độ cao trung bình dùng mặt nạ hợp lệ của Sentinel-2.
13. **Kênh hồng ngoại sóng ngắn là B11 (swir16)**, đổi từ 20 m về 10 m bằng nội suy song tuyến. Các kênh 10 m cũng đi qua bước chiếu lại song tuyến lên lưới UTM 49N.
14. **Điểm ảnh mặt nước (SCL = 6) không bị loại** khỏi trung bình NDVI, NDBI và độ sáng.

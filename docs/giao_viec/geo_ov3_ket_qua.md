# Kết quả geo_ov3: tiện ích đầy đủ hơn ở cấp từng bất động sản (bộ thứ hai)

> Tab geo_ov viết 09/12/2026 theo [20261209_geo_ov3.md](20261209_geo_ov3.md), khai báo điểm 504. **Phân tích sau, chỉ CV phần phát triển (38.480 tin);** tập kiểm tra cuối geo_q được loại qua `r_lib.nap_dev`. Không đổi mô hình cuối, không ghi sổ chung, không commit. Nhật ký: [NHAT_KY_geo_ov.md](../geo/NHAT_KY_geo_ov.md).

## Tóm tắt
- **Điểm dừng 1 đạt:** E+ gốc 26,453%, lệch 0,000; dự đoán trùng OOF geo_q.
- **Số chính** (gộp cả bộ, fold seed 42): Δ(OSM ∪ Overture ≥ 0,5) − Δ(OSM) = **−0,338 [−0,701; +0,061] điểm %**. KTC chứa 0, nên theo luật đọc: **chưa quyết định**. Kết quả nằm trong khoảng ước đoán [−0,6; +0,2].
- Ba điểm đáng chú ý:
  - Ở fold seed 43, hiệu này là −0,397 [−0,772; −0,071], KTC không chứa 0.
  - Riêng TP. HCM cũ, KTC không chứa 0 ở cả hai seed: −0,678 [−1,208; −0,207] và −0,568 [−1,106; −0,218].
  - Cả 12 phép so (2 seed × 3 phạm vi × 2 ngưỡng độ tin) đều cho hiệu âm.
  - Thêm seed 44–46 (điểm 507, chỉ mô tả): số chính 5/5 seed âm, 4/5 KTC không chứa 0. Kết luận theo luật 504 không đổi.
- **Câu trả lời:** ở cấp từng bất động sản, tiện ích đầy đủ hơn **có dấu hiệu giảm sai số thêm, khoảng 0,2–0,7 điểm %**. Mức này nhỏ và chưa đạt luật đọc ở số chính (seed 42, gộp). Bằng chứng rõ nhất là TP. HCM cũ, nơi đây là phạm vi tách nhóm chứ không phải số chính. Khác với Đà Nẵng ở cấp đơn vị (geo_ov, D2), nơi gộp gần như không đổi gì.

## Lệnh (từ thư mục gốc, `C:\Users\ADMIN\miniconda3\python.exe`, `PYTHONIOENCODING=utf-8`)
| Bước | Lệnh | Ra |
|---|---|---|
| Dựng bản và chạy mô hình (chạy nền, 301 giây) | `Start-Process … src/geo/ov3_mo_hinh.py` | [ov3_chay_log.txt](../../results/geo/ov3_chay_log.txt); bản đặc trưng `data/interim/geo_ov/q_{goc,gop05,gop08}.parquet`; OOF [ov3_oof/](../../results/geo/ov3_oof/) |
| Tổng hợp, bootstrap, hình | `python src/geo/ov3_tong_hop.py` | [ov3_bang.csv](../../results/geo/ov3_bang.csv), [fig_geo_ov3_hieu.png](../../figures/fig_geo_ov3_hieu.png) |
| Tương quan hạng (để giải thích) | lệnh một dòng, kết quả ghi vào [ov3_tuong_quan_hang.txt](../../results/geo/ov3_tuong_quan_hang.txt) | |
| Độ ổn định, fold seed 44–46 (điểm 507; chạy nền, 458 giây) | `Start-Process … src/geo/ov3_mo_hinh.py 44,45,46`; `python src/geo/ov3_seed.py` | log [ov3_seed_stdout_log.txt](../../results/geo/ov3_seed_stdout_log.txt); bảng [ov3_bang_seed.csv](../../results/geo/ov3_bang_seed.csv) (5 seed × 3 phạm vi × 5 phép so) |

Script: [ov3_mo_hinh.py](../../src/geo/ov3_mo_hinh.py) (chép logic [sim1_simex.py](../../src/geo/sim1_simex.py), chỉ chạy E+; import `q_mo_hinh`, `q_osm`, `r_lib`, `ov_lib`) và [ov3_tong_hop.py](../../src/geo/ov3_tong_hop.py). Không sửa script nào của tab khác.

## Cách làm
- **Khung:** như geo_sim Việc 1. Mô hình (B, E+) gồm đặc điểm bất động sản, vùng, mức giá phường trong fold lồng, tọa độ, cột OSM và vi mô hẻm. LightGBM PARAMS_V4, `n_jobs=3`, GroupKFold 5 theo đơn vị, fold seed 42 và 43.
- **Cột tiện ích:** 22 cột tính tại tọa độ từng tin, như `q_osm_diem.osm_tai`. Tính lại từ `data/interim/geo_q/osm/poi.parquet` (96.480 điểm) thì khớp `q1_osm_E` với lệch 0. Các cột OSM khác và cột vi mô hẻm giữ nguyên.
- **Bốn bản so:**
  1. E+ bỏ 22 cột tiện ích.
  2. E+ với OSM (gốc).
  3. E+ với OSM ∪ Overture, độ tin ≥ 0,5.
  4. Bản phụ như bản 3 nhưng độ tin ≥ 0,8.
- **Cách gộp:** như D2 của geo_ov, dùng bảng [ov_bang_loai.csv](../../results/geo/ov_bang_loai.csv). Điểm Overture không có điểm OSM cùng nhóm trong 50 m thì được thêm vào, mang thẻ OSM tương ứng.
  - Vùng lấy Overture: khung bao các tin phát triển nới thêm 0,2° (lon 105,26–109,60; lat 9,80–21,69). Trong khung có 1.621.807 điểm Overture, 406.518 điểm thuộc 7 nhóm, không điểm nào có nguồn OSM.
  - Gộp ≥ 0,5 thêm **260.942** điểm (quán ăn/cà phê 180.883; trường 30.950; bệnh viện/phòng khám 21.060; siêu thị/cửa hàng tiện lợi 19.893; ngân hàng/ATM 5.626; công viên 1.892; chợ 638). Để so sánh, OSM có 42.129 điểm thuộc 7 nhóm.
  - Gộp ≥ 0,8 thêm 93.700 điểm.
  - Số tiện ích trong 500 m quanh mỗi tin (trung vị): OSM 1; gộp ≥ 0,5 là 5; gộp ≥ 0,8 là 2.
- **Bootstrap:** 1.000 lần theo đơn vị (`q_mo_hinh.Boot`, seed 42), so cặp; tách gộp / TP. HCM cũ / ngoài TP. HCM cũ.

## Bảng chính: Δ(gộp) − Δ(OSM) = MdAPE(gộp) − MdAPE(OSM), điểm %
| Phạm vi (số tin) | Ngưỡng | Fold 42 [KTC 95%] | Fold 43 [KTC 95%] | ΔPPE10 fold 42 [KTC] |
|---|---|---|---|---|
| **Gộp (38.480)** | **≥ 0,5** | **−0,338 [−0,701; +0,061]** | −0,397 [−0,772; −0,071] | +0,62 [+0,10; +1,14] |
| Gộp | ≥ 0,8 | −0,187 [−0,554; +0,124] | −0,267 [−0,609; +0,041] | +0,66 [+0,15; +1,13] |
| TP. HCM cũ (10.473) | ≥ 0,5 | −0,678 [−1,208; −0,207] | −0,568 [−1,106; −0,218] | +0,85 [−0,02; +1,75] |
| TP. HCM cũ | ≥ 0,8 | −0,222 [−0,775; +0,200] | −0,334 [−0,713; +0,125] | +0,23 [−0,57; +0,97] |
| Ngoài TP. HCM cũ (28.007) | ≥ 0,5 | −0,364 [−0,797; +0,140] | −0,236 [−0,680; +0,205] | +0,53 [−0,08; +1,11] |
| Ngoài TP. HCM cũ | ≥ 0,8 | −0,368 [−0,777; +0,049] | −0,134 [−0,550; +0,280] | +0,82 [+0,31; +1,40] |

MdAPE gộp, fold 42: OSM 26,453%; gộp ≥ 0,5 26,115%; ≥ 0,8 26,266%; bỏ cột tiện ích 26,678%. Fold 43: 26,238 / 25,841 / 25,971 / 26,626%.

## So với bản bỏ cột tiện ích (Δ = MdAPE(bản) − MdAPE(bỏ cột tiện ích), điểm %)
| Phạm vi | OSM, fold 42 / 43 | Gộp ≥ 0,5, fold 42 / 43 | Gộp ≥ 0,8, fold 42 / 43 |
|---|---|---|---|
| Gộp | −0,225 [−0,579; +0,138] / −0,388 [−0,735; −0,053] | −0,563 [−0,933; −0,150] / −0,785 [−1,164; −0,464] | −0,411 [−0,836; −0,074] / −0,655 [−1,057; −0,296] |
| TP. HCM cũ | +0,417 [−0,007; +0,737] / +0,281 [−0,169; +0,774] | −0,261 [−0,804; +0,151] / −0,287 [−0,839; +0,088] | +0,195 [−0,408; +0,601] / −0,054 [−0,497; +0,494] |
| Ngoài TP. HCM cũ | −0,394 [−0,880; +0,027] / −0,576 [−1,038; −0,125] | −0,758 [−1,304; −0,276] / −0,812 [−1,250; −0,343] | −0,762 [−1,339; −0,279] / −0,710 [−1,216; −0,216] |

Ở fold 42, cột tiện ích OSM chưa phân biệt được với 0 (−0,225, khớp geo_sim −0,23), nhưng cột tiện ích sau khi gộp thì phân biệt được ở cả hai seed.

![Cột tiện ích tại tọa độ từng bất động sản](../../figures/fig_geo_ov3_hieu.png)

Hình [fig_geo_ov3_hieu.png](../../figures/fig_geo_ov3_hieu.png): bên trái là mức giảm MdAPE so với bản bỏ cột tiện ích; bên phải là hiệu so với OSM (fold 42).

## Độ ổn định qua 5 lần chia fold (seed 42–46; điểm 507, chỉ mô tả, không đổi kết luận)
Cùng 4 bản và cùng khung; bootstrap 1.000 lần theo đơn vị cho từng lần chia. Mỗi ô ghi: số seed cho hiệu âm / số seed có KTC 95% không chứa 0 (giá trị trung bình 5 seed). Từng seed có trong [ov3_bang_seed.csv](../../results/geo/ov3_bang_seed.csv).

| Phép so | Gộp | TP. HCM cũ | Ngoài TP. HCM cũ |
|---|---|---|---|
| **Gộp ≥ 0,5 − OSM** | **5/5 seed âm, 4/5 KTC không chứa 0** (−0,40) | 5/5 seed âm, 3/5 KTC không chứa 0 (−0,53) | 5/5 seed âm, 1/5 KTC không chứa 0 (−0,34) |
| Gộp ≥ 0,8 − OSM | 5/5 seed âm, 2/5 KTC không chứa 0 (−0,33) | 4/5 seed âm, 0/5 KTC không chứa 0 (−0,22) | 5/5 seed âm, 2/5 KTC không chứa 0 (−0,37) |
| OSM − bỏ cột tiện ích | 5/5 seed âm, 2/5 KTC không chứa 0 (−0,25) | 1/5 seed âm, 0/5 KTC không chứa 0 (+0,25) | 5/5 seed âm, 2/5 KTC không chứa 0 (−0,40) |
| Gộp ≥ 0,5 − bỏ cột tiện ích | 5/5 seed âm, 5/5 KTC không chứa 0 (−0,66) | 5/5 seed âm, 0/5 KTC không chứa 0 (−0,28) | 5/5 seed âm, 4/5 KTC không chứa 0 (−0,75) |
| Gộp ≥ 0,8 − bỏ cột tiện ích | 5/5 seed âm, 5/5 KTC không chứa 0 (−0,58) | 2/5 seed âm, 0/5 KTC không chứa 0 (+0,04) | 5/5 seed âm, 4/5 KTC không chứa 0 (−0,77) |

Số chính theo từng seed (gộp, ≥ 0,5 − OSM): 42: −0,338 [−0,701; +0,061]; 43: −0,397 [−0,772; −0,071]; 44: −0,350 [−0,68; −0,03]; 45: −0,471 [−0,79; −0,12]; 46: −0,450 [−0,84; −0,17]. Không seed nào có KTC dương không chứa 0. **Kết luận theo luật 504 vẫn là kết luận ở fold 42 (KTC chứa 0); 5 seed chỉ mô tả độ ổn định.**

**TP. HCM cũ:** cột OSM so với bỏ cột tiện ích là +0,42 [−0,01; +0,74] (seed 43: +0,28), nên phần "gộp tốt hơn OSM" ở đây chủ yếu là gỡ lại chỗ OSM thưa làm hại. So thẳng với bỏ cột tiện ích, gộp ≥ 0,5 ở TP. HCM cũ có 5/5 seed âm nhưng 0/5 KTC không chứa 0 (trung bình −0,28).

## So với ước đoán (điểm 504)
Ước đoán [−0,6; +0,2]; thực tế −0,338 ở fold 42 và −0,397 ở fold 43, đều trúng. Riêng TP. HCM cũ (−0,678 / −0,568) nằm sát hoặc ngoài cận dưới, nhưng ước đoán được khai báo cho số gộp.

## Đọc theo luật (điểm 504, như điểm 500)
- **Số chính** (gộp, fold 42, ≥ 0,5): KTC chứa 0 → **độ đầy đủ ở mức hiện có không quyết định mức giảm**.
- Ghi kèm để điều phối cân nhắc:
  - Fold 43 cho KTC âm không chứa 0.
  - TP. HCM cũ âm không chứa 0 ở cả hai seed, nhưng đây là một trong ba phạm vi tách và chưa hiệu chỉnh cho nhiều phép so.
  - Cả 12/12 hiệu đều âm.
- Thước đo phụ PPE10 (tỉ lệ tin sai số dưới 10%) tăng 0,6–0,7 điểm % ở phạm vi gộp, KTC không chứa 0 ở fold 42.

## Nhận xét
1. **Ở cấp từng bất động sản, gộp làm đổi thứ hạng nhiều hơn so với ở cấp đơn vị Đà Nẵng.** Tương quan hạng giữa cột OSM và cột gộp ≥ 0,5 là 0,70–0,93 (ở Đà Nẵng cấp đơn vị là 0,86–0,97). Tỉ lệ tin không có tiện ích nào trong 500 m giảm từ 44,5% xuống 26,4% ([ov3_tuong_quan_hang.txt](../../results/geo/ov3_tuong_quan_hang.txt)). Khi OSM để trống gần một nửa số tin, cột đếm OSM không phân biệt được các tin đó với nhau. Gộp thêm điểm lấp được phần này, nên có chỗ để giảm sai số. Điều này khớp lập luận khi khai báo: khoảng cách và mật độ ở cấp từng nhà nhạy với độ đầy đủ hơn.
2. **TP. HCM cũ là nơi rõ nhất:** chỉ dùng OSM thì cột tiện ích có xu hướng làm hại (+0,42 ở fold 42, KTC sát 0); sau khi gộp thì giúp (so với OSM −0,68). Một cách giải thích khả dĩ: ở nội thành dày đặc, OSM thiếu không đều giữa các khu, nên cột tiện ích OSM phản ánh "khu nào được vẽ kỹ" hơn là tiện ích thật. Đây chỉ là giải thích, chưa kiểm.
3. **Ngưỡng ≥ 0,8 yếu hơn ≥ 0,5** ở phạm vi gộp và TP. HCM cũ. Ngược với D2 ở Đà Nẵng, nơi ≥ 0,8 là bộ an toàn nhất. Ở đây số lượng điểm có vẻ quan trọng hơn độ sạch của từng điểm. Tuy nhiên các KTC chồng lên nhau, nên không kết luận ngưỡng nào tốt hơn.

## Đã điều phối chốt (điểm 507)
- Đã chạy thêm fold seed 44–46, chỉ để mô tả độ ổn định; kết luận theo luật 504 (fold 42) không đổi.
- Khung lấy Overture (khung bao tin nới 0,2°) được chấp nhận.
- Phép thử của tab này để điều phối ghi vào sổ chung: geo_ov3, gồm 4 bản × 5 seed chia fold (42–46).

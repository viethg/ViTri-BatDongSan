# Kết quả geo_g: kiểm G1 trên bộ lớn — tọa độ + OSM cấp đơn vị cho nhà đất TP. HCM, Hà Nội (phần CV, phân tích sau) — tab 3, 06/12/2026

Giao việc: [20261206_geo_g.md](20261206_geo_g.md). Ước đoán: `decision_log.md` điểm 451. Nhật ký: [NHAT_KY_geo_g.md](../geo/NHAT_KY_geo_g.md).
Số mô hình OOF mới: 66, gồm 50 mô hình fold seed 42 (25 mỗi thành phố) và 16 mô hình đuôi (fold seed 43, 44). Tab này **không** ghi `decision_log.md`, `CHI_MUC_PHEP_THU.md`, `results_summary.md`.
Chạy đêm 02:15–03:36, runner [g0_chay.py](../../src/geo/g0_chay.py). Không bước nào lỗi ở lần chạy cuối. Không tải gì mới, không commit.

## Điều phối cần biết trước
1. **Luật đọc điểm 451 đạt ở cả hai thành phố, cả 3 lần chia fold.**
   - Hiệu (K5 − K1)@2% − (K5 − K1)@100% dương, KTC không chứa 0 ở 6/6 cặp (thành phố × seed).
   - Vậy G1 dạng sửa được nói chung, ở 4/4 bộ dữ liệu.
2. **Ước đoán sai ở S2:** K3 − K1 (OSM so với mức giá khu vực khi gặp phường chưa thấy) thấp hơn nhiều so với ước đoán +0,10 đến +0,40.
   - TP. HCM: +0,036.
   - Hà Nội: +0,014, KTC chứa 0.
3. **Ranh giới phường Hà Nội: Kontur 2023 thiếu gần nửa số phường cũ** (cả quận Cầu Giấy).
   - Đã bổ sung từ quan hệ OSM `admin_level=8` (`boundary=historic`) trong cùng pbf, rồi đến node `place` cùng tên.
   - Còn 1,4% tin không có ranh giới, dồn ở huyện ngoại thành. Riêng Quốc Oai: 96% tin không có ranh giới.
4. **Hai sửa khi chạy:**
   - Lỗi chỉ số đường OSM: phát hiện lúc chạy thử, sửa trước bộ đủ.
   - Hai lỗi nhỏ ở bộ đủ (bước kiểm 30 đơn vị, phường không ranh giới).
   - Runner 32004 bị dừng tay ở ô mô hình đầu. Canh gác khởi động lại thành PID 22236. Ô đã ghi trước đó còn nguyên vẹn vì ghi nguyên tử.
5. **Kiểm tương đương:** L0, K1 ở S1 100% của TP. HCM trùng OOF geo_d đến từng số (lệch dự báo lớn nhất 0). Nên dùng chung được với geo_d, dù đổi `n_jobs` 4 → 2.

## G1. Gắn tọa độ đơn vị

**Cách làm:** chép logic [p1_location.py](../../src/w2/p1_location.py) sang [g1_toa_do.py](../../src/geo/g1_toa_do.py), không sửa file cũ.
- Khớp tên đường theo `norm_key`, chỉ khớp đúng. Không khớp tên thì khớp mã ref (QL, ĐT; thêm "TL…" → "DT…").
- Lấy đoạn đường trong phường nới 30 m. Không có thì xét giáp ranh < 300 m.
- Gộp đường hai chiều. Đường tên dạng số có cụm đoạn cách nhau > 500 m thì đưa về mức phường.
- Lấy điểm cách nhau 250 m. Tọa độ đơn vị là trung bình các điểm.
- Không khớp → tâm phường: trung bình tọa độ các đơn vị trong phường, trọng số là số tin.
- Chỉ dùng tin phần CV, kể cả khi tính trọng số. Trích pbf bằng pyosmium, đọc dòng chảy theo khung bao, một lượt mất 166 s ([g1_trich_pbf.py](../../src/geo/g1_trich_pbf.py)).

| | TP. HCM | Hà Nội |
|---|---|---|
| Tin phần CV / đơn vị | 256.354 / 6.740 | 227.281 / 4.953 |
| Ranh giới phường: Kontur / OSM cũ / node địa danh / không có (% tin) | 99,9 / 0 / 0 / 0,1 | 78,6 / 19,5 / 0,5 / 1,4 |
| **`muc_toa_do = duong`: % tin (% đơn vị)** | **91,1 (52,0)** | **84,2 (42,2)** |
| `tam_phuong`: % tin (% đơn vị) | 8,9 (47,7) | 14,4 (53,5) |
| `khong`: % tin (% đơn vị) | 0,1 (0,3) | 1,4 (4,3) |
| % tin mức đường theo quận: thấp nhất / trung vị | 74,2 (Hóc Môn) / 92,8 | 1,6 (Quốc Oai) / 53,4 |

- Đơn vị nhiều tin dễ khớp hơn, nên tỉ lệ theo tin cao hơn hẳn tỉ lệ theo đơn vị.
- TP. HCM: 14/22 quận đạt ≥ 90% tin. Các quận dưới 80% là Hóc Môn, Bình Chánh, Củ Chi, Bình Tân, Thủ Đức.
- Hà Nội: nội thành đạt 94–95% (Bắc Từ Liêm, Hai Bà Trưng, Ba Đình). Các huyện Quốc Oai, Ứng Hòa, Thanh Oai, Mỹ Đức dưới 20%.
- Bảng theo quận: [g1_phu_hcm.csv](../../results/geo/g1_phu_hcm.csv), [g1_phu_hn.csv](../../results/geo/g1_phu_hn.csv).

**Kiểm 30 đơn vị ngẫu nhiên mỗi thành phố** (seed 42; bảng ở [g1_kiem_30_hcm.csv](../../results/geo/g1_kiem_30_hcm.csv), [g1_kiem_30_hn.csv](../../results/geo/g1_kiem_30_hn.csv)). Tôi đọc tay cả 60 dòng, kèm luật tự động:
- **Sai phường: 0/60.** Mọi điểm nằm trong phường (nới 300 m).
- **Sai đường: 0/30 ở TP. HCM; Hà Nội 0 chắc chắn sai, 1 chưa chắc** (tên "179" ở Gia Lâm khớp theo ref với ĐT179, đoạn mang tên Ỷ Lan).
- Luật tự động đánh "sai" 2 dòng TP. HCM và 3 dòng Hà Nội. Đọc tay thì không dòng nào sai:
  - 3 dòng là khớp theo ref, tên OSM khác tên trong tin: Tỉnh lộ 312 → "Đường tỉnh 312", Quốc lộ 21A, 179.
  - 2 dòng là đường dài 0,9–1 km. Điểm trung bình rơi cách đường 60 m, sát một hẻm cùng tên.
- Lưu ý: điểm đại diện (trung bình) của đường dài, cong có thể lệch khỏi đường. Lớn nhất thấy được 314 m ("Hữu Hòa", dài 3,1 km). Đà Nẵng cũng tính như vậy.

**Cột OSM** ([g1_osm.py](../../src/geo/g1_osm.py)): cùng định nghĩa [p1_osm_features.py](../../src/w2/p1_osm_features.py).
- TP. HCM đủ 53 cột. Hà Nội 51 cột: **bỏ `kc_bien_m`, `kc_bien_m_min`** vì không có bờ biển trong khung.
- Mốc trung tâm là tâm thành phố của [c1a_vi_tri.py](../../src/w5/c1a_vi_tri.py), thay cho Cầu Rồng.
- Sân bay:
  - TP. HCM: Tân Sơn Nhất (node IATA SGN).
  - Hà Nội: Nội Bài trong pbf là quan hệ nên không vào lớp POI → dùng điểm mốc cố định (21,2212; 105,8042).
- `mat_do_dan_so` thiếu ở các phường lấy ranh giới từ OSM cũ, vì không có dân số.
- Tin `khong`: tọa độ và OSM để trống (LightGBM tự xử lý giá trị thiếu).

## G2. Thang bậc + độ thưa

Bậc:
- L0 = h2 bỏ `co_gan_bien`.
- K1 = L0 + mức giá khu vực.
- K2 = L0 + tọa độ đơn vị.
- K3 = L0 + OSM.
- K5 = K1 + tọa độ + OSM + `co_gan_bien`.

LightGBM `PARAMS_V4`, `n_jobs` 2. Kịch bản:
- S1 = `fold_don_vi_s42`.
- S3: giữ 25/10/2% nhóm đơn vị, mặt nạ như geo_d.
- S2 = `fold_phuong`. Mức giá khu vực ở S2 tính với fold trong theo phường, như `hcm_mo_hinh.py`.

KTC 95% bootstrap 1.000 lần, seed 42: theo nhóm đơn vị ở S1/S3, theo phường ở S2.

**Cả tập (fold seed 42):**

| Bộ | Kịch bản | Tin học mỗi fold | R² L0 / K1 / K2 / K3 / K5 | ΔR² K5 − K1 [KTC] | ΔMdAPE K5 − K1, điểm % [KTC] | ΔR² K3 − K1 [KTC] |
|---|---|---|---|---|---|---|
| TP. HCM | S1 100% | 204.584–205.256 | 0,559 / 0,777 / 0,775 / 0,780 / 0,783 | **+0,0062** [+0,0036; +0,0091] | −0,28 [−0,43; −0,14] | +0,0035 [−0,0003; +0,0075] |
| | S3 25% | 43.492–48.769 | 0,542 / 0,737 / 0,754 / 0,760 / 0,757 | +0,0198 [+0,0061; +0,0347] | −0,40 [−0,67; −0,14] | +0,0225 [+0,0081; +0,0380] |
| | S3 10% | 18.200–20.623 | 0,519 / 0,719 / 0,721 / 0,731 / 0,744 | +0,0244 [+0,0164; +0,0322] | −0,52 [−0,99; −0,07] | +0,0123 [−0,0001; +0,0239] |
| | S3 2% | 3.197–4.160 | 0,440 / 0,599 / 0,625 / 0,629 / 0,644 | **+0,0449** [+0,0222; +0,0680] | −0,67 [−1,30; +0,03] | +0,0297 [+0,0015; +0,0568] |
| | S2 | 205.075–205.095 | 0,549 / 0,728 / 0,754 / 0,764 / 0,773 | +0,0448 [+0,0302; +0,0621] | −1,36 [−1,95; −0,88] | **+0,0357** [+0,0194; +0,0547] |
| Hà Nội | S1 100% | 180.305–182.247 | 0,547 / 0,746 / 0,757 / 0,757 / 0,761 | **+0,0156** [+0,0079; +0,0256] | −0,76 [−1,19; −0,41] | +0,0118 [+0,0019; +0,0246] |
| | S3 25% | 40.635–46.474 | 0,528 / 0,712 / 0,738 / 0,735 / 0,737 | +0,0247 [+0,0167; +0,0341] | −1,08 [−1,63; −0,62] | +0,0224 [+0,0125; +0,0343] |
| | S3 10% | 13.499–19.176 | 0,507 / 0,681 / 0,711 / 0,703 / 0,710 | +0,0291 [+0,0113; +0,0433] | −1,41 [−1,89; −0,91] | +0,0224 [+0,0045; +0,0370] |
| | S3 2% | 2.518–3.782 | 0,425 / 0,401 / 0,538 / 0,575 / 0,577 | **+0,1769** [+0,1319; +0,2228] | −2,73 [−3,75; −1,72] | +0,1740 [+0,1202; +0,2219] |
| | S2 | 181.824–181.825 | 0,545 / 0,721 / 0,737 / 0,734 / 0,746 | +0,0252 [+0,0082; +0,0416] | −1,48 [−2,06; −0,95] | **+0,0138** [−0,0127; +0,0337] |

Tin kiểm tra ở phường không còn tin học, theo mức 100 / 25 / 10 / 2%:
- TP. HCM: 5.604 / 23.548 / 61.469 / 156.929.
- Hà Nội: 15.772 / 48.677 / 87.446 / 171.203.

Ở S2 thì toàn bộ tin kiểm tra đều thuộc phường chưa thấy.

**Riêng tin `muc_toa_do = duong`** (TP. HCM 233.496 tin, Hà Nội 191.284 tin), ΔR² K5 − K1:

| | 100% | 25% | 10% | 2% | S2 |
|---|---|---|---|---|---|
| TP. HCM | +0,0067 [+0,0037; +0,0100] | +0,0216 | +0,0259 | +0,0492 [+0,0232; +0,0753] | +0,0457 (K3 − K1 +0,0369 [+0,0195; +0,0577]) |
| Hà Nội | +0,0257 [+0,0131; +0,0428] | +0,0352 | +0,0533 | +0,1882 [+0,1347; +0,2501] | +0,0475 (K3 − K1 **+0,0401** [+0,0219; +0,0604]) |

Ở Hà Nội, khi chỉ xét tin có tọa độ mức đường, mức tăng ở 100% gấp 1,6 lần cả tập, và K3 − K1 ở S2 có KTC không chứa 0. Tức là phần tin lùi về tâm phường hoặc không có tọa độ kéo mức tăng xuống.

**Phép chính: (K5 − K1)@2% − (K5 − K1)@100%**. Cùng trọng số bootstrap theo nhóm đơn vị, ghép cặp theo tin, cả tập ([g2_phep_chinh.csv](../../results/geo/g2_phep_chinh.csv)):

| Bộ | Fold seed | K5 − K1 ở 100% / 2% | **Hiệu ΔR² [KTC]** | Hiệu ΔMdAPE, điểm % [KTC] |
|---|---|---|---|---|
| TP. HCM | 42 | +0,0062 / +0,0449 | **+0,039** [+0,016; +0,061] | −0,39 [−0,99; +0,32] |
| | 43 | +0,0056 / +0,0999 | **+0,094** [+0,064; +0,126] | −1,94 [−2,96; −1,01] |
| | 44 | +0,0082 / +0,0384 | **+0,030** [+0,012; +0,050] | −0,92 [−1,59; −0,19] |
| Hà Nội | 42 | +0,0156 / +0,1769 | **+0,161** [+0,113; +0,208] | −1,97 [−3,18; −0,72] |
| | 43 | +0,0178 / +0,1749 | **+0,157** [+0,109; +0,199] | −4,45 [−5,80; −3,12] |
| | 44 | +0,0168 / +0,1154 | **+0,099** [+0,051; +0,139] | −1,77 [−3,01; −0,64] |

- Theo ΔR²: 6/6 cặp có KTC trên 0.
- Theo MdAPE: 5/6 cặp có KTC dưới 0. Ngoại lệ là TP. HCM seed 42, KTC chứa 0.
- Bản riêng tin `duong` cùng chiều ở cả 6 cặp.

**Hình:** [fig_geo_g_thua_bon_bo.png](../../figures/fig_geo_g_thua_bon_bo.png). Vẽ ΔR² K5 − K1 theo mức thưa của 4 bộ: Đà Nẵng và TP. HCM Kaggle đọc từ [d1_thua_ba_tp.csv](../../results/geo/d1_thua_ba_tp.csv), hai bộ HF lấy từ phép này. Bảng đủ (cả MdAPE từng bậc, mọi cặp bậc, KTC): [g2_bang.csv](../../results/geo/g2_bang.csv).

## Ba nhận xét
1. **G1 (dạng sửa) đứng ở cả 4 bộ dữ liệu.** Khi đơn vị và phường mất lịch sử giá, tọa độ + OSM thêm nhiều hơn hẳn so với lúc đủ dữ liệu.
   - TP. HCM: +0,006 → +0,045 R².
   - Hà Nội: +0,016 → +0,177 R², MdAPE −2,7 điểm %.
   - Hiệu dương, KTC không chứa 0 ở cả 3 lần chia fold.
   - Ở Hà Nội mức 2%, mức giá khu vực còn làm kém đi (K1 − L0 = −0,024, giống geo_d). Trong khi đó OSM một mình giữ được +0,150 R² so với L0.
2. **Độ lớn phụ thuộc thành phố, không chỉ phụ thuộc độ thưa.**
   - Ở 2%, TP. HCM (+0,045) thấp hơn hẳn Hà Nội (+0,177), Đà Nẵng (+0,201) và bộ Kaggle (+0,152).
   - Ở 2%, R² K1 của TP. HCM vẫn còn 0,599 (Hà Nội 0,401). Mức giá cấp quận, phường còn lại ở TP. HCM giữ được nhiều thông tin hơn, nên phần dành cho dạng không gian nhỏ hơn.
   - Hiệu ở TP. HCM dao động mạnh theo seed (+0,030 đến +0,094): 2% chỉ còn ~130 nhóm đơn vị học, phụ thuộc nhóm nào được giữ.
3. **Ở S2, OSM không thay được mức giá khu vực như ước đoán.**
   - K3 − K1: TP. HCM +0,036; Hà Nội +0,014 (KTC chứa 0).
   - Cách đọc: ở S2, K1 vẫn có mức giá cấp quận. OSM ở đây là tọa độ đơn vị khớp tên, thô hơn tọa độ từng tin, và có 9–16% tin chỉ ở tâm phường.
   - Ở Hà Nội, riêng tin có tọa độ mức đường đạt +0,040 (KTC không chứa 0). Một phần khoảng cách giữa ước đoán và kết quả là do độ phủ tọa độ, không phải do OSM vô ích.
   - ΔMdAPE K5 − K1 ở S2 vẫn rõ (−1,4 đến −1,5 điểm %).

## So với ước đoán (điểm 451)
| Ước đoán | Kết quả |
|---|---|
| % tin tọa độ mức đường 50–85% mỗi thành phố | TP. HCM 91,1% (**cao hơn khoảng**); Hà Nội 84,2% (trong khoảng). Theo đơn vị: 52,0% và 42,2% |
| K5 − K1 ở 100%: +0,005 đến +0,04, KTC không chứa 0 | **Đúng.** TP. HCM +0,0062 [+0,0036; +0,0091]; Hà Nội +0,0156 [+0,0079; +0,0256]. Nhỏ hơn Đà Nẵng (+0,046) như lý do đã nêu |
| K5 − K1 ở 2%: +0,04 đến +0,20, lớn hơn ở 100%, KTC hiệu không chứa 0 ở cả hai thành phố | **Đúng.** TP. HCM +0,045 (sát cận dưới), Hà Nội +0,177. Hiệu > 0 có KTC ở 6/6 cặp thành phố × seed |
| S2 K3 − K1: +0,10 đến +0,40 (đúng dấu, độ lớn tin thấp) | **Sai về độ lớn.** TP. HCM +0,036; Hà Nội +0,014 (KTC chứa 0). Đúng dấu |
| Luật đọc | **Rơi vào nhánh "G1 được nói chung"**: hiệu (2% − 100%) > 0, KTC không chứa 0 ở cả TP. HCM và Hà Nội |

## Giới hạn
- Chỉ phân tích sau, trên phần CV. Mặt nạ độ thưa dùng một hoán vị (seed 42). Đuôi chỉ chạy lại K1, K5 ở 100% và 2%.
- Tọa độ ở cấp đơn vị (tên đường × phường), không phải từng tin. Đơn vị dài có một điểm đại diện, có thể lệch khỏi đường đến vài trăm mét.
- Ranh giới phường cũ của Hà Nội lấy từ ba nguồn có độ tin khác nhau:
  - Quan hệ OSM `historic` (19,5% tin) chưa được đối chiếu riêng. Trong mẫu kiểm có 6 đơn vị thuộc nguồn này, không thấy sai.
  - Vòng tròn quanh node địa danh (0,5% tin) là xấp xỉ.
- Huyện ngoại thành Hà Nội gần như không có tọa độ mức đường.
- OSM ở hai thành phố có mật độ rất khác nhau: công trình có 117.549 (TP. HCM) so với 246.663 (Hà Nội). So sánh độ lớn giữa các thành phố nên dè dặt.
- Kiểm 30 đơn vị là đọc bảng (tên đường OSM gần nhất, khoảng cách, phường), không xem bản đồ.

## File
- Script:
  - [g_lib.py](../../src/geo/g_lib.py), [g0_chay.py](../../src/geo/g0_chay.py): runner
  - [g1_trich_pbf.py](../../src/geo/g1_trich_pbf.py), [g1_toa_do.py](../../src/geo/g1_toa_do.py), [g1_osm.py](../../src/geo/g1_osm.py), [g1_kiem.py](../../src/geo/g1_kiem.py)
  - [g2_mo_hinh.py](../../src/geo/g2_mo_hinh.py), [g2_tong_hop.py](../../src/geo/g2_tong_hop.py)
- Dữ liệu trung gian: [geo_g/](../../data/interim/geo_g/): lớp OSM, đơn vị, điểm, phường, `{tp}_tin_xy`, `{tp}_tin_osm`.
- Kết quả:
  - [g2_bang.csv](../../results/geo/g2_bang.csv), [g2_phep_chinh.csv](../../results/geo/g2_phep_chinh.csv)
  - [g1_phu_hcm.csv](../../results/geo/g1_phu_hcm.csv), [g1_phu_hn.csv](../../results/geo/g1_phu_hn.csv), `g1_kiem_30_{tp}.csv`
  - OOF ở `results/geo/g_oof/`; nhật ký [g_log.txt](../../results/geo/g_log.txt); trạng thái [g_trang_thai.json](../../results/geo/g_trang_thai.json)
- Hình: [fig_geo_g_thua_bon_bo.png](../../figures/fig_geo_g_thua_bon_bo.png).
- Chạy thử (không dùng cho kết quả): `results/geo/g_thu/`, `data/interim/geo_g/*_thu.parquet`.

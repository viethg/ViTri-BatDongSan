# Kết quả geo_sim — tiện ích OSM đúng đến đâu, kiểm lại đa giác (tab code, 09/12/2026, 12:17–12:35)

Giao việc: [20261209_geo_sim.md](20261209_geo_sim.md) (theo mục "Bổ sung của điều phối"). Khai báo, ước đoán, luật đọc: `decision_log.md` điểm 496 (điều phối ghi; tab code không đổi luật). Nhật ký: [NHAT_KY_geo_sim.md](../geo/NHAT_KY_geo_sim.md).
Mọi số là **phân tích sau**, chỉ xác thực chéo trên phần phát triển. Không mở tập kiểm tra cuối nào, không đổi mô hình cuối, không commit, không sửa slide. Việc 4 (Overture) chưa làm.

**Tóm tắt.**
- **Câu 1 (OSM):** khi mô hình đã có tọa độ từng BĐS, tiện ích OSM chỉ góp thêm khoảng 0,2–0,4 điểm % MdAPE. Xóa bớt tới 40% điểm tiện ích, kiểu ngẫu nhiên hay xóa nhiều hơn ở nơi OSM thưa, mức này không đổi (KTC chứa 0). Không có dấu hiệu OSM đầy đủ hơn sẽ giảm thêm sai số, cũng không có dấu hiệu phần cải thiện đến từ nhiễu.
- **Câu 2 (đa giác):** chia fold theo ô 2 km, nhóm D vẫn giảm −0,55 điểm % [−0,88; −0,25], giữ khoảng 77% mức −0,71 cũ. Theo luật 496: lợi ích nhỏ nhưng có thật; tập kiểm tra cuối 5.927 tin quá nhỏ để thấy.

## 0. Sự cố đầu phiên (đã sửa)
Trước khi nhận tin điều chỉnh vai, tôi đã tự ghi một điểm 496 thứ hai vào `decision_log.md` và một dòng `geo_sim` vào `results/CHI_MUC_PHEP_THU.md`. Tôi đã gỡ cả hai, chỉ phần do tôi thêm. Điểm 496 của điều phối giữ nguyên: `grep -c "^496\." decision_log.md` = 1, và `git diff` của CHI_MUC không còn dòng nào. Điều phối nên kiểm lại `git diff decision_log.md`: chỉ còn 17 dòng của điểm 496.

## 1. Lệnh đã chạy, file đã tạo
Chạy từ thư mục gốc, `C:\Users\ADMIN\miniconda3\python.exe`, `PYTHONIOENCODING=utf-8`.

| Lệnh | Thời gian | Ra |
|---|---|---|
| `python src/geo/sim1_simex.py` (nền) | 420 s | `results/geo/sim1_oof/*.npy` (40 OOF), `sim1_trong_so_lech.parquet`, `sim1_log.txt`, `sim1_chay.out` |
| `python src/geo/sim1_tong_hop.py` | ~2 phút | `results/geo/sim1_bang.csv`, `sim1_cap.csv`, `sim1_phu.csv`, [fig_geo_sim1_simex.png](../../figures/fig_geo_sim1_simex.png) |
| `python src/geo/sim2_mo_ta.py` | 77 s | `results/geo/sim2_bang.csv`, `sim2_mau_regex.csv`, `sim2_log.txt` |
| `python src/geo/sim3_o_2km.py` | 124 s | `results/geo/sim3_bang.csv`, `sim3_oof/*.npy`, `sim3_log.txt` |

Script: [sim1_simex.py](../../src/geo/sim1_simex.py), [sim1_tong_hop.py](../../src/geo/sim1_tong_hop.py), [sim2_mo_ta.py](../../src/geo/sim2_mo_ta.py), [sim3_o_2km.py](../../src/geo/sim3_o_2km.py).
Số phép thử: 4 (V1 xóa ngẫu nhiên, V1 xóa lệch, V2, V3). V1 lặp ở fold seed 43, chỉ với p = 0 và 40%.

## 2. Việc 1 — SIMEX cho tiện ích OSM (bộ thứ hai, 38.480 tin)
**Cách làm.**
- Khung geo_q: họ B + vùng, LightGBM `PARAMS_V4`, GroupKFold 5 theo đơn vị, mức giá phường trong fold lồng.
- Chỉ xóa điểm tiện ích trong `poi.parquet` (96.480 điểm). Giữ 10 sân bay có mã IATA.
- **Cột đổi theo p (22):** 18 cột đếm theo 9 nhóm × 500/1000 m, `n_poi_500m`, `kc_truong_m`, `kc_benh_vien_m`, `kc_cho_m`.
- **Cột giữ nguyên:** `x`, `y_utm`, `kc_song_m`, `kc_mat_nuoc_m`, `kc_trung_tam_m`, `kc_san_bay_m`, `dai_duong_250m_km`, `dai_duong_500m_km`, cùng 4 cột vi mô hẻm. Mạng đường không bị xóa.
- **Xóa lệch** (giao việc chỉ gợi ý; tôi chốt trước khi chạy):
  - chỉ số vẽ thưa của mỗi tin = log[(n_poi_500m + 1)/(số khối Open Buildings trong 120 m + 1)];
  - mỗi điểm tiện ích lấy trung vị chỉ số của các tin trong 1 km;
  - xác suất xóa = p·w, với w = 2·(1 − hạng phân vị): nơi thưa nhất w ≈ 2, nơi dày nhất w ≈ 0;
  - 24.498 điểm không có tin trong 1 km được gán w = 1.
- Mỗi (kiểu, p) xóa 3 lần (seed 42, 43, 44), lấy trung bình MdAPE. Bootstrap 1.000 lần theo đơn vị, dùng cùng trọng số cho mọi mô hình.

**Điểm dừng 1: đạt.** p = 0 cho (B,E+) 26,453% (geo_q 26,45%). Dự đoán trùng từng tin với `q1_oof.parquet`.

**Bảng 1. Δ_OSM(p) = MdAPE(E+ xóa p) − MdAPE(E+ bỏ hết 22 cột tiện ích), điểm %, gộp** (`sim1_bang.csv`). Mốc bỏ hết tiện ích: 26,678% (fold 42), 26,626% (fold 43).

| Fold seed | Kiểu xóa | p = 0 | 10% | 20% | 40% |
|---|---|---|---|---|---|
| 42 | ngẫu nhiên | −0,23 [−0,58; +0,14] | −0,20 [−0,53; +0,10] | −0,17 [−0,50; +0,14] | −0,23 [−0,52; +0,08] |
| 42 | lệch | −0,23 [−0,58; +0,14] | −0,18 [−0,51; +0,13] | −0,28 [−0,57; −0,02] | −0,16 [−0,43; +0,09] |
| 43 | ngẫu nhiên | −0,39 [−0,74; −0,05] | | | −0,46 [−0,79; −0,17] |
| 43 | lệch | −0,39 [−0,74; −0,05] | | | −0,45 [−0,73; −0,19] |

**Bảng 2. So cặp (số chính theo luật 496), gộp** (`sim1_cap.csv`)

| So sánh | Fold 42 | Fold 43 |
|---|---|---|
| Δ_OSM(40%) − Δ_OSM(0), ngẫu nhiên | −0,00 [−0,22; +0,20] | −0,07 [−0,31; +0,15] |
| Δ_OSM(40%) − Δ_OSM(0), lệch | +0,07 [−0,21; +0,30] | −0,06 [−0,34; +0,20] |
| Độ dốc theo mỗi 10% xóa, ngẫu nhiên | −0,00 [−0,06; +0,05] | |
| Độ dốc theo mỗi 10% xóa, lệch | +0,01 [−0,05; +0,07] | |
| Lệch − ngẫu nhiên, p = 10% / 20% / 40% | +0,02 / −0,11 / +0,07 (cả ba KTC chứa 0) | p = 40%: +0,01 [−0,21; +0,24] |

- **Ngoại suy về p = −50%** (OSM nhiều gấp 1,5 lần; chỉ minh họa). Bậc 1: −0,20 [−0,72; +0,32] (ngẫu nhiên), −0,29 [−0,87; +0,32] (lệch). Bậc 2 dao động rất rộng ([−2,6; +1,3]), không đọc được.
- **Theo vùng (fold 42, mô tả).**
  - TP. HCM cũ, xóa ngẫu nhiên: Δ(40%) − Δ(0) = −0,33 [−0,67; +0,06]. Dấu ngược với chiều "OSM tệ đi thì mất lợi ích", KTC chứa 0.
  - Ngoài TP. HCM cũ: +0,03 [−0,21; +0,30].

**Bảng 3. Số phụ: E+ − U ở từng p, cả hai dùng OSM đã xóa (lẫn phần của tọa độ), gộp, fold 42** (`sim1_phu.csv`)

| Kiểu | p | E+ − U (cùng p) | Mức giảm so với U gốc | Phần còn giữ của 4,18 |
|---|---|---|---|---|
| — | 0 | −4,18 [−4,89; −3,54] | 4,18 | 100% |
| ngẫu nhiên | 40% | −3,94 [−4,55; −3,34] | 4,18 | 100% [95; 106] |
| lệch | 40% | −3,69 [−4,26; −3,12] | 4,11 | 98% [93; 105] |

- Ở 10% và 20%, phần còn giữ nằm trong 98–101%.
- E+ − U cùng p co lại một chút, nhưng nguyên nhân là mô hình U thay đổi khi đổi OSM: (B,U) 30,63% → 30,21–30,49%. Mô hình E+ gần như không đổi.
- Riêng mô hình U: bỏ hết tiện ích làm MdAPE giảm 0,24 điểm % ở fold 42 nhưng tăng 0,51 ở fold 43. Nghĩa là ở cấp tâm đơn vị, phần đóng góp của tiện ích nằm trong mức dao động giữa các lần chia.

**Đọc theo luật 496.**
- Δ_OSM(40%) − Δ_OSM(0) có KTC chứa 0 ở cả hai kiểu và cả hai fold seed → *mô hình không nhạy với OSM thiếu tới 40%; không kết luận về chiều.*
- Lệch − ngẫu nhiên có KTC chứa 0 ở mọi p → *không có dấu hiệu "OSM thiếu theo mức đô thị" mang tín hiệu giá.*
- Không có ô nào rơi vào trường hợp "bất thường" (KTC < 0) của luật.

**Giới hạn.**
- SIMEX giả định nhiễu thêm vào cùng loại với nhiễu sẵn có. Phép xóa chỉ mô phỏng thiếu điểm; không mô phỏng sai vị trí, sai loại hay điểm cũ.
- Không biết OSM hiện thiếu bao nhiêu, nên không ngoại suy được tới "OSM đúng 100%". Việc 4 mới cho được độ đầy đủ.
- Phép này chỉ trả lời cho mô hình **đã có tọa độ từng BĐS** (bộ thứ hai). Trang 5 (Đà Nẵng, OSM thay cho vị trí: −14,7 điểm %) là tình huống khác, khi tiện ích gánh vai trò định vị. SIMEX chưa làm ở tình huống đó.
- Chỉ số "vẽ thưa" lẫn hai thứ: OSM vẽ thiếu, và khu dân cư thật sự ít tiện ích. Không tách được hai phần này.

## 3. Việc 2 — "gần chợ / trường / kênh / biển, sông" trong mô tả so với OSM (Đà Nẵng)
**Cách làm.**
- Tin phần CV: 43.187. Giữ 37.002 tin có điểm đơn vị; loại 6.185 tin chỉ định vị tới phường.
- Mô tả che số bằng hàm `che`. Một tin được tính là "nói gần" khi có từ chỉ gần (gần, sát, cạnh, kề, giáp, đối diện, vài bước, bước chân), rồi trong vòng 60 ký tự, không qua dấu câu, có từ khóa.
- Với "trường", loại các cụm thị trường, môi trường, quảng trường, Trường Sa, Trường Chinh, Trường Sơn… Với "biển", loại biển hiệu, biển số, biển quảng cáo.
- Khoảng cách OSM tính nhỏ nhất từ các điểm lấy mẫu của đơn vị. Nguồn: OSM Đà Nẵng (Overpass, 08/11).
- Mốc so: xáo cờ "nói gần" giữa các tin **cùng quận** (500 lần). KTC bootstrap 1.000 lần theo đơn vị cho hiệu (thật − kỳ vọng khi xáo).

**Bảng 4** (`sim2_bang.csv`). "Không khớp" = tin nói gần mà OSM không có đối tượng đó trong ngưỡng. Đây là **mức trần** phần OSM bỏ sót: số này gộp cả OSM thiếu, tin nói quá, và sai số do vị trí chỉ ở cấp đơn vị.

| Loại (đối tượng OSM) | Ngưỡng | Tin nói gần (đơn vị) | Không khớp, thật | Xáo cùng quận [95% của 500 lần] | Hiệu [KTC] | Dùng được? |
|---|---|---|---|---|---|---|
| Chợ (marketplace, 54 điểm) | 500 m | 6.006 (1.187) | **33,9%** | 43,5% [42,5; 44,6] | −9,6 [−12,4; −7,0] | có |
| Chợ (rộng: + siêu thị, cửa hàng tiện lợi) | 500 m | 6.006 | 15,1% | 16,3% | −1,2 [−3,2; +0,8] | **không** (KTC chứa 0) |
| Trường (268 điểm) | 500 m | 6.377 (1.271) | **12,1%** | 14,2% [13,5; 14,9] | −2,1 [−3,5; −0,9] | có, nhưng phân biệt yếu |
| Kênh/mương (132 đoạn) | 500 m | 95 (69) | 70,5% | 80,3% [73,7; 87,4] | −9,7 [−18,9; −1,1] | rất thô (n nhỏ) |
| Biển/sông | 500 m | 11.316 (1.151) | 33,0% | 40,0% | −7,1 [−9,1; −5,1] | có |
| Biển/sông | 1 km | 11.316 | **3,4%** | 11,0% [10,5; 11,4] | −7,6 [−9,1; −6,1] | có |
| Biển (đường bờ biển) | 1 km | 9.540 (935) | 13,5% | 27,3% | −13,7 [−16,5; −11,2] | có |
| Sông | 1 km | 2.654 (578) | 9,4% | 42,3% | −32,9 [−37,6; −27,8] | có |

- **Chiều ngược lại** (OSM có trong 200 m mà tin không nhắc tới): chợ 73,5% (xáo 82,3%), trường 81,1% (82,8%), biển/sông 63,6% (66,2%). Tin rao thường không kể hết tiện ích quanh nhà, nên chiều này cho biết ít về độ đúng của OSM.
- **Đối chiếu geo_w** (hướng nhà: trùng 47,8%, ngẫu nhiên 25%): chợ, biển, sông tách khỏi mốc xáo rõ như vậy hoặc rõ hơn. Trường thì không: 87,9% tin nói gần trường có trường trong 500 m, nhưng tin chọn ngẫu nhiên cùng quận cũng có 85,8%. Trường trong OSM dày, nên phép này không đủ sức phân biệt.

**Đọc (chỉ mô tả, theo luật 496):** loại "chợ rộng" không dùng.
- Mức trần OSM bỏ sót chợ là khoảng 1/3: 34% tin nói gần chợ không có chợ trong 500 m. Một phần trong số đó là tin nói quá, nhưng OSM Đà Nẵng chỉ có 54 điểm chợ, nên thiếu chợ là khả năng thật.
- Trường: mức trần khoảng 12%.
- Biển/sông trong 1 km: mức trần chỉ khoảng 3%, tức OSM vẽ đủ bờ biển và sông.
- Cả ba đều thấp hơn mốc xáo: lời tin rao và OSM chỉ cùng một thứ.

## 4. Việc 3 — nhóm D của geo_t, xác thực chéo chia theo ô 2 km
**Cách làm.**
- Ô vuông 2 km trên UTM 48N, theo tâm đơn vị, để mỗi đơn vị nằm trọn trong một ô. Có 2.471 ô, trung vị 5 tin/ô, lớn nhất 430.
- GroupKFold 5 theo ô, seed 42. Cỡ fold: 6.756–9.097 tin.
- Mức giá phường tính lại trong fold, lồng theo ô.
- So nền E++ (66 cột) với E++ + D (18 cột).
- Đối chiếu với OOF chia theo đơn vị đã lưu của geo_t (không học lại). OOF này tái tạo đúng 25,64% / −0,71.

**Bảng 5** (`sim3_bang.csv`; Δ = E++ + D − E++, điểm %)

| Phạm vi | Cách chia | MdAPE nền | Δ MdAPE [KTC theo đơn vị] | [KTC theo ô] | ΔR² | Δ PPE10 |
|---|---|---|---|---|---|---|
| Gộp (38.480) | **ô 2 km** | 26,35% | **−0,55 [−0,88; −0,25]** | [−0,92; −0,23] | +0,002 [+0,001; +0,004] | +0,29 |
| Gộp | đơn vị (geo_t) | 25,64% | −0,71 [−1,05; −0,37] | [−1,02; −0,38] | +0,003 | +0,65 |
| TP. HCM cũ (10.473) | ô 2 km | 22,73% | −0,65 [−1,28; −0,10] | [−1,41; −0,06] | +0,004 | +0,46 |
| TP. HCM cũ | đơn vị | 21,71% | −0,05 [−0,44; +0,50] | | +0,002 | −0,15 |
| Ngoài TP. HCM cũ (28.007) | ô 2 km | 27,83% | −0,45 [−0,78; −0,09] | [−0,78; −0,01] | +0,002 | +0,23 |
| Ngoài TP. HCM cũ | đơn vị | 27,32% | −0,83 [−1,29; −0,54] | | +0,004 | +0,95 |

**Đọc theo luật 496.** Δ = −0,55 ≤ −0,3 và KTC không chứa 0, ở cả hai cách bootstrap → **lợi ích nhỏ có thật**. Tập kiểm tra cuối (5.927 tin) có KTC [−0,64; +0,76], chứa mức −0,55, nên quá nhỏ để thấy lợi ích này. Quy ra tiền: khoảng −20 triệu/căn (× giá trung vị 3,6 tỷ của bộ thứ hai).
- Phần lạc quan do chia theo đơn vị là nhỏ: Δ của nhóm D −0,71 → −0,55, MdAPE nền +0,70 điểm %.
- Tách theo TP. HCM cũ / ngoài **đổi hẳn** giữa hai cách chia (TP. HCM cũ −0,05 → −0,65; ngoài −0,83 → −0,45). Vì vậy không nên đọc lợi ích theo vùng; chỉ con số gộp là đứng vững.

**Vì sao đa giác cấp BĐS chưa đạt như kỳ vọng** (tổng hợp từ kết quả đã có, [geo_t_ket_qua.md](geo_t_ket_qua.md)):
1. **Tin rao đã có sẵn phần thông tin khối nhà mang lại:** diện tích, rộng × dài, hẻm hay mặt tiền, vi mô hẻm. Các nhóm "khối tại căn" (A), "quan hệ với đường" (B), "chung tường" (C) đều ≈ 0.
2. **Ghim không trúng nhà:** chỉ 21,7% tọa độ rơi đúng vào một khối. Phần còn lại khớp với khối gần nhất trong 15 m, có thể là nhà bên cạnh.
3. **Nhà san sát bị gộp thành một khối**, nên không tách được từng căn của dãy phố.
4. **Diện tích khối là diện tích mái**, không phải diện tích đất; ảnh nguồn lại khác niên đại với thời điểm rao.
5. Phần còn dùng được là **kết cấu xung quanh** 30–120 m (nhóm D). Nhóm này là thông tin về khu, không về căn. Lợi ích của nó nhỏ nhưng thật: −0,55 điểm % khi chia theo ô 2 km. Lợi ích dồn ở tin không khớp khối (−1,62) và đất (−0,63), là những chỗ thiếu thông tin khác.

## 5. So với ước đoán (điểm 496)
| Ước đoán | Thực tế | Đánh giá |
|---|---|---|
| Δ_OSM(0) trong [−2,0; −0,4] | −0,23 (fold 42), −0,39 (fold 43) | **trật**: tiện ích góp ít hơn dự đoán (fold 43 sát biên) |
| Xóa ngẫu nhiên: Δ(40%) − Δ(0) trong [0; +0,4] | −0,00 (fold 42), −0,07 (fold 43) | sát biên dưới / hơi ngoài; thực chất là không đổi |
| Xóa lệch: trong [−0,3; +0,3] | +0,07; −0,06 | đúng |
| V2 không khớp: chợ 20–45%, trường 10–30%, biển/sông 1 km 5–20% | 33,9%; 12,1%; 3,4% | đúng, đúng, **trật** (thấp hơn) |
| V2: mốc xáo cao hơn thật ≥ 10 điểm % ở mỗi loại | chợ 9,6; trường 2,1; biển/sông 1 km 7,6 | **trật** ở cả ba (chợ sát) |
| V3: Δ nhóm D trong [−0,6; 0,0], điểm giữa −0,3 | −0,55 | đúng (sát biên dưới) |

## 6. Nhận xét
1. **Trong mô hình đã có tọa độ, gần như toàn bộ mức giảm 4,18 điểm % đến từ tọa độ, mạng đường và vi mô hẻm, không đến từ tiện ích OSM.** Bỏ hết 22 cột tiện ích chỉ mất 0,2–0,4 điểm %; xóa 40% điểm vẫn giữ 98–100% mức giảm. Vì phần của tiện ích nhỏ, SIMEX ở đây ít sức phân biệt; độ dốc đo được ≈ 0 ± 0,06 điểm % mỗi 10% xóa.
2. **OSM thiếu không đồng đều theo loại.** Biển và sông đủ: mức trần bỏ sót khoảng 3% trong 1 km. Chợ thiếu rõ: mức trần khoảng 34%, và Đà Nẵng chỉ có 54 điểm chợ. Muốn cải thiện OSM thì nên bù loại tiện ích nhỏ, phân tán (chợ). Nhưng nhận xét 1 cho thấy bù xong khó giảm thêm sai số khi đã có tọa độ.
3. **Nhóm D giữ được khoảng 77% lợi ích khi tách vùng lân cận**, nên lợi ích của nhóm này không phải ảo do cách chia. Tuy vậy, −0,55 điểm % (khoảng 20 triệu/căn) nhỏ, và tách theo vùng không ổn định giữa hai cách chia.

## 7. Câu trả lời cho hai câu hỏi của cấp trên
1. **OSM đúng đến đâu; OSM đúng 100% thì sao?** Trên bộ thứ hai, OSM bỏ sót nhiều nhất ở chợ (mức trần khoảng 1/3), ít nhất ở biển/sông. Dù vậy, khi đã có tọa độ từng BĐS, xóa bớt tới 40% tiện ích (kể cả xóa dồn vào nơi OSM thưa) không làm mức giảm sai số đổi đáng kể. Vì vậy OSM đầy đủ hơn nhiều khả năng **không** tăng rõ mức giảm. Cũng không thấy dấu hiệu phần cải thiện đến từ nhiễu của công cụ: mức giảm chủ yếu đến từ tọa độ và mạng đường, không đến từ tiện ích. Chưa trả lời được cho trường hợp không có tọa độ (trang 5, Đà Nẵng), nơi tiện ích thay vai trò định vị.
2. **Vì sao đa giác cấp BĐS chưa đạt?** Tin rao đã có diện tích, kích thước và vị trí hẻm. Chỉ 21,7% tọa độ rơi đúng khối, nhà san sát bị gộp, và diện tích khối là diện tích mái. Phần dùng được là kết cấu xung quanh (nhóm D): khi chia theo ô 2 km vẫn giảm −0,55 điểm % (KTC không chứa 0). Lợi ích có thật nhưng nhỏ, và tập kiểm tra cuối 5.927 tin không đủ lớn để thấy.

## 8. Đề xuất một phụ lục bổ sung
**Chưa đối chiếu được bản tex v20.** Máy này chỉ có slide tới v16, không có `SLIDE_v20.tex`. Đề xuất dưới đây viết theo mô tả v20 trong giao việc, theo phong cách các trang 7a–7d của v16: tiêu đề là câu kết luận, một bảng, ít chữ.

- **Nhãn, tiêu đề:** `Phụ lục 7e. Bớt 40% tiện ích OSM, mức giảm sai số gần như không đổi`.
- **Nút:** trang 8 đổi nút "Phụ lục 7a–7d" thành "Phụ lục 7a–7e".
- **Bảng** (số từ `sim1_bang.csv`, `sim1_phu.csv`, fold seed 42):

| Phần điểm tiện ích OSM bị xóa | 0% | 10% | 20% | 40% |
|---|---|---|---|---|
| Tiện ích OSM giảm MdAPE thêm (xóa ngẫu nhiên) | −0,2 điểm % | −0,2 | −0,2 | −0,2 |
| Như trên, xóa nhiều hơn ở nơi OSM thưa | −0,2 điểm % | −0,2 | −0,3 | −0,2 |
| Phần mức giảm 4,2 điểm % (trang 8) còn giữ, xóa ngẫu nhiên | 100% | 99% | 99% | 100% |

- **Hai dòng chữ dưới bảng:**
  - "Mức giảm sai số đến chủ yếu từ tọa độ và mạng đường; tiện ích OSM chỉ thêm khoảng 0,2 điểm % (≈ 8 triệu/căn)."
  - "Đối chiếu với mô tả tin rao (Đà Nẵng): OSM thiếu nhiều nhất ở chợ (tới 1/3), gần đủ ở biển và sông."
- **Ghi chú người nói:**
  - phân tích sau, xác thực chéo, bộ thứ hai;
  - mỗi mức xóa 3 lần; KTC của thay đổi chứa 0;
  - chưa biết OSM thiếu bao nhiêu nên không ngoại suy tới "OSM đúng 100%";
  - trường hợp không có tọa độ (trang 5) chưa kiểm.
- Nếu cần thêm một câu cho nhóm D (đa giác): đề xuất thêm vào dòng hình thái công trình ở 7d, không làm trang riêng: "chia theo ô 2 km vẫn −0,55 điểm %". Điều phối quyết.

## 9. Việc cho điều phối
- Kiểm số: Bảng 1–2 với `sim1_bang.csv`, `sim1_cap.csv`; Bảng 4 với `sim2_bang.csv`; Bảng 5 với `sim3_bang.csv`.
- Kiểm `git diff decision_log.md`: chỉ còn điểm 496 của điều phối (xem mục 0).
- Ghi kết quả vào `decision_log.md`, `CHI_MUC_PHEP_THU.md`, `results_summary.md` (tab code không ghi).
- Việc 4 (Overture, bắt–thả–bắt lại) chưa làm. Cần người dùng duyệt tải dữ liệu; nêu tên, nguồn, dung lượng trước khi tải.

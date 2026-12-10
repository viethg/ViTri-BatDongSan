# Kết quả geo_e — giá đất nhà nước (QĐ 59/2024) làm đặc trưng vị trí, nhà đất Đà Nẵng (tab 2, 05–06/12/2026)

Giao việc: [20261205_geo_e.md](20261205_geo_e.md). Nhật ký: [NHAT_KY_geo_e.md](../geo/NHAT_KY_geo_e.md). Chỉ phần CV (43.187 tin); không commit; không ghi `decision_log.md`.

## Tóm tắt
- **Đứng riêng, giá nhà nước mạnh:** thêm vào mô hình chỉ có đặc trưng căn nhà (L0), MdAPE giảm **7,3 điểm %** ở S1 và **7,6 điểm %** ở S2 (phường chưa thấy). Mức tăng R² bằng khoảng **46%** của OSM (K3) trên toàn bộ tin, **75–84%** trên tin khớp được tên đường. Ở S2, giá nhà nước vượt xa mức giá khu vực (K1 sụp khi phường chưa có lịch sử giá).
- **Khi đã có mọi dạng vị trí (K5), giá nhà nước thêm rất ít:** S1 −0,21 điểm % [−0,38; −0,04]; S3 10% −0,34 [−0,71; −0,05]; ở S2 và S3 2% không phân biệt được với 0.
- **v8 + giá nhà nước (S1):** seed 42: MdAPE 12,84% → 12,63%, **−0,20 điểm %** [−0,33; −0,07]; ΔR² +0,0020 [+0,0002; +0,0040]. **Không lặp lại** ở lần chia seed 43 (−0,11 [−0,26; +0,02]) và 44 (−0,07 [−0,21; +0,04]); KTC ΔR² chứa 0 ở cả hai → **theo luật giữ: không giữ**. Trên tin khớp được thì vẫn giảm ở cả 3 lần chia (−0,37 / −0,22 / −0,18 điểm %).

## Cách làm (ngắn)
- Đặc trưng: `ln_gia_nn` = ln(giá đất ở VT1, triệu đ/m², trung vị các đoạn nếu nhiều đoạn) và `nn_nhieu_doan`, gắn theo tên đường + quận cũ đúng như B1. Có ở **74,6% tin CV** (khớp đúng 15.093, gần đúng 17.118, không khớp 10.976 để trống). Cờ `kieu_khop` **không** đưa vào mô hình, chỉ dùng để chia tập báo cáo (lý do: cờ chất lượng khớp tên có thể mang tín hiệu riêng, không phải của giá nhà nước).
- Mô hình: dùng lại đúng code bậc thang 2a và đường cong độ thưa (src/w4). **Kiểm chuyển code:** L0, K1 (S1), L0, K3 (S2), L0, K5 (S3 10%, 2%) và v8 (OOF 7e) dựng lại **lệch 0** so với OOF đã lưu, dù đổi n_jobs = 3.
- Kịch bản: S1 `fold_don_vi_s42`; S2 `fold_phuong`; S3 giữ 10% (298 nhóm) và 2% (60 nhóm) nhóm đơn vị có giá trong phần học.
- KTC 95%: bootstrap 1.000 lần, seed 42, theo nhóm đơn vị (S1, S3) hoặc phường (S2), so theo cặp. Δ MdAPE tính bằng điểm %; số âm = sai số giảm.

## E1. Bảng gọn: Δ MdAPE (điểm %) [KTC 95%], toàn bộ 43.187 tin
| Nền (so sánh) | S1 đơn vị chưa thấy | S2 phường chưa thấy | S3 độ thưa 10% | S3 độ thưa 2% |
|---|---|---|---|---|
| **(a) L0 + giá NN − L0** | **−7,30** [−8,67; −6,11] | **−7,65** [−9,91; −5,36] | **−6,14** [−7,18; −5,04] | **−4,01** [−4,78; −3,06] |
| ngữ cảnh: K1 mức giá khu vực − L0 | −11,31 [−12,89; −9,89] | +0,73 [−6,32; +10,22] | −10,33 [−11,49; −9,11] | −5,96 [−7,19; −4,81] |
| ngữ cảnh: K2 tọa độ − L0 | −13,98 [−15,39; −12,57] | −12,36 [−16,12; −8,20] | −13,44 [−14,62; −12,08] | −12,48 [−13,80; −11,13] |
| ngữ cảnh: K3 OSM − L0 | −14,72 [−16,15; −13,30] | −14,23 [−18,62; −9,77] | −12,96 [−14,14; −11,60] | −10,00 [−11,62; −8,24] |
| **(b) K5 + giá NN − K5** | **−0,21** [−0,38; −0,04] | +0,00 [−0,32; +0,39] | **−0,34** [−0,71; −0,05] | −0,17 [−0,48; +0,18] |
| **(c) v8 + giá NN − v8** | **−0,20** [−0,33; −0,07] | — | — | — |

ΔR² cùng các phép (toàn bộ tin):

| Nền | S1 | S2 | S3 10% | S3 2% |
|---|---|---|---|---|
| (a) L0 + giá NN | +0,178 [+0,152; +0,204] | +0,184 [+0,157; +0,222] | +0,191 [+0,154; +0,228] | +0,178 [+0,139; +0,218] |
| K3 OSM (ngữ cảnh) | +0,383 [+0,360; +0,407] | +0,398 [+0,319; +0,472] | +0,456 [+0,422; +0,491] | +0,469 [+0,415; +0,527] |
| (b) K5 + giá NN | +0,0043 [+0,0005; +0,0091] | +0,0034 [−0,0013; +0,0100] | +0,0084 [+0,0042; +0,0131] | +0,0031 [−0,0020; +0,0086] |
| (c) v8 + giá NN | +0,0020 [+0,0002; +0,0040] | — | — | — |

Mức tuyệt đối (toàn bộ tin): L0 R² 0,445 / MdAPE 28,79% (S1), 0,388 / 30,88% (S2), 0,295 / 31,64% (S3 10%), 0,120 / 34,41% (S3 2%). K5: 0,8345 / 13,90%; 0,8013 / 15,92%; 0,7572 / 18,41%; 0,6196 / 24,39%. v8: 0,8648 / 12,84%.

**Trên tin khớp được** (32.211 tin, khớp đúng + gần đúng) — phần giá nhà nước thực sự có mặt:
| Nền | S1 | S2 | S3 10% | S3 2% |
|---|---|---|---|---|
| (a) L0 + giá NN | −8,92 [−10,28; −7,61] | −9,33 [−11,64; −6,74] | −7,80 [−9,10; −6,54] | −6,06 [−7,05; −5,21] |
| (b) K5 + giá NN | −0,31 [−0,52; −0,12] | −0,06 [−0,43; +0,38] | −0,41 [−0,75; −0,10] | −0,26 [−0,63; +0,13] |
| (c) v8 + giá NN | −0,37 [−0,52; −0,21] | — | — | — |

Trên tin khớp **đúng** (15.093 tin): (b) S1 −0,49 [−0,80; −0,20], S2 +0,10 [−0,40; +0,66]; (c) v8 −0,50 [−0,72; −0,27]. ΔR² của (b) dương, KTC không chứa 0 ở cả 4 kịch bản trên tập này (S2 +0,0145 [+0,0043; +0,0302]) — nhưng MdAPE ở S2 không giảm.

**Tỉ lệ mức tăng R² của giá NN so với K3 (OSM)** ([e1_ti_le_K3.csv](../../results/geo/e1_ti_le_K3.csv)): toàn bộ tin 0,46 (S1) / 0,46 (S2) / 0,42 (S3 10%) / 0,38 (S3 2%); tin khớp 0,75 / 0,77 / 0,67 / 0,61; tin khớp đúng 0,84 / 0,81 / 0,78 / 0,70.

**Dòng phụ QĐ 45** (S1, 11.588 tin có cả hai bảng; [e1_phu_qd45.csv](../../results/geo/e1_phu_qd45.csv)): L0 + giá QĐ 45 − L0: ΔR² +0,229 [+0,171; +0,286], Δ MdAPE −6,64 [−8,40; −5,00]. Trên **cùng tập**, L0 + giá QĐ 59 − L0: +0,329 [+0,285; +0,374], −9,73 [−11,67; −7,90]. QĐ 45 (bản đọc hiện tại) **kém hơn** QĐ 59: R² −0,100 [−0,152; −0,051], MdAPE +3,09 [+1,98; +4,15] điểm % → do bản đọc QĐ 45 còn nhiễu (B1), chưa nói gì về bảng QĐ 45 thật. (Bản QĐ 59 có thêm cờ nhiều đoạn; QĐ 45 chỉ một cột.)

Bảng đủ: [e1_bang.csv](../../results/geo/e1_bang.csv). Dự đoán ngoài fold: [e_oof/](../../results/geo/e_oof/).

### So với ước đoán (điểm 448)
| Ước đoán | Thực tế | Đánh giá |
|---|---|---|
| (a) L0 + NN đạt 50–85% mức tăng K3 ở S2 | 46% [37; 61] toàn bộ tin; 77% [62; 107] tin khớp | toàn bộ: hơi dưới; tin khớp: trong khoảng |
| (b) S1: 0 đến −0,3 điểm %; ΔR² +0,002 đến +0,008 | −0,21; +0,0043 | trong khoảng |
| (b) S2: −0,5 đến −2 điểm %; ΔR² +0,02 đến +0,08 | +0,00 [−0,32; +0,39]; +0,0034 | **ước quá cao** |
| (b) S3 2%: −0,5 đến −2,5 điểm % | −0,17 [−0,48; +0,18] | **ước quá cao** |
| (c) v8 S1: 0 đến −0,2 điểm % | −0,20 [−0,33; −0,07] | ở mép |

## E2. Tỉ lệ giá rao / giá nhà nước (mô tả, 15.093 tin khớp đúng)
![Tỉ lệ giá rao trên giá đất nhà nước](../../figures/fig_geo_e2_ti_le.png)

- Trung vị **3,14 lần** (25–75%: 2,12–4,29). Theo quận cũ: Thanh Khê 1,75, Hải Châu 2,26 — thấp nhất; Cẩm Lệ 4,19, Liên Chiểu 3,65, Ngũ Hành Sơn 3,62, Sơn Trà 3,42.
- Loại hình: đất 3,19, nhà 3,01, biệt thự/liền kề 4,03 (giá rao nhà gồm cả công trình nên tỉ lệ không phải "giá đất thị trường / giá đất NN" thuần; tin trong kiệt so với giá VT1 mặt tiền).
- Khoảng cách tới biển ≥ 4 km: 4,13 (cao hơn các nhóm gần biển 2,8–3,3); tới trung tâm 7–12 km: 3,68 so với 2,81 ở 2–4 km.
- Số liệu: [e2_ti_le.csv](../../results/geo/e2_ti_le.csv).

## Ba nhận xét
1. **Giá nhà nước là thông tin vị trí không cần lịch sử giá, và nó chịu được "phường chưa thấy".** Ở S2, mức giá khu vực (K1) không còn giúp gì (+0,73 điểm %, KTC rất rộng), còn giá nhà nước vẫn giảm 7,65 điểm %. Tuy vậy, trên toàn bộ tin nó chỉ bằng chưa nửa OSM; phần thiếu chủ yếu do **25% tin không có giá** (trên tin khớp đúng lên 70–84% của OSM).
2. **Bổ sung cho các dạng vị trí sẵn có thì nhỏ.** Tọa độ + OSM + ảnh + mức giá khu vực (K5) đã chứa gần hết thông tin của bảng giá; phần còn lại cỡ 0,2–0,5 điểm % MdAPE, rõ hơn trên tin khớp đúng. Điều trái ước đoán: ở S2 và S3 2% (nơi kỳ vọng giá nhà nước giúp nhiều nhất) Δ MdAPE không phân biệt được với 0 — khi thiếu lịch sử giá, tọa độ và OSM đã thay vai trò đó (K2 ở S3 2%: −12,5 điểm %).
3. **Tỉ lệ giá rao / giá nhà nước không cố định** (1,75 lần ở Thanh Khê đến 4,19 lần ở Cẩm Lệ; cao hơn ở vùng xa biển, xa trung tâm): bảng nhà nước "nén" chênh giữa trung tâm và ngoại vi. Vì thế giá nhà nước hữu ích như **thứ hạng** vị trí, không thay được mô hình bằng một hệ số nhân. QĐ 45 (bảng từ 07/2025) tăng giá không đều nên có thể sửa một phần điều này — chưa kiểm được vì bản đọc QĐ 45 còn kém.

## Luật giữ (để điều phối quyết)
- (c) v8 + giá NN: seed 42 KTC ΔR² không chứa 0 nhưng +0,0020 < 0,005; seed 43, 44 KTC chứa 0 → **không qua luật giữ** (không lặp lại, và dưới ngưỡng thành phần tốn kém).
- (b) K5 + giá NN ở S1: −0,21 / −0,24 / +0,08 điểm % (seed 42 / 43 / 44) — không ổn định; ΔR² dương, KTC không chứa 0 ở cả ba lần chia (+0,0043 / +0,0041 / +0,0035) nhưng dưới 0,005. S3 10% ổn định nhất: −0,34 / −0,43 / −0,40 điểm %, KTC không chứa 0 ở cả ba.
- Không đổi mô hình cuối (tập kiểm tra cuối đã mở); đây là phân tích cho luồng `geo`.

## Phần đuôi: lần chia seed 43, 44 (bootstrap và hoán vị độ thưa vẫn seed 42; S2 không có seed chia nên không lặp)
Δ MdAPE (điểm %) [KTC 95%], toàn bộ tin; seed 42 nhắc lại để so. Bảng đủ: [e1_bang_s43.csv](../../results/geo/e1_bang_s43.csv), [e1_bang_s44.csv](../../results/geo/e1_bang_s44.csv).

| Phép | seed 42 | seed 43 | seed 44 |
|---|---|---|---|
| (a) L0 + NN, S1 | −7,30 [−8,67; −6,11] | −7,49 [−8,73; −6,32] | −7,13 [−8,44; −5,94] |
| (a) L0 + NN, S3 10% | −6,14 [−7,18; −5,04] | −6,30 [−7,34; −5,33] | −5,89 [−6,93; −4,89] |
| (a) L0 + NN, S3 2% | −4,01 [−4,78; −3,06] | −4,03 [−4,79; −3,19] | −3,82 [−4,68; −2,94] |
| (b) K5 + NN, S1 | −0,21 [−0,38; −0,04] | −0,24 [−0,44; −0,04] | +0,08 [−0,11; +0,27] |
| (b) K5 + NN, S3 10% | −0,34 [−0,71; −0,05] | −0,43 [−0,68; −0,16] | −0,40 [−0,67; −0,18] |
| (b) K5 + NN, S3 2% | −0,17 [−0,48; +0,18] | −0,10 [−0,38; +0,21] | +0,01 [−0,26; +0,36] |
| (c) v8 + NN, S1 | −0,20 [−0,33; −0,07] | −0,11 [−0,26; +0,02] | −0,07 [−0,21; +0,04] |

ΔR² của (c): +0,0020 [+0,0002; +0,0040] / +0,0023 [−0,0001; +0,0053] / +0,0018 [−0,0003; +0,0042].
Đọc: (a) rất ổn định; (b) chỉ ổn định ở S3 10%; (c) không lặp lại.

## Chưa làm / hạn chế
- Khớp gần đúng sai ~5–8% (B1) → làm nhiễu nhóm "gần đúng"; tập "khớp đúng" sạch hơn.
- 10.976 tin (25%) không có giá nhà nước; Hòa Vang gần như không có.

## Chạy lại (nếu máy tắt)
```
C:\Users\ADMIN\miniconda3\python.exe src/geo/e0_chay.py
```
(từ thư mục gốc; runner bỏ qua phần đã có; trạng thái [e_trang_thai.json](../../results/geo/e_trang_thai.json).)

## File
- Code: [e0_chay.py](../../src/geo/e0_chay.py), [e1_phu_qd45.py](../../src/geo/e1_phu_qd45.py), [e1_dac_trung.py](../../src/geo/e1_dac_trung.py), [e1_cham.py](../../src/geo/e1_cham.py), [e1_tong_hop.py](../../src/geo/e1_tong_hop.py), [e2_ti_le.py](../../src/geo/e2_ti_le.py).
- Kết quả: [e1_bang.csv](../../results/geo/e1_bang.csv), [e1_ti_le_K3.csv](../../results/geo/e1_ti_le_K3.csv), [e2_ti_le.csv](../../results/geo/e2_ti_le.csv), log `results/geo/log_e1_*.txt`, `log_e0_chay.txt`; hình [fig_geo_e2_ti_le.png](../../figures/fig_geo_e2_ti_le.png).

# geo_j — tóm tắt tự sinh (2026-12-06 09:49, CHẠY THỬ)

Giá lân cận qua ranh hành chính. Phân tích sau, chỉ phần CV. Giao việc `docs/giao_viec/20261206_geo_j.md`; ước đoán, luật đọc: `decision_log.md` điểm 456.

- Kiểm tương đương Đà Nẵng (L3, S2, fold 0): lệch dự báo lớn nhất 3.61e+00 → chạy lại nền L3.
- Kiểm tương đương Hà Nội (K5, S2, fold 0): lệch dự báo lớn nhất 1.65e+00 → chạy lại nền K5.

## Phần 1 — Đà Nẵng (khai phá)

| Kịch bản | Mô hình | MdAPE (%) | R² | PPE10 (%) | n |
|---|---|---|---|---|---|
| S2 phường chưa thấy | L3 | 35,28 | 0,1223 | 13,9 | 1.500 |
| S2 phường chưa thấy | J1 | 35,08 | 0,1181 | 13,6 | 1.500 |
| S2 phường chưa thấy | J2 | 34,93 | 0,1230 | 13,9 | 1.500 |
| S3 thưa 2% | L3 | 43,25 | −0,1155 | 9,8 | 1.500 |
| S3 thưa 2% | J1 | 43,48 | −0,1169 | 9,6 | 1.500 |
| S3 thưa 2% | J2 | 43,51 | −0,1173 | 9,6 | 1.500 |
| S3 thưa 10% | L3 | 36,63 | 0,1896 | 13,0 | 1.500 |
| S3 thưa 10% | J1 | 36,83 | 0,1870 | 13,1 | 1.500 |
| S3 thưa 10% | J2 | 37,18 | 0,1851 | 13,1 | 1.500 |
| S1 đơn vị chưa thấy | L3 | 34,31 | 0,3184 | 14,4 | 1.500 |
| S1 đơn vị chưa thấy | J1 | 34,67 | 0,3226 | 13,6 | 1.500 |
| S1 đơn vị chưa thấy | J2 | 34,66 | 0,3210 | 13,9 | 1.500 |

| Kịch bản | So sánh | Δ MdAPE (điểm %) [KTC 95%] | p Holm (8) | ΔR² [KTC 95%] | ΔPPE10 | Đạt |
|---|---|---|---|---|---|---|
| S2 phường chưa thấy | J1 − L3 | −0,21 [−0,97; +0,72] | 1 | −0,0042 [−0,0168; +0,0066] | −0,27 | không |
| S2 phường chưa thấy | J2 − L3 | −0,35 [−0,96; +0,72] | 1 | +0,0007 [−0,0155; +0,0087] | +0,07 | không |
| S3 thưa 2% | J1 − L3 | +0,23 [−0,32; +0,41] | 1 | −0,0014 [−0,0046; +0,0022] | −0,20 | không |
| S3 thưa 2% | J2 − L3 | +0,27 [−0,33; +0,46] | 1 | −0,0018 [−0,0051; +0,0019] | −0,20 | không |
| S3 thưa 10% | J1 − L3 | +0,20 [−0,32; +0,82] | 1 | −0,0026 [−0,0106; +0,0047] | +0,13 | không |
| S3 thưa 10% | J2 − L3 | +0,55 [−0,16; +1,05] | 0.592 | −0,0044 [−0,0128; +0,0029] | +0,13 | không |
| S1 đơn vị chưa thấy | J1 − L3 | +0,36 [−0,62; +0,67] | 1 | +0,0042 [−0,0019; +0,0095] | −0,80 | không |
| S1 đơn vị chưa thấy | J2 − L3 | +0,35 [−0,47; +0,82] | 1 | +0,0026 [−0,0038; +0,0081] | −0,47 | không |

Mô tả đặc trưng (Đà Nẵng): S2 phường chưa thấy: có giá trị 100% hàng kiểm tra, trung vị `lag_kc` kiểm tra 0,73 km, học 0,81 km; S3 thưa 2%: có giá trị 100% hàng kiểm tra, trung vị `lag_kc` kiểm tra 2,30 km, học 4,67 km; S3 thưa 10%: có giá trị 100% hàng kiểm tra, trung vị `lag_kc` kiểm tra 0,77 km, học 1,19 km; S1 đơn vị chưa thấy: có giá trị 100% hàng kiểm tra, trung vị `lag_kc` kiểm tra 0,30 km, học 0,29 km.
Kiểm rò rỉ: 650 (đơn vị, nhóm) học được kiểm vét cạn → 0 láng giềng cùng nhóm loại trừ; 0 đơn vị kiểm tra nằm trong kho.

**Chọn biến thể (luật điểm 456):** J2 — ở S2 Δ MdAPE J1 -0.206, J2 -0.351 điểm %; cách nhau 0.145 ≥ 0,1 → chọn biến thể nhỏ hơn: J2.  
**Phần 2:** KHÔNG chạy — ở cả S2 và S3 2% không biến thể nào đạt (Δ MdAPE < 0, ΔR² > 0, hai KTC không chứa 0, Holm) → KHÔNG chạy phần 2.

## Phần 2 — kiểm chứng (bộ HF, nền K5)

| Thành phố | Kịch bản | Mô hình | MdAPE (%) | R² | PPE10 (%) |
|---|---|---|---|---|---|
| Hà Nội | S2 phường chưa thấy | K5 | 20,77 | 0,6131 | 26,5 |
| Hà Nội | S2 phường chưa thấy | J1 | 20,57 | 0,6140 | 26,6 |
| Hà Nội | S2 phường chưa thấy | J2 | 20,56 | 0,6125 | 26,9 |
| Hà Nội | S3 thưa 2% | K5 | 25,70 | 0,4855 | 20,9 |
| Hà Nội | S3 thưa 2% | J1 | 25,11 | 0,4991 | 21,1 |
| Hà Nội | S3 thưa 2% | J2 | 25,11 | 0,4985 | 21,3 |
| Hà Nội | S1 đơn vị chưa thấy | K5 | 22,24 | 0,6115 | 24,8 |
| Hà Nội | S1 đơn vị chưa thấy | J1 | 22,48 | 0,6040 | 23,7 |
| Hà Nội | S1 đơn vị chưa thấy | J2 | 22,30 | 0,6096 | 25,0 |
| TP. HCM | S2 phường chưa thấy | K5 | 21,66 | 0,5390 | 24,7 |
| TP. HCM | S2 phường chưa thấy | J1 | 21,99 | 0,5346 | 24,8 |
| TP. HCM | S2 phường chưa thấy | J2 | 21,74 | 0,5333 | 24,9 |
| TP. HCM | S3 thưa 2% | K5 | 24,32 | 0,5450 | 23,3 |
| TP. HCM | S3 thưa 2% | J1 | 24,44 | 0,5429 | 23,1 |
| TP. HCM | S3 thưa 2% | J2 | 24,81 | 0,5426 | 22,8 |
| TP. HCM | S1 đơn vị chưa thấy | K5 | 23,21 | 0,6372 | 22,7 |
| TP. HCM | S1 đơn vị chưa thấy | J1 | 23,17 | 0,6409 | 23,1 |
| TP. HCM | S1 đơn vị chưa thấy | J2 | 23,02 | 0,6417 | 23,3 |

| Thành phố | Kịch bản | So sánh | Δ MdAPE (điểm %) [KTC 95%] | p Holm (6) | ΔR² [KTC 95%] | Đạt |
|---|---|---|---|---|---|---|
| Hà Nội | S2 phường chưa thấy | J1 − K5 | −0,20 [−0,50; +0,47] | 1 | +0,0009 [−0,0044; +0,0056] | không |
| Hà Nội | S2 phường chưa thấy | J2 − K5 | −0,21 [−0,46; +0,50] | 1 | −0,0006 [−0,0056; +0,0040] | không |
| Hà Nội | S3 thưa 2% | J1 − K5 | −0,59 [−1,60; +0,02] | 1 | +0,0136 [+0,0049; +0,0220] | không |
| Hà Nội | S3 thưa 2% | J2 − K5 | −0,59 [−1,49; +0,04] | 1 | +0,0130 [+0,0042; +0,0216] | không |
| Hà Nội | S1 đơn vị chưa thấy | J1 − K5 | +0,24 [−0,33; +0,79] | 1 | −0,0075 [−0,0148; −0,0007] | không |
| Hà Nội | S1 đơn vị chưa thấy | J2 − K5 | +0,06 [−0,36; +0,48] | 1 | −0,0020 [−0,0067; +0,0032] | không |
| TP. HCM | S2 phường chưa thấy | J1 − K5 | +0,32 [−0,44; +0,93] | 1 | −0,0044 [−0,0166; +0,0071] | không |
| TP. HCM | S2 phường chưa thấy | J2 − K5 | +0,07 [−0,67; +0,59] | 1 | −0,0058 [−0,0168; +0,0053] | không |
| TP. HCM | S3 thưa 2% | J1 − K5 | +0,12 [−0,58; +0,56] | 1 | −0,0020 [−0,0076; +0,0047] | không |
| TP. HCM | S3 thưa 2% | J2 − K5 | +0,49 [−0,41; +0,81] | 1 | −0,0024 [−0,0076; +0,0037] | không |
| TP. HCM | S1 đơn vị chưa thấy | J1 − K5 | −0,03 [−0,55; +0,58] | 1 | +0,0036 [−0,0042; +0,0106] | không |
| TP. HCM | S1 đơn vị chưa thấy | J2 − K5 | −0,19 [−0,62; +0,41] | 1 | +0,0045 [−0,0010; +0,0095] | không |

## Đọc theo luật điểm 456 (tự sinh)

- S2 phường chưa thấy (J2): Đà Nẵng không đạt với biến thể đã chọn → không nói chung được.
- S3 thưa 2% (J2): Đà Nẵng không đạt với biến thể đã chọn → không nói chung được.
- S1 (chỉ mô tả): J1 +0,36 [−0,62; +0,67] điểm %; J2 +0,35 [−0,47; +0,82] điểm %.

## So ước đoán điểm 456 (Δ MdAPE của biến thể tốt hơn − nền, điểm %)

| Bộ | Kịch bản | Ước đoán | Thực tế (biến thể) | Trong khoảng |
|---|---|---|---|---|
| Đà Nẵng | S1 đơn vị chưa thấy | −0,4 đến 0,0 | +0,35 (J2) | sai |
| Đà Nẵng | S3 thưa 10% | −1,0 đến −0,2 | +0,20 (J1) | sai |
| Đà Nẵng | S3 thưa 2% | −2,0 đến −0,2 | +0,23 (J1) | sai |
| Đà Nẵng | S2 phường chưa thấy | −1,5 đến −0,3 | −0,35 (J2) | đúng |
| Hà Nội | S2 phường chưa thấy | −1,0 đến −0,1 | −0,21 (J2) | đúng |
| TP. HCM | S2 phường chưa thấy | −1,0 đến −0,1 | +0,07 (J2) | sai |
| Hà Nội | S3 thưa 2% | −2,0 đến −0,3 | −0,59 (J2) | đúng |
| TP. HCM | S3 thưa 2% | −1,0 đến −0,1 | +0,12 (J1) | sai |

S2 Đà Nẵng ΔR² (biến thể tốt hơn J2): ước đoán +0,003 đến +0,03; thực tế +0,0007 → sai.
J2 ≥ J1 ở S2 phường chưa thấy (ước đoán, tự tin thấp): J1 −0,21, J2 −0,35 → đúng.
J2 ≥ J1 ở S3 thưa 2% (ước đoán, tự tin thấp): J1 +0,23, J2 +0,27 → sai.

Số phép thử: 20 (8 khai phá Đà Nẵng + 12 kiểm chứng). Hình: `results/geo/j_thu/fig_geo_j_hieu.png`.

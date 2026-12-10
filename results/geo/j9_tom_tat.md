# geo_j — tóm tắt tự sinh (2026-12-06 10:19)

Giá lân cận qua ranh hành chính. Phân tích sau, chỉ phần CV. Giao việc `docs/giao_viec/20261206_geo_j.md`; ước đoán, luật đọc: `decision_log.md` điểm 456.

- Kiểm tương đương Đà Nẵng (L3, S2, fold 0): lệch dự báo lớn nhất 4.44e-16 → dùng OOF cũ a0_L3 làm nền.

## Phần 1 — Đà Nẵng (khai phá)

| Kịch bản | Mô hình | MdAPE (%) | R² | PPE10 (%) | n |
|---|---|---|---|---|---|
| S2 phường chưa thấy | L3 | 15,89 | 0,8102 | 33,5 | 43.187 |
| S2 phường chưa thấy | J1 | 15,67 | 0,8124 | 33,7 | 43.187 |
| S2 phường chưa thấy | J2 | 15,36 | 0,8127 | 34,8 | 43.187 |
| S3 thưa 2% | L3 | 24,05 | 0,6185 | 22,3 | 43.187 |
| S3 thưa 2% | J1 | 24,07 | 0,6202 | 22,2 | 43.187 |
| S3 thưa 2% | J2 | 23,99 | 0,6197 | 22,3 | 43.187 |
| S3 thưa 10% | L3 | 18,56 | 0,7538 | 29,1 | 43.187 |
| S3 thưa 10% | J1 | 18,65 | 0,7536 | 29,0 | 43.187 |
| S3 thưa 10% | J2 | 18,62 | 0,7523 | 29,0 | 43.187 |
| S1 đơn vị chưa thấy | L3 | 13,39 | 0,8401 | 39,4 | 43.187 |
| S1 đơn vị chưa thấy | J1 | 13,44 | 0,8402 | 39,3 | 43.187 |
| S1 đơn vị chưa thấy | J2 | 13,49 | 0,8398 | 39,3 | 43.187 |

| Kịch bản | So sánh | Δ MdAPE (điểm %) [KTC 95%] | p Holm (8) | ΔR² [KTC 95%] | ΔPPE10 | Đạt |
|---|---|---|---|---|---|---|
| S2 phường chưa thấy | J1 − L3 | −0,21 [−0,65; +0,14] | 1 | +0,0023 [−0,0038; +0,0121] | +0,26 | không |
| S2 phường chưa thấy | J2 − L3 | −0,53 [−1,18; −0,06] | 0,495 | +0,0026 [−0,0029; +0,0113] | +1,29 | không |
| S3 thưa 2% | J1 − L3 | +0,02 [−0,17; +0,22] | 1 | +0,0017 [−0,0015; +0,0045] | −0,10 | không |
| S3 thưa 2% | J2 − L3 | −0,06 [−0,25; +0,12] | 1 | +0,0012 [−0,0016; +0,0040] | −0,00 | không |
| S3 thưa 10% | J1 − L3 | +0,08 [−0,24; +0,42] | 1 | −0,0002 [−0,0052; +0,0050] | −0,09 | không |
| S3 thưa 10% | J2 − L3 | +0,05 [−0,15; +0,23] | 1 | −0,0015 [−0,0038; +0,0007] | −0,10 | không |
| S1 đơn vị chưa thấy | J1 − L3 | +0,06 [−0,13; +0,26] | 1 | +0,0002 [−0,0031; +0,0041] | −0,13 | không |
| S1 đơn vị chưa thấy | J2 − L3 | +0,10 [−0,10; +0,29] | 1 | −0,0003 [−0,0035; +0,0039] | −0,04 | không |

Mô tả đặc trưng (Đà Nẵng): S2 phường chưa thấy: có giá trị 100% hàng kiểm tra, trung vị `lag_kc` kiểm tra 0,59 km, học 0,68 km; S3 thưa 2%: có giá trị 100% hàng kiểm tra, trung vị `lag_kc` kiểm tra 2,19 km, học 4,67 km; S3 thưa 10%: có giá trị 100% hàng kiểm tra, trung vị `lag_kc` kiểm tra 0,78 km, học 0,92 km; S1 đơn vị chưa thấy: có giá trị 100% hàng kiểm tra, trung vị `lag_kc` kiểm tra 0,22 km, học 0,22 km.
Kiểm rò rỉ: 3260 (đơn vị, nhóm) học được kiểm vét cạn → 0 láng giềng cùng nhóm loại trừ; 0 đơn vị kiểm tra nằm trong kho.

**Chọn biến thể (luật điểm 456):** J2 — ở S2 Δ MdAPE J1 -0.214, J2 -0.526 điểm %; cách nhau 0.312 ≥ 0,1 → chọn biến thể nhỏ hơn: J2.  
**Phần 2:** KHÔNG chạy — ở cả S2 và S3 2% không biến thể nào đạt (Δ MdAPE < 0, ΔR² > 0, hai KTC không chứa 0, Holm) → KHÔNG chạy phần 2.

## Đọc theo luật điểm 456 (tự sinh)

- S2 phường chưa thấy (J2): Đà Nẵng không đạt với biến thể đã chọn → không nói chung được.
- S3 thưa 2% (J2): Đà Nẵng không đạt với biến thể đã chọn → không nói chung được.
- S1 (chỉ mô tả): J1 +0,06 [−0,13; +0,26] điểm %; J2 +0,10 [−0,10; +0,29] điểm %.

## So ước đoán điểm 456 (Δ MdAPE của biến thể tốt hơn − nền, điểm %)

| Bộ | Kịch bản | Ước đoán | Thực tế (biến thể) | Trong khoảng |
|---|---|---|---|---|
| Đà Nẵng | S1 đơn vị chưa thấy | −0,4 đến 0,0 | +0,06 (J1) | sai |
| Đà Nẵng | S3 thưa 10% | −1,0 đến −0,2 | +0,05 (J2) | sai |
| Đà Nẵng | S3 thưa 2% | −2,0 đến −0,2 | −0,06 (J2) | sai |
| Đà Nẵng | S2 phường chưa thấy | −1,5 đến −0,3 | −0,53 (J2) | đúng |
| Hà Nội | S2 phường chưa thấy | −1,0 đến −0,1 | (không có) | — |
| TP. HCM | S2 phường chưa thấy | −1,0 đến −0,1 | (không có) | — |
| Hà Nội | S3 thưa 2% | −2,0 đến −0,3 | (không có) | — |
| TP. HCM | S3 thưa 2% | −1,0 đến −0,1 | (không có) | — |

S2 Đà Nẵng ΔR² (biến thể tốt hơn J2): ước đoán +0,003 đến +0,03; thực tế +0,0026 → sai.
J2 ≥ J1 ở S2 phường chưa thấy (ước đoán, tự tin thấp): J1 −0,21, J2 −0,53 → đúng.
J2 ≥ J1 ở S3 thưa 2% (ước đoán, tự tin thấp): J1 +0,02, J2 −0,06 → đúng.

Số phép thử: 8 (8 khai phá Đà Nẵng + 0 kiểm chứng). Hình: `figures/fig_geo_j_hieu.png`.

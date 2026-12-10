# geo_k — tóm tắt tự sinh (2026-12-06 12:00)

Phân tích sau, chỉ phần CV. Số do `src/geo/k2_tong_hop.py` sinh; đọc kèm `docs/giao_viec/geo_k_ket_qua.md`.

## Kiểm tương đương với geo_i (H0 = cách (b))
- Đà Nẵng: 15/15 số MdAPE khớp, lệch lớn nhất 7.1e-15 điểm %; số tham khảo (R², PPE10, KTC theo cách i3) khớp 14/14
- TP. HCM: 15/15 số MdAPE khớp, lệch lớn nhất 3.6e-15 điểm %; số tham khảo (R², PPE10, KTC theo cách i3) khớp 14/14
- Hà Nội: 15/15 số MdAPE khớp, lệch lớn nhất 3.6e-15 điểm %; số tham khảo (R², PPE10, KTC theo cách i3) khớp 14/14

## Phép chính: H1 − H0, T1, n = 200, rút ngẫu nhiên

| Đích | Δ MdAPE (điểm %) | KTC 95% | min–max giữa lần rút | p | p Holm | Đạt |
|---|---|---|---|---|---|---|
| Đà Nẵng | -2,17 | [-3,09; -1,29] | -3,32 đến -1,06 | 0,000 | 0,000 | có |
| TP. HCM | -4,31 | [-5,15; -3,59] | -5,39 đến -2,68 | 0,000 | 0,000 | có |
| Hà Nội | 0,03 | [-0,30; 0,38] | -0,74 đến 0,73 | 0,902 | 0,902 | không |

Đạt 2/3 hướng → luật điểm 457: **đạt** (≥ 2/3 hướng)

## Phụ (chỉ báo cáo): Δ MdAPE so với H0

| Đích | So sánh | Bậc | Rút | n | Δ MdAPE | KTC 95% |
|---|---|---|---|---|---|---|
| Đà Nẵng | H1 − H0 | T0 | ngẫu nhiên | 200 | -2,79 | [-3,78; -1,81] |
| Đà Nẵng | H2 − H0 | T0 | ngẫu nhiên | 200 | -2,52 | [-3,26; -1,81] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 200 | -3,02 | [-3,91; -2,29] |
| Đà Nẵng | H1 − H0 | T2 | ngẫu nhiên | 200 | -2,73 | [-3,78; -1,82] |
| Đà Nẵng | H2 − H0 | T2 | ngẫu nhiên | 200 | -2,81 | [-3,79; -1,99] |
| Đà Nẵng | H1 − H0 | T3 | ngẫu nhiên | 200 | -2,69 | [-3,60; -1,83] |
| Đà Nẵng | H2 − H0 | T3 | ngẫu nhiên | 200 | -3,58 | [-4,42; -2,82] |
| Đà Nẵng | H1 − H0 | T1 | ngẫu nhiên | 50 | -1,49 | [-2,17; -0,87] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 50 | -1,54 | [-1,95; -1,18] |
| Đà Nẵng | H1 − H0 | T1 | ngẫu nhiên | 100 | -2,23 | [-3,25; -1,36] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 100 | -2,56 | [-3,37; -1,91] |
| Đà Nẵng | H1 − H0 | T1 | ngẫu nhiên | 500 | -2,68 | [-3,80; -1,68] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 500 | -3,94 | [-5,08; -3,00] |
| Đà Nẵng | H1 − H0 | T1 | ngẫu nhiên | 1000 | -2,66 | [-3,80; -1,64] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 1000 | -4,67 | [-5,86; -3,60] |
| Đà Nẵng | H1 − H0 | T1 | phân tầng theo quận | 200 | -2,37 | [-3,47; -1,41] |
| Đà Nẵng | H2 − H0 | T1 | phân tầng theo quận | 200 | -2,87 | [-3,80; -2,13] |
| TP. HCM | H1 − H0 | T0 | ngẫu nhiên | 200 | -3,38 | [-3,97; -2,78] |
| TP. HCM | H2 − H0 | T0 | ngẫu nhiên | 200 | -2,66 | [-3,07; -2,23] |
| TP. HCM | H2 − H0 | T1 | ngẫu nhiên | 200 | -3,65 | [-4,31; -3,07] |
| TP. HCM | H1 − H0 | T2 | ngẫu nhiên | 200 | -0,89 | [-1,21; -0,56] |
| TP. HCM | H2 − H0 | T2 | ngẫu nhiên | 200 | -0,77 | [-0,95; -0,58] |
| TP. HCM | H1 − H0 | T3 | ngẫu nhiên | 200 | -3,90 | [-4,61; -3,17] |
| TP. HCM | H2 − H0 | T3 | ngẫu nhiên | 200 | -3,34 | [-3,86; -2,84] |
| TP. HCM | H1 − H0 | T1 | ngẫu nhiên | 50 | -2,17 | [-2,75; -1,63] |
| TP. HCM | H2 − H0 | T1 | ngẫu nhiên | 50 | -2,00 | [-2,37; -1,67] |
| TP. HCM | H1 − H0 | T1 | ngẫu nhiên | 100 | -3,19 | [-3,94; -2,52] |
| TP. HCM | H2 − H0 | T1 | ngẫu nhiên | 100 | -2,61 | [-3,15; -2,16] |
| TP. HCM | H1 − H0 | T1 | ngẫu nhiên | 500 | -4,86 | [-5,76; -4,11] |
| TP. HCM | H2 − H0 | T1 | ngẫu nhiên | 500 | -4,48 | [-5,29; -3,79] |
| TP. HCM | H1 − H0 | T1 | ngẫu nhiên | 1000 | -5,33 | [-6,30; -4,53] |
| TP. HCM | H2 − H0 | T1 | ngẫu nhiên | 1000 | -5,23 | [-6,18; -4,44] |
| TP. HCM | H1 − H0 | T1 | phân tầng theo quận | 200 | -4,18 | [-4,99; -3,50] |
| TP. HCM | H2 − H0 | T1 | phân tầng theo quận | 200 | -3,16 | [-3,74; -2,66] |
| Hà Nội | H1 − H0 | T0 | ngẫu nhiên | 200 | 0,78 | [0,41; 1,14] |
| Hà Nội | H2 − H0 | T0 | ngẫu nhiên | 200 | 0,97 | [0,70; 1,22] |
| Hà Nội | H2 − H0 | T1 | ngẫu nhiên | 200 | -0,33 | [-0,53; -0,15] |
| Hà Nội | H1 − H0 | T2 | ngẫu nhiên | 200 | 0,04 | [-0,31; 0,35] |
| Hà Nội | H2 − H0 | T2 | ngẫu nhiên | 200 | -0,13 | [-0,32; 0,03] |
| Hà Nội | H1 − H0 | T3 | ngẫu nhiên | 200 | -0,51 | [-0,95; -0,13] |
| Hà Nội | H2 − H0 | T3 | ngẫu nhiên | 200 | -0,74 | [-1,03; -0,51] |
| Hà Nội | H1 − H0 | T1 | ngẫu nhiên | 50 | 0,49 | [0,26; 0,73] |
| Hà Nội | H2 − H0 | T1 | ngẫu nhiên | 50 | -0,19 | [-0,31; -0,07] |
| Hà Nội | H1 − H0 | T1 | ngẫu nhiên | 100 | 0,14 | [-0,05; 0,32] |
| Hà Nội | H2 − H0 | T1 | ngẫu nhiên | 100 | -0,26 | [-0,37; -0,15] |
| Hà Nội | H1 − H0 | T1 | ngẫu nhiên | 500 | -0,54 | [-0,99; -0,09] |
| Hà Nội | H2 − H0 | T1 | ngẫu nhiên | 500 | -0,74 | [-1,03; -0,48] |
| Hà Nội | H1 − H0 | T1 | ngẫu nhiên | 1000 | -0,68 | [-1,18; -0,19] |
| Hà Nội | H2 − H0 | T1 | ngẫu nhiên | 1000 | -1,22 | [-1,66; -0,81] |
| Hà Nội | H1 − H0 | T1 | phân tầng theo quận | 200 | -0,05 | [-0,43; 0,33] |
| Hà Nội | H2 − H0 | T1 | phân tầng theo quận | 200 | -0,36 | [-0,56; -0,19] |

## Phân tầng theo quận − ngẫu nhiên (H1, T1, n = 200, chấm trên phần giao)

| Đích | Δ MdAPE | KTC 95% | p |
|---|---|---|---|
| Đà Nẵng | -0,10 | [-0,31; 0,06] | 0,264 |
| TP. HCM | 0,18 | [0,08; 0,27] | 0,000 |
| Hà Nội | 0,14 | [0,02; 0,25] | 0,018 |

Số phép: 3 chính + 54 phụ (H1/H2 − H0 ở mọi ô còn lại, phân tầng − ngẫu nhiên).

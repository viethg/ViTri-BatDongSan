# geo_k — tóm tắt tự sinh (2026-12-06 09:45) — THỬ

Phân tích sau, chỉ phần CV. Số do `src/geo/k2_tong_hop.py` sinh; đọc kèm `docs/giao_viec/geo_k_ket_qua.md`.

## Kiểm tương đương với geo_i (H0 = cách (b))
- Đà Nẵng: 15/15 số MdAPE khớp, lệch lớn nhất 7.1e-15 điểm %; số tham khảo (R², PPE10, KTC theo cách i3) khớp 8/8

## Phép chính: H1 − H0, T1, n = 200, rút ngẫu nhiên

| Đích | Δ MdAPE (điểm %) | KTC 95% | min–max giữa lần rút | p | p Holm | Đạt |
|---|---|---|---|---|---|---|
| Đà Nẵng | -1,70 | [-2,49; -0,94] | -1,87 đến -1,54 | 0,000 | 0,000 | có |

Đạt 1/1 hướng → luật điểm 457: **không đạt** (< 2/3 hướng)

## Phụ (chỉ báo cáo): Δ MdAPE so với H0

| Đích | So sánh | Bậc | Rút | n | Δ MdAPE | KTC 95% |
|---|---|---|---|---|---|---|
| Đà Nẵng | H1 − H0 | T0 | ngẫu nhiên | 200 | -2,67 | [-3,34; -1,86] |
| Đà Nẵng | H2 − H0 | T0 | ngẫu nhiên | 200 | -2,55 | [-3,37; -1,92] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 200 | -3,30 | [-4,19; -2,55] |
| Đà Nẵng | H1 − H0 | T2 | ngẫu nhiên | 200 | -2,80 | [-3,73; -1,97] |
| Đà Nẵng | H2 − H0 | T2 | ngẫu nhiên | 200 | -2,71 | [-3,21; -2,04] |
| Đà Nẵng | H1 − H0 | T3 | ngẫu nhiên | 200 | -2,11 | [-2,80; -1,26] |
| Đà Nẵng | H2 − H0 | T3 | ngẫu nhiên | 200 | -4,02 | [-4,66; -3,14] |
| Đà Nẵng | H1 − H0 | T1 | ngẫu nhiên | 50 | -1,41 | [-2,05; -0,85] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 50 | -1,34 | [-1,69; -1,06] |
| Đà Nẵng | H1 − H0 | T1 | ngẫu nhiên | 100 | -2,90 | [-4,04; -1,97] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 100 | -3,35 | [-4,00; -2,64] |
| Đà Nẵng | H1 − H0 | T1 | ngẫu nhiên | 500 | -2,61 | [-3,43; -1,94] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 500 | -3,92 | [-4,82; -3,10] |
| Đà Nẵng | H1 − H0 | T1 | ngẫu nhiên | 1000 | -2,67 | [-3,64; -1,79] |
| Đà Nẵng | H2 − H0 | T1 | ngẫu nhiên | 1000 | -4,91 | [-5,97; -4,01] |
| Đà Nẵng | H1 − H0 | T1 | phân tầng theo quận | 200 | -2,95 | [-3,78; -2,01] |
| Đà Nẵng | H2 − H0 | T1 | phân tầng theo quận | 200 | -3,53 | [-4,10; -2,92] |

## Phân tầng theo quận − ngẫu nhiên (H1, T1, n = 200, chấm trên phần giao)

| Đích | Δ MdAPE | KTC 95% | p |
|---|---|---|---|
| Đà Nẵng | -0,47 | [-0,92; 0,21] | 0,280 |

Số phép: 1 chính + 18 phụ (H1/H2 − H0 ở mọi ô còn lại, phân tầng − ngẫu nhiên).
